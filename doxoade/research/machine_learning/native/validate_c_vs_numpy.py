# doxoade/research/machine_learning/native/validate_c_vs_numpy.py
"""
Validação cruzada: GRU Backward C vs NumPy
"""
import numpy as np
import ctypes
from pathlib import Path

# Carregar DLL
dll_path = Path(__file__).parent / "gru_backward.dll"
gru_lib = ctypes.CDLL(str(dll_path))

# Definir estrutura GRUDims
class GRUDims(ctypes.Structure):
    _fields_ = [
        ("batch_size", ctypes.c_int),
        ("input_size", ctypes.c_int),
        ("hidden_size", ctypes.c_int),
    ]

# Definir assinatura da função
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

def backward_numpy(grad_h, cache, weights):
    """Implementação NumPy do backward (referência)."""
    x = cache['x']
    h_prev = cache['h_prev']
    z = cache['z']
    r = cache['r']
    h_tilde = cache['h_tilde']
    W_z = weights['W_z']
    W_r = weights['W_r']
    W_h = weights['W_h']
    
    batch_size, hidden_size = grad_h.shape
    input_size = x.shape[1]
    
    # Gradiente através de h_next
    grad_z = grad_h * (h_tilde - h_prev) * z * (1 - z)
    grad_h_tilde = grad_h * z * (1 - h_tilde ** 2)
    grad_h_prev_direct = grad_h * (1 - z)
    
    # Gradiente através de h_tilde
    concat_h = np.hstack([r * h_prev, x])
    grad_concat_h = grad_h_tilde @ W_h.T
    dW_h = concat_h.T @ grad_h_tilde / batch_size
    db_h = np.mean(grad_h_tilde, axis=0)
    
    # Gradiente através de concat_h
    grad_r = grad_concat_h[:, :hidden_size] * h_prev * r * (1 - r)
    grad_h_prev_from_r = grad_concat_h[:, :hidden_size] * r
    grad_x_from_h = grad_concat_h[:, hidden_size:]
    
    # Gradiente através de r
    concat = np.hstack([h_prev, x])
    grad_concat_from_r = grad_r @ W_r.T
    dW_r = concat.T @ grad_r / batch_size
    db_r = np.mean(grad_r, axis=0)
    
    # Gradiente através de z
    grad_concat_from_z = grad_z @ W_z.T
    dW_z = concat.T @ grad_z / batch_size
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

def backward_c(grad_h, cache, weights):
    """Wrapper para backward em C."""
    batch_size, hidden_size = grad_h.shape
    input_size = cache['x'].shape[1]
    concat_dim = input_size + hidden_size
    
    # Alocar arrays de saída
    dW_z = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_r = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    dW_h = np.zeros((concat_dim, hidden_size), dtype=np.float32)
    db_z = np.zeros(hidden_size, dtype=np.float32)
    db_r = np.zeros(hidden_size, dtype=np.float32)
    db_h = np.zeros(hidden_size, dtype=np.float32)
    grad_x = np.zeros((batch_size, input_size), dtype=np.float32)
    grad_h_prev = np.zeros((batch_size, hidden_size), dtype=np.float32)
    
    dims = GRUDims(batch_size, input_size, hidden_size)
    
    gru_lib.gru_cell_backward_c(
        grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        cache['x'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        cache['h_prev'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        cache['z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        cache['r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        cache['h_tilde'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        weights['W_z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        weights['W_r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        weights['W_h'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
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
    
    return {
        'grad_x': grad_x,
        'grad_h_prev': grad_h_prev,
        'dW_z': dW_z, 'dW_r': dW_r, 'dW_h': dW_h,
        'db_z': db_z, 'db_r': db_r, 'db_h': db_h,
    }

def compare_results(numpy_result, c_result, tolerance=1e-4):
    """Compara resultados NumPy vs C."""
    all_match = True
    for key in numpy_result:
        np_arr = numpy_result[key]
        c_arr = c_result[key]
        
        if not np.allclose(np_arr, c_arr, atol=tolerance):
            print(f"❌ Mismatch em {key}:")
            print(f"   Max diff: {np.max(np.abs(np_arr - c_arr)):.6f}")
            all_match = False
        else:
            print(f"✅ {key}: match (max diff: {np.max(np.abs(np_arr - c_arr)):.6f})")
    
    return all_match

if __name__ == "__main__":
    print("[VALIDAÇÃO] Comparando GRU Backward: NumPy vs C")
    print("=" * 70)
    
    # Dados sintéticos
    np.random.seed(42)
    batch_size, input_size, hidden_size = 4, 3, 5
    
    grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
    x = np.random.randn(batch_size, input_size).astype(np.float32)
    h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
    z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
    h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
    
    concat_dim = input_size + hidden_size
    W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
    
    cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
    weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
    
    # Executar ambos
    print("\n[1/2] Executando backward em NumPy...")
    numpy_result = backward_numpy(grad_h, cache, weights)
    
    print("[2/2] Executando backward em C...")
    c_result = backward_c(grad_h, cache, weights)
    
    # Comparar
    print("\n[COMPARAÇÃO]")
    print("-" * 70)
    match = compare_results(numpy_result, c_result)
    
    if match:
        print("\n✅ VALIDAÇÃO PASSEI: C e NumPy produzem resultados idênticos")
    else:
        print("\n❌ VALIDAÇÃO FALHOU: diferenças detectadas")
