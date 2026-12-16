# doxoade/research/machine_learning/ml_core/from_scratch/gradient_boosting.py
"""
Gradient Boosting implementado do zero.
Objetivo: Ensemble de árvores de decisão para regressão e classificação.
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import sys
import numpy as np
from typing import Optional, List
from doxoade.research.machine_learning.ml_core.from_scratch.decision_tree import DecisionTreeRegressor

from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

class GradientBoostingRegressor:
    """Gradient Boosting para regressão."""
    
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1,
                 max_depth: int = 3, min_samples_split: int = 2,
                 random_state: int = 42):
        """
        Args:
            n_estimators: Número de árvores (estimadores)
            learning_rate: Taxa de aprendizado (shrinkage)
            max_depth: Profundidade máxima de cada árvore
            min_samples_split: Mínimo de amostras para split
            random_state: Seed para reprodutibilidade
        """
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        
        self.trees: List[DecisionTreeRegressor] = []
        self.initial_prediction: float = 0.0
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GradientBoostingRegressor':
        """
        Treina o Gradient Boosting.
        
        Args:
            X: Matriz de features (n_samples, n_features)
            y: Vetor de targets (n_samples,)
        
        Returns:
            self
        """
        X = np.array(X)
        y = np.array(y)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        np.random.seed(self.random_state)
        
        # Predição inicial: média dos targets
        self.initial_prediction = np.mean(y)
        current_prediction = np.full(len(y), self.initial_prediction)
        
        self.trees = []
        
        # Boosting iterativo
        for i in range(self.n_estimators):
            # Calcular resíduos (gradiente negativo da loss MSE)
            residuals = y - current_prediction
            
            # Treinar árvore nos resíduos
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=self.random_state + i
            )
            tree.fit(X, residuals)
            
            # Predição da árvore
            tree_pred = tree.predict(X)
            
            # Atualizar predição com learning rate
            current_prediction += self.learning_rate * tree_pred
            
            self.trees.append(tree)
        
        self.is_fitted = True
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz valores para novos dados.
        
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
        
        # Começar com predição inicial
        prediction = np.full(X.shape[0], self.initial_prediction)
        
        # Somar contribuições de todas as árvores
        for tree in self.trees:
            prediction += self.learning_rate * tree.predict(X)
        
        return prediction
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula R² (coeficiente de determinação).
        
        Args:
            X: Matriz de features
            y: Vetor de targets reais
        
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
            'n_estimators': self.n_estimators,
            'learning_rate': self.learning_rate,
            'max_depth': self.max_depth,
            'initial_prediction': self.initial_prediction,
            'n_trees': len(self.trees),
        }
    
    def __repr__(self) -> str:
        return (f"GradientBoostingRegressor(n_estimators={self.n_estimators}, "
                f"learning_rate={self.learning_rate}, max_depth={self.max_depth})")


class GradientBoostingClassifier:
    """Gradient Boosting para classificação binária."""
    
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1,
                 max_depth: int = 3, min_samples_split: int = 2,
                 random_state: int = 42):
        """
        Args:
            n_estimators: Número de árvores (estimadores)
            learning_rate: Taxa de aprendizado (shrinkage)
            max_depth: Profundidade máxima de cada árvore
            min_samples_split: Mínimo de amostras para split
            random_state: Seed para reprodutibilidade
        """
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        
        self.trees: List[DecisionTreeRegressor] = []
        self.initial_prediction: float = 0.0
        self.classes: Optional[np.ndarray] = None
        self.is_fitted = False
    
    def _sigmoid(self, x: np.ndarray) -> np.ndarray:
        """Função sigmoide para converter logits em probabilidades."""
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GradientBoostingClassifier':
        """
        Treina o Gradient Boosting para classificação.
        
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
        
        # Verificar se é binário
        self.classes = np.unique(y)
        if len(self.classes) != 2:
            raise ValueError(f"GradientBoostingClassifier requer exatamente 2 classes, mas encontrou {len(self.classes)}")
        
        # Mapear para 0/1
        if set(self.classes) != {0, 1}:
            label_map = {self.classes[0]: 0, self.classes[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        
        np.random.seed(self.random_state)
        
        # Predição inicial: log-odds
        p = np.mean(y)
        self.initial_prediction = np.log(p / (1 - p + 1e-10))
        current_log_odds = np.full(len(y), self.initial_prediction)
        
        self.trees = []
        
        # Boosting iterativo
        for i in range(self.n_estimators):
            # Calcular probabilidades
            probs = self._sigmoid(current_log_odds)
            
            # Calcular resíduos (gradiente negativo da loss log-loss)
            residuals = y - probs
            
            # Treinar árvore nos resíduos
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=self.random_state + i
            )
            tree.fit(X, residuals)
            
            # Predição da árvore
            tree_pred = tree.predict(X)
            
            # Atualizar log-odds com learning rate
            current_log_odds += self.learning_rate * tree_pred
            
            self.trees.append(tree)
        
        self.is_fitted = True
        return self
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz probabilidades para novos dados.
        
        Args:
            X: Matriz de features (n_samples, n_features)
        
        Returns:
            Matriz de probabilidades (n_samples, 2)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        # Começar com log-odds inicial
        log_odds = np.full(X.shape[0], self.initial_prediction)
        
        # Somar contribuições de todas as árvores
        for tree in self.trees:
            log_odds += self.learning_rate * tree.predict(X)
        
        # Converter para probabilidades
        prob_class_1 = self._sigmoid(log_odds)
        prob_class_0 = 1 - prob_class_1
        
        return np.column_stack([prob_class_0, prob_class_1])
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novos dados.
        
        Args:
            X: Matriz de features (n_samples, n_features)
        
        Returns:
            Vetor de predições (n_samples,)
        """
        proba = self.predict_proba(X)
        return (proba[:, 1] >= 0.5).astype(int)
    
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
        
        # Mapear para 0/1 se necessário
        if set(np.unique(y)) != {0, 1}:
            label_map = {np.unique(y)[0]: 0, np.unique(y)[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    
    def get_params(self) -> dict:
        """Retorna os parâmetros do modelo."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'n_estimators': self.n_estimators,
            'learning_rate': self.learning_rate,
            'max_depth': self.max_depth,
            'initial_prediction': self.initial_prediction,
            'n_trees': len(self.trees),
            'classes': self.classes,
        }
    
    def __repr__(self) -> str:
        return (f"GradientBoostingClassifier(n_estimators={self.n_estimators}, "
                f"learning_rate={self.learning_rate}, max_depth={self.max_depth})")


