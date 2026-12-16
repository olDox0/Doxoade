# test_hybrid_engine.py — topo
import csv
import sys
import time
from datetime import datetime
from pathlib import Path
import statistics

BASE = Path(__file__).resolve().parent  # hybrid_engine/
# Não precisa de sys.path.insert, pois BASE já é hybrid_engine/

from orchestrator import HybridEngine
from ipc import SharedMemory, EventManager
from functions import FUNC_PTR_HEAVY

# --- Caminhos ---
SHM_PATH = BASE / "hybrid_shm.dat"
SHM_SIZE = 200 * 1024 * 1024  # 200 MB
WORKER_32 = BASE / "worker_32.exe"
WORKER_64 = BASE / "worker_64.exe"
RESULTS = BASE.parent / "results"
LOGS = BASE.parent / "logs"

# --- Parâmetros ---
TAMANHOS = [100_000, 1_000_000, 10_000_000]
REP = 10
WARMUP = 2
N_PASSES = 10

def log(level, msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")

def main():
    RESULTS.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)

    # 1. Verificar se os workers existem
    if not WORKER_32.exists() or not WORKER_64.exists():
        log("ERROR", "Workers nao encontrados. Rode build_hybrid.py primeiro.")
        return 1

    csv_path = RESULTS / f"hybrid_engine_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    log("INFO", f"Iniciando teste da Hybrid Engine. CSV: {csv_path}")

    with open(csv_path, "w", newline="", encoding="utf-8") as f_csv:
        writer = csv.writer(f_csv)
        writer.writerow(["m_nos", "bits", "rep", "wall_ms", "checksum", "valid", "notes"])

        # --- Teste 32 bits ---
        log("INFO", "Iniciando engine 32 bits...")
        engine32 = HybridEngine(WORKER_32, SHM_PATH, SHM_SIZE)
        engine32.start()
        
        for m_nos in TAMANHOS:
            log("INFO", f"32 bits | m_nos={m_nos}")
            # Warmup
            for _ in range(WARMUP):
                engine32.execute(FUNC_PTR_HEAVY, m_nos, N_PASSES)
            
            # Medição
            for rep in range(1, REP + 1):
                t0 = time.perf_counter()
                resp = engine32.execute(FUNC_PTR_HEAVY, m_nos, N_PASSES)
                t1 = time.perf_counter()
                
                wall_ms = (t1 - t0) * 1000
                checksum = f"0x{resp['checksum']:016x}" if resp['status'] == 0 else "0x0"
                valid = resp['status'] == 0
                
                writer.writerow([m_nos, "32", rep, f"{wall_ms:.2f}", checksum, valid, ""])
                
        engine32.stop()
        log("INFO", "Engine 32 bits finalizada.")

        # --- Teste 64 bits ---
        log("INFO", "Iniciando engine 64 bits...")
        engine64 = HybridEngine(WORKER_64, SHM_PATH, SHM_SIZE)
        engine64.start()
        
        for m_nos in TAMANHOS:
            log("INFO", f"64 bits | m_nos={m_nos}")
            for _ in range(WARMUP):
                engine64.execute(FUNC_PTR_HEAVY, m_nos, N_PASSES)
            
            for rep in range(1, REP + 1):
                t0 = time.perf_counter()
                resp = engine64.execute(FUNC_PTR_HEAVY, m_nos, N_PASSES)
                t1 = time.perf_counter()
                
                wall_ms = (t1 - t0) * 1000
                checksum = f"0x{resp['checksum']:016x}" if resp['status'] == 0 else "0x0"
                valid = resp['status'] == 0
                
                writer.writerow([m_nos, "64", rep, f"{wall_ms:.2f}", checksum, valid, ""])
                
        engine64.stop()
        log("INFO", "Engine 64 bits finalizada.")

    log("INFO", f"Teste concluido. Resultados salvos em {csv_path}")
    gerar_relatorio(csv_path, RESULTS / f"hybrid_engine_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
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
        f.write("# Relatório de Teste da Hybrid Engine (mmap)\n\n")
        f.write(f"*Gerado em {csv_path.name}*\n\n")
        f.write("## 1. Wall Time (ms)\n\n")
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
        
        f.write("\n## 2. Comparação com o Modelo de Pipes (Fase 6.3)\n\n")
        f.write("| M_NOS | Pipes 32 (ms) | mmap 32 (ms) | Ganho (Pipes/mmap) |\n")
        f.write("|---|---|---|---|\n")
        # Dados da Fase 6.3 (medianas)
        pipes_32 = {100_000: 62.15, 1_000_000: 400.75, 10_000_000: 3665.02}
        for m_nos in TAMANHOS:
            t_mmap = grupos.get((m_nos, "32"))
            m_mmap = statistics.median(t_mmap) if t_mmap else None
            m_pipe = pipes_32.get(m_nos)
            if m_mmap and m_pipe:
                ganho = m_pipe / m_mmap
                f.write(f"| {m_nos} | {m_pipe:.2f} | {m_mmap:.2f} | {ganho:.2f}x |\n")
        
        f.write("\n## 3. Conclusão\n")
        f.write("A engine com mmap deve apresentar um ganho sobre o modelo de pipes, especialmente em tamanhos menores, ")
        f.write("onde o overhead fixo do pipe é proporcionalmente maior. O ganho absoluto em wall time valida a escolha do mmap.\n")

if __name__ == "__main__":
    sys.exit(main())
