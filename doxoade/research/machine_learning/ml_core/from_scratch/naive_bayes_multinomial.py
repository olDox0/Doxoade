# doxoade/research/machine_learning/ml_core/from_scratch/naive_bayes_multinomial.py
"""
Naive Bayes Multinomial para Classificação de Texto.

Implementação from scratch (NumPy puro) do classificador Naive Bayes Multinomial,
otimizado para dados de contagem (texto vetorizado via TF-IDF ou Bag-of-Words).

Diferença vs Gaussian NB:
- Gaussian: assume distribuição normal (dados contínuos)
- Multinomial: assume distribuição multinomial (contagens/frequências)

Matemática:
P(C|X) ∝ P(C) * ∏ P(x_i|C)
- P(C): prior da classe (frequência no treino)
- P(x_i|C): probabilidade da feature i dado a classe C (Laplace smoothing)

Uso:
- Classificação de texto (spam, sentimentos, categorias)
- Diagnóstico de erros (Lázaro)
- Dados esparsos de alta dimensionalidade
"""

import numpy as np
from typing import Optional, Dict, List
from collections import Counter


class MultinomialNaiveBayes:
    """
    Classificador Naive Bayes Multinomial.
    
    Parâmetros:
    -----------
    alpha : float (default=1.0)
        Parâmetro de Laplace smoothing (aditivo).
        alpha=1.0 → Laplace smoothing padrão
        alpha=0.0 → Sem smoothing (pode causar log(0))
    
    Atributos:
    ----------
    classes_ : np.ndarray
        Classes únicas encontradas no treino.
    
    class_log_prior_ : np.ndarray
        Logaritmo dos priors de cada classe.
    
    feature_log_prob_ : np.ndarray
        Logaritmo das probabilidades condicionais P(x_i|C).
        Shape: (n_classes, n_features)
    
    is_fitted : bool
        Indicador de modelo treinado.
    """
    
    def __init__(self, alpha: float = 1.0):
        """
        Inicializa o classificador Multinomial Naive Bayes.
        
        Fluxo:
        1. Valida alpha (deve ser >= 0)
        2. Inicializa atributos como None
        3. Marca is_fitted = False
        """
        if alpha < 0:
            raise ValueError(f"alpha deve ser >= 0, recebido: {alpha}")
        
        self.alpha = alpha
        self.classes_: Optional[np.ndarray] = None
        self.class_log_prior_: Optional[np.ndarray] = None
        self.feature_log_prob_: Optional[np.ndarray] = None
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'MultinomialNaiveBayes':
        """
        Treina o modelo com dados de contagem (texto vetorizado).
        
        Fluxo:
        1. Valida X e y (mesmo n_samples, X >= 0)
        2. Extrai classes únicas
        3. Calcula priors: P(C) = count(C) / n_samples
        4. Para cada classe C:
           - Soma contagens de todas as features: ∑ x_i
           - Aplica Laplace smoothing: (count + alpha) / (total + alpha * n_features)
           - Calcula log-probabilidade: log(P(x_i|C))
        5. Marca is_fitted = True
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de contagens (TF-IDF ou Bag-of-Words).
            Deve conter valores >= 0.
        
        y : np.ndarray, shape (n_samples,)
            Labels das classes.
        
        Retorna:
        --------
        self : MultinomialNaiveBayes
            Modelo treinado.
        """
        X = np.array(X, dtype=float)
        y = np.array(y)
        
        if X.shape[0] != y.shape[0]:
            raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        
        if np.any(X < 0):
            raise ValueError("X deve conter apenas valores >= 0 (contagens)")
        
        n_samples, n_features = X.shape
        self.classes_ = np.unique(y)
        n_classes = len(self.classes_)
        
        # Calcula priors: P(C) = count(C) / n_samples
        self.class_log_prior_ = np.zeros(n_classes)
        for idx, c in enumerate(self.classes_):
            count_c = np.sum(y == c)
            self.class_log_prior_[idx] = np.log(count_c / n_samples)
        
        # Calcula probabilidades condicionais com Laplace smoothing
        self.feature_log_prob_ = np.zeros((n_classes, n_features))
        for idx, c in enumerate(self.classes_):
            X_c = X[y == c]
            # Soma contagens de todas as features para esta classe
            feature_counts = np.sum(X_c, axis=0)
            # Aplica Laplace smoothing: (count + alpha) / (total + alpha * n_features)
            total_count = np.sum(feature_counts)
            smoothed_counts = feature_counts + self.alpha
            smoothed_total = total_count + self.alpha * n_features
            # Calcula log-probabilidade
            self.feature_log_prob_[idx] = np.log(smoothed_counts / smoothed_total)
        
        self.is_fitted = True
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz classes para novas amostras.
        
        Fluxo:
        1. Valida is_fitted
        2. Para cada amostra x:
           - Calcula log-posterior: log(P(C)) + ∑ log(P(x_i|C)) * x_i
           - Seleciona classe com maior log-posterior
        3. Retorna array de predições
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de contagens.
        
        Retorna:
        --------
        y_pred : np.ndarray, shape (n_samples,)
            Classes preditas.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X, dtype=float)
        if X.ndim == 1:
            X = X.reshape(1, -1)
        
        n_samples = X.shape[0]
        y_pred = np.zeros(n_samples, dtype=int)
        
        for i in range(n_samples):
            # Calcula log-posterior para cada classe
            log_posteriors = self.class_log_prior_ + np.dot(X[i], self.feature_log_prob_.T)
            # Seleciona classe com maior log-posterior
            y_pred[i] = self.classes_[np.argmax(log_posteriors)]
        
        return y_pred
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Calcula probabilidades das classes para novas amostras.
        
        Fluxo:
        1. Calcula log-posteriors (mesmo que predict)
        2. Aplica softmax: exp(log_post) / ∑ exp(log_post)
        3. Retorna matriz de probabilidades
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de contagens.
        
        Retorna:
        --------
        proba : np.ndarray, shape (n_samples, n_classes)
            Probabilidades de cada classe.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction. Call fit() first.")
        
        X = np.array(X, dtype=float)
        if X.ndim == 1:
            X = X.reshape(1, -1)
        
        n_samples = X.shape[0]
        n_classes = len(self.classes_)
        proba = np.zeros((n_samples, n_classes))
        
        for i in range(n_samples):
            # Calcula log-posterior para cada classe
            log_posteriors = self.class_log_prior_ + np.dot(X[i], self.feature_log_prob_.T)
            # Aplica softmax (subtrai max para estabilidade numérica)
            log_posteriors -= np.max(log_posteriors)
            exp_posteriors = np.exp(log_posteriors)
            proba[i] = exp_posteriors / np.sum(exp_posteriors)
        
        return proba
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula acurácia do modelo.
        
        Parâmetros:
        -----------
        X : np.ndarray, shape (n_samples, n_features)
            Matriz de contagens.
        
        y : np.ndarray, shape (n_samples,)
            Labels verdadeiras.
        
        Retorna:
        --------
        accuracy : float
            Acurácia (0.0 a 1.0).
        """
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    
    def get_params(self) -> Dict:
        """
        Retorna parâmetros do modelo treinado.
        
        Retorna:
        --------
        params : dict
            Dicionário com classes, priors e probabilidades.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'classes': self.classes_,
            'class_log_prior': self.class_log_prior_,
            'feature_log_prob_shape': self.feature_log_prob_.shape,
            'alpha': self.alpha,
        }
    
    def __repr__(self) -> str:
        return f"MultinomialNaiveBayes(alpha={self.alpha})"


