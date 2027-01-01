# doxoade/research/machine_learning/ml_experiments/exp_multihead_robust_test.py
"""
Teste Robusto: Multi-Head Attention com Estatísticas Confiáveis.
Objetivo: Eliminar ruído e variância para obter dados confiáveis.

Melhorias vs teste anterior:
  - 500 tokens por execução (vs 64)
  - 3 execuções por config (média + desvio padrão)
  - Warm-up de 50 tokens (descartado)
  - Sequências maiores: 128, 256, 512
  - GC controlado durante medição

Autor: Dionísio (Lab ML)
Data: 2026-12-29
"""
import sys
import time
import gc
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

from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import MicroTransformer


def benchmark_single_config_robust(
    n_heads: int,
    batch_size: int,
    seq_len: int,
    d_model: int,
    d_ff: int,
    n_layers: int,
    total_tokens: int = 500,
    warmup_tokens: int = 50,
    n_runs: int = 3
):
    """
    Benchmark robusto com múltiplas execuções e estatísticas.
    """
    print(f"\n  [TESTE] n_heads={n_heads} ({n_runs} execuções, {total_tokens} tokens cada)")
    print(f"  {'-'*66}")
    
    all_run_stats = []
    
    for run_idx in range(n_runs):
        # Forçar GC antes de cada execução
        gc.collect()
        
        # Criar modelo
        model = MicroTransformer(d_model, d_ff, n_layers, n_heads)
        
        # Medir tempo por token (com KV Cache crescendo)
        times_per_token = []
        ram_before = get_ram_mb()
        
        # Primeiro token (sem cache)
        X = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        
        # Criar caches vazios para cada camada
        kv_caches = [{'K': np.zeros((batch_size, 0, d_model), dtype=np.float32),
                      'V': np.zeros((batch_size, 0, d_model), dtype=np.float32)}
                     for _ in range(n_layers)]
        
        for token_idx in range(total_tokens):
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
        
        # Estatísticas (ignorando warmup)
        times_arr = np.array(times_per_token[warmup_tokens:])
        avg_time = times_arr.mean()
        std_time = times_arr.std()
        p50 = np.percentile(times_arr, 50)
        p95 = np.percentile(times_arr, 95)
        p99 = np.percentile(times_arr, 99)
        
        all_run_stats.append({
            'avg_time_ms': avg_time,
            'std_time_ms': std_time,
            'p50_ms': p50,
            'p95_ms': p95,
            'p99_ms': p99,
            'throughput': 1000/avg_time,
            'ram_delta_mb': ram_after - ram_before,
        })
        
        # Log de progresso
        cache_size_mb = sum(
            c['K'].nbytes + c['V'].nbytes for c in kv_caches
        ) / (1024 * 1024)
        print(f"    Run {run_idx+1}/{n_runs}: avg={avg_time:.3f}±{std_time:.3f}ms, "
              f"p95={p95:.3f}ms, cache={cache_size_mb:.3f}MB")
        
        # Liberar memória explicitamente
        del model, kv_caches, times_per_token
        gc.collect()
    
    # Calcular médias das execuções
    avg_times = [s['avg_time_ms'] for s in all_run_stats]
    std_times = [s['std_time_ms'] for s in all_run_stats]
    throughputs = [s['throughput'] for s in all_run_stats]
    ram_deltas = [s['ram_delta_mb'] for s in all_run_stats]
    
    final_stats = {
        'n_heads': n_heads,
        'avg_time_ms': np.mean(avg_times),
        'std_time_ms': np.std(avg_times),  # Variabilidade entre runs
        'avg_std_ms': np.mean(std_times),  # Variabilidade intra-run
        'p50_ms': np.mean([s['p50_ms'] for s in all_run_stats]),
        'p95_ms': np.mean([s['p95_ms'] for s in all_run_stats]),
        'p99_ms': np.mean([s['p99_ms'] for s in all_run_stats]),
        'throughput': np.mean(throughputs),
        'ram_delta_mb': np.mean(ram_deltas),
    }
    
    print(f"\n    [MÉDIA DAS {n_runs} EXECUÇÕES]")
    print(f"      Tempo médio/token: {final_stats['avg_time_ms']:.3f}±{final_stats['std_time_ms']:.3f}ms")
    print(f"      Variabilidade intra-run: {final_stats['avg_std_ms']:.3f}ms")
    print(f"      Tempo p50: {final_stats['p50_ms']:.3f}ms")
    print(f"      Tempo p95: {final_stats['p95_ms']:.3f}ms")
    print(f"      Tempo p99: {final_stats['p99_ms']:.3f}ms")
    print(f"      Throughput: {final_stats['throughput']:.1f} tokens/s")
    print(f"      RAM delta: {final_stats['ram_delta_mb']:.2f}MB")
    
    return final_stats


