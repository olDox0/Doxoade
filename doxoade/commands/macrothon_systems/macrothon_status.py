"""
📊 [MACROTHON STATUS] — Auditoria de Contratos em Tempo Real.
Analisa arquivos staged e identifica problemas de contrato cross-module.

Arquitetura:
  - Lista arquivos staged (.py e .macrothon)
  - Executa validação cross-module via macrothon_guard
  - Gera relatório forense com sugestões de correção
  - Integra com fluxo de commit (pre-commit gate)

Uso:
  doxoade macrothon status [OPTIONS]

Exemplos:
  doxoade macrothon status                    # Análise básica
  doxoade macrothon status --verbose          # Detalhes completos
  doxoade macrothon status --emit             # Gera .macrothon atualizados
  doxoade macrothon status --fix-suggestions  # Sugere correções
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


def _analyze_macrothon_files(macro_files: List[str], git_root: str) -> Dict:
    """Analisa arquivos .macrothon staged e extrai contratos."""
    from doxoade.research.macrothon_exp.src.parser import parse_file
    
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
@click.option('--verbose', '-v', is_flag=True, help='Mostra detalhes completos.')
@click.option('--emit', '-e', is_flag=True, help='Gera .macrothon atualizados para arquivos .py staged.')
@click.option('--fix-suggestions', '-f', is_flag=True, help='Sugere correções automáticas.')
@click.pass_context
def macrothon_status(ctx, verbose: bool, emit: bool, fix_suggestions: bool):
    """📊 Analisa contratos cross-module nos arquivos staged."""
    
    with ExecutionLogger('macrothon_status', os.getcwd(), ctx.params) as logger:
        console.print(f"\n{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON STATUS] ---{Style.RESET_ALL}")
        console.print(f"{Fore.WHITE}Auditoria de contratos em tempo real...{Style.RESET_ALL}\n")
        
        # 1. Obtém git root
        from doxoade.tools.git import _run_git_command
        git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True)
        if not git_root:
            console.print(f"{Fore.RED}✘ Erro: Não foi possível determinar o git root.{Style.RESET_ALL}")
            sys.exit(1)
        
        git_root = git_root.strip()
        
        # 2. Obtém arquivos staged
        py_files, macro_files = _get_staged_files(git_root)
        
        if not py_files and not macro_files:
            console.print(f"{Fore.YELLOW}⚠ Nenhum arquivo staged encontrado.{Style.RESET_ALL}")
            console.print(f"{Fore.DIM}  Use 'git add <arquivo>' para stagear arquivos antes de analisar.{Style.RESET_ALL}")
            return
        
        # 3. Resumo de arquivos staged
        console.print(f"{Fore.CYAN}📊 Arquivos staged:{Style.RESET_ALL}")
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
        
        # 4. Analisa arquivos .macrothon staged
        if macro_files:
            console.print(f"{Fore.CYAN}🔍 Analisando contratos .macrothon...{Style.RESET_ALL}")
            contracts = _analyze_macrothon_files(macro_files, git_root)
            
            table = Table(title="Contratos Macrothon Staged")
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
                console.print(f"{Fore.DIM}  Os módulos staged estão consistentemente acoplados.{Style.RESET_ALL}")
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
                
                if errors > 0:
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
    """Gera arquivos .macrothon para cada arquivo .py staged."""
    from doxoade.research.macrothon_exp.src.extractor import extract_file
    
    generated = 0
    for py_file in py_files:
        try:
            # Determina nome do módulo
            rel_path = os.path.relpath(py_file, git_root).replace('\\', '/')
            module_name = rel_path.replace('/', '.').replace('.py', '')
            
            # Extrai contrato
            macrothon_content = extract_file(Path(py_file), module_name)
            
            # Salva .macrothon ao lado do .py
            macro_path = Path(py_file).with_suffix('.macrothon')
            macro_path.write_text(macrothon_content, encoding='utf-8')
            
            rel_macro = os.path.relpath(macro_path, git_root).replace('\\', '/')
            console.print(f"   {Fore.GREEN}✔{Style.RESET_ALL} Gerado: {rel_macro}")
            generated += 1
            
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
    print("[OK] Help exibido corretamente")
    
    # Teste 2: Comando sem arquivos staged (simulado)
    print("\n[TESTE 2] Comando sem arquivos staged")
    result = runner.invoke(macrothon_status, [])
    # Em um diretório sem git, deve falhar graciosamente
    assert result.exit_code in (0, 1), f"[ER] Exit code inesperado: {result.exit_code}"
    print("[OK] Comando executou sem crashar")
    
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
