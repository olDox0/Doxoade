# doxoade/research/machine_learning/native/gru_c_optimized.py
"""
Wrapper Python para GRU Backward OTIMIZADO em C.

Sistema de Troca Adaptativa (Prioridade 2):
  - Pequeno (< 50KB por buffer): NumPy direto (zero overhead)
  - Médio/Grande (>= 50KB): GC Buffer Pool (reutilização de memória)
  - Liberação explícita após backward (evita memory leak)

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-29
Status: v3.2 - Liberação explícita de buffers
"""
import ctypes
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, Optional, List

# ============================================================================
# CARREGAMENTO DO GC BUFFER POOL
# ============================================================================

try:
    from doxoade.research.machine_learning.native.gc_buffer_pool import (
        is_gc_available, GCBufferPool
    )
    USE_GC = is_gc_available()
    if USE_GC:
        _gc_pool = GCBufferPool(pool_size=64 * 1024 * 1024, max_buffers=1024)
        print("[OK] GC Buffer Pool ativado para GRU backward")
    else:
        _gc_pool = None
except ImportError:
    USE_GC = False
    _gc_pool = None

# ============================================================================
# THRESHOLD ADAPTATIVO
# ============================================================================

_GC_THRESHOLD_BYTES = 50 * 1024  # 50KB

_gc_usage_stats = {
    'numpy_allocs': 0,
    'gc_allocs': 0,
    'numpy_bytes': 0,
    'gc_bytes': 0,
    'gc_frees': 0,
}


def get_gc_stats() -> Dict:
    """Retorna estatísticas de uso do sistema adaptativo."""
    return _gc_usage_stats.copy()


# ============================================================================
# CARREGAMENTO DA DLL OTIMIZADA
# ============================================================================

_DLL_PATH = Path(__file__).parent / "gru_backward_optimized.dll"
_C_LIB: Optional[ctypes.CDLL] = None
_C_AVAILABLE = False


class GRUDims(ctypes.Structure):
    _fields_ = [
        ("batch_size", ctypes.c_int),
        ("input_size", ctypes.c_int),
        ("hidden_size", ctypes.c_int),
    ]


class GRUWorkspace(ctypes.Structure):
    _fields_ = [
        ("grad_z", ctypes.POINTER(ctypes.c_float)),
        ("grad_h_tilde", ctypes.POINTER(ctypes.c_float)),
        ("grad_r", ctypes.POINTER(ctypes.c_float)),
        ("grad_concat", ctypes.POINTER(ctypes.c_float)),
        ("grad_concat_h", ctypes.POINTER(ctypes.c_float)),
        ("concat_h", ctypes.POINTER(ctypes.c_float)),
        ("concat", ctypes.POINTER(ctypes.c_float)),
        ("is_initialized", ctypes.c_int),
        ("max_b", ctypes.c_size_t),
        ("max_h", ctypes.c_size_t),
        ("max_concat", ctypes.c_size_t),
    ]


class GRUCache:
    def __init__(self):
        self._workspaces: Dict[Tuple[int, int, int], GRUWorkspace] = {}
    
    def get_workspace(self, batch_size: int, hidden_size: int, concat_dim: int) -> GRUWorkspace:
        key = (batch_size, hidden_size, concat_dim)
        if key not in self._workspaces:
            ws = GRUWorkspace()
            _C_LIB.gru_init_workspace(ctypes.byref(ws), batch_size, hidden_size, concat_dim)
            self._workspaces[key] = ws
        return self._workspaces[key]
    
    def free_all(self):
        for ws in self._workspaces.values():
            if ws.is_initialized:
                _C_LIB.gru_free_workspace(ctypes.byref(ws))
        self._workspaces.clear()


_workspace_cache = GRUCache()


