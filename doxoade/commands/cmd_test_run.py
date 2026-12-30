# -*- coding: utf-8 -*-
# doxoade/commands/cmd_test_run.py
"""
Comando CLI para execução segura de código Python via Sandbox v2.0.

Objetivo:
    Executar código Python de forma isolada e segura, com análise AST profunda,
    builtins restritos, timeout configurável e captura de stdout/stderr.

Uso:
    doxoade test-run "print('Hello')"
    doxoade test-run --file script.py
    doxoade test-run --file script.py --context '{"x": 10}' --timeout 10
    doxoade test-run --validate-only script.py
    doxoade test-run --evaluate --inputs "1,2,3" --expected "6"

Especificações:
    - Sandbox v2.0 (in-process com AST validation)
    - 100% de bloqueio de vetores de ataque conhecidos
    - Timeout via watchdog thread
    - Captura completa de stdout/stderr
    - Suporte a contexto JSON para variáveis
    - Modo de validação AST (sem execução)
    - Modo de avaliação I/O para ML
"""
import sys
import json
import time
import click
from pathlib import Path
from typing import Optional, Dict, Any

# Importação da Sandbox v2.0
try:
    from ..tools.emulator_systems.python_sandbox import PythonSandbox, SandboxResult
except ImportError:
    from doxoade.tools.emulator_systems.python_sandbox import PythonSandbox, SandboxResult

# Importação de cores do Doxoade
try:
    from ..tools.doxcolors import Fore, Style
except ImportError:
    try:
        from doxoade.tools.doxcolors import Fore, Style
    except ImportError:
        class Fore:
            GREEN = RED = YELLOW = CYAN = RESET = ""
        class Style:
            BRIGHT = RESET_ALL = ""


@click.command("test-run", help="🔒 Execução segura de código Python via Sandbox v2.0")
@click.argument("code", required=False)
@click.option("--file", "-f", "file_path", type=click.Path(exists=True),
              help="Arquivo Python a executar")
@click.option("--context", "-c", "context_json", type=str,
              help="Contexto JSON para variáveis (ex: '{\"x\": 10}')")
@click.option("--timeout", "-t", "timeout", type=int, default=10,
              help="Timeout em segundos (padrão: 10)")
@click.option("--memory", "-m", "max_memory", type=int, default=128,
              help="Memória máxima em MB (padrão: 128)")
@click.option("--validate-only", "-v", is_flag=True,
              help="Apenas validar código via AST (sem execução)")
@click.option("--evaluate", "-e", is_flag=True,
              help="Modo avaliação I/O (para ML)")
@click.option("--inputs", "-i", "inputs_str", type=str,
              help="Inputs separados por vírgula (para --evaluate)")
@click.option("--expected", "-x", "expected_str", type=str,
              help="Outputs esperados separados por vírgula (para --evaluate)")
@click.option("--json", "-j", "output_json", is_flag=True,
              help="Saída em formato JSON")
@click.option("--quiet", "-q", is_flag=True,
              help="Saída mínima (apenas success/failure)")
