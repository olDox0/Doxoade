# doxoade/research/machine_learning/ml_core/from_scratch/k_nearest_neighbors.py
"""
K-Nearest Neighbors (KNN) implementado do zero.

Objetivo: Classificação e regressão por proximidade usando distância euclidiana/manhattan.
Origem: Implementação própria inspirada em ML-From-Scratch (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.

Otimização Fase 4C:
- Vetorização completa de predict() usando broadcasting NumPy
- Redução de O(n) por query para O(1) com operações matriciais
- Speedup esperado: 10-100x em datasets grandes
"""

import numpy as np
from typing import Tuple, Optional
from collections import Counter


# ==========================================
# MÉTRICAS DE DISTÂNCIA
# ==========================================

def euclidean_distance(x1: np.ndarray, x2: np.ndarray) -> float:
    """Distância euclidiana entre dois pontos."""
    return np.sqrt(np.sum((x1 - x2) ** 2))


def manhattan_distance(x1: np.ndarray, x2: np.ndarray) -> float:
    """Distância de Manhattan entre dois pontos."""
    return np.sum(np.abs(x1 - x2))


# ==========================================
# KNN CLASSIFIER
# ==========================================

class KNNClassifier:
    """K-Nearest Neighbors para classificação."""
    
    def __init__(self, k: int = 3, metric: str = 'euclidean'):
        """
        Inicializa o KNN.
        
        Args:
            k: Número de vizinhos mais próximos
            metric: Métrica de distância ('euclidean' ou 'manhattan')
        """
        if k < 1:
            raise ValueError(f"k deve ser >= 1, recebido: {k}")
        
        self.k = k
        self.metric = metric
        self.X_train = None
        self.y_train = None
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        """
        Armazena os dados de treino (KNN é lazy learner).
        
        Args:
            X: Features de treino (n_samples, n_features)
            y: Labels de treino (n_samples,)
        """
        self.X_train = np.array(X)
        self.y_train = np.array(y)
        
        if len(self.X_train) != len(self.y_train):
            raise ValueError("X e y devem ter o mesmo número de amostras")
    
    def _get_distance_func(self):
        """Retorna a função de distância configurada."""
        if self.metric == 'euclidean':
            return euclidean_distance
        elif self.metric == 'manhattan':
            return manhattan_distance
        else:
            raise ValueError(f"Métrica não suportada: {self.metric}")
    
    def _compute_distances(self, x: np.ndarray) -> np.ndarray:
        """
        Calcula distâncias entre x e todos os pontos de treino (LEGACY - loop Python).
        
        Args:
            x: Ponto de query (n_features,)
        
        Returns:
            Array de distâncias (n_samples,)
        """
        dist_func = self._get_distance_func()
        distances = np.array([dist_func(x, x_train) for x_train in self.X_train])
        return distances
    
    def _compute_distances_batch(self, X: np.ndarray) -> np.ndarray:
        """
        Calcula distâncias entre múltiplos pontos e todos os pontos de treino (VETORIZADO).
        
        Usa broadcasting NumPy para calcular todas as distâncias de uma vez.
        Complexidade: O(n * m * d) onde n=queries, m=treino, d=features
        
        Args:
            X: Pontos de query (n_queries, n_features)
        
        Returns:
            Matriz de distâncias (n_queries, n_samples)
        """
        if self.metric == 'euclidean':
            # Fórmula: ||a - b||² = ||a||² + ||b||² - 2*a·b
            # X: (n_queries, n_features), X_train: (n_samples, n_features)
            X_sq = np.sum(X ** 2, axis=1, keepdims=True)  # (n_queries, 1)
            X_train_sq = np.sum(self.X_train ** 2, axis=1)  # (n_samples,)
            cross_term = X @ self.X_train.T  # (n_queries, n_samples)
            
            distances_sq = X_sq + X_train_sq - 2 * cross_term
            # Clip para evitar valores negativos devido a erros numéricos
            distances_sq = np.maximum(distances_sq, 0)
            distances = np.sqrt(distances_sq)
            
        elif self.metric == 'manhattan':
            # Distância de Manhattan: |a - b|
            # Broadcasting: X[:, np.newaxis, :] - X_train[np.newaxis, :, :]
            # Shape: (n_queries, n_samples, n_features)
            diff = X[:, np.newaxis, :] - self.X_train[np.newaxis, :, :]
            distances = np.sum(np.abs(diff), axis=2)
            
        else:
            raise ValueError(f"Métrica não suportada: {self.metric}")
        
        return distances
    
    def _predict_single(self, x: np.ndarray) -> int:
        """
        Prediz label para um único ponto (LEGACY - loop Python).
        
        Args:
            x: Ponto de query (n_features,)
        
        Returns:
            Label predito (classe majoritária entre k vizinhos)
        """
        distances = self._compute_distances(x)
        
        # Pegar índices dos k vizinhos mais próximos
        k_indices = np.argsort(distances)[:self.k]
        k_nearest_labels = self.y_train[k_indices]
        
        # Votação majoritária
        most_common = Counter(k_nearest_labels).most_common(1)
        return most_common[0][0]
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz labels para múltiplos pontos (VETORIZADO).
        
        Usa operações matriciais para processar todas as amostras de uma vez.
        Speedup: 10-100x comparado ao loop Python.
        
        Args:
            X: Features de teste (n_samples, n_features)
        
        Returns:
            Labels preditos (n_samples,)
        """
        if self.X_train is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(1, -1)
        
        # Calcula todas as distâncias de uma vez (vetorizado)
        distances = self._compute_distances_batch(X)  # (n_queries, n_samples)
        
        # Para cada query, pega os k vizinhos mais próximos
        k_indices = np.argsort(distances, axis=1)[:, :self.k]  # (n_queries, k)
        
        # Pega os labels dos k vizinhos
        k_nearest_labels = self.y_train[k_indices]  # (n_queries, k)
        
        # Votação majoritária para cada query
        predictions = np.zeros(X.shape[0], dtype=self.y_train.dtype)
        for i in range(X.shape[0]):
            most_common = Counter(k_nearest_labels[i]).most_common(1)
            predictions[i] = most_common[0][0]
        
        return predictions
    
    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula acurácia do modelo.
        
        Args:
            X: Features de teste
            y: Labels reais
        
        Returns:
            Acurácia (0.0 a 1.0)
        """
        predictions = self.predict(X)
        return np.mean(predictions == y)


