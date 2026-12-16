# doxoade/research/machine_learning/ml_core/from_scratch/perceptron.py
"""
Perceptron implementado do zero.
Objetivo: Classificador linear simples, base histórica das redes neurais.
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional


class Perceptron:
    """Perceptron para classificação binária."""
    
    def __init__(self, learning_rate: float = 0.01, n_iterations: int = 1000, 
                 random_state: int = 42):
        """
        Args:
            learning_rate: Taxa de aprendizado
            n_iterations: Número de épocas
            random_state: Seed para reprodutibilidade
        """
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.random_state = random_state
        self.weights: Optional[np.ndarray] = None
        self.bias: float = 0.0
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'Perceptron':
        """
        Treina o perceptron.
        
        Args:
            X: Matriz de features (n_samples, n_features)
            y: Vetor de labels (n_samples,) - deve ser 0 ou 1
        
        Returns:
            self
        """
        X = np.array(X)
        y = np.array(y)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        # Converter labels para 0/1 se necessário
        unique_labels = np.unique(y)
        if len(unique_labels) != 2:
            raise ValueError(f"Perceptron requer exatamente 2 classes, mas encontrou {len(unique_labels)}")
        
        if set(unique_labels) != {0, 1}:
            label_map = {unique_labels[0]: 0, unique_labels[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        
        n_samples, n_features = X.shape
        
        # Inicializar pesos
        rgen = np.random.RandomState(self.random_state)
        self.weights = rgen.normal(loc=0.0, scale=0.01, size=n_features)
        self.bias = 0.0
        
        # Treinamento
        for _ in range(self.n_iterations):
            for xi, target in zip(X, y):
                prediction = self.predict_sample(xi)
                update = self.learning_rate * (target - prediction)
                self.weights += update * xi
                self.bias += update
        
        self.is_fitted = True
        return self
    
    def predict_sample(self, x: np.ndarray) -> int:
        """Prediz classe para uma amostra."""
        linear_output = np.dot(x, self.weights) + self.bias
        return 1 if linear_output > 0 else 0
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novos dados.
        
        Args:
            X: Matriz de features (n_samples, n_features)
        
        Returns:
            Vetor de predições (n_samples,)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        linear_output = np.dot(X, self.weights) + self.bias
        return np.where(linear_output > 0, 1, 0)
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula acurácia.
        
        Args:
            X: Matriz de features
            y: Vetor de labels reais
        
        Returns:
            Acurácia (0.0 a 1.0)
        """
        y = np.array(y)
        
        # Converter labels para 0/1 se necessário
        unique_labels = np.unique(y)
        if set(unique_labels) != {0, 1}:
            label_map = {unique_labels[0]: 0, unique_labels[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    
    def get_params(self) -> dict:
        """Retorna os parâmetros do modelo."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'weights': self.weights,
            'bias': self.bias,
        }
    
    def __repr__(self) -> str:
        return (f"Perceptron(learning_rate={self.learning_rate}, "
                f"n_iterations={self.n_iterations}, "
                f"random_state={self.random_state})")


# ==========================================
# TESTES
# ==========================================
def test_perceptron():
    """Testes básicos de Perceptron."""
    print("\n[TESTE] Perceptron")
    print("=" * 60)
    
    # Dados sintéticos: 2 classes linearmente separáveis
    np.random.seed(42)
    
    # Classe 0: centrada em (-2, -2)
    X0 = np.random.randn(50, 2) + [-2, -2]
    y0 = np.zeros(50)
    
    # Classe 1: centrada em (2, 2)
    X1 = np.random.randn(50, 2) + [2, 2]
    y1 = np.ones(50)
    
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    # Teste 1: Treinamento e predição
    print("\n[TESTE 1] Treinamento e Predição")
    perceptron = Perceptron(learning_rate=0.1, n_iterations=100)
    perceptron.fit(X, y)
    
    y_pred = perceptron.predict(X)
    accuracy = perceptron.score(X, y)
    
    params = perceptron.get_params()
    print(f"  Pesos: {params['weights']}")
    print(f"  Bias: {params['bias']:.4f}")
    print(f"  Acurácia: {accuracy:.4f}")
    
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 1 passou")
    
    # Teste 2: Predição em novos dados
    print("\n[TESTE 2] Predição em Novos Dados")
    X_new = np.array([[-2, -2], [2, 2], [0, 0]])
    y_new_pred = perceptron.predict(X_new)
    
    print(f"  X_new = {X_new}")
    print(f"  Predições: {y_new_pred}")
    
    assert y_new_pred[0] == 0, f"Esperado classe 0 para [-2, -2], mas predito {y_new_pred[0]}"
    assert y_new_pred[1] == 1, f"Esperado classe 1 para [2, 2], mas predito {y_new_pred[1]}"
    print("  ✅ Teste 2 passou")
    
    # Teste 3: Dados não-linearmente separáveis (XOR)
    print("\n[TESTE 3] Perceptron em dados não-lineares (XOR)")
    X_xor = np.array([
        [0, 0], [0, 1], [1, 0], [1, 1],
    ])
    y_xor = np.array([0, 1, 1, 0])  # XOR
    
    perceptron_xor = Perceptron(learning_rate=0.1, n_iterations=100)
    perceptron_xor.fit(X_xor, y_xor)
    
    accuracy_xor = perceptron_xor.score(X_xor, y_xor)
    print(f"  Acurácia XOR: {accuracy_xor:.4f}")
    
    # Perceptron não resolve XOR (esperado)
    if accuracy_xor < 1.0:
        print("  ⚠️  Perceptron não resolve XOR (limitação conhecida)")
    else:
        print("  ✅ Teste 3 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_perceptron()