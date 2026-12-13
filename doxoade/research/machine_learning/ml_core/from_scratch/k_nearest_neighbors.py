# doxoade/research/machine_learning/ml_core/from_scratch/k_nearest_neighbors.py
"""
K-Nearest Neighbors (KNN) implementado do zero.
Objetivo: Classificação e regressão por proximidade usando distância euclidiana.
Origem: Implementação própria inspirada em ML-From-Scratch (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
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
        Calcula distâncias entre x e todos os pontos de treino.
        
        Args:
            x: Ponto de query (n_features,)
        
        Returns:
            Array de distâncias (n_samples,)
        """
        dist_func = self._get_distance_func()
        distances = np.array([dist_func(x, x_train) for x_train in self.X_train])
        return distances
    
    def _predict_single(self, x: np.ndarray) -> int:
        """
        Prediz label para um único ponto.
        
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
        Prediz labels para múltiplos pontos.
        
        Args:
            X: Features de teste (n_samples, n_features)
        
        Returns:
            Labels preditos (n_samples,)
        """
        if self.X_train is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X)
        predictions = np.array([self._predict_single(x) for x in X])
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
    
    def _predict_single(self, x: np.ndarray) -> float:
        """
        Prediz valor para um único ponto (média dos k vizinhos).
        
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
        Prediz valores para múltiplos pontos.
        
        Args:
            X: Features de teste (n_samples, n_features)
        
        Returns:
            Valores preditos (n_samples,)
        """
        if self.X_train is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X)
        predictions = np.array([self._predict_single(x) for x in X])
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
    
    print("\n[INFO] Todos os testes inline concluídos.")
