    # doxoade/research/machine_leaning/ml_core/mlp.py
"""
Núcleo atômico do Perceptron Multicamadas (MLP).
Objetivo: Implementar forward pass, backward pass (backpropagation) e atualização de pesos.
Concerns: Lógica matemática pura. Sem dependência de CLI, I/O ou frameworks de alto nível.
"""
import numpy as np
from typing import List
from .activations import relu, relu_derivative

class Layer:
    """Representa uma camada densa (Fully Connected) do MLP."""
    def __init__(self, input_size: int, output_size: int):
        # Inicialização Xavier/Glorot para estabilidade do gradiente
        self.W = np.random.randn(input_size, output_size) * np.sqrt(2.0 / input_size)
        self.b = np.zeros((1, output_size))
        self.cache = {} # Armazena 'x' e 'z' para o backward pass

    def forward(self, x: np.ndarray) -> np.ndarray:
        """Fluxo: z = x @ W + b -> a = ReLU(z) -> salva cache."""
        self.cache['x'] = x
        z = np.dot(x, self.W) + self.b
        self.cache['z'] = z
        return relu(z)

    def backward(self, grad_output: np.ndarray, learning_rate: float) -> np.ndarray:
        """
        Fluxo: 
        1. grad_z = grad_output * ReLU'(z)
        2. grad_W = x.T @ grad_z
        3. grad_b = sum(grad_z, axis=0)
        4. grad_x = grad_z @ W.T (para propagar à camada anterior)
        5. Atualizar W e b.
        """
        x = self.cache['x']
        z = self.cache['z']
        m = x.shape[0] # Batch size

        grad_z = grad_output * relu_derivative(z)
        
        grad_W = np.dot(x.T, grad_z) / m
        grad_b = np.sum(grad_z, axis=0, keepdims=True) / m
        grad_x = np.dot(grad_z, self.W.T)

        # Atualização de pesos (Gradient Descent)
        self.W -= learning_rate * grad_W
        self.b -= learning_rate * grad_b

        return grad_x

class MLP:
    """Orquestra as camadas sequenciais do Perceptron Multicamadas."""
    def __init__(self, layer_sizes: List[int]):
        """Ex: [2, 4, 1] cria camada 1 (2->4) e camada 2 (4->1)."""
        self.layers = []
        for i in range(len(layer_sizes) - 1):
            self.layers.append(Layer(layer_sizes[i], layer_sizes[i+1]))

    def forward(self, x: np.ndarray) -> np.ndarray:
        for layer in self.layers:
            x = layer.forward(x)
        return x

    def backward(self, loss_grad: np.ndarray, learning_rate: float):
        # Propagação reversa do gradiente
        grad = loss_grad
        for layer in reversed(self.layers):
            grad = layer.backward(grad, learning_rate)

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do núcleo MLP...")
    
    # Teste 1: Instanciação e Forward Pass
    print("\n[TESTE 1] Forward Pass (2 entradas, 4 ocultas, 1 saída)")
    try:
        model = MLP(layer_sizes=[2, 4, 1])
        dummy_x = np.array([[0.5, -0.5], [0.1, 0.9]]) # Batch de 2
        output = model.forward(dummy_x)
        assert output.shape == (2, 1), f"[ER] Shape esperado (2, 1), obtido {output.shape}"
        print("[OK] Teste 1 passou. Output shape correto.")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")

    # Teste 2: Backward Pass (simulando gradiente da perda)
    print("\n[TESTE 2] Backward Pass e atualização de pesos")
    try:
        dummy_grad = np.ones_like(output) # Gradiente fictício
        model.backward(dummy_grad, learning_rate=0.01)
        print("[OK] Teste 2 passou. Nenhum erro na retropropagação.")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
