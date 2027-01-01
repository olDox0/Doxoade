# debug_softmax_c_overhead.py
# Debug do overhead do Softmax C no contexto do NanoGPT
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.c_softmax.softmax_wrapper import (
    softmax_causal_forward_c,
    softmax_causal_forward_numpy,
    softmax_causal_backward_c,
    softmax_causal_backward_numpy,
    HAS_C_SOFTMAX
)


def debug_softmax_overhead():
    """Investiga o overhead do softmax C no contexto real."""
    print("\n" + "=" * 80)
    print("DEBUG: Overhead do Softmax C")
    print("=" * 80)
    
    if not HAS_C_SOFTMAX:
        print("\n[!] Biblioteca C não disponível")
        return
    
    # Configuração típica do NanoGPT
    B, n_head, T = 4, 4, 64
    
    print(f"\nConfiguração: B={B}, n_head={n_head}, T={T}")
    print(f"Shape do scores: ({B}, {n_head}, {T}, {T})")
    print(f"Tamanho total: {B * n_head * T * T * 4 / 1024:.2f} KB (float32)")
    
    # Criar dados de teste
    np.random.seed(42)
    scores = np.random.randn(B, n_head, T, T).astype(np.float32) * 0.1
    mask = np.tril(np.ones((T, T), dtype=np.float32)).reshape(1, 1, T, T)
    
    # ==========================================
    # TESTE 1: Verificar tipos de dados
    # ==========================================
    print("\n[1] Verificação de tipos:")
    print(f"  scores.dtype: {scores.dtype}")
    print(f"  mask.dtype: {mask.dtype}")
    print(f"  scores.flags.c_contiguous: {scores.flags.c_contiguous}")
    print(f"  mask.flags.c_contiguous: {mask.flags.c_contiguous}")
    
    # ==========================================
    # TESTE 2: Medir tempo de conversão
    # ==========================================
    print("\n[2] Tempo de conversão (np.ascontiguousarray):")
    
    # scores já é contíguo
    t0 = time.perf_counter()
    for _ in range(1000):
        _ = np.ascontiguousarray(scores, dtype=np.float32)
    t1 = time.perf_counter()
    print(f"  scores (já contíguo): {(t1-t0)*1000/1000:.3f} ms")
    
    # scores não contíguo (simulando transpose)
    scores_non_contig = scores.transpose(0, 1, 3, 2)
    print(f"  scores_transposed.flags.c_contiguous: {scores_non_contig.flags.c_contiguous}")
    
    t0 = time.perf_counter()
    for _ in range(1000):
        _ = np.ascontiguousarray(scores_non_contig, dtype=np.float32)
    t1 = time.perf_counter()
    print(f"  scores_transposed (não contíguo): {(t1-t0)*1000/1000:.3f} ms")
    
    # ==========================================
    # TESTE 3: Medir tempo do softmax isolado
    # ==========================================
    print("\n[3] Tempo do softmax (isolado, 100 iterações):")
    
    # NumPy
    times_numpy = []
    for _ in range(100):
        t0 = time.perf_counter()
        output_numpy = softmax_causal_forward_numpy(scores, mask)
        t1 = time.perf_counter()
        times_numpy.append((t1 - t0) * 1000)
    
    avg_numpy = np.mean(times_numpy)
    print(f"  NumPy: {avg_numpy:.3f} ms")
    
    # C
    times_c = []
    for _ in range(100):
        t0 = time.perf_counter()
        output_c = softmax_causal_forward_c(scores, mask)
        t1 = time.perf_counter()
        times_c.append((t1 - t0) * 1000)
    
    avg_c = np.mean(times_c)
    print(f"  C:     {avg_c:.3f} ms")
    print(f"  Speedup: {avg_numpy / avg_c:.2f}x")
    
    # ==========================================
    # TESTE 4: Medir tempo com dados não contíguos
    # ==========================================
    print("\n[4] Tempo com dados não contíguos (simulando transpose):")
    
    # Simular o que acontece no Attention (scores vem de matmul + transpose)
    q = np.random.randn(B, n_head, T, 16).astype(np.float32)
    k = np.random.randn(B, n_head, T, 16).astype(np.float32)
    
    # matmul + scale (contíguo)
    scores_from_matmul = (q @ k.transpose(0, 1, 3, 2)) * (1.0 / np.sqrt(16))
    print(f"  scores_from_matmul.flags.c_contiguous: {scores_from_matmul.flags.c_contiguous}")
    
    # NumPy
    times_numpy_nc = []
    for _ in range(100):
        t0 = time.perf_counter()
        output_numpy = softmax_causal_forward_numpy(scores_from_matmul, mask)
        t1 = time.perf_counter()
        times_numpy_nc.append((t1 - t0) * 1000)
    
    avg_numpy_nc = np.mean(times_numpy_nc)
    print(f"  NumPy (dados de matmul): {avg_numpy_nc:.3f} ms")
    
    # C
    times_c_nc = []
    for _ in range(100):
        t0 = time.perf_counter()
        output_c = softmax_causal_forward_c(scores_from_matmul, mask)
        t1 = time.perf_counter()
        times_c_nc.append((t1 - t0) * 1000)
    
    avg_c_nc = np.mean(times_c_nc)
    print(f"  C (dados de matmul):     {avg_c_nc:.3f} ms")
    print(f"  Speedup: {avg_numpy_nc / avg_c_nc:.2f}x")
    
    # ==========================================
    # TESTE 5: Verificar overhead do ctypes
    # ==========================================
    print("\n[5] Overhead do ctypes (chamada vazia):")
    
    from doxoade.research.machine_learning.ml_core.from_scratch.c_softmax.softmax_wrapper import _lib
    
    # Medir tempo de uma chamada C vazia (se possível)
    # Como não temos função vazia, vamos medir o tempo de preparação dos argumentos
    
    import ctypes
    
    times_prep = []
    for _ in range(1000):
        t0 = time.perf_counter()
        # Preparar argumentos
        scores_ptr = scores.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        mask_ptr = mask.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        output = np.zeros_like(scores)
        output_ptr = output.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        t1 = time.perf_counter()
        times_prep.append((t1 - t0) * 1000)
    
    avg_prep = np.mean(times_prep)
    print(f"  Preparação de argumentos: {avg_prep:.4f} ms")
    
    # ==========================================
    # TESTE 6: Comparar com chamada C direta
    # ==========================================
    print("\n[6] Comparação detalhada (100 iterações):")
    
    # NumPy puro
    times_numpy_pure = []
    for _ in range(100):
        t0 = time.perf_counter()
        scores_masked = np.where(mask == 0, -1e9, scores)
        scores_max = np.max(scores_masked, axis=-1, keepdims=True)
        exp_scores = np.exp(scores_masked - scores_max)
        output_numpy = exp_scores / np.sum(exp_scores, axis=-1, keepdims=True)
        t1 = time.perf_counter()
        times_numpy_pure.append((t1 - t0) * 1000)
    
    avg_numpy_pure = np.mean(times_numpy_pure)
    print(f"  NumPy puro (sem wrapper): {avg_numpy_pure:.3f} ms")
    
    # C via wrapper
    times_c_wrapper = []
    for _ in range(100):
        t0 = time.perf_counter()
        output_c = softmax_causal_forward_c(scores, mask)
        t1 = time.perf_counter()
        times_c_wrapper.append((t1 - t0) * 1000)
    
    avg_c_wrapper = np.mean(times_c_wrapper)
    print(f"  C via wrapper:            {avg_c_wrapper:.3f} ms")
    print(f"  Speedup: {avg_numpy_pure / avg_c_wrapper:.2f}x")
    
    # ==========================================
    # ANÁLISE
    # ==========================================
    print("\n" + "=" * 80)
    print("ANÁLISE")
    print("=" * 80)
    
    if avg_c_wrapper > avg_numpy_pure:
        print("\n[!] Softmax C está MAIS LENTO que NumPy")
        print("\nPossíveis causas:")
        
        if avg_prep > 0.01:
            print(f"  1. Overhead de preparação de argumentos: {avg_prep:.4f} ms")
            print("     -> ctypes.data_as() tem overhead significativo")
        
        if avg_c_nc > avg_numpy_nc * 1.5:
            print(f"  2. Conversão de dados não contíguos: {avg_c_nc - avg_numpy_nc:.3f} ms")
            print("     -> np.ascontiguousarray() copia dados")
        
        print("  3. Overhead de chamada de função C")
        print("     -> Para arrays pequenos, overhead domina o tempo de execução")
        
        print("\nRecomendações:")
        print("  - Usar softmax C apenas para T > 128 (arrays grandes)")
        print("  - Para T <= 64, manter NumPy")
        print("  - Ou implementar em C++ com pybind11 (menos overhead)")
    else:
        print("\n[x] Softmax C está mais rápido que NumPy")
        print(f"    Speedup: {avg_numpy_pure / avg_c_wrapper:.2f}x")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    debug_softmax_overhead()
