# doxoade/research/machine_learning/ml_core/pipeline.py
"""
Pipeline Encadeável para Algoritmos ML.
Objetivo: Combinar transformers e estimadores em sequência (ex: PCA→KNN).
Separação de Concerns: Orquestração de fluxo, não implementação de algoritmos.
"""
import sys
import inspect
import numpy as np
from pathlib import Path
from typing import List, Tuple, Union, Optional

# Garantir que ml_core esteja no path para imports absolutos
_project_root = Path(__file__).resolve().parents[1]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from ml_core.api import BaseEstimator, TransformerMixin


def _extract_params(obj) -> dict:
    """
    Extrai parâmetros de um estimador via introspecção.
    Pega atributos públicos que não terminam com '_' (convenção sklearn).
    """
    params = {}
    for key, value in vars(obj).items():
        if not key.startswith('_') and not callable(value):
            params[key] = value
    return params


def _method_accepts_y(method, method_name: str) -> bool:
    """
    Verifica se um método aceita o parâmetro y.
    Usa introspecção para verificar a assinatura.
    """
    try:
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        # Verifica se tem 'y' ou 'y_train' ou 'labels'
        return 'y' in params or 'y_train' in params or 'labels' in params
    except (ValueError, TypeError):
        return False


class Pipeline:
    """Pipeline encadeável de transformers e estimadores."""
    
    def __init__(self, steps: List[Tuple[str, Union[BaseEstimator, TransformerMixin]]]):
        """
        Inicializa o pipeline.
        
        Args:
            steps: Lista de (nome, estimador/transformer) em ordem
        """
        self.steps = steps
        self._validate_steps()
    
    def _validate_steps(self):
        """Valida se os steps são compatíveis."""
        for i, (name, estimator) in enumerate(self.steps[:-1]):
            # Duck typing: verifica se tem métodos fit/transform
            if not hasattr(estimator, 'transform') or not hasattr(estimator, 'fit'):
                raise ValueError(
                    f"Step '{name}' não possui métodos fit/transform. "
                    f"Apenas o último step pode ser um estimador final."
                )
    
    def fit(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> 'Pipeline':
        """Ajusta todos os steps do pipeline."""
        X_transformed = X
        
        for name, estimator in self.steps:
            if hasattr(estimator, 'fit_transform') and estimator != self.steps[-1][1]:
                # É um transformer (exceto o último)
                # CORREÇÃO: Verificar se aceita y antes de passar
                if _method_accepts_y(estimator.fit_transform, 'fit_transform'):
                    X_transformed = estimator.fit_transform(X_transformed, y)
                else:
                    X_transformed = estimator.fit_transform(X_transformed)
            else:
                # É o estimador final
                if _method_accepts_y(estimator.fit, 'fit'):
                    estimator.fit(X_transformed, y)
                else:
                    estimator.fit(X_transformed)
        
        return self
    
    def transform(self, X: np.ndarray) -> np.ndarray:
        """Transforma dados através de todos os transformers."""
        X_transformed = X
        
        for name, estimator in self.steps:
            if hasattr(estimator, 'transform'):
                X_transformed = estimator.transform(X_transformed)
        
        return X_transformed
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Prediz usando o último step (estimador final)."""
        X_transformed = self.transform(X)
        final_estimator = self.steps[-1][1]
        return final_estimator.predict(X_transformed)
    
    def fit_predict(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> np.ndarray:
        """Ajusta e prediz."""
        self.fit(X, y)
        return self.predict(X)
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula score do estimador final."""
        X_transformed = self.transform(X)
        final_estimator = self.steps[-1][1]
        
        if hasattr(final_estimator, 'score'):
            return final_estimator.score(X_transformed, y)
        else:
            raise AttributeError(f"Estimador final não possui método score()")
    
    def get_params(self) -> dict:
        """Retorna parâmetros de todos os steps (formato sklearn-like)."""
        params = {}
        for name, estimator in self.steps:
            step_params = _extract_params(estimator)
            for key, value in step_params.items():
                params[f"{name}__{key}"] = value
        return params
    
    def __repr__(self) -> str:
        steps_str = ", ".join([f"{name}={type(est).__name__}" for name, est in self.steps])
        return f"Pipeline([{steps_str}])"


# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Pipeline...")
    
    # Imports locais (após sys.path fix)
    from ml_core.from_scratch.pca import PCA
    from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier
    from ml_core.from_scratch.k_means import KMeans
    
    # ==========================================
    # TESTE 1: Pipeline PCA → KNN (classificação)
    # ==========================================
    print("\n[TESTE 1] Pipeline PCA → KNN (classificação)")
    try:
        # Dataset sintético: 2 clusters em 5D
        np.random.seed(42)
        X_cluster0 = np.random.randn(30, 5) + np.array([0, 0, 0, 0, 0])
        X_cluster1 = np.random.randn(30, 5) + np.array([3, 3, 3, 3, 3])
        X_train = np.vstack([X_cluster0, X_cluster1])
        y_train = np.array([0] * 30 + [1] * 30)
        
        # Criar pipeline
        pipe = Pipeline([
            ('pca', PCA(n_components=2)),
            ('knn', KNNClassifier(k=3))
        ])
        
        # Treinar
        pipe.fit(X_train, y_train)
        
        # Predizer
        predictions = pipe.predict(X_train)
        accuracy = np.mean(predictions == y_train)
        
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Pipeline: {pipe}")
        
        assert accuracy >= 0.9, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 1 passou")
        
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 2: Pipeline PCA → K-Means (clustering)
    # ==========================================
    print("\n[TESTE 2] Pipeline PCA → K-Means (clustering)")
    try:
        # Dataset: 3 clusters em 10D
        np.random.seed(42)
        cluster_data = []
        for i in range(3):
            center = np.array([i * 3] * 10)
            cluster_data.append(np.random.randn(20, 10) + center)
        
        X_train = np.vstack(cluster_data)
        
        # Criar pipeline
        pipe = Pipeline([
            ('pca', PCA(n_components=3)),
            ('kmeans', KMeans(k=3, random_state=42))
        ])
        
        # Treinar
        pipe.fit(X_train)
        
        # Predizer clusters
        labels = pipe.predict(X_train)
        unique_labels = np.unique(labels)
        
        print(f"  Clusters encontrados: {len(unique_labels)}")
        print(f"  Pipeline: {pipe}")
        
        assert len(unique_labels) == 3, f"[ER] Esperado 3 clusters, encontrado {len(unique_labels)}"
        print("[OK] Teste 2 passou")
        
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 3: Validação de steps inválidos
    # ==========================================
    print("\n[TESTE 3] Validação de steps inválidos")
    try:
        # Tentar criar pipeline com step inválido (sem transform)
        class InvalidEstimator:
            def fit(self, X, y=None):
                pass
            def predict(self, X):
                return np.zeros(len(X))
        
        try:
            pipe = Pipeline([
                ('invalid', InvalidEstimator()),
                ('knn', KNNClassifier(k=3))
            ])
            print("[FALHA] Teste 3: Deveria lançar ValueError para step sem transform")
        except ValueError as e:
            print(f"[OK] Teste 3 passou (ValueError capturado: {str(e)[:50]}...)")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
    
    # ==========================================
    # TESTE 4: get_params e __repr__
    # ==========================================
    print("\n[TESTE 4] get_params e __repr__")
    try:
        pipe = Pipeline([
            ('pca', PCA(n_components=2)),
            ('knn', KNNClassifier(k=5))
        ])
        
        params = pipe.get_params()
        repr_str = repr(pipe)
        
        print(f"  Parâmetros extraídos: {list(params.keys())[:3]}...")
        print(f"  Repr: {repr_str}")
        
        # Verificar se os parâmetros foram extraídos corretamente
        assert len(params) > 0, "[ER] Nenhum parâmetro extraído"
        assert 'Pipeline' in repr_str, "[ER] Repr não contém 'Pipeline'"
        assert 'PCA' in repr_str, "[ER] Repr não contém 'PCA'"
        assert 'KNNClassifier' in repr_str, "[ER] Repr não contém 'KNNClassifier'"
        
        print("[OK] Teste 4 passou")
        
    except Exception as e:
        print(f"[FALHA] Teste 4: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[INFO] Todos os testes inline concluídos.")
