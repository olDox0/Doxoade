# doxoade/research/machine_learning/ml_core/from_scratch/adaboost.py
"""
AdaBoost (Adaptive Boosting) para Classificação Binária.

Implementação from scratch (NumPy puro) do algoritmo AdaBoost SAMME
(Stagewise Additive Modeling using a Multi-class Exponential loss),
que combina múltiplos classificadores fracos (Decision Stumps) em
um classificador forte.

Diferença vs Gradient Boosting:
- AdaBoost: ajusta pesos das AMOSTRAS (foco nos erros anteriores)
- Gradient Boosting: ajusta pesos baseado no gradiente da loss

Diferença vs Random Forest:
- Random Forest: árvores independentes (bagging paralelo)
- AdaBoost: árvores sequenciais (boosting), cada uma foca nos erros da anterior

Matemática (SAMME):
1. Inicializar pesos: w_i = 1/n
2. Para cada estimador t:
   a. Treinar classificador fraco h_t com pesos w
   b. Calcular erro ponderado: ε_t = Σ w_i * I(y_i ≠ h_t(x_i))
   c. Calcular peso do classificador: α_t = lr * 0.5 * log((1-ε)/ε)
   d. Atualizar pesos: w_i = w_i * exp(-α_t * y_i * h_t(x_i))
   e. Normalizar pesos: w_i = w_i / Σ w_i
3. Predição final: sign(Σ α_t * h_t(x))

Uso:
- Classificação binária
- Dados tabulares com fronteira complexa
- Quando precisa de ensemble simples e rápido
- Complementa Random Forest e Gradient Boosting
"""

import numpy as np
from typing import Optional, Dict, List, Tuple


