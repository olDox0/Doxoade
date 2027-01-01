# doxoade/research/machine_learning/ml_experiments/exp_micro_transformer_benchmark.py
"""
Benchmark Progressivo do Micro-Transformer.
Objetivo: Medir performance em diferentes escalas para identificar gargalos
antes de otimizar.

Estratégia: Escalar aos poucos
  - seq_len: 16 → 32 → 64 → 128
  - d_model: 32 → 64 → 128
  - n_layers: 1 → 2 → 4

Métricas:
  - Tempo por forward pass (ms)
  - RAM utilizada (MB)
  - Tamanho do KV Cache (MB)
  - Throughput (tokens/s)

Autor: Dionísio (Lab ML)
Data: 2026-12-29
"""
import sys
import time
import numpy as np
from pathlib import Path
from typing import Dict, List

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

try:
    import psutil
    def get_ram_mb():
        return psutil.Process().memory_info().rss / 1024 / 1024
except ImportError:
    def get_ram_mb():
        return 0.0

from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import MicroTransformer


def estimate_kv_cache_size(batch_size: int, seq_len: int, d_model: int, n_layers: int) -> float:
    """
    Estima o tamanho do KV Cache em MB.
    
    KV Cache por camada:
      - K: (batch_size, seq_len, d_model) * 4 bytes
      - V: (batch_size, seq_len, d_model) * 4 bytes
    Total por camada: 2 * batch_size * seq_len * d_model * 4 bytes
    Total geral: n_layers * (acima)
    """
    bytes_per_layer = 2 * batch_size * seq_len * d_model * 4  # K + V, float32
    total_bytes = n_layers * bytes_per_layer
    return total_bytes / (1024 * 1024)  # MB


def benchmark_single_config(
    batch_size: int,
    seq_len: int,
    d_model: int,
    d_ff: int,
    n_layers: int,
    n_warmup: int = 3,
    n_iterations: int = 10
) -> Dict:
    """
    Benchmark de uma configuração específica.
    
    Returns:
        dict com métricas de performance
    """
    # Criar modelo
    model = MicroTransformer(d_model, d_ff, n_layers)
    
    # Input aleatório
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    
    # Warmup (descartar primeiros runs para estabilizar)
    for _ in range(n_warmup):
        _ = model.forward(X)
    
    # Medir tempo
    ram_before = get_ram_mb()
    t0 = time.perf_counter()
    
    for _ in range(n_iterations):
        out = model.forward(X)
    
    t1 = time.perf_counter()
    ram_after = get_ram_mb()
    
    total_time_ms = (t1 - t0) * 1000
    avg_time_ms = total_time_ms / n_iterations
    tokens_per_sec = (batch_size * seq_len * n_iterations) / (total_time_ms / 1000)
    
    # Estimar KV Cache
    kv_cache_mb = estimate_kv_cache_size(batch_size, seq_len, d_model, n_layers)
    
    return {
        'batch_size': batch_size,
        'seq_len': seq_len,
        'd_model': d_model,
        'd_ff': d_ff,
        'n_layers': n_layers,
        'total_time_ms': total_time_ms,
        'avg_time_ms': avg_time_ms,
        'tokens_per_sec': tokens_per_sec,
        'ram_before_mb': ram_before,
        'ram_after_mb': ram_after,
        'ram_delta_mb': ram_after - ram_before,
        'kv_cache_mb': kv_cache_mb,
    }


