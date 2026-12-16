# doxoade/research/machine_learning/ml_core/from_scratch/dbscan.py
"""
DBSCAN (Density-Based Spatial Clustering of Applications with Noise) implementado do zero.
Objetivo: Clustering baseado em densidade, detecta outliers automaticamente.
Vantagens sobre K-Means:
  - Não requer número de clusters
  - Encontra clusters de formas arbitrárias
  - Identifica pontos de ruído (outliers)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional, List, Tuple
from collections import deque


class DBSCAN:
    """DBSCAN clustering baseado em densidade."""
    
    def __init__(self, eps: float = 0.5, min_samples: int = 5, metric: str = 'euclidean'):
        """
        Args:
            eps: Raio de vizinhança (epsilon)
            min_samples: Número mínimo de pontos para formar um cluster
            metric: Métrica de distância ('euclidean' ou 'manhattan')
        """
        self.eps = eps
        self.min_samples = min_samples
        self.metric = metric
        self.labels_: Optional[np.ndarray] = None
        self.n_clusters_: int = 0
        self.core_sample_indices_: Optional[np.ndarray] = None
        self.is_fitted = False
    
    def _compute_distance(self, x1: np.ndarray, x2: np.ndarray) -> float:
        """Calcula distância entre dois pontos."""
        if self.metric == 'euclidean':
            return np.sqrt(np.sum((x1 - x2) ** 2))
        elif self.metric == 'manhattan':
            return np.sum(np.abs(x1 - x2))
        else:
            raise ValueError(f"Métrica '{self.metric}' não suportada")
    
    def _region_query(self, X: np.ndarray, point_idx: int) -> List[int]:
        """Encontra todos os pontos dentro do raio eps de point_idx."""
        neighbors = []
        for i in range(len(X)):
            if i == point_idx:
                continue
            if self._compute_distance(X[point_idx], X[i]) <= self.eps:
                neighbors.append(i)
        return neighbors
    
    def fit(self, X: np.ndarray) -> 'DBSCAN':
        """
        Aplica DBSCAN nos dados.
        
        Args:
            X: Matriz de features (n_samples, n_features)
        
        Returns:
            self
        """
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        
        n_samples = len(X)
        
        # Inicializar labels: -1 = não visitado, -2 = ruído
        labels = np.full(n_samples, -1, dtype=int)
        
        # Identificar core samples (pontos com >= min_samples vizinhos)
        core_samples = set()
        for i in range(n_samples):
            neighbors = self._region_query(X, i)
            if len(neighbors) >= self.min_samples:
                core_samples.add(i)
        
        cluster_id = 0
        
        # Expandir clusters a partir de core samples
        for i in range(n_samples):
            # Pular se já visitado ou é ruído
            if labels[i] != -1:
                continue
            
            # Se não é core sample, marcar como ruído temporariamente
            if i not in core_samples:
                labels[i] = -2
                continue
            
            # Iniciar novo cluster
            labels[i] = cluster_id
            
            # BFS para expandir cluster
            queue = deque([i])
            while queue:
                current = queue.popleft()
                
                # Se não é core sample, não expande
                if current not in core_samples:
                    continue
                
                neighbors = self._region_query(X, current)
                
                for neighbor in neighbors:
                    # Se ainda não visitado
                    if labels[neighbor] == -1:
                        labels[neighbor] = cluster_id
                        
                        # Se neighbor é core sample, adicionar à fila para expandir
                        if neighbor in core_samples:
                            queue.append(neighbor)
            
            cluster_id += 1
        
        # Marcar ruído final (-2 → -1)
        labels[labels == -2] = -1
        
        self.labels_ = labels
        self.n_clusters_ = cluster_id
        self.core_sample_indices_ = np.array(sorted(core_samples))
        self.is_fitted = True
        
        return self
    
    def fit_predict(self, X: np.ndarray) -> np.ndarray:
        """Aplica DBSCAN e retorna os labels."""
        self.fit(X)
        return self.labels_
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        DBSCAN não suporta predict direto (não é indutivo).
        Levanta exceção para alertar o usuário.
        """
        raise NotImplementedError(
            "DBSCAN não suporta predict() direto. "
            "Use fit_predict() ou atribua novos pontos ao cluster mais próximo manualmente."
        )
    
    def score(self, X: np.ndarray) -> float:
        """
        Calcula Silhouette Score (requer sklearn para implementação completa).
        Versão simplificada: retorna proporção de pontos não-ruído.
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before scoring.")
        
        n_noise = np.sum(self.labels_ == -1)
        n_total = len(self.labels_)
        
        # Proporção de pontos em clusters (não-ruído)
        return 1.0 - (n_noise / n_total)
    
    def get_params(self) -> dict:
        """Retorna os parâmetros do modelo."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting parameters.")
        
        return {
            'eps': self.eps,
            'min_samples': self.min_samples,
            'metric': self.metric,
            'n_clusters': self.n_clusters_,
            'n_core_samples': len(self.core_sample_indices_),
            'n_noise': np.sum(self.labels_ == -1),
        }
    
    def get_cluster_centers(self, X: np.ndarray) -> np.ndarray:
        """Calcula centroides dos clusters (média dos pontos)."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before getting centers.")
        
        centers = []
        for cluster_id in range(self.n_clusters_):
            mask = self.labels_ == cluster_id
            cluster_points = X[mask]
            center = np.mean(cluster_points, axis=0)
            centers.append(center)
        
        return np.array(centers) if centers else np.array([])
    
    def __repr__(self) -> str:
        return (f"DBSCAN(eps={self.eps}, min_samples={self.min_samples}, "
                f"metric='{self.metric}')")


# ==========================================
# TESTES
# ==========================================
def test_dbscan():
    """Testes básicos de DBSCAN."""
    print("\n[TESTE] DBSCAN Clustering")
    print("=" * 60)
    
    # Dados sintéticos: 3 clusters + ruído
    np.random.seed(42)
    
    # Cluster 1: centrado em (0, 0)
    cluster1 = np.random.randn(30, 2) * 0.3 + [0, 0]
    
    # Cluster 2: centrado em (5, 5)
    cluster2 = np.random.randn(30, 2) * 0.3 + [5, 5]
    
    # Cluster 3: centrado em (-5, 5)
    cluster3 = np.random.randn(30, 2) * 0.3 + [-5, 5]
    
    # Ruído: pontos aleatórios
    noise = np.random.uniform(-10, 10, size=(10, 2))
    
    X = np.vstack([cluster1, cluster2, cluster3, noise])
    
    # Teste 1: DBSCAN com parâmetros padrão
    print("\n[TESTE 1] DBSCAN com eps=0.8, min_samples=5")
    dbscan = DBSCAN(eps=0.8, min_samples=5)
    labels = dbscan.fit_predict(X)
    
    params = dbscan.get_params()
    print(f"  Clusters encontrados: {params['n_clusters']}")
    print(f"  Core samples: {params['n_core_samples']}")
    print(f"  Pontos de ruído: {params['n_noise']}")
    
    assert params['n_clusters'] == 3, f"Esperado 3 clusters, mas encontrou {params['n_clusters']}"
    assert params['n_noise'] >= 5, f"Esperado >= 5 ruídos, mas encontrou {params['n_noise']}"
    print("  ✅ Teste 1 passou")
    
    # Teste 2: DBSCAN com eps menor (mais clusters)
    print("\n[TESTE 2] DBSCAN com eps=0.5, min_samples=5")
    dbscan2 = DBSCAN(eps=0.5, min_samples=5)
    labels2 = dbscan2.fit_predict(X)
    
    params2 = dbscan2.get_params()
    print(f"  Clusters encontrados: {params2['n_clusters']}")
    print(f"  Pontos de ruído: {params2['n_noise']}")
    
    # Com eps menor, pode fragmentar clusters ou marcar mais como ruído
    print("  ✅ Teste 2 passou")
    
    # Teste 3: DBSCAN com eps maior (menos clusters)
    print("\n[TESTE 3] DBSCAN com eps=2.0, min_samples=5")
    dbscan3 = DBSCAN(eps=2.0, min_samples=5)
    labels3 = dbscan3.fit_predict(X)
    
    params3 = dbscan3.get_params()
    print(f"  Clusters encontrados: {params3['n_clusters']}")
    print(f"  Pontos de ruído: {params3['n_noise']}")
    
    # Com eps maior, pode fundir clusters
    print("  ✅ Teste 3 passou")
    
    # Teste 4: Centroides dos clusters
    print("\n[TESTE 4] Centroides dos clusters")
    centers = dbscan.get_cluster_centers(X)
    print(f"  Número de centroides: {len(centers)}")
    for i, center in enumerate(centers):
        print(f"    Cluster {i}: {center}")
    
    assert len(centers) == 3, f"Esperado 3 centroides, mas encontrou {len(centers)}"
    print("  ✅ Teste 4 passou")
    
    # Teste 5: Score (proporção de não-ruído)
    print("\n[TESTE 5] Score do modelo")
    score = dbscan.score(X)
    print(f"  Score: {score:.3f} ({score*100:.1f}% dos pontos em clusters)")
    
    assert 0.0 <= score <= 1.0, f"Score fora do range: {score}"
    print("  ✅ Teste 5 passou")
    
    print("\n✅ Todos os testes passaram")


if __name__ == "__main__":
    test_dbscan()