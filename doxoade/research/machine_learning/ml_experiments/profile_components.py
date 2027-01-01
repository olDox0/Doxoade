# doxoade/research/machine_learning/ml_experiments/profile_components.py
"""
Profiling Detalhado por Componente.
Objetivo: Identificar gargalos específicos dentro de cada camada para otimização.

Autor: Dionisio (Lab ML)
Data: 2027-01-01
"""
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Importar componentes
from doxoade.research.machine_learning.ml_core.from_scratch.gelu_approx import (
    gelu_forward, gelu_backward, GeluMode
)
from doxoade.research.machine_learning.ml_core.from_scratch.memory_pool import (
    get_global_pool, reset_global_pool
)


# ============================================================================
# COMPONENTES PARA PROFILING
# ============================================================================

def profile_layernorm():
    """Profile do LayerNorm forward + backward."""
    print("\n" + "=" * 80)
    print("PROFILING: LayerNorm")
    print("=" * 80)
    
    # Dados de teste (tamanho típico)
    B, T, C = 4, 64, 64
    x = np.random.randn(B, T, C).astype(np.float32)
    weight = np.ones(C, dtype=np.float32)
    bias = np.zeros(C, dtype=np.float32)
    grad_y = np.random.randn(B, T, C).astype(np.float32)
    
    n_iters = 100
    
    # Forward
    def layer_norm_forward(x, weight, bias, eps=1e-5):
        mean = np.mean(x, axis=-1, keepdims=True)
        std = np.std(x, axis=-1, keepdims=True)
        x_norm = (x - mean) / (std + eps)
        if bias is not None:
            y = x_norm * weight + bias
        else:
            y = x_norm * weight
        cache = {'x': x, 'x_norm': x_norm, 'mean': mean, 'std': std, 'weight': weight, 'eps': eps}
        return y, cache
    
    # Backward
    def layer_norm_backward(grad_y, cache):
        x = cache['x']
        x_norm = cache['x_norm']
        std = cache['std']
        weight = cache['weight']
        eps = cache['eps']
        B, T, D = x.shape
        
        grad_weight = np.sum(grad_y * x_norm, axis=(0, 1))
        grad_bias = np.sum(grad_y, axis=(0, 1))
        grad_x_norm = grad_y * weight
        
        sum_grad_x_norm = np.sum(grad_x_norm, axis=-1, keepdims=True)
        sum_grad_x_norm_x_norm = np.sum(grad_x_norm * x_norm, axis=-1, keepdims=True)
        
        grad_x = (1.0 / (D * (std + eps))) * (D * grad_x_norm - sum_grad_x_norm - x_norm * sum_grad_x_norm_x_norm)
        
        return grad_x, grad_weight, grad_bias
    
    # Benchmark forward
    times_fwd = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        y, cache = layer_norm_forward(x, weight, bias)
        t1 = time.perf_counter()
        times_fwd.append((t1 - t0) * 1000)
    
    avg_fwd = np.mean(times_fwd)
    
    # Benchmark backward
    times_bwd = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        grad_x, grad_weight, grad_bias = layer_norm_backward(grad_y, cache)
        t1 = time.perf_counter()
        times_bwd.append((t1 - t0) * 1000)
    
    avg_bwd = np.mean(times_bwd)
    
    print(f"\nInput shape: {x.shape}")
    print(f"Forward: {avg_fwd:.2f} ms")
    print(f"Backward: {avg_bwd:.2f} ms")
    print(f"Total: {avg_fwd + avg_bwd:.2f} ms")
    
    # Análise de operações
    print(f"\nOperações principais:")
    print(f"  - np.mean, np.std (reduções)")
    print(f"  - Divisão, multiplicação (element-wise)")
    print(f"  - np.sum (reduções no backward)")
    
    print(f"\nOtimizações possíveis:")
    print(f"  - Usar Memory Pool para x_norm, mean, std")
    print(f"  - Vetorizar operações (já feito)")
    print(f"  - Delegar para C (speedup esperado: 2-3x)")
    
    return avg_fwd + avg_bwd


