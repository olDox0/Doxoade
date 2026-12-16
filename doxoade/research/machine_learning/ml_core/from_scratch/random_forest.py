# doxoade/research/machine_learning/ml_core/from_scratch/random_forest.py
"""
Random Forest implementado do zero.
Objetivo: Ensemble de árvores de decisão para classificação e regressão robusta.
Origem: Implementação própria inspirada em ML-From-Scratch (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import sys
import numpy as np
from pathlib import Path
from typing import Optional, List
from collections import Counter

# CORREÇÃO: Garantir que ml_core esteja no path
_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# CORREÇÃO: Usar import absoluto em vez de relativo
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor

# ==========================================
# RANDOM FOREST CLASSIFIER
# ==========================================

class RandomForestClassifier:
    """Floresta Aleatória para classificação (Ensemble de Decision Trees)."""
    
    def __init__(self, n_estimators: int = 10, max_depth: Optional[int] = None,
                 min_samples_split: int = 2, min_impurity_decrease: float = 0.0,
                 max_features: Optional[str] = "sqrt", random_state: Optional[int] = None):
        """
        Inicializa o Random Forest Classifier.
        
        Args:
            n_estimators: Número de árvores na floresta
            max_depth: Profundidade máxima de cada árvore
            min_samples_split: Mínimo de amostras para dividir um nó
            min_impurity_decrease: Mínimo de ganho de informação para split
            max_features: Número de features a considerar em cada split 
                          ("sqrt", "log2", ou int/float)
            random_state: Semente para reprodutibilidade
        """
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.max_features = max_features
        self.random_state = random_state
        
        self.trees: List[DecisionTreeClassifier] = []
        self.n_classes = None
        self.n_features = None
    
    def _get_n_features_split(self, n_features: int) -> int:
        """Calcula o número de features a serem amostradas em cada split."""
        if self.max_features == "sqrt":
            return int(np.sqrt(n_features))
        elif self.max_features == "log2":
            return int(np.log2(n_features))
        elif isinstance(self.max_features, int):
            return self.max_features
        elif isinstance(self.max_features, float):
            return int(self.max_features * n_features)
        return n_features
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'RandomForestClassifier':
        """
        Constrói a floresta de árvores de decisão.
        
        Args:
            X: Features de treino (n_samples, n_features)
            y: Labels de treino (n_samples,)
        
        Returns:
            self
        """
        X = np.array(X, dtype=float)
        y = np.array(y)
        n_samples, n_features = X.shape
        
        self.n_features = n_features
        self.n_classes = len(np.unique(y))
        self.trees = []
        
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        n_features_split = self._get_n_features_split(n_features)
        
        for i in range(self.n_estimators):
            # 1. Bootstrap sampling (amostragem com reposição)
            bootstrap_idx = np.random.choice(n_samples, size=n_samples, replace=True)
            X_bootstrap = X[bootstrap_idx]
            y_bootstrap = y[bootstrap_idx]
            
            # 2. Criar e treinar a árvore
            tree = DecisionTreeClassifier(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                min_impurity_decrease=self.min_impurity_decrease,
                random_state=self.random_state + i if self.random_state is not None else None
            )
            tree.fit(X_bootstrap, y_bootstrap)
            self.trees.append(tree)
        
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes via votação majoritária de todas as árvores.
        
        Args:
            X: Features (n_samples, n_features)
        
        Returns:
            Classes preditas (n_samples,)
        """
        if not self.trees:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        predictions = np.zeros((n_samples, self.n_estimators))
        
        # Coletar predições de todas as árvores
        for i, tree in enumerate(self.trees):
            predictions[:, i] = tree.predict(X)
        
        # Votação majoritária
        final_predictions = np.zeros(n_samples)
        for i in range(n_samples):
            tree_preds = predictions[i, :]
            most_common = Counter(tree_preds).most_common(1)[0][0]
            final_predictions[i] = most_common
            
        return final_predictions
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula acurácia."""
        predictions = self.predict(X)
        return np.mean(predictions == y)
    
    def get_params(self) -> dict:
        """Retorna parâmetros do estimador."""
        return {
            'n_estimators': self.n_estimators,
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'n_classes': self.n_classes,
            'n_features': self.n_features
        }

# ==========================================
# RANDOM FOREST REGRESSOR
# ==========================================

class RandomForestRegressor:
    """Floresta Aleatória para regressão (Ensemble de Decision Trees)."""
    
    def __init__(self, n_estimators: int = 10, max_depth: Optional[int] = None,
                 min_samples_split: int = 2, min_impurity_decrease: float = 0.0,
                 random_state: Optional[int] = None):
        """
        Inicializa o Random Forest Regressor.
        """
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        
        self.trees: List[DecisionTreeRegressor] = []
        self.n_features = None
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'RandomForestRegressor':
        """
        Constrói a floresta de árvores de decisão para regressão.
        """
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float)
        n_samples, n_features = X.shape
        
        self.n_features = n_features
        self.trees = []
        
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        for i in range(self.n_estimators):
            # Bootstrap sampling
            bootstrap_idx = np.random.choice(n_samples, size=n_samples, replace=True)
            X_bootstrap = X[bootstrap_idx]
            y_bootstrap = y[bootstrap_idx]
            
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                min_impurity_decrease=self.min_impurity_decrease,
                random_state=self.random_state + i if self.random_state is not None else None
            )
            tree.fit(X_bootstrap, y_bootstrap)
            self.trees.append(tree)
        
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz valores via média das predições de todas as árvores.
        """
        if not self.trees:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        predictions = np.zeros((n_samples, self.n_estimators))
        
        for i, tree in enumerate(self.trees):
            predictions[:, i] = tree.predict(X)
        
        # Média das predições
        return np.mean(predictions, axis=1)
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula R² score."""
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    
    def get_params(self) -> dict:
        """Retorna parâmetros do estimador."""
        return {
            'n_estimators': self.n_estimators,
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'n_features': self.n_features
        }

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Random Forest...")
    
    # ==========================================
    # TESTE 1: Classificação (comparação Árvore Única vs Floresta)
    # ==========================================
    print("\n[TESTE 1] Classificação: Árvore Única vs Random Forest")
    try:
        np.random.seed(42)
        
        # Dataset com algum ruído para testar robustez
        X0 = np.random.randn(50, 5) + np.array([-2, -2, 0, 0, 0])
        y0 = np.zeros(50)
        X1 = np.random.randn(50, 5) + np.array([2, 2, 0, 0, 0])
        y1 = np.ones(50)
        
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        
        # Árvore única
        tree = DecisionTreeClassifier(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        tree_acc = tree.score(X_train, y_train)
        
        # Random Forest
        rf = RandomForestClassifier(n_estimators=10, max_depth=5, random_state=42)
        rf.fit(X_train, y_train)
        rf_acc = rf.score(X_train, y_train)
        
        print(f"  Acurácia Árvore Única: {tree_acc*100:.1f}%")
        print(f"  Acurácia Random Forest: {rf_acc*100:.1f}%")
        
        assert rf_acc >= 0.95, f"[ER] Acurácia do RF muito baixa: {rf_acc*100:.1f}%"
        print("[OK] Teste 1 passou (Random Forest funcional)")
        
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 2: Regressão
    # ==========================================
    print("\n[TESTE 2] Regressão: Random Forest Regressor")
    try:
        np.random.seed(42)
        X_train = np.random.rand(100, 2) * 10
        # Função não-linear simples: y = x0^2 + x1
        y_train = X_train[:, 0]**2 + X_train[:, 1] + np.random.randn(100) * 0.5
        
        X_test = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
        y_test = np.array([2.0, 6.0, 12.0]) # 1^2+1, 2^2+2, 3^2+3
        
        rf_reg = RandomForestRegressor(n_estimators=10, max_depth=5, random_state=42)
        rf_reg.fit(X_train, y_train)
        
        predictions = rf_reg.predict(X_test)
        r2 = rf_reg.score(X_test, y_test)
        
        print(f"  Predições: {np.round(predictions, 2)}")
        print(f"  Esperado:  {y_test}")
        print(f"  R² score: {r2:.4f}")
        
        assert r2 > 0.5, f"[ER] R² muito baixo: {r2:.4f}"
        print("[OK] Teste 2 passou")
        
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 3: Validação de parâmetros
    # ==========================================
    print("\n[TESTE 3] Validação de parâmetros")
    try:
        rf = RandomForestClassifier(n_estimators=5, max_depth=3)
        params = rf.get_params()
        
        assert params['n_estimators'] == 5, "[ER] n_estimators incorreto"
        assert params['max_depth'] == 3, "[ER] max_depth incorreto"
        
        print("[OK] Teste 3 passou (get_params funcional)")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
    
    print("\n[INFO] Todos os testes inline concluídos.")
