# doxoade/research/machine_learning/ml_experiments/exp_kv_cache_scaling.py
"""
Benchmark de KV Cache em Escalas Maiores.
Objetivo: Medir o custo real do np.concatenate quando o cache cresce
para centenas ou milhares de tokens.

Métricas:
  - Tempo de np.concatenate vs tamanho do cache
  - Ponto de virada onde concatenate domina
  - Comparação com Buffer Pool pré-alocado
"""
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


def benchmark_concatenate_scaling():
    """
    Mede o custo de np.concatenate em escalas maiores.
    """
    print("\n" + "=" * 70)
    print("📊 BENCHMARK: np.concatenate em Escalas Maiores")
    print("=" * 70)
    
    batch_size = 1
    d_model = 64
    
    # Escalar até 1024 tokens
    seq_lens = [1, 4, 16, 64, 256, 512, 1024]
    results = []
    
    for target_len in seq_lens:
        # Criar K e V atuais (1 token novo)
        K_new = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        V_new = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        
        # Criar cache existente (target_len - 1 tokens)
        if target_len > 1:
            K_cache = np.random.randn(batch_size, target_len - 1, d_model).astype(np.float32)
            V_cache = np.random.randn(batch_size, target_len - 1, d_model).astype(np.float32)
        else:
            K_cache = None
            V_cache = None
        
        # Medir tempo do concatenate
        n_iterations = 100
        t0 = time.perf_counter()
        for _ in range(n_iterations):
            if K_cache is not None:
                _ = np.concatenate([K_cache, K_new], axis=1)
                _ = np.concatenate([V_cache, V_new], axis=1)
            else:
                _ = K_new.copy()
                _ = V_new.copy()
        t1 = time.perf_counter()
        
        concat_time_ms = (t1 - t0) * 1000 / n_iterations
        cache_size_mb = (target_len * d_model * 4 * 2) / (1024 * 1024)  # K + V, float32
        
        results.append({
            'seq_len': target_len,
            'concat_time_ms': concat_time_ms,
            'cache_size_mb': cache_size_mb,
        })
        
        print(f"  seq_len={target_len:4d}: {concat_time_ms:.4f}ms (cache={cache_size_mb:.3f}MB)")
    
    # Análise de crescimento
    print("\n  [ANÁLISE DE CRESCIMENTO]")
    baseline = results[0]['concat_time_ms']
    for r in results:
        growth = r['concat_time_ms'] / baseline
        print(f"    seq_len={r['seq_len']:4d}: {growth:.2f}x mais lento")
    
    return results


def benchmark_preallocated_buffer():
    """
    Compara np.concatenate vs Buffer Pool pré-alocado.
    """
    print("\n" + "=" * 70)
    print("📊 BENCHMARK: np.concatenate vs Buffer Pool Pré-alocado")
    print("=" * 70)
    
    batch_size = 1
    d_model = 64
    max_seq_len = 1024
    
    # Método 1: np.concatenate (atual)
    print("\n  [Método 1: np.concatenate]")
    K_cache = np.random.randn(batch_size, 512, d_model).astype(np.float32)
    K_new = np.random.randn(batch_size, 1, d_model).astype(np.float32)
    
    n_iterations = 100
    t0 = time.perf_counter()
    for _ in range(n_iterations):
        _ = np.concatenate([K_cache, K_new], axis=1)
    t1 = time.perf_counter()
    concat_time = (t1 - t0) * 1000 / n_iterations
    print(f"    Tempo: {concat_time:.4f}ms")
    
    # Método 2: Buffer Pool pré-alocado
    print("\n  [Método 2: Buffer Pool Pré-alocado]")
    
    class KVCachePool:
        def __init__(self, max_seq_len, d_model):
            self.max_seq_len = max_seq_len
            self.d_model = d_model
            
            # Pré-alocar buffers máximos
            self.K_buffer = np.zeros((batch_size, max_seq_len, d_model), dtype=np.float32)
            self.V_buffer = np.zeros((batch_size, max_seq_len, d_model), dtype=np.float32)
            self.current_len = 0
        
        def append(self, K_new, V_new):
            """Adiciona novo token ao cache (zero-copy)."""
            self.K_buffer[:, self.current_len:self.current_len+1, :] = K_new
            self.V_buffer[:, self.current_len:self.current_len+1, :] = V_new
            self.current_len += 1
            
            # Retornar view (zero-copy)
            return (
                self.K_buffer[:, :self.current_len, :],
                self.V_buffer[:, :self.current_len, :]
            )
    
    pool = KVCachePool(max_seq_len, d_model)
    
    # Preencher cache até 512 tokens
    for i in range(512):
        K_token = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        V_token = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        pool.append(K_token, V_token)
    
    # Medir tempo de append
    t0 = time.perf_counter()
    for _ in range(n_iterations):
        K_token = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        V_token = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        _ = pool.append(K_token, V_token)
    t1 = time.perf_counter()
    pool_time = (t1 - t0) * 1000 / n_iterations
    print(f"    Tempo: {pool_time:.4f}ms")
    
    # Comparação
    speedup = concat_time / pool_time
    print(f"\n  [COMPARAÇÃO]")
    print(f"    np.concatenate: {concat_time:.4f}ms")
    print(f"    Buffer Pool: {pool_time:.4f}ms")
    print(f"    Speedup: {speedup:.2f}x")
    
    if speedup > 2.0:
        print(f"    ⚠ Buffer Pool é SIGNIFICATIVAMENTE mais rápido")
        print(f"       → Implementar no Micro-Transformer")
    else:
        print(f"    ✓ Diferença marginal, pode esperar")
    
    return {
        'concatenate_ms': concat_time,
        'buffer_pool_ms': pool_time,
        'speedup': speedup,
    }


def main():
    """Executa benchmarks de KV Cache."""
    print("\n" + "=" * 70)
    print("🔬 BENCHMARK: KV Cache em Escalas Maiores")
    print("=" * 70)
    
    # Benchmark 1: Escalar até 1024 tokens
    concat_results = benchmark_concatenate_scaling()
    
    # Benchmark 2: Comparar com Buffer Pool
    pool_comparison = benchmark_preallocated_buffer()
    
    # Resumo
    print("\n" + "=" * 70)
    print("[RESUMO E PRÓXIMOS PASSOS]")
    print("=" * 70)
    
    # Encontrar ponto de virada
    baseline = concat_results[0]['concat_time_ms']
    for r in concat_results:
        growth = r['concat_time_ms'] / baseline
        if growth > 10.0:
            print(f"\n  ⚠ PONTO DE VIRADA: seq_len={r['seq_len']}")
            print(f"     np.concatenate é {growth:.1f}x mais lento que baseline")
            break
    
    if pool_comparison['speedup'] > 2.0:
        print(f"\n  ✅ AÇÃO RECOMENDADA: Implementar Buffer Pool para KV Cache")
        print(f"     Ganho esperado: {pool_comparison['speedup']:.2f}x mais rápido")
    else:
        print(f"\n  ✓ OK: Buffer Pool não é crítico agora")
        print(f"     Ganho marginal: {pool_comparison['speedup']:.2f}x")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
