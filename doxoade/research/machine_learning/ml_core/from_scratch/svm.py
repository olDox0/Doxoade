# doxoade/research/machine_learning/ml_core/from_scratch/svm.py
"""
Support Vector Machine implementada do zero.
Objetivo: Classificador de margem máxima com suporte a kernels.
Abordagens:
  1. SVM Linear (gradiente descendente com hinge loss)
  2. SVM com Kernel RBF (Gaussiano)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional, Tuple


class SVM:
    """Support Vector Machine com suporte a kernels."""
    
    def __init__(self, C: float = 1.0, kernel: str = 'linear', 
                 gamma: float = 0.1, learning_rate: float = 0.01,
                 n_iterations: int = 1000, tol: float = 1e-4):
        """
        Args:
            C: Parâmetro de regularização (maior C = menos regularização)
            kernel: 'linear' ou 'rbf' (Gaussiano)
            gamma: Parâmetro do kernel RBF (1 / (2 * sigma^2))
            learning_rate: Taxa de aprendizado para gradiente descendente
            n_iterations: Número de iterações do gradiente descendente
            tol: Tolerância para convergência
        """
        self.C = C
        self.kernel = kernel
        self.gamma = gamma
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.tol = tol
        
        self.weights: Optional[np.ndarray] = None
        self.bias: float = 0.0
        self.support_vectors: Optional[np.ndarray] = None
        self.support_vector_labels: Optional[np.ndarray] = None
        self.alphas: Optional[np.ndarray] = None
        self.X_train: Optional[np.ndarray] = None
        self.is_fitted = False
        self._last_loss = 0
    
    def _linear_kernel(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
        """Kernel linear: K(x, y) = x · y"""
        return X1 @ X2.T
    
    def _rbf_kernel(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
        """Kernel RBF (Gaussiano): K(x, y) = exp(-gamma * ||x - y||^2)"""
        sq_dists = np.sum(X1**2, axis=1).reshape(-1, 1) + np.sum(X2**2, axis=1) - 2 * X1 @ X2.T
        return np.exp(-self.gamma * sq_dists)
    
    def _compute_kernel(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
        """Computa a matriz de kernel."""
        if self.kernel == 'linear':
            return self._linear_kernel(X1, X2)
        elif self.kernel == 'rbf':
            return self._rbf_kernel(X1, X2)
        else:
            raise ValueError(f"Kernel '{self.kernel}' não suportado. Use 'linear' ou 'rbf'.")
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'SVM':
        """
        Treina o SVM usando gradiente descendente.
        
        Args:
            X: Matriz de features (n_samples, n_features)
            y: Vetor de labels (n_samples,) - deve ser +1 ou -1
        
        Returns:
            self
        """
        X = np.array(X)
        y = np.array(y)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        # Converter labels para +1/-1 se necessário
        unique_labels = np.unique(y)
        if len(unique_labels) != 2:
            raise ValueError(f"SVM requer exatamente 2 classes, mas encontrou {len(unique_labels)}")
        
        if set(unique_labels) != {-1, 1}:
            # Mapear para +1/-1
            label_map = {unique_labels[0]: -1, unique_labels[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        
        n_samples, n_features = X.shape
        
        if self.kernel == 'linear':
            # SVM Linear: gradiente descendente direto
            self.weights = np.zeros(n_features)
            self.bias = 0.0
            
            for iteration in range(self.n_iterations):
                # Calcular margens
                margins = y * (X @ self.weights + self.bias)
                
                # Gradiente da hinge loss + regularização L2
                grad_w = self.C * np.zeros(n_features)
                grad_b = 0.0
                
                for i in range(n_samples):
                    if margins[i] < 1:
                        grad_w -= y[i] * X[i]
                        grad_b -= y[i]
                
                grad_w += self.weights  # Regularização L2
                
                # Atualização
                self.weights -= self.learning_rate * grad_w
                self.bias -= self.learning_rate * grad_b
                
                # Verificar convergência
                if iteration > 0 and iteration % 100 == 0:
                    loss = self._compute_loss(X, y)
                    if abs(loss - self._last_loss) < self.tol:
                        break
                    self._last_loss = loss
            
            self.X_train = X
            self.support_vectors = X[y * (X @ self.weights + self.bias) <= 1.01]
            self.is_fitted = True
            
        else:  # kernel RBF
            # SVM com kernel: armazenar dados de treino
            self.X_train = X
            self.alphas = np.zeros(n_samples)
            self.bias = 0.0
            
            # Gradiente descendente nos alphas
            K = self._compute_kernel(X, X)
            
            for iteration in range(self.n_iterations):
                for i in range(n_samples):
                    # Calcular predição
                    pred = np.sum(self.alphas * y * K[i]) + self.bias
                    
                    # Verificar condição KKT
                    if y[i] * pred < 1:
                        self.alphas[i] += self.learning_rate * (1 - y[i] * pred)
                        self.alphas[i] = min(self.alphas[i], self.C)
                    
                    # Atualizar bias
                    self.bias = np.mean(y - np.sum(self.alphas * y * K, axis=1))
            
            # Identificar support vectors (alphas > 0)
            sv_indices = self.alphas > 1e-5
            self.support_vectors = X[sv_indices]
            self.support_vector_labels = y[sv_indices]
            self.alphas = self.alphas[sv_indices]
            self.is_fitted = True
        
        return self
    
    def _compute_loss(self, X: np.ndarray, y: np.ndarray) -> float:
        """Computa a hinge loss + regularização L2."""
        margins = y * (X @ self.weights + self.bias)
        hinge_loss = np.maximum(0, 1 - margins)
        regularization = 0.5 * np.sum(self.weights ** 2)
        return np.mean(hinge_loss) + self.C * regularization
    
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
        
        if self.kernel == 'linear':
            scores = X @ self.weights + self.bias
            return np.sign(scores)
        else:  # kernel RBF
            K = self._compute_kernel(X, self.support_vectors)
            scores = np.sum(self.alphas * self.support_vector_labels * K, axis=1) + self.bias
            return np.sign(scores)
    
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
        
        # Converter labels para +1/-1 se necessário
        unique_labels = np.unique(y)
        if set(unique_labels) != {-1, 1}:
            label_map = {unique_labels[0]: -1, unique_labels[1]: 1}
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
            'n_support_vectors': len(self.support_vectors) if self.support_vectors is not None else 0,
            'kernel': self.kernel,
            'C': self.C,
        }
    
    def __repr__(self) -> str:
        return (f"SVM(C={self.C}, kernel='{self.kernel}', "
                f"gamma={self.gamma}, learning_rate={self.learning_rate})")


# ==========================================
# TESTES
# ==========================================
def test_svm():
    """Testes básicos de SVM."""
    print("\n[TESTE] Support Vector Machine")
    print("=" * 60)
    
    # Dados sintéticos: 2 classes linearmente separáveis
    np.random.seed(42)
    
    # Classe -1: centrada em (-2, -2)
    X_neg = np.random.randn(50, 2) + [-2, -2]
    y_neg = -np.ones(50)
    
    # Classe +1: centrada em (2, 2)
    X_pos = np.random.randn(50, 2) + [2, 2]
    y_pos = np.ones(50)
    
    X = np.vstack([X_neg, X_pos])
    y = np.concatenate([y_neg, y_pos])
    
    # Teste 1: SVM Linear
    print("\n[TESTE 1] SVM Linear")
    svm_linear = SVM(C=1.0, kernel='linear', learning_rate=0.01, n_iterations=1000)
    svm_linear.fit(X, y)
    
    y_pred = svm_linear.predict(X)
    accuracy = svm_linear.score(X, y)
    
    params = svm_linear.get_params()
    print(f"  Kernel: {params['kernel']}")
    print(f"  Support Vectors: {params['n_support_vectors']}")
    print(f"  Acurácia: {accuracy:.4f}")
    
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 1 passou")
    
    # Teste 2: SVM RBF
    print("\n[TESTE 2] SVM RBF (Gaussiano)")
    svm_rbf = SVM(C=1.0, kernel='rbf', gamma=0.5, learning_rate=0.01, n_iterations=1000)
    svm_rbf.fit(X, y)
    
    y_pred_rbf = svm_rbf.predict(X)
    accuracy_rbf = svm_rbf.score(X, y)
    
    params_rbf = svm_rbf.get_params()
    print(f"  Kernel: {params_rbf['kernel']}")
    print(f"  Support Vectors: {params_rbf['n_support_vectors']}")
    print(f"  Acurácia: {accuracy_rbf:.4f}")
    
    assert accuracy_rbf > 0.95, f"Acurácia muito baixa: {accuracy_rbf}"
    print("  ✅ Teste 2 passou")
    
    # Teste 3: Dados não-linearmente separáveis (XOR-like)
    print("\n[TESTE 3] SVM RBF em dados não-lineares")
    np.random.seed(42)
    
    # Criar padrão XOR
    X_xor = np.array([
        [-1, -1], [-1, 1], [1, -1], [1, 1],
        [-0.9, -0.9], [-0.9, 0.9], [0.9, -0.9], [0.9, 0.9],
    ])
    y_xor = np.array([-1, 1, 1, -1, -1, 1, 1, -1])
    
    svm_xor = SVM(C=10.0, kernel='rbf', gamma=2.0, learning_rate=0.01, n_iterations=2000)
    svm_xor.fit(X_xor, y_xor)
    
    accuracy_xor = svm_xor.score(X_xor, y_xor)
    print(f"  Acurácia XOR: {accuracy_xor:.4f}")
    
    assert accuracy_xor > 0.8, f"Acurácia XOR muito baixa: {accuracy_xor}"
    print("  ✅ Teste 3 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_svm()