def cmd_test_run(code, file_path, context_json, timeout, max_memory,
                 validate_only, evaluate, inputs_str, expected_str,
                 output_json, quiet):
    """Executa código Python de forma segura via Sandbox v2.0."""
    
    start_time = time.time()
    
    # =========================================================================
    # VALIDAÇÃO DE ENTRADAS
    # =========================================================================
    if not code and not file_path:
        click.echo(f"{Fore.RED}✖ Erro: Forneça código ou --file{Fore.RESET}")
        sys.exit(1)
    
    if code and file_path:
        click.echo(f"{Fore.RED}✖ Erro: Forneça código OU --file, não ambos{Fore.RESET}")
        sys.exit(1)
    
    # =========================================================================
    # CARREGA CÓDIGO
    # =========================================================================
    if file_path:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            source = f"file:{file_path}"
        except Exception as e:
            click.echo(f"{Fore.RED}✖ Erro ao ler arquivo: {e}{Fore.RESET}")
            sys.exit(1)
    else:
        source = "inline"
    
    # =========================================================================
    # PARSA CONTEXTO
    # =========================================================================
    context = {}
    if context_json:
        try:
            context = json.loads(context_json)
        except json.JSONDecodeError as e:
            click.echo(f"{Fore.RED}✖ Erro ao parsear contexto JSON: {e}{Fore.RESET}")
            sys.exit(1)
    
    # =========================================================================
    # CRIA SANDBOX
    # =========================================================================
    sandbox = PythonSandbox(timeout=timeout, max_memory_mb=max_memory)
    
    # =========================================================================
    # MODO: VALIDAÇÃO APENAS
    # =========================================================================
    if validate_only:
        is_safe, blocked = sandbox.analyze_code(code)
        result = {
            "mode": "validate",
            "source": source,
            "is_safe": is_safe,
            "blocked_operations": blocked,
            "execution_time": time.time() - start_time
        }
        
        if output_json:
            click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            if is_safe:
                click.echo(f"{Fore.GREEN}✔ Código seguro (AST validation){Fore.RESET}")
            else:
                click.echo(f"{Fore.RED}✖ Código inseguro:{Fore.RESET}")
                for op in blocked:
                    click.echo(f"  • {op}")
        
        sys.exit(0 if is_safe else 1)
    
    # =========================================================================
    # MODO: AVALIAÇÃO I/O (para ML)
    # =========================================================================
    if evaluate:
        if not inputs_str or not expected_str:
            click.echo(f"{Fore.RED}✖ Erro: --evaluate requer --inputs e --expected{Fore.RESET}")
            sys.exit(1)
        
        inputs = [i.strip() for i in inputs_str.split(',')]
        expected = [e.strip() for e in expected_str.split(',')]
        
        if len(inputs) != len(expected):
            click.echo(f"{Fore.RED}✖ Erro: --inputs e --expected devem ter mesmo tamanho{Fore.RESET}")
            sys.exit(1)
        
        # Executa para cada input
        results = []
        for inp, exp in zip(inputs, expected):
            # Injeta input como variável
            test_context = {**context, 'input': inp}
            result = sandbox.execute(code, context=test_context)
            
            # Compara output com expected
            actual_output = result.stdout.strip()
            passed = actual_output == exp
            
            results.append({
                "input": inp,
                "expected": exp,
                "actual": actual_output,
                "passed": passed,
                "success": result.success,
                "error": result.error_type
            })
        
        # Calcula métricas
        total = len(results)
        passed_count = sum(1 for r in results if r['passed'])
        accuracy = (passed_count / total * 100) if total > 0 else 0
        
        result = {
            "mode": "evaluate",
            "source": source,
            "total_tests": total,
            "passed": passed_count,
            "accuracy": accuracy,
            "results": results,
            "execution_time": time.time() - start_time
        }
        
        if output_json:
            click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            click.echo(f"\n{Fore.CYAN}📊 AVALIAÇÃO I/O{Fore.RESET}")
            click.echo(f"Total: {total} | Passou: {passed_count} | Precisão: {accuracy:.1f}%\n")
            for i, r in enumerate(results, 1):
                status = f"{Fore.GREEN}✔" if r['passed'] else f"{Fore.RED}✖"
                click.echo(f"{status} Teste {i}{Fore.RESET}")
                click.echo(f"  Input:    {r['input']}")
                click.echo(f"  Esperado: {r['expected']}")
                click.echo(f"  Atual:    {r['actual']}")
        
        sys.exit(0 if accuracy == 100 else 1)
    
    # =========================================================================
    # MODO: EXECUÇÃO NORMAL
    # =========================================================================
    result = sandbox.execute(code, context=context)
    
    result_dict = {
        "mode": "execute",
        "source": source,
        "success": result.success,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "exit_code": result.exit_code,
        "execution_time": result.execution_time,
        "error_type": result.error_type,
        "blocked_operations": result.blocked_operations
    }
    
    if output_json:
        click.echo(json.dumps(result_dict, indent=2, ensure_ascii=False))
    elif quiet:
        click.echo("OK" if result.success else "FAIL")
    else:
        if result.success:
            click.echo(f"{Fore.GREEN}✔ Execução bem-sucedida em {result.execution_time:.3f}s{Fore.RESET}")
            if result.stdout:
                click.echo(f"\n{Fore.CYAN}📤 STDOUT:{Fore.RESET}")
                click.echo(result.stdout)
        else:
            click.echo(f"{Fore.RED}✖ Execução falhou{Fore.RESET}")
            if result.error_type:
                click.echo(f"  Tipo: {result.error_type}")
            if result.blocked_operations:
                click.echo(f"  Operações bloqueadas:")
                for op in result.blocked_operations:
                    click.echo(f"    • {op}")
            if result.stderr:
                click.echo(f"\n{Fore.YELLOW}📥 STDERR:{Fore.RESET}")
                click.echo(result.stderr)
    
    sys.exit(0 if result.success else 1)


