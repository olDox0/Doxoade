# -*- coding: utf-8 -*-
"""
Doxoade Job Objects Diagnostic Tool
Diagnóstico sistemático das falhas nos Job Objects do Windows.
Segue protocolo ProDeNov §3.1.4 (diagnóstico W5) e §3.1.5 (evidências técnicas).
"""
import sys
import ctypes
from ctypes import wintypes
from pathlib import Path
import subprocess
import tempfile
import time

if sys.platform != 'win32':
    print("[ER] Job Objects são específicos do Windows")
    sys.exit(1)

# Constantes do Windows
JOB_OBJECT_LIMIT_WORKINGSET = 0x00000001
JOB_OBJECT_LIMIT_PROCESS_MEMORY = 0x00000100
JOB_OBJECT_LIMIT_ACTIVE_PROCESS = 0x00000008
JOB_OBJECT_LIMIT_JOB_TIME = 0x00000004
JOB_OBJECT_LIMIT_JOB_MEMORY = 0x00000200

kernel32 = ctypes.windll.kernel32

# ============================================================================
# ESTRUTURAS DO WINDOWS (com alinhamento correto)
# ============================================================================

class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ('PerProcessUserTimeLimit', ctypes.c_int64),
        ('PerJobUserTimeLimit', ctypes.c_int64),
        ('LimitFlags', wintypes.DWORD),
        ('MinimumWorkingSetSize', ctypes.c_size_t),
        ('MaximumWorkingSetSize', ctypes.c_size_t),
        ('ActiveProcessLimit', wintypes.DWORD),
        ('Affinity', ctypes.c_size_t),
        ('PriorityClass', wintypes.DWORD),
        ('SchedulingClass', wintypes.DWORD),
    ]

class IO_COUNTERS(ctypes.Structure):
    _fields_ = [
        ('ReadOperationCount', ctypes.c_uint64),
        ('WriteOperationCount', ctypes.c_uint64),
        ('OtherOperationCount', ctypes.c_uint64),
        ('ReadTransferCount', ctypes.c_uint64),
        ('WriteTransferCount', ctypes.c_uint64),
        ('OtherTransferCount', ctypes.c_uint64),
    ]

class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ('BasicLimitInformation', JOBOBJECT_BASIC_LIMIT_INFORMATION),
        ('IoInfo', IO_COUNTERS),
        ('ProcessMemoryLimit', ctypes.c_size_t),
        ('JobMemoryLimit', ctypes.c_size_t),
        ('PeakProcessMemoryUsed', ctypes.c_size_t),
        ('PeakJobMemoryUsed', ctypes.c_size_t),
    ]

# ============================================================================
# DIAGNÓSTICO SISTEMÁTICO
# ============================================================================

