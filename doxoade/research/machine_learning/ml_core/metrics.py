# doxoade/research/machine_learning/ml_core/metrics.py
"""
Métricas Padronizadas para Avaliação de Modelos ML.
Objetivo: Funções reutilizáveis para classificação, regressão e clustering.
Separação de Concerns: Apenas cálculo de métricas, sem lógica de modelo.
"""
import numpy as np
from typing import Union

def accuracy_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Acurácia para classificação."""
    return np.mean(y_true == y_pred)

def mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Erro quadrático médio para regressão."""
    return np.mean((y_true - y_pred) ** 2)

def root_mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Raiz do erro quadrático médio."""
    return np.sqrt(mean_squared_error(y_true, y_pred))

def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Erro absoluto médio."""
    return np.mean(np.abs(y_true - y_pred))

def r2_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """R² score (coeficiente de determinação)."""
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

def inertia(X: np.ndarray, labels: np.ndarray, centroids: np.ndarray) -> float:
    """Inertia (WCSS) para clustering."""
    total = 0.0
    for i in range(len(centroids)):
        points = X[labels == i]
        if len(points) > 0:
            total += np.sum((points - centroids[i]) ** 2)
    return total

def silhouette_score(X: np.ndarray, labels: np.ndarray) -> float:
    """Silhouette score (simplificado) para clustering."""
    from scipy.spatial.distance import cdist
    
    n_samples = X.shape[0]
    unique_labels = np.unique(labels)
    
    if len(unique_labels) < 2:
        return 0.0
    
    silhouette_vals = np.zeros(n_samples)
    
    for i in range(n_samples):
        # Distância intra-cluster (a)
        same_cluster = X[labels == labels[i]]
        a = np.mean(np.linalg.norm(same_cluster - X[i], axis=1)) if len(same_cluster) > 1 else 0
        
        # Distância inter-cluster (b)
        b = np.inf
        for label in unique_labels:
            if label != labels[i]:
                other_cluster = X[labels == label]
                dist = np.mean(np.linalg.norm(other_cluster - X[i], axis=1))
                b = min(b, dist)
        
        # Silhouette
        silhouette_vals[i] = (b - a) / max(a, b) if max(a, b) > 0 else 0
    
    return np.mean(silhouette_vals)

def confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray) -> np.ndarray:
    """Matriz de confusão para classificação binária."""
    classes = np.unique(np.concatenate([y_true, y_pred]))
    n_classes = len(classes)
    matrix = np.zeros((n_classes, n_classes), dtype=int)
    
    for true, pred in zip(y_true, y_pred):
        i = np.where(classes == true)[0][0]
        j = np.where(classes == pred)[0][0]
        matrix[i, j] += 1
    
    return matrix
