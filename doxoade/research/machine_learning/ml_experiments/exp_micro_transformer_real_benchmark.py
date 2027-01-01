# doxoade/research/machine_learning/ml_experiments/exp_micro_transformer_real_benchmark.py
"""
Benchmark Real: MicroTransformer com Softmax Fused vs Baseline.
Objetivo: Medir o ganho real na config do Amaranth (batch=2, seq_len=4, d_model=32).

Métricas:
  - Tempo por token (com KV Cache crescendo)
  - Comparação: softmax baseline vs fused
  - Throughput (tokens/s)
"""
import sys
import time
import numpy as np
from pathlib import Path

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

from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import (
    MicroTransformer, softmax_fused
)


def softmax_baseline(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """Softmax padrão (baseline) para comparação."""
    x_max = np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(x - x_max)
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def benchmark_inference_with_config(
    batch_size: int,
    seq_len: int,
    d_model: int,
    d_ff: int,
    n_layers: int,
    max_tokens: int = 64,
    use_fused: bool = True
):
    """
    Benchmark de inferência token-a-token com config específica.
    """
    print(f"\n  [Config: batch={batch_size}, seq_len={seq_len}, d_model={d_model}, "
          f"d_ff={d_ff}, n_layers={n_layers}, softmax={'fused' if use_fused else 'baseline'}]")
    
    # Criar modelo
    model = MicroTransformer(d_model, d_ff, n_layers)
    
    # Monkey-patch do softmax se necessário
    if not use_fused:
        # Substituir softmax_fused por baseline no módulo
        import doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer as mt
        original_softmax = mt.softmax_fused
        mt.softmax_fused = softmax_baseline
    
    try:
        # Medir tempo por token (com KV Cache crescendo)
        times_per_token = []
        ram_before = get_ram_mb()
        
        # Primeiro token (sem cache)
        X = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        
        # Criar caches vazios para cada camada
        kv_caches = [{'K': np.zeros((batch_size, 0, d_model), dtype=np.float32),
                      'V': np.zeros((batch_size, 0, d_model), dtype=np.float32)}
                     for _ in range(n_layers)]
        
        for token_idx in range(max_tokens):
            t0 = time.perf_counter()
            
            # Forward pass token-a-token com KV Cache
            x_current = X  # (batch, 1, d_model)
            
            for layer_idx, block in enumerate(model.blocks):
                # Self-Attention com KV Cache
                attn_input = (x_current - np.mean(x_current, axis=-1, keepdims=True)) / \
                             (np.std(x_current, axis=-1, keepdims=True) + 1e-5)
                
                # Chamar atenção com cache
                attn_out, new_cache = block.attention.forward(
                    attn_input, 
                    kv_cache=kv_caches[layer_idx]
                )
                kv_caches[layer_idx] = new_cache
                
                x_current = x_current + attn_out
                
                # FFN com LayerNorm
                ffn_input = (x_current - np.mean(x_current, axis=-1, keepdims=True)) / \
                            (np.std(x_current, axis=-1, keepdims=True) + 1e-5)
                ffn_out = block.ffn.forward(ffn_input)
                x_current = x_current + ffn_out
            
            t1 = time.perf_counter()
            token_time_ms = (t1 - t0) * 1000
            times_per_token.append(token_time_ms)
        
        ram_after = get_ram_mb()
        
        # Estatísticas (ignorando primeiro token - cold start)
        times_arr = np.array(times_per_token[1:])  # Ignorar token 1
        avg_time = times_arr.mean()
        p50 = np.percentile(times_arr, 50)
        p95 = np.percentile(times_arr, 95)
        
        print(f"    Tempo médio/token (excluindo cold start): {avg_time:.3f}ms")
        print(f"    Tempo p50: {p50:.3f}ms")
        print(f"    Tempo p95: {p95:.3f}ms")
        print(f"    Throughput: {1000/avg_time:.1f} tokens/s")
        print(f"    RAM delta: {ram_after - ram_before:.2f}MB")
        
        return {
            'avg_time_ms': avg_time,
            'p50_ms': p50,
            'p95_ms': p95,
            'throughput': 1000/avg_time,
            'ram_delta_mb': ram_after - ram_before,
        }
    
    finally:
        # Restaurar softmax original
        if not use_fused:
            import doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer as mt
            mt.softmax_fused = original_softmax


def main():
    """Executa benchmark comparativo."""
    print("\n" + "=" * 70)
    print("🔬 BENCHMARK REAL: MicroTransformer com Softmax Fused vs Baseline")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    # Config real do Amaranth
    batch_size = 2
    seq_len = 4
    d_model = 32
    d_ff = 64
    n_layers = 2
    
    print(f"\n  Config real do Amaranth:")
    print(f"    batch_size: {batch_size}")
    print(f"    seq_len: {seq_len}")
    print(f"    d_model: {d_model}")
    print(f"    d_ff: {d_ff}")
    print(f"    n_layers: {n_layers}")
    
    # Benchmark 1: Softmax Baseline
    print("\n" + "=" * 70)
    print("📊 BENCHMARK 1: Softmax Baseline")
    print("=" * 70)
    baseline_result = benchmark_inference_with_config(
        batch_size, seq_len, d_model, d_ff, n_layers,
        max_tokens=64, use_fused=False
    )
    
    # Benchmark 2: Softmax Fused
    print("\n" + "=" * 70)
    print("📊 BENCHMARK 2: Softmax Fused (Otimizado)")
    print("=" * 70)
    fused_result = benchmark_inference_with_config(
        batch_size, seq_len, d_model, d_ff, n_layers,
        max_tokens=64, use_fused=True
    )
    
    # Comparação
    print("\n" + "=" * 70)
    print("[COMPARAÇÃO]")
    print("=" * 70)
    
    speedup = baseline_result['avg_time_ms'] / fused_result['avg_time_ms']
    throughput_gain = fused_result['throughput'] / baseline_result['throughput']
    
    print(f"\n  {'Métrica':<30} {'Baseline':<15} {'Fused':<15} {'Ganho':<10}")
    print(f"  {'-'*70}")
    print(f"  {'Tempo médio/token (ms)':<30} {baseline_result['avg_time_ms']:<15.3f} "
          f"{fused_result['avg_time_ms']:<15.3f} {speedup:<10.2f}x")
    print(f"  {'Throughput (tokens/s)':<30} {baseline_result['throughput']:<15.1f} "
          f"{fused_result['throughput']:<15.1f} {throughput_gain:<10.2f}x")
    print(f"  {'RAM delta (MB)':<30} {baseline_result['ram_delta_mb']:<15.2f} "
          f"{fused_result['ram_delta_mb']:<15.2f}")
    
    print("\n" + "=" * 70)
    if speedup > 1.5:
        print(f"✅ GANHO SIGNIFICATIVO: {speedup:.2f}x mais rápido")
        print(f"   Throughput aumentou de {baseline_result['throughput']:.1f} para "
              f"{fused_result['throughput']:.1f} tokens/s")
    elif speedup > 1.1:
        print(f"✅ GANHO MARGINAL: {speedup:.2f}x mais rápido")
    else:
        print(f"⚠️  GANHO MÍNIMO: {speedup:.2f}x (dentro da margem de erro)")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
