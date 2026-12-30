# doxoade/research/machine_learning/ml_experiments/exp_gc_benchmark.py
"""
Benchmark Comparativo: GC Buffer Pool vs NumPy (np.zeros)

Objetivo: Medir o overhead de alocação de buffers temporários em loops críticos de ML.
Métricas:
  - Tempo de alocação (ms/call)
  - Throughput (allocs/s)
  - RAM utilizada
  - Overhead vs NumPy

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-28
"""
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    class MockProcess:
        def memory_info(self):
            class Info:
                rss = 0
            return Info()
    class MockPsutil:
        @staticmethod
        def Process():
            return MockProcess()
    psutil = MockPsutil()


def get_ram_mb() -> float:
    """Retorna RAM atual em MB."""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024


def benchmark_numpy_zeros(n_iterations: int = 1000, buffer_size: int = 1024 * 1024):
    """Benchmark de np.zeros (baseline NumPy)."""
    print(f"\n[TESTE 1] NumPy np.zeros ({n_iterations} iterações, {buffer_size} bytes cada)")
    print("-" * 70)
    
    ram_before = get_ram_mb()
    
    t0 = time.perf_counter()
    for _ in range(n_iterations):
        buffer = np.zeros(buffer_size, dtype=np.float32)
    t1 = time.perf_counter()
    
    ram_after = get_ram_mb()
    
    elapsed_ms = (t1 - t0) * 1000
    throughput = n_iterations / (elapsed_ms / 1000)
    
    print(f"  Tempo total: {elapsed_ms:.2f}ms")
    print(f"  Tempo por alocação: {elapsed_ms/n_iterations:.4f}ms")
    print(f"  Throughput: {throughput:.2f} allocs/s")
    print(f"  RAM antes: {ram_before:.1f}MB")
    print(f"  RAM depois: {ram_after:.1f}MB")
    print(f"  Delta RAM: {ram_after - ram_before:.2f}MB")
    
    return {
        'time_ms': elapsed_ms,
        'time_per_alloc_ms': elapsed_ms / n_iterations,
        'throughput': throughput,
        'ram_delta_mb': ram_after - ram_before,
    }


def benchmark_gc_buffer_pool(n_iterations: int = 1000, buffer_size: int = 1024 * 1024):
    """Benchmark do GC Buffer Pool."""
    print(f"\n[TESTE 2] GC Buffer Pool ({n_iterations} iterações, {buffer_size} bytes cada)")
    print("-" * 70)
    
    try:
        from doxoade.research.machine_learning.native.gc_buffer_pool import (
            is_gc_available, GCBufferPool
        )
        
        if not is_gc_available():
            print("  [SKIP] GC Buffer Pool não disponível")
            return None
        
        # Criar pool com tamanho adequado
        pool_size = buffer_size * n_iterations * 2  # 2x para margem de segurança
        pool = GCBufferPool(pool_size=pool_size, max_buffers=n_iterations)
        
        ram_before = get_ram_mb()
        
        t0 = time.perf_counter()
        for _ in range(n_iterations):
            ptr = pool.alloc(buffer_size)
            pool.free(ptr)
        t1 = time.perf_counter()
        
        ram_after = get_ram_mb()
        
        elapsed_ms = (t1 - t0) * 1000
        throughput = n_iterations / (elapsed_ms / 1000)
        
        print(f"  Tempo total: {elapsed_ms:.2f}ms")
        print(f"  Tempo por alocação: {elapsed_ms/n_iterations:.4f}ms")
        print(f"  Throughput: {throughput:.2f} allocs/s")
        print(f"  RAM antes: {ram_before:.1f}MB")
        print(f"  RAM depois: {ram_after:.1f}MB")
        print(f"  Delta RAM: {ram_after - ram_before:.2f}MB")
        
        # Estatísticas do pool
        stats = pool.get_stats()
        print(f"  Estatísticas: {stats}")
        
        return {
            'time_ms': elapsed_ms,
            'time_per_alloc_ms': elapsed_ms / n_iterations,
            'throughput': throughput,
            'ram_delta_mb': ram_after - ram_before,
        }
        
    except Exception as e:
        print(f"  [ER] Falha no benchmark GC: {e}")
        return None


