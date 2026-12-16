# doxoade/research/machine_learning/ml_core/from_scratch/pca.py
"""
Principal Component Analysis (PCA) implementado do zero.
Objetivo: Redução de dimensionalidade via projeção em autovetores da matriz de covariância.
Origem: Implementação própria inspirada em ML-From-Scratch e numpy-ml (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional, Tuple

class PCA:
    """Principal Component Analysis para redução de dimensionalidade."""
    
    def __init__(self, n_components: int = 2):
        """
        Inicializa o PCA.
        
        Args:
            n_components: Número de componentes principais a manter
        """
        if n_components < 1:
            raise ValueError(f"n_components deve ser >= 1, recebido: {n_components}")
        
        self.n_components = n_components
        self.components = None        # Autovetores (n_components, n_features)
        self.mean = None              # Média dos dados (para centralização)
        self.explained_variance = None
        self.explained_variance_ratio = None
        self.singular_values = None
        self.n_features = None
    
    def _center_data(self, X: np.ndarray) -> np.ndarray:
        """Centraliza os dados subtraindo a média."""
        return X - self.mean
    
    def _covariance_matrix(self, X_centered: np.ndarray) -> np.ndarray:
        """Calcula a matriz de covariância dos dados centralizados."""
        n_samples = X_centered.shape[0]
        return np.dot(X_centered.T, X_centered) / (n_samples - 1)
    
    def fit(self, X: np.ndarray) -> 'PCA':
        """
        Ajusta o modelo aos dados, calculando componentes principais.
        
        Args:
            X: Dados de entrada (n_samples, n_features)
        
        Returns:
            self
        """
        X = np.array(X, dtype=float)
        
        if X.ndim != 2:
            raise ValueError(f"X deve ser 2D, recebido shape: {X.shape}")
        
        n_samples, n_features = X.shape
        self.n_features = n_features
        
        if self.n_components > n_features:
            raise ValueError(
                f"n_components ({self.n_components}) não pode ser maior que "
                f"n_features ({n_features})"
            )
        
        # 1. Calcular e subtrair a média
        self.mean = np.mean(X, axis=0)
        X_centered = self._center_data(X)
        
        # 2. Calcular matriz de covariância
        cov_matrix = self._covariance_matrix(X_centered)
        
        # 3. Calcular autovalores e autovetores
        # np.linalg.eigh retorna em ordem crescente, então invertemos
        eigenvalues, eigenvectors = np.linalg.eigh(cov_matrix)
        
        # Ordenar em ordem decrescente
        sorted_idx = np.argsort(eigenvalues)[::-1]
        eigenvalues = eigenvalues[sorted_idx]
        eigenvectors = eigenvectors[:, sorted_idx]
        
        # 4. Selecionar os n_components principais
        self.components = eigenvectors[:, :self.n_components].T  # (n_components, n_features)
        self.singular_values = np.sqrt(np.maximum(eigenvalues[:self.n_components], 0))
        
        # 5. Calcular variância explicada
        self.explained_variance = eigenvalues[:self.n_components]
        total_variance = np.sum(eigenvalues)
        self.explained_variance_ratio = self.explained_variance / total_variance if total_variance > 0 else np.zeros(self.n_components)
        
        return self
    
    def transform(self, X: np.ndarray) -> np.ndarray:
        """
        Projeta os dados nos componentes principais.
        
        Args:
            X: Dados de entrada (n_samples, n_features)
        
        Returns:
            Dados projetados (n_samples, n_components)
        """
        if self.components is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X, dtype=float)
        X_centered = self._center_data(X)
        return np.dot(X_centered, self.components.T)
    
    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        """Ajusta o modelo e transforma os dados."""
        self.fit(X)
        return self.transform(X)
    
    def inverse_transform(self, X_transformed: np.ndarray) -> np.ndarray:
        """
        Reconstrói os dados originais a partir dos dados transformados.
        
        Args:
            X_transformed: Dados projetados (n_samples, n_components)
        
        Returns:
            Dados reconstruídos (n_samples, n_features)
        """
        if self.components is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X_transformed = np.array(X_transformed, dtype=float)
        X_reconstructed = np.dot(X_transformed, self.components) + self.mean
        return X_reconstructed
    
    def reconstruction_error(self, X: np.ndarray) -> float:
        """
        Calcula o erro de reconstrução (MSE) após transformação e reconstrução.
        
        Args:
            X: Dados originais
        
        Returns:
            Erro médio quadrático de reconstrução
        """
        X_transformed = self.transform(X)
        X_reconstructed = self.inverse_transform(X_transformed)
        return np.mean((X - X_reconstructed) ** 2)

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do PCA...")
    
    # ==========================================
    # TESTE 1: Redução de dimensionalidade (3D -> 2D)
    # ==========================================
    print("\n[TESTE 1] Redução 3D -> 2D com dados correlacionados")
    try:
        np.random.seed(42)
        
        # Dados 3D com correlação forte (plano inclinado)
        n_samples = 100
        t = np.random.rand(n_samples) * 10
        noise = np.random.randn(n_samples, 3) * 0.1
        
        X = np.column_stack([
            t + noise[:, 0],
            2 * t + noise[:, 1],
            3 * t + noise[:, 2]
        ])
        
        # Aplicar PCA
        pca = PCA(n_components=2)
        X_transformed = pca.fit_transform(X)
        
        print(f"  Shape original: {X.shape}")
        print(f"  Shape transformado: {X_transformed.shape}")
        print(f"  Variância explicada: {pca.explained_variance_ratio * 100}")
        print(f"  Total variância retida: {sum(pca.explained_variance_ratio) * 100:.2f}%")
        
        # Verificar se a primeira componente captura a maior variância
        assert pca.explained_variance_ratio[0] > pca.explained_variance_ratio[1], \
            "[ER] Primeira componente não é a mais importante"
        
        # Verificar se retém >95% da variância (dados são quase 1D)
        assert sum(pca.explained_variance_ratio) > 0.95, \
            f"[ER] Variância retida muito baixa: {sum(pca.explained_variance_ratio):.2%}"
        
        print("[OK] Teste 1 passou")
        
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 2: Reconstrução (inverse_transform)
    # ==========================================
    print("\n[TESTE 2] Reconstrução com n_components = n_features")
    try:
        np.random.seed(42)
        X = np.random.randn(50, 4)
        
        # PCA com todos os componentes deve reconstruir perfeitamente
        pca = PCA(n_components=4)
        X_transformed = pca.fit_transform(X)
        X_reconstructed = pca.inverse_transform(X_transformed)
        
        error = np.mean((X - X_reconstructed) ** 2)
        print(f"  Erro de reconstrução: {error:.2e}")
        
        assert error < 1e-10, f"[ER] Erro muito alto: {error}"
        print("[OK] Teste 2 passou (reconstrução perfeita)")
        
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 3: Validação de parâmetros
    # ==========================================
    print("\n[TESTE 3] Validação de parâmetros")
    try:
        # Testar n_components inválido
        try:
            PCA(n_components=0)
            print("[FALHA] Teste 3: Deveria lançar ValueError para n_components=0")
        except ValueError:
            pass
        
        # Testar n_components > n_features
        try:
            pca = PCA(n_components=10)
            pca.fit(np.random.randn(10, 3))
            print("[FALHA] Teste 3: Deveria lançar ValueError para n_components > n_features")
        except ValueError:
            pass
        
        print("[OK] Teste 3 passou (validações funcionando)")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
    
    print("\n[INFO] Todos os testes inline concluídos.")
