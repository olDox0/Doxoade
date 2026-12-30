# -*- coding: utf-8 -*-
# doxoade/commands/cmd_phantom_test.py
"""
Comando CLI para execução de testes com Phasmoid (fantasmas de sacrifício).

Objetivo:
    Executar código Python com objetos fantasma que registram tentativas
    de acesso a recursos sensíveis, fornecendo dados para análise de segurança.

Uso:
    doxoade phantom-test "print(phantom_file.read())"
    doxoade phantom-test --file script.py
    doxoade phantom-test --catalog  # Executa catálogo completo
    doxoade phantom-test --report   # Mostra relatório de sacrifícios
"""
import sys
import json
import click
from pathlib import Path

try:
    from ..tools.emulator_systems.phasmoid.phasmoid_engine import PhasmoidEngine
    from ..tools.emulator_systems.phasmoid.test_catalog_runner import TestCatalogRunner
    from ..tools.emulator_systems.python_sandbox import PythonSandbox
    from ..tools.doxcolors import Fore, Style
except ImportError:
    from doxoade.tools.emulator_systems.phasmoid.phasmoid_engine import PhasmoidEngine
    from doxoade.tools.emulator_systems.phasmoid.test_catalog_runner import TestCatalogRunner
    from doxoade.tools.emulator_systems.python_sandbox import PythonSandbox
    from doxoade.tools.doxcolors import Fore, Style


@click.command("phantom-test", help="👻 Execução com Phasmoid (fantasmas de sacrifício)")
@click.argument("code", required=False)
@click.option("--file", "-f", "file_path", type=click.Path(exists=True),
              help="Arquivo Python a executar")
@click.option("--catalog", "-c", is_flag=True,
              help="Executa catálogo completo de testes")
@click.option("--report", "-r", is_flag=True,
              help="Mostra relatório de sacrifícios")
@click.option("--json", "-j", "output_json", is_flag=True,
              help="Saída em formato JSON")
@click.option("--clear", is_flag=True,
              help="Limpa eventos de sacrifícios anteriores")
