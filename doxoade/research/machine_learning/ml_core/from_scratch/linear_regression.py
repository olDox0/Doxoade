# doxoade/research/machine_learning/ml_core/from_scratch/linear_regression.py
"""
Regressão Linear implementada do zero.
Objetivo: Baseline para problemas de regressão com interpretabilidade.
Abordagens:
  1. Equações Normais (solução analítica) - exato, O(n³)
  2. Gradiente Descendente (solução iterativa) - escalável, O(n) por iteração
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional


class LinearRegression:
    """Regressão Linear com suporte a equações normais e gradiente descendente."""
    
    def __init__(self, method: str = 'normal', learning_rate: float = 0.01, 
                 n_iterations: int = 1000, fit_intercept: bool = True):
        """
        Args:
            method: 'normal' (equações normais) ou 'gradient' (gradiente descendente)
            learning_rate: taxa de aprendizado (apenas para method='gradient')
            n_iterations: número de iterações (apenas para method='gradient')
            fit_intercept: se True, adiciona termo de intercepto (bias)
        """
        self.method = method
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.fit_intercept = fit_intercept
        self.weights: Optional[np.ndarray] = None
        self.intercept: float = 0.0
        self.is_fitted = False
    
    def _add_intercept(self, X: np.ndarray) -> np.ndarray:
        """Adiciona coluna de 1s para o intercepto."""
        if not self.fit_intercept:
            return X
        ones = np.ones((X.shape[0], 1))
        return np.hstack([ones, X])
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'LinearRegression':
        """
        Ajusta o modelo aos dados de treino.
        
        Args:
            X: matriz de features (n_samples, n_features)
            y: vetor de targets (n_samples,)
        
        Returns:
            self
        """
        X = np.array(X)
        y = np.array(y)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        if self.fit_intercept:
            X = self._add_intercept(X)
        
        if self.method == 'normal':
            # Equações normais: w = (X^T X)^-1 X^T y
            XtX = X.T @ X
            Xty = X.T @ y
            try:
                weights = np.linalg.solve(XtX, Xty)
            except np.linalg.LinAlgError:
                # Matriz singular, usa pseudoinversa
                weights = np.linalg.lstsq(XtX, Xty, rcond=None)[0]
            
            if self.fit_intercept:
                self.intercept = weights[0]
                self.weights = weights[1:]
            else:
                self.weights = weights
        
        elif self.method == 'gradient':
            # Gradiente descendente
            n_samples, n_features = X.shape
            weights = np.zeros(n_features)
            
            for _ in range(self.n_iterations):
                # Predição
                y_pred = X @ weights
                
                # Gradiente: (1/n) * X^T (y_pred - y)
                gradient = (1 / n_samples) * (X.T @ (y_pred - y))
                
                # Atualização
                weights -= self.learning_rate * gradient
            
            if self.fit_intercept:
                self.intercept = weights[0]
                self.weights = weights[1:]
            else:
                self.weights = weights
        
        else:
            raise ValueError(f"Method '{self.method}' not supported. Use 'normal' or 'gradient'.")
        
        self.is_fitted = True
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz valores para novos dados.
        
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
        
        if self.fit_intercept:
            X = self._add_intercept(X)
            weights = np.concatenate([[self.intercept], self.weights])
        else:
            weights = self.weights
        
        return X @ weights
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula R² (coeficiente de determinação).
        
        Args:
            X: matriz de features
            y: vetor de targets reais
        
        Returns:
            R² score (1.0 = perfeito, 0.0 = baseline, <0 = pior que baseline)
        """
        y = np.array(y)
        y_pred = self.predict(X)
        
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        
        if ss_tot == 0:
            return 0.0
        
        return 1 - (ss_res / ss_tot)
    
    def get_params(self) -> dict:
        """Retorna os parâmetros do modelo."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'weights': self.weights,
            'intercept': self.intercept if self.fit_intercept else 0.0,
            'method': self.method,
        }
    
    def __repr__(self) -> str:
        return (f"LinearRegression(method='{self.method}', "
                f"learning_rate={self.learning_rate}, "
                f"n_iterations={self.n_iterations}, "
                f"fit_intercept={self.fit_intercept})")


# ==========================================
# TESTES
# ==========================================
def test_linear_regression():
    """Testes básicos de regressão linear."""
    print("\n[TESTE] Regressão Linear")
    print("=" * 60)
    
    # Dados sintéticos: y = 2*x1 + 3*x2 + 1 (com ruído)
    np.random.seed(42)
    n_samples = 100
    X = np.random.randn(n_samples, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1 + np.random.randn(n_samples) * 0.1
    
    # Teste 1: Equações Normais
    print("\n[TESTE 1] Equações Normais")
    model_normal = LinearRegression(method='normal')
    model_normal.fit(X, y)
    y_pred = model_normal.predict(X)
    r2 = model_normal.score(X, y)
    
    params = model_normal.get_params()
    print(f"  Coeficientes: {params['weights']}")
    print(f"  Intercepto: {params['intercept']:.4f}")
    print(f"  R²: {r2:.4f}")
    
    assert r2 > 0.99, f"R² muito baixo: {r2}"
    assert np.abs(params['weights'][0] - 2) < 0.1, f"weight[0] incorreto: {params['weights'][0]}"
    assert np.abs(params['weights'][1] - 3) < 0.1, f"weight[1] incorreto: {params['weights'][1]}"
    assert np.abs(params['intercept'] - 1) < 0.1, f"intercept incorreto: {params['intercept']}"
    print("  ✅ Teste 1 passou")
    
    # Teste 2: Gradiente Descendente
    print("\n[TESTE 2] Gradiente Descendente")
    model_gd = LinearRegression(method='gradient', learning_rate=0.1, n_iterations=1000)
    model_gd.fit(X, y)
    y_pred_gd = model_gd.predict(X)
    r2_gd = model_gd.score(X, y)
    
    params_gd = model_gd.get_params()
    print(f"  Coeficientes: {params_gd['weights']}")
    print(f"  Intercepto: {params_gd['intercept']:.4f}")
    print(f"  R²: {r2_gd:.4f}")
    
    assert r2_gd > 0.99, f"R² muito baixo: {r2_gd}"
    print("  ✅ Teste 2 passou")
    
    # Teste 3: Sem intercepto
    print("\n[TESTE 3] Sem Intercepto")
    X_no_intercept = np.random.randn(50, 2)
    y_no_intercept = 2 * X_no_intercept[:, 0] + 3 * X_no_intercept[:, 1] + np.random.randn(50) * 0.1
    
    model_no_intercept = LinearRegression(method='normal', fit_intercept=False)
    model_no_intercept.fit(X_no_intercept, y_no_intercept)
    r2_no_intercept = model_no_intercept.score(X_no_intercept, y_no_intercept)
    
    print(f"  R²: {r2_no_intercept:.4f}")
    assert r2_no_intercept > 0.99, f"R² muito baixo: {r2_no_intercept}"
    print("  ✅ Teste 3 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_linear_regression()