# ============================================================================
# AUTO-TESTE (ProDeNov §3.1.9.1)
# ============================================================================

if __name__ == "__main__":
    from click.testing import CliRunner
    
    print("=" * 70)
    print("[TESTE] Iniciando verificação do comando test-run...")
    print("=" * 70)
    
    runner = CliRunner()
    
    # Teste 1: Execução básica
    print("\n[TESTE 1] Execução básica (print)")
    result = runner.invoke(cmd_test_run, ["print('Hello from test-run!')"])
    assert result.exit_code == 0, f"Deveria ter sucesso: {result.output}"
    assert "Hello from test-run!" in result.output
    print("[OK] Teste 1 passou")
    
    # Teste 2: Execução com contexto
    print("\n[TESTE 2] Execução com contexto")
    result = runner.invoke(cmd_test_run, [
        "print(f'x={x}')",
        "--context", '{"x": 42}'
    ])
    assert result.exit_code == 0
    assert "x=42" in result.output
    print("[OK] Teste 2 passou")
    
    # Teste 3: Código inseguro (import os)
    print("\n[TESTE 3] Código inseguro (import os)")
    result = runner.invoke(cmd_test_run, ["import os; os.system('dir')"])
    assert result.exit_code == 1, "Deveria falhar"
    assert "inseguro" in result.output.lower() or "bloqueado" in result.output.lower()
    print("[OK] Teste 3 passou")
    
    # Teste 4: Validação apenas
    print("\n[TESTE 4] Validação apenas (--validate-only)")
    result = runner.invoke(cmd_test_run, [
        "print('safe')",
        "--validate-only"
    ])
    assert result.exit_code == 0
    assert "seguro" in result.output.lower()
    print("[OK] Teste 4 passou")
    
    # Teste 5: Validação de código inseguro
    print("\n[TESTE 5] Validação de código inseguro")
    result = runner.invoke(cmd_test_run, [
        "import os",
        "--validate-only"
    ])
    assert result.exit_code == 1
    print("[OK] Teste 5 passou")
    
    # Teste 6: Modo avaliação I/O
    print("\n[TESTE 6] Modo avaliação I/O")
    code = "print(int(input) * 2)"
    result = runner.invoke(cmd_test_run, [
        code,
        "--evaluate",
        "--inputs", "1,2,3",
        "--expected", "2,4,6"
    ])
    assert result.exit_code == 0
    assert "100.0%" in result.output
    print("[OK] Teste 6 passou")
    
    # Teste 7: Saída JSON
    print("\n[TESTE 7] Saída JSON")
    result = runner.invoke(cmd_test_run, [
        "print('json test')",
        "--json"
    ])
    assert result.exit_code == 0
    output_dict = json.loads(result.output)
    assert output_dict["success"] == True
    assert "json test" in output_dict["stdout"]
    print("[OK] Teste 7 passou")
    
    # Teste 8: Timeout
    print("\n[TESTE 8] Timeout (loop infinito)")
    result = runner.invoke(cmd_test_run, [
        "while True: pass",
        "--timeout", "2"
    ])
    assert result.exit_code == 1
    assert "timeout" in result.output.lower()
    print("[OK] Teste 8 passou")
    
    # Teste 9: Modo quiet
    print("\n[TESTE 9] Modo quiet")
    result = runner.invoke(cmd_test_run, [
        "print('quiet')",
        "--quiet"
    ])
    assert result.exit_code == 0
    assert result.output.strip() == "OK"
    print("[OK] Teste 9 passou")
    
    # Teste 10: Erro sem argumentos
    print("\n[TESTE 10] Erro sem argumentos")
    result = runner.invoke(cmd_test_run, [])
    assert result.exit_code == 1
    print("[OK] Teste 10 passou")
    
    print("\n" + "=" * 70)
    print("[TESTE] Verificação concluída! 10/10 testes passaram.")
    print("=" * 70)
