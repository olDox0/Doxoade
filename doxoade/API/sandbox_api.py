# -*- coding: utf-8 -*-
# doxoade/API/sandbox_api.py
"""
API programática da Sandbox Python v2.0 para consumo por múltiplos sistemas.

Objetivo:
    Fornecer interface limpa e consistente para execução segura de código Python,
    consumível por editores (Doxly), pipelines de ML, sistemas de feedback,
    e qualquer outro sistema que precise executar código de forma isolada.

Consumidores:
    - Editor Doxly (Lite XL): execução rápida de código para testes
    - Pipeline de ML: treino e avaliação de modelos
    - Sistemas de feedback: validação de código de usuários
    - Testes automatizados: execução isolada de suítes de teste
    - Agentes de IA: execução segura de código gerado

Especificações:
    - Baseado na Sandbox v2.0 (in-process com AST validation)
    - Dataclasses para contratos de dados (fácil conversão JSON/Pandas)
    - Métodos para execução, validação, avaliação I/O e batch
    - Auto-teste integrado (ProDeNov §3.1.9)
"""
from __future__ import annotations
import sys
import json
import time
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any, Iterator

# Importação da Sandbox v2.0
try:
    from ..tools.emulator_systems.python_sandbox import PythonSandbox, SandboxResult
except ImportError:
    try:
        from doxoade.tools.emulator_systems.python_sandbox import PythonSandbox, SandboxResult
    except ImportError:
        # Fallback para desenvolvimento direto
        _current_file = Path(__file__).resolve()
        _sandbox_path = _current_file.parent.parent / "tools" / "emulator_systems"
        if str(_sandbox_path) not in sys.path:
            sys.path.insert(0, str(_sandbox_path))
        from python_sandbox import PythonSandbox, SandboxResult


# ============================================================================
# CONTRATOS DE DADOS (Dataclasses)
# ============================================================================

@dataclass
class ExecutionResult:
    """Resultado de uma execução de código."""
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    execution_time: float
    error_type: Optional[str] = None
    blocked_operations: Optional[List[str]] = None

@dataclass
class ValidationResult:
    """Resultado de validação AST (sem execução)."""
    is_safe: bool
    blocked_operations: List[str]
    validation_time: float

@dataclass
class EvaluationResult:
    """Resultado de avaliação I/O (para ML)."""
    total_tests: int
    passed: int
    accuracy: float
    results: List[Dict[str, Any]]
    execution_time: float

@dataclass
class SecurityReport:
    """Relatório de segurança de um código."""
    is_safe: bool
    risk_level: str  # "NONE", "LOW", "MEDIUM", "HIGH", "CRITICAL"
    blocked_operations: List[str]
    analysis_time: float
    recommendations: List[str]


# ============================================================================
# API DA SANDBOX
# ============================================================================