def profile_attention():
    """Profile da Attention forward + backward."""
    print("\n" + "=" * 80)
    print("PROFILING: Attention")
    print("=" * 80)
    
    # Dados de teste
    B, T, C = 4, 64, 64
    n_head = 4
    head_dim = C // n_head
    
    x = np.random.randn(B, T, C).astype(np.float32)
    c_attn_w = np.random.randn(C, 3 * C).astype(np.float32) * 0.02
    c_proj_w = np.random.randn(C, C).astype(np.float32) * 0.02
    mask = np.tril(np.ones((T, T), dtype=np.float32)).reshape(1, 1, T, T)
    grad_out = np.random.randn(B, T, C).astype(np.float32)
    
    n_iters = 50
    
    # Forward
    def attention_forward(x, c_attn_w, c_proj_w, n_head, mask):
        B, T, C = x.shape
        head_dim = C // n_head
        
        qkv = x @ c_attn_w
        q, k, v = np.split(qkv, 3, axis=-1)
        
        q = q.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
        k = k.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
        v = v.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
        
        scores = (q @ k.transpose(0, 1, 3, 2)) * (1.0 / np.sqrt(head_dim))
        
        scores_masked = np.where(mask[:, :, :T, :T] == 0, -1e9, scores)
        scores_max = np.max(scores_masked, axis=-1, keepdims=True)
        exp_scores = np.exp(scores_masked - scores_max)
        att = exp_scores / np.sum(exp_scores, axis=-1, keepdims=True)
        
        y = att @ v
        y = y.transpose(0, 2, 1, 3).reshape(B, T, C)
        
        out = y @ c_proj_w
        
        cache = {
            'x': x, 'qkv': qkv, 'q': q, 'k': k, 'v': v, 'scores': scores,
            'cache_softmax': {'att': att, 'scores_masked': scores_masked},
            'y_before_proj': y, 'c_attn_w': c_attn_w, 'c_proj_w': c_proj_w,
            'n_head': n_head, 'head_dim': head_dim,
        }
        
        return out, cache
    
    # Backward (simplificado para profiling)
    def attention_backward(grad_out, cache):
        x = cache['x']
        q = cache['q']
        k = cache['k']
        v = cache['v']
        cache_softmax = cache['cache_softmax']
        y_before_proj = cache['y_before_proj']
        c_attn_w = cache['c_attn_w']
        c_proj_w = cache['c_proj_w']
        n_head = cache['n_head']
        head_dim = cache['head_dim']
        
        B, T, C = x.shape
        
        # Backward do c_proj
        y_before_proj_flat = y_before_proj.reshape(-1, C)
        grad_out_flat = grad_out.reshape(-1, C)
        
        grad_c_proj_w = y_before_proj_flat.T @ grad_out_flat
        grad_y = (grad_out_flat @ c_proj_w.T).reshape(B, T, C)
        
        # Backward do re-assembly
        grad_y_heads = grad_y.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
        
        # Backward de y = att @ v
        grad_att = grad_y_heads @ v.transpose(0, 1, 3, 2)
        grad_v = cache_softmax['att'].transpose(0, 1, 3, 2) @ grad_y_heads
        
        # Backward do softmax causal
        att = cache_softmax['att']
        sum_grad_att = np.sum(grad_att * att, axis=-1, keepdims=True)
        grad_scores = att * (grad_att - sum_grad_att)
        
        # Backward de scores = (q @ k^T) / sqrt(head_dim)
        scale = 1.0 / np.sqrt(head_dim)
        grad_q = grad_scores @ k * scale
        grad_k = grad_scores.transpose(0, 1, 3, 2) @ q * scale
        
        # Backward do reshape/transpose
        grad_q_flat = grad_q.transpose(0, 2, 1, 3).reshape(B, T, C)
        grad_k_flat = grad_k.transpose(0, 2, 1, 3).reshape(B, T, C)
        grad_v_flat = grad_v.transpose(0, 2, 1, 3).reshape(B, T, C)
        
        grad_qkv = np.concatenate([grad_q_flat, grad_k_flat, grad_v_flat], axis=-1)
        
        # Backward do c_attn
        x_flat = x.reshape(-1, C)
        grad_qkv_flat = grad_qkv.reshape(-1, 3 * C)
        
        grad_c_attn_w = x_flat.T @ grad_qkv_flat
        grad_x = (grad_qkv_flat @ c_attn_w.T).reshape(B, T, C)
        
        return grad_x, grad_c_attn_w, grad_c_proj_w
    
    # Benchmark forward
    times_fwd = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        out, cache = attention_forward(x, c_attn_w, c_proj_w, n_head, mask)
        t1 = time.perf_counter()
        times_fwd.append((t1 - t0) * 1000)
    
    avg_fwd = np.mean(times_fwd)
    
    # Benchmark backward
    times_bwd = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        grad_x, grad_c_attn_w, grad_c_proj_w = attention_backward(grad_out, cache)
        t1 = time.perf_counter()
        times_bwd.append((t1 - t0) * 1000)
    
    avg_bwd = np.mean(times_bwd)
    
    print(f"\nInput shape: {x.shape}")
    print(f"n_head: {n_head}, head_dim: {head_dim}")
    print(f"Forward: {avg_fwd:.2f} ms")
    print(f"Backward: {avg_bwd:.2f} ms")
    print(f"Total: {avg_fwd + avg_bwd:.2f} ms")
    
    # Análise de operações
    print(f"\nOperações principais (forward):")
    print(f"  - 3 matmuls (Q, K, V projections)")
    print(f"  - 2 matmuls (attention scores, attention output)")
    print(f"  - Softmax (exp, max, sum)")
    print(f"  - Transposes e reshapes")
    
    print(f"\nOperações principais (backward):")
    print(f"  - 5 matmuls transpostos")
    print(f"  - Softmax backward")
    print(f"  - Transposes e reshapes")
    
    print(f"\nOtimizações possíveis:")
    print(f"  - Softmax em C com SIMD (speedup: 3-5x)")
    print(f"  - Flash Attention (reduz memória, speedup: 2-4x)")
    print(f"  - Memory Pool para q, k, v, scores, att")
    print(f"  - Evitar transposes desnecessários")
    
    return avg_fwd + avg_bwd


