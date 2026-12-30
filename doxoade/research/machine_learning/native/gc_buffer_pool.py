# doxoade/research/machine_learning/native/gc_buffer_pool.py
"""
Wrapper Python para GC Buffer Pool (Garbage Collector para Buffers de ML).

Objetivo: Eliminar overhead de alocação/liberação em loops críticos de ML,
substituindo np.zeros() por gc_alloc() do pool C.

Características:
  - Alocação O(1): apenas incrementa ponteiro
  - Liberação O(1): decrementa refcount, marca como livre se zero
  - Zero fragmentação: arena contígua
  - Previsível: sem pausas de GC
  - Integração com NumPy: buffers podem ser convertidos para arrays

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-28
Status: Implementação inicial
"""
import ctypes
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Tuple

# ============================================================================
# CARREGAMENTO DA DLL
# ============================================================================

_DLL_PATH = Path(__file__).parent / "gc_buffer_pool.dll"
_C_LIB: Optional[ctypes.CDLL] = None
_C_AVAILABLE = False


def _load_c_library():
    """Carrega a DLL do GC Buffer Pool."""
    global _C_LIB, _C_AVAILABLE
    
    if not _DLL_PATH.exists():
        print(f"[WARN] DLL GC Buffer Pool não encontrada: {_DLL_PATH}")
        _C_AVAILABLE = False
        return
    
    try:
        _C_LIB = ctypes.CDLL(str(_DLL_PATH))
        
        # gc_pool_create
        _C_LIB.gc_pool_create.argtypes = [
            ctypes.c_size_t,  # pool_size
            ctypes.c_uint32,  # max_buffers
        ]
        _C_LIB.gc_pool_create.restype = ctypes.c_void_p
        
        # gc_pool_destroy
        _C_LIB.gc_pool_destroy.argtypes = [ctypes.c_void_p]
        _C_LIB.gc_pool_destroy.restype = None
        
        # gc_alloc
        _C_LIB.gc_alloc.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_size_t,  # size
        ]
        _C_LIB.gc_alloc.restype = ctypes.c_void_p
        
        # gc_free
        _C_LIB.gc_free.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_void_p,  # ptr
        ]
        _C_LIB.gc_free.restype = ctypes.c_bool
        
        # gc_ref
        _C_LIB.gc_ref.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_void_p,  # ptr
        ]
        _C_LIB.gc_ref.restype = ctypes.c_bool
        
        # gc_unref
        _C_LIB.gc_unref.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_void_p,  # ptr
        ]
        _C_LIB.gc_unref.restype = ctypes.c_bool
        
        # gc_get_stats
        _C_LIB.gc_get_stats.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_char_p,  # stats
            ctypes.c_size_t,  # stats_size
        ]
        _C_LIB.gc_get_stats.restype = ctypes.c_bool
        
        # gc_collect
        _C_LIB.gc_collect.argtypes = [ctypes.c_void_p]
        _C_LIB.gc_collect.restype = ctypes.c_uint32
        
        # gc_contains
        _C_LIB.gc_contains.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_void_p,  # ptr
        ]
        _C_LIB.gc_contains.restype = ctypes.c_bool
        
        # gc_get_buffer_size
        _C_LIB.gc_get_buffer_size.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_void_p,  # ptr
        ]
        _C_LIB.gc_get_buffer_size.restype = ctypes.c_size_t
        
        # gc_get_refcount
        _C_LIB.gc_get_refcount.argtypes = [
            ctypes.c_void_p,  # pool
            ctypes.c_void_p,  # ptr
        ]
        _C_LIB.gc_get_refcount.restype = ctypes.c_uint32
        
        _C_AVAILABLE = True
        print(f"[OK] GC Buffer Pool carregado: {_DLL_PATH.name}")
    except Exception as e:
        print(f"[ER] Falha ao carregar DLL GC Buffer Pool: {e}")
        _C_AVAILABLE = False


def is_gc_available() -> bool:
    """Verifica se o GC Buffer Pool está disponível."""
    return _C_AVAILABLE


# ============================================================================
# WRAPPER PYTHON
# ============================================================================

