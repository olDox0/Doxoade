"""
Teste Passo a Passo: Comparar STRAP vs gru_backward_optimized
Objetivo: Identificar exatamente qual PASSO começa a divergir
"""
import ctypes
import numpy as np
from pathlib import Path

# Dimensões
B = 8
I = 32
H = 64
concat_dim = I + H

# Dados de teste (mesmos valores)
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

print(f"[TESTE] Comparação Passo a Passo")
print(f"[TESTE] Dimensões: B={B}, I={I}, H={H}")

# ============================================================================
# SIMULAÇÃO PASSO A PASSO (Python puro para debug)
# ============================================================================

inv_batch = 1.0 / B

# PASSO 1: Gradiente através de h_next
grad_z = np.zeros(B * H, dtype=np.float32)
grad_h_tilde = np.zeros(B * H, dtype=np.float32)
grad_h_prev = np.zeros(B * H, dtype=np.float32)

for b in range(B):
    for h in range(H):
        idx = b * H + h
        z_val = z[idx]
        h_prev_val = h_prev[idx]
        h_tilde_val = h_tilde[idx]
        grad_h_val = grad_h[idx]
        
        sigmoid_deriv = z_val * (1.0 - z_val)
        grad_z[idx] = grad_h_val * (h_tilde_val - h_prev_val) * sigmoid_deriv
        
        tanh_deriv = 1.0 - h_tilde_val * h_tilde_val
        grad_h_tilde[idx] = grad_h_val * z_val * tanh_deriv
        
        grad_h_prev[idx] = grad_h_val * (1.0 - z_val)

print(f"\n[PASSO 1] grad_z[0] = {grad_z[0]:.6f}")
print(f"[PASSO 1] grad_h_tilde[0] = {grad_h_tilde[0]:.6f}")

# PASSO 2: Construir concat_h
concat_h = np.zeros(B * concat_dim, dtype=np.float32)
for b in range(B):
    base_h = b * concat_dim
    base_prev = b * H
    base_x = b * I
    
    for h in range(H):
        concat_h[base_h + h] = r[base_prev + h] * h_prev[base_prev + h]
    for i in range(I):
        concat_h[base_h + H + i] = x[base_x + i]

print(f"[PASSO 2] concat_h[0] = {concat_h[0]:.6f}")

# PASSO 3: grad_concat_h = grad_h_tilde @ W_h.T
grad_concat_h = np.zeros(B * concat_dim, dtype=np.float32)
for b in range(B):
    grad_h_tilde_b = grad_h_tilde[b * H:(b + 1) * H]
    grad_concat_h_b = grad_concat_h[b * concat_dim:(b + 1) * concat_dim]
    
    for k in range(concat_dim):
        sum_val = 0.0
        for h in range(H):
            sum_val += grad_h_tilde_b[h] * W_h[k * H + h]
        grad_concat_h_b[k] = sum_val

print(f"[PASSO 3] grad_concat_h[0] = {grad_concat_h[0]:.6f}")

# PASSO 4: dW_h
dW_h = np.zeros(concat_dim * H, dtype=np.float32)
for b in range(B):
    concat_h_b = concat_h[b * concat_dim:(b + 1) * concat_dim]
    grad_h_tilde_b = grad_h_tilde[b * H:(b + 1) * H]
    
    for k in range(concat_dim):
        ch_val = concat_h_b[k]
        for h in range(H):
            dW_h[k * H + h] += ch_val * grad_h_tilde_b[h]

for i in range(concat_dim * H):
    dW_h[i] *= inv_batch

print(f"[PASSO 4] dW_h[0] = {dW_h[0]:.6f}")

# PASSO 5: grad_r
grad_r = np.zeros(B * H, dtype=np.float32)
for b in range(B):
    for h in range(H):
        idx = b * H + h
        sigmoid_deriv = r[idx] * (1.0 - r[idx])
        grad_r[idx] = grad_concat_h[b * concat_dim + h] * h_prev[idx] * sigmoid_deriv
        grad_h_prev[idx] += grad_concat_h[b * concat_dim + h] * r[idx]  # ← LINHA CRÍTICA

print(f"[PASSO 5] grad_r[0] = {grad_r[0]:.6f}")
print(f"[PASSO 5] grad_h_prev[0] = {grad_h_prev[0]:.6f}")

