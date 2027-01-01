# test_softmax_c.py
# Teste e benchmark do softmax em C vs NumPy
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Importar SEM reatribuir o nome
from doxoade.research.machine_learning.ml_core.from_scratch.c_softmax import softmax_wrapper as sw


def test_softmax_correctness():
    """Testa se o softmax em C produz os mesmos resultados que o NumPy."""
    print("\n" + "=" * 80)
    print("TESTE: Corretude do Softmax C vs NumPy")
    print("=" * 80)
    
    if not sw.HAS_C_SOFTMAX:
        print("\n[!] Biblioteca C não disponível")
        print("Compilando via metalcraft...")
        
        import subprocess
        result = subprocess.run(
            ["doxoade", "metal", "build", "--target", "softmax_c"],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            # Fallback: compilar manualmente
            from doxoade.research.machine_learning.ml_core.from_scratch.c_softmax.build import build_softmax_lib
            lib_path = build_softmax_lib()
            if lib_path is None:
                print("[ERRO] Não foi possível compilar a biblioteca C")
                return
        
        # Recarregar módulo
        import importlib
        importlib.reload(sw)
        
        if not sw.HAS_C_SOFTMAX:
            print("[ERRO] Ainda não foi possível carregar a biblioteca C")
            return
    
    print(f"\n[x] Biblioteca C carregada: {sw._lib_path}")
    
    # Dados de teste
    np.random.seed(42)
    B, n_head, T = 4, 4, 64
    
    scores = np.random.randn(B, n_head, T, T).astype(np.float32) * 0.1
    mask = np.tril(np.ones((T, T), dtype=np.float32)).reshape(1, 1, T, T)
    
    # Forward
    print("\n[1] Forward:")
    output_c = sw.softmax_causal_forward_c(scores, mask)
    output_numpy = sw.softmax_causal_forward_numpy(scores, mask)
    
    diff_forward = np.abs(output_c - output_numpy).max()
    print(f"  Max diff (forward): {diff_forward:.2e}")
    
    if diff_forward < 1e-5:
        print("  [x] Forward correto")
    else:
        print("  [!] Forward com diferenças significativas")
    
    # Backward
    print("\n[2] Backward:")
    grad_output = np.random.randn(B, n_head, T, T).astype(np.float32) * 0.01
    
    grad_scores_c = sw.softmax_causal_backward_c(grad_output, output_c)
    grad_scores_numpy = sw.softmax_causal_backward_numpy(grad_output, output_numpy)
    
    diff_backward = np.abs(grad_scores_c - grad_scores_numpy).max()
    print(f"  Max diff (backward): {diff_backward:.2e}")
    
    if diff_backward < 1e-5:
        print("  [x] Backward correto")
    else:
        print("  [!] Backward com diferenças significativas")
    
    print("\n" + "=" * 80)


def benchmark_softmax():
    """Compara performance do softmax C vs NumPy."""
    print("\n" + "=" * 80)
    print("BENCHMARK: Softmax C vs NumPy")
    print("=" * 80)
    
    if not sw.HAS_C_SOFTMAX:
        print("\n[!] Biblioteca C não disponível - pulando benchmark")
        return
    
    # Dados de teste (tamanhos típicos)
    configs = [
        (4, 4, 32, "Pequeno"),
        (4, 4, 64, "Medio (NanoGPT atual)"),
        (4, 8, 128, "Grande"),
    ]
    
    for B, n_head, T, name in configs:
        print(f"\n[{name}] B={B}, n_head={n_head}, T={T}")
        print("-" * 80)
        
        scores = np.random.randn(B, n_head, T, T).astype(np.float32) * 0.1
        mask = np.tril(np.ones((T, T), dtype=np.float32)).reshape(1, 1, T, T)
        grad_output = np.random.randn(B, n_head, T, T).astype(np.float32) * 0.01
        
        n_iters = 100
        
        # Forward C
        times_c_fwd = []
        for _ in range(n_iters):
            t0 = time.perf_counter()
            output_c = sw.softmax_causal_forward_c(scores, mask)
            t1 = time.perf_counter()
            times_c_fwd.append((t1 - t0) * 1000)
        
        # Forward NumPy
        times_numpy_fwd = []
        for _ in range(n_iters):
            t0 = time.perf_counter()
            output_numpy = sw.softmax_causal_forward_numpy(scores, mask)
            t1 = time.perf_counter()
            times_numpy_fwd.append((t1 - t0) * 1000)
        
        # Backward C
        times_c_bwd = []
        for _ in range(n_iters):
            t0 = time.perf_counter()
            grad_scores_c = sw.softmax_causal_backward_c(grad_output, output_c)
            t1 = time.perf_counter()
            times_c_bwd.append((t1 - t0) * 1000)
        
        # Backward NumPy
        times_numpy_bwd = []
        for _ in range(n_iters):
            t0 = time.perf_counter()
            grad_scores_numpy = sw.softmax_causal_backward_numpy(grad_output, output_numpy)
            t1 = time.perf_counter()
            times_numpy_bwd.append((t1 - t0) * 1000)
        
        # Resultados
        avg_c_fwd = np.mean(times_c_fwd)
        avg_numpy_fwd = np.mean(times_numpy_fwd)
        avg_c_bwd = np.mean(times_c_bwd)
        avg_numpy_bwd = np.mean(times_numpy_bwd)
        
        print(f"  Forward:")
        print(f"    C:     {avg_c_fwd:.3f} ms")
        print(f"    NumPy: {avg_numpy_fwd:.3f} ms")
        print(f"    Speedup: {avg_numpy_fwd / avg_c_fwd:.2f}x")
        
        print(f"  Backward:")
        print(f"    C:     {avg_c_bwd:.3f} ms")
        print(f"    NumPy: {avg_numpy_bwd:.3f} ms")
        print(f"    Speedup: {avg_numpy_bwd / avg_c_bwd:.2f}x")
        
        total_c = avg_c_fwd + avg_c_bwd
        total_numpy = avg_numpy_fwd + avg_numpy_bwd
        print(f"  Total:")
        print(f"    C:     {total_c:.3f} ms")
        print(f"    NumPy: {total_numpy:.3f} ms")
        print(f"    Speedup: {total_numpy / total_c:.2f}x")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    test_softmax_correctness()
    benchmark_softmax()
