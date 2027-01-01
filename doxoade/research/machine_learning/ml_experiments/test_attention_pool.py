# doxoade/research/machine_learning/ml_experiments/test_attention_pool.py
"""
Otimizacao do Attention com Memory Pool.
Fase 1 do plano de otimizacao.

Objetivo: Eliminar alocacoes repetidas de q, k, v, scores, att.
Speedup esperado: 1.3-1.5x no Attention.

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

from doxoade.research.machine_learning.ml_core.from_scratch.memory_pool import (
    get_global_pool, reset_global_pool
)


# ============================================================================
# ATENCAO ORIGINAL (baseline)
# ============================================================================

def attention_forward_original(x, c_attn_w, c_proj_w, n_head, mask):
    """Forward da Attention original (sem Memory Pool)."""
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


def attention_backward_original(grad_out, cache):
    """Backward da Attention original."""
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
    
    y_before_proj_flat = y_before_proj.reshape(-1, C)
    grad_out_flat = grad_out.reshape(-1, C)
    
    grad_c_proj_w = y_before_proj_flat.T @ grad_out_flat
    grad_y = (grad_out_flat @ c_proj_w.T).reshape(B, T, C)
    
    grad_y_heads = grad_y.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    grad_att = grad_y_heads @ v.transpose(0, 1, 3, 2)
    grad_v = cache_softmax['att'].transpose(0, 1, 3, 2) @ grad_y_heads
    
    att = cache_softmax['att']
    sum_grad_att = np.sum(grad_att * att, axis=-1, keepdims=True)
    grad_scores = att * (grad_att - sum_grad_att)
    
    scale = 1.0 / np.sqrt(head_dim)
    grad_q = grad_scores @ k * scale
    grad_k = grad_scores.transpose(0, 1, 3, 2) @ q * scale
    
    grad_q_flat = grad_q.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_k_flat = grad_k.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_v_flat = grad_v.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    grad_qkv = np.concatenate([grad_q_flat, grad_k_flat, grad_v_flat], axis=-1)
    
    x_flat = x.reshape(-1, C)
    grad_qkv_flat = grad_qkv.reshape(-1, 3 * C)
    
    grad_c_attn_w = x_flat.T @ grad_qkv_flat
    grad_x = (grad_qkv_flat @ c_attn_w.T).reshape(B, T, C)
    
    return grad_x, grad_c_attn_w, grad_c_proj_w


# ============================================================================
# ATENCAO OTIMIZADA (com Memory Pool - versao simplificada)
# ============================================================================

def attention_forward_pooled(x, c_attn_w, c_proj_w, n_head, mask):
    """Forward da Attention com Memory Pool (simplificado)."""
    pool = get_global_pool()
    B, T, C = x.shape
    head_dim = C // n_head
    
    # Usar pool apenas para buffers grandes e reutilizaveis
    # QKV projection
    qkv = x @ c_attn_w
    q, k, v = np.split(qkv, 3, axis=-1)
    
    # Reshape para multi-head
    q = q.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    k = k.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    v = v.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    # Attention scores - usar pool
    scores_buf = pool.get('attn_scores', (B, n_head, T, T), np.float32)
    np.matmul(q, k.transpose(0, 1, 3, 2), out=scores_buf)
    scores_buf *= (1.0 / np.sqrt(head_dim))
    
    # Softmax causal
    scores_masked = np.where(mask[:, :, :T, :T] == 0, -1e9, scores_buf)
    scores_max = np.max(scores_masked, axis=-1, keepdims=True)
    exp_scores = np.exp(scores_masked - scores_max)
    
    # Attention weights - usar pool
    att_buf = pool.get('attn_weights', (B, n_head, T, T), np.float32)
    np.divide(exp_scores, np.sum(exp_scores, axis=-1, keepdims=True), out=att_buf)
    
    # Attention output - usar pool
    y_buf = pool.get('attn_y', (B, n_head, T, head_dim), np.float32)
    np.matmul(att_buf, v, out=y_buf)
    
    y = y_buf.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    out = y @ c_proj_w
    
    cache = {
        'x': x, 'qkv': qkv, 'q': q, 'k': k, 'v': v, 'scores': scores_buf,
        'cache_softmax': {'att': att_buf, 'scores_masked': scores_masked},
        'y_before_proj': y, 'c_attn_w': c_attn_w, 'c_proj_w': c_proj_w,
        'n_head': n_head, 'head_dim': head_dim,
    }
    
    return out, cache


def attention_backward_pooled(grad_out, cache):
    """Backward da Attention com Memory Pool (simplificado)."""
    # Deixar NumPy alocar gradientes (sao menores e temporarios)
    # Pool so ajuda nos buffers grandes do forward
    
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
    y_flat = y_before_proj.reshape(-1, C)
    grad_out_flat = grad_out.reshape(-1, C)
    
    grad_c_proj_w = y_flat.T @ grad_out_flat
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


# ============================================================================
# BENCHMARK
# ============================================================================

def benchmark_attention():
    """Compara Attention original vs pooled."""
    print("\n" + "=" * 80)
    print("BENCHMARK: Attention Original vs Pooled (Memory Pool)")
    print("=" * 80)
    
    # Dados de teste
    B, T, C = 4, 64, 64
    n_head = 4
    head_dim = C // n_head
    
    np.random.seed(42)
    x = np.random.randn(B, T, C).astype(np.float32)
    c_attn_w = np.random.randn(C, 3 * C).astype(np.float32) * 0.02
    c_proj_w = np.random.randn(C, C).astype(np.float32) * 0.02
    mask = np.tril(np.ones((T, T), dtype=np.float32)).reshape(1, 1, T, T)
    grad_out = np.random.randn(B, T, C).astype(np.float32)
    
    n_iters = 50
    
    # Resetar pool
    reset_global_pool()
    
    # ==========================================
    # ORIGINAL
    # ==========================================
    print("\n[1] Attention Original:")
    
    # Warmup
    for _ in range(5):
        out_orig, cache_orig = attention_forward_original(x, c_attn_w, c_proj_w, n_head, mask)
        attention_backward_original(grad_out, cache_orig)
    
    # Benchmark forward
    times_fwd_orig = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        out_orig, cache_orig = attention_forward_original(x, c_attn_w, c_proj_w, n_head, mask)
        t1 = time.perf_counter()
        times_fwd_orig.append((t1 - t0) * 1000)
    
    # Benchmark backward
    times_bwd_orig = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        attention_backward_original(grad_out, cache_orig)
        t1 = time.perf_counter()
        times_bwd_orig.append((t1 - t0) * 1000)
    
    avg_fwd_orig = np.mean(times_fwd_orig)
    avg_bwd_orig = np.mean(times_bwd_orig)
    
    print(f"  Forward:  {avg_fwd_orig:.2f} ms")
    print(f"  Backward: {avg_bwd_orig:.2f} ms")
    print(f"  Total:    {avg_fwd_orig + avg_bwd_orig:.2f} ms")
    
    # ==========================================
    # POOLED
    # ==========================================
    print("\n[2] Attention Pooled (Memory Pool):")
    
    # Warmup (para criar buffers no pool)
    for _ in range(5):
        out_pool, cache_pool = attention_forward_pooled(x, c_attn_w, c_proj_w, n_head, mask)
        attention_backward_pooled(grad_out, cache_pool)
    
    # Benchmark forward
    times_fwd_pool = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        out_pool, cache_pool = attention_forward_pooled(x, c_attn_w, c_proj_w, n_head, mask)
        t1 = time.perf_counter()
        times_fwd_pool.append((t1 - t0) * 1000)
    
    # Benchmark backward
    times_bwd_pool = []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        attention_backward_pooled(grad_out, cache_pool)
        t1 = time.perf_counter()
        times_bwd_pool.append((t1 - t0) * 1000)
    
    avg_fwd_pool = np.mean(times_fwd_pool)
    avg_bwd_pool = np.mean(times_bwd_pool)
    
    print(f"  Forward:  {avg_fwd_pool:.2f} ms")
    print(f"  Backward: {avg_bwd_pool:.2f} ms")
    print(f"  Total:    {avg_fwd_pool + avg_bwd_pool:.2f} ms")
    
    # ==========================================
    # COMPARACAO
    # ==========================================
    print("\n" + "=" * 80)
    print("COMPARACAO")
    print("=" * 80)
    
    total_orig = avg_fwd_orig + avg_bwd_orig
    total_pool = avg_fwd_pool + avg_bwd_pool
    
    print(f"\n{'Versao':<20} {'Forward':<15} {'Backward':<15} {'Total':<15}")
    print("-" * 65)
    print(f"{'Original':<20} {avg_fwd_orig:<15.2f} {avg_bwd_orig:<15.2f} {total_orig:<15.2f}")
    print(f"{'Pooled':<20} {avg_fwd_pool:<15.2f} {avg_bwd_pool:<15.2f} {total_pool:<15.2f}")
    print(f"\nSpeedup total: {total_orig / total_pool:.2f}x")
    
    # Estatisticas do pool
    pool = get_global_pool()
    stats = pool.get_stats()
    print(f"\nMemory Pool Stats:")
    print(f"  Buffers: {stats['n_buffers']}")
    print(f"  Total MB: {stats['total_mb']:.2f}")
    print(f"  Hits: {stats['hits']}")
    print(f"  Misses: {stats['misses']}")
    print(f"  Hit Rate: {stats['hit_rate']*100:.1f}%")
    
    # Validar outputs (devem ser iguais)
    diff = np.abs(out_orig - out_pool).max()
    print(f"\nValidacao: max diff output = {diff:.2e}")
    if diff < 1e-5:
        print("  [x] Outputs iguais - otimizacao valida")
    else:
        print("  [!] Outputs diferentes - investigar")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    benchmark_attention()