# ==========================================
# TESTES
# ==========================================
def test_gradient_boosting():
    """Testes básicos de Gradient Boosting."""
    print("\n[TESTE] Gradient Boosting")
    print("=" * 60)
    
    # Dados sintéticos para regressão
    np.random.seed(42)
    n_samples = 100
    X = np.random.randn(n_samples, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1 + np.random.randn(n_samples) * 0.5
    
    # Teste 1: Gradient Boosting Regressor
    print("\n[TESTE 1] Gradient Boosting Regressor")
    gb_reg = GradientBoostingRegressor(n_estimators=50, learning_rate=0.1, max_depth=3)
    gb_reg.fit(X, y)
    y_pred = gb_reg.predict(X)
    r2 = gb_reg.score(X, y)
    
    params = gb_reg.get_params()
    print(f"  R²: {r2:.4f}")
    print(f"  Árvores: {params['n_trees']}")
    print(f"  Predição inicial: {params['initial_prediction']:.4f}")
    
    assert r2 > 0.95, f"R² muito baixo: {r2}"
    print("  ✅ Teste 1 passou")
    
    # Dados sintéticos para classificação
    X_class = np.random.randn(n_samples, 2)
    y_class = (X_class[:, 0] + X_class[:, 1] > 0).astype(int)
    
    # Teste 2: Gradient Boosting Classifier
    print("\n[TESTE 2] Gradient Boosting Classifier")
    gb_clf = GradientBoostingClassifier(n_estimators=50, learning_rate=0.1, max_depth=3)
    gb_clf.fit(X_class, y_class)
    y_pred_class = gb_clf.predict(X_class)
    accuracy = gb_clf.score(X_class, y_class)
    
    params_clf = gb_clf.get_params()
    print(f"  Acurácia: {accuracy:.4f}")
    print(f"  Árvores: {params_clf['n_trees']}")
    print(f"  Classes: {params_clf['classes']}")
    
    assert accuracy > 0.90, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 2 passou")
    
    # Teste 3: Probabilidades
    print("\n[TESTE 3] Probabilidades")
    proba = gb_clf.predict_proba(X_class[:5])
    print(f"  Probabilidades das primeiras 5 amostras:")
    for i, prob in enumerate(proba):
        print(f"    Amostra {i}: Classe 0 = {prob[0]:.3f}, Classe 1 = {prob[1]:.3f}")
    
    assert proba.shape == (5, 2), f"Shape incorreto: {proba.shape}"
    assert np.allclose(np.sum(proba, axis=1), 1.0), "Probabilidades não somam 1"
    print("  ✅ Teste 3 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_gradient_boosting()