class SandboxAPI:
    """
    API programática da Sandbox Python v2.0.
    
    Projetada para ser instanciada uma vez e reutilizada em múltiplos sistemas.
    Todos os métodos retornam dataclasses que podem ser convertidas para dict/JSON.
    
    Exemplo:
        >>> api = SandboxAPI()
        >>> result = api.execute_code("print('Hello')")
        >>> print(result.success)  # True
        >>> print(result.stdout)   # "Hello\\n"
    """
    
    def __init__(
        self,
        timeout: int = 10,
        max_memory_mb: int = 256,
        max_processes: int = 1
    ):
        """
        Inicializa a API da Sandbox.
        
        Args:
            timeout: Timeout padrão em segundos (padrão: 10)
            max_memory_mb: Memória máxima em MB (padrão: 256)
            max_processes: Número máximo de processos (padrão: 1)
        """
        self.timeout = timeout
        self.max_memory_mb = max_memory_mb
        self.max_processes = max_processes
        self._sandbox = PythonSandbox(
            timeout=timeout,
            max_memory_mb=max_memory_mb,
            max_processes=max_processes
        )
    
    # =========================================================================
    # EXECUÇÃO
    # =========================================================================
    
    def execute_code(
        self,
        code: str,
        context: Optional[Dict[str, Any]] = None,
        timeout: Optional[int] = None
    ) -> ExecutionResult:
        """
        Executa código Python de forma segura.
        
        Args:
            code: Código Python a executar
            context: Dicionário de variáveis disponíveis no escopo
            timeout: Timeout em segundos (sobrescreve o padrão)
        
        Returns:
            ExecutionResult com stdout, stderr, exit_code, etc.
        
        Exemplo:
            >>> api = SandboxAPI()
            >>> result = api.execute_code("print(x + y)", context={'x': 1, 'y': 2})
            >>> print(result.stdout)  # "3\\n"
        """
        if timeout:
            sandbox = PythonSandbox(timeout=timeout, max_memory_mb=self.max_memory_mb)
        else:
            sandbox = self._sandbox
        
        result = sandbox.execute(code, context=context)
        
        return ExecutionResult(
            success=result.success,
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.exit_code,
            execution_time=result.execution_time,
            error_type=result.error_type,
            blocked_operations=result.blocked_operations
        )
    
    def execute_file(
        self,
        file_path: str | Path,
        context: Optional[Dict[str, Any]] = None,
        timeout: Optional[int] = None
    ) -> ExecutionResult:
        """
        Executa arquivo Python de forma segura.
        
        Args:
            file_path: Caminho para o arquivo Python
            context: Dicionário de variáveis disponíveis no escopo
            timeout: Timeout em segundos (sobrescreve o padrão)
        
        Returns:
            ExecutionResult com stdout, stderr, exit_code, etc.
        
        Exemplo:
            >>> api = SandboxAPI()
            >>> result = api.execute_file("script.py")
            >>> print(result.success)
        """
        path = Path(file_path)
        if not path.exists():
            return ExecutionResult(
                success=False,
                stdout="",
                stderr=f"Arquivo não encontrado: {file_path}",
                exit_code=-1,
                execution_time=0,
                error_type="FileNotFound"
            )
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                code = f.read()
        except Exception as e:
            return ExecutionResult(
                success=False,
                stdout="",
                stderr=f"Erro ao ler arquivo: {e}",
                exit_code=-1,
                execution_time=0,
                error_type="FileReadError"
            )
        
        return self.execute_code(code, context=context, timeout=timeout)
    
    # =========================================================================
    # VALIDAÇÃO
    # =========================================================================
    
    def validate_code(self, code: str) -> ValidationResult:
        """
        Valida código Python via análise AST (sem execução).
        
        Args:
            code: Código Python a validar
        
        Returns:
            ValidationResult com is_safe e blocked_operations
        
        Exemplo:
            >>> api = SandboxAPI()
            >>> result = api.validate_code("import os")
            >>> print(result.is_safe)  # False
            >>> print(result.blocked_operations)  # ["Import bloqueado: os"]
        """
        start_time = time.time()
        is_safe, blocked = self._sandbox.analyze_code(code)
        validation_time = time.time() - start_time
        
        return ValidationResult(
            is_safe=is_safe,
            blocked_operations=blocked,
            validation_time=validation_time
        )
    
    # =========================================================================
    # AVALIAÇÃO I/O (para ML)
    # =========================================================================
    
    def evaluate_io(
        self,
        code: str,
        inputs: List[str],
        expected_outputs: List[str],
        context: Optional[Dict[str, Any]] = None
    ) -> EvaluationResult:
        """
        Avalia código Python com múltiplos inputs/outputs (para ML).
        
        O código deve ler de uma variável 'input' e escrever via print().
        
        Args:
            code: Código Python que processa 'input' e imprime resultado
            inputs: Lista de inputs para testar
            expected_outputs: Lista de outputs esperados (mesmo tamanho que inputs)
            context: Dicionário de variáveis adicionais
        
        Returns:
            EvaluationResult com métricas de precisão e detalhes de cada teste
        
        Exemplo:
            >>> api = SandboxAPI()
            >>> code = "print(int(input) * 2)"
            >>> result = api.evaluate_io(code, ["1", "2", "3"], ["2", "4", "6"])
            >>> print(result.accuracy)  # 100.0
        """
        if len(inputs) != len(expected_outputs):
            raise ValueError("inputs e expected_outputs devem ter mesmo tamanho")
        
        start_time = time.time()
        results = []
        passed_count = 0
        
        for inp, exp in zip(inputs, expected_outputs):
            # Injeta input como variável
            test_context = {**(context or {}), 'input': inp}
            exec_result = self.execute_code(code, context=test_context)
            
            # Compara output com expected
            actual_output = exec_result.stdout.strip()
            passed = actual_output == exp
            if passed:
                passed_count += 1
            
            results.append({
                "input": inp,
                "expected": exp,
                "actual": actual_output,
                "passed": passed,
                "success": exec_result.success,
                "error": exec_result.error_type
            })
        
        total = len(inputs)
        accuracy = (passed_count / total * 100) if total > 0 else 0
        execution_time = time.time() - start_time
        
        return EvaluationResult(
            total_tests=total,
            passed=passed_count,
            accuracy=accuracy,
            results=results,
            execution_time=execution_time
        )
    
    # =========================================================================
    # EXECUÇÃO EM LOTE
    # =========================================================================
    
    def batch_execute(
        self,
        codes: List[str],
        context: Optional[Dict[str, Any]] = None
    ) -> List[ExecutionResult]:
        """
        Executa múltiplos códigos em sequência.
        
        Args:
            codes: Lista de códigos Python a executar
            context: Dicionário de variáveis disponíveis no escopo
        
        Returns:
            Lista de ExecutionResult (um para cada código)
        
        Exemplo:
            >>> api = SandboxAPI()
            >>> codes = ["print(1)", "print(2)", "print(3)"]
            >>> results = api.batch_execute(codes)
            >>> print(len(results))  # 3
        """
        return [self.execute_code(code, context=context) for code in codes]
    
    # =========================================================================
    # RELATÓRIO DE SEGURANÇA
    # =========================================================================
    
    def get_security_report(self, code: str) -> SecurityReport:
        """
        Gera relatório de segurança detalhado de um código.
        
        Args:
            code: Código Python a analisar
        
        Returns:
            SecurityReport com nível de risco e recomendações
        
        Exemplo:
            >>> api = SandboxAPI()
            >>> report = api.get_security_report("import os; os.system('dir')")
            >>> print(report.risk_level)  # "CRITICAL"
        """
        start_time = time.time()
        is_safe, blocked = self._sandbox.analyze_code(code)
        analysis_time = time.time() - start_time
        
        # Determina nível de risco
        if not blocked:
            risk_level = "NONE"
        elif any("os" in op or "subprocess" in op for op in blocked):
            risk_level = "CRITICAL"
        elif any("socket" in op or "urllib" in op for op in blocked):
            risk_level = "HIGH"
        elif any("ctypes" in op or "importlib" in op for op in blocked):
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        # Gera recomendações
        recommendations = []
        if not is_safe:
            recommendations.append("Código contém operações bloqueadas pela sandbox")
            if any("import" in op for op in blocked):
                recommendations.append("Evite imports de módulos do sistema (os, subprocess, etc)")
            if any("__globals__" in op or "__class__" in op for op in blocked):
                recommendations.append("Evite metaprogramação (__globals__, __class__, etc)")
            if any("eval" in op or "exec" in op for op in blocked):
                recommendations.append("Evite eval/exec (use alternativas seguras)")
        
        return SecurityReport(
            is_safe=is_safe,
            risk_level=risk_level,
            blocked_operations=blocked,
            analysis_time=analysis_time,
            recommendations=recommendations
        )
    
    # =========================================================================
    # UTILITÁRIOS
    # =========================================================================
    
    def to_dict(self, obj: Any) -> dict:
        """Converte dataclass para dicionário (para JSON/Pandas)."""
        return asdict(obj)
    
    def to_json(self, obj: Any, indent: int = 2) -> str:
        """Converte dataclass para JSON string."""
        return json.dumps(asdict(obj), indent=indent, ensure_ascii=False)


