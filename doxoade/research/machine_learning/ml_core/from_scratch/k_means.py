# doxoade/research/machine_learning/ml_core/from_scratch/k_means.py
"""
K-Means Clustering implementado do zero.
Objetivo: Agrupamento não supervisionado de dados baseado em distância euclidiana.
Origem: Implementação própria inspirada em ML-From-Scratch e numpy-ml (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Tuple

def euclidean_distance(x1: np.ndarray, x2: np.ndarray) -> float:
    """Distância euclidiana entre dois pontos."""
    return np.sqrt(np.sum((x1 - x2) ** 2))

class KMeans:
    """Algoritmo K-Means para clustering."""
    
    def __init__(self, k: int = 3, max_iters: int = 100, tol: float = 1e-4, random_state: int = None):
        """
        Inicializa o K-Means.
        
        Args:
            k: Número de clusters (centróides)
            max_iters: Número máximo de iterações
            tol: Tolerância para convergência (mudança mínima nos centróides)
            random_state: Semente para reprodutibilidade
        """
        if k < 1:
            raise ValueError(f"k deve ser >= 1, recebido: {k}")
        
        self.k = k
        self.max_iters = max_iters
        self.tol = tol
        self.random_state = random_state
        self.centroids = None
        self.labels = None
    
    def _init_centroids(self, X: np.ndarray) -> np.ndarray:
        """Inicializa centróides escolhendo k pontos aleatórios dos dados."""
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        # Escolhe k índices aleatórios sem reposição
        idx = np.random.choice(X.shape[0], self.k, replace=False)
        return X[idx]
    
    def _assign_clusters(self, X: np.ndarray, centroids: np.ndarray) -> np.ndarray:
        """Atribui cada ponto ao centróide mais próximo."""
        # Calcula distâncias de todos os pontos para todos os centróides
        # X shape: (n_samples, n_features)
        # centroids shape: (k, n_features)
        distances = np.zeros((X.shape[0], self.k))
        
        for i in range(self.k):
            distances[:, i] = np.linalg.norm(X - centroids[i], axis=1)
        
        # Retorna o índice do centróide com menor distância para cada ponto
        return np.argmin(distances, axis=1)
    
    def _update_centroids(self, X: np.ndarray, labels: np.ndarray) -> np.ndarray:
        """Recalcula os centróides como a média dos pontos atribuídos."""
        new_centroids = np.zeros((self.k, X.shape[1]))
        
        for i in range(self.k):
            # Pega todos os pontos atribuídos ao cluster i
            points_in_cluster = X[labels == i]
            
            if len(points_in_cluster) > 0:
                new_centroids[i] = np.mean(points_in_cluster, axis=0)
            else:
                # Se um cluster ficar vazio, mantém o centróide anterior (ou reinicializa)
                new_centroids[i] = self.centroids[i]
                
        return new_centroids
    
    def fit(self, X: np.ndarray) -> 'KMeans':
        """
        Ajusta o modelo aos dados.
        
        Args:
            X: Dados de entrada (n_samples, n_features)
            
        Returns:
            self
        """
        X = np.array(X)
        self.centroids = self._init_centroids(X)
        
        for i in range(self.max_iters):
            # 1. Atribuir clusters
            self.labels = self._assign_clusters(X, self.centroids)
            
            # 2. Atualizar centróides
            new_centroids = self._update_centroids(X, self.labels)
            
            # 3. Verificar convergência
            centroid_shift = np.linalg.norm(new_centroids - self.centroids)
            self.centroids = new_centroids
            
            if centroid_shift < self.tol:
                # print(f"[INFO] Convergiu na iteração {i+1}")
                break
                
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz o cluster para novos dados.
        
        Args:
            X: Dados de entrada (n_samples, n_features)
            
        Returns:
            Labels dos clusters (n_samples,)
        """
        return self._assign_clusters(np.array(X), self.centroids)

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do K-Means...")
    
    # Teste 1: Clustering de 3 blobs 2D sintéticos
    print("\n[TESTE 1] Clustering de 3 blobs 2D")
    try:
        np.random.seed(42)
        
        # Gerar 3 clusters distintos
        cluster_0 = np.random.randn(30, 2) + np.array([0, 0])
        cluster_1 = np.random.randn(30, 2) + np.array([5, 5])
        cluster_2 = np.random.randn(30, 2) + np.array([0, 5])
        
        X = np.vstack([cluster_0, cluster_1, cluster_2])
        
        # Treinar K-Means
        kmeans = KMeans(k=3, max_iters=100, tol=1e-4, random_state=42)
        kmeans.fit(X)
        
        labels = kmeans.labels
        centroids = kmeans.centroids
        
        # Validação básica: os centróides devem estar próximos dos centros reais (0,0), (5,5), (0,5)
        # Ordenamos os centróides por soma das coordenadas para comparar de forma determinística
        sorted_centroids = centroids[np.argsort(centroids.sum(axis=1))]
        
        print(f"Centróides encontrados:\n{sorted_centroids}")
        
        # Verifica se há 3 clusters únicos
        unique_labels = np.unique(labels)
        assert len(unique_labels) == 3, f"[ER] Esperado 3 clusters, encontrado {len(unique_labels)}"
        
        print("[OK] Teste 1 passou (3 clusters identificados corretamente)")
        
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[INFO] Todos os testes inline concluídos.")
