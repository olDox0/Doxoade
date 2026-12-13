# doxoade/research/machine_learning/ml_core/api.py
"""
API Unificada para Algoritmos ML.
Objetivo: Contrato base (sklearn-like) para todos os algoritmos.
Separação de Concerns: Define interface, não implementação.
"""
from abc import ABC, abstractmethod
from typing import Optional, Any
import numpy as np

class BaseEstimator(ABC):
    """Contrato base para todos os estimadores ML."""
    
    @abstractmethod
    def fit(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> 'BaseEstimator':
        """Ajusta o modelo aos dados."""
        pass
    
    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Prediz labels/valores para novos dados."""
        pass
    
    def get_params(self) -> dict:
        """Retorna parâmetros do estimador."""
        return {k: v for k, v in self.__dict__.items() if not k.endswith('_')}
    
    def set_params(self, **params) -> 'BaseEstimator':
        """Define parâmetros do estimador."""
        for key, value in params.items():
            if hasattr(self, key):
                setattr(self, key, value)
        return self

class TransformerMixin(ABC):
    """Mixin para transformers (PCA, etc)."""
    
    @abstractmethod
    def transform(self, X: np.ndarray) -> np.ndarray:
        """Transforma os dados."""
        pass
    
    def fit_transform(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> np.ndarray:
        """Ajusta e transforma."""
        return self.fit(X, y).transform(X)

class ClassifierMixin:
    """Mixin para classificadores."""
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula acurácia."""
        predictions = self.predict(X)
        return np.mean(predictions == y)

class RegressorMixin:
    """Mixin para regressores."""
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula R² score."""
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

class ClusterMixin:
    """Mixin para clusterizadores."""
    
    def fit_predict(self, X: np.ndarray) -> np.ndarray:
        """Ajusta e prediz clusters."""
        self.fit(X)
        return self.labels_ if hasattr(self, 'labels_') else self.predict(X)
