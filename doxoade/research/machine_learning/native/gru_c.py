# doxoade/research/machine_learning/native/gru_c.py
"""
Wrapper Python para GRU Backward em C (via ctypes).
...
"""
import ctypes
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, Optional

# ============================================================================
# ESTRUTURA COMPARTILHADA (definida UMA VEZ no nível do módulo)
# ============================================================================

class GRUDims(ctypes.Structure):
    """Estrutura de dimensões compartilhada entre _load_c_library e gru_cell_backward_c."""
    _fields_ = [
        ("batch_size", ctypes.c_int),
        ("input_size", ctypes.c_int),
        ("hidden_size", ctypes.c_int),
    ]

# ============================================================================
# CARREGAMENTO DA DLL
# ============================================================================

_DLL_PATH = Path(__file__).parent / "gru_backward.dll"
_C_LIB: Optional[ctypes.CDLL] = None
_C_AVAILABLE = False

def _load_c_library():
    """Carrega a DLL do GRU backward em C."""
    global _C_LIB, _C_AVAILABLE
    
    if not _DLL_PATH.exists():
        print(f"[WARN] DLL não encontrada: {_DLL_PATH}")
        print("[INFO] Usando fallback NumPy puro")
        _C_AVAILABLE = False
        return
    
    try:
        _C_LIB = ctypes.CDLL(str(_DLL_PATH))
        
        # ✅ CORREÇÃO: Usar a GRUDims do nível do módulo
        _C_LIB.gru_cell_backward_c.argtypes = [
            ctypes.POINTER(ctypes.c_float),  # grad_h
            ctypes.POINTER(ctypes.c_float),  # x
            ctypes.POINTER(ctypes.c_float),  # h_prev
            ctypes.POINTER(ctypes.c_float),  # z
            ctypes.POINTER(ctypes.c_float),  # r
            ctypes.POINTER(ctypes.c_float),  # h_tilde
            ctypes.POINTER(ctypes.c_float),  # W_z
            ctypes.POINTER(ctypes.c_float),  # W_r
            ctypes.POINTER(ctypes.c_float),  # W_h
            ctypes.POINTER(ctypes.c_float),  # dW_z
            ctypes.POINTER(ctypes.c_float),  # dW_r
            ctypes.POINTER(ctypes.c_float),  # dW_h
            ctypes.POINTER(ctypes.c_float),  # db_z
            ctypes.POINTER(ctypes.c_float),  # db_r
            ctypes.POINTER(ctypes.c_float),  # db_h
            ctypes.POINTER(ctypes.c_float),  # grad_x
            ctypes.POINTER(ctypes.c_float),  # grad_h_prev
            GRUDims,                          # ✅ Usa a classe do módulo
        ]
        _C_LIB.gru_cell_backward_c.restype = None
        
        _C_AVAILABLE = True
        print(f"[OK] DLL carregada: {_DLL_PATH}")
    except Exception as e:
        print(f"[ER] Falha ao carregar DLL: {e}")
        _C_AVAILABLE = False


def is_c_available() -> bool:
    """Verifica se a implementação em C está disponível."""
    return _C_AVAILABLE


