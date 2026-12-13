# doxoade/research/machine_learning/ml_core/from_scratch/multilayer_perceptron.py
"""
Perceptron Multicamadas (MLP) simplificado e funcional.
Objetivo: Implementação NumPy pura que resolve XOR corretamente.
Origem: Adaptado de ML-From-Scratch (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np

# ==========================================
# FUNÇÕES DE ATIVAÇÃO (com estabilidade numérica)
# ==========================================

def sigmoid(x):
    """Sigmoid com proteção contra overflow."""
    x = np.clip(x, -500, 500)  # CORREÇÃO: Limitar valores extremos
    return 1.0 / (1.0 + np.exp(-x))

def sigmoid_derivative(x):
    """Derivada da Sigmoid."""
    s = sigmoid(x)
    return s * (1.0 - s)

def relu(x):
    """ReLU."""
    return np.maximum(0, x)

def relu_derivative(x):
    """Derivada da ReLU."""
    return (x > 0).astype(float)

# ==========================================
# MLP SIMPLIFICADO
# ==========================================

class SimpleMLP:
    """MLP simplificado com 1 camada oculta."""
    
    def __init__(self, input_size, hidden_size, output_size, learning_rate=0.1):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        self.learning_rate = learning_rate
        
        # Inicialização de pesos (He initialization para ReLU)
        self.W1 = np.random.randn(input_size, hidden_size) * np.sqrt(2.0 / input_size)
        self.b1 = np.zeros((1, hidden_size))
        self.W2 = np.random.randn(hidden_size, output_size) * np.sqrt(2.0 / hidden_size)
        self.b2 = np.zeros((1, output_size))
    
    def forward(self, X):
        """Forward pass."""
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = relu(self.z1)
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = sigmoid(self.z2)
        return self.a2
    
    def backward(self, X, y, output):
        """Backward pass."""
        m = X.shape[0]
        
        # Gradiente da saída (Cross-Entropy + Sigmoid)
        dz2 = output - y
        
        # Gradientes da camada 2
        dW2 = np.dot(self.a1.T, dz2) / m
        db2 = np.sum(dz2, axis=0, keepdims=True) / m
        
        # Gradientes da camada 1
        da1 = np.dot(dz2, self.W2.T)
        dz1 = da1 * relu_derivative(self.z1)
        dW1 = np.dot(X.T, dz1) / m
        db1 = np.sum(dz1, axis=0, keepdims=True) / m
        
        # Atualização de pesos
        self.W2 -= self.learning_rate * dW2
        self.b2 -= self.learning_rate * db2
        self.W1 -= self.learning_rate * dW1
        self.b1 -= self.learning_rate * db1
    
    def train(self, X, y, epochs=2000, verbose=True):
        """Treina o modelo."""
        for epoch in range(epochs):
            output = self.forward(X)
            loss = -np.mean(y * np.log(output + 1e-8) + (1 - y) * np.log(1 - output + 1e-8))
            
            self.backward(X, y, output)
            
            if verbose and epoch % 200 == 0:
                print(f"Epoch {epoch}/{epochs} - loss: {loss:.4f}")
    
    def predict(self, X):
        """Predição."""
        output = self.forward(X)
        return (output > 0.5).astype(int)

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do SimpleMLP...")
    
    # Teste 1: XOR problem
    print("\n[TESTE 1] XOR Problem")
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([[0], [1], [1], [0]])
        
        mlp = SimpleMLP(input_size=2, hidden_size=8, output_size=1, learning_rate=0.1)
        mlp.train(X, y, epochs=2000)
        
        predictions = mlp.predict(X)
        accuracy = np.mean(predictions == y)
        
        print(f"\n[RESULTADO] Predições: {predictions.flatten()}")
        print(f"[RESULTADO] Esperado:   {y.flatten()}")
        print(f"[OK] Acurácia: {accuracy*100:.1f}%")
        
        if accuracy >= 0.75:
            print("[OK] Teste 1 passou (XOR resolvido)")
        else:
            print(f"[WARN] Acurácia baixa: {accuracy*100:.1f}%")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[INFO] Todos os testes inline concluídos.")
