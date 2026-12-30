# doxoade/research/machine_learning/ml_experiments/exp_hermes_benchmark.py
"""
Benchmark: print() vs echout() (Hermes Async)
Objetivo: Quantificar o overhead de I/O síncrono vs assíncrono
"""
import sys
import time
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

def benchmark_print(n_iterations: int = 1000):
    """Benchmark de print() síncrono."""
    t0 = time.perf_counter()
    for i in range(n_iterations):
        print(f"[INFO] Batch {i}/1000 | loss=5.43 | RAM=33.5MB", end='\r')
    t1 = time.perf_counter()
    return (t1 - t0) * 1000  # ms

def benchmark_echout(n_iterations: int = 1000):
    """Benchmark de echout() assíncrono."""
    try:
        from doxoade.tools.hermes_systems.async_echo import echout
        
        t0 = time.perf_counter()
        for i in range(n_iterations):
            echout(f"[INFO] Batch {i}/1000 | loss=5.43 | RAM=33.5MB", level='info')
        t1 = time.perf_counter()
        return (t1 - t0) * 1000  # ms
    except ImportError:
        print("  ✗ Hermes async_echo não disponível")
        return None

def main():
    print("=" * 70)
    print("🚀 BENCHMARK: print() vs echout() (Hermes Async)")
    print("=" * 70)
    
    n_iterations = 1000
    
    print(f"\n[1/2] Benchmark print() síncrono ({n_iterations} iterações)...")
    time_print = benchmark_print(n_iterations)
    print(f"  Tempo total: {time_print:.2f}ms")
    print(f"  Tempo por chamada: {time_print/n_iterations:.4f}ms")
    
    print(f"\n[2/2] Benchmark echout() assíncrono ({n_iterations} iterações)...")
    time_echout = benchmark_echout(n_iterations)
    
    if time_echout:
        print(f"  Tempo total: {time_echout:.2f}ms")
        print(f"  Tempo por chamada: {time_echout/n_iterations:.4f}ms")
        
        speedup = time_print / time_echout
        print(f"\n  Speedup: {speedup:.2f}x")
        
        if speedup > 2.0:
            print("  ✅ Hermes é significativamente mais rápido")
        elif speedup > 1.2:
            print("  ⚠ Hermes é moderadamente mais rápido")
        else:
            print("  ✗ Hermes não traz ganho significativo")
    else:
        print("  ✗ Não foi possível benchmarkar echout()")
    
    print("\n" + "=" * 70)
    print("📊 IMPACTO NO TREINO GRU:")
    print("=" * 70)
    
    # Estimar impacto no treino real
    batches_per_epoch = 4880
    prints_per_batch = 20  # estimativa
    
    total_prints = batches_per_epoch * prints_per_batch
    
    overhead_print_s = (total_prints * time_print / n_iterations) / 1000
    overhead_echout_s = (total_prints * time_echout / n_iterations) / 1000 if time_echout else 0
    
    print(f"  Prints por epoch: {total_prints:,}")
    print(f"  Overhead print(): {overhead_print_s:.1f}s por epoch")
    print(f"  Overhead echout(): {overhead_echout_s:.1f}s por epoch")
    print(f"  Economia: {overhead_print_s - overhead_echout_s:.1f}s por epoch")

if __name__ == "__main__":
    main()