def _load_c_library():
    global _C_LIB, _C_AVAILABLE
    
    if not _DLL_PATH.exists():
        _C_AVAILABLE = False
        return
    
    try:
        _C_LIB = ctypes.CDLL(str(_DLL_PATH))
        
        _C_LIB.gru_init_workspace.argtypes = [
            ctypes.POINTER(GRUWorkspace), ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ]
        _C_LIB.gru_init_workspace.restype = None
        
        _C_LIB.gru_free_workspace.argtypes = [ctypes.POINTER(GRUWorkspace)]
        _C_LIB.gru_free_workspace.restype = None
        
        _C_LIB.gru_cell_backward_optimized.argtypes = [
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), GRUDims, ctypes.POINTER(GRUWorkspace),
        ]
        _C_LIB.gru_cell_backward_optimized.restype = None
        
        _C_AVAILABLE = True
        print(f"[OK] Backend C OTIMIZADO carregado: {_DLL_PATH.name}")
        print(f"     (Memory Arena + Loop Reordering + Sistema Adaptativo)")
        print(f"     Threshold GC: {_GC_THRESHOLD_BYTES // 1024}KB")
    except Exception as e:
        print(f"[ER] Falha ao carregar DLL: {e}")
        _C_AVAILABLE = False


def is_c_optimized_available() -> bool:
    return _C_AVAILABLE


def ensure_contiguous(arr: np.ndarray) -> np.ndarray:
    if arr.flags['C_CONTIGUOUS'] and arr.dtype == np.float32:
        return arr
    return np.ascontiguousarray(arr, dtype=np.float32)


class _GCBufferTracker:
    """Rastreia buffers alocados do GC para liberação explícita."""
    
    def __init__(self):
        self._buffers: List[Tuple[ctypes.c_void_p, int]] = []  # (ptr, size_bytes)
    
    def alloc(self, size_bytes: int, shape: Tuple[int, ...]) -> np.ndarray:
        """Aloca buffer do GC e rastreia para liberação."""
        if not USE_GC or _gc_pool is None:
            _gc_usage_stats['numpy_allocs'] += 1
            _gc_usage_stats['numpy_bytes'] += size_bytes
            return np.zeros(shape, dtype=np.float32)
        
        ptr = _gc_pool.alloc(size_bytes)
        array = np.ctypeslib.as_array(
            ctypes.cast(ptr, ctypes.POINTER(ctypes.c_float)),
            shape=shape
        )
        array.fill(0)
        
        # Rastrear para liberação
        self._buffers.append((ptr, size_bytes))
        
        _gc_usage_stats['gc_allocs'] += 1
        _gc_usage_stats['gc_bytes'] += size_bytes
        
        return array
    
    def free_all(self):
        """Libera todos os buffers rastreados."""
        if not USE_GC or _gc_pool is None:
            return
        
        for ptr, size_bytes in self._buffers:
            _gc_pool.free(ptr)
            _gc_usage_stats['gc_frees'] += 1
        
        self._buffers.clear()


def _alloc_buffer_adaptive(
    size_bytes: int, 
    shape: Tuple[int, ...],
    tracker: Optional[_GCBufferTracker] = None
) -> np.ndarray:
    """
    Sistema de Troca Adaptativa com rastreamento para liberação.
    """
    use_gc = (
        USE_GC and 
        _gc_pool is not None and 
        size_bytes >= _GC_THRESHOLD_BYTES and
        tracker is not None
    )
    
    if use_gc:
        return tracker.alloc(size_bytes, shape)
    else:
        _gc_usage_stats['numpy_allocs'] += 1
        _gc_usage_stats['numpy_bytes'] += size_bytes
        return np.zeros(shape, dtype=np.float32)


