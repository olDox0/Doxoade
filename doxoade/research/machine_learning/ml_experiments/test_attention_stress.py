# doxoade/research/machine_learning/ml_experiments/test_attention_stress.py
"""
Teste de Estresse: Causal Self-Attention Backward.
Valida a Attention em condicoes reais antes de integrar ao NanoGPT.

Testa:
- Diferentes configuracoes (batch, seq_len, n_heads, d_model)
- Tempo de forward e backward
- Uso de RAM
- Estabilidade numerica (NaN/Inf)

Autor: Dionisio (Lab ML)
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
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    def get_ram_mb():
        return 0.0

# Importar funcoes do teste anterior
from doxoade.research.machine_learning.ml_experiments.test_attention_backward import (
    attention_forward,
    attention_backward
)


def test_attention_stress(
    B: int,
    T: int,
    C: int,
    n_head: int,
    n_iterations: int = 10
) -> dict:
    """
    Testa a Attention em uma configuracao especifica.
    
    Returns:
        dict com metricas de performance e estabilidade
    """
    head_dim = C // n_head
    
    # Verificar se C e divisivel por n_head
    if C % n_head != 0:
        return {
            'error': f'C={C} nao e divisivel por n_head={n_head}',
            'valid': False
        }
    
    # Inicializar dados
    np.random.seed(42)
    x = np.random.randn(B, T, C).astype(np.float64)
    c_attn_w = np.random.randn(C, 3 * C).astype(np.float64) * 0.02
    c_proj_w = np.random.randn(C, C).astype(np.float64) * 0.02
    
    # Mascara causal
    mask = np.tril(np.ones((T, T), dtype=np.float64)).reshape(1, 1, T, T)
    
    # Gradiente de saida
    grad_out = np.random.randn(B, T, C).astype(np.float64)
    
    # Medir RAM inicial
    gc.collect()
    ram_before = get_ram_mb()
    
    # Medir tempo de forward
    forward_times = []
    for _ in range(n_iterations):
        t0 = time.perf_counter()
        out, cache = attention_forward(x, c_attn_w, c_proj_w, n_head, mask)
        t1 = time.perf_counter()
        forward_times.append((t1 - t0) * 1000)  # ms
    
    # Medir tempo de backward
    backward_times = []
    for _ in range(n_iterations):
        t0 = time.perf_counter()
        grad_x, grad_c_attn_w, grad_c_proj_w = attention_backward(grad_out, cache)
        t1 = time.perf_counter()
        backward_times.append((t1 - t0) * 1000)  # ms
    
    # Medir RAM final
    ram_after = get_ram_mb()
    
    # Verificar estabilidade numerica
    has_nan_inf = (
        np.any(np.isnan(out)) or np.any(np.isinf(out)) or
        np.any(np.isnan(grad_x)) or np.any(np.isinf(grad_x)) or
        np.any(np.isnan(grad_c_attn_w)) or np.any(np.isinf(grad_c_attn_w)) or
        np.any(np.isnan(grad_c_proj_w)) or np.any(np.isinf(grad_c_proj_w))
    )
    
    # Calcular normas dos gradientes
    grad_x_norm = np.linalg.norm(grad_x)
    grad_c_attn_w_norm = np.linalg.norm(grad_c_attn_w)
    grad_c_proj_w_norm = np.linalg.norm(grad_c_proj_w)
    
    # Limpar memoria
    del out, cache, grad_x, grad_c_attn_w, grad_c_proj_w
    gc.collect()
    
    return {
        'B': B,
        'T': T,
        'C': C,
        'n_head': n_head,
        'head_dim': head_dim,
        'forward_time_ms': np.mean(forward_times),
        'forward_std_ms': np.std(forward_times),
        'backward_time_ms': np.mean(backward_times),
        'backward_std_ms': np.std(backward_times),
        'total_time_ms': np.mean(forward_times) + np.mean(backward_times),
        'ram_delta_mb': ram_after - ram_before,
        'ram_peak_mb': ram_after,
        'has_nan_inf': has_nan_inf,
        'grad_x_norm': grad_x_norm,
        'grad_c_attn_w_norm': grad_c_attn_w_norm,
        'grad_c_proj_w_norm': grad_c_proj_w_norm,
        'valid': not has_nan_inf and grad_x_norm > 0
    }


def run_stress_tests():
    """Executa testes de estresse em diferentes configuracoes."""
    print("\n" + "=" * 80)
    print("TESTE DE ESTRESSE: Causal Self-Attention")
    print("=" * 80)
    
    # Configuracoes para testar
    configs = [
        # (B, T, C, n_head, descricao)
        (2, 16, 32, 4, "Pequeno"),
        (4, 32, 64, 4, "Medio"),
        (8, 64, 128, 8, "Grande"),
        (16, 128, 256, 8, "Muito Grande"),
        (2, 256, 512, 16, "Sequencia Longa"),
        (32, 64, 512, 16, "Batch Grande"),
    ]
    
    results = []
    
    for B, T, C, n_head, desc in configs:
        print(f"\n[Config] {desc}: B={B}, T={T}, C={C}, n_head={n_head}")
        print("-" * 80)
        
        result = test_attention_stress(B, T, C, n_head, n_iterations=5)
        
        if not result['valid']:
            if 'error' in result:
                print(f"  [ERRO] {result['error']}")
            else:
                print(f"  [ERRO] NaN/Inf detectado nos gradientes!")
        else:
            print(f"  Forward:  {result['forward_time_ms']:.2f} +/- {result['forward_std_ms']:.2f} ms")
            print(f"  Backward: {result['backward_time_ms']:.2f} +/- {result['backward_std_ms']:.2f} ms")
            print(f"  Total:    {result['total_time_ms']:.2f} ms")
            print(f"  RAM:      {result['ram_delta_mb']:.2f} MB (peak: {result['ram_peak_mb']:.1f} MB)")
            print(f"  Grad norms:")
            print(f"    grad_x:         {result['grad_x_norm']:.4f}")
            print(f"    grad_c_attn_w:  {result['grad_c_attn_w_norm']:.4f}")
            print(f"    grad_c_proj_w:  {result['grad_c_proj_w_norm']:.4f}")
        
        results.append((desc, result))
    
    # Resumo final
    print("\n" + "=" * 80)
    print("RESUMO")
    print("=" * 80)
    
    valid_configs = [(desc, r) for desc, r in results if r.get('valid', False)]
    invalid_configs = [(desc, r) for desc, r in results if not r.get('valid', False)]
    
    print(f"\nConfiguracoes validas: {len(valid_configs)}/{len(results)}")
    
    if valid_configs:
        print("\n[Performance]")
        print(f"{'Config':<20} {'Forward (ms)':<15} {'Backward (ms)':<15} {'Total (ms)':<15} {'RAM (MB)':<10}")
        print("-" * 80)
        for desc, r in valid_configs:
            print(f"{desc:<20} {r['forward_time_ms']:<15.2f} {r['backward_time_ms']:<15.2f} "
                  f"{r['total_time_ms']:<15.2f} {r['ram_delta_mb']:<10.2f}")
    
    if invalid_configs:
        print("\n[Configuracoes com Erro]")
        for desc, r in invalid_configs:
            if 'error' in r:
                print(f"  {desc}: {r['error']}")
            else:
                print(f"  {desc}: NaN/Inf detectado")
    
    # Analise
    print("\n" + "=" * 80)
    print("ANALISE")
    print("=" * 80)
    
    if valid_configs:
        # Verificar se backward e mais lento que forward
        avg_forward = np.mean([r['forward_time_ms'] for _, r in valid_configs])
        avg_backward = np.mean([r['backward_time_ms'] for _, r in valid_configs])
        ratio = avg_backward / avg_forward
        
        print(f"\nRatio backward/forward: {ratio:.2f}x")
        if ratio > 2.0:
            print("  [ATENCAO] Backward e muito mais lento que forward")
            print("  Isso e esperado em implementacoes NumPy (sem otimizacao)")
        elif ratio > 1.5:
            print("  [OK] Backward e moderadamente mais lento que forward")
        else:
            print("  [EXCELENTE] Backward tem performance similar ao forward")
        
        # Verificar uso de RAM
        max_ram = max([r['ram_peak_mb'] for _, r in valid_configs])
        print(f"\nRAM maxima utilizada: {max_ram:.1f} MB")
        if max_ram > 1000:
            print("  [ATENCAO] Uso de RAM elevado (>1GB)")
            print("  Considere reduzir batch_size ou seq_len em producao")
        else:
            print("  [OK] Uso de RAM dentro do esperado")
    
    print("\n" + "=" * 80)
    print("CONCLUSAO")
    print("=" * 80)
    
    if len(valid_configs) == len(results):
        print("\n[x] Todos os testes passaram!")
        print("[x] Attention backward esta estavel em diferentes configuracoes")
        print("[x] Pronto para integracao ao NanoGPT")
    else:
        print(f"\n[!] {len(invalid_configs)} configuracao(oes) falharam")
        print("[!] Investigar antes de integrar ao NanoGPT")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_stress_tests()
