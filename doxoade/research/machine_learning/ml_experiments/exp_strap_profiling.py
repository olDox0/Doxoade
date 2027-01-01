# doxoade/research/machine_learning/ml_experiments/exp_strap_profiling.py
"""
Profiling Detalhado: Decomposição do Tempo em Cada Etapa
Objetivo: Identificar ONDE está o gargalo para otimização direcionada.

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-29
"""
import sys
import time
import cProfile
import pstats
import numpy as np
from pathlib import Path
from typing import Dict, Tuple
from collections import defaultdict

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


class ProfilingTimer:
    """Timer para medições detalhadas."""
    def __init__(self):
        self.timings = defaultdict(list)
    
    def measure(self, name: str):
        """Decorator para medir tempo de função."""
        def decorator(func):
            def wrapper(*args, **kwargs):
                t0 = time.perf_counter()
                result = func(*args, **kwargs)
                t1 = time.perf_counter()
                self.timings[name].append((t1 - t0) * 1000)  # ms
                return result
            return wrapper
        return decorator
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas de tempo."""
        stats = {}
        for name, times in self.timings.items():
            stats[name] = {
                'count': len(times),
                'total_ms': sum(times),
                'avg_ms': sum(times) / len(times) if times else 0,
                'min_ms': min(times) if times else 0,
                'max_ms': max(times) if times else 0,
                'p50_ms': np.percentile(times, 50) if times else 0,
                'p95_ms': np.percentile(times, 95) if times else 0,
                'p99_ms': np.percentile(times, 99) if times else 0,
            }
        return stats


def profile_c_optimized(n_iterations: int = 100):
    """Profiling detalhado do C Otimizado."""
    print("\n" + "=" * 70)
    print("🔬 PROFILING: C Otimizado (gru_c_optimized.py)")
    print("=" * 70)
    
    from doxoade.research.machine_learning.native.gru_c_optimized import (
        is_c_optimized_available, gru_cell_backward_optimized, ensure_contiguous
    )
    
    if not is_c_optimized_available():
        print("[SKIP] Backend C não disponível")
        return None
    
    # Dimensões
    batch_size = 8
    input_size = 32
    hidden_size = 64
    concat_dim = input_size + hidden_size
    
    # Dados sintéticos
    np.random.seed(42)
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
    z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
    weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
    
    profiler = ProfilingTimer()
    
    # Medir cada etapa
    @profiler.measure('ensure_contiguous')
    def measure_ensure_contiguous():
        grad_h_c = ensure_contiguous(grad_h)
        x_c = ensure_contiguous(x)
        h_prev_c = ensure_contiguous(h_prev)
        z_c = ensure_contiguous(z)
        r_c = ensure_contiguous(r)
        h_tilde_c = ensure_contiguous(h_tilde)
        W_z_c = ensure_contiguous(W_z)
        W_r_c = ensure_contiguous(W_r)
        W_h_c = ensure_contiguous(W_h)
        return (grad_h_c, x_c, h_prev_c, z_c, r_c, h_tilde_c, W_z_c, W_r_c, W_h_c)
    
    @profiler.measure('gru_cell_backward_optimized')
    def measure_backward(grad_h_c, x_c, h_prev_c, z_c, r_c, h_tilde_c, W_z_c, W_r_c, W_h_c):
        cache_c = {'x': x_c, 'h_prev': h_prev_c, 'z': z_c, 'r': r_c, 'h_tilde': h_tilde_c}
        weights_c = {'W_z': W_z_c, 'W_r': W_r_c, 'W_h': W_h_c}
        return gru_cell_backward_optimized(grad_h_c, cache_c, weights_c)
    
    # Executar profiling
    for i in range(n_iterations):
        # Etapa 1: ensure_contiguous
        arrays = measure_ensure_contiguous()
        
        # Etapa 2: backward
        result = measure_backward(*arrays)
    
    # Estatísticas
    stats = profiler.get_stats()
    
    print(f"\n  {'Etapa':<30} {'Total':<10} {'Avg':<10} {'P50':<10} {'P95':<10} {'P99':<10}")
    print(f"  {'-'*80}")
    
    for name, s in stats.items():
        print(f"  {name:<30} {s['total_ms']:<10.2f} {s['avg_ms']:<10.4f} "
              f"{s['p50_ms']:<10.4f} {s['p95_ms']:<10.4f} {s['p99_ms']:<10.4f}")
    
    # Calcular percentuais
    total_time = sum(s['total_ms'] for s in stats.values())
    print(f"\n  {'Etapa':<30} {'% do Total':<15}")
    print(f"  {'-'*45}")
    for name, s in stats.items():
        pct = (s['total_ms'] / total_time) * 100
        print(f"  {name:<30} {pct:<15.1f}%")
    
    return stats


def profile_strap_python(n_iterations: int = 100):
    """Profiling detalhado do STRAP Python."""
    print("\n" + "=" * 70)
    print("🔬 PROFILING: STRAP Python (threading + queue + ctypes)")
    print("=" * 70)
    
    from doxoade.research.machine_learning.native.gru_strap_python import (
        is_strap_available, GRUSTRAP
    )
    
    if not is_strap_available():
        print("[SKIP] STRAP Python não disponível")
        return None
    
    # Dimensões
    batch_size = 8
    input_size = 32
    hidden_size = 64
    concat_dim = input_size + hidden_size
    
    # Dados sintéticos
    np.random.seed(42)
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
    z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
    weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
    
    strap = GRUSTRAP(max_queue_size=16)
    strap.start()
    
    profiler = ProfilingTimer()
    
    # Medir cada etapa
    @profiler.measure('create_task')
    def measure_create_task():
        return strap.create_task(grad_h, cache, weights)
    
    @profiler.measure('submit')
    def measure_submit(task):
        strap.submit(task)
    
    @profiler.measure('wait_all')
    def measure_wait_all():
        strap.wait_all()
    
    # Executar profiling
    tasks = []
    for i in range(n_iterations):
        # Etapa 1: create_task
        task = measure_create_task()
        tasks.append(task)
        
        # Etapa 2: submit
        measure_submit(task)
    
    # Etapa 3: wait_all (uma vez no final)
    measure_wait_all()
    
    # Estatísticas
    stats = profiler.get_stats()
    
    print(f"\n  {'Etapa':<30} {'Total':<10} {'Avg':<10} {'P50':<10} {'P95':<10} {'P99':<10}")
    print(f"  {'-'*80}")
    
    for name, s in stats.items():
        print(f"  {name:<30} {s['total_ms']:<10.2f} {s['avg_ms']:<10.4f} "
              f"{s['p50_ms']:<10.4f} {s['p95_ms']:<10.4f} {s['p99_ms']:<10.4f}")
    
    # Calcular percentuais
    total_time = sum(s['total_ms'] for s in stats.values())
    print(f"\n  {'Etapa':<30} {'% do Total':<15}")
    print(f"  {'-'*45}")
    for name, s in stats.items():
        pct = (s['total_ms'] / total_time) * 100
        print(f"  {name:<30} {pct:<15.1f}%")
    
    strap.shutdown()
    
    return stats


def profile_with_cprofile(n_iterations: int = 100):
    """Profiling com cProfile para identificar funções mais caras."""
    print("\n" + "=" * 70)
    print("🔬 PROFILING: cProfile (funções mais caras)")
    print("=" * 70)
    
    from doxoade.research.machine_learning.native.gru_strap_python import (
        is_strap_available, GRUSTRAP
    )
    
    if not is_strap_available():
        print("[SKIP] STRAP Python não disponível")
        return
    
    # Dimensões
    batch_size = 8
    input_size = 32
    hidden_size = 64
    concat_dim = input_size + hidden_size
    
    # Dados sintéticos
    np.random.seed(42)
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
    z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
    weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
    
    strap = GRUSTRAP(max_queue_size=16)
    strap.start()
    
    def run_benchmark():
        tasks = []
        for i in range(n_iterations):
            task = strap.create_task(grad_h, cache, weights)
            strap.submit(task)
            tasks.append(task)
        strap.wait_all()
        return tasks
    
    # Executar com cProfile
    profiler = cProfile.Profile()
    profiler.enable()
    tasks = run_benchmark()
    profiler.disable()
    
    # Imprimir estatísticas
    print("\n  Top 20 funções mais caras:")
    print(f"  {'-'*100}")
    
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative')
    stats.print_stats(20)
    
    strap.shutdown()


def main():
    """Executa profiling completo."""
    print("\n" + "=" * 70)
    print("🔬 PROFILING DETALHADO: Decomposição do Tempo")
    print("=" * 70)
    
    n_iterations = 100
    
    # Profiling 1: C Otimizado
    c_stats = profile_c_optimized(n_iterations)
    
    # Profiling 2: STRAP Python
    strap_stats = profile_strap_python(n_iterations)
    
    # Profiling 3: cProfile
    profile_with_cprofile(n_iterations)
    
    # Análise
    print("\n" + "=" * 70)
    print("[ANÁLISE E RECOMENDAÇÕES]")
    print("=" * 70)
    
    if c_stats:
        ensure_pct = (c_stats['ensure_contiguous']['total_ms'] / 
                      sum(s['total_ms'] for s in c_stats.values())) * 100
        backward_pct = (c_stats['gru_cell_backward_optimized']['total_ms'] / 
                        sum(s['total_ms'] for s in c_stats.values())) * 100
        
        print(f"\n  C Otimizado:")
        print(f"    ensure_contiguous: {ensure_pct:.1f}% do tempo")
        print(f"    backward: {backward_pct:.1f}% do tempo")
        
        if ensure_pct > 30:
            print(f"    ⚠ GARGALO: ensure_contiguous ({ensure_pct:.1f}%)")
            print(f"      → Otimização: cache de arrays contíguos")
        if backward_pct > 70:
            print(f"    ✓ OK: backward é o gargalo esperado ({backward_pct:.1f}%)")
    
    if strap_stats:
        create_pct = (strap_stats['create_task']['total_ms'] / 
                      sum(s['total_ms'] for s in strap_stats.values())) * 100
        submit_pct = (strap_stats['submit']['total_ms'] / 
                      sum(s['total_ms'] for s in strap_stats.values())) * 100
        wait_pct = (strap_stats['wait_all']['total_ms'] / 
                    sum(s['total_ms'] for s in strap_stats.values())) * 100
        
        print(f"\n  STRAP Python:")
        print(f"    create_task: {create_pct:.1f}% do tempo")
        print(f"    submit: {submit_pct:.1f}% do tempo")
        print(f"    wait_all: {wait_pct:.1f}% do tempo")
        
        if create_pct > 50:
            print(f"    ⚠ GARGALO: create_task ({create_pct:.1f}%)")
            print(f"      → Otimização: reutilizar buffers de output")
        if submit_pct > 30:
            print(f"    ⚠ GARGALO: submit ({submit_pct:.1f}%)")
            print(f"      → Otimização: reduzir cópias de dados")
        if wait_pct > 50:
            print(f"    ⚠ GARGALO: wait_all ({wait_pct:.1f}%)")
            print(f"      → Otimização: consumer thread está lento")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
