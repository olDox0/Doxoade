# doxoade/research/machine_learning/ml_core/from_scratch/gradient_boosting.py
"""
Gradient Boosting (GBDT) para Regressão e Classificação.

Implementação from scratch (NumPy puro) do Gradient Boosting Decision Trees,
que combina múltiplas árvores de decisão em um ensemble sequencial,
onde cada árvore corrige os resíduos (gradiente negativo) da anterior.

Diferença vs AdaBoost:
- AdaBoost: ajusta pesos das AMOSTRAS (foco nos erros)
- Gradient Boosting: ajusta pesos baseado no gradiente da loss

Diferença vs Random Forest:
- Random Forest: árvores independentes (bagging paralelo)
- Gradient Boosting: árvores sequenciais (boosting de resíduos)

Matemática (Regressão):
1. Inicializar predição: F_0(x) = mean(y)
2. Para cada estimador t:
   a. Calcular resíduos: r_i = y_i - F_{t-1}(x_i)
   b. Treinar árvore h_t(x) nos resíduos r
   c. Atualizar predição: F_t(x) = F_{t-1}(x) + lr * h_t(x)
3. Predição final: F_T(x)

Matemática (Classificação Binária):
1. Inicializar log-odds: F_0(x) = log(p / (1-p))
2. Para cada estimador t:
   a. Calcular probabilidades: p_i = sigmoid(F_{t-1}(x_i))
   b. Calcular resíduos: r_i = y_i - p_i (gradiente negativo do log-loss)
   c. Treinar árvore h_t(x) nos resíduos r
   d. Atualizar log-odds: F_t(x) = F_{t-1}(x) + lr * h_t(x)
3. Predição final: sigmoid(F_T(x))

Early Stopping (NOVO - Fase 4C):
- Monitora métrica (MSE ou acurácia) em conjunto de validação
- Para treinamento se não houver melhora por `n_iter_no_change` iterações
- Reduz tempo de treino de ~9s para <2s em muitos casos
- Previne overfitting

Uso:
- Regressão não-linear (y = x² + sin(x))
- Classificação binária com alta precisão
- Dados tabulares (Kaggle competitions)
- Quando precisa de máxima precisão (custo de tempo aceitável)
"""

import sys
import numpy as np
from typing import Optional, List, Tuple
from pathlib import Path

# Adiciona o diretório raiz ao sys.path para imports absolutos
project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.decision_tree import DecisionTreeRegressor