def test_multinomial_naive_bayes():
    """
    Auto-testes inline do Multinomial Naive Bayes.
    
    Testes:
    -------
    1. Classificação de texto sintético (3 categorias de erros)
    2. Validação de parâmetros (alpha < 0)
    3. Probabilidades (soma = 1.0)
    4. Predição em novos dados
    """
    print("\n[TESTE] Multinomial Naive Bayes")
    print("=" * 60)
    
    # TESTE 1: Classificação de texto sintético
    print("\n[TESTE 1] Classificação de texto sintético")
    print("-" * 60)
    
    # Dataset sintético: 3 categorias de erros (simulando TF-IDF)
    # Categoria 0: erros de import (palavras: "import", "module", "not", "found")
    # Categoria 1: erros de sintaxe (palavras: "syntax", "indent", "error", "line")
    # Categoria 2: erros de tipo (palavras: "type", "argument", "expected", "got")
    
    np.random.seed(42)
    n_samples_per_class = 30
    n_features = 20
    
    # Gera dados sintéticos com padrões distintos
    X_list = []
    y_list = []
    
    # Classe 0: erros de import
    for _ in range(n_samples_per_class):
        x = np.random.rand(n_features) * 0.1
        x[0:4] += np.random.rand(4) * 0.8  # features 0-3 (import-related)
        X_list.append(x)
        y_list.append(0)
    
    # Classe 1: erros de sintaxe
    for _ in range(n_samples_per_class):
        x = np.random.rand(n_features) * 0.1
        x[4:8] += np.random.rand(4) * 0.8  # features 4-7 (syntax-related)
        X_list.append(x)
        y_list.append(1)
    
    # Classe 2: erros de tipo
    for _ in range(n_samples_per_class):
        x = np.random.rand(n_features) * 0.1
        x[8:12] += np.random.rand(4) * 0.8  # features 8-11 (type-related)
        X_list.append(x)
        y_list.append(2)
    
    X = np.array(X_list)
    y = np.array(y_list)
    
    # Treina modelo
    mnb = MultinomialNaiveBayes(alpha=1.0)
    mnb.fit(X, y)
    
    # Avalia
    accuracy = mnb.score(X, y)
    print(f"  Acurácia no treino: {accuracy*100:.1f}%")
    print(f"  Classes: {mnb.classes_}")
    print(f"  Priors: {np.exp(mnb.class_log_prior_)}")
    
    assert accuracy >= 0.90, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
    print("  ✅ Teste 1 passou")
    
    # TESTE 2: Validação de parâmetros
    print("\n[TESTE 2] Validação de parâmetros")
    print("-" * 60)
    
    try:
        mnb_invalid = MultinomialNaiveBayes(alpha=-1.0)
        print("[FALHA] Teste 2: Deveria lançar ValueError para alpha < 0")
    except ValueError:
        print("[OK] Teste 2 passou (alpha < 0 rejeitado)")
    
    # TESTE 3: Probabilidades
    print("\n[TESTE 3] Probabilidades (soma = 1.0)")
    print("-" * 60)
    
    proba = mnb.predict_proba(X[:5])
    print(f"  Shape: {proba.shape}")
    print(f"  Soma das probabilidades (amostra 0): {np.sum(proba[0]):.6f}")
    
    assert proba.shape == (5, 3), f"[ER] Shape incorreto: {proba.shape}"
    assert np.allclose(np.sum(proba, axis=1), 1.0), "[ER] Probabilidades não somam 1"
    print("  ✅ Teste 3 passou")
    
    # TESTE 4: Predição em novos dados
    print("\n[TESTE 4] Predição em novos dados")
    print("-" * 60)
    
    X_new = np.array([
        [0.9, 0.8, 0.7, 0.6] + [0.1] * 16,  # similar à classe 0
        [0.1] * 4 + [0.9, 0.8, 0.7, 0.6] + [0.1] * 12,  # similar à classe 1
        [0.1] * 8 + [0.9, 0.8, 0.7, 0.6] + [0.1] * 8,  # similar à classe 2
    ])
    
    y_pred = mnb.predict(X_new)
    print(f"  X_new shape: {X_new.shape}")
    print(f"  Predições: {y_pred}")
    print(f"  Esperado: [0, 1, 2]")
    
    assert y_pred[0] == 0, f"[ER] Esperado classe 0, predito {y_pred[0]}"
    assert y_pred[1] == 1, f"[ER] Esperado classe 1, predito {y_pred[1]}"
    assert y_pred[2] == 2, f"[ER] Esperado classe 2, predito {y_pred[2]}"
    print("  ✅ Teste 4 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_multinomial_naive_bayes()
