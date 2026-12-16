import csv
import time
from pathlib import Path
from datetime import datetime
from hybrid_engine.orchestrator import HybridEngine
from hybrid_engine.functions import FUNC_PTR_HEAVY

TAMANHOS = [1_000_000, 5_000_000, 10_000_000, 20_000_000, 50_000_000]
PASSAGENS = [10, 100, 1000]
TIPOS = [32, 64]  # int32 vs int64
ALEATORIOS = [0, 1]  # ordenado vs permutado

def main():
    csv_path = Path("results") / f"stress_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["teste", "param", "bits", "rep", "wall_ms", "rss_kb", "checksum", "valid"])

        for bin_path, bits in [(WORKER_32, "32"), (WORKER_64, "64")]:
            engine = HybridEngine(bin_path, SHM_PATH)
            engine.start()
            
            # 8.1 — Tamanho
            for tam in TAMANHOS:
                for rep in range(3):
                    t0 = time.perf_counter()
                    resp = engine.execute(FUNC_PTR_HEAVY, tam, 10, 0)
                    t1 = time.perf_counter()
                    writer.writerow(["tamanho", tam, bits, rep, (t1-t0)*1000, resp.get("rss", 0), resp["checksum"], resp["status"] == 0])
            
            # 8.2 — Passagens
            for p in PASSAGENS:
                for rep in range(3):
                    t0 = time.perf_counter()
                    resp = engine.execute(FUNC_PTR_HEAVY, 1_000_000, p, 0)
                    t1 = time.perf_counter()
                    writer.writerow(["passagens", p, bits, rep, (t1-t0)*1000, resp.get("rss", 0), resp["checksum"], resp["status"] == 0])
            
            # 8.3 — Aleatoriedade
            for a in ALEATORIOS:
                for rep in range(3):
                    t0 = time.perf_counter()
                    resp = engine.execute(FUNC_PTR_HEAVY, 1_000_000, 10, a)
                    t1 = time.perf_counter()
                    writer.writerow(["aleatorio", a, bits, rep, (t1-t0)*1000, resp.get("rss", 0), resp["checksum"], resp["status"] == 0])
            
            engine.stop()