def benchmark_scaling_seq_len():
    """Escala seq_len mantendo outros parâmetros fixos."""
    print("\n" + "=" * 70)
    print("📈 BENCHMARK 1: Escalando seq_len (d_model=64, n_layers=2)")
    print("=" * 70)
    
    batch_size = 2
    d_model = 64
    d_ff = 128
    n_layers = 2
    
    seq_lens = [16, 32, 64, 128]
    results = []
    
    for seq_len in seq_lens:
        print(f"\n  [seq_len={seq_len}]")
        result = benchmark_single_config(batch_size, seq_len, d_model, d_ff, n_layers)
        results.append(result)
        
        print(f"    Tempo médio: {result['avg_time_ms']:.2f}ms")
        print(f"    Throughput: {result['tokens_per_sec']:.1f} tokens/s")
        print(f"    KV Cache estimado: {result['kv_cache_mb']:.2f}MB")
        print(f"    RAM delta: {result['ram_delta_mb']:.2f}MB")
    
    # Análise
    print("\n  [ANÁLISE]")
    print(f"  {'seq_len':<10} {'Tempo (ms)':<15} {'Speedup':<10} {'KV Cache (MB)':<15}")
    print(f"  {'-'*50}")
    
    baseline_time = results[0]['avg_time_ms']
    for r in results:
        speedup = baseline_time / r['avg_time_ms']
        print(f"  {r['seq_len']:<10} {r['avg_time_ms']:<15.2f} {speedup:<10.2f}x {r['kv_cache_mb']:<15.2f}")
    
    return results


def benchmark_scaling_d_model():
    """Escala d_model mantendo outros parâmetros fixos."""
    print("\n" + "=" * 70)
    print("📈 BENCHMARK 2: Escalando d_model (seq_len=32, n_layers=2)")
    print("=" * 70)
    
    batch_size = 2
    seq_len = 32
    n_layers = 2
    
    d_models = [32, 64, 128]
    results = []
    
    for d_model in d_models:
        d_ff = d_model * 2  # d_ff = 2 * d_model (padrão)
        
        print(f"\n  [d_model={d_model}]")
        result = benchmark_single_config(batch_size, seq_len, d_model, d_ff, n_layers)
        results.append(result)
        
        print(f"    Tempo médio: {result['avg_time_ms']:.2f}ms")
        print(f"    Throughput: {result['tokens_per_sec']:.1f} tokens/s")
        print(f"    KV Cache estimado: {result['kv_cache_mb']:.2f}MB")
        print(f"    RAM delta: {result['ram_delta_mb']:.2f}MB")
    
    # Análise
    print("\n  [ANÁLISE]")
    print(f"  {'d_model':<10} {'Tempo (ms)':<15} {'Speedup':<10} {'KV Cache (MB)':<15}")
    print(f"  {'-'*50}")
    
    baseline_time = results[0]['avg_time_ms']
    for r in results:
        speedup = baseline_time / r['avg_time_ms']
        print(f"  {r['d_model']:<10} {r['avg_time_ms']:<15.2f} {speedup:<10.2f}x {r['kv_cache_mb']:<15.2f}")
    
    return results


def benchmark_scaling_n_layers():
    """Escala n_layers mantendo outros parâmetros fixos."""
    print("\n" + "=" * 70)
    print("📈 BENCHMARK 3: Escalando n_layers (seq_len=32, d_model=64)")
    print("=" * 70)
    
    batch_size = 2
    seq_len = 32
    d_model = 64
    d_ff = 128
    
    n_layers_list = [1, 2, 4]
    results = []
    
    for n_layers in n_layers_list:
        print(f"\n  [n_layers={n_layers}]")
        result = benchmark_single_config(batch_size, seq_len, d_model, d_ff, n_layers)
        results.append(result)
        
        print(f"    Tempo médio: {result['avg_time_ms']:.2f}ms")
        print(f"    Throughput: {result['tokens_per_sec']:.1f} tokens/s")
        print(f"    KV Cache estimado: {result['kv_cache_mb']:.2f}MB")
        print(f"    RAM delta: {result['ram_delta_mb']:.2f}MB")
    
    # Análise
    print("\n  [ANÁLISE]")
    print(f"  {'n_layers':<10} {'Tempo (ms)':<15} {'Speedup':<10} {'KV Cache (MB)':<15}")
    print(f"  {'-'*50}")
    
    baseline_time = results[0]['avg_time_ms']
    for r in results:
        speedup = baseline_time / r['avg_time_ms']
        print(f"  {r['n_layers']:<10} {r['avg_time_ms']:<15.2f} {speedup:<10.2f}x {r['kv_cache_mb']:<15.2f}")
    
    return results


