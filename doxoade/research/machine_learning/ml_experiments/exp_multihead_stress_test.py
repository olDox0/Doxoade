# doxoade/research/machine_learning/ml_experiments/exp_multihead_stress_test.py
"""
Teste de Estresse: Multi-Head Attention com Profiling.
Objetivo: Avaliar como o sistema escala com diferentes números de heads.

Métricas:
  - Tempo por token (com KV Cache crescendo)
  - Throughput (tokens/s)
  - RAM usage
  - Identificação de gargalos

Autor: Dionísio (Lab ML)
Data: 2026-12-29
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

from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import MicroTransformer


def benchmark_multihead_scaling(
    n_heads_list: list,
    batch_size: int = 2,
    seq_len: int = 4,
    d_model: int = 32,
    d_ff: int = 64,
    n_layers: int = 2,
    max_tokens: int = 64
):
    """
    Benchmark de escalabilidade com diferentes números de heads.
    """
    print("\n" + "=" * 70)
    print("🔬 TESTE DE ESTRESSE: Multi-Head Attention Scaling")
    print("=" * 70)
    print(f"  Config base: batch={batch_size}, seq_len={seq_len}, d_model={d_model}, "
          f"d_ff={d_ff}, n_layers={n_layers}")
    print(f"  Heads testados: {n_heads_list}")
    print(f"  Tokens por teste: {max_tokens}")
    
    results = []
    
    for n_heads in n_heads_list:
        print(f"\n  [TESTE] n_heads={n_heads}")
        print(f"  {'-'*66}")
        
        # Verificar se d_model é divisível por n_heads
        if d_model % n_heads != 0:
            print(f"    ⚠️  SKIP: d_model ({d_model}) não é divisível por n_heads ({n_heads})")
            continue
        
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
            
            # Log a cada 16 tokens
            if (token_idx + 1) % 16 == 0:
                cache_size_mb = sum(
                    c['K'].nbytes + c['V'].nbytes for c in kv_caches
                ) / (1024 * 1024)
                print(f"    Token {token_idx+1:3d}: {token_time_ms:.3f}ms (cache={cache_size_mb:.3f}MB)")
        
        ram_after = get_ram_mb()
        
        # Estatísticas (ignorando primeiro token - cold start)
        times_arr = np.array(times_per_token[1:])  # Ignorar token 1
        avg_time = times_arr.mean()
        p50 = np.percentile(times_arr, 50)
        p95 = np.percentile(times_arr, 95)
        p99 = np.percentile(times_arr, 99)
        
        print(f"\n    [ESTATÍSTICAS]")
        print(f"      Tempo médio/token: {avg_time:.3f}ms")
        print(f"      Tempo p50: {p50:.3f}ms")
        print(f"      Tempo p95: {p95:.3f}ms")
        print(f"      Tempo p99: {p99:.3f}ms")
        print(f"      Throughput: {1000/avg_time:.1f} tokens/s")
        print(f"      RAM delta: {ram_after - ram_before:.2f}MB")
        
        results.append({
            'n_heads': n_heads,
            'avg_time_ms': avg_time,
            'p50_ms': p50,
            'p95_ms': p95,
            'p99_ms': p99,
            'throughput': 1000/avg_time,
            'ram_delta_mb': ram_after - ram_before,
        })
    
    return results


def analyze_results(results):
    """
    Analisa resultados do teste de estresse.
    """
    print("\n" + "=" * 70)
    print("📊 ANÁLISE DE RESULTADOS")
    print("=" * 70)
    
    if len(results) < 2:
        print("  ⚠️  Dados insuficientes para análise")
        return
    
    # Comparação com baseline (1 head)
    baseline = next((r for r in results if r['n_heads'] == 1), None)
    if baseline is None:
        print("  ⚠️  Baseline (1 head) não encontrada")
        return
    
    print(f"\n  [COMPARAÇÃO COM BASELINE (1 head)]")
    print(f"  {'n_heads':<10} {'Tempo (ms)':<15} {'Speedup':<12} {'Throughput':<15} {'RAM (MB)':<10}")
    print(f"  {'-'*62}")
    
    for r in results:
        speedup = baseline['avg_time_ms'] / r['avg_time_ms']
        print(f"  {r['n_heads']:<10} {r['avg_time_ms']:<15.3f} {speedup:<12.2f}x "
              f"{r['throughput']:<15.1f} {r['ram_delta_mb']:<10.2f}")
    
    # Análise de escalabilidade
    print(f"\n  [ANÁLISE DE ESCALABILIDADE]")
    
    # Calcular overhead por head adicional
    if len(results) >= 2:
        first = results[0]
        last = results[-1]
        heads_diff = last['n_heads'] - first['n_heads']
        time_diff = last['avg_time_ms'] - first['avg_time_ms']
        
        if heads_diff > 0:
            overhead_per_head = time_diff / heads_diff
            print(f"    Overhead por head adicional: {overhead_per_head:.3f}ms")
            
            # Previsão para 8, 16, 32 heads
            print(f"\n    [PREVISÃO]")
            for target_heads in [8, 16, 32]:
                if target_heads > last['n_heads']:
                    predicted_time = last['avg_time_ms'] + (target_heads - last['n_heads']) * overhead_per_head
                    print(f"      {target_heads} heads: ~{predicted_time:.3f}ms/token "
                          f"({1000/predicted_time:.1f} tokens/s)")
    
    # Identificar gargalos
    print(f"\n  [GARGALOS IDENTIFICADOS]")
    
    # Verificar se há degradação linear ou exponencial
    times = [r['avg_time_ms'] for r in results]
    heads = [r['n_heads'] for r in results]
    
    if len(times) >= 3:
        # Calcular razão de crescimento
        ratios = []
        for i in range(1, len(times)):
            time_ratio = times[i] / times[i-1]
            head_ratio = heads[i] / heads[i-1]
            ratios.append(time_ratio / head_ratio)
        
        avg_ratio = np.mean(ratios)
        
        if avg_ratio > 1.5:
            print(f"    ⚠️  CRESCIMENTO SUPER-LINEAR detectado")
            print(f"       Razão média tempo/heads: {avg_ratio:.2f}x")
            print(f"       → Otimização necessária antes de escalar mais")
        elif avg_ratio > 1.1:
            print(f"    ⚠️  CRESCIMENTO LINEAR com overhead")
            print(f"       Razão média tempo/heads: {avg_ratio:.2f}x")
            print(f"       → Aceitável, mas monitorar")
        else:
            print(f"    ✅ CRESCIMENTO SUB-LINEAR (bom)")
            print(f"       Razão média tempo/heads: {avg_ratio:.2f}x")
            print(f"       → Sistema escala bem")


def main():
    """Executa teste de estresse completo."""
    print("\n" + "=" * 70)
    print("🚀 TESTE DE ESTRESSE: Micro-Transformer Multi-Head")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    # Configuração do Amaranth
    batch_size = 2
    seq_len = 4
    d_model = 32
    d_ff = 64
    n_layers = 2
    
    # Testar diferentes números de heads
    # d_model=32 permite: 1, 2, 4, 8, 16, 32 heads
    n_heads_list = [1, 2, 4, 8, 16]
    
    results = benchmark_multihead_scaling(
        n_heads_list=n_heads_list,
        batch_size=batch_size,
        seq_len=seq_len,
        d_model=d_model,
        d_ff=d_ff,
        n_layers=n_layers,
        max_tokens=64
    )
    
    # Analisar resultados
    analyze_results(results)
    
    print("\n" + "=" * 70)
    print("[PRÓXIMOS PASSOS]")
    print("=" * 70)
    print("  1. Se houver degradação severa (>2x com 8+ heads):")
    print("     → Otimizar Multi-Head Attention (vetorização, paralelização)")
    print("  2. Se RAM estourar com sequências longas:")
    print("     → Implementar Buffer Pool para KV Cache")
    print("  3. Se throughput for aceitável:")
    print("     → Avançar para teste com sequências maiores (128, 256, 512 tokens)")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
