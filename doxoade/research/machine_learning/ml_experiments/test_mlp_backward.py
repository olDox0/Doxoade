# doxoade/research/machine_learning/ml_experiments/test_mlp_backward.py
"""
Teste de Validacao: MLP Backward.
MLP do NanoGPT: Linear -> GELU -> Linear

Autor: Dionisio (Lab ML)
Data: 2026-12-31
"""
import numpy as np


# ============================================================================
# FORWARD
# ============================================================================

def gelu_forward(x: np.ndarray) -> tuple:
    """Forward do GELU (aproximacao tanh)."""
    # GELU(x) = 0.5 * x * (1 + tanh(sqrt(2/pi) * (x + 0.044715 * x^3)))
    c1 = np.sqrt(2.0 / np.pi)
    inner = c1 * (x + 0.044715 * x**3)
    tanh_inner = np.tanh(inner)
    y = 0.5 * x * (1.0 + tanh_inner)
    
    cache = {
        'x': x,
        'inner': inner,
        'tanh_inner': tanh_inner,
    }
    return y, cache


def gelu_backward(grad_y: np.ndarray, cache: dict) -> np.ndarray:
    """Backward do GELU."""
    x = cache['x']
    inner = cache['inner']
    tanh_inner = cache['tanh_inner']
    
    # Derivada:
    # GELU'(x) = 0.5 * (1 + tanh(u)) + 0.5 * x * sech^2(u) * u'
    # onde u = sqrt(2/pi) * (x + 0.044715 * x^3)
    # e u' = sqrt(2/pi) * (1 + 3 * 0.044715 * x^2)
    # sech^2(u) = 1 - tanh^2(u)
    
    c1 = np.sqrt(2.0 / np.pi)
    sech2 = 1.0 - tanh_inner**2
    u_prime = c1 * (1.0 + 3.0 * 0.044715 * x**2)
    
    grad_x = 0.5 * (1.0 + tanh_inner) + 0.5 * x * sech2 * u_prime
    
    return grad_y * grad_x


def linear_forward(x: np.ndarray, W: np.ndarray, b: np.ndarray) -> tuple:
    """Forward de Linear: y = x @ W + b."""
    y = x @ W + b
    cache = {'x': x, 'W': W, 'b': b}
    return y, cache


def linear_backward(grad_y: np.ndarray, cache: dict) -> tuple:
    """
    Backward de Linear.
    grad_W = x.T @ grad_y (somado sobre batch e seq)
    grad_b = sum(grad_y, axis=(0, 1))
    grad_x = grad_y @ W.T
    """
    x = cache['x']
    W = cache['W']
    
    # Reshape para (B*T, D_in) e (B*T, D_out)
    x_shape = x.shape
    grad_y_shape = grad_y.shape
    
    x_flat = x.reshape(-1, x.shape[-1])
    grad_y_flat = grad_y.reshape(-1, grad_y.shape[-1])
    
    grad_W = x_flat.T @ grad_y_flat
    grad_b = np.sum(grad_y_flat, axis=0)
    grad_x = (grad_y_flat @ W.T).reshape(x_shape)
    
    return grad_x, grad_W, grad_b


def mlp_forward(x: np.ndarray, W_fc: np.ndarray, b_fc: np.ndarray,
                W_proj: np.ndarray, b_proj: np.ndarray) -> tuple:
    """Forward completo do MLP: Linear -> GELU -> Linear."""
    h, cache_fc = linear_forward(x, W_fc, b_fc)
    a, cache_gelu = gelu_forward(h)
    y, cache_proj = linear_forward(a, W_proj, b_proj)
    
    cache = {
        'cache_fc': cache_fc,
        'cache_gelu': cache_gelu,
        'cache_proj': cache_proj,
    }
    return y, cache


def mlp_backward(grad_y: np.ndarray, cache: dict) -> tuple:
    """Backward completo do MLP."""
    # Backward do proj
    grad_a, grad_W_proj, grad_b_proj = linear_backward(grad_y, cache['cache_proj'])
    
    # Backward do GELU
    grad_h = gelu_backward(grad_a, cache['cache_gelu'])
    
    # Backward do fc
    grad_x, grad_W_fc, grad_b_fc = linear_backward(grad_h, cache['cache_fc'])
    
    return grad_x, grad_W_fc, grad_b_fc, grad_W_proj, grad_b_proj


# ============================================================================
# TESTE
# ============================================================================

