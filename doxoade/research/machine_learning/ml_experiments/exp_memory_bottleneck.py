# doxoade/research/machine_learning/ml_experiments/exp_memory_bottleneck.py
"""
Diagnóstico Forense: Isolar o custo de alocação de memória no GRU backward.

Objetivo: Provar que calloc/malloc é o verdadeiro gargalo no Celeron N2808.
          Se confirmado, implementaremos Memory Arena (zero-allocation).

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-28
"""
import sys
import time
import numpy as np
import ctypes
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Carregar DLL atual (com calloc)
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


gru_lib.gru_cell_backward_c.argtypes = [
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    GRUDims,
]


def benchmark_allocation_vs_compute():
    """Isola o tempo de alocação vs cálculo puro."""
    B, I, H = 8, 32, 64
    concat_dim = I + H
    
    print("\n" + "=" * 70)
    print("🔬 DIAGNÓSTICO: Isolando Alocação vs Cálculo")
    print("=" * 70)
    print(f"  Batch={B}, Input={I}, Hidden={H}, Concat={concat_dim}")
    print(f"  DLL: {DLL_PATH.name}")
    
    # =========================================================================
    # TESTE 1: Medir tempo de calloc puro (simulando o que o C faz)
    # =========================================================================
    print("\n[TESTE 1] Tempo de alocação NumPy (proxy para calloc)")
    print("-" * 70)
    
    def test_calloc():
        """Simula as 7 alocações do backward."""
        _ = np.zeros(B * H, dtype=np.float32)
        _ = np.zeros(B * H, dtype=np.float32)
        _ = np.zeros(B * H, dtype=np.float32)
        _ = np.zeros(B * concat_dim, dtype=np.float32)
        _ = np.zeros(B * concat_dim, dtype=np.float32)
        _ = np.zeros(B * concat_dim, dtype=np.float32)
        _ = np.zeros(B * concat_dim, dtype=np.float32)
    
    # Warmup
    for _ in range(100):
        test_calloc()
    
    # Medição
    t0 = time.perf_counter()
    for _ in range(1000):
        test_calloc()
    alloc_time_ms = ((time.perf_counter() - t0) / 1000) * 1000
    
    print(f"  Tempo total (1000 iterações): {alloc_time_ms:.2f}ms")
    print(f"  Overhead por chamada: {alloc_time_ms/1000:.4f}ms")
    
    # =========================================================================
    # TESTE 2: Medir tempo do backward completo atual
    # =========================================================================
    print("\n[TESTE 2] Tempo do backward completo (com calloc)")
    print("-" * 70)
    
    # Preparar dados
    grad_h = np.random.randn(B, H).astype(np.float32)
    x = np.random.randn(B, I).astype(np.float32)
    h_prev = np.random.randn(B, H).astype(np.float32)
    z = 1.0 / (1.0 + np.exp(-np.random.randn(B, H).astype(np.float32)))
    r = 1.0 / (1.0 + np.exp(-np.random.randn(B, H).astype(np.float32)))
    h_tilde = np.tanh(np.random.randn(B, H).astype(np.float32))
    W_z = np.random.randn(concat_dim, H).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, H).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, H).astype(np.float32) * 0.01
    
    dW_z = np.zeros((concat_dim, H), dtype=np.float32)
    dW_r = np.zeros((concat_dim, H), dtype=np.float32)
    dW_h = np.zeros((concat_dim, H), dtype=np.float32)
    db_z = np.zeros(H, dtype=np.float32)
    db_r = np.zeros(H, dtype=np.float32)
    db_h = np.zeros(H, dtype=np.float32)
    grad_x = np.zeros((B, I), dtype=np.float32)
    grad_h_prev = np.zeros((B, H), dtype=np.float32)
    
    dims = GRUDims(B, I, H)
    
    # Warmup
    for _ in range(10):
        gru_lib.gru_cell_backward_c(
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
            dims
        )
    
    # Medição
    t0 = time.perf_counter()
    for _ in range(100):
        gru_lib.gru_cell_backward_c(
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
            dims
        )
    backward_time_ms = ((time.perf_counter() - t0) / 100) * 1000
    
    print(f"  Tempo total (100 iterações): {backward_time_ms*100:.2f}ms")
    print(f"  Overhead por chamada: {backward_time_ms:.4f}ms")
    
    # =========================================================================
    # ANÁLISE
    # =========================================================================
    print("\n" + "=" * 70)
    print("📊 ANÁLISE FORENSE")
    print("=" * 70)
    
    alloc_per_call = alloc_time_ms / 1000
    backward_per_call = backward_time_ms
    
    print(f"  Alocação por chamada: {alloc_per_call:.4f}ms")
    print(f"  Backward por chamada: {backward_per_call:.4f}ms")
    print(f"  % do tempo em alocação: {(alloc_per_call/backward_per_call)*100:.1f}%")
    
    print("\n[CONCLUSÃO]")
    if alloc_per_call > 0.05:  # > 50μs por chamada
        print("  ⚠️  ALERTA: A alocação de memória é um gargalo significativo.")
        print(f"      {alloc_per_call*1000:.1f}μs por chamada em alocação")
        print("  💡 SOLUÇÃO: Implementar 'Memory Arena' (alocação única na init).")
        print("      Esperado: 3-5x speedup no backward.")
    else:
        print("  ✅ A alocação não é o principal gargalo.")
        print("  🔍 Investigar localidade de cache (loop reordering).")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    benchmark_allocation_vs_compute()
