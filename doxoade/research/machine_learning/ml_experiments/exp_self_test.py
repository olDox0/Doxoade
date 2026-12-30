# doxoade/research/machine_learning/ml_experiments/exp_self_test.py
"""
Self-Test Sistemático: Valida cada componente isoladamente.
Objetivo: Identificar exatamente onde está o bug.

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-29
"""
import sys
import time
import numpy as np
from pathlib import Path

# ✅ CORREÇÃO: parents[4] para chegar à raiz do projeto
_project_root = Path(__file__).resolve().parents[4]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


def test_1_files_exist():
    """Teste 1: Verifica se todos os arquivos necessários existem."""
    print("\n[TESTE 1] Verificação de Arquivos")
    print("-" * 70)
    
    files_to_check = [
        "doxoade/research/machine_learning/native/gru_strap_v2.c",
        "doxoade/research/machine_learning/native/gru_strap_v2.dll",
        "doxoade/research/machine_learning/native/test_gru_strap_v2.exe",
        "doxoade/research/machine_learning/native/gru_backward_optimized.dll",
        "doxoade/research/machine_learning/native/gru_c_optimized.py",
        "doxoade/research/machine_learning/native/gc_buffer_pool.dll",
    ]
    
    all_exist = True
    for file_path in files_to_check:
        full_path = _project_root / file_path
        exists = full_path.exists()
        status = "✅" if exists else "❌"
        print(f"  {status} {file_path}")
        if not exists:
            all_exist = False
    
    return all_exist


def test_2_dll_loadable():
    """Teste 2: Verifica se as DLLs podem ser carregadas."""
    print("\n[TESTE 2] Carregamento de DLLs")
    print("-" * 70)
    
    dlls_to_test = [
        ("gru_backward_optimized.dll", ["gru_init_workspace", "gru_cell_backward_optimized"]),
        ("gc_buffer_pool.dll", ["gc_pool_create", "gc_alloc", "gc_free"]),
        ("gru_strap_v2.dll", ["strap_init", "strap_submit", "strap_wait_and_get_gradients"]),
    ]
    
    all_loaded = True
    for dll_name, functions in dlls_to_test:
        dll_path = _project_root / "doxoade/research/machine_learning/native" / dll_name
        if not dll_path.exists():
            print(f"  ❌ {dll_name}: arquivo não encontrado")
            all_loaded = False
            continue
        
        try:
            import ctypes
            lib = ctypes.CDLL(str(dll_path))
            
            # Verificar funções
            missing_funcs = []
            for func_name in functions:
                if not hasattr(lib, func_name):
                    missing_funcs.append(func_name)
            
            if missing_funcs:
                print(f"  ❌ {dll_name}: funções faltando: {missing_funcs}")
                all_loaded = False
            else:
                print(f"  ✅ {dll_name}: carregada com sucesso ({len(functions)} funções)")
        except Exception as e:
            print(f"  ❌ {dll_name}: erro ao carregar: {e}")
            all_loaded = False
    
    return all_loaded


