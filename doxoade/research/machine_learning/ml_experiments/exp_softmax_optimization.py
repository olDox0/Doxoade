# doxoade/research/machine_learning/ml_experiments/exp_softmax_optimization.py
"""
Otimização do Softmax.
Objetivo: Reduzir o custo do softmax (57.8% do tempo de inferência).

Abordagens:
  1. Softmax atual (baseline)
  2. Softmax fused (minimiza alocações intermediárias)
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
    """
    Softmax fused: minimiza alocações intermediárias.
    Usa buffers separados para cada etapa, mas evita cópias desnecessárias.
    """
    # Buffer de saída
    out = np.empty_like(x)
    
    # Calcular max (necessário para estabilidade numérica)
    x_max = np.max(x, axis=axis, keepdims=True)
    
    # Subtract + Exp
    np.subtract(x, x_max, out=out)
    np.exp(out, out=out)
    
    # Sum (buffer separado)
    sum_exp = np.sum(out, axis=axis, keepdims=True)
    
    # Divide
    np.divide(out, sum_exp, out=out)
    
    return out


def benchmark_softmax_implementations():
    """
    Compara diferentes implementações de softmax.
    """
    print("\n" + "=" * 70)
    print("📊 BENCHMARK: Otimizações de Softmax")
    print("=" * 70)
    
    # Configurações de teste
    configs = [
        (1, 1, 64),    # Token único
        (1, 32, 64),   # Sequência curta
        (1, 128, 64),  # Sequência média
        (1, 512, 64),  # Sequência longa
    ]
    
    results = []
    
    for batch_size, seq_len, d_model in configs:
        print(f"\n  [Config: batch={batch_size}, seq_len={seq_len}, d_model={d_model}]")
        
        # Dados de teste (scores de atenção)
        scores = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
        
        n_iterations = 100
        
        # Método 1: Baseline
        t0 = time.perf_counter()
        for _ in range(n_iterations):
            _ = softmax_baseline(scores, axis=-1)
        t1 = time.perf_counter()
        baseline_time = (t1 - t0) * 1000 / n_iterations
        
        # Método 2: Fused
        t0 = time.perf_counter()
        for _ in range(n_iterations):
            _ = softmax_fused(scores, axis=-1)
        t1 = time.perf_counter()
        fused_time = (t1 - t0) * 1000 / n_iterations
        
        print(f"    Baseline: {baseline_time:.4f}ms")
        print(f"    Fused: {fused_time:.4f}ms ({baseline_time/fused_time:.2f}x)")
        
        results.append({
            'config': (batch_size, seq_len, d_model),
            'baseline_ms': baseline_time,
            'fused_ms': fused_time,
        })
    
    # Análise
    print("\n  [ANÁLISE]")
    avg_speedup_fused = np.mean([r['baseline_ms'] / r['fused_ms'] for r in results])
    
    print(f"    Speedup médio (fused): {avg_speedup_fused:.2f}x")
    
    if avg_speedup_fused > 1.2:
        print(f"\n    ✅ RECOMENDAÇÃO: Usar softmax fused")
        print(f"       Ganho esperado: {avg_speedup_fused:.2f}x")
    else:
        print(f"\n    ✓ OK: Otimização marginal, pode esperar")
    
    return results


def main():
    """Executa benchmark de otimizações de softmax."""
    print("\n" + "=" * 70)
    print("🔬 BENCHMARK: Otimização de Softmax")
    print("=" * 70)
    
    results = benchmark_softmax_implementations()
    
    print("\n" + "=" * 70)
    print("[PRÓXIMOS PASSOS]")
    print("=" * 70)
    print("  1. Implementar softmax fused no Micro-Transformer")
    print("  2. Implementar Buffer Pool para KV Cache (seq_len > 1024)")
    print("  3. Re-executar benchmark de inferência")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
