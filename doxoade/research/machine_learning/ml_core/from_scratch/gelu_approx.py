# doxoade/research/machine_learning/ml_core/from_scratch/gelu_approx.py
"""
GELU Aproximado - Otimizacao de Performance.

Baseado no profiling, GELU consome 32.9% do tempo total (5.4s de 16.4s).
Este modulo oferece 4 implementacoes:
  1. GELU_EXACT: Original (lento, preciso)
  2. GELU_SIGMOID_FAST: Aproximacao rapida (x * sigmoid(1.702 * x)) - ERRO ~1%
  3. GELU_SILU: SiLU/Swish (x * sigmoid(x)) - ERRO ~19% (funcao diferente!)
  4. GELU_RELU: ReLU - ERRO ~29% (muito impreciso)

IMPORTANTE: SiLU NAO e uma aproximacao do GELU - e uma funcao diferente!
Usar SiLU muda a arquitetura do modelo. Para manter compatibilidade com
modelos pre-treinados, usar GELU_SIGMOID_FAST.

Autor: Dionisio (Lab ML)
Data: 2027-01-01
"""
import numpy as np
from enum import Enum
from typing import Tuple


class GeluMode(Enum):
    EXACT = "exact"              # GELU original (tanh approximation)
    SIGMOID_FAST = "sigmoid_fast"  # x * sigmoid(1.702 * x) - ERRO ~1%
    SILU = "silu"                # x * sigmoid(x) - ERRO ~19% (funcao diferente!)
    RELU = "relu"                # ReLU - ERRO ~29%


# Constante para aproximacao rapida do GELU
# Fonte: "GELU is approximately x * sigmoid(1.702 * x)"
# Ref: https://github.com/hendrycks/GELUs
GELU_SIGMOID_COEFF = 1.702


# ============================================================================
# FORWARD
# ============================================================================

def gelu_exact(x: np.ndarray) -> np.ndarray:
    """GELU exato (aproximacao com tanh, usada no nanoGPT original)."""
    return 0.5 * x * (1.0 + np.tanh(np.sqrt(2.0 / np.pi) * (x + 0.044715 * x**3)))


def gelu_sigmoid_fast(x: np.ndarray) -> np.ndarray:
    """
    Aproximacao rapida do GELU: x * sigmoid(1.702 * x)
    Erro relativo medio: ~1-2%
    Speedup esperado: 4-6x
    """
    return x * (1.0 / (1.0 + np.exp(-GELU_SIGMOID_COEFF * x)))


def gelu_silu(x: np.ndarray) -> np.ndarray:
    """
    SiLU/Swish: x * sigmoid(x)
    ATENCAO: Esta NAO e uma aproximacao do GELU - e uma funcao DIFERENTE!
    Erro relativo medio vs GELU: ~19%
    Usado em LLaMA e EfficientNet, mas muda a arquitetura.
    """
    return x * (1.0 / (1.0 + np.exp(-x)))


def gelu_relu(x: np.ndarray) -> np.ndarray:
    """ReLU: max(0, x). Mais rapido, mas muito impreciso."""
    return np.maximum(0, x)


def gelu_forward(x: np.ndarray, mode: GeluMode = GeluMode.SIGMOID_FAST) -> Tuple[np.ndarray, dict]:
    """Forward GELU com cache para backward."""
    if mode == GeluMode.EXACT:
        inner = np.sqrt(2.0 / np.pi) * (x + 0.044715 * x**3)
        tanh_inner = np.tanh(inner)
        y = 0.5 * x * (1.0 + tanh_inner)
        cache = {'mode': mode, 'x': x, 'inner': inner, 'tanh_inner': tanh_inner}
    elif mode == GeluMode.SIGMOID_FAST:
        sigmoid_x = 1.0 / (1.0 + np.exp(-GELU_SIGMOID_COEFF * x))
        y = x * sigmoid_x
        cache = {'mode': mode, 'x': x, 'sigmoid_x': sigmoid_x, 'coeff': GELU_SIGMOID_COEFF}
    elif mode == GeluMode.SILU:
        sigmoid_x = 1.0 / (1.0 + np.exp(-x))
        y = x * sigmoid_x
        cache = {'mode': mode, 'x': x, 'sigmoid_x': sigmoid_x, 'coeff': 1.0}
    else:  # RELU
        y = np.maximum(0, x)
        cache = {'mode': mode, 'x': x}
    
    return y, cache


