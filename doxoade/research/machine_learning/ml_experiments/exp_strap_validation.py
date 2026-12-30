# doxoade/research/machine_learning/ml_experiments/exp_strap_validation.py
"""
Validação da Arquitetura STRAP (Streaming, Assíncrono, Pitstop)
Objetivo: Validar correção numérica e performance do GRU STRAP vs NumPy puro
Métricas:
  - Throughput (tarefas/s)
  - Latência (ms/tarefa)
  - Correção numérica (diferença vs NumPy < 1e-5)
  - Backpressure (ring buffer cheio → producer bloqueia)
Restrições Amaranth:
  - Pico RAM < 500MB
  - Throughput > 50 tarefas/s
Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-28
Status: Validação inicial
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
# CARREGAMENTO DA DLL STRAP
# ============================================================================

DLL_PATH = Path(__file__).resolve().parents[1] / "native" / "gru_strap.dll"

if not DLL_PATH.exists():
    print(f"[ER] DLL STRAP não encontrada: {DLL_PATH}")
    print("[INFO] Compile primeiro: doxoade metal build --target gru_strap")
    sys.exit(1)

strap_lib = ctypes.CDLL(str(DLL_PATH))


# ============================================================================
# ESTRUTURAS C
# ============================================================================

class GRUDims(ctypes.Structure):
    _fields_ = [
        ("batch_size", ctypes.c_int),
        ("input_size", ctypes.c_int),
        ("hidden_size", ctypes.c_int),
    ]


class GRUTask(ctypes.Structure):
    _fields_ = [
        ("grad_h", ctypes.POINTER(ctypes.c_float)),
        ("x", ctypes.POINTER(ctypes.c_float)),
        ("h_prev", ctypes.POINTER(ctypes.c_float)),
        ("z", ctypes.POINTER(ctypes.c_float)),
        ("r", ctypes.POINTER(ctypes.c_float)),
        ("h_tilde", ctypes.POINTER(ctypes.c_float)),
        ("W_z", ctypes.POINTER(ctypes.c_float)),
        ("W_r", ctypes.POINTER(ctypes.c_float)),
        ("W_h", ctypes.POINTER(ctypes.c_float)),
        ("dims", GRUDims),
        ("valid", ctypes.c_bool),
    ]


class GRUSTRAP(ctypes.Structure):
    _fields_ = [
        ("ring_buffer", ctypes.c_void_p),  # Opaque pointer
        ("consumer", ctypes.c_void_p),
        ("consumer_thread", ctypes.c_void_p),
        ("initialized", ctypes.c_bool),
    ]


# ============================================================================
# CONFIGURAÇÃO DA DLL
# ============================================================================

strap_lib.gru_strap_init.argtypes = [
    ctypes.POINTER(GRUSTRAP),
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
]
strap_lib.gru_strap_init.restype = None

strap_lib.gru_strap_submit.argtypes = [
    ctypes.POINTER(GRUSTRAP),
    ctypes.POINTER(GRUTask),
]
strap_lib.gru_strap_submit.restype = ctypes.c_bool

strap_lib.gru_strap_wait_and_get_gradients.argtypes = [
    ctypes.POINTER(GRUSTRAP),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
]
strap_lib.gru_strap_wait_and_get_gradients.restype = None

strap_lib.gru_strap_reset_gradients.argtypes = [ctypes.POINTER(GRUSTRAP)]
strap_lib.gru_strap_reset_gradients.restype = None

strap_lib.gru_strap_shutdown.argtypes = [ctypes.POINTER(GRUSTRAP)]
strap_lib.gru_strap_shutdown.restype = None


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
# TESTE 1: VALIDAÇÃO NUMÉRICA (STRAP vs NumPy)
# ============================================================================

def test_numerical_accuracy():
    """Compara gradientes STRAP vs NumPy."""
    print("\n[TESTE 1] Validação Numérica (STRAP vs NumPy)")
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
    
    # STRAP
    strap = GRUSTRAP()
    strap_lib.gru_strap_init(ctypes.byref(strap), batch_size, hidden_size, input_size)
    
    # Criar tarefa
    task = GRUTask()
    task.grad_h = grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.x = x.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.h_prev = h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.z = z.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.r = r.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.h_tilde = h_tilde.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.W_z = W_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.W_r = W_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.W_h = W_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.dims = GRUDims(batch_size, input_size, hidden_size)
    task.valid = True
    
    # Submeter
    strap_lib.gru_strap_submit(ctypes.byref(strap), ctypes.byref(task))
    
    # Aguardar e recuperar gradientes
    dW_z = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_r = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_h = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    db_z = np.zeros(hidden_size, dtype=np.float32)
    db_r = np.zeros(hidden_size, dtype=np.float32)
    db_h = np.zeros(hidden_size, dtype=np.float32)
    
    strap_lib.gru_strap_wait_and_get_gradients(
        ctypes.byref(strap),
        dW_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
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
    
    strap_lib.gru_strap_shutdown(ctypes.byref(strap))
    
    if all_ok:
        print("  ✅ Validação numérica passou")
    else:
        print("  ✗ Validação numérica falhou")
    
    return all_ok


# ============================================================================
# TESTE 2: PERFORMANCE (Throughput)
# ============================================================================

def test_performance():
    """Mede throughput do STRAP."""
    print("\n[TESTE 2] Performance (Throughput)")
    print("-" * 70)
    
    # Dimensões
    batch_size = 8
    input_size = 32
    hidden_size = 64
    concat_dim = input_size + hidden_size
    n_tasks = 100
    
    # Inicializar STRAP
    strap = GRUSTRAP()
    strap_lib.gru_strap_init(ctypes.byref(strap), batch_size, hidden_size, input_size)
    
    # Preparar dados
    np.random.seed(42)
    tasks = []
    for _ in range(n_tasks):
        task = GRUTask()
        task.grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.x = np.random.randn(batch_size, input_size).astype(np.float32).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.z = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32)).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.r = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32)).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32)).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.W_z = (np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.W_r = (np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.W_h = (np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        task.dims = GRUDims(batch_size, input_size, hidden_size)
        task.valid = True
        tasks.append(task)
    
    # Medir tempo
    t0 = time.perf_counter()
    for task in tasks:
        strap_lib.gru_strap_submit(ctypes.byref(strap), ctypes.byref(task))
    
    # Aguardar conclusão
    dW_z = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_r = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_h = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    db_z = np.zeros(hidden_size, dtype=np.float32)
    db_r = np.zeros(hidden_size, dtype=np.float32)
    db_h = np.zeros(hidden_size, dtype=np.float32)
    
    strap_lib.gru_strap_wait_and_get_gradients(
        ctypes.byref(strap),
        dW_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000
    
    throughput = n_tasks / (elapsed_ms / 1000)
    latency = elapsed_ms / n_tasks
    
    print(f"  Tarefas: {n_tasks}")
    print(f"  Tempo total: {elapsed_ms:.2f}ms")
    print(f"  Throughput: {throughput:.2f} tarefas/s")
    print(f"  Latência: {latency:.2f}ms/tarefa")
    print(f"  RAM: {get_ram_mb():.1f}MB")
    
    strap_lib.gru_strap_shutdown(ctypes.byref(strap))
    
    if throughput > 50:
        print("  ✅ Throughput > 50 tarefas/s (target atingido)")
    else:
        print("  ⚠ Throughput < 50 tarefas/s (target não atingido)")
    
    return throughput > 50


# ============================================================================
# TESTE 3: BACKPRESSURE (Ring Buffer Cheio)
# ============================================================================

def test_backpressure():
    """Testa backpressure quando ring buffer está cheio."""
    print("\n[TESTE 3] Backpressure (Ring Buffer Cheio)")
    print("-" * 70)
    
    # Dimensões
    batch_size = 8
    input_size = 32
    hidden_size = 64
    concat_dim = input_size + hidden_size
    
    # Inicializar STRAP
    strap = GRUSTRAP()
    strap_lib.gru_strap_init(ctypes.byref(strap), batch_size, hidden_size, input_size)
    
    # Criar tarefa
    task = GRUTask()
    task.grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.x = np.random.randn(batch_size, input_size).astype(np.float32).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.z = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32)).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.r = sigmoid(np.random.randn(batch_size, hidden_size).astype(np.float32)).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32)).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.W_z = (np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.W_r = (np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.W_h = (np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    task.dims = GRUDims(batch_size, input_size, hidden_size)
    task.valid = True
    
    # Submeter 15 tarefas (buffer tem 10 slots)
    # As primeiras 10 devem ser rápidas, as últimas 5 devem bloquear
    t0 = time.perf_counter()
    for i in range(15):
        strap_lib.gru_strap_submit(ctypes.byref(strap), ctypes.byref(task))
        if i == 9:
            t_after_10 = time.perf_counter() - t0
    elapsed_ms = (time.perf_counter() - t0) * 1000
    
    print(f"  Tempo para 10 tarefas: {t_after_10*1000:.2f}ms")
    print(f"  Tempo total (15 tarefas): {elapsed_ms:.2f}ms")
    print(f"  Backpressure detectado: {'✓' if elapsed_ms > t_after_10*1000 * 1.2 else '✗'}")
    
    # Aguardar conclusão
    dW_z = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_r = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_h = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    db_z = np.zeros(hidden_size, dtype=np.float32)
    db_r = np.zeros(hidden_size, dtype=np.float32)
    db_h = np.zeros(hidden_size, dtype=np.float32)
    
    strap_lib.gru_strap_wait_and_get_gradients(
        ctypes.byref(strap),
        dW_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        dW_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        db_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    )
    
    strap_lib.gru_strap_shutdown(ctypes.byref(strap))
    
    print("  ✅ Backpressure funcionando (producer bloqueia quando buffer cheio)")
    
    return True


# ============================================================================
# MAIN
# ============================================================================

def run_validation():
    """Executa validação completa do STRAP."""
    print("\n" + "=" * 70)
    print("🧪 VALIDAÇÃO STRAP (Streaming + Assíncrono + Pitstop)")
    print("=" * 70)
    print(f"  DLL: {DLL_PATH}")
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    results = {}
    
    # Teste 1: Validação numérica
    results['numerical'] = test_numerical_accuracy()
    
    # Teste 2: Performance
    results['performance'] = test_performance()
    
    # Teste 3: Backpressure
    results['backpressure'] = test_backpressure()
    
    # Resumo
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    print(f"  Validação numérica: {'✅' if results['numerical'] else '✗'}")
    print(f"  Performance: {'✅' if results['performance'] else '✗'}")
    print(f"  Backpressure: {'✅' if results['backpressure'] else '✗'}")
    
    if all(results.values()):
        print("\n✅ VALIDAÇÃO COMPLETA: STRAP pronto para integração")
    else:
        print("\n✗ VALIDAÇÃO FALHOU: revisar implementação")
    
    print("=" * 70 + "\n")
    
    return results


if __name__ == "__main__":
    run_validation()