# PASSO 6: dW_r
concat = np.zeros(B * concat_dim, dtype=np.float32)
for b in range(B):
    base_concat = b * concat_dim
    base_prev = b * H
    base_x = b * I
    
    for h in range(H):
        concat[base_concat + h] = h_prev[base_prev + h]
    for i in range(I):
        concat[base_concat + H + i] = x[base_x + i]

dW_r = np.zeros(concat_dim * H, dtype=np.float32)
for b in range(B):
    concat_b = concat[b * concat_dim:(b + 1) * concat_dim]
    grad_r_b = grad_r[b * H:(b + 1) * H]
    
    for k in range(concat_dim):
        c_val = concat_b[k]
        for h in range(H):
            dW_r[k * H + h] += c_val * grad_r_b[h]

for i in range(concat_dim * H):
    dW_r[i] *= inv_batch

print(f"[PASSO 6] dW_r[0] = {dW_r[0]:.6f}")

# PASSO 7: dW_z
dW_z = np.zeros(concat_dim * H, dtype=np.float32)
for b in range(B):
    concat_b = concat[b * concat_dim:(b + 1) * concat_dim]
    grad_z_b = grad_z[b * H:(b + 1) * H]
    
    for k in range(concat_dim):
        c_val = concat_b[k]
        for h in range(H):
            dW_z[k * H + h] += c_val * grad_z_b[h]

for i in range(concat_dim * H):
    dW_z[i] *= inv_batch

print(f"[PASSO 7] dW_z[0] = {dW_z[0]:.6f}")

# ============================================================================
# COMPARAÇÃO COM gru_backward_optimized.dll
# ============================================================================

print(f"\n{'='*70}")
print(f"[COMPARAÇÃO] Python puro vs gru_backward_optimized.dll")
print(f"{'='*70}")

dll_path = Path("doxoade/research/machine_learning/native/gru_backward_optimized.dll")
lib = ctypes.CDLL(str(dll_path))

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
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float), GRUDims, ctypes.POINTER(GRUWorkspace),
]
lib.gru_cell_backward_optimized.restype = None

# Alocar arrays de saída
dW_z_dll = np.zeros(concat_dim * H, dtype=np.float32)
dW_r_dll = np.zeros(concat_dim * H, dtype=np.float32)
dW_h_dll = np.zeros(concat_dim * H, dtype=np.float32)
db_z_dll = np.zeros(H, dtype=np.float32)
db_r_dll = np.zeros(H, dtype=np.float32)
db_h_dll = np.zeros(H, dtype=np.float32)
grad_x_dll = np.zeros(B * I, dtype=np.float32)
grad_h_prev_dll = np.zeros(B * H, dtype=np.float32)

ws = GRUWorkspace()
lib.gru_init_workspace(ctypes.byref(ws), B, H, concat_dim)

dims = GRUDims(B, I, H)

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
    dW_z_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    dW_r_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    dW_h_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    db_z_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    db_r_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    db_h_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    grad_x_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    grad_h_prev_dll.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    dims,
    ctypes.byref(ws)
)

print(f"\n{'Gradiente':<15} {'Python':<20} {'DLL':<20} {'Match?'}")
print(f"{'-'*70}")
print(f"{'dW_z[0]':<15} {dW_z[0]:<20.6f} {dW_z_dll[0]:<20.6f} {'✅' if np.isclose(dW_z[0], dW_z_dll[0]) else '❌'}")
print(f"{'dW_r[0]':<15} {dW_r[0]:<20.6f} {dW_r_dll[0]:<20.6f} {'✅' if np.isclose(dW_r[0], dW_r_dll[0]) else '❌'}")
print(f"{'dW_h[0]':<15} {dW_h[0]:<20.6f} {dW_h_dll[0]:<20.6f} {'✅' if np.isclose(dW_h[0], dW_h_dll[0]) else '❌'}")

print(f"\n[CONCLUSÃO]")
if np.isclose(dW_z[0], dW_z_dll[0]) and np.isclose(dW_r[0], dW_r_dll[0]) and np.isclose(dW_h[0], dW_h_dll[0]):
    print("✅ Python puro MATCH com gru_backward_optimized.dll")
    print("✅ Bug está ESPECIFICAMENTE no código C do STRAP")
else:
    print("❌ Python puro NÃO match com gru_backward_optimized.dll")
    print("❌ Bug está na lógica matemática (não apenas no C)")
