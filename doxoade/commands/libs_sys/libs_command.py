# doxoade/commands/libs_sys/libs_command.py
"""
CLI do subsistema libs (Click).
Responsabilidades:
  - Expor subcomandos: search, weight, list
  - Formatar saída para terminal (com suporte a doxcolors)
  - Capturar LibsError e apresentar diagnóstico W5 ao usuário
Boundaries:
  - Delega toda lógica a libs_engine (não faz HTTP, não lê metadata direto)
"""

from __future__ import annotations

import click
from .libs_engine import (
    LibsError,
    get_installed_libs,
    get_installed_libs_weight,
    get_package_weight,
    search_package,
)

# Importação segura de doxcolors com fallback (ProDeNov 3.1.1)
try:
    from doxoade.tools.doxcolors import Fore, Style
except ImportError:
    class _DummyColor:
        def __getattr__(self, name: str) -> str:
            return ""
    Fore = _DummyColor()  # type: ignore
    Style = _DummyColor() # type: ignore


@click.group(name="libs", help="Análise e busca de bibliotecas Python (PyPI + venv).")
def libs_group() -> None:
    """Grupo de comandos do subsistema libs."""


@libs_group.command(name="search", help="Busca metadados de uma lib no PyPI.")
@click.argument("package")
@click.option("--docs", "docs_only", is_flag=True, help="Exibe apenas o link da documentação.")
def search_cmd(package: str, docs_only: bool) -> None:
    try:
        info = search_package(package)
    except LibsError as e:
        _report_error(e)
        raise SystemExit(1)

    if docs_only:
        click.echo(info["docs_url"])
        return

    click.echo(f"{Fore.CYAN}Nome:{Fore.RESET}      {info['name']}")
    click.echo(f"{Fore.CYAN}Versão:{Fore.RESET}    {info['version']}")
    click.echo(f"{Fore.CYAN}Resumo:{Fore.RESET}    {info['summary']}")
    click.echo(f"{Fore.CYAN}Autor:{Fore.RESET}     {info['author']}")
    click.echo(f"{Fore.CYAN}Licença:{Fore.RESET}   {info['license']}")
    click.echo(f"{Fore.CYAN}Homepage:{Fore.RESET}  {info['home_page']}")
    click.echo(f"{Fore.CYAN}Docs:{Fore.RESET}      {info['docs_url']}")


@libs_group.command(name="weight", help="Calcula peso (download + deps) de uma lib no PyPI.")
@click.argument("package")
def weight_cmd(package: str) -> None:
    try:
        w = get_package_weight(package)
    except LibsError as e:
        _report_error(e)
        raise SystemExit(1)

    click.echo(f"{Fore.CYAN}Pacote:{Fore.RESET}             {w['name']} (v{w['version']})")
    click.echo(f"{Fore.CYAN}Tamanho (download):{Fore.RESET}  {w['download_size_mb']} MB")
    click.echo(f"{Fore.CYAN}Deps diretas:{Fore.RESET}        {w['dependencies_count']}")
    if w["dependencies"]:
        click.echo(f"  {Fore.YELLOW}→{Fore.RESET} " + ", ".join(w["dependencies"]))


@libs_group.command(name="list", help="Lista libs instaladas no venv atual.")
@click.option("--filter", "pattern", default=None, help="Filtra por substring no nome (case-insensitive).")
@click.option("--weight", "show_weight", is_flag=True, help="Exibe o peso em disco (MB) e nº de dependências de cada lib.")
def list_cmd(pattern: str | None, show_weight: bool) -> None:
    if show_weight:
        libs = get_installed_libs_weight()
        if pattern:
            p = pattern.lower()
            libs = [lib for lib in libs if p in lib["name"].lower()]
        
        if not libs:
            click.echo("Nenhuma lib encontrada.")
            return

        # Cabeçalho da tabela
        click.echo(f"{Fore.GREEN}{Style.BRIGHT}{'LIB':<30} {'VERSÃO':<12} {'TAMANHO':<10} {'DEPS'}{Style.RESET_ALL}")
        click.echo("-" * 65)
        
        for lib in libs:
            # Destaca libs > 5MB em amarelo, > 20MB em vermelho para facilitar a decisão de poda
            size_str = f"{lib['size_mb']:>6} MB"
            if lib['size_mb'] > 20:
                size_str = f"{Fore.RED}{Style.BRIGHT}{size_str}{Style.RESET_ALL}"
            elif lib['size_mb'] > 5:
                size_str = f"{Fore.YELLOW}{size_str}{Fore.RESET}"
            else:
                size_str = f"{Fore.GREEN}{size_str}{Fore.RESET}"
                
            name_str = f"{lib['name']:<30}"
            click.echo(f"{name_str} {lib['version']:<12} {size_str} {lib['deps_count']}")
    else:
        libs = get_installed_libs()
        if pattern:
            p = pattern.lower()
            libs = {k: v for k, v in libs.items() if p in k.lower()}

        if not libs:
            click.echo("Nenhuma lib encontrada.")
            return

        for name, version in sorted(libs.items(), key=lambda x: x[0].lower()):
            click.echo(f"{name}=={version}")


# ---------------------------------------------------------------------------
# Diagnóstico W5 (ProDeNov 3.1.4 + 6.1.2)
# ---------------------------------------------------------------------------
def _report_error(e: LibsError) -> None:
    click.echo(f"{Fore.RED}[ERRO]{Fore.RESET} {e}", err=True)
    click.echo(f"  {Fore.CYAN}O que:{Fore.RESET}   {e.what}", err=True)
    click.echo(f"  {Fore.CYAN}Onde:{Fore.RESET}    {e.where}", err=True)
    click.echo(f"  {Fore.CYAN}Porque:{Fore.RESET}  {e.why}", err=True)
    click.echo(f"  {Fore.CYAN}Ação:{Fore.RESET}    {e.action}", err=True)


# ---------------------------------------------------------------------------
# Auto-teste do CLI (ProDeNov 3.1.9)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from click.testing import CliRunner

    print("=" * 60)
    print("[TESTE] libs_command — CliRunner")
    print("=" * 60)
    runner = CliRunner()

    print("\n[1] libs list --weight (top 3)")
    r = runner.invoke(libs_group, ["list", "--weight"])
    lines = r.output.splitlines()
    for line in lines[:6]: # cabeçalho + 3 libs
        print(line)
    assert r.exit_code == 0, f"exit={r.exit_code}"

    print("\n[2] libs search click --docs")
    r = runner.invoke(libs_group, ["search", "click", "--docs"])
    assert r.exit_code == 0
    assert "https://" in r.output
    print("    [OK]")

    print("\n[3] libs weight pytest")
    r = runner.invoke(libs_group, ["weight", "pytest"])
    assert r.exit_code == 0
    assert "MB" in r.output
    print("    [OK]")

    print("\n[TESTE] todos os testes do CLI passaram ✔")