# ============================================================================
# BACKWARD
# ============================================================================

def gelu_backward(grad_y: np.ndarray, cache: dict) -> np.ndarray:
    """Backward GELU dispatchando para a versao correta."""
    mode = cache['mode']
    
    if mode == GeluMode.EXACT:
        return _gelu_exact_backward(grad_y, cache)
    elif mode == GeluMode.SIGMOID_FAST:
        return _gelu_sigmoid_fast_backward(grad_y, cache)
    elif mode == GeluMode.SILU:
        return _gelu_silu_backward(grad_y, cache)
    else:  # RELU
        return _gelu_relu_backward(grad_y, cache)


def _gelu_exact_backward(grad_y: np.ndarray, cache: dict) -> np.ndarray:
    """Backward do GELU exato (lento)."""
    x = cache['x']
    tanh_inner = cache['tanh_inner']
    
    c1 = np.sqrt(2.0 / np.pi)
    sech2 = 1.0 - tanh_inner**2
    u_prime = c1 * (1.0 + 3.0 * 0.044715 * x**2)
    
    grad_x = 0.5 * (1.0 + tanh_inner) + 0.5 * x * sech2 * u_prime
    return grad_y * grad_x


def _gelu_sigmoid_fast_backward(grad_y: np.ndarray, cache: dict) -> np.ndarray:
    """
    Backward da aproximacao rapida: d/dx [x * sigmoid(a*x)]
    = sigmoid(a*x) + x * a * sigmoid(a*x) * (1 - sigmoid(a*x))
    = sigmoid(a*x) * (1 + a * x * (1 - sigmoid(a*x)))
    """
    x = cache['x']
    sigmoid_x = cache['sigmoid_x']
    a = cache['coeff']
    
    grad_x = sigmoid_x * (1.0 + a * x * (1.0 - sigmoid_x))
    return grad_y * grad_x


def _gelu_silu_backward(grad_y: np.ndarray, cache: dict) -> np.ndarray:
    """Backward do SiLU (mesma formula, mas com coeff=1)."""
    x = cache['x']
    sigmoid_x = cache['sigmoid_x']
    a = cache['coeff']
    
    grad_x = sigmoid_x * (1.0 + a * x * (1.0 - sigmoid_x))
    return grad_y * grad_x


def _gelu_relu_backward(grad_y: np.ndarray, cache: dict) -> np.ndarray:
    """Backward do ReLU."""
    x = cache['x']
    return grad_y * (x > 0).astype(grad_y.dtype)


# ============================================================================
# COMPARACAO E VALIDACAO
# ============================================================================

