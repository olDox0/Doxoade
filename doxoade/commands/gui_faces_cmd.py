# doxoade/commands/gui_faces_cmd.py
"""
CLI Click para o subcomando `doxoade gui faces`.
Scaffold, registro, build e execução rápida de interfaces web via Benzaiten.
"""
import click
import sys
from pathlib import Path

from doxoade.tools.doxcolors import Fore, Style


@click.group("faces", help="🎨 Gerenciador de interfaces web (Benzaiten Webview2).")
def faces_group():
    """Grupo de comandos para criação e gestão de faces."""
    pass


@faces_group.command("list", help="Lista todas as faces registradas.")
def cmd_list():
    """Exibe tabela de faces cadastradas no registry global."""
    from doxoade.tools.benzaiten_gui.faces_manager import FacesManager

    mgr = FacesManager()
    faces = mgr.list_faces()
    if not faces:
        click.echo(f"{Fore.YELLOW}Nenhuma face registrada.{Style.RESET_ALL}")
        click.echo(f"  Use: {Fore.CYAN}doxoade gui faces add <nome>{Style.RESET_ALL}")
        return

    click.echo(f"{Fore.GREEN}{Style.BRIGHT}Faces registradas ({len(faces)}):{Style.RESET_ALL}")
    click.echo(f"  {'Nome':<24} {'Caminho':<48} {'Criado'}")
    click.echo(f"  {'─'*24} {'─'*48} {'─'*19}")
    for name, info in sorted(faces.items()):
        path = info.get("path", "?")
        created = info.get("created_at", "?")[:19]
        click.echo(f"  {name:<24} {path:<48} {created}")


@faces_group.command("add", help="Cria uma nova face a partir do template.")
@click.argument("name")
@click.option("--force", "-f", is_flag=True, help="Sobrescreve se já existir.")
def cmd_add(name, force):
    """Scaffold de uma nova face com estrutura frontend/ + backend/."""
    from doxoade.tools.benzaiten_gui.faces_manager import FacesManager

    mgr = FacesManager()
    ok, msg = mgr.scaffold(name, force=force)
    if ok:
        click.echo(f"{Fore.GREEN}✔ Face criada: {msg}{Style.RESET_ALL}")
        click.echo(f"  Estrutura: tools/faces/{name}/{{frontend/, backend/}}")
        click.echo(f"  Próximo: {Fore.CYAN}doxoade gui faces build {name}{Style.RESET_ALL}")
    else:
        click.echo(f"{Fore.RED}✖ Falha: {msg}{Style.RESET_ALL}", err=True)
        raise SystemExit(1)


@faces_group.command("build", help="Compila o launcher da face.")
@click.argument("name")
@click.option("--standalone", is_flag=True, help="Usa PyInstaller (lento, portátil).")
@click.option("--python-path", default=None, help="Caminho explícito do interpretador Python.")
def cmd_build(name, standalone, python_path):
    """Gera executável launcher C leve ou PyInstaller standalone."""
    from doxoade.tools.benzaiten_gui.faces_manager import FacesManager

    mgr = FacesManager()
    ok, msg = mgr.build(name, standalone=standalone, python_path=python_path)
    if ok:
        click.echo(f"{Fore.GREEN}✔ Build concluído: {msg}{Style.RESET_ALL}")
    else:
        click.echo(f"{Fore.RED}✖ Build falhou: {msg}{Style.RESET_ALL}", err=True)
        raise SystemExit(1)


@faces_group.command("run", help="Executa a face (WebView2 ou browser).")
@click.argument("name")
@click.option("--web", is_flag=True, help="Abre no browser em vez do WebView2.")
@click.option("--port", type=int, default=0, help="Porta do servidor local (0=auto).")
@click.option("--width", type=int, default=900, show_default=True)
@click.option("--height", type=int, default=650, show_default=True)
def cmd_run(name, web, port, width, height):
    """Inicia a face com servidor local e janela Benzaiten ou browser."""
    from doxoade.tools.benzaiten_gui.faces_manager import FacesManager

    mgr = FacesManager()
    ok, msg = mgr.run(name, use_web=web, port=port, width=width, height=height)
    if not ok:
        click.echo(f"{Fore.RED}✖ {msg}{Style.RESET_ALL}", err=True)
        raise SystemExit(1)


# ── Self-teste (§3.1.9 ProDeNov) ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] gui_faces_cmd — verificação direta")
    print("=" * 70)

    from click.testing import CliRunner
    runner = CliRunner()

    # 1. list vazio
    print("\n[TESTE 1] list (espera saída vazia ou lista)")
    result = runner.invoke(faces_group, ["list"])
    assert result.exit_code == 0, f"[ER] exit={result.exit_code}: {result.output}"
    print(f"[OK] list exit=0 | {len(result.output)} chars")

    # 2. add sem nome
    print("\n[TESTE 2] add sem argumento (espera erro)")
    result = runner.invoke(faces_group, ["add"])
    assert result.exit_code != 0, "[ER] Deveria falhar sem argumento"
    print(f"[OK] add sem args → exit={result.exit_code}")

    # 3. add com nome válido
    print("\n[TESTE 3] add test_face_tmp")
    result = runner.invoke(faces_group, ["add", "test_face_tmp", "--force"])
    print(f"  output: {result.output.strip()}")
    assert result.exit_code == 0, f"[ER] exit={result.exit_code}: {result.output}"
    print("[OK] add test_face_tmp")

    # 4. list após add
    print("\n[TESTE 4] list após add")
    result = runner.invoke(faces_group, ["list"])
    assert "test_face_tmp" in result.output, "[ER] Face não aparece na lista"
    print("[OK] test_face_tmp listado")

    # 5. cleanup
    import shutil
    test_dir = Path("tools/faces/test_face_tmp")
    if test_dir.exists():
        shutil.rmtree(test_dir)
        print(f"[OK] Cleanup: {test_dir} removido")

    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram.")
    print("=" * 70)