#!/usr/bin/env python3
import csv
import sys
import time
from datetime import datetime
from pathlib import Path
import statistics

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "hybrid_engine"))

from orchestrator import HybridEngine
from functions import FUNC_PTR_HEAVY

WORKER_32 = BASE / "hybrid_engine" / "worker_32.exe"
WORKER_64 = BASE / "hybrid_engine" / "worker_64.exe"
SHM_PATH = BASE / "hybrid_engine" / "hybrid_shm.dat"
SHM_SIZE = 200 * 1024 * 1024
RESULTS = BASE / "results"
LOGS = BASE / "logs"

def log(level, msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")

def main():
    RESULTS.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)
    
    csv_path = RESULTS / f"stress_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    log("INFO", f"Iniciando stress test. CSV: {csv_path}")
    
    with open(csv_path, "w", newline="", encoding="utf-8") as f_csv:
        writer = csv.writer(f_csv)
        writer.writerow(["eixo", "param", "bits", "rep", "wall_ms", "rss_kb", "checksum", "valid"])
        
        for bin_path, bits in [(WORKER_32, "32"), (WORKER_64, "64")]:
            log("INFO", f"Iniciando engine {bits} bits...")
            engine = HybridEngine(bin_path, SHM_PATH, SHM_SIZE)
            engine.start()
            
            # Eixo 1: Tamanho da lista (N_PASSES fixo em 10)
            log("INFO", f"[{bits}] Eixo 1: Tamanho")
            for tam in [1_000_000, 5_000_000, 10_000_000, 20_000_000, 50_000_000]:
                for rep in range(1, 4):
                    try:
                        t0 = time.perf_counter()
                        resp = engine.execute(FUNC_PTR_HEAVY, tam, 10, 0, 32)
                        t1 = time.perf_counter()
                        writer.writerow(["tamanho", tam, bits, rep, f"{(t1-t0)*1000:.2f}", 0, f"0x{resp['checksum']:016x}", resp['status'] == 0])
                    except Exception as e:
                        writer.writerow(["tamanho", tam, bits, rep, "0", 0, "0x0", False])
                        log("ERROR", f"falha em tamanho {tam}: {e}")
            
            # Eixo 2: Número de passagens (tamanho fixo em 10^6)
            log("INFO", f"[{bits}] Eixo 2: Passagens")
            for p in [10, 100, 1000]:
                for rep in range(1, 4):
                    try:
                        t0 = time.perf_counter()
                        resp = engine.execute(FUNC_PTR_HEAVY, 1_000_000, p, 0, 32)
                        t1 = time.perf_counter()
                        writer.writerow(["passagens", p, bits, rep, f"{(t1-t0)*1000:.2f}", 0, f"0x{resp['checksum']:016x}", resp['status'] == 0])
                    except Exception as e:
                        writer.writerow(["passagens", p, bits, rep, "0", 0, "0x0", False])
                        log("ERROR", f"falha em passagens {p}: {e}")
            
            # Eixo 3: Aleatoriedade (tamanho fixo em 10^6, N_PASSES=10)
            log("INFO", f"[{bits}] Eixo 3: Aleatoriedade")
            for a in [0, 1]:
                for rep in range(1, 4):
                    try:
                        t0 = time.perf_counter()
                        resp = engine.execute(FUNC_PTR_HEAVY, 1_000_000, 10, a, 32)
                        t1 = time.perf_counter()
                        writer.writerow(["aleatorio", a, bits, rep, f"{(t1-t0)*1000:.2f}", 0, f"0x{resp['checksum']:016x}", resp['status'] == 0])
                    except Exception as e:
                        writer.writerow(["aleatorio", a, bits, rep, "0", 0, "0x0", False])
                        log("ERROR", f"falha em aleatorio {a}: {e}")
            
            engine.stop()
            log("INFO", f"Engine {bits} bits finalizada.")
    
    log("INFO", f"Stress test concluido. Resultados salvos em {csv_path}")
    gerar_relatorio(csv_path, RESULTS / f"stress_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")

def gerar_relatorio(csv_path, out_path):
    with open(csv_path, encoding="utf-8") as f:
        dados = list(csv.DictReader(f))
    
    grupos = {}
    for r in dados:
        if r["valid"] != "True": continue
        key = (r["eixo"], r["param"], r["bits"])
        if key not in grupos: grupos[key] = []
        grupos[key].append(float(r["wall_ms"]))
    
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Relatório de Teste de Estresse (Fase 8)\n\n")
        f.write(f"*Gerado em {csv_path.name}*\n\n")
        
        for eixo in ["tamanho", "passagens", "aleatorio"]:
            f.write(f"## {eixo.capitalize()}\n\n")
            f.write("| Param | 32 bits (ms) | 64 bits (ms) | Razão (64/32) |\n")
            f.write("|---|---|---|---|\n")
            params = sorted(set(r["param"] for r in dados if r["eixo"] == eixo and r["valid"] == "True"))
            for p in params:
                t32 = grupos.get((eixo, p, "32"))
                t64 = grupos.get((eixo, p, "64"))
                m32 = statistics.median(t32) if t32 else None
                m64 = statistics.median(t64) if t64 else None
                s32 = f"{m32:.2f}" if m32 else "N/A"
                s64 = f"{m64:.2f}" if m64 else "N/A"
                razao = f"{m64/m32:.2f}x" if m32 and m64 else "N/A"
                f.write(f"| {p} | {s32} | {s64} | {razao} |\n")
            f.write("\n")

if __name__ == "__main__":
    sys.exit(main())