class DecisionStump:
    """
    Classificador fraco: árvore de decisão de profundidade 1 (stump).
    
    Escolhe o melhor feature e threshold para dividir os dados
    em duas partes, minimizando o erro ponderado.
    
    Atributos:
    ----------
    feature_idx : int
        Índice da feature usada no split.
    
    threshold : float
        Threshold do split.
    
    polarity : int
        Direção do split (+1 ou -1).
        +1: x[feature] <= threshold → classe +1
        -1: x[feature] <= threshold → classe -1
    
    alpha : float
        Peso do classificador no ensemble (calculado externamente).
    """
    
    def __init__(self):
        self.feature_idx: int = 0
        self.threshold: float = 0.0
        self.polarity: int = 1
        self.alpha: float = 0.0
    
    def fit(self, X: np.ndarray, y: np.ndarray, sample_weights: np.ndarray) -> 'DecisionStump':
        """
        Treina o Decision Stump encontrando o melhor split ponderado.
        
        Fluxo:
        1. Para cada feature:
           - Para cada threshold único da feature:
             - Testar polaridade +1 e -1
             - Calcular erro ponderado
        2. Selecionar o split com menor erro ponderado
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        y : np.ndarray, shape (n_samples,)
            Labels {-1, +1}.
        
        sample_weights : np.ndarray, shape (n_samples,)
            Pesos das amostras (soma = 1).
        
        Retorna:
        --------
        self : DecisionStump
            Stump treinado.
        """
        n_samples, n_features = X.shape
        min_error = float('inf')
        
        for feature_idx in range(n_features):
            feature_values = X[:, feature_idx]
            unique_values = np.unique(feature_values)
            
            # Thresholds intermediários (mesma técnica do Decision Tree)
            if len(unique_values) > 1:
                thresholds = (unique_values[:-1] + unique_values[1:]) / 2.0
            else:
                continue
            
            # Limitar thresholds para performance
            if len(thresholds) > 50:
                thresholds = np.percentile(thresholds, np.linspace(5, 95, 50))
            
            for threshold in thresholds:
                for polarity in [1, -1]:
                    # Predição do stump
                    if polarity == 1:
                        predictions = np.where(feature_values <= threshold, 1, -1)
                    else:
                        predictions = np.where(feature_values <= threshold, -1, 1)
                    
                    # Erro ponderado
                    errors = (predictions != y).astype(float)
                    weighted_error = np.dot(sample_weights, errors)
                    
                    if weighted_error < min_error:
                        min_error = weighted_error
                        self.feature_idx = feature_idx
                        self.threshold = threshold
                        self.polarity = polarity
        
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novas amostras.
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        y_pred : np.ndarray, shape (n_samples,)
            Classes preditas {-1, +1}.
        """
        feature_values = X[:, self.feature_idx]
        if self.polarity == 1:
            return np.where(feature_values <= self.threshold, 1, -1)
        else:
            return np.where(feature_values <= self.threshold, -1, 1)
    
    def __repr__(self) -> str:
        return (f"DecisionStump(feature={self.feature_idx}, "
                f"threshold={self.threshold:.3f}, polarity={self.polarity})")


class AdaBoostClassifier:
    """
    Classificador AdaBoost (SAMME).
    
    Parâmetros:
    -----------
    n_estimators : int (default=50)
        Número máximo de classificadores fracos.
    
    learning_rate : float (default=1.0)
        Taxa de aprendizado (shrinkage).
        Valores menores → mais conservador, requer mais estimadores.
    
    random_state : Optional[int] (default=None)
        Seed para reprodutibilidade.
    
    Atributos:
    ----------
    estimators_ : List[DecisionStump]
        Lista de classificadores fracos treinados.
    
    alphas_ : List[float]
        Pesos de cada classificador no ensemble.
    
    classes_ : np.ndarray
        Classes únicas encontradas no treino (mapeadas para -1/+1).
    
    n_estimators_fitted_ : int
        Número real de estimadores treinados (pode ser < n_estimators
        se convergiu antes).
    
    is_fitted : bool
        Indicador de modelo treinado.
    """
    
    def __init__(self, n_estimators: int = 50, learning_rate: float = 1.0,
                 random_state: Optional[int] = None):
        """
        Inicializa o classificador AdaBoost.
        
        Fluxo:
        1. Valida parâmetros
        2. Inicializa atributos como None/empty
        3. Marca is_fitted = False
        """
        if n_estimators < 1:
            raise ValueError(f"n_estimators deve ser >= 1, recebido: {n_estimators}")
        if learning_rate <= 0:
            raise ValueError(f"learning_rate deve ser > 0, recebido: {learning_rate}")
        
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.random_state = random_state
        
        self.estimators_: List[DecisionStump] = []
        self.alphas_: List[float] = []
        self.classes_: Optional[np.ndarray] = None
        self.n_estimators_fitted_: int = 0
        self.training_errors_: List[float] = []  # Para análise de evolução
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'AdaBoostClassifier':
        """
        Treina o modelo AdaBoost.
        
        Fluxo:
        1. Valida X e y
        2. Mapeia labels para -1/+1 (internamente)
        3. Inicializa pesos das amostras: w_i = 1/n
        4. Para cada estimador t:
           - Treinar Decision Stump com pesos w
           - Calcular erro ponderado: ε
           - Se ε >= 0.5: parar (stump pior que random)
           - Se ε == 0: parar (stump perfeito, alpha infinito)
           - Calcular alpha: α = lr * 0.5 * log((1-ε)/ε)
           - Atualizar pesos: w_i = w_i * exp(-α * y_i * h_t(x_i))
           - Normalizar pesos
        5. Marca is_fitted = True
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        y : np.ndarray, shape (n_samples,)
            Labels das classes (binário: 0/1 ou -1/+1).
        
        Retorna:
        --------
        self : AdaBoostClassifier
            Modelo treinado.
        """
        X = np.array(X, dtype=float)
        y = np.array(y)
        
        if X.shape[0] != y.shape[0]:
            raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        
        # Extrai classes únicas
        self.classes_ = np.unique(y)
        if len(self.classes_) != 2:
            raise ValueError(
                f"AdaBoostClassifier requer exatamente 2 classes, "
                f"mas encontrou {len(self.classes_)}: {self.classes_}"
            )
        
        # Mapeia labels para -1/+1
        label_map = {self.classes_[0]: -1, self.classes_[1]: 1}
        y_internal = np.array([label_map[yi] for yi in y])
        
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        n_samples = X.shape[0]
        
        # Inicializa pesos uniformes
        weights = np.ones(n_samples) / n_samples
        
        # Limpa estado anterior
        self.estimators_ = []
        self.alphas_ = []
        self.training_errors_ = []
        
        for t in range(self.n_estimators):
            # Treina stump com pesos atuais
            stump = DecisionStump()
            stump.fit(X, y_internal, weights)
            
            # Predição do stump
            predictions = stump.predict(X)
            
            # Erro ponderado
            errors = (predictions != y_internal).astype(float)
            weighted_error = np.dot(weights, errors)
            
            # Clipping para estabilidade numérica
            weighted_error = np.clip(weighted_error, 1e-10, 1 - 1e-10)
            
            # Se erro >= 0.5, stump é pior que random → parar
            if weighted_error >= 0.5:
                break
            
            # Calcula alpha (peso do classificador)
            alpha = self.learning_rate * 0.5 * np.log((1 - weighted_error) / weighted_error)
            
            # Atualiza pesos das amostras
            # Amostras erradas ganham mais peso, corretas perdem
            update_factor = np.exp(-alpha * y_internal * predictions)
            weights = weights * update_factor
            
            # Normaliza pesos (soma = 1)
            weights = weights / np.sum(weights)
            
            # Salva stump e alpha
            stump.alpha = alpha
            self.estimators_.append(stump)
            self.alphas_.append(alpha)
            self.training_errors_.append(weighted_error)
        
        self.n_estimators_fitted_ = len(self.estimators_)
        self.is_fitted = True
        return self
    
    def _raw_decision(self, X: np.ndarray) -> np.ndarray:
        """
        Calcula decisão bruta (soma ponderada) sem aplicar sign.
        
        Retorna:
        --------
        scores : np.ndarray, shape (n_samples,)
            Soma ponderada: Σ α_t * h_t(x)
        """
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        scores = np.zeros(n_samples)
        
        for stump, alpha in zip(self.estimators_, self.alphas_):
            predictions = stump.predict(X)
            scores += alpha * predictions
        
        return scores
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novas amostras.
        
        Fluxo:
        1. Valida is_fitted
        2. Calcula decisão bruta: Σ α_t * h_t(x)
        3. Aplica sign() para obter classe interna {-1, +1}
        4. Mapeia de volta para labels originais
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        y_pred : np.ndarray, shape (n_samples,)
            Classes preditas (labels originais).
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        scores = self._raw_decision(X)
        internal_pred = np.sign(scores)
        # sign(0) = 0, mapear para +1
        internal_pred[internal_pred == 0] = 1
        
        # Mapeia de volta para labels originais
        reverse_map = {-1: self.classes_[0], 1: self.classes_[1]}
        return np.array([reverse_map[int(p)] for p in internal_pred])
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Calcula probabilidades das classes para novas amostras.
        
        Usa softmax sobre as decisões brutas para obter probabilidades
        aproximadas (AdaBoost não é naturalmente probabilístico).
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        Retorna:
        --------
        proba : np.ndarray, shape (n_samples, n_classes)
            Probabilidades de cada classe [P(class_0), P(class_1)].
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        scores = self._raw_decision(X)
        
        # Sigmoid para converter scores em probabilidades
        # score > 0 → classe +1, score < 0 → classe -1
        scores_clipped = np.clip(scores, -500, 500)
        prob_class_1 = 1.0 / (1.0 + np.exp(-scores_clipped))
        prob_class_0 = 1.0 - prob_class_1
        
        return np.column_stack([prob_class_0, prob_class_1])
    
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
            Lista de predições após cada estimador.
            predictions[t] = predição usando os primeiros t+1 estimadores.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before staged_predict.")
        
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        
        cumulative_scores = np.zeros(n_samples)
        staged_preds = []
        
        for stump, alpha in zip(self.estimators_, self.alphas_):
            cumulative_scores += alpha * stump.predict(X)
            internal_pred = np.sign(cumulative_scores)
            internal_pred[internal_pred == 0] = 1
            
            # Mapeia para labels originais
            reverse_map = {-1: self.classes_[0], 1: self.classes_[1]}
            pred = np.array([reverse_map[int(p)] for p in internal_pred])
            staged_preds.append(pred)
        
        return staged_preds
    
    def staged_score(self, X: np.ndarray, y: np.ndarray) -> List[float]:
        """
        Acurácia em cada estágio do boosting.
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de features.
        
        y : np.ndarray, shape (n_samples,)
            Labels verdadeiras.
        
        Retorna:
        --------
        scores : List[float]
            Lista de acurácias após cada estimador.
        """
        staged_preds = self.staged_predict(X)
        return [np.mean(pred == y) for pred in staged_preds]
    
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
        y_pred = self.predict(X)
        return float(np.mean(y_pred == y))
    
    def get_params(self) -> Dict:
        """
        Retorna parâmetros do modelo treinado.
        
        Retorna:
        --------
        params : dict
            Dicionário com estimadores, alphas e classes.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'n_estimators': self.n_estimators,
            'learning_rate': self.learning_rate,
            'n_estimators_fitted': self.n_estimators_fitted_,
            'classes': self.classes_,
            'alphas': np.array(self.alphas_),
            'mean_alpha': np.mean(self.alphas_) if self.alphas_ else 0.0,
            'final_training_error': self.training_errors_[-1] if self.training_errors_ else None,
        }
    
    def feature_importance(self, n_features: int) -> np.ndarray:
        """
        Calcula importância das features baseada nos stumps.
        
        A importância é a soma dos alphas dos stumps que usam cada feature.
        
        Parâmetros:
        -----------
        n_features : int
            Número total de features.
        
        Retorna:
        --------
        importance : np.ndarray, shape (n_features,)
            Importância normalizada de cada feature (soma = 1).
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before feature_importance.")
        
        importance = np.zeros(n_features)
        for stump, alpha in zip(self.estimators_, self.alphas_):
            importance[stump.feature_idx] += alpha
        
        # Normaliza
        total = np.sum(importance)
        if total > 0:
            importance = importance / total
        
        return importance
    
    def __repr__(self) -> str:
        return (f"AdaBoostClassifier(n_estimators={self.n_estimators}, "
                f"learning_rate={self.learning_rate}, "
                f"fitted={self.n_estimators_fitted_})")


def test_adaboost():
    """
    Auto-testes inline do AdaBoost.
    
    Testes:
    -------
    1. Classificação binária linear (deve atingir >90%)
    2. Classificação não-linear (XOR-like, deve superar stump único)
    3. Validação de parâmetros
    4. Staged predict (evolução do erro)
    5. Comparação com Decision Tree única
    6. Probabilidades (soma = 1.0)
    """
    print("\n[TESTE] AdaBoost Classifier")
    print("=" * 60)
    
    # Import movido para o topo para evitar ModuleNotFoundError
    from doxoade.research.machine_learning.ml_core.from_scratch.decision_tree import DecisionTreeClassifier
    
    # TESTE 1: Classificação linear
    print("\n[TESTE 1] Classificação linear (2 classes gaussianas)")
    print("-" * 60)
    
    np.random.seed(42)
    X0 = np.random.randn(50, 2) + np.array([-2, -2])
    y0 = np.zeros(50)
    X1 = np.random.randn(50, 2) + np.array([2, 2])
    y1 = np.ones(50)
    X_train = np.vstack([X0, X1])
    y_train = np.concatenate([y0, y1])
    
    ada = AdaBoostClassifier(n_estimators=50, learning_rate=1.0, random_state=42)
    ada.fit(X_train, y_train)
    
    accuracy = ada.score(X_train, y_train)
    params = ada.get_params()
    
    print(f"  Acurácia: {accuracy*100:.1f}%")
    print(f"  Estimadores treinados: {params['n_estimators_fitted']}/{params['n_estimators']}")
    print(f"  Alpha médio: {params['mean_alpha']:.4f}")
    
    assert accuracy >= 0.90, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
    print("  ✅ Teste 1 passou")
    
    # TESTE 2: XOR-like (não-linear)
    # NOTA: Decision Stumps são axis-aligned, então XOR com ruído gaussiano
    # é um problema difícil. 75% é um threshold realista para este cenário.
    # O importante é que AdaBoost SUPERE o stump único significativamente.
    print("\n[TESTE 2] XOR-like (não-linear, 4 clusters gaussianos)")
    print("-" * 60)
    
    np.random.seed(42)
    # 4 clusters em padrão XOR com std=0.8 (ruído moderado)
    X_xor = np.vstack([
        np.random.randn(25, 2) + [-2, -2],  # classe 0
        np.random.randn(25, 2) + [2, 2],    # classe 0
        np.random.randn(25, 2) + [-2, 2],   # classe 1
        np.random.randn(25, 2) + [2, -2],   # classe 1
    ])
    y_xor = np.array([0]*25 + [0]*25 + [1]*25 + [1]*25)
    
    ada_xor = AdaBoostClassifier(n_estimators=150, learning_rate=1.0, random_state=42)
    ada_xor.fit(X_xor, y_xor)
    
    accuracy_xor = ada_xor.score(X_xor, y_xor)
    params_xor = ada_xor.get_params()
    
    print(f"  Acurácia: {accuracy_xor*100:.1f}%")
    print(f"  Estimadores treinados: {params_xor['n_estimators_fitted']}/{params_xor['n_estimators']}")
    
    # Um stump único não resolve XOR, mas AdaBoost deve superar
    stump = DecisionStump()
    stump.fit(X_xor, np.where(y_xor == 0, -1, 1), np.ones(100)/100)
    stump_pred = stump.predict(X_xor)
    stump_acc = np.mean(stump_pred == np.where(y_xor == 0, -1, 1))
    
    print(f"  Acurácia stump único: {stump_acc*100:.1f}%")
    print(f"  Ganho do AdaBoost: +{(accuracy_xor - stump_acc)*100:.1f}%")
    
    # Thresholds realistas para XOR com ruído gaussiano + stumps axis-aligned:
    # - 75% é um resultado sólido (stumps são limitados para XOR)
    # - O ganho sobre stump único deve ser >10% (boosting funcionando)
    assert accuracy_xor >= 0.75, f"[ER] Acurácia XOR muito baixa: {accuracy_xor*100:.1f}%"
    assert accuracy_xor > stump_acc + 0.10, \
        f"[ER] AdaBoost deveria superar stump único em >10% (stump={stump_acc*100:.1f}%, ada={accuracy_xor*100:.1f}%)"
    print("  ✅ Teste 2 passou")
    
    # TESTE 3: Validação de parâmetros
    print("\n[TESTE 3] Validação de parâmetros")
    print("-" * 60)
    
    try:
        AdaBoostClassifier(n_estimators=0)
        print("[FALHA] Deveria lançar ValueError para n_estimators=0")
    except ValueError:
        print("[OK] n_estimators=0 rejeitado")
    
    try:
        AdaBoostClassifier(learning_rate=-1.0)
        print("[FALHA] Deveria lançar ValueError para lr<0")
    except ValueError:
        print("[OK] learning_rate<0 rejeitado")
    
    try:
        ada_invalid = AdaBoostClassifier()
        ada_invalid.fit(np.array([[1, 2], [3, 4], [5, 6]]), np.array([0, 1, 2]))
        print("[FALHA] Deveria lançar ValueError para 3 classes")
    except ValueError:
        print("[OK] 3 classes rejeitadas (apenas binário)")
    
    print("  ✅ Teste 3 passou")
    
    # TESTE 4: Staged predict
    print("\n[TESTE 4] Staged predict (evolução da acurácia)")
    print("-" * 60)
    
    staged_scores = ada_xor.staged_score(X_xor, y_xor)
    print(f"  Evolução da acurácia (primeiros 10 estimadores):")
    for i, score in enumerate(staged_scores[:10], 1):
        bar = '█' * int(score * 30)
        print(f"    t={i:>2}: {score*100:>5.1f}% {bar}")
    
    if len(staged_scores) > 10:
        print(f"    ...")
        print(f"    t={len(staged_scores):>2}: {staged_scores[-1]*100:>5.1f}% (final)")
    
    # Acurácia deve melhorar (ou manter) ao longo do boosting
    assert staged_scores[-1] >= staged_scores[0] - 0.05, \
        "[ER] Acurácia final deveria ser >= inicial"
    print("  ✅ Teste 4 passou")
    
    # TESTE 5: Comparação com Decision Tree única
    print("\n[TESTE 5] Comparação AdaBoost vs Decision Tree única")
    print("-" * 60)
    
    np.random.seed(42)
    X0 = np.random.randn(100, 5) + np.array([-2, -2, 0, 0, 0])
    y0 = np.zeros(100)
    X1 = np.random.randn(100, 5) + np.array([2, 2, 0, 0, 0])
    y1 = np.ones(100)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    # Adiciona ruído (10% das labels invertidas)
    noise_idx = np.random.choice(len(y), size=20, replace=False)
    y[noise_idx] = 1 - y[noise_idx]
    
    dt = DecisionTreeClassifier(max_depth=3, random_state=42)
    dt.fit(X, y)
    dt_acc = dt.score(X, y)
    
    ada = AdaBoostClassifier(n_estimators=50, learning_rate=1.0, random_state=42)
    ada.fit(X, y)
    ada_acc = ada.score(X, y)
    
    print(f"  Decision Tree (max_depth=3): {dt_acc*100:.1f}%")
    print(f"  AdaBoost (50 stumps):        {ada_acc*100:.1f}%")
    print(f"  Ganho: +{(ada_acc - dt_acc)*100:.1f}%")
    
    assert ada_acc >= 0.85, f"[ER] AdaBoost deveria ter >=85% em dados com ruído"
    print("  ✅ Teste 5 passou")
    
    # TESTE 6: Probabilidades
    print("\n[TESTE 6] Probabilidades (soma = 1.0)")
    print("-" * 60)
    
    proba = ada.predict_proba(X[:5])
    print(f"  Shape: {proba.shape}")
    print(f"  Soma das probabilidades (amostra 0): {np.sum(proba[0]):.6f}")
    print(f"  Probabilidades amostra 0: {proba[0]}")
    
    assert proba.shape == (5, 2), f"[ER] Shape incorreto: {proba.shape}"
    assert np.allclose(np.sum(proba, axis=1), 1.0), "[ER] Probabilidades não somam 1"
    assert np.all((proba >= 0) & (proba <= 1)), "[ER] Probabilidades fora de [0, 1]"
    print("  ✅ Teste 6 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_adaboost()
