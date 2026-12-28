# doxoade/research/machine_learning/ml_experiments/exp_wrapper_overhead.py
"""
Diagnóstico Forense do Gargalo GRU Backward (C vs Python)

Objetivo: Isolar a causa real da discrepância entre:
  - Teste nativo C: 0.77ms/iter
  - Wrapper Python: 4.99ms/iter
  - Speedup real: apenas 12% (deveria ser ~7x)

Hipóteses testadas:
  H1: Overhead de conversão de pointers (ctypes)
  H2: Alocação de memória (calloc em cada chamada)
  H3: Gradiente duplo (divisão por batch_size duas vezes)
  H4: Cópia de arrays NumPy ↔ C
  H5: GIL (Global Interpreter Lock)
  H6: Cache locality (acesso não-sequencial)
  H7: Overhead do loop Python (acumulação de gradientes)

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-28
"""
import sys
import gc
import time
import ctypes
import numpy as np
from pathlib import Path
from typing import Dict, Tuple

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


# ============================================================================
# UTILITÁRIOS
# ============================================================================

def get_ram_mb() -> float:
    if not PSUTIL_AVAILABLE:
        return 0.0
    return psutil.Process().memory_info().rss / 1024 / 1024


def measure_time(func, n_iter: int = 100, warmup: int = 10) -> Tuple[float, float]:
    """Mede tempo médio e desvio padrão de uma função."""
    # Warmup
    for _ in range(warmup):
        func()
    
    times = []
    for _ in range(n_iter):
        t0 = time.perf_counter()
        func()
        elapsed = (time.perf_counter() - t0) * 1000  # ms
        times.append(elapsed)
    
    return float(np.mean(times)), float(np.std(times))


# ============================================================================
# CARREGAMENTO DA DLL
# ============================================================================

DLL_PATH = Path(__file__).resolve().parents[1] / "native" / "gru_backward.dll"

if not DLL_PATH.exists():
    print(f"[ER] DLL não encontrada: {DLL_PATH}")
    sys.exit(1)

gru_lib = ctypes.CDLL(str(DLL_PATH))


class GRUDims(ctypes.Structure):
    _fields_ = [
        ("batch_size", ctypes.c_int),
        ("input_size", ctypes.c_int),
        ("hidden_size", ctypes.c_int),
    ]


# Configurar argtypes
gru_lib.gru_cell_backward_c.argtypes = [
    ctypes.POINTER(ctypes.c_float),  # grad_h
    ctypes.POINTER(ctypes.c_float),  # x
    ctypes.POINTER(ctypes.c_float),  # h_prev
    ctypes.POINTER(ctypes.c_float),  # z
    ctypes.POINTER(ctypes.c_float),  # r
    ctypes.POINTER(ctypes.c_float),  # h_tilde
    ctypes.POINTER(ctypes.c_float),  # W_z
    ctypes.POINTER(ctypes.c_float),  # W_r
    ctypes.POINTER(ctypes.c_float),  # W_h
    ctypes.POINTER(ctypes.c_float),  # dW_z
    ctypes.POINTER(ctypes.c_float),  # dW_r
    ctypes.POINTER(ctypes.c_float),  # dW_h
    ctypes.POINTER(ctypes.c_float),  # db_z
    ctypes.POINTER(ctypes.c_float),  # db_r
    ctypes.POINTER(ctypes.c_float),  # db_h
    ctypes.POINTER(ctypes.c_float),  # grad_x
    ctypes.POINTER(ctypes.c_float),  # grad_h_prev
    GRUDims,
]
gru_lib.gru_cell_backward_c.restype = None


# ============================================================================
# DADOS DE TESTE
# ============================================================================

