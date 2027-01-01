# doxoade/research/machine_learning/ml_core/from_scratch/memory_pool.py
"""
Memory Pool - Reutilizacao de Buffers.

Baseado no profiling, alocacoes constantes de numpy arrays geram overhead.
Este modulo implementa um pool que reutiliza buffers previamente alocados.

Autor: Dionisio (Lab ML)
Data: 2027-01-01
"""
import numpy as np
from typing import Dict, Tuple, Optional
from collections import defaultdict


class MemoryPool:
    """
    Pool de buffers numpy reutilizaveis.
    
    Uso:
        pool = MemoryPool()
        
        # Em vez de: buffer = np.zeros((B, T, C), dtype=np.float32)
        buffer = pool.get('my_buffer', (B, T, C), np.float32)
        
        # O buffer e reutilizado nas proximas chamadas (mesmo shape/dtype)
    """
    
    def __init__(self, verbose: bool = False):
        self.buffers: Dict[Tuple, np.ndarray] = {}
        self.stats = defaultdict(int)
        self.verbose = verbose
    
    def get(self, name: str, shape: Tuple, dtype: np.dtype = np.float32) -> np.ndarray:
        """
        Retorna um buffer reutilizavel.
        
        Se o buffer ja existe com mesmo shape/dtype, retorna o existente.
        Caso contrario, aloca um novo.
        """
        key = (name, shape, np.dtype(dtype))
        
        if key in self.buffers:
            self.stats['hits'] += 1
            buffer = self.buffers[key]
            # Resetar para zeros (seguranca)
            buffer.fill(0)
            return buffer
        else:
            self.stats['misses'] += 1
            buffer = np.zeros(shape, dtype=dtype)
            self.buffers[key] = buffer
            if self.verbose:
                size_mb = buffer.nbytes / (1024 * 1024)
                print(f"[MemoryPool] Novo buffer: {name} {shape} {dtype} ({size_mb:.2f} MB)")
            return buffer
    
    def get_like(self, name: str, template: np.ndarray) -> np.ndarray:
        """Retorna buffer com mesmo shape/dtype do template."""
        return self.get(name, template.shape, template.dtype)
    
    def clear(self):
        """Libera todos os buffers."""
        n_buffers = len(self.buffers)
        total_mb = sum(b.nbytes for b in self.buffers.values()) / (1024 * 1024)
        self.buffers.clear()
        self.stats.clear()
        if self.verbose:
            print(f"[MemoryPool] Liberados {n_buffers} buffers ({total_mb:.2f} MB)")
    
    def get_stats(self) -> Dict:
        """Retorna estatisticas de uso."""
        total_mb = sum(b.nbytes for b in self.buffers.values()) / (1024 * 1024)
        return {
            'n_buffers': len(self.buffers),
            'total_mb': total_mb,
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'hit_rate': self.stats['hits'] / max(1, self.stats['hits'] + self.stats['misses']),
        }


# Pool global (singleton)
_GLOBAL_POOL = None


def get_global_pool() -> MemoryPool:
    """Retorna o pool global (cria se nao existir)."""
    global _GLOBAL_POOL
    if _GLOBAL_POOL is None:
        _GLOBAL_POOL = MemoryPool(verbose=False)
    return _GLOBAL_POOL


def reset_global_pool():
    """Reseta o pool global."""
    global _GLOBAL_POOL
    if _GLOBAL_POOL is not None:
        _GLOBAL_POOL.clear()
    _GLOBAL_POOL = None


# ============================================================================
# TESTE
# ============================================================================

def test_memory_pool():
    """Testa o MemoryPool."""
    print("\n" + "=" * 80)
    print("TESTE: Memory Pool")
    print("=" * 80)
    
    pool = MemoryPool(verbose=True)
    
    # 1. Teste basico: reutilizacao
    print("\n[1] Reutilizacao de buffers:")
    b1 = pool.get('attention_scores', (4, 8, 64, 64), np.float32)
    print(f"  Buffer 1: {b1.shape}, {b1.dtype}, {b1.nbytes / 1024:.1f} KB")
    
    b2 = pool.get('attention_scores', (4, 8, 64, 64), np.float32)
    print(f"  Buffer 2: {b2.shape}, {b2.dtype}, {b2.nbytes / 1024:.1f} KB")
    print(f"  Mesmo objeto? {b1 is b2}")
    
    # 2. Teste: shapes diferentes criam buffers diferentes
    print("\n[2] Shapes diferentes:")
    b3 = pool.get('attention_scores', (4, 8, 32, 32), np.float32)
    print(f"  Buffer 3: {b3.shape} (diferente de b1)")
    print(f"  Mesmo objeto que b1? {b1 is b3}")
    
    # 3. Teste: dtypes diferentes
    print("\n[3] Dtypes diferentes:")
    b4 = pool.get('mask', (4, 8, 64, 64), np.bool_)
    print(f"  Buffer 4: {b4.dtype} (diferente de b1)")
    
    # 4. Teste: get_like
    print("\n[4] get_like:")
    template = np.random.randn(2, 4, 8).astype(np.float64)
    b5 = pool.get_like('template_copy', template)
    print(f"  Template: {template.shape}, {template.dtype}")
    print(f"  Buffer: {b5.shape}, {b5.dtype}")
    
    # 5. Estatisticas
    print("\n[5] Estatisticas:")
    stats = pool.get_stats()
    for k, v in stats.items():
        print(f"  {k}: {v}")
    
    # 6. Benchmark: pool vs alocao direta
    print("\n[6] Benchmark: Pool vs Alocacao Direta:")
    import time
    
    shape = (4, 8, 64, 64)
    n_iters = 1000
    
    # Com pool
    pool_bench = MemoryPool()
    t0 = time.perf_counter()
    for _ in range(n_iters):
        b = pool_bench.get('bench', shape, np.float32)
    t1 = time.perf_counter()
    pool_time = (t1 - t0) * 1000
    
    # Sem pool
    t0 = time.perf_counter()
    for _ in range(n_iters):
        b = np.zeros(shape, dtype=np.float32)
    t1 = time.perf_counter()
    direct_time = (t1 - t0) * 1000
    
    print(f"  Pool: {pool_time:.2f} ms ({n_iters} iteracoes)")
    print(f"  Direto: {direct_time:.2f} ms ({n_iters} iteracoes)")
    print(f"  Speedup: {direct_time / pool_time:.2f}x")
    
    print("\n" + "=" * 80)
    print("[x] Memory Pool funcionando!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_memory_pool()
