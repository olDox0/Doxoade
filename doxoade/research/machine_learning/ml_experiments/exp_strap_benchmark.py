# doxoade/research/machine_learning/ml_experiments/exp_strap_benchmark.py
"""
Benchmark Comparativo: NumPy vs C Otimizado vs STRAP Python
Com profiling detalhado e métricas de qualidade.

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-29
"""
import sys
import time
import numpy as np
from pathlib import Path
from typing import Dict, Tuple

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

try:
    import psutil
    def get_ram_mb():
        return psutil.Process().memory_info().rss / 1024 / 1024
except ImportError:
    def get_ram_mb():
        return 0.0


# ============================================================================
# IMPLEMENTAÇÃO NUMPY (Referência)
# ============================================================================

def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))


def backward_numpy(
    grad_h: np.ndarray,
    x: np.ndarray,
    h_prev: np.ndarray,
    z: np.ndarray,
    r: np.ndarray,
    h_tilde: np.ndarray,
    W_z: np.ndarray,
    W_r: np.ndarray,
    W_h: np.ndarray,
) -> Dict[str, np.ndarray]:
    """Backward pass em NumPy (referência)."""
    batch_size, hidden_size = grad_h.shape
    input_size = x.shape[1]
    concat_dim = input_size + hidden_size
    inv_batch = 1.0 / batch_size
    
    # Gradiente através de h_next
    grad_z = grad_h * (h_tilde - h_prev) * z * (1 - z)
    grad_h_tilde = grad_h * z * (1 - h_tilde ** 2)
    grad_h_prev_direct = grad_h * (1 - z)
    
    # Gradiente através de h_tilde
    concat_h = np.hstack([r * h_prev, x])
    grad_concat_h = grad_h_tilde @ W_h.T
    dW_h = concat_h.T @ grad_h_tilde * inv_batch
    db_h = np.mean(grad_h_tilde, axis=0)
    
    # Gradiente através de concat_h
    grad_r = grad_concat_h[:, :hidden_size] * h_prev * r * (1 - r)
    grad_h_prev_from_r = grad_concat_h[:, :hidden_size] * r
    grad_x_from_h = grad_concat_h[:, hidden_size:]
    
    # Gradiente através de r
    concat = np.hstack([h_prev, x])
    grad_concat_from_r = grad_r @ W_r.T
    dW_r = concat.T @ grad_r * inv_batch
    db_r = np.mean(grad_r, axis=0)
    
    # Gradiente através de z
    grad_concat_from_z = grad_z @ W_z.T
    dW_z = concat.T @ grad_z * inv_batch
    db_z = np.mean(grad_z, axis=0)
    
    # Gradientes finais
    grad_concat = grad_concat_from_r + grad_concat_from_z
    grad_x = grad_x_from_h + grad_concat[:, hidden_size:]
    grad_h_prev = grad_h_prev_direct + grad_h_prev_from_r + grad_concat[:, :hidden_size]
    
    return {
        'grad_x': grad_x,
        'grad_h_prev': grad_h_prev,
        'dW_z': dW_z, 'dW_r': dW_r, 'dW_h': dW_h,
        'db_z': db_z, 'db_r': db_r, 'db_h': db_h,
    }


# ============================================================================
# BENCHMARK
# ============================================================================

