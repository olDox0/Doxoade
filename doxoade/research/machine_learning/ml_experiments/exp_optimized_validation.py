# doxoade/research/machine_learning/ml_experiments/exp_optimized_validation.py
"""
Validação da DLL gru_backward_optimized.dll (Memory Arena + Loop Reordering)
Objetivo: Validar correção numérica e performance vs NumPy puro
"""
import sys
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
    class MockProcess:
        def memory_info(self):
            class Info:
                rss = 0
            return Info()
    class MockPsutil:
        @staticmethod
        def Process():
            return MockProcess()
    psutil = MockPsutil()


# ============================================================================
# UTILITÁRIOS
# ============================================================================

def get_ram_mb() -> float:
    """Retorna RAM atual em MB."""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024


# ============================================================================
# CARREGAMENTO DA DLL OTIMIZADA
# ============================================================================

DLL_PATH = Path(__file__).resolve().parents[1] / "native" / "gru_backward_optimized.dll"

if not DLL_PATH.exists():
    print(f"[ER] DLL otimizada não encontrada: {DLL_PATH}")
    print("[INFO] Compile primeiro: doxoade metal build --target gru_backward_optimized")
    sys.exit(1)

opt_lib = ctypes.CDLL(str(DLL_PATH))


# ============================================================================
# ESTRUTURAS C
# ============================================================================

class GRUDims(ctypes.Structure):
    _fields_ = [
        ("batch_size", ctypes.c_int),
        ("input_size", ctypes.c_int),
        ("hidden_size", ctypes.c_int),
    ]


class GRUWorkspace(ctypes.Structure):
    _fields_ = [
        ("grad_z", ctypes.POINTER(ctypes.c_float)),
        ("grad_h_tilde", ctypes.POINTER(ctypes.c_float)),
        ("grad_r", ctypes.POINTER(ctypes.c_float)),
        ("grad_concat", ctypes.POINTER(ctypes.c_float)),
        ("grad_concat_h", ctypes.POINTER(ctypes.c_float)),
        ("concat_h", ctypes.POINTER(ctypes.c_float)),
        ("concat", ctypes.POINTER(ctypes.c_float)),
        ("is_initialized", ctypes.c_int),
        ("max_b", ctypes.c_size_t),
        ("max_h", ctypes.c_size_t),
        ("max_concat", ctypes.c_size_t),
    ]


# ============================================================================
# CONFIGURAÇÃO DA DLL
# ============================================================================

opt_lib.gru_init_workspace.argtypes = [
    ctypes.POINTER(GRUWorkspace),
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
]
opt_lib.gru_init_workspace.restype = None

opt_lib.gru_free_workspace.argtypes = [ctypes.POINTER(GRUWorkspace)]
opt_lib.gru_free_workspace.restype = None

opt_lib.gru_cell_backward_optimized.argtypes = [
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
    ctypes.POINTER(GRUWorkspace),
]
opt_lib.gru_cell_backward_optimized.restype = None


# ============================================================================
# IMPLEMENTAÇÃO NUMPY (REFERÊNCIA)
# ============================================================================

def sigmoid(x: np.ndarray) -> np.ndarray:
    """Sigmoid estável."""
    return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))