def gru_cell_backward_c(
    grad_h: np.ndarray,
    cache: Dict,
    weights: Dict
) -> Tuple[np.ndarray, np.ndarray, Dict]:
    """
    Backward pass do GRUCell usando implementação em C.
    
    Args:
        grad_h: gradiente em relação a h_next [batch, hidden]
        cache: dicionário com valores do forward (x, h_prev, z, r, h_tilde)
        weights: dicionário com pesos (W_z, W_r, W_h)
    
    Returns:
        grad_x: gradiente da entrada [batch, input]
        grad_h_prev: gradiente do estado oculto anterior [batch, hidden]
        grads: dicionário com gradientes dos pesos e biases
    """
    if not _C_AVAILABLE:
        raise RuntimeError("DLL C não disponível")
    
    # Extrair dimensões
    batch_size, hidden_size = grad_h.shape
    input_size = cache['x'].shape[1]
    concat_dim = input_size + hidden_size
    
    # Garantir float32
    grad_h = grad_h.astype(np.float32)
    x = cache['x'].astype(np.float32)
    h_prev = cache['h_prev'].astype(np.float32)
    z = cache['z'].astype(np.float32)
    r = cache['r'].astype(np.float32)
    h_tilde = cache['h_tilde'].astype(np.float32)
    W_z = weights['W_z'].astype(np.float32)
    W_r = weights['W_r'].astype(np.float32)
    W_h = weights['W_h'].astype(np.float32)
    
    # Alocar arrays de saída
    dW_z = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_r = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_h = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    db_z = np.zeros(hidden_size, dtype=np.float32)
    db_r = np.zeros(hidden_size, dtype=np.float32)
    db_h = np.zeros(hidden_size, dtype=np.float32)
    grad_x = np.zeros((batch_size, input_size), dtype=np.float32)
    grad_h_prev = np.zeros((batch_size, hidden_size), dtype=np.float32)
    
    # ❌ REMOVIDO: class GRUDims(ctypes.Structure): ...
    
    # ✅ CORREÇÃO: Usar a GRUDims do nível do módulo
    dims = GRUDims(batch_size, input_size, hidden_size)
    
    # Chamar função C
    _C_LIB.gru_cell_backward_c(
        grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        h_tilde.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        W_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        W_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        W_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        grad_x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        grad_h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dims  # ✅ Agora usa a mesma classe definida no módulo
    )
    
    grads = {
        'dW_z': dW_z, 'dW_r': dW_r, 'dW_h': dW_h,
        'db_z': db_z, 'db_r': db_r, 'db_h': db_h,
    }
    
    return grad_x, grad_h_prev, grads


# Carregar DLL no import
_load_c_library()


# ============================================================================
# AUTO-TESTE INLINE
# ============================================================================

def test_gru_c():
    """Testa a integração Python-C do GRU backward."""
    print("\n[TESTE] GRU Backward em C (via ctypes)")
    print("=" * 70)
    
    if not _C_AVAILABLE:
        print("[SKIP] DLL C não disponível")
        return
    
    # Dimensões de teste
    batch_size = 4
    input_size = 3
    hidden_size = 5
    concat_dim = input_size + hidden_size
    
    # Dados sintéticos
    np.random.seed(42)
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
    
    # Gates (valores entre 0 e 1 para sigmoid, -1 e 1 para tanh)
    z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    
    # Pesos
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
    weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
    
    # Executar backward em C
    grad_x, grad_h_prev, grads = gru_cell_backward_c(grad_h, cache, weights)
    
    # Verificar shapes
    assert grad_x.shape == (batch_size, input_size), f"[ER] grad_x shape: {grad_x.shape}"
    assert grad_h_prev.shape == (batch_size, hidden_size), f"[ER] grad_h_prev shape: {grad_h_prev.shape}"
    assert grads['dW_z'].shape == (concat_dim, hidden_size), f"[ER] dW_z shape: {grads['dW_z'].shape}"
    
    # Verificar que são finitos
    assert np.all(np.isfinite(grad_x)), "[ER] grad_x com NaN/Inf"
    assert np.all(np.isfinite(grad_h_prev)), "[ER] grad_h_prev com NaN/Inf"
    assert np.all(np.isfinite(grads['dW_z'])), "[ER] dW_z com NaN/Inf"
    
    print(f"  grad_x shape: {grad_x.shape}")
    print(f"  grad_h_prev shape: {grad_h_prev.shape}")
    print(f"  dW_z shape: {grads['dW_z'].shape}")
    print(f"  dW_z range: [{grads['dW_z'].min():.4f}, {grads['dW_z'].max():.4f}]")
    print("  ✅ Teste passou")


if __name__ == "__main__":
    test_gru_c()
