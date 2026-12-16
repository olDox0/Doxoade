# doxoade/research/machine_learning/ml_core/from_scratch/naive_bayes.py
"""
Naive Bayes Gaussiano implementado do zero.
Objetivo: Classificador probabilístico para dados contínuos.
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional, List, Dict


class GaussianNaiveBayes:
    """Naive Bayes Gaussiano para classificação."""
    
    def __init__(self):
        self.classes: Optional[np.ndarray] = None
        self.class_priors: Optional[np.ndarray] = None
        self.means: Optional[np.ndarray] = None
        self.variances: Optional[np.ndarray] = None
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GaussianNaiveBayes':
        """
        Ajusta o modelo aos dados de treino.
        
        Args:
            X: matriz de features (n_samples, n_features)
            y: vetor de labels (n_samples,)
        
        Returns:
            self
        """
        X = np.array(X)
        y = np.array(y)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        n_samples, n_features = X.shape
        self.classes = np.unique(y)
        n_classes = len(self.classes)
        
        # Inicializar arrays
        self.class_priors = np.zeros(n_classes)
        self.means = np.zeros((n_classes, n_features))
        self.variances = np.zeros((n_classes, n_features))
        
        # Calcular estatísticas por classe
        for idx, c in enumerate(self.classes):
            X_c = X[y == c]
            self.class_priors[idx] = X_c.shape[0] / n_samples
            self.means[idx] = np.mean(X_c, axis=0)
            self.variances[idx] = np.var(X_c, axis=0) + 1e-9  # suavização
        
        self.is_fitted = True
        return self
    
    def _pdf(self, class_idx: int, x: np.ndarray) -> float:
        """
        Calcula a probabilidade density function (PDF) gaussiana.
        
        Args:
            class_idx: índice da classe
            x: vetor de features (n_features,)
        
        Returns:
            probabilidade (float)
        """
        mean = self.means[class_idx]
        var = self.variances[class_idx]
        
        numerator = np.exp(-((x - mean) ** 2) / (2 * var))
        denominator = np.sqrt(2 * np.pi * var)
        
        return np.prod(numerator / denominator)
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novos dados.
        
        Args:
            X: matriz de features (n_samples, n_features)
        
        Returns:
            vetor de predições (n_samples,)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        y_pred = np.zeros(X.shape[0], dtype=int)
        
        for i, x in enumerate(X):
            posteriors = np.zeros(len(self.classes))
            for idx in range(len(self.classes)):
                prior = np.log(self.class_priors[idx])
                likelihood = np.log(self._pdf(idx, x) + 1e-9)
                posteriors[idx] = prior + likelihood
            y_pred[i] = self.classes[np.argmax(posteriors)]
        
        return y_pred
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Calcula probabilidades para novos dados.
        
        Args:
            X: matriz de features (n_samples, n_features)
        
        Returns:
            matriz de probabilidades (n_samples, n_classes)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        probas = np.zeros((X.shape[0], len(self.classes)))
        
        for i, x in enumerate(X):
            posteriors = np.zeros(len(self.classes))
            for idx in range(len(self.classes)):
                prior = np.log(self.class_priors[idx])
                likelihood = np.log(self._pdf(idx, x) + 1e-9)
                posteriors[idx] = prior + likelihood
            
            # Softmax para converter em probabilidades
            posteriors -= np.max(posteriors)
            exp_posteriors = np.exp(posteriors)
            probas[i] = exp_posteriors / np.sum(exp_posteriors)
        
        return probas
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula acurácia.
        
        Args:
            X: matriz de features
            y: vetor de labels reais
        
        Returns:
            acurácia (0.0 a 1.0)
        """
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    
    def get_params(self) -> Dict:
        """Retorna os parâmetros do modelo."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'classes': self.classes,
            'class_priors': self.class_priors,
            'means': self.means,
            'variances': self.variances,
        }
    
    def __repr__(self) -> str:
        return f"GaussianNaiveBayes()"


# ==========================================
# TESTES
# ==========================================
def test_naive_bayes():
    """Testes básicos de Naive Bayes."""
    print("\n[TESTE] Naive Bayes Gaussiano")
    print("=" * 60)
    
    # Dados sintéticos: 2 classes, 2 features
    np.random.seed(42)
    
    # Classe 0: centrada em (2, 3)
    X0 = np.random.randn(50, 2) + [2, 3]
    y0 = np.zeros(50)
    
    # Classe 1: centrada em (-2, -3)
    X1 = np.random.randn(50, 2) + [-2, -3]
    y1 = np.ones(50)
    
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    # Teste 1: Treinamento e predição
    print("\n[TESTE 1] Treinamento e Predição")
    model = GaussianNaiveBayes()
    model.fit(X, y)
    
    y_pred = model.predict(X)
    accuracy = model.score(X, y)
    
    params = model.get_params()
    print(f"  Classes: {params['classes']}")
    print(f"  Priors: {params['class_priors']}")
    print(f"  Means:\n    Classe 0: {params['means'][0]}")
    print(f"    Classe 1: {params['means'][1]}")
    print(f"  Acurácia: {accuracy:.4f}")
    
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 1 passou")
    
    # Teste 2: Probabilidades
    print("\n[TESTE 2] Probabilidades")
    probas = model.predict_proba(X[:5])
    print(f"  Probabilidades das primeiras 5 amostras:")
    for i, prob in enumerate(probas):
        print(f"    Amostra {i}: Classe 0 = {prob[0]:.3f}, Classe 1 = {prob[1]:.3f}")
    
    assert probas.shape == (5, 2), f"Shape incorreto: {probas.shape}"
    assert np.allclose(np.sum(probas, axis=1), 1.0), "Probabilidades não somam 1"
    print("  ✅ Teste 2 passou")
    
    # Teste 3: Predição em novos dados
    print("\n[TESTE 3] Predição em Novos Dados")
    X_new = np.array([[2, 3], [-2, -3], [0, 0]])
    y_new_pred = model.predict(X_new)
    y_new_proba = model.predict_proba(X_new)
    
    print(f"  X_new = {X_new}")
    print(f"  Predições: {y_new_pred}")
    print(f"  Probabilidades:")
    for i, prob in enumerate(y_new_proba):
        print(f"    {X_new[i]}: Classe 0 = {prob[0]:.3f}, Classe 1 = {prob[1]:.3f}")
    
    assert y_new_pred[0] == 0, f"Esperado classe 0 para [2, 3], mas predito {y_new_pred[0]}"
    assert y_new_pred[1] == 1, f"Esperado classe 1 para [-2, -3], mas predito {y_new_pred[1]}"
    print("  ✅ Teste 3 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_naive_bayes()