def backward_numpy(
    grad_h: np.ndarray,
    x: np.ndarray,
    h_prev: np.ndarray,
    z: np.ndarray,
    r: np.ndarray,
    h_tilde: np.ndarray,
    W_z: np.ndarray,
    W_r: np.ndarray,
    W_h: np.ndarray,
) -> Dict[str, np.ndarray]:
    """Backward pass em NumPy (referência)."""
    batch_size, hidden_size = grad_h.shape
    input_size = x.shape[1]
    concat_dim = input_size + hidden_size
    inv_batch = 1.0 / batch_size
    
    # Gradiente através de h_next
    grad_z = grad_h * (h_tilde - h_prev) * z * (1 - z)
    grad_h_tilde = grad_h * z * (1 - h_tilde ** 2)
    grad_h_prev_direct = grad_h * (1 - z)
    
    # Gradiente através de h_tilde
    concat_h = np.hstack([r * h_prev, x])
    grad_concat_h = grad_h_tilde @ W_h.T
    dW_h = concat_h.T @ grad_h_tilde * inv_batch
    db_h = np.mean(grad_h_tilde, axis=0)
    
    # Gradiente através de concat_h
    grad_r = grad_concat_h[:, :hidden_size] * h_prev * r * (1 - r)
    grad_h_prev_from_r = grad_concat_h[:, :hidden_size] * r
    grad_x_from_h = grad_concat_h[:, hidden_size:]
    
    # Gradiente através de r
    concat = np.hstack([h_prev, x])
    grad_concat_from_r = grad_r @ W_r.T
    dW_r = concat.T @ grad_r * inv_batch
    db_r = np.mean(grad_r, axis=0)
    
    # Gradiente através de z
    grad_concat_from_z = grad_z @ W_z.T
    dW_z = concat.T @ grad_z * inv_batch
    db_z = np.mean(grad_z, axis=0)
    
    # Gradientes finais
    grad_concat = grad_concat_from_r + grad_concat_from_z
    grad_x = grad_x_from_h + grad_concat[:, hidden_size:]
    grad_h_prev = grad_h_prev_direct + grad_h_prev_from_r + grad_concat[:, :hidden_size]
    
    return {
        'grad_x': grad_x,
        'grad_h_prev': grad_h_prev,
        'dW_z': dW_z, 'dW_r': dW_r, 'dW_h': dW_h,
        'db_z': db_z, 'db_r': db_r, 'db_h': db_h,
    }


# ============================================================================
# TESTE 1: VALIDAÇÃO NUMÉRICA (Optimized vs NumPy)
# ============================================================================

def test_numerical_accuracy():
    """Compara gradientes Optimized vs NumPy."""
    print("\n[TESTE 1] Validação Numérica (Optimized vs NumPy)")
    print("-" * 70)
    
    # Dimensões
    batch_size = 8
    input_size = 32
    hidden_size = 64
    concat_dim = input_size + hidden_size
    
    # Dados sintéticos
    np.random.seed(42)
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
    z = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32))
    r = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    # NumPy (referência)
    numpy_grads = backward_numpy(grad_h, x, h_prev, z, r, h_tilde, W_z, W_r, W_h)
    
    # Optimized
    ws = GRUWorkspace()
    opt_lib.gru_init_workspace(ctypes.byref(ws), batch_size, hidden_size, concat_dim)
    
    # Arrays de saída
    dW_z = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_r = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_h = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    db_z = np.zeros(hidden_size, dtype=np.float32)
    db_r = np.zeros(hidden_size, dtype=np.float32)
    db_h = np.zeros(hidden_size, dtype=np.float32)
    grad_x = np.zeros((batch_size, input_size), dtype=np.float32)
    grad_h_prev = np.zeros((batch_size, hidden_size), dtype=np.float32)
    
    # Dimensões
    dims = GRUDims(batch_size, input_size, hidden_size)
    
    # Chamada C
    opt_lib.gru_cell_backward_optimized(
        grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        h_tilde.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        W_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        W_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        W_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        grad_x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        grad_h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dims,
        ctypes.byref(ws)
    )
    
    # Comparar
    tolerance = 1e-4
    max_diff_dW_z = np.max(np.abs(dW_z - numpy_grads['dW_z']))
    max_diff_dW_r = np.max(np.abs(dW_r - numpy_grads['dW_r']))
    max_diff_dW_h = np.max(np.abs(dW_h - numpy_grads['dW_h']))
    max_diff_db_z = np.max(np.abs(db_z - numpy_grads['db_z']))
    max_diff_db_r = np.max(np.abs(db_r - numpy_grads['db_r']))
    max_diff_db_h = np.max(np.abs(db_h - numpy_grads['db_h']))
    
    print(f"  Max diff dW_z: {max_diff_dW_z:.2e}  {'✓' if max_diff_dW_z < tolerance else '✗'}")
    print(f"  Max diff dW_r: {max_diff_dW_r:.2e}  {'✓' if max_diff_dW_r < tolerance else '✗'}")
    print(f"  Max diff dW_h: {max_diff_dW_h:.2e}  {'✓' if max_diff_dW_h < tolerance else '✗'}")
    print(f"  Max diff db_z: {max_diff_db_z:.2e}  {'✓' if max_diff_db_z < tolerance else '✗'}")
    print(f"  Max diff db_r: {max_diff_db_r:.2e}  {'✓' if max_diff_db_r < tolerance else '✗'}")
    print(f"  Max diff db_h: {max_diff_db_h:.2e}  {'✓' if max_diff_db_h < tolerance else '✗'}")
    
    all_ok = all([
        max_diff_dW_z < tolerance,
        max_diff_dW_r < tolerance,
        max_diff_dW_h < tolerance,
        max_diff_db_z < tolerance,
        max_diff_db_r < tolerance,
        max_diff_db_h < tolerance,
    ])
    
    opt_lib.gru_free_workspace(ctypes.byref(ws))
    
    if all_ok:
        print("  ✅ Validação numérica passou")
    else:
        print("  ✗ Validação numérica falhou")
    
    return all_ok


