#!/usr/bin/env python3
"""
run_sweep.py — Fase 5.1, 5.2 e 5.3 do 32v64research.

Objetivo: Varrer o tamanho da estrutura de dados (M_NOS) para encontrar
o ponto de cruzamento (joelho) onde o 32 bits deixa de ser mais rápido
que o 64 bits no acesso a ponteiros. Medir RSS para quantificar o custo
de memória. Comparar C vs Python.
"""
import csv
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
WORKLOADS = BASE / "workloads"
BIN = BASE / "bin"
RESULTS = BASE / "results"
LOGS = BASE / "logs"

# --- Caminhos dos Compiladores ---
GCC32 = Path(r"C:\mingw32\mingw32\bin\i686-w64-mingw32-gcc.exe")
GCC64 = Path(r"C:\Users\olDox222\Documents\A20251122\DOSSIER\Altonomo\Projetos_E_Programas\Projeto OADE\doxoade\thirdparty\w64devkit\bin\gcc.exe")
PYTHON = sys.executable

# --- Parametros do Sweep ---
# Varredura para C (até 10^7)
TAMANHOS_C = [1000, 10000, 50000, 100000, 200000, 500000, 1000000, 5000000, 10000000]
# Varredura para Python (limitada para não travar o sistema)
TAMANHOS_PY = [1000, 10000, 50000, 100000, 200000]

REP_C = 15
REP_PY = 5
WARMUP = 2
N_PASSES = 10

def log(level, msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")

def compilar(gcc: Path, src: Path, out: Path) -> bool:
    if not gcc.exists():
        log("ERROR", f"Compilador ausente: {gcc}")
        return False
    BIN.mkdir(parents=True, exist_ok=True)
    
    # Isola o ambiente para usar o as.exe correto
    env = os.environ.copy()
    bindir = str(gcc.parent)
    env["PATH"] = bindir + os.pathsep + env.get("PATH", "")
    
    r = subprocess.run([str(gcc), "-O2", src.name, "-o", str(out)],
                       capture_output=True, text=True, timeout=120, 
                       cwd=str(WORKLOADS), env=env)
    if r.returncode != 0:
        log("ERROR", f"compile falhou: {src.name}\n{r.stderr[:500]}")
        return False
    return True

def medir(cmd: list[str], cwd: Path, timeout: int = 180) -> dict:
    env = os.environ.copy()
    if cmd[0].endswith(".exe"):
        bindir = str(Path(cmd[0]).parent)
        env["PATH"] = bindir + os.pathsep + env.get("PATH", "")

    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=str(cwd), env=env)
        proc = psutil.Process(p.pid)
        
        peak_rss = 0
        try:
            while p.poll() is None:
                try:
                    mem = proc.memory_info()
                    if mem.rss > peak_rss:
                        peak_rss = mem.rss
                except psutil.NoSuchProcess:
                    break
                time.sleep(0.005) # 5ms
        except Exception:
            pass

        stdout, stderr = p.communicate(timeout=timeout)
        t1 = time.perf_counter()
        
        cs = None
        for linha in stdout.splitlines():
            if linha.startswith("checksum="):
                cs = linha.split("=", 1)[1].strip()
                
        return {
            "wall_ms": (t1 - t0) * 1000,
            "rss_kb": peak_rss // 1024,
            "checksum": cs,
            "rc": p.returncode,
            "stderr": stderr.strip()
        }
    except subprocess.TimeoutExpired:
        p.kill()
        return {"wall_ms": timeout*1000, "rss_kb": 0, "checksum": None, "rc": -1, "stderr": "timeout"}
    except Exception as e:
        return {"wall_ms": 0, "rss_kb": 0, "checksum": None, "rc": -1, "stderr": str(e)}

def main() -> int:
    RESULTS.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)

    # 1. Compilar
    log("INFO", "--- Compilando workloads parametrizadas ---")
    src_c = WORKLOADS / "ptr_heavy_param.c"
    if not src_c.exists():
        log("ERROR", f"Fonte nao encontrada: {src_c}")
        return 1

    bin32 = BIN / "ptr_heavy_param_32.exe"
    bin64 = BIN / "ptr_heavy_param_64.exe"

    if not compilar(GCC32, src_c, bin32) or not compilar(GCC64, src_c, bin64):
        log("ERROR", "Falha na compilacao. Abortando.")
        return 1

    # 2. Executar Sweep
    csv_path = RESULTS / f"sweep_{TS}.csv"
    log_file = LOGS / f"sweep_{TS}.log"
    
    log("INFO", f"iniciando sweep. CSV: {csv_path}")
    
    with open(csv_path, "w", newline="", encoding="utf-8") as f_csv, \
         open(log_file, "w", encoding="utf-8") as f_log:
        
        writer = csv.writer(f_csv)
        writer.writerow(["m_nos", "lang", "bits", "rep", "wall_ms", "rss_kb", "checksum", "valid", "notes"])

        def registrar(m_nos, lang, bits, rep, res):
            valid = (res["rc"] == 0) and (res["checksum"] is not None)
            notes = ""
            if not valid:
                notes = f"rc_{res['rc']};"
                f_log.write(f"ERRO {m_nos} {lang} {bits} rep={rep}: {res.get('stderr', '')}\n")
            
            writer.writerow([m_nos, lang, bits, rep, f"{res['wall_ms']:.2f}", res["rss_kb"], res["checksum"], valid, notes])
            return valid

        # --- C 32 bits ---
        for m_nos in TAMANHOS_C:
            log("INFO", f"C 32 bits | m_nos={m_nos}")
            cmd = [str(bin32), str(m_nos)]
            for _ in range(WARMUP): medir(cmd, BIN)
            for rep in range(1, REP_C + 1):
                registrar(m_nos, "c", "32", rep, medir(cmd, BIN))

        # --- C 64 bits ---
        for m_nos in TAMANHOS_C:
            log("INFO", f"C 64 bits | m_nos={m_nos}")
            cmd = [str(bin64), str(m_nos)]
            for _ in range(WARMUP): medir(cmd, BIN)
            for rep in range(1, REP_C + 1):
                registrar(m_nos, "c", "64", rep, medir(cmd, BIN))

        # --- Python 64 bits ---
        src_py = WORKLOADS / "ptr_heavy_param.py"
        if src_py.exists():
            for m_nos in TAMANHOS_PY:
                log("INFO", f"Python 64 bits | m_nos={m_nos}")
                cmd = [PYTHON, str(src_py), str(m_nos)]
                for _ in range(WARMUP): medir(cmd, WORKLOADS)
                for rep in range(1, REP_PY + 1):
                    registrar(m_nos, "python", "64", rep, medir(cmd, WORKLOADS))
        else:
            log("WARN", f"Script Python nao encontrado: {src_py}")

    log("INFO", "Sweep concluido.")
    
    # 3. Gerar Relatorio
    gerar_relatorio(csv_path, RESULTS / f"sweep_report_{TS}.md")
    log("INFO", f"Relatorio gerado em {RESULTS / f'sweep_report_{TS}.md'}")
    
    return 0