def test_mlp_backward():
    """Testa o backward do MLP com gradiente numerico em float64."""
    print("\n[TESTE] MLP Backward - Validacao")
    print("=" * 70)
    
    # Dimensoes
    B, T, D_in = 2, 4, 8
    D_hidden = 4 * D_in  # 32 (padrao do GPT)
    D_out = D_in  # 8
    
    np.random.seed(42)
    x = np.random.randn(B, T, D_in).astype(np.float64)
    W_fc = np.random.randn(D_in, D_hidden).astype(np.float64) * 0.02
    b_fc = np.random.randn(D_hidden).astype(np.float64) * 0.02
    W_proj = np.random.randn(D_hidden, D_out).astype(np.float64) * 0.02
    b_proj = np.random.randn(D_out).astype(np.float64) * 0.02
    
    # Forward
    y, cache = mlp_forward(x, W_fc, b_fc, W_proj, b_proj)
    
    # Gradiente aleatorio
    grad_y = np.random.randn(B, T, D_out).astype(np.float64)
    
    # Backward analitico
    grad_x, grad_W_fc, grad_b_fc, grad_W_proj, grad_b_proj = mlp_backward(grad_y, cache)
    
    print(f"  Input shape: {x.shape}")
    print(f"  Hidden dim: {D_hidden}")
    print(f"  Output shape: {y.shape}")
    print(f"  Tipo: {x.dtype}")
    
    # Gradiente numerico
    print(f"\n  Validacao com gradiente numerico (float64):")
    print(f"  {'eps':<12} {'grad_x':<12} {'grad_W_fc':<12} {'grad_b_fc':<12} {'grad_W_proj':<12} {'grad_b_proj':<12}")
    print(f"  {'-'*80}")
    
    best_error = float('inf')
    best_eps = None
    
    for eps_num in [1e-3, 1e-4, 1e-5, 1e-6]:
        # grad_x numerico
        grad_x_num = np.zeros_like(x)
        for i in range(B):
            for j in range(T):
                for k in range(D_in):
                    x_plus = x.copy()
                    x_plus[i, j, k] += eps_num
                    y_plus, _ = mlp_forward(x_plus, W_fc, b_fc, W_proj, b_proj)
                    
                    x_minus = x.copy()
                    x_minus[i, j, k] -= eps_num
                    y_minus, _ = mlp_forward(x_minus, W_fc, b_fc, W_proj, b_proj)
                    
                    grad_x_num[i, j, k] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # grad_W_fc numerico
        grad_W_fc_num = np.zeros_like(W_fc)
        for i in range(D_in):
            for j in range(D_hidden):
                W_plus = W_fc.copy()
                W_plus[i, j] += eps_num
                y_plus, _ = mlp_forward(x, W_plus, b_fc, W_proj, b_proj)
                
                W_minus = W_fc.copy()
                W_minus[i, j] -= eps_num
                y_minus, _ = mlp_forward(x, W_minus, b_fc, W_proj, b_proj)
                
                grad_W_fc_num[i, j] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # grad_b_fc numerico
        grad_b_fc_num = np.zeros_like(b_fc)
        for k in range(D_hidden):
            b_plus = b_fc.copy()
            b_plus[k] += eps_num
            y_plus, _ = mlp_forward(x, W_fc, b_plus, W_proj, b_proj)
            
            b_minus = b_fc.copy()
            b_minus[k] -= eps_num
            y_minus, _ = mlp_forward(x, W_fc, b_minus, W_proj, b_proj)
            
            grad_b_fc_num[k] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # grad_W_proj numerico
        grad_W_proj_num = np.zeros_like(W_proj)
        for i in range(D_hidden):
            for j in range(D_out):
                W_plus = W_proj.copy()
                W_plus[i, j] += eps_num
                y_plus, _ = mlp_forward(x, W_fc, b_fc, W_plus, b_proj)
                
                W_minus = W_proj.copy()
                W_minus[i, j] -= eps_num
                y_minus, _ = mlp_forward(x, W_fc, b_fc, W_minus, b_proj)
                
                grad_W_proj_num[i, j] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # grad_b_proj numerico
        grad_b_proj_num = np.zeros_like(b_proj)
        for k in range(D_out):
            b_plus = b_proj.copy()
            b_plus[k] += eps_num
            y_plus, _ = mlp_forward(x, W_fc, b_fc, W_proj, b_plus)
            
            b_minus = b_proj.copy()
            b_minus[k] -= eps_num
            y_minus, _ = mlp_forward(x, W_fc, b_fc, W_proj, b_minus)
            
            grad_b_proj_num[k] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # Comparar
        diff_x = np.abs(grad_x - grad_x_num).max()
        diff_W_fc = np.abs(grad_W_fc - grad_W_fc_num).max()
        diff_b_fc = np.abs(grad_b_fc - grad_b_fc_num).max()
        diff_W_proj = np.abs(grad_W_proj - grad_W_proj_num).max()
        diff_b_proj = np.abs(grad_b_proj - grad_b_proj_num).max()
        
        max_diff = max(diff_x, diff_W_fc, diff_b_fc, diff_W_proj, diff_b_proj)
        
        if max_diff < best_error:
            best_error = max_diff
            best_eps = eps_num
        
        print(f"  {eps_num:<12.0e} {diff_x:<12.2e} {diff_W_fc:<12.2e} {diff_b_fc:<12.2e} {diff_W_proj:<12.2e} {diff_b_proj:<12.2e}")
    
    print(f"\n{'='*70}")
    print("  CONCLUSAO:")
    print(f"{'='*70}")
    
    if best_error < 1e-5:
        print(f"  [x] Backward do MLP esta CORRETO!")
        print(f"      (melhor erro: {best_error:.2e} com eps={best_eps:.0e})")
    elif best_error < 1e-3:
        print(f"  [~] Backward provavelmente correto, erro numerico marginal")
        print(f"      (melhor erro: {best_error:.2e} com eps={best_eps:.0e})")
    else:
        print(f"  [x] Backward do MLP tem bugs!")
        print(f"      (melhor erro: {best_error:.2e} com eps={best_eps:.0e})")
    
    print("=" * 70)


if __name__ == "__main__":
    test_mlp_backward()
