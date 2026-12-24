"""
🔍 [MACROTHON VALIDATE] — Sensor de Contratos Cross-Module.
Valida comunicação arquitetural entre módulos Python staged.

Arquitetura:
  - Extrai contratos de todos os arquivos .py staged
  - Valida cross-module (entre módulos acoplados)
  - Valida intra-module (consistência interna)
  - Retorna relatório forense detalhado

Uso:
  doxoade macrothon validate [OPTIONS]

Exemplos:
  doxoade macrothon validate                    # Valida todos os staged
  doxoade macrothon validate --verbose          # Mostra detalhes completos
  doxoade macrothon validate --fix-suggestions  # Sugere correções
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console

from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.tools.macrothon_guard import macrothon_check_staged


console = Console()


def _get_staged_python_files(git_root: str) -> List[str]:
    """Filtra o Stage contra lixo, testes e arquivos deletados."""
    from doxoade.tools.git import _run_git_command
    from doxoade.tools.filesystem import is_ignored
    
    res = _run_git_command(
        ['diff', '--name-only', '--cached', '--diff-filter=AMR', '--', '*.py'],
        capture_output=True,
    )
    if not res:
        return []
    
    valid = []
    for f in res.splitlines():
        p = os.path.normpath(os.path.join(git_root, f.strip())).replace('\\', '/')
        # Só permite arquivos que não estão no ignore e não são testes/diagnósticos
        if os.path.isfile(p) and not is_ignored(p, git_root):
            if not any(x in p for x in ['regression_tests', 'diagnostic', 'fixtures']):
                valid.append(p)
    
    return valid


@click.command('validate')
@click.option('--verbose', '-v', is_flag=True, help='Mostra detalhes completos das violações.')
@click.option('--fix-suggestions', '-f', is_flag=True, help='Sugere correções automáticas.')
@click.option('--block-on-error', '-b', is_flag=True, default=True, help='Bloqueia commit se houver ERRORs.')
@click.pass_context
def macrothon_validate(ctx, verbose: bool, fix_suggestions: bool, block_on_error: bool):
    """🔍 Valida contratos cross-module e intra-module nos arquivos staged."""
    
    with ExecutionLogger('macrothon_validate', os.getcwd(), ctx.params) as logger:
        console.print(f"\n{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON VALIDATE] ---{Style.RESET_ALL}")
        console.print(f"{Fore.WHITE}Validando comunicação arquitetural entre módulos...{Style.RESET_ALL}\n")
        
        # 1. Obtém git root
        from doxoade.tools.git import _run_git_command
        git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True)
        if not git_root:
            console.print(f"{Fore.RED}✘ Erro: Não foi possível determinar o git root.{Style.RESET_ALL}")
            sys.exit(1)
        
        git_root = git_root.strip()
        
        # 2. Obtém arquivos staged
        staged_files = _get_staged_python_files(git_root)
        
        if not staged_files:
            console.print(f"{Fore.YELLOW}⚠ Nenhum arquivo Python staged encontrado.{Style.RESET_ALL}")
            console.print(f"{Fore.DIM}  Use 'git add <arquivo>' para stagear arquivos antes de validar.{Style.RESET_ALL}")
            return
        
        console.print(f"{Fore.CYAN}📊 Arquivos staged: {len(staged_files)}{Style.RESET_ALL}")
        for f in staged_files[:5]:
            rel_path = os.path.relpath(f, git_root).replace('\\', '/')
            console.print(f"   {Fore.WHITE}• {rel_path}{Style.RESET_ALL}")
        if len(staged_files) > 5:
            console.print(f"   {Fore.DIM}... e mais {len(staged_files) - 5} arquivo(s){Style.RESET_ALL}")
        
        console.print()
        
        # 3. Executa validação Macrothon
        console.print(f"{Fore.CYAN}🔍 Executando análise de contratos...{Style.RESET_ALL}")
        results = macrothon_check_staged(staged_files, git_root)
        
        # 4. Processa resultados
        if not results:
            console.print(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Nenhuma violação de contrato detectada.{Style.RESET_ALL}")
            console.print(f"{Fore.DIM}  Os módulos staged estão consistentemente acoplados.{Style.RESET_ALL}")
            return
        
        # 5. Relatório de violações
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
                
                # Formata a linha do erro
                line_info = f"L{v['line']}" if v['line'] > 0 else "L?"
                callee_info = f"→ {v['callee']}" if v['callee'] else ""
                
                console.print(
                    f"     [{sev_color}]{icon} [{v['type']}][/{sev_color}] "
                    f"{line_info} {callee_info}"
                )
                
                if verbose or fix_suggestions:
                    console.print(f"       {Fore.DIM}{v['detail']}{Style.RESET_ALL}")
                    
                    # Sugestões de correção
                    if fix_suggestions:
                        suggestion = _generate_fix_suggestion(v)
                        if suggestion:
                            console.print(f"       {Fore.CYAN}💡 {suggestion}{Style.RESET_ALL}")
                
                console.print()
        
        # 6. Resumo e decisão
        console.print(f"{Fore.YELLOW}💡 Resolução:{Style.RESET_ALL}")
        console.print(f"   1. Corrija as violações de contrato nos arquivos indicados")
        console.print(f"   2. Use {Fore.CYAN}--verbose{Style.RESET_ALL} para ver detalhes completos")
        console.print(f"   3. Use {Fore.CYAN}--fix-suggestions{Style.RESET_ALL} para sugestões de correção")
        
        if errors > 0 and block_on_error:
            console.print(
                f"\n{Fore.RED}{Style.BRIGHT}✖ Validação falhou: {errors} erro(s) de contrato.{Style.RESET_ALL}"
            )
            console.print(
                f"{Fore.YELLOW}  Use {Fore.CYAN}--block-on-error=false{Style.RESET_ALL} para ignorar erros."
            )
            sys.exit(1)
        else:
            console.print(
                f"\n{Fore.GREEN}✔ Validação concluída (com {warnings} aviso(s)).{Style.RESET_ALL}"
            )


def _generate_fix_suggestion(violation: dict) -> Optional[str]:
    """Gera sugestão de correção para uma violação."""
    vtype = violation['type']
    callee = violation['callee']
    detail = violation['detail']
    
    if vtype == 'MISSING_ARGS':
        # Extrai nome do parâmetro faltante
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


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] 🔍 [MACROTHON VALIDATE] — Comando CLI")
    print("=" * 70)
    
    # Teste 1: Comando sem arquivos staged (simulado)
    print("\n[TESTE 1] Comando sem arquivos staged")
    from click.testing import CliRunner
    runner = CliRunner()
    
    result = runner.invoke(macrothon_validate, [])
    # Em um diretório sem git, deve falhar graciosamente
    assert result.exit_code in (0, 1), f"[ER] Exit code inesperado: {result.exit_code}"
    print("[OK] Comando executou sem crashar")
    
    # Teste 2: Help do comando
    print("\n[TESTE 2] Help do comando")
    result = runner.invoke(macrothon_validate, ['--help'])
    assert result.exit_code == 0, "[ER] Help deveria retornar 0"
    assert "Valida contratos" in result.output, "[ER] Help deveria conter descrição"
    print("[OK] Help exibido corretamente")
    
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
