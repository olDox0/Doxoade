# doxoade/research/machine_learning/ml_core/from_scratch/decision_tree.py
"""
Decision Tree (CART) implementado do zero.
Objetivo: Classificação e regressão via árvores de decisão binárias.
Origem: Implementação própria inspirada em ML-From-Scratch (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional, Tuple, Union
from collections import Counter

# ==========================================
# ESTRUTURA DE DADOS: NÓ DA ÁRVORE
# ==========================================

class Node:
    """Nó da árvore de decisão."""
    
    def __init__(self, feature_idx: Optional[int] = None, threshold: Optional[float] = None,
                 left: Optional['Node'] = None, right: Optional['Node'] = None,
                 value: Optional[Union[float, int]] = None, reduction: float = 0.0):
        """
        Inicializa o nó.
        
        Args:
            feature_idx: Índice da feature usada para split
            threshold: Valor de threshold para split
            left: Filho esquerdo (<= threshold)
            right: Filho direito (> threshold)
            value: Valor de predição (para folhas)
            reduction: Ganho de informação/variância deste split
        """
        self.feature_idx = feature_idx
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value
        self.reduction = reduction
    
    def is_leaf(self) -> bool:
        """Verifica se é um nó folha."""
        return self.value is not None

# ==========================================
# FUNÇÕES AUXILIARES: CRITÉRIOS DE SPLIT
# ==========================================

def gini_impurity(y: np.ndarray) -> float:
    """
    Calcula Gini impurity para classificação.
    Gini = 1 - Σ(p_i²) onde p_i é a proporção da classe i.
    """
    if len(y) == 0:
        return 0.0
    
    _, counts = np.unique(y, return_counts=True)
    probabilities = counts / len(y)
    return 1.0 - np.sum(probabilities ** 2)

def information_gain(y: np.ndarray, y_left: np.ndarray, y_right: np.ndarray) -> float:
    """
    Calcula ganho de informação (redução de Gini).
    IG = Gini(parent) - (n_left/n * Gini(left) + n_right/n * Gini(right))
    """
    n = len(y)
    if n == 0:
        return 0.0
    
    parent_gini = gini_impurity(y)
    n_left, n_right = len(y_left), len(y_right)
    
    if n_left == 0 or n_right == 0:
        return 0.0
    
    weighted_child_gini = (n_left / n) * gini_impurity(y_left) + (n_right / n) * gini_impurity(y_right)
    return parent_gini - weighted_child_gini

def mse_reduction(y: np.ndarray, y_left: np.ndarray, y_right: np.ndarray) -> float:
    """
    Calcula redução de MSE para regressão.
    Reduction = MSE(parent) - (n_left/n * MSE(left) + n_right/n * MSE(right))
    """
    n = len(y)
    if n == 0:
        return 0.0
    
    parent_mse = np.var(y) if len(y) > 0 else 0.0
    n_left, n_right = len(y_left), len(y_right)
    
    if n_left == 0 or n_right == 0:
        return 0.0
    
    left_mse = np.var(y_left) if len(y_left) > 0 else 0.0
    right_mse = np.var(y_right) if len(y_right) > 0 else 0.0
    
    weighted_child_mse = (n_left / n) * left_mse + (n_right / n) * right_mse
    return parent_mse - weighted_child_mse

# ==========================================
# DECISION TREE CLASSIFIER
# ==========================================

class DecisionTreeClassifier:
    """Árvore de decisão para classificação (CART com Gini)."""
    
    def __init__(self, max_depth: Optional[int] = None, min_samples_split: int = 2,
                 min_impurity_decrease: float = 0.0, random_state: Optional[int] = None):
        """
        Inicializa o classificador.
        
        Args:
            max_depth: Profundidade máxima da árvore (None = sem limite)
            min_samples_split: Mínimo de amostras para dividir um nó
            min_impurity_decrease: Mínimo de ganho de informação para split
            random_state: Semente para reprodutibilidade
        """
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.root = None
        self.n_classes = None
        self.n_features = None
        self.tree_depth = 0
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'DecisionTreeClassifier':
        """
        Constrói a árvore de decisão.
        
        Args:
            X: Features de treino (n_samples, n_features)
            y: Labels de treino (n_samples,)
        
        Returns:
            self
        """
        X = np.array(X, dtype=float)
        y = np.array(y)
        
        if X.shape[0] != y.shape[0]:
            raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        
        self.n_features = X.shape[1]
        self.n_classes = len(np.unique(y))
        self.tree_depth = 0
        
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        self.root = self._build_tree(X, y, depth=0)
        return self
    
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int) -> Node:
        """
        Constrói a árvore recursivamente.
        
        Args:
            X: Features do nó atual
            y: Labels do nó atual
            depth: Profundidade atual
        
        Returns:
            Nó da árvore
        """
        n_samples, n_features = X.shape
        
        # Condições de parada
        if (self.max_depth is not None and depth >= self.max_depth) or \
           n_samples < self.min_samples_split or \
           len(np.unique(y)) == 1:
            return self._create_leaf(y)
        
        # Encontrar melhor split
        best_feature, best_threshold, best_reduction = self._find_best_split(X, y)
        
        # Se não encontrou split válido, criar folha
        if best_feature is None or best_reduction < self.min_impurity_decrease:
            return self._create_leaf(y)
        
        # Dividir dados
        left_mask = X[:, best_feature] <= best_threshold
        right_mask = ~left_mask
        
        X_left, y_left = X[left_mask], y[left_mask]
        X_right, y_right = X[right_mask], y[right_mask]
        
        # Se split não divide os dados, criar folha
        if len(y_left) == 0 or len(y_right) == 0:
            return self._create_leaf(y)
        
        # Criar nó interno
        left_child = self._build_tree(X_left, y_left, depth + 1)
        right_child = self._build_tree(X_right, y_right, depth + 1)
        
        self.tree_depth = max(self.tree_depth, depth + 1)
        
        return Node(
            feature_idx=best_feature,
            threshold=best_threshold,
            left=left_child,
            right=right_child,
            reduction=best_reduction
        )
    
    def _find_best_split(self, X: np.ndarray, y: np.ndarray) -> Tuple[Optional[int], Optional[float], float]:
        """
        Encontra o melhor split entre todas as features e thresholds.
        CORREÇÃO: Permite splits com information_gain = 0.0 (necessário para XOR).
        
        Returns:
            (feature_idx, threshold, reduction) ou (None, None, 0.0)
        """
        best_feature = None
        best_threshold = None
        best_reduction = -1.0  # CORREÇÃO: Iniciar com -1.0 em vez de 0.0
        
        n_samples, n_features = X.shape
        
        for feature_idx in range(n_features):
            unique_values = np.unique(X[:, feature_idx])
            
            # Criar thresholds intermediários
            if len(unique_values) > 1:
                thresholds = (unique_values[:-1] + unique_values[1:]) / 2.0
            else:
                continue
            
            # Se muitos thresholds, amostrar
            if len(thresholds) > 20:
                thresholds = np.percentile(thresholds, np.linspace(10, 90, 20))
            
            for threshold in thresholds:
                left_mask = X[:, feature_idx] <= threshold
                right_mask = ~left_mask
                
                y_left, y_right = y[left_mask], y[right_mask]
                
                if len(y_left) == 0 or len(y_right) == 0:
                    continue
                
                reduction = information_gain(y, y_left, y_right)
                
                # CORREÇÃO: Usar >= em vez de > para permitir gain = 0.0
                if reduction >= best_reduction:
                    best_feature = feature_idx
                    best_threshold = threshold
                    best_reduction = reduction
        
        return best_feature, best_threshold, best_reduction

    
    def _create_leaf(self, y: np.ndarray) -> Node:
        """Cria um nó folha com a classe majoritária."""
        counter = Counter(y)
        most_common = counter.most_common(1)[0][0]
        return Node(value=most_common)
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novos dados.
        
        Args:
            X: Features (n_samples, n_features)
        
        Returns:
            Classes preditas (n_samples,)
        """
        if self.root is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X, dtype=float)
        return np.array([self._predict_single(x, self.root) for x in X])
    
    def _predict_single(self, x: np.ndarray, node: Node) -> Union[int, float]:
        """Prediz para um único ponto percorrendo a árvore."""
        if node.is_leaf():
            return node.value
        
        if x[node.feature_idx] <= node.threshold:
            return self._predict_single(x, node.left)
        else:
            return self._predict_single(x, node.right)
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula acurácia."""
        predictions = self.predict(X)
        return np.mean(predictions == y)
    
    def get_params(self) -> dict:
        """Retorna parâmetros do estimador."""
        return {
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'min_impurity_decrease': self.min_impurity_decrease,
            'n_classes': self.n_classes,
            'n_features': self.n_features,
            'tree_depth': self.tree_depth
        }

# ==========================================
# DECISION TREE REGRESSOR
# ==========================================

class DecisionTreeRegressor:
    """Árvore de decisão para regressão (CART com MSE)."""
    
    def __init__(self, max_depth: Optional[int] = None, min_samples_split: int = 2,
                 min_impurity_decrease: float = 0.0, random_state: Optional[int] = None):
        """
        Inicializa o regressor.
        
        Args:
            max_depth: Profundidade máxima da árvore (None = sem limite)
            min_samples_split: Mínimo de amostras para dividir um nó
            min_impurity_decrease: Mínimo de redução de MSE para split
            random_state: Semente para reprodutibilidade
        """
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.root = None
        self.n_features = None
        self.tree_depth = 0
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'DecisionTreeRegressor':
        """
        Constrói a árvore de decisão para regressão.
        
        Args:
            X: Features de treino (n_samples, n_features)
            y: Valores alvo de treino (n_samples,)
        
        Returns:
            self
        """
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float)
        
        if X.shape[0] != y.shape[0]:
            raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        
        self.n_features = X.shape[1]
        self.tree_depth = 0
        
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        self.root = self._build_tree(X, y, depth=0)
        return self
    
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int) -> Node:
        """Constrói a árvore recursivamente (regressão)."""
        n_samples, n_features = X.shape
        
        # Condições de parada
        if (self.max_depth is not None and depth >= self.max_depth) or \
           n_samples < self.min_samples_split or \
           np.var(y) < 1e-10:
            return Node(value=np.mean(y))
        
        # Encontrar melhor split
        best_feature, best_threshold, best_reduction = self._find_best_split(X, y)
        
        # Se não encontrou split válido, criar folha
        if best_feature is None or best_reduction < self.min_impurity_decrease:
            return Node(value=np.mean(y))
        
        # Dividir dados
        left_mask = X[:, best_feature] <= best_threshold
        right_mask = ~left_mask
        
        X_left, y_left = X[left_mask], y[left_mask]
        X_right, y_right = X[right_mask], y[right_mask]
        
        # Se split não divide os dados, criar folha
        if len(y_left) == 0 or len(y_right) == 0:
            return Node(value=np.mean(y))
        
        # Criar nó interno
        left_child = self._build_tree(X_left, y_left, depth + 1)
        right_child = self._build_tree(X_right, y_right, depth + 1)
        
        self.tree_depth = max(self.tree_depth, depth + 1)
        
        return Node(
            feature_idx=best_feature,
            threshold=best_threshold,
            left=left_child,
            right=right_child,
            reduction=best_reduction
        )
    
    def _find_best_split(self, X: np.ndarray, y: np.ndarray) -> Tuple[Optional[int], Optional[float], float]:
        """Encontra o melhor split para regressão (MSE reduction)."""
        best_feature = None
        best_threshold = None
        best_reduction = 0.0
        
        n_samples, n_features = X.shape
        
        for feature_idx in range(n_features):
            thresholds = np.unique(X[:, feature_idx])
            
            # Se muitos thresholds únicos, amostrar
            if len(thresholds) > 20:
                thresholds = np.percentile(X[:, feature_idx], np.linspace(10, 90, 20))
            
            for threshold in thresholds:
                left_mask = X[:, feature_idx] <= threshold
                right_mask = ~left_mask
                
                y_left, y_right = y[left_mask], y[right_mask]
                
                if len(y_left) == 0 or len(y_right) == 0:
                    continue
                
                reduction = mse_reduction(y, y_left, y_right)
                
                if reduction > best_reduction:
                    best_feature = feature_idx
                    best_threshold = threshold
                    best_reduction = reduction
        
        return best_feature, best_threshold, best_reduction
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz valores para novos dados.
        
        Args:
            X: Features (n_samples, n_features)
        
        Returns:
            Valores preditos (n_samples,)
        """
        if self.root is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X, dtype=float)
        return np.array([self._predict_single(x, self.root) for x in X])
    
    def _predict_single(self, x: np.ndarray, node: Node) -> float:
        """Prediz para um único ponto percorrendo a árvore."""
        if node.is_leaf():
            return node.value
        
        if x[node.feature_idx] <= node.threshold:
            return self._predict_single(x, node.left)
        else:
            return self._predict_single(x, node.right)
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula R² score."""
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    
    def get_params(self) -> dict:
        """Retorna parâmetros do estimador."""
        return {
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'min_impurity_decrease': self.min_impurity_decrease,
            'n_features': self.n_features,
            'tree_depth': self.tree_depth
        }

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Decision Tree...")
    
    # ==========================================
    # TESTE 1: Classificação XOR (não-linear)
    # ==========================================
    print("\n[TESTE 1] Classificação XOR (não-linear)")
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([0, 1, 1, 0])
        
        tree = DecisionTreeClassifier(max_depth=3, random_state=42)
        tree.fit(X, y)
        
        predictions = tree.predict(X)
        accuracy = tree.score(X, y)
        
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y}")
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        
        assert accuracy >= 0.75, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 1 passou (XOR resolvido)")
        
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 2: Classificação linear (2 classes)
    # ==========================================
    print("\n[TESTE 2] Classificação linear (2 classes gaussianas)")
    try:
        np.random.seed(42)
        
        # Classe 0: centrada em (-2, -2)
        X0 = np.random.randn(50, 2) + np.array([-2, -2])
        y0 = np.zeros(50)
        
        # Classe 1: centrada em (2, 2)
        X1 = np.random.randn(50, 2) + np.array([2, 2])
        y1 = np.ones(50)
        
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        
        tree = DecisionTreeClassifier(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        
        accuracy = tree.score(X_train, y_train)
        
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        
        assert accuracy >= 0.95, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 2 passou")
        
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 3: Regressão (função linear)
    # ==========================================
    print("\n[TESTE 3] Regressão (função linear y = 2x + noise)")
    try:
        np.random.seed(42)
        X_train = np.random.rand(100, 1) * 10
        y_train = 2 * X_train.flatten() + np.random.randn(100) * 0.5
        
        tree = DecisionTreeRegressor(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        
        X_test = np.array([[1.0], [5.0], [9.0]])
        y_test = np.array([2.0, 10.0, 18.0])
        
        predictions = tree.predict(X_test)
        r2 = tree.score(X_test, y_test)
        
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y_test}")
        print(f"  R² score: {r2:.4f}")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        
        assert r2 > 0.5, f"[ER] R² muito baixo: {r2:.4f}"
        print("[OK] Teste 3 passou")
        
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 4: Validação de parâmetros
    # ==========================================
    print("\n[TESTE 4] Validação de parâmetros")
    try:
        # Testar max_depth inválido
        tree = DecisionTreeClassifier(max_depth=0)
        tree.fit(np.array([[1, 2], [3, 4]]), np.array([0, 1]))
        # max_depth=0 deve criar uma folha única
        assert tree.tree_depth == 0, f"[ER] tree_depth deveria ser 0, foi {tree.tree_depth}"
        
        print("[OK] Teste 4 passou (validações funcionando)")
    except Exception as e:
        print(f"[FALHA] Teste 4: {e}")
    
    print("\n[INFO] Todos os testes inline concluídos.")