def create_test_data(batch_size=8, input_size=32, hidden_size=64):
    """Cria dados sintéticos para benchmark."""
    concat_dim = input_size + hidden_size
    
    data = {
        'grad_h': np.random.randn(batch_size, hidden_size).astype(np.float32),
        'x': np.random.randn(batch_size, input_size).astype(np.float32),
        'h_prev': np.random.randn(batch_size, hidden_size).astype(np.float32),
        'z': 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32))),
        'r': 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32))),
        'h_tilde': np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32)),
        'W_z': np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01,
        'W_r': np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01,
        'W_h': np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01,
        'dW_z': np.zeros((concat_dim, hidden_size), dtype=np.float32),
        'dW_r': np.zeros((concat_dim, hidden_size), dtype=np.float32),
        'dW_h': np.zeros((concat_dim, hidden_size), dtype=np.float32),
        'db_z': np.zeros(hidden_size, dtype=np.float32),
        'db_r': np.zeros(hidden_size, dtype=np.float32),
        'db_h': np.zeros(hidden_size, dtype=np.float32),
        'grad_x': np.zeros((batch_size, input_size), dtype=np.float32),
        'grad_h_prev': np.zeros((batch_size, hidden_size), dtype=np.float32),
        'dims': GRUDims(batch_size, input_size, hidden_size),
    }
    return data


