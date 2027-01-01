# doxoade/research/machine_learning/ml_experiments/exp_stress_limits.py
"""
Teste de Estresse Progressivo: Encontrar Limites do Sistema.
Objetivo: Identificar pontos de ruptura em cada dimensão (d_model, n_layers,
batch_size, seq_len) antes de produção.

Estratégia:
  - Escalonar cada dimensão separadamente
  - Monitorar CPU e RAM em tempo real
  - Detectar automaticamente ponto de ruptura
  - Parar quando tempo > 100ms/token ou RAM > 500MB

Autor: Dionísio (Lab ML)
Data: 2026-12-31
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
    PROCESS = psutil.Process()
    def get_ram_mb():
        return PROCESS.memory_info().rss / 1024 / 1024
    def get_cpu_percent():
        return PROCESS.cpu_percent(interval=None)
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    def get_ram_mb():
        return 0.0
    def get_cpu_percent():
        return 0.0

from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import MicroTransformer


# Limites de segurança
MAX_TIME_MS = 100.0  # Parar se tempo/token > 100ms
MAX_RAM_MB = 500.0   # Parar se RAM > 500MB
MAX_CPU_PERCENT = 95.0  # Alerta se CPU > 95%


def run_stress_test(
    d_model: int,
    d_ff: int,
    n_layers: int,
    n_heads: int,
    batch_size: int,
    total_tokens: int = 200,
    warmup_tokens: int = 30
):
    """
    Executa um teste de estresse com monitoramento completo.
    Retorna estatísticas ou None se atingir limite.
    """
    # Verificar se d_model é divisível por n_heads
    if d_model % n_heads != 0:
        return {'error': f'd_model={d_model} não divisível por n_heads={n_heads}'}
    
    # Forçar GC antes
    gc.collect()
    ram_before = get_ram_mb()
    
    try:
        # Criar modelo
        model = MicroTransformer(d_model, d_ff, n_layers, n_heads)
        
        # Contar parâmetros
        n_params = 0
        for block in model.blocks:
            n_params += block.attention.W_q.size
            n_params += block.attention.W_k.size
            n_params += block.attention.W_v.size
            n_params += block.attention.W_o.size
            n_params += block.ffn.W1.size + block.ffn.b1.size
            n_params += block.ffn.W2.size + block.ffn.b2.size
        n_params_m = n_params / 1_000_000
        
        # Medir tempo por token
        times_per_token = []
        cpu_samples = []
        ram_samples = []
        
        # Primeiro token (sem cache)
        X = np.random.randn(batch_size, 1, d_model).astype(np.float32)
        
        # Criar caches vazios
        kv_caches = [{'K': np.zeros((batch_size, 0, d_model), dtype=np.float32),
                      'V': np.zeros((batch_size, 0, d_model), dtype=np.float32)}
                     for _ in range(n_layers)]
        
        # Iniciar monitoramento de CPU
        if HAS_PSUTIL:
            PROCESS.cpu_percent(interval=None)
        
        for token_idx in range(total_tokens):
            t0 = time.perf_counter()
            
            # Forward pass
            x_current = X
            for layer_idx, block in enumerate(model.blocks):
                attn_input = (x_current - np.mean(x_current, axis=-1, keepdims=True)) / \
                             (np.std(x_current, axis=-1, keepdims=True) + 1e-5)
                
                attn_out, new_cache = block.attention.forward(
                    attn_input, kv_cache=kv_caches[layer_idx]
                )
                kv_caches[layer_idx] = new_cache
                x_current = x_current + attn_out
                
                ffn_input = (x_current - np.mean(x_current, axis=-1, keepdims=True)) / \
                            (np.std(x_current, axis=-1, keepdims=True) + 1e-5)
                ffn_out = block.ffn.forward(ffn_input)
                x_current = x_current + ffn_out
            
            t1 = time.perf_counter()
            token_time_ms = (t1 - t0) * 1000
            times_per_token.append(token_time_ms)
            
            # Amostrar CPU/RAM a cada 10 tokens
            if token_idx % 10 == 0:
                if HAS_PSUTIL:
                    cpu_samples.append(PROCESS.cpu_percent(interval=None))
                ram_samples.append(get_ram_mb())
            
            # Verificar limites
            if token_idx > warmup_tokens and token_time_ms > MAX_TIME_MS:
                return {
                    'error': f'Tempo excedeu {MAX_TIME_MS}ms no token {token_idx}',
                    'n_params_m': n_params_m,
                    'partial_avg_ms': np.mean(times_per_token[warmup_tokens:]),
                }
            
            if get_ram_mb() > MAX_RAM_MB:
                return {
                    'error': f'RAM excedeu {MAX_RAM_MB}MB no token {token_idx}',
                    'n_params_m': n_params_m,
                    'partial_avg_ms': np.mean(times_per_token[warmup_tokens:]),
                }
        
        # Estatísticas finais
        times_arr = np.array(times_per_token[warmup_tokens:])
        ram_after = get_ram_mb()
        
        result = {
            'n_params_m': n_params_m,
            'avg_time_ms': times_arr.mean(),
            'std_time_ms': times_arr.std(),
            'p50_ms': np.percentile(times_arr, 50),
            'p95_ms': np.percentile(times_arr, 95),
            'p99_ms': np.percentile(times_arr, 99),
            'throughput': 1000 / times_arr.mean(),
            'ram_before_mb': ram_before,
            'ram_after_mb': ram_after,
            'ram_delta_mb': ram_after - ram_before,
            'ram_peak_mb': max(ram_samples) if ram_samples else ram_after,
            'cpu_avg_percent': np.mean(cpu_samples) if cpu_samples else 0.0,
            'cpu_peak_percent': max(cpu_samples) if cpu_samples else 0.0,
            'cache_final_mb': sum(c['K'].nbytes + c['V'].nbytes for c in kv_caches) / (1024*1024),
        }
        
        # Limpar
        del model, kv_caches, times_per_token
        gc.collect()
        
        return result
    
    except Exception as e:
        return {'error': str(e)}


def format_result(r, label=""):
    """Formata resultado para impressão."""
    if 'error' in r:
        return f"  {label:<25} ❌ ERRO: {r['error']}"
    
    return (f"  {label:<25} ✅ {r['avg_time_ms']:6.2f}ms ±{r['std_time_ms']:.2f} "
            f"| {r['throughput']:6.1f} tok/s | "
            f"RAM: {r['ram_delta_mb']:.1f}MB (peak {r['ram_peak_mb']:.1f}MB) | "
            f"CPU: {r['cpu_avg_percent']:.0f}% (peak {r['cpu_peak_percent']:.0f}%) | "
            f"{r['n_params_m']:.3f}M params")


def stress_d_model():
    """Escala d_model mantendo outros parâmetros fixos."""
    print("\n" + "=" * 70)
    print("🔥 ESTRESSE 1: Escalando d_model (n_heads=4, n_layers=2, batch=2)")
    print("=" * 70)
    
    d_models = [32, 64, 128, 256, 512]
    results = []
    
    for d_model in d_models:
        label = f"d_model={d_model}"
        print(f"\n  Testando {label}...")
        
        r = run_stress_test(
            d_model=d_model,
            d_ff=d_model * 2,
            n_layers=2,
            n_heads=4,
            batch_size=2,
            total_tokens=200,
            warmup_tokens=30
        )
        
        print(format_result(r, label))
        results.append((d_model, r))
        
        if 'error' in r:
            print(f"  ⚠️  Limite atingido em d_model={d_model}")
            break
    
    return results


def stress_n_layers():
    """Escala n_layers mantendo outros parâmetros fixos."""
    print("\n" + "=" * 70)
    print("🔥 ESTRESSE 2: Escalando n_layers (d_model=32, n_heads=4, batch=2)")
    print("=" * 70)
    
    n_layers_list = [2, 4, 8, 16, 32]
    results = []
    
    for n_layers in n_layers_list:
        label = f"n_layers={n_layers}"
        print(f"\n  Testando {label}...")
        
        r = run_stress_test(
            d_model=32,
            d_ff=64,
            n_layers=n_layers,
            n_heads=4,
            batch_size=2,
            total_tokens=200,
            warmup_tokens=30
        )
        
        print(format_result(r, label))
        results.append((n_layers, r))
        
        if 'error' in r:
            print(f"  ⚠️  Limite atingido em n_layers={n_layers}")
            break
    
    return results


def stress_batch_size():
    """Escala batch_size mantendo outros parâmetros fixos."""
    print("\n" + "=" * 70)
    print("🔥 ESTRESSE 3: Escalando batch_size (d_model=32, n_layers=2, n_heads=4)")
    print("=" * 70)
    
    batch_sizes = [2, 4, 8, 16, 32, 64]
    results = []
    
    for batch_size in batch_sizes:
        label = f"batch_size={batch_size}"
        print(f"\n  Testando {label}...")
        
        r = run_stress_test(
            d_model=32,
            d_ff=64,
            n_layers=2,
            n_heads=4,
            batch_size=batch_size,
            total_tokens=200,
            warmup_tokens=30
        )
        
        print(format_result(r, label))
        results.append((batch_size, r))
        
        if 'error' in r:
            print(f"  ⚠️  Limite atingido em batch_size={batch_size}")
            break
    
    return results


def stress_seq_len():
    """Escala seq_len mantendo outros parâmetros fixos."""
    print("\n" + "=" * 70)
    print("🔥 ESTRESSE 4: Escalando seq_len (d_model=32, n_layers=2, n_heads=4, batch=2)")
    print("=" * 70)
    
    seq_lens = [64, 128, 256, 512, 1024, 2048]
    results = []
    
    for seq_len in seq_lens:
        label = f"seq_len={seq_len}"
        print(f"\n  Testando {label}...")
        
        r = run_stress_test(
            d_model=32,
            d_ff=64,
            n_layers=2,
            n_heads=4,
            batch_size=2,
            total_tokens=seq_len,  # Gerar seq_len tokens
            warmup_tokens=min(30, seq_len // 4)
        )
        
        print(format_result(r, label))
        results.append((seq_len, r))
        
        if 'error' in r:
            print(f"  ⚠️  Limite atingido em seq_len={seq_len}")
            break
    
    return results


def analyze_limits(all_results):
    """Analisa todos os resultados e identifica limites."""
    print("\n" + "=" * 70)
    print("📊 ANÁLISE DE LIMITES")
    print("=" * 70)
    
    for test_name, results in all_results.items():
        print(f"\n  [{test_name}]")
        
        # Encontrar último resultado bem-sucedido
        successful = [(x, r) for x, r in results if 'error' not in r]
        failed = [(x, r) for x, r in results if 'error' in r]
        
        if successful:
            last_ok = successful[-1]
            print(f"    ✅ Último sucesso: {last_ok[0]} "
                  f"(tempo={last_ok[1]['avg_time_ms']:.2f}ms, "
                  f"RAM peak={last_ok[1]['ram_peak_mb']:.1f}MB)")
        
        if failed:
            first_fail = failed[0]
            print(f"    ❌ Primeiro erro: {first_fail[0]} → {first_fail[1]['error']}")
        
        # Detectar padrão de crescimento
        if len(successful) >= 2:
            first = successful[0][1]
            last = successful[-1][1]
            time_growth = last['avg_time_ms'] / first['avg_time_ms']
            ram_growth = last['ram_peak_mb'] / first['ram_peak_mb']
            
            print(f"    📈 Crescimento: tempo {time_growth:.2f}x, RAM {ram_growth:.2f}x")


def main():
    """Executa todos os testes de estresse."""
    print("\n" + "=" * 70)
    print("🚀 TESTE DE ESTRESSE PROGRESSIVO: Encontrando Limites")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    print(f"  CPU cores: {psutil.cpu_count() if HAS_PSUTIL else 'N/A'}")
    print(f"  Limites de segurança:")
    print(f"    - Tempo/token: {MAX_TIME_MS}ms")
    print(f"    - RAM: {MAX_RAM_MB}MB")
    print(f"    - CPU: {MAX_CPU_PERCENT}%")
    
    all_results = {}
    
    # Teste 1: d_model
    all_results['d_model'] = stress_d_model()
    
    # Teste 2: n_layers
    all_results['n_layers'] = stress_n_layers()
    
    # Teste 3: batch_size
    all_results['batch_size'] = stress_batch_size()
    
    # Teste 4: seq_len
    all_results['seq_len'] = stress_seq_len()
    
    # Análise final
    analyze_limits(all_results)
    
    print("\n" + "=" * 70)
    print("[RECOMENDAÇÕES PARA PRODUÇÃO]")
    print("=" * 70)
    print("  1. Usar config abaixo dos limites detectados")
    print("  2. Monitorar RAM peak (não média) - picos podem crashar")
    print("  3. Se RAM > 1GB, considerar Buffer Pool para KV Cache")
    print("  4. Se CPU > 80% constante, considerar STRAP Python")
    print("  5. Para sequências > 512 tokens, otimizar KV Cache")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
