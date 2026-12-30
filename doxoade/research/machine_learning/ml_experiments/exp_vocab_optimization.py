# doxoade/research/machine_learning/ml_experiments/exp_vocab_optimization.py
"""
Otimização do build_vocab: Índice SQLite + Cache em Disco.

Objetivo: Reduzir tempo de build_vocab de 33.8s para <1s.

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-29
"""
import sys
import time
import pickle
import sqlite3
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE
from doxoade.research.machine_learning.ml_core.data.sequence_generator import CommandSequenceGenerator


def benchmark_build_vocab():
    """Compara build_vocab com e sem otimizações."""
    print("\n" + "=" * 70)
    print("🔬 BENCHMARK: Otimização do build_vocab")
    print("=" * 70)
    
    # =========================================================================
    # 1. Baseline: build_vocab atual (sem índice, sem cache)
    # =========================================================================
    print("\n[1/3] Baseline: build_vocab atual (sem otimizações)")
    print("-" * 70)
    
    gen_baseline = CommandSequenceGenerator(seq_len=3, batch_size=32, min_freq=2)
    
    t0 = time.perf_counter()
    vocab_baseline = gen_baseline.build_vocab()
    t1 = time.perf_counter()
    
    baseline_time = (t1 - t0) * 1000
    print(f"  Tempo: {baseline_time:.1f}ms")
    print(f"  Vocab size: {len(vocab_baseline)}")
    
    # =========================================================================
    # 2. Otimização 1: Adicionar índice em command_name
    # =========================================================================
    print("\n[2/3] Otimização 1: Adicionar índice em command_name")
    print("-" * 70)
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    
    # Verificar se índice já existe
    cursor = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='index' AND name='idx_command_name'
    """)
    index_exists = cursor.fetchone() is not None
    
    if not index_exists:
        print("  Criando índice idx_command_name...")
        t0 = time.perf_counter()
        conn.execute("CREATE INDEX idx_command_name ON command_history(command_name)")
        conn.commit()
        t1 = time.perf_counter()
        print(f"  Índice criado em {(t1-t0)*1000:.1f}ms")
    else:
        print("  Índice já existe")
    
    conn.close()
    
    # Testar build_vocab com índice
    gen_indexed = CommandSequenceGenerator(seq_len=3, batch_size=32, min_freq=2)
    
    t0 = time.perf_counter()
    vocab_indexed = gen_indexed.build_vocab()
    t1 = time.perf_counter()
    
    indexed_time = (t1 - t0) * 1000
    print(f"  Tempo com índice: {indexed_time:.1f}ms")
    print(f"  Vocab size: {len(vocab_indexed)}")
    print(f"  Speedup: {baseline_time/indexed_time:.2f}x")
    
    # =========================================================================
    # 3. Otimização 2: Cache em disco (.pkl)
    # =========================================================================
    print("\n[3/3] Otimização 2: Cache em disco (.pkl)")
    print("-" * 70)
    
    cache_path = GLOBAL_DB_FILE.parent / "vocab_cache.pkl"
    
    # Primeiro acesso: cria cache
    t0 = time.perf_counter()
    if cache_path.exists():
        with open(cache_path, 'rb') as f:
            vocab_cached = pickle.load(f)
        t1 = time.perf_counter()
        cache_time = (t1 - t0) * 1000
        print(f"  Cache HIT: {cache_time:.1f}ms")
    else:
        # Criar cache
        vocab_cached = gen_indexed.vocab
        with open(cache_path, 'wb') as f:
            pickle.dump(vocab_cached, f)
        t1 = time.perf_counter()
        cache_time = (t1 - t0) * 1000
        print(f"  Cache MISS (criado): {cache_time:.1f}ms")
    
    print(f"  Vocab size: {len(vocab_cached)}")
    print(f"  Speedup vs baseline: {baseline_time/cache_time:.2f}x")
    
    # =========================================================================
    # RESUMO
    # =========================================================================
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    print(f"  Baseline (sem otimizações): {baseline_time:.1f}ms")
    print(f"  Com índice SQLite: {indexed_time:.1f}ms ({baseline_time/indexed_time:.2f}x)")
    print(f"  Com cache .pkl: {cache_time:.1f}ms ({baseline_time/cache_time:.2f}x)")
    
    if indexed_time < 1000:
        print("\n  ✅ Otimização bem-sucedida (<1s)")
    else:
        print("\n  ⚠ Ainda acima do target (<1s)")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    benchmark_build_vocab()