# ============================================================================
# TESTE 2: PERFORMANCE
# ============================================================================

def test_performance():
    """Mede performance do Optimized."""
    print("\n[TESTE 2] Performance")
    print("-" * 70)
    
    # Dimensões
    batch_size = 8
    input_size = 32
    hidden_size = 64
    concat_dim = input_size + hidden_size
    n_iter = 100
    
    # Inicializar workspace
    ws = GRUWorkspace()
    opt_lib.gru_init_workspace(ctypes.byref(ws), batch_size, hidden_size, concat_dim)
    
    # Preparar dados
    np.random.seed(42)
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
    z = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32))
    r = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    dW_z = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_r = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_h = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    db_z = np.zeros(hidden_size, dtype=np.float32)
    db_r = np.zeros(hidden_size, dtype=np.float32)
    db_h = np.zeros(hidden_size, dtype=np.float32)
    grad_x = np.zeros((batch_size, input_size), dtype=np.float32)
    grad_h_prev = np.zeros((batch_size, hidden_size), dtype=np.float32)
    
    dims = GRUDims(batch_size, input_size, hidden_size)
    
    # Medir tempo
    t0 = time.perf_counter()
    for _ in range(n_iter):
        opt_lib.gru_cell_backward_optimized(
            grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            h_tilde.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            W_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            W_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            W_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            dW_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            dW_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            dW_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            db_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            db_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            db_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            grad_x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            grad_h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            dims,
            ctypes.byref(ws)
        )
    elapsed_ms = (time.perf_counter() - t0) * 1000
    
    latency = elapsed_ms / n_iter
    
    print(f"  Iterações: {n_iter}")
    print(f"  Tempo total: {elapsed_ms:.2f}ms")
    print(f"  Latência: {latency:.4f}ms/call")
    print(f"  RAM: {get_ram_mb():.1f}MB")
    
    opt_lib.gru_free_workspace(ctypes.byref(ws))
    
    if latency < 1.0:
        print("  ✅ Latência < 1ms (target atingido)")
    else:
        print("  ⚠ Latência > 1ms (target não atingido)")
    
    return latency < 1.0


# ============================================================================
# MAIN
# ============================================================================

def run_validation():
    """Executa validação completa do Optimized."""
    print("\n" + "=" * 70)
    print("🧪 VALIDAÇÃO: gru_backward_optimized.dll")
    print("=" * 70)
    print(f"  DLL: {DLL_PATH}")
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    results = {}
    
    # Teste 1: Validação numérica
    results['numerical'] = test_numerical_accuracy()
    
    # Teste 2: Performance
    results['performance'] = test_performance()
    
    # Resumo
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    print(f"  Validação numérica: {'✅' if results['numerical'] else '✗'}")
    print(f"  Performance: {'✅' if results['performance'] else '✗'}")
    
    if all(results.values()):
        print("\n✅ VALIDAÇÃO COMPLETA: Optimized pronto para integração")
    else:
        print("\n✗ VALIDAÇÃO FALHOU: revisar implementação")
    
    print("=" * 70 + "\n")
    
    return results


if __name__ == "__main__":
    run_validation()