def gerar_relatorio(csv_path: Path, out_path: Path):
    with open(csv_path, "r", encoding="utf-8") as f:
        dados = list(csv.DictReader(f))

    # Agrupar por (m_nos, lang, bits) -> lista de (wall_ms, rss_kb)
    grupos = {}
    for r in dados:
        if r["valid"] != "True":
            continue
        key = (int(r["m_nos"]), r["lang"], r["bits"])
        if key not in grupos:
            grupos[key] = []
        grupos[key].append((float(r["wall_ms"]), int(r["rss_kb"])))

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Relatório do Sweep: A Fronteira do Cache\n\n")
        f.write(f"*Gerado automaticamente em {csv_path.name}*\n\n")
        
        f.write("## 1. C: Wall Time vs Tamanho (ms)\n\n")
        f.write("| M_NOS | C 32 | C 64 | Razão (64/32) | Vencedor |\n")
        f.write("|---|---|---|---|---|\n")
        
        # Extrair todos os tamanhos unicos de C
        tam_c = sorted(list(set(k[0] for k in grupos if k[1] == "c")))
        
        for m_nos in tam_c:
            t32 = grupos.get((m_nos, "c", "32"))
            t64 = grupos.get((m_nos, "c", "64"))
            
            med32 = statistics.median([x[0] for x in t32]) if t32 else None
            med64 = statistics.median([x[0] for x in t64]) if t64 else None
            
            str32 = f"{med32:.2f}" if med32 else "N/A"
            str64 = f"{med64:.2f}" if med64 else "N/A"
            
            razao = "N/A"
            vencedor = "-"
            if med32 and med64:
                razao_val = med64 / med32
                razao = f"{razao_val:.2f}x"
                vencedor = "32 bits" if razao_val > 1.05 else ("64 bits" if razao_val < 0.95 else "Empate")
                
            f.write(f"| {m_nos} | {str32} | {str64} | {razao} | {vencedor} |\n")

        f.write("\n## 2. C: Pico de RSS vs Tamanho (KB)\n\n")
        f.write("| M_NOS | C 32 | C 64 | Custo (64/32) |\n")
        f.write("|---|---|---|---|\n")
        for m_nos in tam_c:
            r32 = grupos.get((m_nos, "c", "32"))
            r64 = grupos.get((m_nos, "c", "64"))
            
            rss32 = statistics.median([x[1] for x in r32]) if r32 else None
            rss64 = statistics.median([x[1] for x in r64]) if r64 else None
            
            str32 = f"{rss32:,}" if rss32 else "N/A"
            str64 = f"{rss64:,}" if rss64 else "N/A"
            
            custo = "N/A"
            if rss32 and rss64 and rss32 > 0:
                custo = f"{rss64 / rss32:.2f}x"
                
            f.write(f"| {m_nos} | {str32} | {str64} | {custo} |\n")

        f.write("\n## 3. C vs Python (Apenas 64 bits)\n\n")
        f.write("| M_NOS | C 64 (ms) | Py 64 (ms) | Razão (Py/C) |\n")
        f.write("|---|---|---|---|\n")
        
        tam_py = sorted(list(set(k[0] for k in grupos if k[1] == "python")))
        for m_nos in tam_py:
            t_c = grupos.get((m_nos, "c", "64"))
            t_py = grupos.get((m_nos, "python", "64"))
            
            med_c = statistics.median([x[0] for x in t_c]) if t_c else None
            med_py = statistics.median([x[0] for x in t_py]) if t_py else None
            
            str_c = f"{med_c:.2f}" if med_c else "N/A"
            str_py = f"{med_py:.2f}" if med_py else "N/A"
            
            razao = "N/A"
            if med_c and med_py:
                razao = f"{med_py / med_c:.1f}x"
                
            f.write(f"| {m_nos} | {str_c} | {str_py} | {razao} |\n")

        f.write("\n## 4. Conclusão Preliminar\n")
        f.write("O ponto onde a coluna 'Vencedor' no item 1 muda de '32 bits' para '64 bits' é o joelho da curva (cache L2). ")
        f.write("A coluna 'Custo' no item 2 deve se aproximar de 2.0x para listas grandes (cada nó dobra de tamanho). ")
        f.write("A razão Python/C no item 3 mostra o quão esmagador é o custo do interpretador, mascarando a arquitetura.\n")

if __name__ == "__main__":
    sys.exit(main())
