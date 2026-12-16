# doxoade/research/machine_learning/ml_core/from_scratch/lda.py
"""
Linear Discriminant Analysis (LDA) implementado do zero.
Objetivo: Redução dimensional supervisionada e classificação.
Diferença do PCA: LDA usa labels para maximizar separação entre classes.
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional, List


class LDA:
    """Linear Discriminant Analysis para redução dimensional e classificação."""
    
    def __init__(self, n_components: Optional[int] = None):
        """
        Args:
            n_components: Número de componentes para projetar (default: n_classes - 1)
        """
        self.n_components = n_components
        self.scalings_: Optional[np.ndarray] = None
        self.intercept_: Optional[np.ndarray] = None
        self.classes_: Optional[np.ndarray] = None
        self.means_: Optional[List[np.ndarray]] = None
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'LDA':
        """
        Ajusta o modelo LDA aos dados de treino.
        
        Args:
            X: Matriz de features (n_samples, n_features)
            y: Vetor de labels (n_samples,)
        
        Returns:
            self
        """
        X = np.array(X)
        y = np.array(y)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        n_samples, n_features = X.shape
        self.classes_ = np.unique(y)
        n_classes = len(self.classes_)
        
        # Default: n_classes - 1 componentes
        if self.n_components is None:
            self.n_components = min(n_classes - 1, n_features)
        
        # Calcular médias por classe
        self.means_ = []
        for c in self.classes_:
            X_c = X[y == c]
            self.means_.append(np.mean(X_c, axis=0))
        
        # Matriz de dispersão dentro das classes (S_W)
        S_W = np.zeros((n_features, n_features))
        for i, c in enumerate(self.classes_):
            X_c = X[y == c]
            mean_c = self.means_[i]
            diff = X_c - mean_c
            S_W += diff.T @ diff
        
        # Matriz de dispersão entre as classes (S_B)
        overall_mean = np.mean(X, axis=0)
        S_B = np.zeros((n_features, n_features))
        for i, c in enumerate(self.classes_):
            n_c = np.sum(y == c)
            mean_c = self.means_[i]
            diff = (mean_c - overall_mean).reshape(-1, 1)
            S_B += n_c * (diff @ diff.T)
        
        # Resolver problema de autovalor generalizado: S_W⁻¹ S_B w = λw
        # Adicionar pequena regularização para evitar singularidade
        epsilon = 1e-6
        S_W_reg = S_W + epsilon * np.eye(n_features)
        
        try:
            # Calcular autovalores e autovetores
            matrix = np.linalg.inv(S_W_reg) @ S_B
            eigenvalues, eigenvectors = np.linalg.eigh(matrix)
            
            # Ordenar por autovalor decrescente
            idx = np.argsort(eigenvalues)[::-1]
            eigenvalues = eigenvalues[idx]
            eigenvectors = eigenvectors[:, idx]
            
            # Selecionar top n_components
            self.scalings_ = eigenvectors[:, :self.n_components]
            
        except np.linalg.LinAlgError:
            # Fallback: usar SVD
            U, S, Vt = np.linalg.svd(S_B)
            self.scalings_ = Vt[:self.n_components].T
        
        # Calcular intercepto para classificação
        self.intercept_ = np.zeros(n_classes)
        for i, c in enumerate(self.classes_):
            self.intercept_[i] = -0.5 * self.means_[i] @ self.scalings_ @ self.scalings_.T @ self.means_[i]
            self.intercept_[i] += np.log(np.sum(y == c) / n_samples)
        
        self.is_fitted = True
        return self
    
    def transform(self, X: np.ndarray) -> np.ndarray:
        """
        Projeta dados no subespaço LDA.
        
        Args:
            X: Matriz de features (n_samples, n_features)
        
        Returns:
            Dados projetados (n_samples, n_components)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before transform. Call fit() first.")
        
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        return X @ self.scalings_
    
    def fit_transform(self, X: np.ndarray, y: np.ndarray) -> np.ndarray:
        """
        Ajusta o modelo e projeta os dados.
        
        Args:
            X: Matriz de features (n_samples, n_features)
            y: Vetor de labels (n_samples,)
        
        Returns:
            Dados projetados (n_samples, n_components)
        """
        self.fit(X, y)
        return self.transform(X)
    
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
        
        # Projetar dados
        X_transformed = self.transform(X)
        
        # Calcular distância para cada classe no espaço transformado
        n_samples = X.shape[0]
        n_classes = len(self.classes_)
        scores = np.zeros((n_samples, n_classes))
        
        for i, c in enumerate(self.classes_):
            mean_transformed = self.means_[i] @ self.scalings_
            diff = X_transformed - mean_transformed
            scores[:, i] = -np.sum(diff ** 2, axis=1) + self.intercept_[i]
        
        # Predizer classe com maior score
        predicted_indices = np.argmax(scores, axis=1)
        return self.classes_[predicted_indices]
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula acurácia.
        
        Args:
            X: Matriz de features
            y: Vetor de labels reais
        
        Returns:
            Acurácia (0.0 a 1.0)
        """
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    
    def explained_variance_ratio(self) -> np.ndarray:
        """
        Calcula a razão de variância explicada por cada componente.
        
        Returns:
            Array com razões de variância (soma = 1.0)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting explained variance.")
        
        # Calcular variância entre classes projetada
        S_B_projected = self.scalings_.T @ self.scalings_
        eigenvalues = np.diag(S_B_projected)
        
        # Normalizar
        total = np.sum(eigenvalues)
        if total > 0:
            return eigenvalues / total
        return np.zeros_like(eigenvalues)
    
    def get_params(self) -> dict:
        """Retorna os parâmetros do modelo."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'n_components': self.n_components,
            'n_classes': len(self.classes_),
            'classes': self.classes_,
            'explained_variance_ratio': self.explained_variance_ratio(),
        }
    
    def __repr__(self) -> str:
        return f"LDA(n_components={self.n_components})"


# ==========================================
# TESTES
# ==========================================
def test_lda():
    """Testes básicos de LDA."""
    print("\n[TESTE] Linear Discriminant Analysis")
    print("=" * 60)
    
    # Dados sintéticos: 3 classes bem separadas
    np.random.seed(42)
    
    # Classe 0: centrada em (0, 0, 0)
    X0 = np.random.randn(50, 3) + [0, 0, 0]
    y0 = np.zeros(50)
    
    # Classe 1: centrada em (5, 5, 5)
    X1 = np.random.randn(50, 3) + [5, 5, 5]
    y1 = np.ones(50)
    
    # Classe 2: centrada em (-5, 5, -5)
    X2 = np.random.randn(50, 3) + [-5, 5, -5]
    y2 = np.full(50, 2)
    
    X = np.vstack([X0, X1, X2])
    y = np.concatenate([y0, y1, y2])
    
    # Teste 1: Ajuste e transformação
    print("\n[TESTE 1] Ajuste e Transformação")
    lda = LDA(n_components=2)
    lda.fit(X, y)
    X_transformed = lda.transform(X)
    
    params = lda.get_params()
    print(f"  Componentes: {params['n_components']}")
    print(f"  Classes: {params['classes']}")
    print(f"  Variância explicada: {params['explained_variance_ratio']}")
    print(f"  Shape transformado: {X_transformed.shape}")
    
    assert X_transformed.shape == (150, 2), f"Shape incorreto: {X_transformed.shape}"
    print("  ✅ Teste 1 passou")
    
    # Teste 2: Predição
    print("\n[TESTE 2] Predição")
    y_pred = lda.predict(X)
    accuracy = lda.score(X, y)
    
    print(f"  Acurácia: {accuracy:.4f}")
    
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 2 passou")
    
    # Teste 3: Redução dimensional
    print("\n[TESTE 3] Redução Dimensional")
    lda_1d = LDA(n_components=1)
    lda_1d.fit(X, y)
    X_1d = lda_1d.transform(X)
    
    print(f"  Shape 1D: {X_1d.shape}")
    assert X_1d.shape == (150, 1), f"Shape incorreto: {X_1d.shape}"
    print("  ✅ Teste 3 passou")
    
    # Teste 4: Dados novos
    print("\n[TESTE 4] Predição em Dados Novos")
    X_new = np.array([
        [0, 0, 0],      # Classe 0
        [5, 5, 5],      # Classe 1
        [-5, 5, -5],    # Classe 2
    ])
    y_new_pred = lda.predict(X_new)
    
    print(f"  X_new = {X_new}")
    print(f"  Predições: {y_new_pred}")
    
    assert y_new_pred[0] == 0, f"Esperado classe 0, mas predito {y_new_pred[0]}"
    assert y_new_pred[1] == 1, f"Esperado classe 1, mas predito {y_new_pred[1]}"
    assert y_new_pred[2] == 2, f"Esperado classe 2, mas predito {y_new_pred[2]}"
    print("  ✅ Teste 4 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_lda()