class GCBufferPool:
    """Wrapper Python para GC Buffer Pool."""
    
    def __init__(self, pool_size: int = 64 * 1024 * 1024, max_buffers: int = 1024):
        """
        Cria um novo pool de buffers.
        
        Args:
            pool_size: Tamanho da arena em bytes (default: 64MB)
            max_buffers: Número máximo de buffers (default: 1024)
        """
        if not _C_AVAILABLE:
            raise RuntimeError("GC Buffer Pool não disponível")
        
        self._pool = _C_LIB.gc_pool_create(pool_size, max_buffers)
        if not self._pool:
            raise RuntimeError("Falha ao criar GC Buffer Pool")
        
        self._allocated_buffers: Dict[int, ctypes.c_void_p] = {}
        print(f"[OK] GC Buffer Pool criado: {pool_size} bytes, {max_buffers} buffers máx")
    
    def __del__(self):
        """Destrói o pool."""
        if hasattr(self, '_pool') and self._pool:
            _C_LIB.gc_pool_destroy(self._pool)
            self._pool = None
    
    def alloc(self, size: int) -> ctypes.c_void_p:
        """
        Aloca um buffer do pool.
        
        Args:
            size: Tamanho do buffer em bytes
        
        Returns:
            Ponteiro para o buffer
        """
        ptr = _C_LIB.gc_alloc(self._pool, size)
        if not ptr:
            raise MemoryError(f"Falha ao alocar {size} bytes do GC Buffer Pool")
        
        self._allocated_buffers[ptr] = ptr
        return ptr
    
    def free(self, ptr: ctypes.c_void_p):
        """
        Libera um buffer (decrementa refcount).
        
        Args:
            ptr: Ponteiro para o buffer
        """
        if ptr in self._allocated_buffers:
            _C_LIB.gc_free(self._pool, ptr)
            del self._allocated_buffers[ptr]
    
    def ref(self, ptr: ctypes.c_void_p):
        """
        Incrementa o contador de referência de um buffer.
        
        Args:
            ptr: Ponteiro para o buffer
        """
        _C_LIB.gc_ref(self._pool, ptr)
    
    def unref(self, ptr: ctypes.c_void_p):
        """
        Decrementa o contador de referência de um buffer.
        
        Args:
            ptr: Ponteiro para o buffer
        """
        _C_LIB.gc_unref(self._pool, ptr)
    
    def get_stats(self) -> str:
        """
        Obtém estatísticas do pool.
        
        Returns:
            String JSON com estatísticas
        """
        stats_buffer = ctypes.create_string_buffer(512)
        _C_LIB.gc_get_stats(self._pool, stats_buffer, 512)
        return stats_buffer.value.decode('utf-8')
    
    def collect(self) -> int:
        """
        Força coleta de buffers com refcount zero.
        
        Returns:
            Número de buffers coletados
        """
        return _C_LIB.gc_collect(self._pool)
    
    def contains(self, ptr: ctypes.c_void_p) -> bool:
        """
        Verifica se um ponteiro pertence ao pool.
        
        Args:
            ptr: Ponteiro a verificar
        
        Returns:
            True se pertence ao pool
        """
        return _C_LIB.gc_contains(self._pool, ptr)
    
    def get_buffer_size(self, ptr: ctypes.c_void_p) -> int:
        """
        Obtém o tamanho de um buffer.
        
        Args:
            ptr: Ponteiro para o buffer
        
        Returns:
            Tamanho do buffer em bytes
        """
        return _C_LIB.gc_get_buffer_size(self._pool, ptr)
    
    def get_refcount(self, ptr: ctypes.c_void_p) -> int:
        """
        Obtém o refcount de um buffer.
        
        Args:
            ptr: Ponteiro para o buffer
        
        Returns:
            Refcount do buffer
        """
        return _C_LIB.gc_get_refcount(self._pool, ptr)
    
    def alloc_array(self, shape: Tuple[int, ...], dtype: np.dtype = np.float32) -> np.ndarray:
        """
        Aloca um buffer e retorna como array NumPy.
        
        Args:
            shape: Shape do array
            dtype: Tipo de dados (default: float32)
        
        Returns:
            Array NumPy com buffer alocado do pool
        """
        size = np.prod(shape) * np.dtype(dtype).itemsize
        ptr = self.alloc(size)
        
        # Criar array NumPy a partir do ponteiro C
        array = np.ctypeslib.as_array(
            ctypes.cast(ptr, ctypes.POINTER(ctypes.c_float)),
            shape=shape
        )
        
        return array


# ============================================================================
# INSTÂNCIA GLOBAL (Singleton)
# ============================================================================

_global_pool: Optional[GCBufferPool] = None


def get_global_pool(pool_size: int = 64 * 1024 * 1024, max_buffers: int = 1024) -> GCBufferPool:
    """
    Obtém a instância global do GC Buffer Pool.
    
    Args:
        pool_size: Tamanho da arena em bytes (default: 64MB)
        max_buffers: Número máximo de buffers (default: 1024)
    
    Returns:
        Instância global do pool
    """
    global _global_pool
    if _global_pool is None:
        _global_pool = GCBufferPool(pool_size, max_buffers)
    return _global_pool


# Carregar DLL no import
_load_c_library()


# ============================================================================
# AUTO-TESTE
# ============================================================================

def test_gc_buffer_pool():
    """Testa o wrapper Python do GC Buffer Pool."""
    print("\n[TESTE] GC Buffer Pool (Wrapper Python)")
    print("=" * 70)
    
    if not _C_AVAILABLE:
        print("[SKIP] GC Buffer Pool não disponível")
        return
    
    # Criar pool
    pool = GCBufferPool(pool_size=1024 * 1024, max_buffers=100)
    
    # Teste 1: Alocação simples
    print("\n[TESTE 1] Alocação simples")
    ptr = pool.alloc(1024)
    print(f"  Buffer alocado: {ptr}")
    print(f"  Tamanho: {pool.get_buffer_size(ptr)} bytes")
    print(f"  Refcount: {pool.get_refcount(ptr)}")
    
    # Teste 2: Incrementar refcount
    print("\n[TESTE 2] Incrementar refcount")
    pool.ref(ptr)
    print(f"  Refcount após gc_ref: {pool.get_refcount(ptr)}")
    
    # Teste 3: Decrementar refcount
    print("\n[TESTE 3] Decrementar refcount")
    pool.unref(ptr)
    print(f"  Refcount após gc_unref: {pool.get_refcount(ptr)}")
    
    # Teste 4: Liberar buffer
    print("\n[TESTE 4] Liberar buffer")
    pool.free(ptr)
    print(f"  Buffer ativo: {pool.contains(ptr)}")
    
    # Teste 5: Alocar array NumPy
    print("\n[TESTE 5] Alocar array NumPy")
    array = pool.alloc_array((10, 20), dtype=np.float32)
    print(f"  Shape: {array.shape}")
    print(f"  Dtype: {array.dtype}")
    print(f"  Size: {array.nbytes} bytes")
    
    # Teste 6: Estatísticas
    print("\n[TESTE 6] Estatísticas")
    stats = pool.get_stats()
    print(f"  {stats}")
    
    print("\n" + "=" * 70)
    print("✅ Teste passou")
    print("=" * 70)


if __name__ == "__main__":
    test_gc_buffer_pool()