def compare_gelu_variants():
    """Compara as 4 variantes em precisao e performance."""
    import time
    
    print("\n" + "=" * 80)
    print("COMPARACAO: GELU Variants (ATUALIZADO)")
    print("=" * 80)
    
    # Dados de teste (tamanho similar ao usado no NanoGPT)
    np.random.seed(42)
    x = np.random.randn(4, 64, 256).astype(np.float32)  # batch, seq, hidden
    
    print(f"\nInput shape: {x.shape}")
    print(f"Input range: [{x.min():.3f}, {x.max():.3f}]")
    
    # 1. Validar precisao (vs GELU exato)
    print(f"\n[1] Precisao (vs GELU exato):")
    print(f"{'Variante':<20} {'Max Diff':<15} {'Mean Diff':<15} {'Rel Error':<15}")
    print("-" * 65)
    
    y_exact = gelu_exact(x)
    
    variants = [
        ("SIGMOID_FAST", gelu_sigmoid_fast),
        ("SILU", gelu_silu),
        ("RELU", gelu_relu),
    ]
    
    for name, fn in variants:
        y = fn(x)
        max_diff = np.abs(y - y_exact).max()
        mean_diff = np.abs(y - y_exact).mean()
        rel_error = mean_diff / (np.abs(y_exact).mean() + 1e-8)
        print(f"{name:<20} {max_diff:<15.6f} {mean_diff:<15.6f} {rel_error*100:<15.4f}%")
    
    # 2. Benchmark de performance (forward)
    print(f"\n[2] Performance Forward (100 iteracoes):")
    print(f"{'Variante':<20} {'Tempo (ms)':<15} {'Speedup':<15}")
    print("-" * 50)
    
    times = {}
    all_variants = [("EXACT", gelu_exact)] + variants
    for name, fn in all_variants:
        # Warmup
        for _ in range(10):
            fn(x)
        
        # Benchmark
        t0 = time.perf_counter()
        for _ in range(100):
            fn(x)
        t1 = time.perf_counter()
        times[name] = (t1 - t0) * 1000
    
    base_time = times["EXACT"]
    for name, t in times.items():
        speedup = base_time / t
        print(f"{name:<20} {t:<15.2f} {speedup:<15.2f}x")
    
    # 3. Benchmark de backward
    print(f"\n[3] Performance Backward (100 iteracoes):")
    print(f"{'Variante':<20} {'Tempo (ms)':<15} {'Speedup':<15}")
    print("-" * 50)
    
    grad_y = np.random.randn(*x.shape).astype(np.float32)
    
    times_bwd = {}
    for mode in [GeluMode.EXACT, GeluMode.SIGMOID_FAST, GeluMode.SILU, GeluMode.RELU]:
        _, cache = gelu_forward(x, mode)
        
        # Warmup
        for _ in range(10):
            gelu_backward(grad_y, cache)
        
        # Benchmark
        t0 = time.perf_counter()
        for _ in range(100):
            gelu_backward(grad_y, cache)
        t1 = time.perf_counter()
        times_bwd[mode.value] = (t1 - t0) * 1000
    
    base_time_bwd = times_bwd["exact"]
    for name, t in times_bwd.items():
        speedup = base_time_bwd / t
        print(f"{name.upper():<20} {t:<15.2f} {speedup:<15.2f}x")
    
    # 4. Validar backward (gradiente numerico vs analitico)
    print(f"\n[4] Validacao do Backward (gradiente numerico):")
    print(f"{'Variante':<20} {'Max Diff':<15} {'Status':<15}")
    print("-" * 50)
    
    x_small = np.random.randn(2, 4, 8).astype(np.float64)
    grad_y_small = np.random.randn(*x_small.shape).astype(np.float64)
    eps = 1e-5
    
    for mode in [GeluMode.EXACT, GeluMode.SIGMOID_FAST, GeluMode.SILU, GeluMode.RELU]:
        # Forward
        y, cache = gelu_forward(x_small, mode)
        
        # Backward analitico
        grad_x_analytic = gelu_backward(grad_y_small, cache)
        
        # Backward numerico
        grad_x_numeric = np.zeros_like(x_small)
        for i in range(x_small.shape[0]):
            for j in range(x_small.shape[1]):
                for k in range(x_small.shape[2]):
                    x_plus = x_small.copy()
                    x_plus[i, j, k] += eps
                    y_plus, _ = gelu_forward(x_plus, mode)
                    
                    x_minus = x_small.copy()
                    x_minus[i, j, k] -= eps
                    y_minus, _ = gelu_forward(x_minus, mode)
                    
                    grad_x_numeric[i, j, k] = np.sum(grad_y_small * (y_plus - y_minus)) / (2 * eps)
        
        max_diff = np.abs(grad_x_analytic - grad_x_numeric).max()
        status = "[x] OK" if max_diff < 1e-4 else "[!] ERRO"
        print(f"{mode.value.upper():<20} {max_diff:<15.2e} {status:<15}")
    
    print("\n" + "=" * 80)
    print("RECOMENDACAO:")
    print("=" * 80)
    print("  - SIGMOID_FAST: melhor trade-off (precisao ~1-2%, speedup 4-6x)")
    print("    -> COMPATIBILIDADE com GELU original (aproximacao)")
    print("  - SILU: funcao DIFERENTE do GELU (erro 19%), mas rapida")
    print("    -> Usar apenas se quiser mudar arquitetura (ex: LLaMA-style)")
    print("  - EXACT: usar apenas se precisao for critica")
    print("  - RELU: muito impreciso, evitar em transformers")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    compare_gelu_variants()