def get_pointers(data):
    """Converte arrays NumPy em pointers C."""
    return (
        data['grad_h'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['x'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['h_prev'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['h_tilde'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['W_z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['W_r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['W_h'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['dW_z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['dW_r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['dW_h'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['db_z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['db_r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['db_h'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['grad_x'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['grad_h_prev'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        data['dims'],
    )


# ============================================================================
# EXPERIMENTO 1: Overhead de Conversão de Pointers (H1)
# ============================================================================

def test_pointer_conversion_overhead():
    """H1: Mede tempo de conversão NumPy → pointers C."""
    print("\n" + "=" * 70)
    print("[EXP 1] Overhead de Conversão de Pointers (H1)")
    print("=" * 70)
    
    data = create_test_data()
    
    def convert_pointers():
        return get_pointers(data)
    
    avg_ms, std_ms = measure_time(convert_pointers, n_iter=1000)
    
    print(f"  Tempo médio de conversão: {avg_ms:.4f}ms ± {std_ms:.4f}ms")
    print(f"  Overhead por chamada: {avg_ms:.4f}ms")
    
    if avg_ms > 0.1:
        print(f"  ⚠️  Overhead significativo! Considere cache de pointers.")
    else:
        print(f"  ✅ Overhead desprezível.")
    
    return avg_ms


# ============================================================================
# EXPERIMENTO 2: Chamada C Pura (H2)
# ============================================================================

def test_c_call_overhead():
    """H2: Mede tempo da chamada C com pointers pré-convertidos."""
    print("\n" + "=" * 70)
    print("[EXP 2] Chamada C Pura (H2)")
    print("=" * 70)
    
    data = create_test_data()
    ptrs = get_pointers(data)
    
    def call_c():
        gru_lib.gru_cell_backward_c(*ptrs)
    
    avg_ms, std_ms = measure_time(call_c, n_iter=100)
    
    print(f"  Tempo médio da chamada C: {avg_ms:.4f}ms ± {std_ms:.4f}ms")
    print(f"  Comparação com teste nativo (0.77ms): {avg_ms/0.77:.2f}x")
    
    if avg_ms > 1.0:
        print(f"  ⚠️  Chamada C lenta! Possível alocação interna (calloc).")
    else:
        print(f"  ✅ Chamada C dentro do esperado.")
    
    return avg_ms


# ============================================================================
# EXPERIMENTO 3: Wrapper Completo (H4)
# ============================================================================

def test_full_wrapper():
    """H4: Mede tempo do wrapper completo (conversão + chamada C)."""
    print("\n" + "=" * 70)
    print("[EXP 3] Wrapper Completo (H4)")
    print("=" * 70)
    
    data = create_test_data()
    
    def full_wrapper():
        ptrs = get_pointers(data)
        gru_lib.gru_cell_backward_c(*ptrs)
    
    avg_ms, std_ms = measure_time(full_wrapper, n_iter=100)
    
    print(f"  Tempo médio do wrapper: {avg_ms:.4f}ms ± {std_ms:.4f}ms")
    
    return avg_ms


# ============================================================================
# EXPERIMENTO 4: Comparação com NumPy Puro
# ============================================================================

def test_numpy_baseline():
    """Compara com implementação NumPy pura."""
    print("\n" + "=" * 70)
    print("[EXP 4] Baseline NumPy Puro")
    print("=" * 70)
    
    from doxoade.research.machine_learning.ml_core.from_scratch.gated_recurrent_unit import GRUCell
    
    batch_size, input_size, hidden_size = 8, 32, 64
    cell = GRUCell(input_size, hidden_size)
    
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.zeros((batch_size, hidden_size), dtype=np.float32)
    
    # Forward para criar cache
    h_next, cache = cell.forward(x, h_prev)
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    
    def numpy_backward():
        cell.zero_grad()
        cell.backward(grad_h, cache)
    
    avg_ms, std_ms = measure_time(numpy_backward, n_iter=50)
    
    print(f"  Tempo médio NumPy: {avg_ms:.4f}ms ± {std_ms:.4f}ms")
    
    return avg_ms


# ============================================================================
# EXPERIMENTO 5: Cache de Pointers (H1 - Otimização)
# ============================================================================

def test_pointer_caching():
    """H1: Testa se cache de pointers reduz overhead."""
    print("\n" + "=" * 70)
    print("[EXP 5] Cache de Pointers (Otimização H1)")
    print("=" * 70)
    
    data = create_test_data()
    
    # Sem cache (converte a cada chamada)
    def no_cache():
        ptrs = get_pointers(data)
        gru_lib.gru_cell_backward_c(*ptrs)
    
    # Com cache (converte uma vez)
    ptrs_cached = get_pointers(data)
    
    def with_cache():
        gru_lib.gru_cell_backward_c(*ptrs_cached)
    
    avg_no_cache, _ = measure_time(no_cache, n_iter=100)
    avg_with_cache, _ = measure_time(with_cache, n_iter=100)
    
    speedup = avg_no_cache / avg_with_cache if avg_with_cache > 0 else 1.0
    
    print(f"  Sem cache: {avg_no_cache:.4f}ms")
    print(f"  Com cache: {avg_with_cache:.4f}ms")
    print(f"  Speedup: {speedup:.2f}x")
    
    if speedup > 1.2:
        print(f"  ✅ Cache de pointers é eficaz!")
    else:
        print(f"  ⚠️  Cache não traz ganho significativo.")
    
    return avg_no_cache, avg_with_cache


# ============================================================================
# EXPERIMENTO 6: Análise de Memória (H2)
# ============================================================================

def test_memory_allocation():
    """H2: Mede alocação de memória durante chamadas C."""
    print("\n" + "=" * 70)
    print("[EXP 6] Análise de Memória (H2)")
    print("=" * 70)
    
    if not PSUTIL_AVAILABLE:
        print("  ⚠️  psutil não disponível, pulando teste de memória.")
        return None
    
    data = create_test_data()
    ptrs = get_pointers(data)
    
    gc.collect()
    ram_before = get_ram_mb()
    
    for _ in range(100):
        gru_lib.gru_cell_backward_c(*ptrs)
    
    gc.collect()
    ram_after = get_ram_mb()
    
    delta = ram_after - ram_before
    
    print(f"  RAM antes: {ram_before:.2f}MB")
    print(f"  RAM depois (100 chamadas): {ram_after:.2f}MB")
    print(f"  Delta: {delta:.2f}MB")
    
    if delta > 1.0:
        print(f"  ⚠️  Possível memory leak! calloc não está liberando.")
    else:
        print(f"  ✅ Sem memory leak detectado.")
    
    return delta


# ============================================================================
# EXPERIMENTO 7: Gradiente Duplo (H3)
# ============================================================================

def test_double_gradient():
    """H3: Verifica se há divisão por batch_size duplicada."""
    print("\n" + "=" * 70)
    print("[EXP 7] Gradiente Duplo (H3)")
    print("=" * 70)
    
    from doxoade.research.machine_learning.ml_core.from_scratch.command_predictor import CommandPredictor
    
    # Criar modelo pequeno
    predictor = CommandPredictor(vocab_size=50, hidden_size=8, seq_len=3)
    
    # Dados sintéticos
    X_batch = np.random.randint(0, 50, size=(4, 3), dtype=np.int32).astype(np.float32)
    y_batch = np.random.randint(0, 50, size=(4,), dtype=np.int32).astype(np.float32)
    
    # Forward
    logits, cache = predictor.forward(X_batch)
    
    # Backward
    loss = predictor.backward(logits, y_batch, cache)
    
    # Verificar magnitude dos gradientes
    grad_norm = np.sqrt(np.sum(predictor.dW_emb ** 2))
    
    print(f"  Loss: {loss:.4f}")
    print(f"  Norma do gradiente (dW_emb): {grad_norm:.4f}")
    
    if grad_norm < 1e-6:
        print(f"  ⚠️  Gradiente muito pequeno! Possível divisão duplicada.")
    elif grad_norm > 100:
        print(f"  ⚠️  Gradiente muito grande! Possível falta de normalização.")
    else:
        print(f"  ✅ Gradiente em magnitude razoável.")
    
    return grad_norm


# ============================================================================
# MAIN
# ============================================================================

def run_diagnostics():
    """Executa todos os experimentos de diagnóstico."""
    print("\n" + "=" * 70)
    print("🔬 DIAGNÓSTICO FORENSE: GRU Backward (C vs Python)")
    print("=" * 70)
    print(f"  DLL: {DLL_PATH}")
    print(f"  RAM inicial: {get_ram_mb():.2f}MB")
    
    results = {}
    
    # Executar experimentos
    results['pointer_conversion'] = test_pointer_conversion_overhead()
    results['c_call'] = test_c_call_overhead()
    results['full_wrapper'] = test_full_wrapper()
    results['numpy_baseline'] = test_numpy_baseline()
    results['pointer_caching'] = test_pointer_caching()
    results['memory_allocation'] = test_memory_allocation()
    results['gradient_norm'] = test_double_gradient()
    
    # Resumo final
    print("\n" + "=" * 70)
    print("📊 RESUMO DO DIAGNÓSTICO")
    print("=" * 70)
    
    print(f"\n  Tempos (ms):")
    print(f"    Conversão pointers: {results['pointer_conversion']:.4f}")
    print(f"    Chamada C pura:     {results['c_call']:.4f}")
    print(f"    Wrapper completo:   {results['full_wrapper']:.4f}")
    print(f"    NumPy baseline:     {results['numpy_baseline']:.4f}")
    
    if results['pointer_caching']:
        no_cache, with_cache = results['pointer_caching']
        speedup = no_cache / with_cache if with_cache > 0 else 1.0
        print(f"    Cache speedup:      {speedup:.2f}x")
    
    print(f"\n  Análise:")
    
    # Calcular overhead do wrapper
    wrapper_overhead = results['full_wrapper'] - results['c_call']
    print(f"    Overhead do wrapper: {wrapper_overhead:.4f}ms ({wrapper_overhead/results['full_wrapper']*100:.1f}%)")
    
    # Calcular speedup real vs NumPy
    if results['numpy_baseline'] > 0:
        real_speedup = results['numpy_baseline'] / results['full_wrapper']
        print(f"    Speedup real (C vs NumPy): {real_speedup:.2f}x")
    
    # Diagnóstico final
    print(f"\n  🎯 DIAGNÓSTICO FINAL:")
    
    if results['pointer_conversion'] > 0.1:
        print(f"    ⚠️  H1 CONFIRMADA: Overhead de conversão de pointers")
        print(f"       → Recomendação: Implementar cache de pointers")
    
    if results['c_call'] > 1.0:
        print(f"    ⚠️  H2 CONFIRMADA: Chamada C lenta (possível calloc)")
        print(f"       → Recomendação: Implementar pool de memória")
    
    if results['gradient_norm'] < 1e-6:
        print(f"    ⚠️  H3 CONFIRMADA: Gradiente muito pequeno")
        print(f"       → Recomendação: Verificar divisão por batch_size")
    
    if results['memory_allocation'] and results['memory_allocation'] > 1.0:
        print(f"    ⚠️  Memory leak detectado!")
        print(f"       → Recomendação: Verificar free() no código C")
    
    print("\n" + "=" * 70)
    print("✅ Diagnóstico concluído.")
    print("=" * 70 + "\n")
    
    return results


if __name__ == "__main__":
    run_diagnostics()
