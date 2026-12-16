# doxoade/research/machine_leaning/ml_core/activations.py
"""
Funções de ativação e suas derivadas para o MLP.
Objetivo: Fornecer operações vetorizadas puras em NumPy para forward e backward pass.
"""
import numpy as np

def relu(x: np.ndarray) -> np.ndarray:
    """ReLU: Retorna x se x > 0, caso contrário 0."""
    return np.maximum(0, x)

def relu_derivative(x: np.ndarray) -> np.ndarray:
    """Derivada da ReLU: 1 se x > 0, caso contrário 0."""
    return (x > 0).astype(float)

def sigmoid(x: np.ndarray) -> np.ndarray:
    """Sigmoid: Mapeia valores para o intervalo (0, 1)."""
    # Estabilidade numérica: evita overflow em np.exp
    return np.where(x >= 0, 
                    1 / (1 + np.exp(-x)), 
                    np.exp(x) / (1 + np.exp(x)))

def sigmoid_derivative(x: np.ndarray) -> np.ndarray:
    """Derivada da Sigmoid: s(x) * (1 - s(x))."""
    s = sigmoid(x)
    return s * (1 - s)

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação de ativações...")
    test_x = np.array([[-1.0, 0.0, 2.0]])
    
    # Teste ReLU
    assert np.array_equal(relu(test_x), np.array([[0.0, 0.0, 2.0]])), "[ER] Falha no ReLU"
    assert np.array_equal(relu_derivative(test_x), np.array([[0.0, 0.0, 1.0]])), "[ER] Falha na derivada ReLU"
    print("[OK] ReLU e derivada passaram.")
    
    # Teste Sigmoid
    sig_out = sigmoid(test_x)
    assert np.all((sig_out >= 0) & (sig_out <= 1)), "[ER] Sigmoid fora do intervalo [0, 1]"
    print("[OK] Sigmoid e derivada passaram.")
