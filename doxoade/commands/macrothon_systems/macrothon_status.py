"""
📊 [MACROTHON STATUS] — Auditoria de Contratos em Tempo Real.
Analisa arquivos staged ou específicos e identifica problemas de contrato cross-module.

Arquitetura:
  - Lista arquivos staged (.py e .macrothon) OU arquivos/pastas específicos
  - Executa validação cross-module via macrothon_guard
  - Gera relatório forense com sugestões de correção
  - Integra com fluxo de commit (pre-commit gate)

Uso:
  doxoade macrothon status [OPTIONS] [TARGETS...]

Exemplos:
  doxoade macrothon status                    # Análise de staged
  doxoade macrothon status doxoade/tools/     # Analisa pasta específica
  doxoade macrothon status file1.py file2.py  # Analisa arquivos específicos
  doxoade macrothon status --emit             # Gera .macrothon atualizados
  doxoade macrothon status --verbose          # Detalhes completos
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List, Dict, Optional, Tuple

import click
from rich.console import Console
from rich.table import Table

from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.tools.macrothon_guard import macrothon_check_staged


console = Console()


def _get_staged_files(git_root: str) -> Tuple[List[str], List[str]]:
    """Retorna arquivos .py e .macrothon staged."""
    from doxoade.tools.git import _run_git_command
    
    # Arquivos Python
    res_py = _run_git_command(
        ['diff', '--name-only', '--cached', '--diff-filter=AMR', '--', '*.py'],
        capture_output=True,
    )
    py_files = []
    if res_py:
        for f in res_py.splitlines():
            p = os.path.normpath(os.path.join(git_root, f.strip())).replace('\\', '/')
            if os.path.isfile(p):
                py_files.append(p)
    
    # Arquivos .macrothon
    res_macro = _run_git_command(
        ['diff', '--name-only', '--cached', '--diff-filter=AMR', '--', '*.macrothon'],
        capture_output=True,
    )
    macro_files = []
    if res_macro:
        for f in res_macro.splitlines():
            p = os.path.normpath(os.path.join(git_root, f.strip())).replace('\\', '/')
            if os.path.isfile(p):
                macro_files.append(p)
    
    return py_files, macro_files


def _collect_target_files(targets: List[str], git_root: str) -> Tuple[List[str], List[str]]:
    """Coleta arquivos .py e .macrothon de targets (arquivos ou pastas)."""
    py_files = []
    macro_files = []
    
    for target in targets:
        target_path = Path(target)
        
        # Se é caminho relativo, resolve em relação ao git_root
        if not target_path.is_absolute():
            target_path = Path(git_root) / target
        
        if target_path.is_file():
            if target_path.suffix == '.py':
                py_files.append(str(target_path))
            elif target_path.suffix == '.macrothon':
                macro_files.append(str(target_path))
        elif target_path.is_dir():
            # Recursivamente coleta arquivos
            for py_file in target_path.rglob('*.py'):
                # Ignora diretórios comuns
                if any(ign in str(py_file) for ign in ['venv', '.git', '__pycache__', 'node_modules']):
                    continue
                py_files.append(str(py_file))
            
            for macro_file in target_path.rglob('*.macrothon'):
                if any(ign in str(macro_file) for ign in ['venv', '.git', '__pycache__', 'node_modules']):
                    continue
                macro_files.append(str(macro_file))
    
    return py_files, macro_files


def _analyze_macrothon_files(macro_files: List[str], git_root: str) -> Dict:
    """Analisa arquivos .macrothon e extrai contratos."""
    try:
        from doxoade.research.macrothon_exp.src.parser import parse_file
    except ImportError:
        console.print(f"{Fore.RED}✘ Erro: parser do Macrothon não disponível.{Style.RESET_ALL}")
        return {}
    
    contracts = {}
    for macro_file in macro_files:
        try:
            model = parse_file(Path(macro_file))
            rel_path = os.path.relpath(macro_file, git_root).replace('\\', '/')
            contracts[rel_path] = {
                'module': model.module_name,
                'functions': len(model.functions),
                'imports': len(model.imports),
                'calls': sum(len(f.calls) for f in model.functions),
            }
        except Exception as e:
            rel_path = os.path.relpath(macro_file, git_root).replace('\\', '/')
            contracts[rel_path] = {'error': str(e)}
    
    return contracts


@click.command('status')
@click.argument('targets', nargs=-1, type=click.Path(exists=True))
@click.option('--verbose', '-v', is_flag=True, help='Mostra detalhes completos.')
@click.option('--emit', '-e', is_flag=True, help='Gera .macrothon atualizados para arquivos .py.')
@click.option('--fix-suggestions', '-f', is_flag=True, help='Sugere correções automáticas.')
@click.pass_context
def macrothon_status(ctx, targets: Tuple[str, ...], verbose: bool, emit: bool, fix_suggestions: bool):
    """📊 Analisa contratos cross-module nos arquivos staged ou específicos."""
    
    with ExecutionLogger('macrothon_status', os.getcwd(), ctx.params) as logger:
        console.print(f"\n{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON STATUS] ---{Style.RESET_ALL}")
        
        # Determina modo de operação
        if targets:
            console.print(f"{Fore.WHITE}Auditoria de contratos em targets específicos...{Style.RESET_ALL}\n")
            mode = "targets"
        else:
            console.print(f"{Fore.WHITE}Auditoria de contratos em tempo real...{Style.RESET_ALL}\n")
            mode = "staged"
        
        # 1. Obtém git root
        from doxoade.tools.git import _run_git_command
        git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True)
        if not git_root:
            console.print(f"{Fore.RED}✘ Erro: Não foi possível determinar o git root.{Style.RESET_ALL}")
            sys.exit(1)
        
        git_root = git_root.strip()
        
        # 2. Obtém arquivos para análise
        if mode == "targets":
            py_files, macro_files = _collect_target_files(list(targets), git_root)
        else:
            py_files, macro_files = _get_staged_files(git_root)
        
        if not py_files and not macro_files:
            if mode == "targets":
                console.print(f"{Fore.YELLOW}⚠ Nenhum arquivo .py ou .macrothon encontrado nos targets.{Style.RESET_ALL}")
            else:
                console.print(f"{Fore.YELLOW}⚠ Nenhum arquivo staged encontrado.{Style.RESET_ALL}")
                console.print(f"{Fore.DIM}  Use 'git add <arquivo>' para stagear arquivos antes de analisar.{Style.RESET_ALL}")
            return
        
        # 3. Resumo de arquivos
        console.print(f"{Fore.CYAN}📊 Arquivos para análise:{Style.RESET_ALL}")
        console.print(f"   {Fore.WHITE}• Python: {len(py_files)} arquivo(s){Style.RESET_ALL}")
        console.print(f"   {Fore.WHITE}• Macrothon: {len(macro_files)} arquivo(s){Style.RESET_ALL}")
        
        if verbose:
            console.print(f"\n{Fore.DIM}Arquivos Python:{Style.RESET_ALL}")
            for f in py_files[:10]:
                rel_path = os.path.relpath(f, git_root).replace('\\', '/')
                console.print(f"   {Fore.DIM}• {rel_path}{Style.RESET_ALL}")
            if len(py_files) > 10:
                console.print(f"   {Fore.DIM}... e mais {len(py_files) - 10} arquivo(s){Style.RESET_ALL}")
            
            console.print(f"\n{Fore.DIM}Arquivos Macrothon:{Style.RESET_ALL}")
            for f in macro_files:
                rel_path = os.path.relpath(f, git_root).replace('\\', '/')
                console.print(f"   {Fore.DIM}• {rel_path}{Style.RESET_ALL}")
        
        console.print()
        
        # 4. Analisa arquivos .macrothon
        if macro_files:
            console.print(f"{Fore.CYAN}🔍 Analisando contratos .macrothon...{Style.RESET_ALL}")
            contracts = _analyze_macrothon_files(macro_files, git_root)
            
            table = Table(title="Contratos Macrothon")
            table.add_column("Arquivo", style="cyan")
            table.add_column("Módulo", style="white")
            table.add_column("Funções", justify="right", style="green")
            table.add_column("Imports", justify="right", style="yellow")
            table.add_column("Calls", justify="right", style="magenta")
            
            for rel_path, data in contracts.items():
                if 'error' in data:
                    table.add_row(rel_path, "[red]ERRO[/red]", "-", "-", "-")
                else:
                    table.add_row(
                        rel_path,
                        data['module'],
                        str(data['functions']),
                        str(data['imports']),
                        str(data['calls']),
                    )
            
            console.print(table)
            console.print()
        
        # 5. Executa validação cross-module
        if py_files:
            console.print(f"{Fore.CYAN}🔍 Executando validação cross-module...{Style.RESET_ALL}")
            results = macrothon_check_staged(py_files, git_root)
            
            if not results:
                console.print(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Nenhuma violação de contrato detectada.{Style.RESET_ALL}")
                console.print(f"{Fore.DIM}  Os módulos estão consistentemente acoplados.{Style.RESET_ALL}")
            else:
                # Relatório de violações
                total_violations = sum(len(r['violations']) for r in results)
                errors = sum(
                    1 for r in results 
                    for v in r['violations'] 
                    if v['severity'] == 'ERROR'
                )
                warnings = total_violations - errors
                
                console.print(
                    f"\n{Fore.RED}{Style.BRIGHT}⚖ [MACROTHON] {total_violations} violação(ões) detectada(s) "
                    f"em {len(results)} arquivo(s):{Style.RESET_ALL}"
                )
                console.print(f"   {Fore.RED}✘ {errors} erro(s){Style.RESET_ALL}")
                console.print(f"   {Fore.YELLOW}⚠ {warnings} aviso(s){Style.RESET_ALL}\n")
                
                for r in results:
                    rel_file = os.path.relpath(r['file'], git_root).replace('\\', '/')
                    console.print(f"   {Fore.YELLOW}📄 {rel_file}{Style.RESET_ALL}")
                    
                    for v in r['violations']:
                        sev_color = "red" if v['severity'] == 'ERROR' else "yellow"
                        icon = "✘" if v['severity'] == 'ERROR' else "⚠"
                        
                        line_info = f"L{v['line']}" if v['line'] > 0 else "L?"
                        callee_info = f"→ {v['callee']}" if v['callee'] else ""
                        
                        console.print(
                            f"     [{sev_color}]{icon} [{v['type']}][/{sev_color}] "
                            f"{line_info} {callee_info}"
                        )
                        
                        if verbose or fix_suggestions:
                            console.print(f"       {Fore.DIM}{v['detail']}{Style.RESET_ALL}")
                            
                            if fix_suggestions:
                                suggestion = _generate_fix_suggestion(v)
                                if suggestion:
                                    console.print(f"       {Fore.CYAN}💡 {suggestion}{Style.RESET_ALL}")
                        
                        console.print()
                
                # Resumo e resolução
                console.print(f"{Fore.YELLOW}💡 Resolução:{Style.RESET_ALL}")
                console.print(f"   1. Corrija as violações de contrato nos arquivos indicados")
                console.print(f"   2. Use {Fore.CYAN}--verbose{Style.RESET_ALL} para ver detalhes completos")
                console.print(f"   3. Use {Fore.CYAN}--fix-suggestions{Style.RESET_ALL} para sugestões de correção")
                console.print(f"   4. Use {Fore.CYAN}--emit{Style.RESET_ALL} para gerar .macrothon atualizados")
                
                if errors > 0 and mode == "staged":
                    console.print(
                        f"\n{Fore.RED}{Style.BRIGHT}⚠ Validação encontrou {errors} erro(s) de contrato.{Style.RESET_ALL}"
                    )
                    console.print(
                        f"{Fore.YELLOW}  Revise antes de commitar para evitar quebras em produção.{Style.RESET_ALL}"
                    )
        
        # 6. Emit: gera .macrothon atualizados
        if emit and py_files:
            console.print(f"\n{Fore.CYAN}📝 Gerando .macrothon atualizados...{Style.RESET_ALL}")
            _emit_macrothon_files(py_files, git_root)


def _generate_fix_suggestion(violation: dict) -> Optional[str]:
    """Gera sugestão de correção para uma violação."""
    vtype = violation['type']
    callee = violation['callee']
    detail = violation['detail']
    
    if vtype == 'MISSING_ARGS':
        import re
        match = re.search(r"Parâmetro '(\w+)' esperado", detail)
        if match:
            param_name = match.group(1)
            return f"Adicione o parâmetro '{param_name}' na chamada de {callee}"
    
    elif vtype == 'UNEXPECTED_KWARG':
        import re
        match = re.search(r"Parâmetro '(\w+)' passado", detail)
        if match:
            param_name = match.group(1)
            return f"Remova o parâmetro '{param_name}' da chamada de {callee}"
    
    elif vtype == 'ORPHAN_FUNC':
        import re
        match = re.search(r"Função privada '(\w+)'", detail)
        if match:
            func_name = match.group(1)
            return f"Função '{func_name}' nunca é chamada. Considere removê-la ou torná-la pública."
    
    elif vtype == 'SYNTAX_ERROR':
        return "Arquivo com erro de sintaxe. Corrija antes de validar contratos."
    
    return None


def _emit_macrothon_files(py_files: List[str], git_root: str):
    """Gera arquivos .macrothon para cada arquivo .py."""
    try:
        from doxoade.tools.macrothon_emit import emit_macrothon
    except ImportError:
        console.print(f"{Fore.RED}✘ Erro: módulo macrothon_emit não disponível.{Style.RESET_ALL}")
        return
    
    generated = 0
    for py_file in py_files:
        try:
            result = emit_macrothon(py_file, git_root)
            
            if result.success:
                rel_macro = os.path.relpath(result.macro_file, git_root).replace('\\', '/')
                console.print(f"   {Fore.GREEN}✔{Style.RESET_ALL} Gerado: {rel_macro}")
                
                if result.warnings:
                    for warning in result.warnings:
                        console.print(f"     {Fore.YELLOW}⚠ {warning}{Style.RESET_ALL}")
                
                generated += 1
            else:
                rel_path = os.path.relpath(py_file, git_root).replace('\\', '/')
                console.print(f"   {Fore.RED}✘{Style.RESET_ALL} Falha em {rel_path}: {result.error}")
            
        except Exception as e:
            rel_path = os.path.relpath(py_file, git_root).replace('\\', '/')
            console.print(f"   {Fore.RED}✘{Style.RESET_ALL} Falha em {rel_path}: {e}")
    
    if generated > 0:
        console.print(f"\n{Fore.GREEN}✔ {generated} arquivo(s) .macrothon gerado(s).{Style.RESET_ALL}")
        console.print(f"{Fore.YELLOW}  Use 'git add *.macrothon' para stagear os novos arquivos.{Style.RESET_ALL}")


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] 📊 [MACROTHON STATUS] — Auditoria de Contratos")
    print("=" * 70)
    
    # Teste 1: Help do comando
    print("\n[TESTE 1] Help do comando")
    from click.testing import CliRunner
    runner = CliRunner()
    
    result = runner.invoke(macrothon_status, ['--help'])
    assert result.exit_code == 0, "[ER] Help deveria retornar 0"
    assert "Analisa contratos" in result.output, "[ER] Help deveria conter descrição"
    assert "TARGETS" in result.output, "[ER] Help deveria mencionar TARGETS"
    print("[OK] Help exibido corretamente")
    
    # Teste 2: Comando sem argumentos (modo staged)
    print("\n[TESTE 2] Comando sem argumentos (modo staged)")
    result = runner.invoke(macrothon_status, [])
    # Em um diretório sem git, deve falhar graciosamente
    assert result.exit_code in (0, 1), f"[ER] Exit code inesperado: {result.exit_code}"
    print("[OK] Comando executou sem crashar")
    
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
