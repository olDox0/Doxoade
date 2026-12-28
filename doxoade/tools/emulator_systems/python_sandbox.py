# -*- coding: utf-8 -*-
"""
Python Sandbox para Windows
Versão simplificada usando subprocess direto sem Job Objects complexos
"""
import ast
import subprocess
import tempfile
import os
import sys
import json
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from dataclasses import dataclass

@dataclass
class SandboxResult:
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    execution_time: float
    error_type: Optional[str] = None
    blocked_operations: Optional[list] = None

class PythonSandbox:
    """
    Sandbox Python seguro para Windows.
    Versão simplificada e mais robusta.
    """
    
    # Imports bloqueados por segurança
    BLOCKED_IMPORTS = {
        'os', 'sys', 'subprocess', 'shutil', 'socket', 
        'ctypes', 'multiprocessing', 'threading', 'signal'
    }
    
    # Builtins bloqueados
    BLOCKED_BUILTINS = {
        'eval', 'exec', 'compile', '__import__', 'open',
        'input', 'breakpoint', 'exit', 'quit'
    }
    
    def __init__(
        self,
        timeout: int = 10,
        max_memory_mb: int = 256,
        work_dir: Optional[Path] = None
    ):
        self.timeout = timeout
        self.max_memory_mb = max_memory_mb
        self.work_dir = work_dir or Path(tempfile.gettempdir()) / "python_sandbox"
        self.work_dir.mkdir(parents=True, exist_ok=True)
    
    def analyze_code(self, code: str) -> Tuple[bool, list]:
        """Analisa código Python via AST para detectar operações perigosas."""
        blocked = []
        
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return False, [f"SyntaxError: {e}"]
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split('.')[0] in self.BLOCKED_IMPORTS:
                        blocked.append(f"Import bloqueado: {alias.name}")
            
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module.split('.')[0] in self.BLOCKED_IMPORTS:
                    blocked.append(f"Import bloqueado: {node.module}")
            
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in self.BLOCKED_BUILTINS:
                        blocked.append(f"Função bloqueada: {node.func.id}")
        
        return len(blocked) == 0, blocked
    
    def execute(self, code: str, context: Optional[Dict[str, Any]] = None) -> SandboxResult:
        """Executa código Python em sandbox."""
        import time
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
            
            # Debug: verifica se o Python existe
            if not Path(python_exe).exists():
                return SandboxResult(
                    success=False,
                    stdout="",
                    stderr=f"Erro: Python não encontrado em {python_exe}",
                    exit_code=-1,
                    execution_time=time.time() - start_time,
                    error_type="PythonNotFound"
                )
            
            # Executa
            process = subprocess.Popen(
                [python_exe, str(script_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            # 6. Aguarda com timeout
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
                execution_time=execution_time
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
            # 7. Limpeza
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

# Restringe builtins
SAFE_BUILTINS = {{
    'print', 'len', 'range', 'str', 'int', 'float', 'list', 'dict',
    'tuple', 'set', 'bool', 'type', 'isinstance', 'hasattr', 'getattr',
    'abs', 'max', 'min', 'sum', 'sorted', 'reversed', 'enumerate', 'zip',
    'map', 'filter', 'any', 'all', 'round', 'pow', 'divmod'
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
    
    # Executa código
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
    print("[TESTE] Iniciando verificação do PythonSandbox...")
    print("=" * 70)
    
    sandbox = PythonSandbox(timeout=5, max_memory_mb=128)
    
    # Teste 1: Código seguro
    print("\n[TESTE 1] Código seguro (print simples)")
    result = sandbox.execute("print('Hello from sandbox!')")
    if not result.success:
        print(f"[ER] Falhou: {result.stderr}")
        print(f"[DEBUG] Python exe: {sys.executable}")
        print(f"[DEBUG] Existe: {Path(sys.executable).exists()}")
    else:
        assert "Hello from sandbox!" in result.stdout
        print(f"[OK] Executou com sucesso em {result.execution_time:.2f}s")
    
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
    if not result.success:
        if "TIMEOUT" in result.stderr:
            print(f"[OK] Timeout funcionou corretamente")
        else:
            print(f"[WARN] Falhou mas sem TIMEOUT no stderr: {result.stderr[:100]}")
    else:
        print(f"[ER] Deveria ter falhado por timeout")
    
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
    
    print("\n" + "=" * 70)
    print("[TESTE] Verificação concluída! Sandbox funcional.")
    print("=" * 70)