def diagnose_job_objects():
    """Diagnóstico completo seguindo protocolo Typhon."""
    print("=" * 80)
    print("🔍 DIAGNÓSTICO DE JOB OBJECTS - DOXOADE SANDBOX")
    print("=" * 80)
    print(f"Python: {sys.version}")
    print(f"Arquitetura: {ctypes.sizeof(ctypes.c_voidp) * 8}-bit")
    print(f"Plataforma: {sys.platform}")
    print()
    
    # =========================================================================
    # TESTE 1: Verificação de Estruturas
    # =========================================================================
    print("\n[TESTE 1] Verificação de Tamanhos de Estruturas")
    print("-" * 80)
    
    sizes = {
        'JOBOBJECT_BASIC_LIMIT_INFORMATION': ctypes.sizeof(JOBOBJECT_BASIC_LIMIT_INFORMATION),
        'IO_COUNTERS': ctypes.sizeof(IO_COUNTERS),
        'JOBOBJECT_EXTENDED_LIMIT_INFORMATION': ctypes.sizeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION),
        'DWORD': ctypes.sizeof(wintypes.DWORD),
        'size_t': ctypes.sizeof(ctypes.c_size_t),
        'c_int64': ctypes.sizeof(ctypes.c_int64),
    }
    
    for name, size in sizes.items():
        print(f"  {name:<40} {size:>4} bytes")
    
    # Tamanho esperado no Windows 64-bit: 128 bytes
    expected_size = 128
    actual_size = sizes['JOBOBJECT_EXTENDED_LIMIT_INFORMATION']
    
    if actual_size != expected_size:
        print(f"\n  ⚠️  ALERTA: Tamanho esperado {expected_size} bytes, mas é {actual_size} bytes")
        print(f"     Isso pode causar falha no SetInformationJobObject!")
    else:
        print(f"\n  ✅ Tamanho correto: {actual_size} bytes")
    
    # =========================================================================
    # TESTE 2: Criação de Job Object Básico
    # =========================================================================
    print("\n\n[TESTE 2] Criação de Job Object Básico")
    print("-" * 80)
    
    kernel32.SetLastError(0)
    job = kernel32.CreateJobObjectW(None, None)
    
    if not job:
        error = kernel32.GetLastError()
        print(f"  ❌ CreateJobObjectW falhou: erro {error}")
        return
    else:
        print(f"  ✅ Job Object criado: handle={job}")
    
    # =========================================================================
    # TESTE 3: Teste de Flags Individualmente
    # =========================================================================
    print("\n\n[TESTE 3] Teste de Flags Individualmente")
    print("-" * 80)
    
    flags_to_test = [
        ('JOB_OBJECT_LIMIT_ACTIVE_PROCESS', JOB_OBJECT_LIMIT_ACTIVE_PROCESS, 
         lambda info: setattr(info.BasicLimitInformation, 'ActiveProcessLimit', 1)),
        
        ('JOB_OBJECT_LIMIT_JOB_TIME', JOB_OBJECT_LIMIT_JOB_TIME,
         lambda info: setattr(info.BasicLimitInformation, 'PerJobUserTimeLimit', 50000000)),
        
        ('JOB_OBJECT_LIMIT_WORKINGSET', JOB_OBJECT_LIMIT_WORKINGSET,
         lambda info: (
             setattr(info.BasicLimitInformation, 'MinimumWorkingSetSize', 0),
             setattr(info.BasicLimitInformation, 'MaximumWorkingSetSize', 128 * 1024 * 1024)
         )),
        
        ('JOB_OBJECT_LIMIT_PROCESS_MEMORY', JOB_OBJECT_LIMIT_PROCESS_MEMORY,
         lambda info: setattr(info, 'ProcessMemoryLimit', 128 * 1024 * 1024)),
        
        ('JOB_OBJECT_LIMIT_JOB_MEMORY', JOB_OBJECT_LIMIT_JOB_MEMORY,
         lambda info: setattr(info, 'JobMemoryLimit', 256 * 1024 * 1024)),
    ]
    
    results = {}
    
    for flag_name, flag_value, setup_func in flags_to_test:
        # Cria novo Job Object para cada teste
        test_job = kernel32.CreateJobObjectW(None, None)
        if not test_job:
            print(f"  ❌ [{flag_name}] Falha ao criar Job Object")
            continue
        
        info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        info.BasicLimitInformation.LimitFlags = flag_value
        
        try:
            setup_func(info)
        except Exception as e:
            print(f"  ❌ [{flag_name}] Erro ao configurar: {e}")
            kernel32.CloseHandle(test_job)
            continue
        
        kernel32.SetLastError(0)
        result = kernel32.SetInformationJobObject(
            test_job,
            9,  # JobObjectExtendedLimitInformation
            ctypes.byref(info),
            ctypes.sizeof(info)
        )
        
        error = kernel32.GetLastError() if not result else 0
        
        if result:
            print(f"  ✅ [{flag_name}] Sucesso (flag=0x{flag_value:x})")
            results[flag_name] = True
        else:
            print(f"  ❌ [{flag_name}] Falha (flag=0x{flag_value:x}, erro={error})")
            results[flag_name] = False
        
        kernel32.CloseHandle(test_job)
    
    # =========================================================================
    # TESTE 4: Combinação de Flags
    # =========================================================================
    print("\n\n[TESTE 4] Combinação de Flags")
    print("-" * 80)
    
    combinations = [
        ('ACTIVE + TIME', JOB_OBJECT_LIMIT_ACTIVE_PROCESS | JOB_OBJECT_LIMIT_JOB_TIME),
        ('ACTIVE + TIME + WORKINGSET', 
         JOB_OBJECT_LIMIT_ACTIVE_PROCESS | JOB_OBJECT_LIMIT_JOB_TIME | JOB_OBJECT_LIMIT_WORKINGSET),
        ('ACTIVE + PROCESS_MEMORY',
         JOB_OBJECT_LIMIT_ACTIVE_PROCESS | JOB_OBJECT_LIMIT_PROCESS_MEMORY),
    ]
    
    for combo_name, combo_flags in combinations:
        test_job = kernel32.CreateJobObjectW(None, None)
        if not test_job:
            continue
        
        info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        info.BasicLimitInformation.LimitFlags = combo_flags
        info.BasicLimitInformation.ActiveProcessLimit = 1
        info.BasicLimitInformation.PerJobUserTimeLimit = 50000000
        info.BasicLimitInformation.MaximumWorkingSetSize = 128 * 1024 * 1024
        info.ProcessMemoryLimit = 128 * 1024 * 1024
        
        kernel32.SetLastError(0)
        result = kernel32.SetInformationJobObject(
            test_job, 9, ctypes.byref(info), ctypes.sizeof(info)
        )
        error = kernel32.GetLastError() if not result else 0
        
        status = "✅" if result else "❌"
        print(f"  {status} [{combo_name}] flags=0x{combo_flags:x}, erro={error}")
        
        kernel32.CloseHandle(test_job)
    
    # =========================================================================
    # TESTE 5: AssignProcessToJobObject
    # =========================================================================
    print("\n\n[TESTE 5] AssignProcessToJobObject")
    print("-" * 80)
    
    # Cria Job Object com limite simples
    test_job = kernel32.CreateJobObjectW(None, None)
    info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
    info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_ACTIVE_PROCESS
    info.BasicLimitInformation.ActiveProcessLimit = 1
    
    kernel32.SetLastError(0)
    result = kernel32.SetInformationJobObject(
        test_job, 9, ctypes.byref(info), ctypes.sizeof(info)
    )
    
    if not result:
        print(f"  ❌ Não foi possível configurar Job Object para teste de assign")
        kernel32.CloseHandle(test_job)
    else:
        print(f"  ✅ Job Object configurado, testando assign...")
        
        # Cria processo filho
        python_exe = sys.executable
        temp_script = Path(tempfile.gettempdir()) / "job_test_child.py"
        temp_script.write_text("import time; time.sleep(2)")
        
        process = subprocess.Popen(
            [python_exe, str(temp_script)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Tenta assignar
        kernel32.SetLastError(0)
        assign_result = kernel32.AssignProcessToJobObject(test_job, process._handle)
        assign_error = kernel32.GetLastError() if not assign_result else 0
        
        if assign_result:
            print(f"  ✅ AssignProcessToJobObject funcionou!")
        else:
            print(f"  ❌ AssignProcessToJobObject falhou: erro={assign_error}")
        
        # Aguarda e limpa
        process.wait(timeout=5)
        temp_script.unlink()
        kernel32.CloseHandle(test_job)
    
    # =========================================================================
    # TESTE 6: Verificação de Permissões
    # =========================================================================
    print("\n\n[TESTE 6] Verificação de Permissões")
    print("-" * 80)
    
    # Verifica se está rodando como admin
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        print(f"  Rodando como administrador: {'✅ Sim' if is_admin else '❌ Não'}")
        if not is_admin:
            print(f"  ⚠️  Job Objects podem ter limitações sem privilégios admin")
    except Exception as e:
        print(f"  ⚠️  Não foi possível verificar: {e}")
    
    # =========================================================================
    # TESTE 7: Aplicação Real com Subprocess
    # =========================================================================
    print("\n\n[TESTE 7] Aplicação Real - Sandbox com Job Object")
    print("-" * 80)
    
    # Cria Job Object com limite de tempo
    test_job = kernel32.CreateJobObjectW(None, None)
    info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
    info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_JOB_TIME
    info.BasicLimitInformation.PerJobUserTimeLimit = 30000000  # 3 segundos
    
    kernel32.SetLastError(0)
    result = kernel32.SetInformationJobObject(
        test_job, 9, ctypes.byref(info), ctypes.sizeof(info)
    )
    
    if not result:
        print(f"  ❌ Não foi possível configurar limite de tempo")
        kernel32.CloseHandle(test_job)
    else:
        print(f"  ✅ Job Object configurado com limite de 3s")
        
        # Cria processo com loop infinito
        temp_script = Path(tempfile.gettempdir()) / "job_test_loop.py"
        temp_script.write_text("while True: pass")
        
        start = time.time()
        process = subprocess.Popen(
            [python_exe, str(temp_script)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Assigna ao Job Object
        kernel32.AssignProcessToJobObject(test_job, process._handle)
        
        # Aguarda com timeout
        try:
            process.wait(timeout=5)
            elapsed = time.time() - start
            print(f"  ✅ Processo terminou em {elapsed:.2f}s")
            print(f"     Return code: {process.returncode}")
        except subprocess.TimeoutExpired:
            elapsed = time.time() - start
            print(f"  ⚠️  Processo não terminou após {elapsed:.2f}s (Job Object não matou)")
            process.kill()
            process.wait()
        
        temp_script.unlink()
        kernel32.CloseHandle(test_job)
    
    # =========================================================================
    # RELATÓRIO FINAL
    # =========================================================================
    print("\n\n" + "=" * 80)
    print("📋 RELATÓRIO DE DIAGNÓSTICO")
    print("=" * 80)
    
    working_flags = [name for name, ok in results.items() if ok]
    failing_flags = [name for name, ok in results.items() if not ok]
    
    print(f"\n✅ Flags que funcionam ({len(working_flags)}):")
    for flag in working_flags:
        print(f"   • {flag}")
    
    print(f"\n❌ Flags que falham ({len(failing_flags)}):")
    for flag in failing_flags:
        print(f"   • {flag}")
    
    print("\n🔧 RECOMENDAÇÕES:")
    if failing_flags:
        print("   1. Use apenas as flags que funcionam na sandbox")
        print("   2. Evite combinações com flags problemáticas")
        print("   3. Considere usar apenas JOB_OBJECT_LIMIT_ACTIVE_PROCESS")
    else:
        print("   1. Todas as flags funcionam - use conforme necessário")
    
    print("\n💾 Diagnóstico completo. Use estes dados para ajustar a sandbox.")

    # =========================================================================
    # TESTE 6: Verificação de Permissões
    # =========================================================================
    print("\n\n[TESTE 6] Verificação de Permissões")
    print("-" * 80)

    # Verifica se está rodando como admin (SEM reimportar ctypes)
    try:
        # ctypes já está importado globalmente - não reimportar!
        is_admin = kernel32  # kernel32 já está disponível globalmente
        
        # Usa shell32 via windll para verificar admin
        shell32 = ctypes.windll.shell32
        is_admin = shell32.IsUserAnAdmin()
        print(f"  Rodando como administrador: {'✅ Sim' if is_admin else '❌ Não'}")
        if not is_admin:
            print(f"  ⚠️  Job Objects podem ter limitações sem privilégios admin")
    except Exception as e:
        print(f"  ⚠️  Não foi possível verificar: {e}")

if __name__ == "__main__":
    diagnose_job_objects()
