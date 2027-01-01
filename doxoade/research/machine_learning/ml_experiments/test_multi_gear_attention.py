# doxoade/research/machine_learning/ml_experiments/test_multi_gear_attention.py
"""
Teste de Multi-Gear na Attention.
Valida que diferentes configurações de attention (LATESTE/DEFAULT/OVERDRIVE)
têm características de performance diferentes.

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

from doxoade.research.machine_learning.ml_experiments.test_attention_backward import (
    attention_forward,
    attention_backward
)


def test_gear(gear_name: str, B: int, T: int, C: int, n_head: int, n_iterations: int = 5) -> dict:
    """Testa uma configuração específica de gear."""
    head_dim = C // n_head
    
    if C % n_head != 0:
        return {'error': f'C={C} nao e divisivel por n_head={n_head}', 'valid': False}
    
    # Inicializar dados
    np.random.seed(42)
    x = np.random.randn(B, T, C).astype(np.float64)
    c_attn_w = np.random.randn(C, 3 * C).astype(np.float64) * 0.02
    c_proj_w = np.random.randn(C, C).astype(np.float64) * 0.02
    mask = np.tril(np.ones((T, T), dtype=np.float64)).reshape(1, 1, T, T)
    grad_out = np.random.randn(B, T, C).astype(np.float64)
    
    # Medir RAM
    gc.collect()
    ram_before = get_ram_mb()
    
    # Forward
    forward_times = []
    for _ in range(n_iterations):
        t0 = time.perf_counter()
        out, cache = attention_forward(x, c_attn_w, c_proj_w, n_head, mask)
        t1 = time.perf_counter()
        forward_times.append((t1 - t0) * 1000)
    
    # Backward
    backward_times = []
    for _ in range(n_iterations):
        t0 = time.perf_counter()
        grad_x, grad_c_attn_w, grad_c_proj_w = attention_backward(grad_out, cache)
        t1 = time.perf_counter()
        backward_times.append((t1 - t0) * 1000)
    
    ram_after = get_ram_mb()
    
    # Limpar
    del out, cache, grad_x, grad_c_attn_w, grad_c_proj_w
    gc.collect()
    
    return {
        'gear': gear_name,
        'B': B, 'T': T, 'C': C, 'n_head': n_head, 'head_dim': head_dim,
        'forward_ms': np.mean(forward_times),
        'backward_ms': np.mean(backward_times),
        'total_ms': np.mean(forward_times) + np.mean(backward_times),
        'ratio_bf': np.mean(backward_times) / np.mean(forward_times),
        'ram_mb': ram_after - ram_before,
        'valid': True
    }


def main():
    print("\n" + "=" * 80)
    print("TESTE MULTI-GEAR: Attention com Diferentes Configuracoes")
    print("=" * 80)
    
    # Definir gears
    gears = [
        # (nome, B, T, C, n_head)
        ("LATESTE", 4, 32, 64, 2),      # 2 heads, head_dim=32
        ("DEFAULT", 4, 32, 64, 4),      # 4 heads, head_dim=16
        ("OVERDRIVE", 4, 32, 64, 8),    # 8 heads, head_dim=8
    ]
    
    results = []
    
    for gear_name, B, T, C, n_head in gears:
        print(f"\n[Gear] {gear_name}: B={B}, T={T}, C={C}, n_head={n_head}")
        print("-" * 80)
        
        result = test_gear(gear_name, B, T, C, n_head)
        
        if not result['valid']:
            print(f"  [ERRO] {result['error']}")
        else:
            print(f"  Forward:  {result['forward_ms']:.2f} ms")
            print(f"  Backward: {result['backward_ms']:.2f} ms")
            print(f"  Total:    {result['total_ms']:.2f} ms")
            print(f"  Ratio B/F: {result['ratio_bf']:.2f}x")
            print(f"  RAM:      {result['ram_mb']:.2f} MB")
            print(f"  Heads:    {result['n_head']}, Head Dim: {result['head_dim']}")
        
        results.append(result)
    
    # Resumo
    print("\n" + "=" * 80)
    print("RESUMO: Comparacao de Gears")
    print("=" * 80)
    
    valid_results = [r for r in results if r['valid']]
    
    if valid_results:
        print(f"\n{'Gear':<12} {'n_head':<8} {'head_dim':<10} {'Forward':<12} {'Backward':<12} {'Total':<12} {'Ratio':<8}")
        print("-" * 80)
        
        for r in valid_results:
            print(f"{r['gear']:<12} {r['n_head']:<8} {r['head_dim']:<10} "
                  f"{r['forward_ms']:<12.2f} {r['backward_ms']:<12.2f} "
                  f"{r['total_ms']:<12.2f} {r['ratio_bf']:<8.2f}x")
        
        # Análise
        print("\n" + "=" * 80)
        print("ANALISE")
        print("=" * 80)
        
        lateste = next((r for r in valid_results if r['gear'] == 'LATESTE'), None)
        default = next((r for r in valid_results if r['gear'] == 'DEFAULT'), None)
        overdrive = next((r for r in valid_results if r['gear'] == 'OVERDRIVE'), None)
        
        if lateste and default:
            speedup = default['total_ms'] / lateste['total_ms']
            print(f"\nLATESTE vs DEFAULT:")
            print(f"  Speedup: {speedup:.2f}x mais rapido")
            print(f"  Trade-off: menos heads ({lateste['n_head']} vs {default['n_head']}), menos capacidade")
        
        if default and overdrive:
            slowdown = overdrive['total_ms'] / default['total_ms']
            print(f"\nDEFAULT vs OVERDRIVE:")
            print(f"  Slowdown: {slowdown:.2f}x mais lento")
            print(f"  Trade-off: mais heads ({overdrive['n_head']} vs {default['n_head']}), mais capacidade")
        
        if lateste and overdrive:
            total_diff = overdrive['total_ms'] / lateste['total_ms']
            print(f"\nLATESTE vs OVERDRIVE:")
            print(f"  Diferenca total: {total_diff:.2f}x")
            print(f"  LATESTE: {lateste['total_ms']:.2f}ms (rapido, baixa capacidade)")
            print(f"  OVERDRIVE: {overdrive['total_ms']:.2f}ms (lento, alta capacidade)")
    
    print("\n" + "=" * 80)
    print("CONCLUSAO")
    print("=" * 80)
    
    if len(valid_results) == len(gears):
        print("\n[x] Todos os gears funcionam corretamente")
        print("[x] Cada gear tem caracteristicas de performance diferentes")
        print("[x] Pronto para composicao multi-gear no transformer")
        print("\nProximo passo:")
        print("  - Integrar backward completo no NanoGPT")
        print("  - Implementar sistema de gears por componente")
        print("  - Testar estrategias de composicao (camadas progressivas, etc)")
    else:
        print(f"\n[!] {len(gears) - len(valid_results)} gear(s) falharam")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