def profile_linear():
    """Profile do Linear forward + backward."""
    print("\n" + "=" * 80)
    print("PROFILING: Linear")
    print("=" * 80)
    
    # Dados de teste
    B, T, D_in = 4, 64, 64
    D_out = 256
    
    x = np.random.randn(B, T, D_in).astype(np.float32)
    W = np.random.randn(D_in, D_out).astype(np.float32) * 0.02
    b = np.random.randn(D_out).astype(np.float32) * 0.02
    grad_y = np.random.randn(B, T, D_out).astype(np.float32)
    
    n_iters = 100
    
    # Forward
    def linear_forward(x, W, b):
        y = x @ W + b
        cache = {'x': x, 'W': W, 'b': b}
        return y, cache
    
    # Backward
    def linear_backward(grad_y, cache):
        x = cache['x']
        W = cache['W']
        
        x_shape = x.shape
        x_flat = x.reshape(-1, x.shape[-1])
        grad_y_flat = grad_y.reshape(-1, grad_y.shape[-1])
        
        grad_W = x_flat.T @ grad_y_flat
        grad_b = np.sum(grad_y_flat, axis=0)
        grad_x = (grad_y_flat @ W.T).reshape(x_shape)
        
        return grad_x, grad_W, grad_b
    
    # Benchmark forward
    times_fwd = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        y, cache = linear_forward(x, W, b)
        t1 = time.perf_counter()
        times_fwd.append((t1 - t0) * 1000)
    
    avg_fwd = np.mean(times_fwd)
    
    # Benchmark backward
    times_bwd = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        grad_x, grad_W, grad_b = linear_backward(grad_y, cache)
        t1 = time.perf_counter()
        times_bwd.append((t1 - t0) * 1000)
    
    avg_bwd = np.mean(times_bwd)
    
    print(f"\nInput shape: {x.shape}")
    print(f"Weight shape: {W.shape}")
    print(f"Forward: {avg_fwd:.2f} ms")
    print(f"Backward: {avg_bwd:.2f} ms")
    print(f"Total: {avg_fwd + avg_bwd:.2f} ms")
    
    # Análise de operações
    print(f"\nOperações principais:")
    print(f"  - Matmul (x @ W)")
    print(f"  - Transpose + matmul (backward)")
    print(f"  - np.sum (backward do bias)")
    
    print(f"\nOtimizações possíveis:")
    print(f"  - BLAS otimizado (OpenBLAS, MKL)")
    print(f"  - Memory Pool para grad_W, grad_b")
    print(f"  - Fusão de operações (já feito)")
    
    return avg_fwd + avg_bwd


def profile_gelu():
    """Profile do GELU forward + backward (comparando variantes)."""
    print("\n" + "=" * 80)
    print("PROFILING: GELU (comparando variantes)")
    print("=" * 80)
    
    # Dados de teste
    x = np.random.randn(4, 64, 256).astype(np.float32)
    grad_y = np.random.randn(4, 64, 256).astype(np.float32)
    
    n_iters = 100
    
    variants = [
        ("EXACT", GeluMode.EXACT),
        ("SIGMOID_FAST", GeluMode.SIGMOID_FAST),
    ]
    
    results = {}
    
    for name, mode in variants:
        # Forward
        times_fwd = []
        for _ in range(n_iters):
            t0 = time.perf_counter()
            y, cache = gelu_forward(x, mode)
            t1 = time.perf_counter()
            times_fwd.append((t1 - t0) * 1000)
        
        avg_fwd = np.mean(times_fwd)
        
        # Backward
        times_bwd = []
        for _ in range(n_iters):
            t0 = time.perf_counter()
            grad_x = gelu_backward(grad_y, cache)
            t1 = time.perf_counter()
            times_bwd.append((t1 - t0) * 1000)
        
        avg_bwd = np.mean(times_bwd)
        
        results[name] = {'fwd': avg_fwd, 'bwd': avg_bwd, 'total': avg_fwd + avg_bwd}
        
        print(f"\n{name}:")
        print(f"  Forward: {avg_fwd:.2f} ms")
        print(f"  Backward: {avg_bwd:.2f} ms")
        print(f"  Total: {avg_fwd + avg_bwd:.2f} ms")
    
    # Comparação
    print(f"\nComparação:")
    speedup_fwd = results["EXACT"]["fwd"] / results["SIGMOID_FAST"]["fwd"]
    speedup_bwd = results["EXACT"]["bwd"] / results["SIGMOID_FAST"]["bwd"]
    speedup_total = results["EXACT"]["total"] / results["SIGMOID_FAST"]["total"]
    
    print(f"  Forward speedup: {speedup_fwd:.2f}x")
    print(f"  Backward speedup: {speedup_bwd:.2f}x")
    print(f"  Total speedup: {speedup_total:.2f}x")
    
    return results["EXACT"]["total"], results["SIGMOID_FAST"]["total"]


