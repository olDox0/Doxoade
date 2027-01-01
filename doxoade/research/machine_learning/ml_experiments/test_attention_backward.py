# doxoade/research/machine_learning/ml_experiments/test_attention_backward.py
"""
Teste de Validacao: Causal Self-Attention Backward.
Implementacao completa do backward da atencao multi-head causal.

Autor: Dionisio (Lab ML)
Data: 2026-12-31
"""
import numpy as np


# ============================================================================
# FORWARD
# ============================================================================

def softmax_causal_forward(scores: np.ndarray, mask: np.ndarray) -> tuple:
    """Softmax com mascara causal."""
    # Aplicar mascara
    scores_masked = np.where(mask == 0, -1e9, scores)
    
    # Softmax estavel
    scores_max = np.max(scores_masked, axis=-1, keepdims=True)
    exp_scores = np.exp(scores_masked - scores_max)
    att = exp_scores / np.sum(exp_scores, axis=-1, keepdims=True)
    
    cache = {'att': att, 'scores_masked': scores_masked}
    return att, cache


def softmax_causal_backward(grad_att: np.ndarray, cache: dict) -> np.ndarray:
    """Backward do softmax causal."""
    att = cache['att']
    
    # d(softmax)/d(scores) = softmax * (grad - sum(grad * softmax, axis=-1, keepdims=True))
    sum_grad_att = np.sum(grad_att * att, axis=-1, keepdims=True)
    grad_scores = att * (grad_att - sum_grad_att)
    
    return grad_scores


def attention_forward(x: np.ndarray, c_attn_w: np.ndarray, c_proj_w: np.ndarray,
                      n_head: int, mask: np.ndarray) -> tuple:
    """
    Forward completo da Causal Self-Attention.
    
    x: (B, T, C)
    c_attn_w: (C, 3*C)
    c_proj_w: (C, C)
    n_head: numero de heads
    mask: (1, 1, T, T) mascara causal
    """
    B, T, C = x.shape
    head_dim = C // n_head
    
    # Projecao Q, K, V
    qkv = x @ c_attn_w  # (B, T, 3*C)
    q, k, v = np.split(qkv, 3, axis=-1)  # cada (B, T, C)
    
    # Reshape para multi-head: (B, T, C) -> (B, T, n_head, head_dim) -> (B, n_head, T, head_dim)
    q = q.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    k = k.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    v = v.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    # Attention scores: (B, n_head, T, head_dim) @ (B, n_head, head_dim, T) -> (B, n_head, T, T)
    scores = (q @ k.transpose(0, 1, 3, 2)) * (1.0 / np.sqrt(head_dim))
    
    # Softmax com mascara
    att, cache_softmax = softmax_causal_forward(scores, mask)
    
    # Attention output: (B, n_head, T, T) @ (B, n_head, T, head_dim) -> (B, n_head, T, head_dim)
    y = att @ v
    
    # Re-assembly: (B, n_head, T, head_dim) -> (B, T, n_head, head_dim) -> (B, T, C)
    y = y.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    # Projecao de saida
    out = y @ c_proj_w
    
    cache = {
        'x': x,
        'qkv': qkv,
        'q': q, 'k': k, 'v': v,
        'scores': scores,
        'cache_softmax': cache_softmax,
        'y_before_proj': y,
        'c_attn_w': c_attn_w,
        'c_proj_w': c_proj_w,
        'n_head': n_head,
        'head_dim': head_dim,
    }
    
    return out, cache


def attention_backward(grad_out: np.ndarray, cache: dict) -> tuple:
    """
    Backward completo da Causal Self-Attention.
    
    Retorna: grad_x, grad_c_attn_w, grad_c_proj_w
    """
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
    
    # Backward do c_proj (linear)
    # out = y_before_proj @ c_proj_w
    y_before_proj_flat = y_before_proj.reshape(-1, C)
    grad_out_flat = grad_out.reshape(-1, C)
    
    grad_c_proj_w = y_before_proj_flat.T @ grad_out_flat
    grad_y = (grad_out_flat @ c_proj_w.T).reshape(B, T, C)
    
    # Backward do re-assembly
    # y_before_proj: (B, T, C) veio de (B, n_head, T, head_dim) via transpose + reshape
    # Inverter: (B, T, C) -> (B, T, n_head, head_dim) -> (B, n_head, T, head_dim)
    grad_y_heads = grad_y.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    # Backward de y = att @ v
    # grad_att: (B, n_head, T, T)
    # grad_v: (B, n_head, T, head_dim)
    grad_att = grad_y_heads @ v.transpose(0, 1, 3, 2)
    grad_v = cache_softmax['att'].transpose(0, 1, 3, 2) @ grad_y_heads
    
    # Backward do softmax causal
    grad_scores = softmax_causal_backward(grad_att, cache_softmax)
    
    # Backward de scores = (q @ k^T) / sqrt(head_dim)
    # grad_q: (B, n_head, T, head_dim)
    # grad_k: (B, n_head, T, head_dim)
    scale = 1.0 / np.sqrt(head_dim)
    grad_q = grad_scores @ k * scale
    grad_k = grad_scores.transpose(0, 1, 3, 2) @ q * scale
    
    # Backward do reshape/transpose dos heads
    # q, k, v: (B, n_head, T, head_dim) -> (B, T, n_head, head_dim) -> (B, T, C)
    grad_q_flat = grad_q.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_k_flat = grad_k.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_v_flat = grad_v.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    # Concatenar gradientes de Q, K, V
    grad_qkv = np.concatenate([grad_q_flat, grad_k_flat, grad_v_flat], axis=-1)
    
    # Backward do c_attn (linear)
    # qkv = x @ c_attn_w
    x_flat = x.reshape(-1, C)
    grad_qkv_flat = grad_qkv.reshape(-1, 3 * C)
    
    grad_c_attn_w = x_flat.T @ grad_qkv_flat
    grad_x = (grad_qkv_flat @ c_attn_w.T).reshape(B, T, C)
    
    return grad_x, grad_c_attn_w, grad_c_proj_w