# ============================================================================
# AUTO-TESTE (ProDeNov §3.1.9.1)
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] Iniciando verificação da SandboxAPI...")
    print("=" * 70)
    
    api = SandboxAPI(timeout=5, max_memory_mb=128)
    
    # Teste 1: Execução básica
    print("\n[TESTE 1] execute_code - básico")
    result = api.execute_code("print('Hello from API!')")
    assert result.success
    assert "Hello from API!" in result.stdout
    print("[OK] Teste 1 passou")
    
    # Teste 2: Execução com contexto
    print("\n[TESTE 2] execute_code - com contexto")
    result = api.execute_code("print(x + y)", context={'x': 10, 'y': 20})
    assert result.success
    assert "30" in result.stdout
    print("[OK] Teste 2 passou")
    
    # Teste 3: Validação de código seguro
    print("\n[TESTE 3] validate_code - seguro")
    result = api.validate_code("print('safe')")
    assert result.is_safe
    assert len(result.blocked_operations) == 0
    print("[OK] Teste 3 passou")
    
    # Teste 4: Validação de código inseguro
    print("\n[TESTE 4] validate_code - inseguro")
    result = api.validate_code("import os")
    assert not result.is_safe
    assert len(result.blocked_operations) > 0
    print("[OK] Teste 4 passou")
    
    # Teste 5: Avaliação I/O
    print("\n[TESTE 5] evaluate_io - avaliação I/O")
    code = "print(int(input) * 2)"
    result = api.evaluate_io(code, ["1", "2", "3"], ["2", "4", "6"])
    assert result.total_tests == 3
    assert result.passed == 3
    assert result.accuracy == 100.0
    print("[OK] Teste 5 passou")
    
    # Teste 6: Execução em lote
    print("\n[TESTE 6] batch_execute - lote")
    codes = ["print(1)", "print(2)", "print(3)"]
    results = api.batch_execute(codes)
    assert len(results) == 3
    assert all(r.success for r in results)
    print("[OK] Teste 6 passou")
    
    # Teste 7: Relatório de segurança
    print("\n[TESTE 7] get_security_report - relatório")
    report = api.get_security_report("import os; os.system('dir')")
    assert not report.is_safe
    assert report.risk_level == "CRITICAL"
    assert len(report.recommendations) > 0
    print("[OK] Teste 7 passou")
    
    # Teste 8: Conversão para dict
    print("\n[TESTE 8] to_dict - conversão")
    result = api.execute_code("print('test')")
    result_dict = api.to_dict(result)
    assert isinstance(result_dict, dict)
    assert 'success' in result_dict
    assert 'stdout' in result_dict
    print("[OK] Teste 8 passou")
    
    # Teste 9: Conversão para JSON
    print("\n[TESTE 9] to_json - conversão")
    result = api.execute_code("print('test')")
    result_json = api.to_json(result)
    assert isinstance(result_json, str)
    parsed = json.loads(result_json)
    assert parsed['success'] == True
    print("[OK] Teste 9 passou")
    
    # Teste 10: Timeout
    print("\n[TESTE 10] execute_code - timeout")
    result = api.execute_code("while True: pass", timeout=2)
    assert not result.success
    assert result.error_type == "Timeout"
    print("[OK] Teste 10 passou")
    
    print("\n" + "=" * 70)
    print("[TESTE] Verificação concluída! 10/10 testes passaram.")
    print("=" * 70)
    print("\n📋 RESUMO DA API:")
    print("   • execute_code: ✅ Execução segura de código")
    print("   • execute_file: ✅ Execução segura de arquivo")
    print("   • validate_code: ✅ Validação AST (sem execução)")
    print("   • evaluate_io: ✅ Avaliação I/O para ML")
    print("   • batch_execute: ✅ Execução em lote")
    print("   • get_security_report: ✅ Relatório de segurança")
    print("   • to_dict/to_json: ✅ Conversão para JSON/Pandas")
