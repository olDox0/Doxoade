# doxoade/research/machine_learning/ml_experiments/exp_softmax_comprehensive.py
"""
Benchmark Abrangente de Softmax em Múltiplas Configurações.
Objetivo: Entender em quais cenários o softmax fused vale a pena.

Testa combinações de:
  - batch_size: [1, 2, 4, 8]
  - seq_len: [1, 4, 16, 64, 256]
  - d_model: [32, 64, 128]

Métricas:
  - Tempo baseline vs fused
  - Speedup por configuração
  - Identificação de padrões (quando fused ajuda/prejudica)
"""
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


def softmax_baseline(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """Softmax padrão (baseline)."""
    x_max = np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(x - x_max)
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def softmax_fused(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """Softmax fused: minimiza alocações intermediárias."""
    out = np.empty_like(x)
    x_max = np.max(x, axis=axis, keepdims=True)
    np.subtract(x, x_max, out=out)
    np.exp(out, out=out)
    sum_exp = np.sum(out, axis=axis, keepdims=True)
    np.divide(out, sum_exp, out=out)
    return out


def benchmark_softmax_comprehensive():
    """
    Testa softmax em múltiplas configurações.
    """
    print("\n" + "=" * 70)
    print("📊 BENCHMARK ABRANGENTE: Softmax em Múltiplas Configurações")
    print("=" * 70)
    
    # Configurações de teste
    batch_sizes = [1, 2, 4, 8]
    seq_lens = [1, 4, 16, 64, 256]
    d_models = [32, 64, 128]
    
    results = []
    n_iterations = 50
    
    total_configs = len(batch_sizes) * len(seq_lens) * len(d_models)
    current_config = 0
    
    for batch_size in batch_sizes:
        for seq_len in seq_lens:
            for d_model in d_models:
                current_config += 1
                progress = (current_config / total_configs) * 100
                
                # Dados de teste
                scores = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
                
                # Baseline
                t0 = time.perf_counter()
                for _ in range(n_iterations):
                    _ = softmax_baseline(scores, axis=-1)
                t1 = time.perf_counter()
                baseline_time = (t1 - t0) * 1000 / n_iterations
                
                # Fused
                t0 = time.perf_counter()
                for _ in range(n_iterations):
                    _ = softmax_fused(scores, axis=-1)
                t1 = time.perf_counter()
                fused_time = (t1 - t0) * 1000 / n_iterations
                
                speedup = baseline_time / fused_time
                
                results.append({
                    'batch_size': batch_size,
                    'seq_len': seq_len,
                    'd_model': d_model,
                    'baseline_ms': baseline_time,
                    'fused_ms': fused_time,
                    'speedup': speedup,
                })
                
                # Progresso
                if current_config % 10 == 0 or current_config == total_configs:
                    print(f"  Progresso: {progress:.0f}% ({current_config}/{total_configs})")
    
    return results


def analyze_results(results):
    """
    Analisa resultados para identificar padrões.
    """
    print("\n" + "=" * 70)
    print("📈 ANÁLISE DE RESULTADOS")
    print("=" * 70)
    
    # Converter para DataFrame-like structure
    results_arr = np.array(results)
    
    # Estatísticas gerais
    speedups = [r['speedup'] for r in results]
    print(f"\n  [ESTATÍSTICAS GERAIS]")
    print(f"    Speedup médio: {np.mean(speedups):.2f}x")
    print(f"    Speedup mediano: {np.median(speedups):.2f}x")
    print(f"    Speedup mínimo: {np.min(speedups):.2f}x")
    print(f"    Speedup máximo: {np.max(speedups):.2f}x")
    print(f"    Configs com ganho (>1.0x): {sum(1 for s in speedups if s > 1.0)}/{len(speedups)}")
    
    # Análise por seq_len
    print(f"\n  [ANÁLISE POR SEQ_LEN]")
    seq_lens = sorted(set(r['seq_len'] for r in results))
    for seq_len in seq_lens:
        subset = [r for r in results if r['seq_len'] == seq_len]
        avg_speedup = np.mean([r['speedup'] for r in subset])
        print(f"    seq_len={seq_len:3d}: speedup médio = {avg_speedup:.2f}x")
    
    # Análise por batch_size
    print(f"\n  [ANÁLISE POR BATCH_SIZE]")
    batch_sizes = sorted(set(r['batch_size'] for r in results))
    for batch_size in batch_sizes:
        subset = [r for r in results if r['batch_size'] == batch_size]
        avg_speedup = np.mean([r['speedup'] for r in subset])
        print(f"    batch_size={batch_size}: speedup médio = {avg_speedup:.2f}x")
    
    # Análise por d_model
    print(f"\n  [ANÁLISE POR D_MODEL]")
    d_models = sorted(set(r['d_model'] for r in results))
    for d_model in d_models:
        subset = [r for r in results if r['d_model'] == d_model]
        avg_speedup = np.mean([r['speedup'] for r in subset])
        print(f"    d_model={d_model:3d}: speedup médio = {avg_speedup:.2f}x")
    
    # Top 5 configs com maior ganho
    print(f"\n  [TOP 5 CONFIGS COM MAIOR GANHO]")
    sorted_by_speedup = sorted(results, key=lambda x: x['speedup'], reverse=True)
    for i, r in enumerate(sorted_by_speedup[:5], 1):
        print(f"    {i}. batch={r['batch_size']}, seq_len={r['seq_len']:3d}, d_model={r['d_model']:3d}: "
              f"speedup={r['speedup']:.2f}x (baseline={r['baseline_ms']:.4f}ms, fused={r['fused_ms']:.4f}ms)")
    
    # Top 5 configs com maior perda
    print(f"\n  [TOP 5 CONFIGS COM MAIOR PERDA]")
    for i, r in enumerate(sorted_by_speedup[-5:], 1):
        print(f"    {i}. batch={r['batch_size']}, seq_len={r['seq_len']:3d}, d_model={r['d_model']:3d}: "
              f"speedup={r['speedup']:.2f}x (baseline={r['baseline_ms']:.4f}ms, fused={r['fused_ms']:.4f}ms)")


def main():
    """Executa benchmark abrangente."""
    print("\n" + "=" * 70)
    print("🔬 BENCHMARK ABRANGENTE: Softmax em Múltiplas Configurações")
    print("=" * 70)
    
    # Executar benchmark
    results = benchmark_softmax_comprehensive()
    
    # Analisar resultados
    analyze_results(results)
    
    # Recomendação final
    print("\n" + "=" * 70)
    print("[RECOMENDAÇÃO FINAL]")
    print("=" * 70)
    
    speedups = [r['speedup'] for r in results]
    avg_speedup = np.mean(speedups)
    configs_with_gain = sum(1 for s in speedups if s > 1.0)
    total_configs = len(speedups)
    
    print(f"\n  Speedup médio geral: {avg_speedup:.2f}x")
    print(f"  Configs com ganho: {configs_with_gain}/{total_configs} ({configs_with_gain/total_configs*100:.1f}%)")
    
    if avg_speedup > 1.1 and configs_with_gain / total_configs > 0.7:
        print(f"\n  ✅ RECOMENDAÇÃO: Integrar softmax fused no Micro-Transformer")
        print(f"     Ganho médio: {avg_speedup:.2f}x")
        print(f"     {configs_with_gain/total_configs*100:.1f}% das configs melhoram")
    elif avg_speedup > 1.0:
        print(f"\n  ⚠️  RECOMENDAÇÃO: Integrar softmax fused com cautela")
        print(f"     Ganho médio: {avg_speedup:.2f}x (marginal)")
        print(f"     {configs_with_gain/total_configs*100:.1f}% das configs melhoram")
        print(f"     Algumas configs pioram (ver TOP 5 com maior perda)")
    else:
        print(f"\n  ❌ RECOMENDAÇÃO: NÃO integrar softmax fused")
        print(f"     Ganho médio: {avg_speedup:.2f}x (piora)")
        print(f"     Apenas {configs_with_gain/total_configs*100:.1f}% das configs melhoram")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