def main():
    print("\n" + "=" * 80)
    print("PROFILING DETALHADO POR COMPONENTE")
    print("=" * 80)
    
    # Resetar pool
    reset_global_pool()
    
    # Profilar cada componente
    time_ln = profile_layernorm()
    time_attn = profile_attention()
    time_linear = profile_linear()
    time_gelu_exact, time_gelu_fast = profile_gelu()
    
    # Resumo
    print("\n" + "=" * 80)
    print("RESUMO: Tempo por Componente")
    print("=" * 80)
    
    print(f"\n{'Componente':<20} {'Tempo (ms)':<15} {'% do Total':<15}")
    print("-" * 50)
    
    total_time = time_ln + time_attn + time_linear + time_gelu_exact
    
    print(f"{'LayerNorm':<20} {time_ln:<15.2f} {time_ln/total_time*100:<15.1f}%")
    print(f"{'Attention':<20} {time_attn:<15.2f} {time_attn/total_time*100:<15.1f}%")
    print(f"{'Linear':<20} {time_linear:<15.2f} {time_linear/total_time*100:<15.1f}%")
    print(f"{'GELU (exato)':<20} {time_gelu_exact:<15.2f} {time_gelu_exact/total_time*100:<15.1f}%")
    print(f"{'GELU (fast)':<20} {time_gelu_fast:<15.2f} {time_gelu_fast/total_time*100:<15.1f}%")
    print(f"{'TOTAL':<20} {total_time:<15.2f}")
    
    print("\n" + "=" * 80)
    print("PRIORIDADES DE OTIMIZAÇÃO")
    print("=" * 80)
    
    # Ordenar por tempo
    components = [
        ("Attention", time_attn),
        ("GELU (exato)", time_gelu_exact),
        ("Linear", time_linear),
        ("LayerNorm", time_ln),
    ]
    components.sort(key=lambda x: x[1], reverse=True)
    
    print("\nOrdem de prioridade:")
    for i, (name, time) in enumerate(components, 1):
        print(f"  {i}. {name}: {time:.2f} ms ({time/total_time*100:.1f}%)")
    
    print("\n" + "=" * 80)
    print("PLANO DE OTIMIZAÇÃO")
    print("=" * 80)
    
    print("\n1. Attention (maior gargalo):")
    print("   - Implementar Softmax em C com SIMD")
    print("   - Integrar Memory Pool para buffers intermediários")
    print("   - Speedup esperado: 2-3x")
    
    print("\n2. GELU (já otimizado):")
    print("   - Usar SIGMOID_FAST (já integrado)")
    print("   - Speedup obtido: ~2x")
    
    print("\n3. Linear:")
    print("   - Verificar BLAS (OpenBLAS/MKL)")
    print("   - Integrar Memory Pool")
    print("   - Speedup esperado: 1.2-1.5x")
    
    print("\n4. LayerNorm:")
    print("   - Integrar Memory Pool")
    print("   - Delegar para C")
    print("   - Speedup esperado: 1.5-2x")
    
    print("\n" + "=" * 80)
    print("SPEEDUP TOTAL ESPERADO")
    print("=" * 80)
    
    # Estimativa conservadora
    speedup_attn = 2.0
    speedup_linear = 1.3
    speedup_ln = 1.5
    
    time_attn_opt = time_attn / speedup_attn
    time_linear_opt = time_linear / speedup_linear
    time_ln_opt = time_ln / speedup_ln
    time_gelu_opt = time_gelu_fast  # já otimizado
    
    total_time_opt = time_attn_opt + time_linear_opt + time_ln_opt + time_gelu_opt
    speedup_total = total_time / total_time_opt
    
    print(f"\nTempo atual: {total_time:.2f} ms")
    print(f"Tempo otimizado (estimado): {total_time_opt:.2f} ms")
    print(f"Speedup total esperado: {speedup_total:.2f}x")
    
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    main()
