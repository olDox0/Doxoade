# doxoade/commands/dependency_mod/cmd_dep_mod.py
import click
from pathlib import Path
from .installer import instalar, verificar_instalacao, injetar_path_no_processo


@click.group(name="dependece")
def dependece_group():
    """Gerencia dependencias do Doxoade (toolchains, runtimes)."""
    pass


@dependece_group.command("install-gcc")
@click.option("--force", is_flag=True, help="Reinstala mesmo se ja presente")
def cmd_install_gcc(force: bool):
    """Baixa e instala WinLibs i686 (GCC 32 bits) em thirdparty/mingw32/."""
    ok = instalar(force=force)
    if ok:
        click.echo("WinLibs i686 instalado e validado com sucesso.")
    else:
        click.echo("Falha na instalacao. Verifique mensagens acima.", err=True)
        raise SystemExit(1)


@dependece_group.command("status")
def cmd_status():
    """Mostra estado das dependencias."""
    st = verificar_instalacao()
    click.echo(f"mingw32 dir : {st.get('path', 'ausente')}")
    click.echo(f"gcc32 path  : {st.get('gcc32', 'ausente')}")
    click.echo(f"gcc32 ok    : {st.get('gcc32_ok', False)}")

@dependece_group.command("self-test")
def cmd_self_test():
    """Valida instalacao ponta a ponta."""
    from .installer import self_test
    r = self_test()
    for k, v in r.items():
        click.echo(f"{k:20s}: {v}")
    if all(v for k, v in r.items() if k != "arquivo_7z"):
        click.echo("SELF-TEST: OK")
    else:
        click.echo("SELF-TEST: FALHOU", err=True)
        raise SystemExit(1)

@dependece_group.command("install-greatest")
@click.option("--force", is_flag=True, help="Reinstala mesmo se ja presente")
def cmd_install_greatest(force: bool):
    """Baixa e instala greatest (C test framework) em thirdparty/greatest/."""
    from .greatest_installer import instalar
    
    ok = instalar(force=force)
    if ok:
        click.echo("greatest instalado com sucesso.")
        click.echo(f"Local: {Path(__file__).resolve().parents[3] / 'thirdparty' / 'greatest'}")
    else:
        click.echo("Falha na instalacao. Verifique mensagens acima.", err=True)
        raise SystemExit(1)

@dependece_group.command("status-greatest")
def cmd_status_greatest():
    """Mostra estado da instalacao do greatest."""
    from .greatest_installer import verificar_instalacao
    
    st = verificar_instalacao()
    click.echo(f"greatest dir    : {st.get('dir_exists', False)}")
    click.echo(f"include dir     : {st.get('include_exists', False)}")
    click.echo(f"greatest.h      : {st.get('header_exists', False)}")
    click.echo(f"header size     : {st.get('header_size', 0)} bytes")


@dependece_group.command("self-test-greatest")
def cmd_self_test_greatest():
    """Valida instalacao do greatest ponta a ponta."""
    from .greatest_installer import self_test
    
    r = self_test()
    for k, v in r.items():
        click.echo(f"{k:20s}: {v}")
    
    if all(v is True or v is None for v in r.values()):
        click.echo("\nSELF-TEST: OK")
    else:
        click.echo("\nSELF-TEST: FALHOU", err=True)
        raise SystemExit(1)


@dependece_group.command("uninstall-greatest")
@click.option("--yes", is_flag=True, help="Confirma desinstalacao")
def cmd_uninstall_greatest(yes: bool):
    """Remove o greatest de thirdparty/."""
    from .greatest_installer import desinstalar
    
    if not yes:
        if not click.confirm("Tem certeza que deseja desinstalar o greatest?"):
            click.echo("Operacao cancelada.")
            return
    
    if desinstalar():
        click.echo("greatest removido com sucesso.")
    else:
        click.echo("Falha na desinstalacao.", err=True)
        raise SystemExit(1)
