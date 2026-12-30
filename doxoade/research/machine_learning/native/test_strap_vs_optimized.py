"""
Teste de Validação Cruzada: STRAP vs gru_backward_optimized.dll
Objetivo: Identificar onde está o bug matemático com dimensões grandes
"""
import ctypes
import numpy as np
from pathlib import Path

# Carregar DLL otimizada (que funciona)
dll_path = Path("doxoade/research/machine_learning/native/gru_backward_optimized.dll")
lib = ctypes.CDLL(str(dll_path))

# Configurar argtypes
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

lib.gru_init_workspace.argtypes = [
    ctypes.POINTER(GRUWorkspace),
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
]
lib.gru_init_workspace.restype = None

lib.gru_cell_backward_optimized.argtypes = [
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
lib.gru_cell_backward_optimized.restype = None

# Dimensões grandes (que falham no STRAP)
B = 8
I = 32
H = 64
concat_dim = I + H

print(f"[TESTE] Validação Cruzada: STRAP vs gru_backward_optimized.dll")
print(f"[TESTE] Dimensões: B={B}, I={I}, H={H}")

# Dados de teste (mesmos valores do test_strap_large_dims.c)
np.random.seed(42)
grad_h = np.full(B * H, 0.1, dtype=np.float32)
x = np.full(B * I, 0.4, dtype=np.float32)
h_prev = np.full(B * H, 0.2, dtype=np.float32)
z = np.full(B * H, 0.5, dtype=np.float32)
r = np.full(B * H, 0.5, dtype=np.float32)
h_tilde = np.full(B * H, 0.3, dtype=np.float32)
W_z = np.full(concat_dim * H, 0.01, dtype=np.float32)
W_r = np.full(concat_dim * H, 0.01, dtype=np.float32)
W_h = np.full(concat_dim * H, 0.01, dtype=np.float32)

# Alocar arrays de saída
dW_z = np.zeros(concat_dim * H, dtype=np.float32)
dW_r = np.zeros(concat_dim * H, dtype=np.float32)
dW_h = np.zeros(concat_dim * H, dtype=np.float32)
db_z = np.zeros(H, dtype=np.float32)
db_r = np.zeros(H, dtype=np.float32)
db_h = np.zeros(H, dtype=np.float32)
grad_x = np.zeros(B * I, dtype=np.float32)
grad_h_prev = np.zeros(B * H, dtype=np.float32)

# Inicializar workspace
ws = GRUWorkspace()
lib.gru_init_workspace(ctypes.byref(ws), B, H, concat_dim)

# Dimensões
dims = GRUDims(B, I, H)

# Executar backward otimizado
print("[TESTE] Executando gru_backward_optimized...")
lib.gru_cell_backward_optimized(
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

# Verificar resultados
print(f"\n[RESULTADO] gru_backward_optimized.dll:")
print(f"  dW_z[0] = {dW_z[0]:.6f}")
print(f"  dW_r[0] = {dW_r[0]:.6f}")
print(f"  dW_h[0] = {dW_h[0]:.6f}")

# Verificar se todos são finitos
all_finite = True
for i in range(concat_dim * H):
    if not (np.isfinite(dW_z[i]) and np.isfinite(dW_r[i]) and np.isfinite(dW_h[i])):
        print(f"  [ER] gradiente não finito em índice {i}")
        all_finite = False
        break

if all_finite:
    print("\n✅ gru_backward_optimized.dll: TODOS OS GRADIENTES FINITOS")
    print("\n[CONCLUSÃO] O bug está no STRAP, não na matemática")
    print("[PRÓXIMO PASSO] Comparar passo a passo STRAP vs gru_backward_optimized")
else:
    print("\n❌ gru_backward_optimized.dll: GRADIENTES NÃO FINITOS")
    print("[ERRO INESPERADO] A DLL otimizada também está com bug!")
