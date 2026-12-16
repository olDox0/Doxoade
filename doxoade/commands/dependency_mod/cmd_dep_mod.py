# doxoade/commands/dependency_mod/cmd_dep_mod.py
import click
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
