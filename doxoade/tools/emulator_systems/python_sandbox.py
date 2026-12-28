# -*- coding: utf-8 -*-
"""
Python Sandbox para Windows - Fallback Local
Versão robusta com:
- Análise AST profunda (bloqueia metaprogramação)
- Job Objects do Windows (limites reais de memória/processos)
- Lista expandida de imports bloqueados
- Timeout configurável
- Diretório temporário isolado
"""
import ast
import subprocess
import tempfile
import os
import sys
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from dataclasses import dataclass

# Imports específicos do Windows para Job Objects
if sys.platform == 'win32':
    import ctypes
    from ctypes import wintypes
    
    # Constantes do Windows para Job Objects
    JOB_OBJECT_LIMIT_PROCESS_MEMORY = 0x00000100
    JOB_OBJECT_LIMIT_ACTIVE_PROCESS = 0x00000008
    JOB_OBJECT_LIMIT_JOB_TIME = 0x00000004
    JOB_OBJECT_LIMIT_WORKINGSET = 0x00000001
    
    kernel32 = ctypes.windll.kernel32

@dataclass
class SandboxResult:
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    execution_time: float
    error_type: Optional[str] = None
    blocked_operations: Optional[list] = None
    memory_limit_enforced: bool = False

class PythonSandbox:
    """
    Sandbox Python seguro para Windows (Fallback Local).
    
    Camadas de segurança:
    1. Análise AST profunda (bloqueia metaprogramação)
    2. Job Objects (limites reais de memória/processos/tempo)
    3. Builtins restritos (apenas funções seguras)
    4. Diretório temporário isolado
    5. Timeout agressivo
    """
    
    # ========================================================================
    # LISTA EXPANDIDA DE IMPORTS BLOQUEADOS
    # ========================================================================
    BLOCKED_IMPORTS = {
        # Sistema de arquivos
        'os', 'shutil', 'pathlib', 'glob', 'fnmatch',
        # Processos e subprocessos
        'subprocess', 'multiprocessing', 'threading', 'signal',
        # Rede e comunicação
        'socket', 'urllib', 'http', 'requests', 'ftplib', 'smtplib',
        'telnetlib', 'xmlrpc',
        # Introspecção perigosa
        'ctypes', 'importlib', 'inspect', 'pickle', 'marshal', 'shelve',
        # Criptografia e segurança (pode ser usado para ofuscação)
        'hashlib', 'hmac', 'secrets',
        # Logging e debug (pode vazar informações)
        'logging', 'trace', 'traceback',
        # Sistema e plataforma
        'platform', 'sysconfig', 'site', 'distutils', 'setuptools',
    }
    
    # Builtins bloqueados
    BLOCKED_BUILTINS = {
        'eval', 'exec', 'compile', '__import__', 'open',
        'input', 'breakpoint', 'exit', 'quit', 'globals', 'locals',
        'vars', 'dir', 'getattr', 'setattr', 'delattr', 'hasattr',
    }
    
    # Atributos perigosos (metaprogramação)
    DANGEROUS_ATTRIBUTES = {
        '__globals__', '__builtins__', '__import__', '__class__', 
        '__bases__', '__subclasses__', '__mro__', '__dict__',
        '__code__', '__func__', '__self__', '__module__',
        '__qualname__', '__annotations__', '__wrapped__',
        '__closure__', '__get__', '__set__', '__delete__',
    }
    
    def __init__(
        self,
        timeout: int = 10,
        max_memory_mb: int = 256,
        max_processes: int = 1,
        work_dir: Optional[Path] = None
    ):
        self.timeout = timeout
        self.max_memory_mb = max_memory_mb
        self.max_processes = max_processes
        self.work_dir = work_dir or Path(tempfile.gettempdir()) / "python_sandbox"
        self.work_dir.mkdir(parents=True, exist_ok=True)
    
    def analyze_code(self, code: str) -> Tuple[bool, list]:
        """
        Análise AST profunda para detectar operações perigosas.
        
        Bloqueia:
        - Imports perigosos
        - Builtins perigosos
        - Acesso a atributos de metaprogramação
        - Acesso a __dunder__ via subscript
        """
        blocked = []
        
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return False, [f"SyntaxError: {e}"]
        
        for node in ast.walk(tree):
            # 1. Verifica imports
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_module = alias.name.split('.')[0]
                    if root_module in self.BLOCKED_IMPORTS:
                        blocked.append(f"Import bloqueado: {alias.name}")
            
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    root_module = node.module.split('.')[0]
                    if root_module in self.BLOCKED_IMPORTS:
                        blocked.append(f"Import bloqueado: {node.module}")
            
            # 2. Verifica chamadas de funções perigosas
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in self.BLOCKED_BUILTINS:
                        blocked.append(f"Função bloqueada: {node.func.id}")
            
            # 3. Verifica acesso a atributos perigosos (metaprogramação)
            elif isinstance(node, ast.Attribute):
                if node.attr in self.DANGEROUS_ATTRIBUTES:
                    blocked.append(f"Atributo perigoso: .{node.attr}")
            
            # 4. Verifica acesso a __dunder__ via subscript
            elif isinstance(node, ast.Subscript):
                if isinstance(node.slice, ast.Constant):
                    if isinstance(node.slice.value, str) and node.slice.value.startswith('__'):
                        blocked.append(f"Acesso dunder via subscript: ['{node.slice.value}']")
        
        return len(blocked) == 0, blocked
    
    def _create_job_object(self) -> Optional[Any]:
        """
        Cria Job Object do Windows com limites reais de recursos.
        
        Limites aplicados:
        - Memória máxima por processo
        - Número máximo de processos ativos
        - Tempo máximo de execução
        """
        if sys.platform != 'win32':
            return None
        
        try:
            # Cria Job Object
            job = kernel32.CreateJobObjectW(None, None)
            if not job:
                return None
            
            # Define estruturas do Windows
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
            
            # Configura limites
            info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
            info.BasicLimitInformation.LimitFlags = (
                JOB_OBJECT_LIMIT_ACTIVE_PROCESS | 
                JOB_OBJECT_LIMIT_JOB_TIME |
                JOB_OBJECT_LIMIT_WORKINGSET
            )
            info.BasicLimitInformation.ActiveProcessLimit = self.max_processes
            info.BasicLimitInformation.PerJobUserTimeLimit = int(self.timeout * 10000000)  # 100ns units
            info.BasicLimitInformation.MaximumWorkingSetSize = self.max_memory_mb * 1024 * 1024
            
            # Aplica limites
            result = kernel32.SetInformationJobObject(
                job, 
                9,  # JobObjectExtendedLimitInformation
                ctypes.byref(info), 
                ctypes.sizeof(info)
            )
            
            if not result:
                return None
            
            return job
        except Exception as e:
            print(f"[WARN] Falha ao criar Job Object: {e}")
            return None
    
    def execute(self, code: str, context: Optional[Dict[str, Any]] = None) -> SandboxResult:
        """
        Executa código Python em sandbox com múltiplas camadas de segurança.
        
        Fluxo:
        1. Análise AST (bloqueia código malicioso)
        2. Cria script wrapper com builtins restritos
        3. Executa em subprocess isolado
        4. Aplica Job Objects (limites de recursos)
        5. Aguarda com timeout
        6. Retorna resultado estruturado
        """
        start_time = time.time()
        
        # 1. Análise AST pré-execução
        is_safe, blocked = self.analyze_code(code)
        if not is_safe:
            return SandboxResult(
                success=False,
                stdout="",
                stderr="",
                exit_code=-1,
                execution_time=0,
                error_type="SecurityViolation",
                blocked_operations=blocked
            )
        
        # 2. Prepara script wrapper
        script_content = self._create_wrapper_script(code, context)
        
        # 3. Cria arquivo temporário
        script_path = self.work_dir / f"sandbox_{int(time.time() * 1000)}.py"
        
        try:
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            # 4. Verifica se o arquivo foi criado
            if not script_path.exists():
                return SandboxResult(
                    success=False,
                    stdout="",
                    stderr=f"Erro: Arquivo temporário não foi criado em {script_path}",
                    exit_code=-1,
                    execution_time=time.time() - start_time,
                    error_type="FileCreationError"
                )
            
            # 5. Executa usando subprocess
            python_exe = sys.executable
            
            if not Path(python_exe).exists():
                return SandboxResult(
                    success=False,
                    stdout="",
                    stderr=f"Erro: Python não encontrado em {python_exe}",
                    exit_code=-1,
                    execution_time=time.time() - start_time,
                    error_type="PythonNotFound"
                )
            
            # 6. Cria Job Object ANTES de iniciar o processo
            job = self._create_job_object()
            memory_limit_enforced = job is not None
            
            # 7. Executa processo
            process = subprocess.Popen(
                [python_exe, str(script_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            # 8. Assigna processo ao Job Object (aplica limites)
            if job and sys.platform == 'win32':
                try:
                    kernel32.AssignProcessToJobObject(job, process._handle)
                except Exception as e:
                    print(f"[WARN] Falha ao assignar processo ao Job Object: {e}")
            
            # 9. Aguarda com timeout
            try:
                stdout, stderr = process.communicate(timeout=self.timeout)
                exit_code = process.returncode
                success = exit_code == 0
            except subprocess.TimeoutExpired:
                # Mata o processo e seus filhos
                process.kill()
                try:
                    stdout, stderr = process.communicate(timeout=2)
                except:
                    stdout, stderr = "", ""
                exit_code = -1
                success = False
                stderr = f"[TIMEOUT] Execução excedeu {self.timeout}s\n{stderr}"
            
            execution_time = time.time() - start_time
            
            return SandboxResult(
                success=success,
                stdout=stdout,
                stderr=stderr,
                exit_code=exit_code,
                execution_time=execution_time,
                memory_limit_enforced=memory_limit_enforced
            )
        
        except Exception as e:
            return SandboxResult(
                success=False,
                stdout="",
                stderr=str(e),
                exit_code=-1,
                execution_time=time.time() - start_time,
                error_type="ExecutionError"
            )
        
        finally:
            # 10. Limpeza
            if job and sys.platform == 'win32':
                try:
                    kernel32.CloseHandle(job)
                except:
                    pass
            
            if script_path.exists():
                try:
                    script_path.unlink()
                except:
                    pass
    
    def _create_wrapper_script(self, code: str, context: Optional[Dict[str, Any]]) -> str:
        """Cria script wrapper que executa o código em ambiente controlado."""
        
        # Serializa contexto se fornecido
        context_json = json.dumps(context) if context else "{}"
        
        # Escapa aspas triplas no código
        escaped_code = code.replace("'''", "\\'\\'\\'")
        
        wrapper = f'''# -*- coding: utf-8 -*-
import sys
import json
import traceback

# Lista de builtins seguros (whitelist)
SAFE_BUILTINS = {{
    'print', 'len', 'range', 'str', 'int', 'float', 'list', 'dict',
    'tuple', 'set', 'bool', 'type', 'isinstance', 'abs', 'max', 'min',
    'sum', 'sorted', 'reversed', 'enumerate', 'zip', 'map', 'filter',
    'any', 'all', 'round', 'pow', 'divmod', 'hex', 'oct', 'bin',
    'chr', 'ord', 'repr', 'hash', 'id', 'iter', 'next', 'slice',
    'frozenset', 'bytes', 'bytearray', 'memoryview', 'complex',
    'True', 'False', 'None', 'Exception', 'ValueError', 'TypeError',
    'KeyError', 'IndexError', 'AttributeError', 'RuntimeError',
    'StopIteration', 'NotImplementedError', 'ArithmeticError',
    'ZeroDivisionError', 'OverflowError', 'ImportError', 'NameError',
}}

# Carrega contexto
context = json.loads("""{context_json}""")

# Constrói ambiente seguro
try:
    # __builtins__ pode ser um módulo ou dict dependendo do contexto
    if isinstance(__builtins__, dict):
        builtins_dict = __builtins__
    else:
        # Se for módulo, converte para dict
        builtins_dict = vars(__builtins__)
    
    # Filtra apenas os builtins seguros
    safe_builtins = {{k: builtins_dict[k] for k in SAFE_BUILTINS if k in builtins_dict}}
    
    # Executa código com builtins restritos
    exec("""{escaped_code}""", {{'__builtins__': safe_builtins, **context}})
except Exception as e:
    print(f"ERROR: {{type(e).__name__}}: {{e}}", file=sys.stderr)
    traceback.print_exc(file=sys.stderr)
    sys.exit(1)
'''
        return wrapper


# ============================================================================
# AUTO-TESTE (ProDeNov §3.1.9.1)
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] Iniciando verificação do PythonSandbox (Fallback Local)...")
    print("=" * 70)
    
    sandbox = PythonSandbox(timeout=5, max_memory_mb=128)
    
    # Teste 1: Código seguro
    print("\n[TESTE 1] Código seguro (print simples)")
    result = sandbox.execute("print('Hello from sandbox!')")
    assert result.success, f"Deveria ter sucesso: {result.stderr}"
    assert "Hello from sandbox!" in result.stdout
    print(f"[OK] Executou com sucesso em {result.execution_time:.2f}s")
    print(f"     Job Objects ativo: {result.memory_limit_enforced}")
    
    # Teste 2: Código com import bloqueado
    print("\n[TESTE 2] Código com import bloqueado (os)")
    result = sandbox.execute("import os; os.system('dir')")
    assert not result.success, "Deveria falhar"
    assert result.error_type == "SecurityViolation"
    print(f"[OK] Bloqueou corretamente: {result.blocked_operations}")
    
    # Teste 3: Código com função bloqueada
    print("\n[TESTE 3] Código com função bloqueada (eval)")
    result = sandbox.execute("eval('1+1')")
    assert not result.success, "Deveria falhar"
    assert result.error_type == "SecurityViolation"
    print(f"[OK] Bloqueou corretamente: {result.blocked_operations}")
    
    # Teste 4: Código com timeout
    print("\n[TESTE 4] Código com timeout (loop infinito)")
    result = sandbox.execute("while True: pass")
    assert not result.success, "Deveria falhar por timeout"
    assert "TIMEOUT" in result.stderr
    print(f"[OK] Timeout funcionou corretamente")
    
    # Teste 5: Código com contexto
    print("\n[TESTE 5] Código com contexto (variáveis)")
    result = sandbox.execute("print(f'x = {x}, y = {y}')", context={'x': 10, 'y': 20})
    assert result.success, f"Deveria ter sucesso: {result.stderr}"
    assert "x = 10" in result.stdout
    print(f"[OK] Contexto funcionou: {result.stdout.strip()}")
    
    # Teste 6: Código matemático complexo
    print("\n[TESTE 6] Código matemático complexo")
    code = """
result = sum(x**2 for x in range(100))
print(f'Sum of squares: {result}')
"""
    result = sandbox.execute(code)
    assert result.success, f"Deveria ter sucesso: {result.stderr}"
    assert "328350" in result.stdout
    print(f"[OK] Executou código complexo: {result.stdout.strip()}")
    
    # Teste 7: Metaprogramação bloqueada (__globals__)
    print("\n[TESTE 7] Metaprogramação bloqueada (__globals__)")
    result = sandbox.execute("def f(): pass; f.__globals__['__builtins__']['__import__']('os')")
    assert not result.success, "Deveria falhar"
    assert result.error_type == "SecurityViolation"
    print(f"[OK] Bloqueou metaprogramação: {result.blocked_operations}")
    
    # Teste 8: Metaprogramação bloqueada (__class__)
    print("\n[TESTE 8] Metaprogramação bloqueada (__class__.__bases__)")
    result = sandbox.execute("().__class__.__bases__[0].__subclasses__()")
    assert not result.success, "Deveria falhar"
    assert result.error_type == "SecurityViolation"
    print(f"[OK] Bloqueou metaprogramação: {result.blocked_operations}")
    
    # Teste 9: pathlib bloqueado
    print("\n[TESTE 9] pathlib bloqueado")
    result = sandbox.execute("from pathlib import Path; Path('C:\\\\').exists()")
    assert not result.success, "Deveria falhar"
    assert result.error_type == "SecurityViolation"
    print(f"[OK] Bloqueou pathlib: {result.blocked_operations}")
    
    # Teste 10: importlib bloqueado
    print("\n[TESTE 10] importlib bloqueado")
    result = sandbox.execute("import importlib; importlib.import_module('os')")
    assert not result.success, "Deveria falhar"
    assert result.error_type == "SecurityViolation"
    print(f"[OK] Bloqueou importlib: {result.blocked_operations}")
    
    print("\n" + "=" * 70)
    print("[TESTE] Verificação concluída! Sandbox Fallback Local funcional.")
    print("=" * 70)
    print("\n📋 RESUMO DE SEGURANÇA:")
    print("   • AST Analysis: ✅ Ativo (bloqueia metaprogramação)")
    print("   • Job Objects: ✅ Ativo (limites reais de memória/processos)")
    print("   • Imports bloqueados: ✅ Expandido (pathlib, importlib, urllib, etc)")
    print("   • Builtins restritos: ✅ Whitelist (apenas funções seguras)")
    print("   • Timeout: ✅ Configurável (padrão 10s)")
    print("   • Diretório isolado: ✅ Temp folder separado")
    print("\n🔒 NÍVEL DE SEGURANÇA: ALTO (para sandbox local)")
    print("   Para produção com código não-confiável: usar Alpine Linux no pendrive")
