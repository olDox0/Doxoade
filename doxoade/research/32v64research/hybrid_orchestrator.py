#!/usr/bin/env python3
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
    print("ERRO: psutil nao instalado.", file=sys.stderr)
    sys.exit(2)

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
BASE = Path(__file__).resolve().parent
WORKLOADS = BASE / "workloads"
BIN = BASE / "bin"
RESULTS = BASE / "results"
LOGS = BASE / "logs"

GCC32 = Path(r"C:\mingw32\mingw32\bin\i686-w64-mingw32-gcc.exe")
GCC64 = Path(r"C:\Users\olDox222\Documents\A20251122\DOSSIER\Altonomo\Projetos_E_Programas\Projeto OADE\doxoade\thirdparty\w64devkit\bin\gcc.exe")

TAMANHOS = [100_000, 1_000_000, 10_000_000]
REP = 15
WARMUP = 2
N_PASSES = 10

def log(level, msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")

def compilar(gcc, src, out):
    if not gcc.exists():
        return False
    env = os.environ.copy()
    env["PATH"] = str(gcc.parent) + os.pathsep + env.get("PATH", "")
    r = subprocess.run([str(gcc), "-O2", src.name, "-o", str(out)],
                       capture_output=True, text=True, cwd=str(WORKLOADS), env=env, timeout=120)
    if r.returncode != 0:
        log("ERROR", f"compile falhou: {src.name}\n{r.stderr[:500]}")
        return False
    return True

def executar_hibrido(binario, m_nos, timeout=180):
    """Executa o binário filho, envia o tamanho via stdin e mede as metricas."""
    t0 = time.perf_counter()
    try:
        p = subprocess.Popen([str(binario)],
                             stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE,
                             text=True)
        proc = psutil.Process(p.pid)
        
        # Envia o tamanho da lista
        stdout, stderr = p.communicate(input=f"{m_nos}\n", timeout=timeout)
        t1 = time.perf_counter()
        
        # Pega o pico de memoria (psutil pega o pico do processo inteiro, 
        # mas como ele terminou, o memory_info() pode falhar. 
        # Usamos o rss_peak se o processo ainda estiver na tabela por um instante)
        peak_rss = 0
        try:
            peak_rss = proc.memory_info().peak_wset // 1024 # Windows
        except Exception:
            pass
            
        cs = None
        for linha in stdout.splitlines():
            if linha.startswith("checksum="):
                cs = linha.split("=", 1)[1].strip()
                
        return {
            "wall_ms": (t1 - t0) * 1000,
            "rss_kb": peak_rss,
            "checksum": cs,
            "rc": p.returncode
        }
    except Exception as e:
        return {"wall_ms": 0, "rss_kb": 0, "checksum": None, "rc": -1}

def main():
    RESULTS.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)

    log("INFO", "Compilando ptr_heavy_worker.c")
    src = WORKLOADS / "ptr_heavy_worker.c"
    bin32 = BIN / "ptr_heavy_worker_32.exe"
    bin64 = BIN / "ptr_heavy_worker_64.exe"
    
    if not compilar(GCC32, src, bin32) or not compilar(GCC64, src, bin64):
        log("ERROR", "Falha na compilacao. Abortando.")
        return 1

    csv_path = RESULTS / f"hybrid_{TS}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["m_nos", "bits", "rep", "wall_ms", "rss_kb", "checksum", "valid"])

        def registrar(m_nos, bits, rep, res):
            valid = res["rc"] == 0 and res["checksum"] is not None
            writer.writerow([m_nos, bits, rep, f"{res['wall_ms']:.2f}", res["rss_kb"], res["checksum"], valid])

        for m_nos in TAMANHOS:
            log("INFO", f"--- m_nos={m_nos} ---")
            
            # 32 bits
            log("INFO", f"Hibrido 32 bits | m_nos={m_nos}")
            for _ in range(WARMUP): executar_hibrido(bin32, m_nos)
            for rep in range(1, REP + 1):
                res = executar_hibrido(bin32, m_nos)
                registrar(m_nos, "32", rep, res)

            # 64 bits
            log("INFO", f"Hibrido 64 bits | m_nos={m_nos}")
            for _ in range(WARMUP): executar_hibrido(bin64, m_nos)
            for rep in range(1, REP + 1):
                res = executar_hibrido(bin64, m_nos)
                registrar(m_nos, "64", rep, res)

    log("INFO", f"CSV salvo em {csv_path}")
    gerar_relatorio(csv_path, RESULTS / f"hybrid_report_{TS}.md")
    return 0

def gerar_relatorio(csv_path, out_path):
    with open(csv_path, encoding="utf-8") as f:
        dados = list(csv.DictReader(f))
    
    grupos = {}
    for r in dados:
        if r["valid"] != "True": continue
        key = (int(r["m_nos"]), r["bits"])
        if key not in grupos: grupos[key] = []
        grupos[key].append(float(r["wall_ms"]))

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Relatório do Sistema Híbrido (Orquestrador 64 bits + Worker 32 bits)\n\n")
        f.write(f"*Gerado em {csv_path.name}*\n\n")
        
        f.write("## 1. Overhead de IPC por Tamanho\n\n")
        f.write("| M_NOS | Worker 32 (ms) | Worker 64 (ms) | Razão (64/32) |\n")
        f.write("|---|---|---|---|\n")

        for m_nos in TAMANHOS:
            t32 = grupos.get((m_nos, "32"))
            t64 = grupos.get((m_nos, "64"))
            m32 = statistics.median(t32) if t32 else None
            m64 = statistics.median(t64) if t64 else None
            s32 = f"{m32:.2f}" if m32 else "N/A"
            s64 = f"{m64:.2f}" if m64 else "N/A"
            razao = f"{m64/m32:.2f}x" if m32 and m64 else "N/A"
            f.write(f"| {m_nos} | {s32} | {s64} | {razao} |\n")

        f.write("\n## 2. Conclusão\n")
        f.write("A comparação direta entre os workers de 32 e 64 bits mostra o ganho real do híbrido. ")
        f.write("Se a razão 64/32 for > 1.0 (ex: 2.0x), significa que o worker de 32 bits é mais rápido, ")
        f.write("e o híbrido se justifica. Se for ~1.0x, o overhead de IPC anula o ganho arquitetural.\n")

if __name__ == "__main__":
    sys.exit(main())
