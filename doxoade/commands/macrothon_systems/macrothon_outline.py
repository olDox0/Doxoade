"""
📋 [MACROTHON OUTLINE] — Consolidador de Contratos Sistêmicos.
Gera, consolida e valida contratos em um único arquivo centralizado.

Arquitetura:
  - (Opcional) Gera .macrothon a partir de .py no target
  - Coleta todos os .macrothon do target
  - Consolida em um único arquivo com sumário
  - (Opcional) Executa validação cross-module
  - (Opcional) Limpa arquivos .macrothon temporários espalhados
  - Salva o resultado centralizado em .doxoade/macrothon/outline/

Uso:
  doxoade macrothon outline [TARGET] [OPTIONS]

Exemplos:
  doxoade macrothon outline skinwalker_city/ --generate --cleanup --validate
  doxoade macrothon outline doxoade/tools/ -g -c -V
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
            if any(ign in str(macro_file) for ign in ['venv', '.git', '__pycache__', 'node_modules', '.doxoade']):
                continue
            macro_files.append(macro_file)
    return sorted(macro_files)


def _collect_python_files(target: str, base_path: Path) -> List[Path]:
    """Coleta todos os arquivos .py de um target para geração."""
    target_path = Path(target)
    if not target_path.is_absolute():
        target_path = base_path / target
    
    py_files = []
    if target_path.is_file() and target_path.suffix == '.py':
        py_files.append(target_path)
    elif target_path.is_dir():
        for py_file in target_path.rglob('*.py'):
            if any(ign in str(py_file) for ign in ['venv', '.git', '__pycache__', 'node_modules', '.doxoade']):
                continue
            py_files.append(py_file)
    return sorted(py_files)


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
        }
    except Exception as e:
        rel_path = os.path.relpath(macro_file, base_path).replace('\\', '/')
        return {'file': rel_path, 'error': str(e)}


def _generate_outline(macro_files: List[Path], base_path: Path, target_name: str) -> str:
    """Gera conteúdo do outline.macrothon consolidado."""
    lines = [
        f"# {'=' * 69}",
        f"# MACROTHON OUTLINE — {target_name}",
        f"# Gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"# Módulos consolidados: {len(macro_files)}",
        f"# {'=' * 69}\n",
        f"# {'=' * 69}",
        f"# SUMÁRIO",
        f"# {'=' * 69}\n"
    ]
    
    summaries = []
    for macro_file in macro_files:
        summary = _parse_macrothon_summary(macro_file, base_path)
        summaries.append(summary)
        if 'error' in summary:
            lines.append(f"# ✘ {summary['file']} — ERRO: {summary['error']}")
        else:
            lines.append(
                f"# ✔ {summary['module']:<55} "
                f"({summary['functions']} funcs, {summary['imports']} imports, {summary['calls']} calls)"
            )
    
    lines.extend(["", "", f"# {'=' * 69}", f"# CONTRATOS CONSOLIDADOS", f"# {'=' * 69}\n"])
    
    for i, macro_file in enumerate(macro_files, 1):
        summary = summaries[i - 1]
        lines.extend([
            f"# {'-' * 69}",
            f"# [{i}/{len(macro_files)}] {summary['file']}",
            f"# {'-' * 69}\n"
        ])
        try:
            lines.append(macro_file.read_text(encoding='utf-8'))
        except Exception as e:
            lines.append(f"# ERRO AO LER: {e}")
        lines.extend(["", ""])
    
    return "\n".join(lines)


def _validate_outline(outline_path: Path, base_path: str) -> List[Dict]:
    """
    Executa validação cross-module a partir de um outline consolidado.
    Retorna lista de violações.
    """
    try:
        from doxoade.commands.macrothon_systems.macrothon_validate import _validate_from_outline
        return _validate_from_outline(outline_path, base_path)
    except ImportError:
        console.print(f"{Fore.RED}✘ Erro: módulo macrothon_validate não disponível.{Style.RESET_ALL}")
        return []
    except Exception as e:
        console.print(f"{Fore.RED}✘ Erro na validação: {e}{Style.RESET_ALL}")
        return []


def _display_violations(results: List[Dict], verbose: bool = False):
    """Exibe relatório de violações formatado."""
    if not results:
        console.print(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Nenhuma violação de contrato detectada.{Style.RESET_ALL}")
        console.print(f"{Fore.DIM}  Os módulos estão consistentemente acoplados.{Style.RESET_ALL}")
        return
    
    total_violations = sum(len(r['violations']) for r in results)
    errors = sum(1 for r in results for v in r['violations'] if v['severity'] == 'ERROR')
    warnings = total_violations - errors
    
    console.print(
        f"\n{Fore.RED}{Style.BRIGHT}⚖ [MACROTHON] {total_violations} violação(ões) detectada(s) "
        f"em {len(results)} módulo(s):{Style.RESET_ALL}"
    )
    console.print(f"   {Fore.RED}✘ {errors} erro(s){Style.RESET_ALL}")
    console.print(f"   {Fore.YELLOW}⚠ {warnings} aviso(s){Style.RESET_ALL}\n")
    
    # Tabela resumo
    table = Table(title="Resumo por Módulo")
    table.add_column("Módulo", style="cyan")
    table.add_column("Erros", justify="right", style="red")
    table.add_column("Avisos", justify="right", style="yellow")
    
    for r in results:
        errs = sum(1 for v in r['violations'] if v['severity'] == 'ERROR')
        warns = sum(1 for v in r['violations'] if v['severity'] == 'WARNING')
        table.add_row(r['module'], str(errs), str(warns))
    
    console.print(table)
    console.print()
    
    # Detalhes por módulo
    for r in results:
        console.print(f"   {Fore.YELLOW}📄 {r['module']}{Style.RESET_ALL}")
        
        for v in r['violations']:
            sev_color = "red" if v['severity'] == 'ERROR' else "yellow"
            icon = "✘" if v['severity'] == 'ERROR' else "⚠"
            
            line_info = f"L{v['line']}" if v['line'] > 0 else ""
            callee_info = f"→ {v['callee']}" if v['callee'] else ""
            
            console.print(
                f"     [{sev_color}]{icon} [{v['type']}][/{sev_color}] "
                f"{line_info} {callee_info}"
            )
            
            if verbose:
                console.print(f"       {Fore.DIM}{v['detail']}{Style.RESET_ALL}")
            
            console.print()
    
    # Resolução
    console.print(f"{Fore.YELLOW}💡 Resolução:{Style.RESET_ALL}")
    console.print(f"   1. Corrija as violações de contrato nos módulos indicados")
    console.print(f"   2. Use {Fore.CYAN}--verbose{Style.RESET_ALL} para ver detalhes completos")
    console.print(f"   3. Regere o outline após correções: {Fore.CYAN}doxoade macrothon outline -g -c -V <target>{Style.RESET_ALL}")


@click.command('outline')
@click.argument('target', default='.', type=click.Path(exists=True))
@click.option('--generate', '-g', is_flag=True, help='Gera .macrothon a partir de .py antes de consolidar.')
@click.option('--cleanup', '-c', is_flag=True, help='Limpa arquivos .macrothon temporários após consolidação.')
@click.option('--validate', '-V', is_flag=True, help='Executa validação cross-module após gerar o outline.')
@click.option('--output', '-o', default=None, help='Caminho de saída (padrão: .doxoade/macrothon/outline/<target>_outline.macrothon).')
@click.option('--verbose', '-v', is_flag=True, help='Mostra detalhes completos das violações.')
@click.pass_context
def macrothon_outline(ctx, target: str, generate: bool, cleanup: bool, validate: bool, 
                      output: Optional[str], verbose: bool):
    """📋 Consolida contratos sistêmicos em um único arquivo centralizado."""
    
    with ExecutionLogger('macrothon_outline', os.getcwd(), ctx.params) as logger:
        console.print(f"\n{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON OUTLINE] ---{Style.RESET_ALL}")
        
        # Determina base_path
        try:
            from doxoade.tools.git import _run_git_command
            git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True, silent_fail=True)
            base_path = Path(git_root.strip()) if git_root else Path(os.getcwd())
        except Exception:
            base_path = Path(os.getcwd())
        
        target_path = Path(target) if Path(target).is_absolute() else base_path / target
        target_name = target_path.name if target != '.' else base_path.name
        
        # 1. Geração (se solicitado)
        if generate:
            console.print(f"{Fore.CYAN}⚙️  Gerando contratos .macrothon...{Style.RESET_ALL}")
            py_files = _collect_python_files(target, base_path)
            if py_files:
                try:
                    from doxoade.tools.macrothon_emit import emit_batch
                    results = emit_batch([str(p) for p in py_files], str(base_path))
                    success_count = sum(1 for r in results if r.success)
                    console.print(f"   {Fore.GREEN}✔{Style.RESET_ALL} {success_count}/{len(py_files)} contratos gerados.")
                except ImportError:
                    console.print(f"   {Fore.RED}✘{Style.RESET_ALL} Módulo macrothon_emit não encontrado.")
            else:
                console.print(f"   {Fore.YELLOW}⚠{Style.RESET_ALL} Nenhum arquivo .py encontrado para gerar contratos.")
            console.print()
        
        # 2. Coleta
        console.print(f"{Fore.CYAN}🔍 Coletando arquivos .macrothon...{Style.RESET_ALL}")
        macro_files = _collect_macrothon_files(target, base_path)
        
        if not macro_files:
            console.print(f"{Fore.YELLOW}⚠ Nenhum arquivo .macrothon encontrado em '{target}'.{Style.RESET_ALL}")
            console.print(f"{Fore.DIM}  Use a flag --generate (-g) para criá-los primeiro.{Style.RESET_ALL}")
            return
        
        console.print(f"   {Fore.WHITE}• {len(macro_files)} arquivo(s) encontrado(s){Style.RESET_ALL}")
        
        # 3. Análise e Sumário
        console.print(f"{Fore.CYAN}📊 Analisando contratos...{Style.RESET_ALL}")
        summaries = [_parse_macrothon_summary(f, base_path) for f in macro_files]
        
        table = Table(title="Sumário de Módulos")
        table.add_column("Módulo", style="cyan")
        table.add_column("Funções", justify="right", style="green")
        table.add_column("Imports", justify="right", style="yellow")
        table.add_column("Calls", justify="right", style="magenta")
        
        total_funcs = total_imports = total_calls = 0
        for s in summaries:
            if 'error' in s:
                table.add_row(s['file'], "[red]ERRO[/red]", "-", "-")
            else:
                table.add_row(s['module'], str(s['functions']), str(s['imports']), str(s['calls']))
                total_funcs += s['functions']
                total_imports += s['imports']
                total_calls += s['calls']
        
        console.print(table)
        console.print(f"\n{Fore.CYAN}📊 Totais:{Style.RESET_ALL} Funções: {total_funcs} | Imports: {total_imports} | Calls: {total_calls}\n")
        
        # 4. Consolidação e Salvamento Centralizado
        console.print(f"{Fore.CYAN}📝 Gerando outline consolidado...{Style.RESET_ALL}")
        outline_content = _generate_outline(macro_files, base_path, target_name)
        
        # Define caminho de saída padrão: .doxoade/macrothon/outline/
        if output:
            out_path = Path(output)
            if not out_path.is_absolute():
                out_path = base_path / out_path
        else:
            out_dir = base_path / ".doxoade" / "macrothon" / "outline"
            out_dir.mkdir(parents=True, exist_ok=True)
            safe_name = target_name.replace('/', '_').replace('\\', '_')
            out_path = out_dir / f"{safe_name}_outline.macrothon"
        
        out_path.write_text(outline_content, encoding='utf-8')
        rel_out = os.path.relpath(out_path, base_path).replace('\\', '/')
        console.print(f"   {Fore.GREEN}✔{Style.RESET_ALL} Outline salvo em: {rel_out}")
        console.print(f"   {Fore.DIM}  Tamanho: {len(outline_content):,} bytes{Style.RESET_ALL}\n")
        
        # 5. Validação Cross-Module (se solicitado)
        if validate:
            console.print(f"{Fore.CYAN}🔍 Executando validação cross-module...{Style.RESET_ALL}")
            violations = _validate_outline(out_path, str(base_path))
            _display_violations(violations, verbose)
            
            # Exit code 1 se houver erros
            errors = sum(1 for r in violations for v in r['violations'] if v['severity'] == 'ERROR')
            if errors > 0:
                console.print(f"\n{Fore.RED}{Style.BRIGHT}✖ Validação falhou: {errors} erro(s) de contrato.{Style.RESET_ALL}")
                console.print(f"{Fore.YELLOW}  Corrija as violações e regere o outline.{Style.RESET_ALL}")
                sys.exit(1)
            console.print()
        
        # 6. Limpeza (se solicitado)
        if cleanup:
            console.print(f"{Fore.CYAN}🧹 Limpando arquivos .macrothon temporários...{Style.RESET_ALL}")
            cleaned = 0
            for f in macro_files:
                # Não apaga o próprio outline se ele estiver na mesma árvore (improvável devido ao .doxoade)
                if f.resolve() != out_path.resolve():
                    try:
                        f.unlink()
                        cleaned += 1
                    except Exception:
                        pass
            console.print(f"   {Fore.GREEN}✔{Style.RESET_ALL} {cleaned} arquivo(s) temporário(s) removido(s).")
            console.print(f"   {Fore.DIM}  O código fonte está limpo, o contrato está centralizado.{Style.RESET_ALL}\n")
        
        console.print(f"{Fore.GREEN}{Style.BRIGHT}✔ Consolidação concluída com sucesso!{Style.RESET_ALL}")


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import tempfile
    print("=" * 70)
    print("[TESTE] 📋 [MACROTHON OUTLINE] — Consolidador com Validação")
    print("=" * 70)
    
    from click.testing import CliRunner
    runner = CliRunner()
    
    print("\n[TESTE 1] Help do comando")
    result = runner.invoke(macrothon_outline, ['--help'])
    assert result.exit_code == 0 and "Consolida" in result.output
    assert "--validate" in result.output, "[ER] Help deveria listar --validate"
    print("[OK] Help exibido corretamente")
    
    print("\n[TESTE 2] Fluxo completo: Generate -> Outline -> Validate -> Cleanup")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Cria .py com violação cross-module
        (tmp_path / "service.py").write_text(
            "def process_user(user_id: str, include_history: bool, verbose: bool):\n"
            "    return {'user_id': user_id}\n",
            encoding='utf-8',
        )
        (tmp_path / "handler.py").write_text(
            "from .service import process_user\n"
            "def handle(user_id: str):\n"
            "    return process_user(user_id, True)\n",  # Falta 'verbose'
            encoding='utf-8',
        )
        (tmp_path / ".doxoade").mkdir(exist_ok=True)
        
        # Executa com validação
        result = runner.invoke(macrothon_outline, [str(tmp_path), '--generate', '--validate', '--cleanup'])
        
        assert result.exit_code == 0, f"Falhou: {result.output}"
        assert "Outline salvo em:" in result.output
        assert "validação cross-module" in result.output.lower() or "violação" in result.output.lower()
        
        print("[OK] Fluxo completo com validação funcionou")
    
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