# ============================================================================
# TESTE
# ============================================================================

def test_attention_backward():
    """Testa o backward da Attention com gradiente numerico em float64."""
    print("\n[TESTE] Causal Self-Attention Backward - Validacao")
    print("=" * 70)
    
    # Dimensoes
    B, T, C = 2, 4, 16
    n_head = 4
    head_dim = C // n_head  # 4
    
    np.random.seed(42)
    x = np.random.randn(B, T, C).astype(np.float64)
    c_attn_w = np.random.randn(C, 3 * C).astype(np.float64) * 0.02
    c_proj_w = np.random.randn(C, C).astype(np.float64) * 0.02
    
    # Mascara causal
    mask = np.tril(np.ones((T, T), dtype=np.float64)).reshape(1, 1, T, T)
    
    # Forward
    out, cache = attention_forward(x, c_attn_w, c_proj_w, n_head, mask)
    
    # Gradiente aleatorio
    grad_out = np.random.randn(B, T, C).astype(np.float64)
    
    # Backward analitico
    grad_x, grad_c_attn_w, grad_c_proj_w = attention_backward(grad_out, cache)
    
    print(f"  Input shape: {x.shape}")
    print(f"  n_head: {n_head}, head_dim: {head_dim}")
    print(f"  Output shape: {out.shape}")
    print(f"  Tipo: {x.dtype}")
    
    # Gradiente numerico
    print(f"\n  Validacao com gradiente numerico (float64):")
    print(f"  {'eps':<12} {'grad_x':<12} {'grad_c_attn_w':<14} {'grad_c_proj_w':<14}")
    print(f"  {'-'*60}")
    
    best_error = float('inf')
    best_eps = None
    
    for eps_num in [1e-3, 1e-4, 1e-5, 1e-6]:
        # grad_x numerico
        grad_x_num = np.zeros_like(x)
        for i in range(B):
            for j in range(T):
                for k in range(C):
                    x_plus = x.copy()
                    x_plus[i, j, k] += eps_num
                    out_plus, _ = attention_forward(x_plus, c_attn_w, c_proj_w, n_head, mask)
                    
                    x_minus = x.copy()
                    x_minus[i, j, k] -= eps_num
                    out_minus, _ = attention_forward(x_minus, c_attn_w, c_proj_w, n_head, mask)
                    
                    grad_x_num[i, j, k] = np.sum(grad_out * (out_plus - out_minus)) / (2 * eps_num)
        
        # grad_c_attn_w numerico
        grad_c_attn_w_num = np.zeros_like(c_attn_w)
        for i in range(C):
            for j in range(3 * C):
                w_plus = c_attn_w.copy()
                w_plus[i, j] += eps_num
                out_plus, _ = attention_forward(x, w_plus, c_proj_w, n_head, mask)
                
                w_minus = c_attn_w.copy()
                w_minus[i, j] -= eps_num
                out_minus, _ = attention_forward(x, w_minus, c_proj_w, n_head, mask)
                
                grad_c_attn_w_num[i, j] = np.sum(grad_out * (out_plus - out_minus)) / (2 * eps_num)
        
        # grad_c_proj_w numerico
        grad_c_proj_w_num = np.zeros_like(c_proj_w)
        for i in range(C):
            for j in range(C):
                w_plus = c_proj_w.copy()
                w_plus[i, j] += eps_num
                out_plus, _ = attention_forward(x, c_attn_w, w_plus, n_head, mask)
                
                w_minus = c_proj_w.copy()
                w_minus[i, j] -= eps_num
                out_minus, _ = attention_forward(x, c_attn_w, w_minus, n_head, mask)
                
                grad_c_proj_w_num[i, j] = np.sum(grad_out * (out_plus - out_minus)) / (2 * eps_num)
        
        # Comparar
        diff_x = np.abs(grad_x - grad_x_num).max()
        diff_c_attn_w = np.abs(grad_c_attn_w - grad_c_attn_w_num).max()
        diff_c_proj_w = np.abs(grad_c_proj_w - grad_c_proj_w_num).max()
        
        max_diff = max(diff_x, diff_c_attn_w, diff_c_proj_w)
        
        if max_diff < best_error:
            best_error = max_diff
            best_eps = eps_num
        
        print(f"  {eps_num:<12.0e} {diff_x:<12.2e} {diff_c_attn_w:<14.2e} {diff_c_proj_w:<14.2e}")
    
    print(f"\n{'='*70}")
    print("  CONCLUSAO:")
    print(f"{'='*70}")
    
    if best_error < 1e-5:
        print(f"  [x] Backward da Attention esta CORRETO!")
        print(f"      (melhor erro: {best_error:.2e} com eps={best_eps:.0e})")
    elif best_error < 1e-3:
        print(f"  [~] Backward provavelmente correto, erro numerico marginal")
        print(f"      (melhor erro: {best_error:.2e} com eps={best_eps:.0e})")
    else:
        print(f"  [x] Backward da Attention tem bugs!")
        print(f"      (melhor erro: {best_error:.2e} com eps={best_eps:.0e})")
    
    print("=" * 70)


if __name__ == "__main__":
    test_attention_backward()
