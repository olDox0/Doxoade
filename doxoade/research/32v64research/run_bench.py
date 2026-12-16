#!/usr/bin/env python3
import csv
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
import statistics

try:
    import psutil
except ImportError:
    print("ERRO: psutil nao instalado. Rode: pip install psutil", file=sys.stderr)
    sys.exit(2)

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
BASE = Path(__file__).resolve().parent
LOGS = BASE / "logs"
RESULTS = BASE / "results"
WORKLOADS = BASE / "workloads"

WARMUP = 3
N_REP = 30

def log(level, msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")

def carregar_json_mais_recente(padrao: str) -> dict | None:
    candidatos = sorted(LOGS.glob(padrao))
    if not candidatos:
        return None
    return json.loads(candidatos[-1].read_text(encoding="utf-8"))

def obter_python32() -> Path | None:
    # Procura no env_state mais recente
    env = carregar_json_mais_recente("env_state_*.json")
    if env and env.get("python32"):
        return Path(env["python32"])
    return None

def executar_processo(cmd: list[str], cwd: Path, timeout: int = 120) -> dict:
    """Executa um comando e coleta métricas via psutil."""
    env = os.environ.copy()
    # Injetar o diretório do executável no PATH para achar DLLs (se for C)
    if cmd[0].endswith(".exe"):
        bindir = str(Path(cmd[0]).parent)
        env["PATH"] = bindir + os.pathsep + env.get("PATH", "")

    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=str(cwd), env=env)
        proc = psutil.Process(p.pid)
        
        # Pico de memoria
        peak_rss = 0
        try:
            # Amostrar rapidamente para pegar o pico (polling basico)
            while p.poll() is None:
                try:
                    mem = proc.memory_info()
                    if mem.rss > peak_rss:
                        peak_rss = mem.rss
                except psutil.NoSuchProcess:
                    break
                time.sleep(0.01) # 10ms
        except Exception:
            pass

        stdout, stderr = p.communicate(timeout=timeout)
        t1 = time.perf_counter()

        # Coletar CPU e page faults após o termino (ou última leitura)
        cpu_time = 0
        page_faults = 0
        try:
            # p.cpu_times() pode falhar se o processo já morreu, então tentamos
            # com o objeto proc que pode ter guardado os dados, mas no Windows 
            # a forma mais confiável é usar o retorno do wait() ou psutil.wait_procs.
            # Aqui simplificamos assumindo que a duração do wall_time é um proxy.
            # Para CPU time exato, precisariamos do handle do processo aberto.
            pass 
        except Exception:
            pass

        return {
            "returncode": p.returncode,
            "stdout": stdout.strip(),
            "stderr": stderr.strip(),
            "wall_time_ms": (t1 - t0) * 1000,
            "peak_rss_kb": peak_rss // 1024,
            "page_faults": page_faults, # Placeholder
            "cpu_time_ms": 0 # Placeholder
        }
    except subprocess.TimeoutExpired:
        p.kill()
        return {"returncode": -1, "stdout": "", "stderr": "timeout", "wall_time_ms": timeout*1000, "peak_rss_kb": 0, "page_faults": 0, "cpu_time_ms": 0}
    except Exception as e:
        return {"returncode": -1, "stdout": "", "stderr": str(e), "wall_time_ms": 0, "peak_rss_kb": 0, "page_faults": 0, "cpu_time_ms": 0}

def extrair_checksum(stdout: str) -> str | None:
    for linha in stdout.splitlines():
        if linha.startswith("checksum="):
            return linha.split("=", 1)[1].strip()
    return None

def main() -> int:
    LOGS.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)

    manifest = carregar_json_mais_recente("workload_manifest_*.json")
    if not manifest:
        log("ERROR", "manifest nao encontrado. Rode build.py primeiro.")
        return 1

    python_atual = sys.executable
    python32 = obter_python32()

    csv_path = RESULTS / f"raw_{TS}.csv"
    log_file = LOGS / f"run_{TS}.log"
    
    log("INFO", f"iniciando benchmark (N={N_REP}, warmup={WARMUP})")
    log("INFO", f"resultados serao salvos em {csv_path}")

    with open(csv_path, "w", newline="", encoding="utf-8") as f_csv, \
         open(log_file, "w", encoding="utf-8") as f_log:
        
        writer = csv.writer(f_csv)
        writer.writerow(["workload", "lang", "bits", "rep", "wall_time_ms", "peak_rss_kb", "checksum", "valid", "notes"])

        def registrar(workload, lang, bits, rep, res, cs_esperado):
            cs_obtido = extrair_checksum(res["stdout"])
            valid = (res["returncode"] == 0) and (cs_obtido == cs_esperado)
            notes = ""
            if res["returncode"] != 0:
                notes = f"exit_{res['returncode']};"
                f_log.write(f"ERRO {workload} {lang} {bits} rep={rep}: {res['stderr']}\n")
            elif cs_obtido != cs_esperado:
                notes = "checksum_mismatch;"
                f_log.write(f"ERRO checksum {workload}: esperado {cs_esperado}, obtido {cs_obtido}\n")
            
            writer.writerow([
                workload, lang, bits, rep,
                f"{res['wall_time_ms']:.2f}",
                res["peak_rss_kb"],
                cs_obtido,
                valid,
                notes
            ])
            return valid

        for w_name, w_data in manifest.items():
            if not w_data.get("valido"):
                log("WARN", f"pulando {w_name} (invalido no manifest)")
                continue
            
            cs_esperado = w_data["checksum_esperado"]
            
            # --- C ---
            for bits in ["32", "64"]:
                if bits not in w_data:
                    continue
                
                binario = w_data[bits]["bin"]
                if not Path(binario).exists():
                    log("WARN", f"binario ausente: {binario}")
                    continue
                
                log("INFO", f"--- {w_name} C {bits} bits ---")
                cmd = [binario]
                
                # Warmup
                for _ in range(WARMUP):
                    executar_processo(cmd, BASE)
                
                # Medicao
                for rep in range(1, N_REP + 1):
                    res = executar_processo(cmd, BASE)
                    valid = registrar(w_name, "c", bits, rep, res, cs_esperado)
                    if rep % 10 == 0:
                        log("INFO", f"  {rep}/{N_REP} concluidas")

            # --- Python ---
            py_scripts = {
                "64": python_atual
            }
            if python32:
                py_scripts["32"] = str(python32)
            
            script_path = WORKLOADS / f"{w_name}.py"
            if not script_path.exists():
                continue

            for bits, py_exe in py_scripts.items():
                log("INFO", f"--- {w_name} Python {bits} bits ---")
                cmd = [py_exe, str(script_path)]
                
                # Warmup
                for _ in range(WARMUP):
                    executar_processo(cmd, WORKLOADS)
                
                # Medicao
                for rep in range(1, N_REP + 1):
                    res = executar_processo(cmd, WORKLOADS)
                    valid = registrar(w_name, "python", bits, rep, res, cs_esperado)
                    if rep % 10 == 0:
                        log("INFO", f"  {rep}/{N_REP} concluidas")

    log("INFO", "benchmark concluido. gerando relatorio...")
    
    # Aqui chamaremos o gerador de relatorio (pode ser importado ou uma funcao local)
    from report_gen import gerar_relatorio
    report_path = RESULTS / f"report_{TS}.md"
    gerar_relatorio(csv_path, report_path, manifest)
    
    log("INFO", f"relatorio salvo em {report_path}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