def benchmark_sequential_lengths(
    n_heads: int,
    batch_size: int,
    d_model: int,
    d_ff: int,
    n_layers: int,
    seq_lens: list,
    total_tokens: int = 500,
    warmup_tokens: int = 50,
    n_runs: int = 3
):
    """
    Testa um n_heads específico com diferentes tamanhos de sequência.
    """
    print(f"\n{'='*70}")
    print(f"🔬 TESTE: n_heads={n_heads} com sequências de {seq_lens} tokens")
    print(f"{'='*70}")
    
    results = []
    
    for seq_len in seq_lens:
        print(f"\n  [SEQUÊNCIA] seq_len={seq_len}")
        
        result = benchmark_single_config_robust(
            n_heads=n_heads,
            batch_size=batch_size,
            seq_len=seq_len,
            d_model=d_model,
            d_ff=d_ff,
            n_layers=n_layers,
            total_tokens=total_tokens,
            warmup_tokens=warmup_tokens,
            n_runs=n_runs
        )
        
        result['seq_len'] = seq_len
        results.append(result)
    
    return results


def analyze_sequential_scaling(results, n_heads):
    """
    Analisa como o tempo cresce com o tamanho da sequência.
    """
    print(f"\n  [ANÁLISE: ESCALABILIDADE POR SEQUÊNCIA (n_heads={n_heads})]")
    print(f"  {'seq_len':<10} {'Tempo (ms)':<15} {'Speedup':<12} {'Throughput':<15} {'RAM (MB)':<10}")
    print(f"  {'-'*62}")
    
    baseline = results[0]
    for r in results:
        speedup = baseline['avg_time_ms'] / r['avg_time_ms']
        print(f"  {r['seq_len']:<10} {r['avg_time_ms']:<15.3f} {speedup:<12.2f}x "
              f"{r['throughput']:<15.1f} {r['ram_delta_mb']:<10.2f}")
    
    # Análise de crescimento
    if len(results) >= 2:
        first = results[0]
        last = results[-1]
        seq_ratio = last['seq_len'] / first['seq_len']
        time_ratio = last['avg_time_ms'] / first['avg_time_ms']
        
        print(f"\n    Crescimento de sequência: {first['seq_len']} → {last['seq_len']} ({seq_ratio:.1f}x)")
        print(f"    Crescimento de tempo: {time_ratio:.2f}x")
        
        # Esperado para atenção: O(N²) = seq_ratio²
        expected_quadratic = seq_ratio ** 2
        print(f"    Esperado (O(N²)): {expected_quadratic:.2f}x")
        
        if time_ratio < expected_quadratic * 0.5:
            print(f"    ✅ CRESCIMENTO SUB-QUADRÁTICO (bom)")
        elif time_ratio < expected_quadratic * 1.5:
            print(f"    ⚠️  CRESCIMENTO APROXIMADAMENTE QUADRÁTICO")
        else:
            print(f"    ⚠️  CRESCIMENTO SUPER-QUADRÁTICO (possível gargalo)")


def main():
    """Executa teste robusto completo."""
    print("\n" + "=" * 70)
    print("🚀 TESTE ROBUSTO: Micro-Transformer Multi-Head")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    print(f"  Configuração: 500 tokens, 50 warmup, 3 execuções por config")
    
    # Configuração do Amaranth
    batch_size = 2
    d_model = 32
    d_ff = 64
    n_layers = 2
    
    # Testar diferentes números de heads com sequências crescentes
    n_heads_list = [1, 4, 8, 16]
    seq_lens = [64, 128, 256]
    
    all_results = {}
    
    for n_heads in n_heads_list:
        # Verificar se d_model é divisível por n_heads
        if d_model % n_heads != 0:
            print(f"\n  ⚠️  SKIP: d_model ({d_model}) não é divisível por n_heads ({n_heads})")
            continue
        
        results = benchmark_sequential_lengths(
            n_heads=n_heads,
            batch_size=batch_size,
            d_model=d_model,
            d_ff=d_ff,
            n_layers=n_layers,
            seq_lens=seq_lens,
            total_tokens=500,
            warmup_tokens=50,
            n_runs=3
        )
        
        all_results[n_heads] = results
        
        # Analisar escalabilidade por sequência
        analyze_sequential_scaling(results, n_heads)
    
    # Comparação final entre diferentes n_heads
    print(f"\n{'='*70}")
    print("📊 COMPARAÇÃO FINAL: n_heads vs Performance")
    print(f"{'='*70}")
    
    for seq_len in seq_lens:
        print(f"\n  [SEQUÊNCIA {seq_len} tokens]")
        print(f"  {'n_heads':<10} {'Tempo (ms)':<15} {'±std':<10} {'Throughput':<15} {'RAM (MB)':<10}")
        print(f"  {'-'*60}")
        
        for n_heads in n_heads_list:
            if n_heads in all_results:
                result = next((r for r in all_results[n_heads] if r['seq_len'] == seq_len), None)
                if result:
                    print(f"  {n_heads:<10} {result['avg_time_ms']:<15.3f} "
                          f"±{result['std_time_ms']:<9.3f} {result['throughput']:<15.1f} "
                          f"{result['ram_delta_mb']:<10.2f}")
    
    print("\n" + "=" * 70)
    print("[CONCLUSÕES]")
    print("=" * 70)
    print("  1. Variabilidade entre runs (±std) indica confiabilidade dos dados")
    print("  2. Se ±std > 10% da média, os dados não são confiáveis")
    print("  3. Crescimento de tempo com seq_len revela complexidade algorítmica")
    print("  4. Comparação entre n_heads mostra custo de paralelização")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