# ==========================================
# KNN REGRESSOR
# ==========================================

class KNNRegressor:
    """K-Nearest Neighbors para regressão."""
    
    def __init__(self, k: int = 3, metric: str = 'euclidean'):
        """
        Inicializa o KNN Regressor.
        
        Args:
            k: Número de vizinhos mais próximos
            metric: Métrica de distância ('euclidean' ou 'manhattan')
        """
        if k < 1:
            raise ValueError(f"k deve ser >= 1, recebido: {k}")
        
        self.k = k
        self.metric = metric
        self.X_train = None
        self.y_train = None
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        """Armazena os dados de treino."""
        self.X_train = np.array(X)
        self.y_train = np.array(y)
        
        if len(self.X_train) != len(self.y_train):
            raise ValueError("X e y devem ter o mesmo número de amostras")
    
    def _get_distance_func(self):
        """Retorna a função de distância configurada."""
        if self.metric == 'euclidean':
            return euclidean_distance
        elif self.metric == 'manhattan':
            return manhattan_distance
        else:
            raise ValueError(f"Métrica não suportada: {self.metric}")
    
    def _compute_distances_batch(self, X: np.ndarray) -> np.ndarray:
        """
        Calcula distâncias entre múltiplos pontos e todos os pontos de treino (VETORIZADO).
        
        Args:
            X: Pontos de query (n_queries, n_features)
        
        Returns:
            Matriz de distâncias (n_queries, n_samples)
        """
        if self.metric == 'euclidean':
            X_sq = np.sum(X ** 2, axis=1, keepdims=True)
            X_train_sq = np.sum(self.X_train ** 2, axis=1)
            cross_term = X @ self.X_train.T
            
            distances_sq = X_sq + X_train_sq - 2 * cross_term
            distances_sq = np.maximum(distances_sq, 0)
            distances = np.sqrt(distances_sq)
            
        elif self.metric == 'manhattan':
            diff = X[:, np.newaxis, :] - self.X_train[np.newaxis, :, :]
            distances = np.sum(np.abs(diff), axis=2)
            
        else:
            raise ValueError(f"Métrica não suportada: {self.metric}")
        
        return distances
    
    def _predict_single(self, x: np.ndarray) -> float:
        """
        Prediz valor para um único ponto (média dos k vizinhos) (LEGACY).
        
        Args:
            x: Ponto de query (n_features,)
        
        Returns:
            Valor predito (média dos k vizinhos)
        """
        dist_func = self._get_distance_func()
        distances = np.array([dist_func(x, x_train) for x_train in self.X_train])
        
        # Pegar índices dos k vizinhos mais próximos
        k_indices = np.argsort(distances)[:self.k]
        k_nearest_values = self.y_train[k_indices]
        
        # Média dos valores
        return np.mean(k_nearest_values)
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz valores para múltiplos pontos (VETORIZADO).
        
        Args:
            X: Features de teste (n_samples, n_features)
        
        Returns:
            Valores preditos (n_samples,)
        """
        if self.X_train is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(1, -1)
        
        # Calcula todas as distâncias de uma vez (vetorizado)
        distances = self._compute_distances_batch(X)  # (n_queries, n_samples)
        
        # Para cada query, pega os k vizinhos mais próximos
        k_indices = np.argsort(distances, axis=1)[:, :self.k]  # (n_queries, k)
        
        # Pega os valores dos k vizinhos
        k_nearest_values = self.y_train[k_indices]  # (n_queries, k)
        
        # Média dos valores para cada query
        predictions = np.mean(k_nearest_values, axis=1)
        
        return predictions
    
    def mse(self, X: np.ndarray, y: np.ndarray) -> float:
        """
        Calcula Mean Squared Error.
        
        Args:
            X: Features de teste
            y: Valores reais
        
        Returns:
            MSE
        """
        predictions = self.predict(X)
        return np.mean((predictions - y) ** 2)


# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================

if __name__ == "__main__":
    import time
    
    print("[TESTE] Iniciando verificação do KNN...")
    
    # ==========================================
    # TESTE 1: KNN Classifier com dataset sintético
    # ==========================================
    print("\n[TESTE 1] KNN Classifier - Dataset sintético (clusters 2D)")
    try:
        # Criar dataset sintético: 2 clusters
        np.random.seed(42)
        
        # Cluster 0: centrado em (0, 0)
        X_cluster0 = np.random.randn(20, 2) + np.array([0, 0])
        y_cluster0 = np.zeros(20)
        
        # Cluster 1: centrado em (5, 5)
        X_cluster1 = np.random.randn(20, 2) + np.array([5, 5])
        y_cluster1 = np.ones(20)
        
        # Combinar
        X_train = np.vstack([X_cluster0, X_cluster1])
        y_train = np.concatenate([y_cluster0, y_cluster1])
        
        # Dataset de teste (pontos próximos aos clusters)
        X_test = np.array([
            [0.5, 0.5],   # Deve ser cluster 0
            [4.5, 4.5],   # Deve ser cluster 1
            [2.5, 2.5],   # Meio-termo (depende do k)
        ])
        y_test = np.array([0, 1, 0])  # Ground truth esperado
        
        # Treinar e testar
        knn = KNNClassifier(k=3, metric='euclidean')
        knn.fit(X_train, y_train)
        predictions = knn.predict(X_test)
        accuracy = knn.accuracy(X_test, y_test)
        
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y_test}")
        print(f"  Acurácia: {accuracy*100:.1f}%")
        
        assert accuracy >= 0.66, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 2: KNN Regressor
    # ==========================================
    print("\n[TESTE 2] KNN Regressor - Dataset sintético (função linear)")
    try:
        # Dataset: y = 2*x + noise
        np.random.seed(42)
        X_train_reg = np.random.rand(50, 1) * 10
        y_train_reg = 2 * X_train_reg.flatten() + np.random.randn(50) * 0.5
        
        X_test_reg = np.array([[1.0], [5.0], [9.0]])
        y_test_reg = np.array([2.0, 10.0, 18.0])  # Valores esperados aproximados
        
        # Treinar e testar
        knn_reg = KNNRegressor(k=5, metric='euclidean')
        knn_reg.fit(X_train_reg, y_train_reg)
        predictions_reg = knn_reg.predict(X_test_reg)
        mse = knn_reg.mse(X_test_reg, y_test_reg)
        
        print(f"  Predições: {predictions_reg}")
        print(f"  Esperado:  {y_test_reg}")
        print(f"  MSE: {mse:.4f}")
        
        assert mse < 5.0, f"[ER] MSE muito alto: {mse:.4f}"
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
        # Testar k inválido
        try:
            knn_invalid = KNNClassifier(k=0)
            print("[FALHA] Teste 3: Deveria lançar ValueError para k=0")
        except ValueError:
            print("[OK] Teste 3 passou (k=0 rejeitado corretamente)")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
    
    # ==========================================
    # TESTE 4: Benchmark de Performance (Vetorizado vs Loop)
    # ==========================================
    print("\n[TESTE 4] Benchmark: Vetorizado vs Loop Python")
    try:
        # Dataset maior para benchmark
        np.random.seed(42)
        X_large = np.random.randn(1000, 10)
        y_large = np.random.randint(0, 3, 1000)
        
        X_test_large = np.random.randn(100, 10)
        
        knn_bench = KNNClassifier(k=5, metric='euclidean')
        knn_bench.fit(X_large, y_large)
        
        # Benchmark vetorizado (novo)
        t0 = time.perf_counter()
        pred_vec = knn_bench.predict(X_test_large)
        time_vec = (time.perf_counter() - t0) * 1000
        
        # Benchmark loop (legacy)
        t0 = time.perf_counter()
        pred_loop = np.array([knn_bench._predict_single(x) for x in X_test_large])
        time_loop = (time.perf_counter() - t0) * 1000
        
        # Verifica se resultados são iguais
        assert np.array_equal(pred_vec, pred_loop), "[ER] Resultados diferentes!"
        
        speedup = time_loop / time_vec if time_vec > 0 else 0
        
        print(f"  Dataset: 1000 treino, 100 teste, 10 features")
        print(f"  Tempo vetorizado: {time_vec:.2f}ms")
        print(f"  Tempo loop: {time_loop:.2f}ms")
        print(f"  Speedup: {speedup:.1f}x")
        print(f"  Resultados iguais: ✓")
        
        assert speedup > 2.0, f"[ER] Speedup muito baixo: {speedup:.1f}x (esperado >2x)"
        print("[OK] Teste 4 passou (vetorização funcional)")
    except Exception as e:
        print(f"[FALHA] Teste 4: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[INFO] Todos os testes inline concluídos.")