def benchmark_backward(n_iterations: int = 100):
    """Compara NumPy vs C Otimizado vs STRAP Python."""
    print("\n" + "=" * 70)
    print("🚀 BENCHMARK COMPARATIVO: NumPy vs C Otimizado vs STRAP Python")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    print(f"  Iterações: {n_iterations}")
    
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
    z = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32))
    r = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
    weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
    
    results = {}
    
    # =========================================================================
    # 1. NumPy (Referência)
    # =========================================================================
    print("\n[1/3] NumPy (Referência)")
    print("-" * 70)
    
    ram_before = get_ram_mb()
    t0 = time.perf_counter()
    
    for _ in range(n_iterations):
        numpy_grads = backward_numpy(grad_h, x, h_prev, z, r, h_tilde, W_z, W_r, W_h)
    
    t1 = time.perf_counter()
    ram_after = get_ram_mb()
    
    numpy_time = (t1 - t0) * 1000
    numpy_throughput = n_iterations / (numpy_time / 1000)
    
    print(f"  Tempo total: {numpy_time:.2f}ms")
    print(f"  Tempo/iter: {numpy_time/n_iterations:.4f}ms")
    print(f"  Throughput: {numpy_throughput:.2f} iter/s")
    print(f"  RAM delta: {ram_after - ram_before:.2f}MB")
    
    results['numpy'] = {
        'time_ms': numpy_time,
        'time_per_iter_ms': numpy_time / n_iterations,
        'throughput': numpy_throughput,
        'ram_delta_mb': ram_after - ram_before,
        'dW_z': numpy_grads['dW_z'],
        'dW_r': numpy_grads['dW_r'],
        'dW_h': numpy_grads['dW_h'],
    }
    
    # =========================================================================
    # 2. C Otimizado (gru_c_optimized.py)
    # =========================================================================
    print("\n[2/3] C Otimizado (gru_c_optimized.py)")
    print("-" * 70)
    
    try:
        from doxoade.research.machine_learning.native.gru_c_optimized import (
            is_c_optimized_available, gru_cell_backward_optimized
        )
        
        if not is_c_optimized_available():
            print("  [SKIP] Backend C não disponível")
            results['c_optimized'] = None
        else:
            ram_before = get_ram_mb()
            t0 = time.perf_counter()
            
            for _ in range(n_iterations):
                grad_x, grad_h_prev, c_grads = gru_cell_backward_optimized(grad_h, cache, weights)
            
            t1 = time.perf_counter()
            ram_after = get_ram_mb()
            
            c_time = (t1 - t0) * 1000
            c_throughput = n_iterations / (c_time / 1000)
            
            print(f"  Tempo total: {c_time:.2f}ms")
            print(f"  Tempo/iter: {c_time/n_iterations:.4f}ms")
            print(f"  Throughput: {c_throughput:.2f} iter/s")
            print(f"  RAM delta: {ram_after - ram_before:.2f}MB")
            
            results['c_optimized'] = {
                'time_ms': c_time,
                'time_per_iter_ms': c_time / n_iterations,
                'throughput': c_throughput,
                'ram_delta_mb': ram_after - ram_before,
                'dW_z': c_grads['dW_z'],
                'dW_r': c_grads['dW_r'],
                'dW_h': c_grads['dW_h'],
            }
    except Exception as e:
        print(f"  [ER] Falha: {e}")
        import traceback
        traceback.print_exc()
        results['c_optimized'] = None
    
    # =========================================================================
    # 3. STRAP Python (threading + queue + ctypes + Buffer Pool)
    # =========================================================================
    print("\n[3/3] STRAP Python (threading + queue + ctypes + Buffer Pool)")
    print("-" * 70)
    
    try:
        from doxoade.research.machine_learning.native.gru_strap_python import (
            is_strap_available, GRUSTRAP
        )
        
        if not is_strap_available():
            print("  [SKIP] STRAP Python não disponível")
            results['strap_python'] = None
        else:
            strap = GRUSTRAP(max_queue_size=16)
            strap.start()
            
            ram_before = get_ram_mb()
            t0 = time.perf_counter()
            
            for _ in range(n_iterations):
                task = strap.create_task(grad_h, cache, weights)
                strap.submit(task)
            
            strap.wait_all()
            
            t1 = time.perf_counter()
            ram_after = get_ram_mb()
            
            strap_time = (t1 - t0) * 1000
            strap_throughput = n_iterations / (strap_time / 1000)
            
            print(f"  Tempo total: {strap_time:.2f}ms")
            print(f"  Tempo/iter: {strap_time/n_iterations:.4f}ms")
            print(f"  Throughput: {strap_throughput:.2f} iter/s")
            print(f"  RAM delta: {ram_after - ram_before:.2f}MB")
            print(f"  Stats: {strap.get_stats()}")
            
            # Obter buffers reutilizados (nova API)
            buffers = strap.get_last_buffers(batch_size, input_size, hidden_size)
            
            results['strap_python'] = {
                'time_ms': strap_time,
                'time_per_iter_ms': strap_time / n_iterations,
                'throughput': strap_throughput,
                'ram_delta_mb': ram_after - ram_before,
                'dW_z': buffers['dW_z'].copy(),
                'dW_r': buffers['dW_r'].copy(),
                'dW_h': buffers['dW_h'].copy(),
            }
            
            strap.shutdown()
    except Exception as e:
        print(f"  [ER] Falha: {e}")
        import traceback
        traceback.print_exc()
        results['strap_python'] = None
    
    # =========================================================================
    # VALIDAÇÃO NUMÉRICA
    # =========================================================================
    print("\n" + "=" * 70)
    print("[VALIDAÇÃO NUMÉRICA]")
    print("=" * 70)
    
    tolerance = 1e-5
    all_ok = True
    
    if results['c_optimized']:
        max_diff_dW_z = np.max(np.abs(results['c_optimized']['dW_z'] - results['numpy']['dW_z']))
        max_diff_dW_r = np.max(np.abs(results['c_optimized']['dW_r'] - results['numpy']['dW_r']))
        max_diff_dW_h = np.max(np.abs(results['c_optimized']['dW_h'] - results['numpy']['dW_h']))
        
        print(f"\n  C Otimizado vs NumPy:")
        print(f"    Max diff dW_z: {max_diff_dW_z:.2e}  {'✓' if max_diff_dW_z < tolerance else '✗'}")
        print(f"    Max diff dW_r: {max_diff_dW_r:.2e}  {'✓' if max_diff_dW_r < tolerance else '✗'}")
        print(f"    Max diff dW_h: {max_diff_dW_h:.2e}  {'✓' if max_diff_dW_h < tolerance else '✗'}")
        
        if max_diff_dW_z >= tolerance or max_diff_dW_r >= tolerance or max_diff_dW_h >= tolerance:
            all_ok = False
    
    if results['strap_python']:
        max_diff_dW_z = np.max(np.abs(results['strap_python']['dW_z'] - results['numpy']['dW_z']))
        max_diff_dW_r = np.max(np.abs(results['strap_python']['dW_r'] - results['numpy']['dW_r']))
        max_diff_dW_h = np.max(np.abs(results['strap_python']['dW_h'] - results['numpy']['dW_h']))
        
        print(f"\n  STRAP Python vs NumPy:")
        print(f"    Max diff dW_z: {max_diff_dW_z:.2e}  {'✓' if max_diff_dW_z < tolerance else '✗'}")
        print(f"    Max diff dW_r: {max_diff_dW_r:.2e}  {'✓' if max_diff_dW_r < tolerance else '✗'}")
        print(f"    Max diff dW_h: {max_diff_dW_h:.2e}  {'✓' if max_diff_dW_h < tolerance else '✗'}")
        
        if max_diff_dW_z >= tolerance or max_diff_dW_r >= tolerance or max_diff_dW_h >= tolerance:
            all_ok = False
    
    # =========================================================================
    # RESUMO
    # =========================================================================
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    
    print(f"\n  {'Implementação':<25} {'Tempo/iter':<15} {'Throughput':<15} {'Speedup':<10}")
    print(f"  {'-'*65}")
    print(f"  {'NumPy':<25} {results['numpy']['time_per_iter_ms']:<15.4f} {results['numpy']['throughput']:<15.2f} {'1.00x':<10}")
    
    if results['c_optimized']:
        speedup = results['numpy']['time_ms'] / results['c_optimized']['time_ms']
        print(f"  {'C Otimizado':<25} {results['c_optimized']['time_per_iter_ms']:<15.4f} {results['c_optimized']['throughput']:<15.2f} {speedup:<10.2f}x")
    
    if results['strap_python']:
        speedup = results['numpy']['time_ms'] / results['strap_python']['time_ms']
        print(f"  {'STRAP Python':<25} {results['strap_python']['time_per_iter_ms']:<15.4f} {results['strap_python']['throughput']:<15.2f} {speedup:<10.2f}x")
    
    print("\n" + "=" * 70)
    if all_ok:
        print("✅ VALIDAÇÃO NUMÉRICA PASSEI (tolerância < 1e-5)")
    else:
        print("✗ VALIDAÇÃO NUMÉRICA FALHOU")
    print("=" * 70 + "\n")
    
    return results


if __name__ == "__main__":
    benchmark_backward(n_iterations=100)
