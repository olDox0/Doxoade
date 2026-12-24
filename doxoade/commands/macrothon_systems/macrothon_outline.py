"""
📋 [MACROTHON OUTLINE] — Consolidador de Contratos Sistêmicos.
Gera um arquivo outline.macrothon unificado com todos os contratos de um sistema.

Arquitetura:
  - Coleta todos os .macrothon de uma pasta/sistema
  - Consolida em um único arquivo com sumário
  - Mantém hierarquia por módulo/pasta
  - Facilita análise cross-module de sistemas complexos

Uso:
  doxoade macrothon outline [TARGET] [OPTIONS]

Exemplos:
  doxoade macrothon outline                    # Todo o projeto
  doxoade macrothon outline doxoade/tools/     # Pasta específica
  doxoade macrothon outline --output sys.macrothon
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

import click
from rich.console import Console
from rich.table import Table

from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger


console = Console()


def _collect_macrothon_files(target: str, base_path: Path) -> List[Path]:
    """Coleta todos os arquivos .macrothon de um target."""
    target_path = Path(target)
    
    if not target_path.is_absolute():
        target_path = base_path / target
    
    macro_files = []
    
    if target_path.is_file() and target_path.suffix == '.macrothon':
        macro_files.append(target_path)
    elif target_path.is_dir():
        for macro_file in target_path.rglob('*.macrothon'):
            # Ignora diretórios comuns
            if any(ign in str(macro_file) for ign in ['venv', '.git', '__pycache__', 'node_modules']):
                continue
            macro_files.append(macro_file)
    
    return sorted(macro_files)


def _parse_macrothon_summary(macro_file: Path, base_path: Path) -> Dict:
    """Extrai sumário de um arquivo .macrothon."""
    try:
        from doxoade.research.macrothon_exp.src.parser import parse_file
        model = parse_file(macro_file)
        
        rel_path = os.path.relpath(macro_file, base_path).replace('\\', '/')
        
        return {
            'file': rel_path,
            'module': model.module_name,
            'functions': len(model.functions),
            'imports': len(model.imports),
            'calls': sum(len(f.calls) for f in model.functions),
            'func_names': [f.name for f in model.functions],
        }
    except Exception as e:
        rel_path = os.path.relpath(macro_file, base_path).replace('\\', '/')
        return {
            'file': rel_path,
            'error': str(e),
        }


def _generate_outline(
    macro_files: List[Path],
    base_path: Path,
    target_name: str,
) -> str:
    """Gera conteúdo do outline.macrothon consolidado."""
    lines = []
    
    # Header
    lines.append(f"# ═══════════════════════════════════════════════════════════════")
    lines.append(f"# MACROTHON OUTLINE — {target_name}")
    lines.append(f"# Gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"# Módulos consolidados: {len(macro_files)}")
    lines.append(f"# ═══════════════════════════════════════════════════════════════")
    lines.append("")
    
    # Sumário
    lines.append("# ═══════════════════════════════════════════════════════════════")
    lines.append("# SUMÁRIO")
    lines.append("# ═══════════════════════════════════════════════════════════════")
    lines.append("")
    
    summaries = []
    for macro_file in macro_files:
        summary = _parse_macrothon_summary(macro_file, base_path)
        summaries.append(summary)
        
        if 'error' in summary:
            lines.append(f"# ✘ {summary['file']} — ERRO: {summary['error']}")
        else:
            lines.append(
                f"# ✔ {summary['module']:<50} "
                f"({summary['functions']} funcs, {summary['imports']} imports, {summary['calls']} calls)"
            )
    
    lines.append("")
    lines.append("")
    
    # Conteúdo consolidado
    lines.append("# ═══════════════════════════════════════════════════════════════")
    lines.append("# CONTRATOS CONSOLIDADOS")
    lines.append("# ═══════════════════════════════════════════════════════════════")
    lines.append("")
    
    for i, macro_file in enumerate(macro_files, 1):
        summary = summaries[i - 1]
        
        # Separador de módulo
        lines.append(f"# ───────────────────────────────────────────────────────────────")
        lines.append(f"# [{i}/{len(macro_files)}] {summary['file']}")
        lines.append(f"# ───────────────────────────────────────────────────────────────")
        lines.append("")
        
        # Lê e inclui o conteúdo original
        try:
            content = macro_file.read_text(encoding='utf-8')
            lines.append(content)
        except Exception as e:
            lines.append(f"# ERRO AO LER: {e}")
        
        lines.append("")
        lines.append("")
    
    return "\n".join(lines)


@click.command('outline')
@click.argument('target', default='.', type=click.Path(exists=True))
@click.option('--output', '-o', default='outline.macrothon', help='Nome do arquivo de saída.')
@click.option('--verbose', '-v', is_flag=True, help='Mostra detalhes da consolidação.')
@click.pass_context
def macrothon_outline(ctx, target: str, output: str, verbose: bool):
    """📋 Consolida todos os .macrothon de um sistema em um único arquivo."""
    
    with ExecutionLogger('macrothon_outline', os.getcwd(), ctx.params) as logger:
        console.print(f"\n{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON OUTLINE] ---{Style.RESET_ALL}")
        console.print(f"{Fore.WHITE}Consolidando contratos sistêmicos...{Style.RESET_ALL}\n")
        
        # Determina base_path (git_root se disponível, senão cwd)
        try:
            from doxoade.tools.git import _run_git_command
            git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True, silent_fail=True)
            if git_root:
                base_path = Path(git_root.strip())
            else:
                base_path = Path(os.getcwd())
        except Exception:
            base_path = Path(os.getcwd())
        
        # 2. Coleta arquivos .macrothon
        console.print(f"{Fore.CYAN}🔍 Coletando arquivos .macrothon...{Style.RESET_ALL}")
        macro_files = _collect_macrothon_files(target, base_path)
        
        if not macro_files:
            console.print(f"{Fore.YELLOW}⚠ Nenhum arquivo .macrothon encontrado em '{target}'.{Style.RESET_ALL}")
            console.print(f"{Fore.DIM}  Use 'doxoade macrothon status --emit' para gerar contratos primeiro.{Style.RESET_ALL}")
            return
        
        console.print(f"   {Fore.WHITE}• {len(macro_files)} arquivo(s) encontrado(s){Style.RESET_ALL}")
        
        if verbose:
            for f in macro_files[:10]:
                rel_path = os.path.relpath(f, base_path).replace('\\', '/')
                console.print(f"     {Fore.DIM}• {rel_path}{Style.RESET_ALL}")
            if len(macro_files) > 10:
                console.print(f"     {Fore.DIM}... e mais {len(macro_files) - 10} arquivo(s){Style.RESET_ALL}")
        
        console.print()
        
        # 3. Analisa sumários
        console.print(f"{Fore.CYAN}📊 Analisando contratos...{Style.RESET_ALL}")
        summaries = []
        for macro_file in macro_files:
            summary = _parse_macrothon_summary(macro_file, base_path)
            summaries.append(summary)
        
        # Tabela de sumário
        table = Table(title="Sumário de Módulos")
        table.add_column("Módulo", style="cyan")
        table.add_column("Funções", justify="right", style="green")
        table.add_column("Imports", justify="right", style="yellow")
        table.add_column("Calls", justify="right", style="magenta")
        
        total_funcs = 0
        total_imports = 0
        total_calls = 0
        
        for summary in summaries:
            if 'error' in summary:
                table.add_row(summary['file'], "[red]ERRO[/red]", "-", "-")
            else:
                table.add_row(
                    summary['module'],
                    str(summary['functions']),
                    str(summary['imports']),
                    str(summary['calls']),
                )
                total_funcs += summary['functions']
                total_imports += summary['imports']
                total_calls += summary['calls']
        
        console.print(table)
        console.print()
        
        # Totais
        console.print(f"{Fore.CYAN}📊 Totais:{Style.RESET_ALL}")
        console.print(f"   {Fore.WHITE}• Funções: {total_funcs}{Style.RESET_ALL}")
        console.print(f"   {Fore.WHITE}• Imports: {total_imports}{Style.RESET_ALL}")
        console.print(f"   {Fore.WHITE}• Calls: {total_calls}{Style.RESET_ALL}")
        console.print()
        
        # 4. Gera outline consolidado
        console.print(f"{Fore.CYAN}📝 Gerando outline consolidado...{Style.RESET_ALL}")
        
        target_name = Path(target).name if target != '.' else base_path.name
        outline_content = _generate_outline(macro_files, base_path, target_name)
        
        # Determina caminho de saída (relativo ao target ou base_path)
        output_path = Path(output)
        if not output_path.is_absolute():
            # Se target é um diretório, coloca o outline nele
            target_path = Path(target)
            if not target_path.is_absolute():
                target_path = base_path / target
            
            if target_path.is_dir():
                output_path = target_path / output
            else:
                output_path = base_path / output
        
        output_path.write_text(outline_content, encoding='utf-8')
        
        rel_output = os.path.relpath(output_path, base_path).replace('\\', '/')
        console.print(f"   {Fore.GREEN}✔{Style.RESET_ALL} Outline gerado: {rel_output}")
        console.print(f"   {Fore.DIM}  Tamanho: {len(outline_content):,} bytes{Style.RESET_ALL}")
        
        console.print()
        console.print(f"{Fore.GREEN}{Style.BRIGHT}✔ Consolidação concluída!{Style.RESET_ALL}")
        console.print(f"{Fore.YELLOW}  Use 'git add {rel_output}' para stagear o outline.{Style.RESET_ALL}")


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import tempfile
    
    print("=" * 70)
    print("[TESTE] 📋 [MACROTHON OUTLINE] — Consolidador de Contratos")
    print("=" * 70)
    
    # Teste 1: Help do comando
    print("\n[TESTE 1] Help do comando")
    from click.testing import CliRunner
    runner = CliRunner()
    
    result = runner.invoke(macrothon_outline, ['--help'])
    assert result.exit_code == 0, "[ER] Help deveria retornar 0"
    assert "Consolida" in result.output, "[ER] Help deveria conter descrição"
    print("[OK] Help exibido corretamente")
    
    # Teste 2: Consolidação com arquivos sintéticos
    print("\n[TESTE 2] Consolidação com arquivos sintéticos")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Cria .macrothon sintéticos
        macro1 = tmp_path / "module1.macrothon"
        macro1.write_text(
            "MODULE test.module1\n\n"
            "DEF func1\n"
            "    CONTRACT arg1, arg2\n"
            "    RETURN str\n",
            encoding='utf-8',
        )
        
        macro2 = tmp_path / "module2.macrothon"
        macro2.write_text(
            "MODULE test.module2\n\n"
            "DEF func2\n"
            "    CONTRACT arg1: int\n"
            "    RETURN bool\n",
            encoding='utf-8',
        )
        
        # Executa o comando diretamente (não via CliRunner para evitar problemas de git_root)
        from doxoade.commands.macrothon_systems.macrothon_outline import _collect_macrothon_files, _generate_outline
        
        macro_files = _collect_macrothon_files(str(tmp_path), tmp_path)
        assert len(macro_files) == 2, f"[ER] Deveria encontrar 2 arquivos, encontrou {len(macro_files)}"
        
        outline_content = _generate_outline(macro_files, tmp_path, "test")
        assert "SUMÁRIO" in outline_content, "[ER] Outline deveria ter sumário"
        assert "test.module1" in outline_content, "[ER] Outline deveria conter module1"
        assert "test.module2" in outline_content, "[ER] Outline deveria conter module2"
        
        # Escreve o arquivo
        outline_path = tmp_path / "test_outline.macrothon"
        outline_path.write_text(outline_content, encoding='utf-8')
        assert outline_path.exists(), "[ER] Outline não foi criado"
        
        print("[OK] Consolidação gerou outline válido")
    
    # Teste 3: Pasta vazia (sem .macrothon)
    print("\n[TESTE 3] Pasta vazia (sem .macrothon)")
    with tempfile.TemporaryDirectory() as tmpdir:
        result = runner.invoke(macrothon_outline, [tmpdir])
        assert result.exit_code == 0, "[ER] Deveria executar sem crashar"
        assert "Nenhum arquivo" in result.output, "[ER] Deveria indicar ausência de arquivos"
        print("[OK] Pasta vazia tratada corretamente")
    
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
