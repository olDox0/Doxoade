# softmax_wrapper.py
# Wrapper Python otimizado para a biblioteca C do softmax
# Usa Memory Pool para evitar alocações repetidas
import ctypes
import numpy as np
from pathlib import Path
from typing import Optional

# Importar Memory Pool
from doxoade.research.machine_learning.ml_core.from_scratch.memory_pool import get_global_pool

# Carregar biblioteca C
_lib_path = Path(__file__).parent / ("softmax.dll" if __import__('sys').platform == "win32" else "libsoftmax.so")

if _lib_path.exists():
    _lib = ctypes.CDLL(str(_lib_path))
    
    # Definir tipos das funções
    _lib.softmax_causal_forward.argtypes = [
        ctypes.POINTER(ctypes.c_float),  # scores
        ctypes.POINTER(ctypes.c_float),  # mask
        ctypes.POINTER(ctypes.c_float),  # output
        ctypes.c_int,  # B
        ctypes.c_int,  # n_head
        ctypes.c_int,  # T
    ]
    _lib.softmax_causal_forward.restype = None
    
    _lib.softmax_causal_backward.argtypes = [
        ctypes.POINTER(ctypes.c_float),  # grad_output
        ctypes.POINTER(ctypes.c_float),  # output
        ctypes.POINTER(ctypes.c_float),  # grad_scores
        ctypes.c_int,  # B
        ctypes.c_int,  # n_head
        ctypes.c_int,  # T
    ]
    _lib.softmax_causal_backward.restype = None
    
    HAS_C_SOFTMAX = True
else:
    HAS_C_SOFTMAX = False
    print(f"[AVISO] Biblioteca C não encontrada em {_lib_path}")
    print("Usando implementação NumPy (mais lenta)")


# ============================================================================
# IMPLEMENTAÇÕES NUMPY (fallback)
# ============================================================================

def softmax_causal_forward_numpy(scores: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Softmax causal forward em NumPy (fallback)."""
    scores_masked = np.where(mask == 0, -1e9, scores)
    scores_max = np.max(scores_masked, axis=-1, keepdims=True)
    exp_scores = np.exp(scores_masked - scores_max)
    output = exp_scores / np.sum(exp_scores, axis=-1, keepdims=True)
    return output


def softmax_causal_backward_numpy(grad_output: np.ndarray, output: np.ndarray) -> np.ndarray:
    """Softmax causal backward em NumPy (fallback)."""
    sum_grad_out = np.sum(grad_output * output, axis=-1, keepdims=True)
    grad_scores = output * (grad_output - sum_grad_out)
    return grad_scores


# ============================================================================
# IMPLEMENTAÇÕES C OTIMIZADAS (com Memory Pool)
# ============================================================================

def softmax_causal_forward_c(scores: np.ndarray, mask: np.ndarray, 
                              output: Optional[np.ndarray] = None) -> np.ndarray:
    """
    Softmax causal forward em C com Memory Pool.
    
    Args:
        scores: (B, n_head, T, T) - scores da atenção
        mask: (1, 1, T, T) ou (B, n_head, T, T) - máscara causal
        output: buffer de saída opcional (reutiliza se fornecido)
    
    Returns:
        output: (B, n_head, T, T) - probabilidades
    """
    if not HAS_C_SOFTMAX:
        raise RuntimeError("Biblioteca C não disponível")
    
    B, n_head, T, _ = scores.shape
    
    # Usar pool para output se não fornecido
    pool = get_global_pool()
    if output is None:
        output = pool.get('softmax_output', scores.shape, np.float32)
    
    # Garantir contiguidade (sem cópia se já contíguo)
    if not scores.flags.c_contiguous:
        scores = np.ascontiguousarray(scores, dtype=np.float32)
    if not mask.flags.c_contiguous:
        mask = np.ascontiguousarray(mask, dtype=np.float32)
    
    # Chamar função C
    _lib.softmax_causal_forward(
        scores.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        mask.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        output.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        B, n_head, T
    )
    
    return output


def softmax_causal_backward_c(grad_output: np.ndarray, output: np.ndarray,
                                grad_scores: Optional[np.ndarray] = None) -> np.ndarray:
    """
    Softmax causal backward em C com Memory Pool.
    
    Args:
        grad_output: (B, n_head, T, T) - gradiente do output
        output: (B, n_head, T, T) - output do forward
        grad_scores: buffer de saída opcional
    
    Returns:
        grad_scores: (B, n_head, T, T) - gradiente dos scores
    """
    if not HAS_C_SOFTMAX:
        raise RuntimeError("Biblioteca C não disponível")
    
    B, n_head, T, _ = output.shape
    
    # Usar pool para grad_scores se não fornecido
    pool = get_global_pool()
    if grad_scores is None:
        grad_scores = pool.get('softmax_grad_scores', output.shape, np.float32)
    
    # Garantir contiguidade
    if not grad_output.flags.c_contiguous:
        grad_output = np.ascontiguousarray(grad_output, dtype=np.float32)
    if not output.flags.c_contiguous:
        output = np.ascontiguousarray(output, dtype=np.float32)
    
    # Chamar função C
    _lib.softmax_causal_backward(
        grad_output.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        output.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        grad_scores.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        B, n_head, T
    )
    
    return grad_scores


# ============================================================================
# CACHE DE MÁSCARA
# ============================================================================

_mask_cache = {}

def get_causal_mask(T: int, dtype=np.float32) -> np.ndarray:
    """Retorna máscara causal cacheada para tamanho T."""
    if T not in _mask_cache:
        mask = np.tril(np.ones((T, T), dtype=dtype)).reshape(1, 1, T, T)
        _mask_cache[T] = mask
    return _mask_cache[T]


# ============================================================================
# FUNÇÕES PÚBLICAS (usam C se disponível, senão NumPy)
# ============================================================================

def softmax_causal_forward(scores: np.ndarray, mask: np.ndarray,
                            output: Optional[np.ndarray] = None) -> np.ndarray:
    """Softmax causal forward (C se disponível, senão NumPy)."""
    if HAS_C_SOFTMAX:
        return softmax_causal_forward_c(scores, mask, output)
    else:
        return softmax_causal_forward_numpy(scores, mask)


def softmax_causal_backward(grad_output: np.ndarray, output: np.ndarray,
                              grad_scores: Optional[np.ndarray] = None) -> np.ndarray:
    """Softmax causal backward (C se disponível, senão NumPy)."""
    if HAS_C_SOFTMAX:
        return softmax_causal_backward_c(grad_output, output, grad_scores)
    else:
        return softmax_causal_backward_numpy(grad_output, output)