def main():
    """Executa todos os benchmarks."""
    print("\n" + "=" * 70)
    print("🚀 BENCHMARK PROGRESSIVO: Micro-Transformer (NumPy Puro)")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    # Benchmark 1: Escalar seq_len
    results_seq_len = benchmark_scaling_seq_len()
    
    # Benchmark 2: Escalar d_model
    results_d_model = benchmark_scaling_d_model()
    
    # Benchmark 3: Escalar n_layers
    results_n_layers = benchmark_scaling_n_layers()
    
    # Resumo final
    print("\n" + "=" * 70)
    print("[RESUMO FINAL]")
    print("=" * 70)
    
    print("\n  Gargalos identificados:")
    
    # Analisar crescimento quadrático (seq_len)
    if len(results_seq_len) >= 2:
        ratio_time = results_seq_len[-1]['avg_time_ms'] / results_seq_len[0]['avg_time_ms']
        ratio_seq = results_seq_len[-1]['seq_len'] / results_seq_len[0]['seq_len']
        expected_quadratic = ratio_seq ** 2
        
        print(f"\n  1. Impacto de seq_len (O(N²) da atenção):")
        print(f"     - seq_len {results_seq_len[0]['seq_len']} → {results_seq_len[-1]['seq_len']}: {ratio_seq:.1f}x")
        print(f"     - Tempo aumentou: {ratio_time:.1f}x")
        print(f"     - Esperado (quadrático): {expected_quadratic:.1f}x")
        
        if ratio_time > expected_quadratic * 0.8:
            print(f"     ⚠ GARGALO CONFIRMADO: Atenção é O(N²)")
    
    # Analisar impacto de d_model
    if len(results_d_model) >= 2:
        ratio_time = results_d_model[-1]['avg_time_ms'] / results_d_model[0]['avg_time_ms']
        ratio_d = results_d_model[-1]['d_model'] / results_d_model[0]['d_model']
        
        print(f"\n  2. Impacto de d_model (multiplicações matriciais):")
        print(f"     - d_model {results_d_model[0]['d_model']} → {results_d_model[-1]['d_model']}: {ratio_d:.1f}x")
        print(f"     - Tempo aumentou: {ratio_time:.1f}x")
        
        if ratio_time > ratio_d * 1.5:
            print(f"     ⚠ GARGALO: Multiplicações matriciais dominam")
    
    # Analisar impacto de n_layers
    if len(results_n_layers) >= 2:
        ratio_time = results_n_layers[-1]['avg_time_ms'] / results_n_layers[0]['avg_time_ms']
        ratio_layers = results_n_layers[-1]['n_layers'] / results_n_layers[0]['n_layers']
        
        print(f"\n  3. Impacto de n_layers (profundidade):")
        print(f"     - n_layers {results_n_layers[0]['n_layers']} → {results_n_layers[-1]['n_layers']}: {ratio_layers:.1f}x")
        print(f"     - Tempo aumentou: {ratio_time:.1f}x")
        
        if abs(ratio_time - ratio_layers) < 0.2:
            print(f"     ✓ ESCALAMENTO LINEAR: Cada camada adiciona tempo constante")
    
    print("\n" + "=" * 70)
    print("[PRÓXIMOS PASSOS]")
    print("=" * 70)
    print("  Com base nos gargalos identificados, vamos:")
    print("  1. Otimizar KV Cache com Buffer Pool (evitar realocação)")
    print("  2. Delegar Q·K^T para C otimizado (se atenção for gargalo)")
    print("  3. Aplicar STRAP Python para pipeline de tokens")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