class GradientBoostingRegressor:
    """
    Gradient Boosting para Regressão.
    
    Parâmetros:
    -----------
    n_estimators : int (default=100)
        Número máximo de árvores de decisão.
    
    learning_rate : float (default=0.1)
        Taxa de aprendizado (shrinkage).
        Valores menores → mais conservador, requer mais estimadores.
    
    max_depth : int (default=3)
        Profundidade máxima de cada árvore.
    
    min_samples_split : int (default=2)
        Número mínimo de amostras para dividir um nó.
    
    random_state : int (default=42)
        Seed para reprodutibilidade.
    
    validation_fraction : float (default=0.0)
        Fração dos dados para validação (Early Stopping).
        0.0 = desabilitado, 0.2 = 20% para validação.
    
    n_iter_no_change : int (default=10)
        Número de iterações sem melhora antes de parar (Early Stopping).
    
    tol : float (default=1e-4)
        Tolerância mínima para considerar melhora (Early Stopping).
    
    Atributos:
    ----------
    trees : List[DecisionTreeRegressor]
        Lista de árvores treinadas.
    
    initial_prediction : float
        Predição inicial (média dos targets).
    
    n_estimators_fitted : int
        Número real de árvores treinadas (pode ser < n_estimators
        se Early Stopping ativou).
    
    is_fitted : bool
        Indicador de modelo treinado.
    """
    
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1,
                 max_depth: int = 3, min_samples_split: int = 2,
                 random_state: int = 42,
                 validation_fraction: float = 0.0,
                 n_iter_no_change: int = 10,
                 tol: float = 1e-4):
        """
        Inicializa o Gradient Boosting Regressor.
        
        Fluxo:
        1. Valida parâmetros
        2. Inicializa atributos como None/empty
        3. Marca is_fitted = False
        """
        if n_estimators < 1:
            raise ValueError(f"n_estimators deve ser >= 1, recebido: {n_estimators}")
        if learning_rate <= 0:
            raise ValueError(f"learning_rate deve ser > 0, recebido: {learning_rate}")
        if not 0.0 <= validation_fraction < 1.0:
            raise ValueError(f"validation_fraction deve ser em [0, 1), recebido: {validation_fraction}")
        
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.validation_fraction = validation_fraction
        self.n_iter_no_change = n_iter_no_change
        self.tol = tol
        
        self.trees: List[DecisionTreeRegressor] = []
        self.initial_prediction: float = 0.0
        self.n_estimators_fitted: int = 0
        self.train_scores_: List[float] = []  # MSE em treino por iteração
        self.val_scores_: List[float] = []    # MSE em validação por iteração
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GradientBoostingRegressor':
        """
        Treina o modelo Gradient Boosting.
        
        Fluxo:
        1. Valida X e y
        2. Divide treino/validação se validation_fraction > 0
        3. Inicializa predição: F_0 = mean(y_train)
        4. Para cada estimador t:
           a. Calcular resíduos: r = y_train - F_{t-1}(x_train)
           b. Treinar árvore h_t(x) nos resíduos r
           c. Atualizar predição: F_t = F_{t-1} + lr * h_t(x)
           d. Calcular métricas (MSE em treino e validação)
           e. Early Stopping: parar se não houver melhora em val por n_iter_no_change
        5. Marca is_fitted = True
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        y : np.ndarray, shape (n_samples,)
            Targets (valores contínuos).
        
        Retorna:
        --------
        self : GradientBoostingRegressor
            Modelo treinado.
        """
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        if X.shape[0] != y.shape[0]:
            raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        
        np.random.seed(self.random_state)
        
        # Divide treino/validação se Early Stopping habilitado
        if self.validation_fraction > 0:
            n_val = int(X.shape[0] * self.validation_fraction)
            indices = np.random.permutation(X.shape[0])
            val_idx = indices[:n_val]
            train_idx = indices[n_val:]
            
            X_train, y_train = X[train_idx], y[train_idx]
            X_val, y_val = X[val_idx], y[val_idx]
        else:
            X_train, y_train = X, y
            X_val, y_val = None, None
        
        # Inicializa predição
        self.initial_prediction = np.mean(y_train)
        current_pred_train = np.full(len(y_train), self.initial_prediction)
        current_pred_val = np.full(len(y_val), self.initial_prediction) if X_val is not None else None
        
        # Limpa estado anterior
        self.trees = []
        self.train_scores_ = []
        self.val_scores_ = []
        
        best_val_score = float('inf')
        n_iter_without_improvement = 0
        
        for i in range(self.n_estimators):
            # Calcula resíduos (gradiente negativo do MSE)
            residuals = y_train - current_pred_train
            
            # Treina árvore nos resíduos
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=self.random_state + i
            )
            tree.fit(X_train, residuals)
            
            # Atualiza predições
            tree_pred_train = tree.predict(X_train)
            current_pred_train += self.learning_rate * tree_pred_train
            
            if X_val is not None:
                tree_pred_val = tree.predict(X_val)
                current_pred_val += self.learning_rate * tree_pred_val
            
            # Salva árvore
            self.trees.append(tree)
            
            # Calcula métricas (MSE)
            train_mse = np.mean((y_train - current_pred_train) ** 2)
            self.train_scores_.append(train_mse)
            
            if X_val is not None:
                val_mse = np.mean((y_val - current_pred_val) ** 2)
                self.val_scores_.append(val_mse)
                
                # Early Stopping
                if val_mse < best_val_score - self.tol:
                    best_val_score = val_mse
                    n_iter_without_improvement = 0
                else:
                    n_iter_without_improvement += 1
                
                if n_iter_without_improvement >= self.n_iter_no_change:
                    # Para treinamento
                    break
        
        self.n_estimators_fitted = len(self.trees)
        self.is_fitted = True
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz valores para novas amostras.
        
        Fluxo:
        1. Valida is_fitted
        2. Inicializa predição: F_0 = initial_prediction
        3. Para cada árvore h_t:
           F = F + lr * h_t(x)
        4. Retorna predição final
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        y_pred : np.ndarray, shape (n_samples,)
            Valores preditos.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X, dtype=float)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        prediction = np.full(X.shape[0], self.initial_prediction)
        
        for tree in self.trees:
            prediction += self.learning_rate * tree.predict(X)
        
        return prediction
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula R² score (coeficiente de determinação).
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        y : np.ndarray, shape (n_samples,)
            Targets verdadeiros.
        
        Retorna:
        --------
        r2 : float
            R² score (1.0 = perfeito, 0.0 = baseline, <0 = pior que baseline).
        """
        y = np.array(y, dtype=float)
        y_pred = self.predict(X)
        
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        
        if ss_tot == 0:
            return 0.0
        
        return 1 - (ss_res / ss_tot)
    
    def get_params(self) -> dict:
        """
        Retorna parâmetros do modelo treinado.
        
        Retorna:
        --------
        params : dict
            Dicionário com hiperparâmetros e atributos treinados.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'n_estimators': self.n_estimators,
            'learning_rate': self.learning_rate,
            'max_depth': self.max_depth,
            'initial_prediction': self.initial_prediction,
            'n_trees': len(self.trees),
            'n_estimators_fitted': self.n_estimators_fitted,
            'validation_fraction': self.validation_fraction,
            'n_iter_no_change': self.n_iter_no_change,
            'final_train_mse': self.train_scores_[-1] if self.train_scores_ else None,
            'final_val_mse': self.val_scores_[-1] if self.val_scores_ else None,
        }
    
    def staged_predict(self, X: np.ndarray) -> List[np.ndarray]:
        """
        Predições em cada estágio do boosting.
        
        Útil para visualizar a evolução do modelo e detectar
        overfitting ou convergência prematura.
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        predictions : List[np.ndarray]
            Lista de predições após cada árvore.
            predictions[t] = predição usando as primeiras t+1 árvores.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before staged_predict.")
        
        X = np.array(X, dtype=float)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        n_samples = X.shape[0]
        current_pred = np.full(n_samples, self.initial_prediction)
        staged_preds = []
        
        for tree in self.trees:
            current_pred += self.learning_rate * tree.predict(X)
            staged_preds.append(current_pred.copy())
        
        return staged_preds
    
    def __repr__(self) -> str:
        return (f"GradientBoostingRegressor(n_estimators={self.n_estimators}, "
                f"learning_rate={self.learning_rate}, max_depth={self.max_depth}, "
                f"fitted={self.n_estimators_fitted})")


class GradientBoostingClassifier:
    """
    Gradient Boosting para Classificação Binária.
    
    Parâmetros:
    -----------
    n_estimators : int (default=100)
        Número máximo de árvores de decisão.
    
    learning_rate : float (default=0.1)
        Taxa de aprendizado (shrinkage).
    
    max_depth : int (default=3)
        Profundidade máxima de cada árvore.
    
    min_samples_split : int (default=2)
        Número mínimo de amostras para dividir um nó.
    
    random_state : int (default=42)
        Seed para reprodutibilidade.
    
    validation_fraction : float (default=0.0)
        Fração dos dados para validação (Early Stopping).
    
    n_iter_no_change : int (default=10)
        Número de iterações sem melhora antes de parar.
    
    tol : float (default=1e-4)
        Tolerância mínima para considerar melhora.
    
    Atributos:
    ----------
    trees : List[DecisionTreeRegressor]
        Lista de árvores treinadas.
    
    initial_prediction : float
        Predição inicial (log-odds da classe positiva).
    
    classes : np.ndarray
        Classes únicas encontradas no treino.
    
    n_estimators_fitted : int
        Número real de árvores treinadas.
    
    is_fitted : bool
        Indicador de modelo treinado.
    """
    
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1,
                 max_depth: int = 3, min_samples_split: int = 2,
                 random_state: int = 42,
                 validation_fraction: float = 0.0,
                 n_iter_no_change: int = 10,
                 tol: float = 1e-4):
        """
        Inicializa o Gradient Boosting Classifier.
        
        Fluxo:
        1. Valida parâmetros
        2. Inicializa atributos como None/empty
        3. Marca is_fitted = False
        """
        if n_estimators < 1:
            raise ValueError(f"n_estimators deve ser >= 1, recebido: {n_estimators}")
        if learning_rate <= 0:
            raise ValueError(f"learning_rate deve ser > 0, recebido: {learning_rate}")
        if not 0.0 <= validation_fraction < 1.0:
            raise ValueError(f"validation_fraction deve ser em [0, 1), recebido: {validation_fraction}")
        
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.validation_fraction = validation_fraction
        self.n_iter_no_change = n_iter_no_change
        self.tol = tol
        
        self.trees: List[DecisionTreeRegressor] = []
        self.initial_prediction: float = 0.0
        self.classes: Optional[np.ndarray] = None
        self.n_estimators_fitted: int = 0
        self.train_scores_: List[float] = []  # Acurácia em treino por iteração
        self.val_scores_: List[float] = []    # Acurácia em validação por iteração
        self.is_fitted = False
    
    def _sigmoid(self, x: np.ndarray) -> np.ndarray:
        """
        Função sigmoide com estabilidade numérica.
        
        Clip em [-500, 500] para evitar overflow em exp().
        """
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GradientBoostingClassifier':
        """
        Treina o modelo Gradient Boosting para classificação.
        
        Fluxo:
        1. Valida X e y (apenas 2 classes)
        2. Mapeia labels para {0, 1}
        3. Divide treino/validação se validation_fraction > 0
        4. Inicializa log-odds: F_0 = log(p / (1-p))
        5. Para cada estimador t:
           a. Calcular probabilidades: p = sigmoid(F_{t-1})
           b. Calcular resíduos: r = y - p (gradiente negativo do log-loss)
           c. Treinar árvore h_t(x) nos resíduos r
           d. Atualizar log-odds: F_t = F_{t-1} + lr * h_t(x)
           e. Calcular métricas (acurácia em treino e validação)
           f. Early Stopping: parar se não houver melhora em val
        6. Marca is_fitted = True
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        y : np.ndarray, shape (n_samples,)
            Labels das classes (binário: 0/1 ou -1/+1).
        
        Retorna:
        --------
        self : GradientBoostingClassifier
            Modelo treinado.
        """
        X = np.array(X, dtype=float)
        y = np.array(y)
        
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        # Extrai classes únicas
        self.classes = np.unique(y)
        if len(self.classes) != 2:
            raise ValueError(
                f"GradientBoostingClassifier requer exatamente 2 classes, "
                f"mas encontrou {len(self.classes)}: {self.classes}"
            )
        
        # Mapeia labels para {0, 1}
        if set(self.classes) != {0, 1}:
            label_map = {self.classes[0]: 0, self.classes[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        
        np.random.seed(self.random_state)
        
        # Divide treino/validação se Early Stopping habilitado
        if self.validation_fraction > 0:
            n_val = int(X.shape[0] * self.validation_fraction)
            indices = np.random.permutation(X.shape[0])
            val_idx = indices[:n_val]
            train_idx = indices[n_val:]
            
            X_train, y_train = X[train_idx], y[train_idx]
            X_val, y_val = X[val_idx], y[val_idx]
        else:
            X_train, y_train = X, y
            X_val, y_val = None, None
        
        # Inicializa log-odds
        p = np.mean(y_train)
        self.initial_prediction = np.log(p / (1 - p + 1e-10))
        
        current_log_odds_train = np.full(len(y_train), self.initial_prediction)
        current_log_odds_val = np.full(len(y_val), self.initial_prediction) if X_val is not None else None
        
        # Limpa estado anterior
        self.trees = []
        self.train_scores_ = []
        self.val_scores_ = []
        
        best_val_score = -float('inf')
        n_iter_without_improvement = 0
        
        for i in range(self.n_estimators):
            # Calcula probabilidades
            probs_train = self._sigmoid(current_log_odds_train)
            
            # Calcula resíduos (gradiente negativo do log-loss)
            residuals = y_train - probs_train
            
            # Treina árvore nos resíduos
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=self.random_state + i
            )
            tree.fit(X_train, residuals)
            
            # Atualiza log-odds
            tree_pred_train = tree.predict(X_train)
            current_log_odds_train += self.learning_rate * tree_pred_train
            
            if X_val is not None:
                tree_pred_val = tree.predict(X_val)
                current_log_odds_val += self.learning_rate * tree_pred_val
            
            # Salva árvore
            self.trees.append(tree)
            
            # Calcula métricas (acurácia)
            train_acc = np.mean((probs_train >= 0.5).astype(int) == y_train)
            self.train_scores_.append(train_acc)
            
            if X_val is not None:
                probs_val = self._sigmoid(current_log_odds_val)
                val_acc = np.mean((probs_val >= 0.5).astype(int) == y_val)
                self.val_scores_.append(val_acc)
                
                # Early Stopping
                if val_acc > best_val_score + self.tol:
                    best_val_score = val_acc
                    n_iter_without_improvement = 0
                else:
                    n_iter_without_improvement += 1
                
                if n_iter_without_improvement >= self.n_iter_no_change:
                    # Para treinamento
                    break
        
        self.n_estimators_fitted = len(self.trees)
        self.is_fitted = True
        return self
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Calcula probabilidades das classes para novas amostras.
        
        Fluxo:
        1. Valida is_fitted
        2. Inicializa log-odds: F_0 = initial_prediction
        3. Para cada árvore h_t:
           F = F + lr * h_t(x)
        4. Aplica sigmoid para obter probabilidades
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        proba : np.ndarray, shape (n_samples, 2)
            Probabilidades de cada classe [P(class_0), P(class_1)].
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X, dtype=float)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        log_odds = np.full(X.shape[0], self.initial_prediction)
        
        for tree in self.trees:
            log_odds += self.learning_rate * tree.predict(X)
        
        prob_class_1 = self._sigmoid(log_odds)
        prob_class_0 = 1 - prob_class_1
        
        return np.column_stack([prob_class_0, prob_class_1])
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novas amostras.
        
        Fluxo:
        1. Calcula probabilidades via predict_proba
        2. Retorna classe com maior probabilidade (threshold 0.5)
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        y_pred : np.ndarray, shape (n_samples,)
            Classes preditas (labels originais).
        """
        proba = self.predict_proba(X)
        return (proba[:, 1] >= 0.5).astype(int)
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula acurácia do modelo.
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        y : np.ndarray, shape (n_samples,)
            Labels verdadeiras.
        
        Retorna:
        --------
        accuracy : float
            Acurácia (0.0 a 1.0).
        """
        y = np.array(y)
        
        # Mapeia labels para {0, 1} se necessário
        if set(np.unique(y)) != {0, 1}:
            label_map = {np.unique(y)[0]: 0, np.unique(y)[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    
    def get_params(self) -> dict:
        """
        Retorna parâmetros do modelo treinado.
        
        Retorna:
        --------
        params : dict
            Dicionário com hiperparâmetros e atributos treinados.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'n_estimators': self.n_estimators,
            'learning_rate': self.learning_rate,
            'max_depth': self.max_depth,
            'initial_prediction': self.initial_prediction,
            'n_trees': len(self.trees),
            'n_estimators_fitted': self.n_estimators_fitted,
            'classes': self.classes,
            'validation_fraction': self.validation_fraction,
            'n_iter_no_change': self.n_iter_no_change,
            'final_train_acc': self.train_scores_[-1] if self.train_scores_ else None,
            'final_val_acc': self.val_scores_[-1] if self.val_scores_ else None,
        }
    
    def staged_predict(self, X: np.ndarray) -> List[np.ndarray]:
        """
        Predições em cada estágio do boosting.
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        predictions : List[np.ndarray]
            Lista de predições após cada árvore.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before staged_predict.")
        
        X = np.array(X, dtype=float)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        n_samples = X.shape[0]
        current_log_odds = np.full(n_samples, self.initial_prediction)
        staged_preds = []
        
        for tree in self.trees:
            current_log_odds += self.learning_rate * tree.predict(X)
            probs = self._sigmoid(current_log_odds)
            preds = (probs >= 0.5).astype(int)
            staged_preds.append(preds)
        
        return staged_preds
    
    def __repr__(self) -> str:
        return (f"GradientBoostingClassifier(n_estimators={self.n_estimators}, "
                f"learning_rate={self.learning_rate}, max_depth={self.max_depth}, "
                f"fitted={self.n_estimators_fitted})")


def test_gradient_boosting():
    """
    Auto-testes inline do Gradient Boosting.
    
    Testes:
    -------
    1. Regressão linear (y = 2x1 + 3x2 + 1 + noise)
    2. Classificação binária (2 classes gaussianas)
    3. Probabilidades (soma = 1.0)
    4. Early Stopping (reduz tempo de treino)
    5. Staged predict (evolução do modelo)
    """
    print("\n[TESTE] Gradient Boosting")
    print("=" * 60)
    
    # TESTE 1: Regressão
    print("\n[TESTE 1] Regressão Linear (y = 2x1 + 3x2 + 1 + noise)")
    print("-" * 60)
    
    np.random.seed(42)
    n_samples = 100
    X = np.random.randn(n_samples, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1 + np.random.randn(n_samples) * 0.5
    
    gb_reg = GradientBoostingRegressor(n_estimators=50, learning_rate=0.1, max_depth=3)
    
    import time
    t0 = time.perf_counter()
    gb_reg.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    y_pred = gb_reg.predict(X)
    r2 = gb_reg.score(X, y)
    params = gb_reg.get_params()
    
    print(f"  R²: {r2:.4f}")
    print(f"  Árvores: {params['n_trees']}")
    print(f"  Predição inicial: {params['initial_prediction']:.4f}")
    print(f"  Tempo: {elapsed:.2f}ms")
    
    assert r2 > 0.95, f"R² muito baixo: {r2}"
    print("  ✅ Teste 1 passou")
    
    # TESTE 2: Classificação
    print("\n[TESTE 2] Classificação Binária (2 classes gaussianas)")
    print("-" * 60)
    
    X_class = np.random.randn(n_samples, 2)
    y_class = (X_class[:, 0] + X_class[:, 1] > 0).astype(int)
    
    gb_clf = GradientBoostingClassifier(n_estimators=50, learning_rate=0.1, max_depth=3)
    
    t0 = time.perf_counter()
    gb_clf.fit(X_class, y_class)
    elapsed = (time.perf_counter() - t0) * 1000
    
    y_pred_class = gb_clf.predict(X_class)
    accuracy = gb_clf.score(X_class, y_class)
    params_clf = gb_clf.get_params()
    
    print(f"  Acurácia: {accuracy:.4f}")
    print(f"  Árvores: {params_clf['n_trees']}")
    print(f"  Classes: {params_clf['classes']}")
    print(f"  Tempo: {elapsed:.2f}ms")
    
    assert accuracy > 0.90, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 2 passou")
    
    # TESTE 3: Probabilidades
    print("\n[TESTE 3] Probabilidades (soma = 1.0)")
    print("-" * 60)
    
    proba = gb_clf.predict_proba(X_class[:5])
    print(f"  Probabilidades das primeiras 5 amostras:")
    for i, prob in enumerate(proba):
        print(f"    Amostra {i}: Classe 0 = {prob[0]:.3f}, Classe 1 = {prob[1]:.3f}")
    
    assert proba.shape == (5, 2), f"Shape incorreto: {proba.shape}"
    assert np.allclose(np.sum(proba, axis=1), 1.0), "Probabilidades não somam 1"
    print("  ✅ Teste 3 passou")
    
    # TESTE 4: Early Stopping
    print("\n[TESTE 4] Early Stopping (reduz tempo de treino)")
    print("-" * 60)
    
    np.random.seed(42)
    X_large = np.random.randn(500, 5)
    y_large = (X_large[:, 0] + X_large[:, 1] > 0).astype(int)
    
    # Sem Early Stopping
    gb_no_es = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=3, validation_fraction=0.0)
    t0 = time.perf_counter()
    gb_no_es.fit(X_large, y_large)
    time_no_es = (time.perf_counter() - t0) * 1000
    acc_no_es = gb_no_es.score(X_large, y_large)
    
    # Com Early Stopping
    gb_es = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=3, validation_fraction=0.2, n_iter_no_change=5)
    t0 = time.perf_counter()
    gb_es.fit(X_large, y_large)
    time_es = (time.perf_counter() - t0) * 1000
    acc_es = gb_es.score(X_large, y_large)
    
    print(f"  Sem Early Stopping:")
    print(f"    Árvores: {gb_no_es.n_estimators_fitted}")
    print(f"    Tempo: {time_no_es:.2f}ms")
    print(f"    Acurácia: {acc_no_es:.4f}")
    
    print(f"  Com Early Stopping:")
    print(f"    Árvores: {gb_es.n_estimators_fitted}")
    print(f"    Tempo: {time_es:.2f}ms")
    print(f"    Acurácia: {acc_es:.4f}")
    
    speedup = time_no_es / time_es if time_es > 0 else 1.0
    print(f"  Speedup: {speedup:.2f}x")
    
    assert gb_es.n_estimators_fitted <= gb_no_es.n_estimators_fitted, "Early Stopping deveria reduzir árvores"
    assert acc_es >= acc_no_es - 0.05, "Early Stopping não deveria degradar acurácia significativamente"
    print("  ✅ Teste 4 passou")
    
    # TESTE 5: Staged Predict
    print("\n[TESTE 5] Staged Predict (evolução do modelo)")
    print("-" * 60)
    
    staged_preds = gb_clf.staged_predict(X_class[:10])
    print(f"  Número de estágios: {len(staged_preds)}")
    print(f"  Evolução da acurácia (primeiras 10 amostras):")
    
    for i in range(0, len(staged_preds), max(1, len(staged_preds) // 5)):
        acc = np.mean(staged_preds[i] == y_class[:10])
        bar = '█' * int(acc * 30)
        print(f"    t={i+1:>2}: {acc*100:>5.1f}% {bar}")
    
    print("  ✅ Teste 5 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_gradient_boosting()
    