def gru_cell_backward_optimized(
    grad_h: np.ndarray,
    cache: Dict,
    weights: Dict
) -> Tuple[np.ndarray, np.ndarray, Dict]:
    """
    Backward pass do GRUCell com sistema adaptativo e liberação explícita.
    """
    if not _C_AVAILABLE:
        raise RuntimeError("DLL otimizada C não disponível")
    
    batch_size, hidden_size = grad_h.shape
    input_size = cache['x'].shape[1]
    concat_dim = input_size + hidden_size
    
    grad_h = ensure_contiguous(grad_h)
    x = ensure_contiguous(cache['x'])
    h_prev = ensure_contiguous(cache['h_prev'])
    z = ensure_contiguous(cache['z'])
    r = ensure_contiguous(cache['r'])
    h_tilde = ensure_contiguous(cache['h_tilde'])
    W_z = ensure_contiguous(weights['W_z'])
    W_r = ensure_contiguous(weights['W_r'])
    W_h = ensure_contiguous(weights['W_h'])
    
    # Criar tracker para liberação explícita
    tracker = _GCBufferTracker()
    
    try:
        # Alocação adaptativa com rastreamento
        float_size = np.dtype(np.float32).itemsize
        
        dW_z = _alloc_buffer_adaptive(concat_dim * hidden_size * float_size, (concat_dim, hidden_size), tracker)
        dW_r = _alloc_buffer_adaptive(concat_dim * hidden_size * float_size, (concat_dim, hidden_size), tracker)
        dW_h = _alloc_buffer_adaptive(concat_dim * hidden_size * float_size, (concat_dim, hidden_size), tracker)
        db_z = _alloc_buffer_adaptive(hidden_size * float_size, (hidden_size,), tracker)
        db_r = _alloc_buffer_adaptive(hidden_size * float_size, (hidden_size,), tracker)
        db_h = _alloc_buffer_adaptive(hidden_size * float_size, (hidden_size,), tracker)
        grad_x = _alloc_buffer_adaptive(batch_size * input_size * float_size, (batch_size, input_size), tracker)
        grad_h_prev = _alloc_buffer_adaptive(batch_size * hidden_size * float_size, (batch_size, hidden_size), tracker)
        
        ws = _workspace_cache.get_workspace(batch_size, hidden_size, concat_dim)
        dims = GRUDims(batch_size, input_size, hidden_size)
        
        _C_LIB.gru_cell_backward_optimized(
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
            dims,
            ctypes.byref(ws)
        )
        
        grads = {
            'dW_z': dW_z, 'dW_r': dW_r, 'dW_h': dW_h,
            'db_z': db_z, 'db_r': db_r, 'db_h': db_h,
        }
        
        return grad_x, grad_h_prev, grads
    
    finally:
        # LIBERAÇÃO EXPLÍCITA: evita memory leak
        tracker.free_all()


_load_c_library()


# ============================================================================
# AUTO-TESTE
# ============================================================================

def test_gru_c_optimized():
    print("\n[TESTE] GRU Backward com Sistema Adaptativo + Liberação Explícita")
    print("=" * 70)
    
    if not _C_AVAILABLE:
        print("[SKIP] DLL não disponível")
        return
    
    test_configs = [
        (4, 16, 32),
        (8, 32, 64),
        (32, 128, 256),
    ]
    
    for batch_size, input_size, hidden_size in test_configs:
        concat_dim = input_size + hidden_size
        
        np.random.seed(42)
        grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
        x = np.random.randn(batch_size, input_size).astype(np.float32)
        h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
        z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
        r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
        h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
        
        W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
        W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
        W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
        
        cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
        weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
        
        _gc_usage_stats['numpy_allocs'] = 0
        _gc_usage_stats['gc_allocs'] = 0
        _gc_usage_stats['gc_frees'] = 0
        
        grad_x, grad_h_prev, grads = gru_cell_backward_optimized(grad_h, cache, weights)
        
        assert np.all(np.isfinite(grad_x)), "[ER] grad_x com NaN/Inf"
        assert np.all(np.isfinite(grads['dW_z'])), "[ER] dW_z com NaN/Inf"
        
        buffer_size = concat_dim * hidden_size * 4
        
        print(f"\n  Config: batch={batch_size}, input={input_size}, hidden={hidden_size}")
        print(f"  Buffer típico: {buffer_size // 1024}KB")
        print(f"  Estratégia: {'GC' if buffer_size >= _GC_THRESHOLD_BYTES else 'NumPy'}")
        print(f"  Stats: NumPy={_gc_usage_stats['numpy_allocs']}, GC={_gc_usage_stats['gc_allocs']}, Frees={_gc_usage_stats['gc_frees']}")
        
        # Verificar que buffers foram liberados
        if _gc_usage_stats['gc_allocs'] > 0:
            assert _gc_usage_stats['gc_frees'] == _gc_usage_stats['gc_allocs'], \
                f"[ER] Buffers não liberados: allocs={_gc_usage_stats['gc_allocs']}, frees={_gc_usage_stats['gc_frees']}"
    
    print("\n" + "=" * 70)
    print("✅ Sistema adaptativo + liberação explícita funcionando")
    print("=" * 70)
    
    _workspace_cache.free_all()


if __name__ == "__main__":
    test_gru_c_optimized()