def test_3_gru_backward_optimized():
    """Teste 3: Valida gru_backward_optimized.dll (sem threading)."""
    print("\n[TESTE 3] GRU Backward Optimized (sem threading)")
    print("-" * 70)
    
    try:
        from doxoade.research.machine_learning.native.gru_c_optimized import (
            is_c_optimized_available, gru_cell_backward_optimized
        )
        
        if not is_c_optimized_available():
            print("  ❌ Backend C otimizado não disponível")
            return False
        
        # Dados de teste
        batch_size, input_size, hidden_size = 8, 32, 64
        concat_dim = input_size + hidden_size
        
        np.random.seed(42)
        grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
        x = np.random.randn(batch_size, input_size).astype(np.float32)
        h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
        z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
        r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
        h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
        
        W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
        W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
        W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
        
        cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
        weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
        
        # Executar backward
        t0 = time.perf_counter()
        grad_x, grad_h_prev, grads = gru_cell_backward_optimized(grad_h, cache, weights)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        
        # Verificar
        assert np.all(np.isfinite(grad_x)), "[ER] grad_x com NaN/Inf"
        assert np.all(np.isfinite(grads['dW_z'])), "[ER] dW_z com NaN/Inf"
        
        print(f"  ✅ Backward executou em {elapsed_ms:.2f}ms")
        print(f"  ✅ Gradientes finitos: OK")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_4_gc_buffer_pool():
    """Teste 4: Valida GC Buffer Pool (sem threading)."""
    print("\n[TESTE 4] GC Buffer Pool (sem threading)")
    print("-" * 70)
    
    try:
        from doxoade.research.machine_learning.native.gc_buffer_pool import (
            is_gc_available, GCBufferPool
        )
        
        if not is_gc_available():
            print("  ❌ GC Buffer Pool não disponível")
            return False
        
        # Criar pool
        pool = GCBufferPool(pool_size=1024 * 1024, max_buffers=100)
        
        # Teste de alocação/liberação
        ptr1 = pool.alloc(1024)
        ptr2 = pool.alloc(2048)
        
        pool.free(ptr1)
        pool.free(ptr2)
        
        stats = pool.get_stats()
        print(f"  ✅ Pool criado: {stats}")
        print(f"  ✅ Alocação/liberação: OK")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_5_strap_v2_basic():
    """Teste 5: Valida STRAP v2 (threading, mas sem workload pesado)."""
    print("\n[TESTE 5] STRAP v2 (threading básico)")
    print("-" * 70)
    
    try:
        import ctypes
        
        dll_path = _project_root / "doxoade/research/machine_learning/native/gru_strap_v2.dll"
        if not dll_path.exists():
            print("  ❌ DLL não encontrada")
            return False
        
        lib = ctypes.CDLL(str(dll_path))
        
        # Configurar argtypes
        lib.strap_init.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
        lib.strap_init.restype = None
        
        lib.strap_submit.argtypes = [
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ]
        lib.strap_submit.restype = ctypes.c_bool
        
        lib.strap_wait_and_get_gradients.argtypes = [
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
        ]
        lib.strap_wait_and_get_gradients.restype = None
        
        lib.strap_shutdown.argtypes = []
        lib.strap_shutdown.restype = None
        
        lib.strap_get_stats.argtypes = []
        lib.strap_get_stats.restype = ctypes.c_char_p
        
        # Inicializar
        print("  [INFO] Inicializando STRAP...")
        lib.strap_init(8, 64, 32)
        
        # Submeter 1 tarefa simples
        print("  [INFO] Submetendo 1 tarefa...")
        B, I, H = 8, 32, 64
        concat_dim = I + H
        
        grad_h = np.zeros(B * H, dtype=np.float32)
        x = np.zeros(B * I, dtype=np.float32)
        h_prev = np.zeros(B * H, dtype=np.float32)
        z = np.full(B * H, 0.5, dtype=np.float32)
        r = np.full(B * H, 0.5, dtype=np.float32)
        h_tilde = np.zeros(B * H, dtype=np.float32)
        W_z = np.zeros(concat_dim * H, dtype=np.float32)
        W_r = np.zeros(concat_dim * H, dtype=np.float32)
        W_h = np.zeros(concat_dim * H, dtype=np.float32)
        
        lib.strap_submit(
            grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            h_tilde.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            W_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            W_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            W_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            B, I, H
        )
        
        # Aguardar conclusão (com timeout)
        print("  [INFO] Aguardando conclusão (timeout 5s)...")
        t0 = time.perf_counter()
        
        dW_z = np.zeros(concat_dim * H, dtype=np.float32)
        dW_r = np.zeros(concat_dim * H, dtype=np.float32)
        dW_h = np.zeros(concat_dim * H, dtype=np.float32)
        db_z = np.zeros(H, dtype=np.float32)
        db_r = np.zeros(H, dtype=np.float32)
        db_h = np.zeros(H, dtype=np.float32)
        
        # Polling com timeout
        while time.perf_counter() - t0 < 5.0:
            stats = lib.strap_get_stats().decode('utf-8')
            if '"total_tasks": 1' in stats:
                break
            time.sleep(0.1)
        else:
            print("  ❌ Timeout: tarefa não foi processada em 5s")
            lib.strap_shutdown()
            return False
        
        lib.strap_wait_and_get_gradients(
            dW_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            dW_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            dW_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            db_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            db_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            db_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        )
        
        elapsed_ms = (time.perf_counter() - t0) * 1000
        
        print(f"  ✅ Tarefa processada em {elapsed_ms:.2f}ms")
        print(f"  Stats: {stats}")
        
        # Shutdown
        lib.strap_shutdown()
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "=" * 70)
    print("🔍 SELF-TEST SISTEMÁTICO: Diagnóstico de Componentes")
    print("=" * 70)
    print(f"  Project root: {_project_root}")
    
    results = {}
    
    results['files'] = test_1_files_exist()
    results['dlls'] = test_2_dll_loadable()
    results['gru_backward'] = test_3_gru_backward_optimized()
    results['gc_pool'] = test_4_gc_buffer_pool()
    results['strap_v2'] = test_5_strap_v2_basic()
    
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    
    for test_name, passed in results.items():
        status = "✅" if passed else "❌"
        print(f"  {status} {test_name}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✅ TODOS OS TESTES PASSARAM")
    else:
        print("❌ ALGUNS TESTES FALHARAM")
        print("\n[DIAGNÓSTICO]")
        if not results['files']:
            print("  - Arquivos faltando: compile com 'doxoade metal build'")
        if not results['dlls']:
            print("  - DLLs não carregam: verifique dependências")
        if not results['gru_backward']:
            print("  - GRU backward falhou: bug matemático")
        if not results['gc_pool']:
            print("  - GC pool falhou: bug de alocação")
        if not results['strap_v2']:
            print("  - STRAP v2 falhou: bug de threading")
    print("=" * 70 + "\n")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