def benchmark_real_world_scenario():
    """Benchmark de cenário real: GRU backward com buffers temporários."""
    print(f"\n[TESTE 3] Cenário Real: GRU Backward (buffers temporários)")
    print("-" * 70)
    
    # Dimensões típicas do GRU
    batch_size = 8
    hidden_size = 64
    input_size = 230
    concat_dim = input_size + hidden_size
    
    # Buffers temporários do GRU backward
    buffer_specs = [
        ('grad_z', (batch_size, hidden_size)),
        ('grad_h_tilde', (batch_size, hidden_size)),
        ('grad_r', (batch_size, hidden_size)),
        ('grad_concat', (batch_size, concat_dim)),
        ('grad_concat_h', (batch_size, concat_dim)),
        ('concat_h', (batch_size, concat_dim)),
        ('concat', (batch_size, concat_dim)),
    ]
    
    n_iterations = 100
    
    # Baseline NumPy
    print("\n  [NumPy] Alocando buffers temporários...")
    ram_before = get_ram_mb()
    t0 = time.perf_counter()
    for _ in range(n_iterations):
        buffers = {name: np.zeros(shape, dtype=np.float32) for name, shape in buffer_specs}
    t1 = time.perf_counter()
    ram_after = get_ram_mb()
    
    numpy_time = (t1 - t0) * 1000
    numpy_ram = ram_after - ram_before
    
    print(f"    Tempo: {numpy_time:.2f}ms ({numpy_time/n_iterations:.4f}ms/iter)")
    print(f"    RAM delta: {numpy_ram:.2f}MB")
    
    # GC Buffer Pool
    try:
        from doxoade.research.machine_learning.native.gc_buffer_pool import (
            is_gc_available, GCBufferPool
        )
        
        if not is_gc_available():
            print("\n  [SKIP] GC Buffer Pool não disponível")
            return None
        
        print("\n  [GC] Alocando buffers temporários...")
        pool = GCBufferPool(pool_size=64 * 1024 * 1024, max_buffers=1000)
        
        ram_before = get_ram_mb()
        t0 = time.perf_counter()
        for _ in range(n_iterations):
            buffers = {}
            for name, shape in buffer_specs:
                size = np.prod(shape) * 4  # float32 = 4 bytes
                ptr = pool.alloc(size)
                buffers[name] = ptr
            # Liberar todos
            for ptr in buffers.values():
                pool.free(ptr)
        t1 = time.perf_counter()
        ram_after = get_ram_mb()
        
        gc_time = (t1 - t0) * 1000
        gc_ram = ram_after - ram_before
        
        print(f"    Tempo: {gc_time:.2f}ms ({gc_time/n_iterations:.4f}ms/iter)")
        print(f"    RAM delta: {gc_ram:.2f}MB")
        
        speedup = numpy_time / gc_time if gc_time > 0 else 1.0
        
        return {
            'numpy_time_ms': numpy_time,
            'gc_time_ms': gc_time,
            'speedup': speedup,
            'numpy_ram_mb': numpy_ram,
            'gc_ram_mb': gc_ram,
        }
        
    except Exception as e:
        print(f"\n  [ER] Falha no benchmark GC: {e}")
        return None


def main():
    """Executa benchmarks comparativos."""
    print("\n" + "=" * 70)
    print("🚀 BENCHMARK COMPARATIVO: GC Buffer Pool vs NumPy")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    results = {}
    
    # Teste 1: NumPy zeros
    results['numpy'] = benchmark_numpy_zeros(n_iterations=1000, buffer_size=1024 * 1024)
    
    # Teste 2: GC Buffer Pool
    results['gc'] = benchmark_gc_buffer_pool(n_iterations=1000, buffer_size=1024 * 1024)
    
    # Teste 3: Cenário real
    results['real_world'] = benchmark_real_world_scenario()
    
    # Resumo
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    
    if results['gc']:
        speedup = results['numpy']['time_ms'] / results['gc']['time_ms']
        print(f"\n  NumPy np.zeros:")
        print(f"    Tempo: {results['numpy']['time_ms']:.2f}ms")
        print(f"    Throughput: {results['numpy']['throughput']:.2f} allocs/s")
        
        print(f"\n  GC Buffer Pool:")
        print(f"    Tempo: {results['gc']['time_ms']:.2f}ms")
        print(f"    Throughput: {results['gc']['throughput']:.2f} allocs/s")
        
        print(f"\n  Speedup: {speedup:.2f}x")
        
        if speedup > 2.0:
            print("  ✅ GC é significativamente mais rápido")
        elif speedup > 1.2:
            print("  ⚠ GC é moderadamente mais rápido")
        else:
            print("  ✗ GC não traz ganho significativo")
    
    if results['real_world']:
        print(f"\n  Cenário Real (GRU Backward):")
        print(f"    NumPy: {results['real_world']['numpy_time_ms']:.2f}ms")
        print(f"    GC: {results['real_world']['gc_time_ms']:.2f}ms")
        print(f"    Speedup: {results['real_world']['speedup']:.2f}x")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
