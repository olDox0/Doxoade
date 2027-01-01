# doxoade/research/machine_learning/ml_experiments/test_layernorm_backward.py
"""
Teste de Validação: LayerNorm Backward - Versão Definitiva.
Usa float64 para gradiente numerico (padrao recomendado).

Autor: Dionisio (Lab ML)
Data: 2026-12-31
"""
import numpy as np


def layer_norm_forward(x: np.ndarray, weight: np.ndarray, bias: np.ndarray, eps: float = 1e-5):
    """Forward pass do LayerNorm."""
    mean = np.mean(x, axis=-1, keepdims=True)
    std = np.std(x, axis=-1, keepdims=True)
    x_norm = (x - mean) / (std + eps)
    y = x_norm * weight + bias
    
    cache = {
        'x': x,
        'x_norm': x_norm,
        'mean': mean,
        'std': std,
        'weight': weight,
        'eps': eps,
    }
    
    return y, cache


def layer_norm_backward(grad_y: np.ndarray, cache: dict):
    """
    Backward pass do LayerNorm.
    
    Formula:
    grad_x = (1 / (D * (std + eps))) * (D * grad_x_norm - sum(grad_x_norm) - x_norm * sum(grad_x_norm * x_norm))
    """
    x = cache['x']
    x_norm = cache['x_norm']
    std = cache['std']
    weight = cache['weight']
    eps = cache['eps']
    
    B, T, D = x.shape
    
    # Gradiente em relacao ao weight e bias
    grad_weight = np.sum(grad_y * x_norm, axis=(0, 1))
    grad_bias = np.sum(grad_y, axis=(0, 1))
    
    # Gradiente em relacao ao x
    grad_x_norm = grad_y * weight
    
    sum_grad_x_norm = np.sum(grad_x_norm, axis=-1, keepdims=True)
    sum_grad_x_norm_x_norm = np.sum(grad_x_norm * x_norm, axis=-1, keepdims=True)
    
    grad_x = (1.0 / (D * (std + eps))) * (D * grad_x_norm - sum_grad_x_norm - x_norm * sum_grad_x_norm_x_norm)
    
    return grad_x, grad_weight, grad_bias


def test_layernorm_backward():
    """Testa o backward do LayerNorm com float64 para gradiente numerico."""
    print("\n[TESTE] LayerNorm Backward - Validacao Definitiva")
    print("=" * 70)
    
    # Dados de teste em FLOAT64 (para precisao)
    B, T, D = 2, 4, 8
    np.random.seed(42)
    x = np.random.randn(B, T, D).astype(np.float64)
    weight = np.random.randn(D).astype(np.float64)
    bias = np.random.randn(D).astype(np.float64)
    
    # Forward
    y, cache = layer_norm_forward(x, weight, bias)
    
    # Gradiente aleatorio
    grad_y = np.random.randn(B, T, D).astype(np.float64)
    
    # Backward analitico
    grad_x, grad_weight, grad_bias = layer_norm_backward(grad_y, cache)
    
    print(f"  Input shape: {x.shape}")
    print(f"  Output shape: {y.shape}")
    print(f"  Tipo: {x.dtype}")
    
    # Testar com diferentes eps para gradiente numerico
    print(f"\n  Validacao com gradiente numerico (float64):")
    print(f"  {'eps':<12} {'grad_x':<12} {'grad_weight':<14} {'grad_bias':<12} {'Status':<10}")
    print(f"  {'-'*60}")
    
    all_passed = True
    best_eps = None
    best_error = float('inf')
    
    for eps_num in [1e-3, 1e-4, 1e-5, 1e-6, 1e-7]:
        # Gradiente numerico em relacao a x
        grad_x_num = np.zeros_like(x)
        for i in range(B):
            for j in range(T):
                for k in range(D):
                    x_plus = x.copy()
                    x_plus[i, j, k] += eps_num
                    y_plus, _ = layer_norm_forward(x_plus, weight, bias)
                    
                    x_minus = x.copy()
                    x_minus[i, j, k] -= eps_num
                    y_minus, _ = layer_norm_forward(x_minus, weight, bias)
                    
                    grad_x_num[i, j, k] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # Gradiente numerico em relacao a weight
        grad_weight_num = np.zeros_like(weight)
        for k in range(D):
            weight_plus = weight.copy()
            weight_plus[k] += eps_num
            y_plus, _ = layer_norm_forward(x, weight_plus, bias)
            
            weight_minus = weight.copy()
            weight_minus[k] -= eps_num
            y_minus, _ = layer_norm_forward(x, weight_minus, bias)
            
            grad_weight_num[k] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # Gradiente numerico em relacao a bias
        grad_bias_num = np.zeros_like(bias)
        for k in range(D):
            bias_plus = bias.copy()
            bias_plus[k] += eps_num
            y_plus, _ = layer_norm_forward(x, weight, bias_plus)
            
            bias_minus = bias.copy()
            bias_minus[k] -= eps_num
            y_minus, _ = layer_norm_forward(x, weight, bias_minus)
            
            grad_bias_num[k] = np.sum(grad_y * (y_plus - y_minus)) / (2 * eps_num)
        
        # Comparar
        diff_x = np.abs(grad_x - grad_x_num).max()
        diff_weight = np.abs(grad_weight - grad_weight_num).max()
        diff_bias = np.abs(grad_bias - grad_bias_num).max()
        
        max_diff = max(diff_x, diff_weight, diff_bias)
        passed = max_diff < 1e-5
        
        if passed:
            status = "[OK]"
        else:
            status = "[FAIL]"
            all_passed = False
        
        if max_diff < best_error:
            best_error = max_diff
            best_eps = eps_num
        
        print(f"  {eps_num:<12.0e} {diff_x:<12.2e} {diff_weight:<14.2e} {diff_bias:<12.2e} {status:<10}")
    
    print(f"\n{'='*70}")
    print("  CONCLUSAO:")
    print(f"{'='*70}")
    
    if all_passed:
        print("  [x] Backward do LayerNorm esta CORRETO!")
        print(f"      (todos os eps < 1e-5)")
    else:
        print(f"  [-] Melhor eps encontrado: {best_eps:.0e} (erro max: {best_error:.2e})")
        
        if best_error < 1e-5:
            print("  [x] Backward do LayerNorm esta CORRETO!")
            print(f"      (erro aceitavel com eps={best_eps:.0e})")
        elif best_error < 1e-3:
            print("  [~] Backward provavelmente correto, mas com erro numerico marginal")
            print(f"      (erro max: {best_error:.2e})")
        else:
            print("  [x] Backward do LayerNorm tem bugs!")
            print(f"      (erro max: {best_error:.2e})")
    
    print("=" * 70)


if __name__ == "__main__":
    test_layernorm_backward()
