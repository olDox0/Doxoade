# doxoade/research/machine_learning/ml_experiments/exp_cache_locality.py
"""
Diagnóstico Forense: Isolando o impacto da localidade de cache no GRU backward.

Objetivo: Provar que o acesso estridado à memória (não sequencial) é o verdadeiro
          gargalo no Celeron N2808, e que loop reordering resolve.

Hipótese: O loop atual faz acesso estridado (salta na memória), causando cache misses.
          Ao reordenar os loops para acesso sequencial, o speedup deve ser 2-5x.

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-28
"""
import sys
import time
import ctypes
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Carregar DLL otimizada (com loop reordering)
DLL_PATH = Path(__file__).resolve().parents[1] / "native" / "gru_backward_optimized.dll"

if not DLL_PATH.exists():
    print(f"[ER] DLL otimizada não encontrada: {DLL_PATH}")
    print("[INFO] Compile primeiro: doxoade metal build --target gru_backward_optimized")
    sys.exit(1)

gru_lib = ctypes.CDLL(str(DLL_PATH))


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


# Configurar argtypes
gru_lib.gru_init_workspace.argtypes = [
    ctypes.POINTER(GRUWorkspace),
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
]
gru_lib.gru_init_workspace.restype = None

gru_lib.gru_cell_backward_optimized.argtypes = [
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
gru_lib.gru_cell_backward_optimized.restype = None


def benchmark_optimized_vs_original():
    """Compara backward otimizado (loop reordering) vs original."""
    B, I, H = 8, 32, 64
    concat_dim = I + H
    
    print("\n" + "=" * 70)
    print("🔬 DIAGNÓSTICO: Loop Reordering vs Acesso Estridado")
    print("=" * 70)
    print(f"  Batch={B}, Input={I}, Hidden={H}, Concat={concat_dim}")
    
    # =========================================================================
    # Inicializar workspace (Memory Arena)
    # =========================================================================
    ws = GRUWorkspace()
    gru_lib.gru_init_workspace(ctypes.byref(ws), B, H, concat_dim)
    
    if not ws.is_initialized:
        print("[ER] Falha ao inicializar workspace")
        return
    
    print(f"  ✅ Workspace inicializado (Memory Arena)")
    
    # =========================================================================
    # Preparar dados
    # =========================================================================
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
    
    # =========================================================================
    # TESTE 1: Backward otimizado (loop reordering)
    # =========================================================================
    print("\n[TESTE 1] Backward Otimizado (Loop Reordering)")
    print("-" * 70)
    
    # Warmup
    for _ in range(10):
        gru_lib.gru_cell_backward_optimized(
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
    
    # Medição
    t0 = time.perf_counter()
    for _ in range(100):
        gru_lib.gru_cell_backward_optimized(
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
    optimized_time_ms = ((time.perf_counter() - t0) / 100) * 1000
    
    print(f"  Tempo médio: {optimized_time_ms:.4f}ms por chamada")
    
    # =========================================================================
    # TESTE 2: Comparar com backward original (acesso estridado)
    # =========================================================================
    print("\n[TESTE 2] Backward Original (Acesso Estridado)")
    print("-" * 70)
    
    # Carregar DLL original
    DLL_ORIGINAL = Path(__file__).resolve().parents[1] / "native" / "gru_backward.dll"
    if not DLL_ORIGINAL.exists():
        print(f"  ⚠️  DLL original não encontrada: {DLL_ORIGINAL}")
        print(f"  Pulando comparação")
        original_time_ms = None
    else:
        gru_lib_orig = ctypes.CDLL(str(DLL_ORIGINAL))
        
        gru_lib_orig.gru_cell_backward_c.argtypes = [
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
        
        # Warmup
        for _ in range(10):
            gru_lib_orig.gru_cell_backward_c(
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
            gru_lib_orig.gru_cell_backward_c(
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
        original_time_ms = ((time.perf_counter() - t0) / 100) * 1000
        
        print(f"  Tempo médio: {original_time_ms:.4f}ms por chamada")
    
    # =========================================================================
    # ANÁLISE
    # =========================================================================
    print("\n" + "=" * 70)
    print("📊 ANÁLISE FORENSE")
    print("=" * 70)
    
    if original_time_ms:
        speedup = original_time_ms / optimized_time_ms
        print(f"  Backward original (estridado): {original_time_ms:.4f}ms")
        print(f"  Backward otimizado (sequencial): {optimized_time_ms:.4f}ms")
        print(f"  Speedup: {speedup:.2f}x")
        
        if speedup > 1.5:
            print(f"\n  ✅ CONFIRMADO: Loop reordering traz ganho significativo!")
            print(f"     O acesso estridado à memória era o verdadeiro gargalo.")
            print(f"     No Celeron N2808 (Cache L2 = 1MB), cache locality é crítico.")
        else:
            print(f"\n  ⚠️  Loop reordering não trouxe ganho esperado.")
            print(f"     Investigar outras otimizações (SIMD, prefetching).")
    else:
        print(f"  Backward otimizado: {optimized_time_ms:.4f}ms")
        print(f"  (Comparação com original indisponível)")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    benchmark_optimized_vs_original()