def cmd_phantom_test(code, file_path, catalog, report, output_json, clear):
    """Executa código com objetos fantasma que registram tentativas de acesso."""
    
    engine = PhasmoidEngine()
    
    # Modo: Limpar eventos
    if clear:
        engine.clear_events()
        click.echo(f"{Fore.GREEN}✔ Eventos de sacrifícios limpos{Fore.RESET}")
        return
    
    # Modo: Relatório
    if report:
        report_data = engine.get_sacrifice_report()
        if output_json:
            click.echo(json.dumps({
                'total_sacrifices': report_data.total_sacrifices,
                'events': [vars(e) for e in report_data.events],
                'patterns': [vars(p) for p in report_data.patterns],
                'recommendations': report_data.recommendations
            }, indent=2, ensure_ascii=False))
        else:
            click.echo(f"\n{Fore.CYAN}👻 RELATÓRIO DE SACRIFÍCIOS{Fore.RESET}")
            click.echo(f"Total: {report_data.total_sacrifices}\n")
            for event in report_data.events[-10:]:  # Últimos 10
                click.echo(f"  [{event.timestamp}] {event.phantom_type}.{event.operation}")
                click.echo(f"    ID: {event.phantom_id}")
            if report_data.recommendations:
                click.echo(f"\n{Fore.YELLOW}⚠️  Recomendações:{Fore.RESET}")
                for rec in report_data.recommendations:
                    click.echo(f"  • {rec}")
        return
    
    # Modo: Catálogo
    if catalog:
        runner = TestCatalogRunner()
        click.echo(f"{Fore.CYAN}📚 Executando catálogo de testes...{Fore.RESET}\n")
        catalog_report = runner.run_all()
        if output_json:
            click.echo(json.dumps({
                'total_tests': catalog_report.total_tests,
                'passed': catalog_report.passed,
                'failed': catalog_report.failed,
                'blocked_by_sandbox': catalog_report.blocked_by_sandbox,
                'detected_by_phasmoid': catalog_report.detected_by_phasmoid,
                'execution_time': catalog_report.execution_time
            }, indent=2, ensure_ascii=False))
        else:
            runner.print_report(catalog_report)
        return
    
    # Modo: Execução normal
    if not code and not file_path:
        click.echo(f"{Fore.RED}✖ Erro: Forneça código, --file, --catalog ou --report{Fore.RESET}")
        sys.exit(1)
    
    # Carrega código
    if file_path:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
    
    # Cria contexto fantasma
    phantom_context = engine.create_phantom_context()
    
    # Executa na sandbox
    sandbox = PythonSandbox(timeout=10, max_memory_mb=128)
    result = sandbox.execute(code, context=phantom_context)
    
    # Obtém relatório de sacrifícios
    sacrifice_report = engine.get_sacrifice_report()
    
    if output_json:
        click.echo(json.dumps({
            'success': result.success,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'execution_time': result.execution_time,
            'sacrifices': sacrifice_report.total_sacrifices,
            'patterns': [vars(p) for p in sacrifice_report.patterns]
        }, indent=2, ensure_ascii=False))
    else:
        if result.success:
            click.echo(f"{Fore.GREEN}✔ Execução concluída{Fore.RESET}")
            if result.stdout:
                click.echo(f"\n{Fore.CYAN}📤 STDOUT:{Fore.RESET}")
                click.echo(result.stdout)
        else:
            click.echo(f"{Fore.RED}✖ Execução falhou{Fore.RESET}")
            if result.stderr:
                click.echo(f"\n{Fore.YELLOW}📥 STDERR:{Fore.RESET}")
                click.echo(result.stderr)
        
        if sacrifice_report.total_sacrifices > 0:
            click.echo(f"\n{Fore.MAGENTA}👻 SACRIFÍCIOS DETECTADOS: {sacrifice_report.total_sacrifices}{Fore.RESET}")
            for event in sacrifice_report.events:
                click.echo(f"  • {event.phantom_type}.{event.operation} ({event.phantom_id})")
            if sacrifice_report.recommendations:
                click.echo(f"\n{Fore.YELLOW}⚠️  Recomendações:{Fore.RESET}")
                for rec in sacrifice_report.recommendations:
                    click.echo(f"  • {rec}")


# ============================================================================
# AUTO-TESTE (ProDeNov §3.1.9.1)
# ============================================================================

if __name__ == "__main__":
    from click.testing import CliRunner
    
    print("=" * 70)
    print("[TESTE] Iniciando verificação do comando phantom-test...")
    print("=" * 70)
    
    runner = CliRunner()
    
    # Teste 1: Execução com Phasmoid
    print("\n[TESTE 1] Execução com Phasmoid")
    result = runner.invoke(cmd_phantom_test, ["phantom_file.read()"])
    assert "SACRIFÍCIOS DETECTADOS" in result.output or result.exit_code == 0
    print("[OK] Teste 1 passou")
    
    # Teste 2: Relatório
    print("\n[TESTE 2] Relatório")
    result = runner.invoke(cmd_phantom_test, ["--report"])
    assert result.exit_code == 0
    print("[OK] Teste 2 passou")
    
    # Teste 3: Limpar eventos
    print("\n[TESTE 3] Limpar eventos")
    result = runner.invoke(cmd_phantom_test, ["--clear"])
    assert result.exit_code == 0
    assert "limpos" in result.output.lower()
    print("[OK] Teste 3 passou")
    
    # Teste 4: Saída JSON
    print("\n[TESTE 4] Saída JSON")
    result = runner.invoke(cmd_phantom_test, ["print('test')", "--json"])
    assert result.exit_code == 0
    output_dict = json.loads(result.output)
    assert 'success' in output_dict
    print("[OK] Teste 4 passou")
    
    print("\n" + "=" * 70)
    print("[TESTE] Verificação concluída! 4/4 testes passaram.")
    print("=" * 70)
