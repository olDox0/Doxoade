# doxoade/research/machine_learning/ml_experiments/exp_micro_transformer_inference.py
"""
Benchmark de Inferência Token-a-Token com KV Cache.
Objetivo: Medir o custo real da geração autoregressiva,
onde o KV Cache cresce a cada novo token.

Métricas:
  - Tempo por token (ms)
  - Custo do np.concatenate (ms) - o verdadeiro gargalo?
  - Crescimento do KV Cache (MB)
  - Número de realocações de memória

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

from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import (
    MicroTransformer, SelfAttention
)


def benchmark_concatenate_cost():
    """
    Mede o custo de np.concatenate em diferentes tamanhos.
    Isso simula o que acontece no KV Cache a cada novo token.
    """
    print("\n" + "=" * 70)
    print("📊 BENCHMARK 1: Custo do np.concatenate (simulando KV Cache)")
    print("=" * 70)
    
    batch_size = 1
    d_model = 64
    
    # Simular crescimento do KV Cache token por token
    seq_lens = [1, 2, 4, 8, 16, 32, 64, 128]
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
        
        print(f"  seq_len={target_len:3d}: {concat_time_ms:.4f}ms (cache={cache_size_mb:.3f}MB)")
    
    return results


def benchmark_inference_token_by_token():
    """
    Mede o tempo de inferência token-a-token com KV Cache crescendo.
    """
    print("\n" + "=" * 70)
    print("📊 BENCHMARK 2: Inferência Token-a-Token (KV Cache crescendo)")
    print("=" * 70)
    
    # Configuração típica
    d_model = 64
    d_ff = 128
    n_layers = 2
    max_tokens = 64
    
    print(f"  Config: d_model={d_model}, d_ff={d_ff}, n_layers={n_layers}")
    print(f"  Gerando {max_tokens} tokens sequencialmente...\n")
    
    # Criar modelo
    model = MicroTransformer(d_model, d_ff, n_layers)
    
    # Medir tempo por token (com KV Cache crescendo)
    times_per_token = []
    ram_before = get_ram_mb()
    
    # Primeiro token (sem cache)
    X = np.random.randn(1, 1, d_model).astype(np.float32)
    
    # Precisamos acessar as camadas internas para passar o KV Cache
    # Como o MicroTransformer atual não expõe isso, vamos fazer manualmente
    
    # Criar caches vazios para cada camada
    kv_caches = [{'K': np.zeros((1, 0, d_model), dtype=np.float32),
                  'V': np.zeros((1, 0, d_model), dtype=np.float32)}
                 for _ in range(n_layers)]
    
    for token_idx in range(max_tokens):
        t0 = time.perf_counter()
        
        # Forward pass token-a-token com KV Cache
        x_current = X  # (1, 1, d_model)
        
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
        
        # Log a cada 8 tokens
        if (token_idx + 1) % 8 == 0 or token_idx == 0:
            cache_size_mb = sum(
                c['K'].nbytes + c['V'].nbytes for c in kv_caches
            ) / (1024 * 1024)
            print(f"  Token {token_idx+1:3d}: {token_time_ms:.3f}ms (cache={cache_size_mb:.3f}MB)")
    
    ram_after = get_ram_mb()
    
    # Estatísticas
    times_arr = np.array(times_per_token)
    print(f"\n  [ESTATÍSTICAS]")
    print(f"  Tempo médio/token: {times_arr.mean():.3f}ms")
    print(f"  Tempo p50: {np.percentile(times_arr, 50):.3f}ms")
    print(f"  Tempo p95: {np.percentile(times_arr, 95):.3f}ms")
    print(f"  Tempo p99: {np.percentile(times_arr, 99):.3f}ms")
    print(f"  Tempo min: {times_arr.min():.3f}ms")
    print(f"  Tempo max: {times_arr.max():.3f}ms")
    print(f"  RAM delta: {ram_after - ram_before:.2f}MB")
    
    # Análise de crescimento
    first_10 = times_arr[:10].mean()
    last_10 = times_arr[-10:].mean()
    growth = last_10 / first_10
    
    print(f"\n  [ANÁLISE DE CRESCIMENTO]")
    print(f"  Tempo médio (primeiros 10 tokens): {first_10:.3f}ms")
    print(f"  Tempo médio (últimos 10 tokens): {last_10:.3f}ms")
    print(f"  Crescimento: {growth:.2f}x")
    
    if growth > 2.0:
        print(f"  ⚠ GARGALO: KV Cache crescendo está impactando performance")
        print(f"     → Buffer Pool pré-alocado pode ajudar")
    else:
        print(f"  ✓ OK: Crescimento do KV Cache é aceitável")
    
    return times_arr


def benchmark_concatenate_vs_attention():
    """
    Compara o custo do concatenate vs o custo da atenção.
    """
    print("\n" + "=" * 70)
    print("📊 BENCHMARK 3: Concatenate vs Atenção (quem é o vilão?)")
    print("=" * 70)
    
    d_model = 64
    seq_len = 32
    
    # Custo do concatenate
    K_cache = np.random.randn(1, seq_len, d_model).astype(np.float32)
    K_new = np.random.randn(1, 1, d_model).astype(np.float32)
    
    n_iterations = 1000
    t0 = time.perf_counter()
    for _ in range(n_iterations):
        _ = np.concatenate([K_cache, K_new], axis=1)
    t1 = time.perf_counter()
    concat_time = (t1 - t0) * 1000 / n_iterations
    
    # Custo da atenção (Q @ K^T)
    Q = np.random.randn(1, 1, d_model).astype(np.float32)
    K_full = np.random.randn(1, seq_len + 1, d_model).astype(np.float32)
    
    t0 = time.perf_counter()
    for _ in range(n_iterations):
        _ = Q @ K_full.transpose(0, 2, 1) / np.sqrt(d_model)
    t1 = time.perf_counter()
    attention_time = (t1 - t0) * 1000 / n_iterations
    
    # Custo do softmax
    scores = np.random.randn(1, 1, seq_len + 1).astype(np.float32)
    t0 = time.perf_counter()
    for _ in range(n_iterations):
        scores_max = np.max(scores, axis=-1, keepdims=True)
        exp_scores = np.exp(scores - scores_max)
        _ = exp_scores / np.sum(exp_scores, axis=-1, keepdims=True)
    t1 = time.perf_counter()
    softmax_time = (t1 - t0) * 1000 / n_iterations
    
    print(f"  np.concatenate: {concat_time:.4f}ms")
    print(f"  Q @ K^T: {attention_time:.4f}ms")
    print(f"  Softmax: {softmax_time:.4f}ms")
    
    total = concat_time + attention_time + softmax_time
    print(f"\n  [DISTRIBUIÇÃO]")
    print(f"  concatenate: {concat_time/total*100:.1f}%")
    print(f"  atenção: {attention_time/total*100:.1f}%")
    print(f"  softmax: {softmax_time/total*100:.1f}%")
    
    return {
        'concatenate_ms': concat_time,
        'attention_ms': attention_time,
        'softmax_ms': softmax_time,
    }


def main():
    """Executa todos os benchmarks de inferência."""
    print("\n" + "=" * 70)
    print("🔬 BENCHMARK DE INFERÊNCIA: Micro-Transformer com KV Cache")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    # Benchmark 1: Custo do concatenate
    concat_results = benchmark_concatenate_cost()
    
    # Benchmark 2: Inferência token-a-token
    token_times = benchmark_inference_token_by_token()
    
    # Benchmark 3: Concatenate vs Atenção
    cost_breakdown = benchmark_concatenate_vs_attention()
    
    # Resumo final
    print("\n" + "=" * 70)
    print("[RESUMO FINAL E PRÓXIMOS PASSOS]")
    print("=" * 70)
    
    print("\n  Descobertas:")
    print(f"  1. np.concatenate custa {cost_breakdown['concatenate_ms']:.4f}ms por token")
    print(f"  2. Q @ K^T custa {cost_breakdown['attention_ms']:.4f}ms por token")
    print(f"  3. Softmax custa {cost_breakdown['softmax_ms']:.4f}ms por token")
    
    if cost_breakdown['concatenate_ms'] > cost_breakdown['attention_ms']:
        print("\n  ⚠ GARGALO PRINCIPAL: np.concatenate")
        print("     → Solução: Buffer Pool pré-alocado para KV Cache")
        print("     → Evita realocação de memória a cada token")
    else:
        print("\n  ⚠ GARGALO PRINCIPAL: Q @ K^T (atenção)")
        print("     → Solução: Delegar para C otimizado com SIMD")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
