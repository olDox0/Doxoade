# -*- coding: utf-8 -*-
# doxoade/commands/git_systems/git_heavy.py
"""
git heavy: lista objetos pesados (histórico, index e disco), ignora e desrastreia.
Simulação por padrão. Nunca apaga arquivos do projeto nem reescreve histórico.
"""
import os
import shutil
import subprocess
import tempfile
import time
from fnmatch import fnmatch
from pathlib import Path

import click

MB = 1024 * 1024
MARCA = "# --- doxoade git heavy ---"
LIXO = ("*.old", "*.bak", "*.tmp", "*.orig", "*.swp", "*.log")


def _git(args, cwd, entrada=None):
    """Executa git em modo binário seguro. Falha vira ClickException."""
    proc = subprocess.run(
        ["git", "-c", "core.quotepath=off", *args], cwd=str(cwd),
        input=None if entrada is None else entrada.encode("utf-8", "surrogateescape"),
        capture_output=True,
    )
    if proc.returncode != 0:
        erro = proc.stderr.decode("utf-8", "replace").strip()
        raise click.ClickException(f"git {args[0]} falhou: {erro}")
    return proc.stdout.decode("utf-8", "surrogateescape")


def _historico(repo, limite):
    """Blobs pesados de todos os refs: {caminho: bytes ou None (não baixado)}."""
    objetos = _git(["rev-list", "--objects", "--all", "--missing=print"], repo).split("\n")
    ausentes = {l[1:] for l in objetos if l.startswith("?")}
    presentes = [l.split(" ", 1)[0] for l in objetos if l and l[0] != "?"]

    pesados = dict.fromkeys(ausentes)
    if presentes:
        saida = _git(["cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)"],
                     repo, "\n".join(presentes) + "\n")
        for linha in saida.splitlines():
            oid, tipo, tam = linha.split()
            if tipo == "blob" and int(tam) >= limite:
                pesados[oid] = int(tam)
    if not pesados:
        return {}

    # Mapeia blob -> caminhos (um mesmo blob pode ter vários nomes)
    achados = {}
    campos = _git(["log", "--all", "-m", "--raw", "-z", "--no-abbrev",
                   "--no-renames", "--format="], repo).split("\0")
    i = 0
    while i < len(campos) - 1:
        meta = campos[i].lstrip("\n")
        if not meta.startswith(":"):
            i += 1
            continue
        oid, caminho = meta.split()[3], campos[i + 1]
        if oid in pesados:
            tam = pesados[oid]
            if caminho not in achados or (tam or 0) > (achados[caminho] or 0):
                achados[caminho] = tam
        i += 2
    return achados


def _historico_remoto(repo, remote, limite, tmp_dir):
    """Clone temporário que NÃO baixa blobs >= limite. O que faltar é pesado."""
    url = _git(["remote", "get-url", remote], repo).strip()
    with tempfile.TemporaryDirectory(dir=tmp_dir, ignore_cleanup_errors=True) as tmp:
        click.echo(f"Analisando '{remote}' em {tmp} (sem baixar os pesados)...")
        _git(["clone", "--bare", "--quiet", f"--filter=blob:limit={limite}", url, tmp], repo)
        return _historico(tmp, limite)


def _locais(repo, limite):
    """Arquivos pesados no disco: rastreados e não rastreados (não ignorados)."""
    rastreados = set(filter(None, _git(["ls-files", "-z"], repo).split("\0")))
    novos = filter(None, _git(["ls-files", "-z", "-o", "--exclude-standard"], repo).split("\0"))
    achados = {}
    for caminho in [*rastreados, *novos]:
        arq = Path(repo) / caminho
        if arq.is_file() and not arq.is_symlink() and arq.stat().st_size >= limite:
            achados[caminho] = arq.stat().st_size
    return achados, rastreados


def _padrao(caminho):
    """Converte um caminho em linha literal e ancorada de .gitignore."""
    for ch in ("\\", "*", "?", "["):
        caminho = caminho.replace(ch, "\\" + ch)
    if caminho.endswith(" "):
        caminho = caminho[:-1] + "\\ "
    return "/" + caminho


def _aplicar(repo, caminhos, rastreados):
    """Backup do .gitignore, acrescenta padrões e remove do index (mantém no disco)."""
    ignore = Path(repo) / ".gitignore"
    atual = ignore.read_bytes() if ignore.exists() else b""
    if ignore.exists():
        pasta = Path(repo) / ".doxoade" / "git_recovery"
        pasta.mkdir(parents=True, exist_ok=True)
        backup = pasta / f"gitignore_{time.strftime('%Y%m%d_%H%M%S')}_{time.time_ns() % 10**9:09d}.bak"
        backup.write_bytes(atual)
        click.echo(f"Backup: {backup}")

    existentes = set(atual.decode("utf-8", "replace").splitlines())
    novos = [p for p in map(_padrao, caminhos) if p not in existentes]
    if novos:
        eol = b"\r\n" if b"\r\n" in atual else b"\n"
        bloco = ([] if MARCA in existentes else [MARCA]) + novos
        sep = eol if atual and not atual.endswith(b"\n") else b""
        texto = b"".join(l.encode("utf-8", "surrogateescape") + eol for l in bloco)
        ignore.write_bytes(atual + sep + texto)

    remover = [c for c in caminhos if c in rastreados]
    if remover:
        _git(["--literal-pathspecs", "rm", "--cached", "-f", "--quiet",
              "--pathspec-from-file=-", "--pathspec-file-nul"], repo, "\0".join(remover))
    return len(novos), len(remover)


def _lixo_pack(repo, apagar):
    """Restos tmp_pack_* de fetch interrompido (só os parados há mais de 10 min)."""
    pasta = Path(_git(["rev-parse", "--git-path", "objects/pack"], repo).strip())
    if not pasta.is_absolute():
        pasta = Path(repo) / pasta
    lixo = [p for p in pasta.glob("tmp_*") if time.time() - p.stat().st_mtime > 600]
    total = sum(p.stat().st_size for p in lixo)
    if apagar:
        for p in lixo:
            os.chmod(p, 0o600)  # Windows: packs nascem somente leitura
            p.unlink()
    return len(lixo), total


def _ja_ignorados(repo, caminhos):
    """Caminhos não rastreados que o .gitignore já cobre."""
    proc = subprocess.run(
        ["git", "check-ignore", "-z", "--stdin"], cwd=str(repo), capture_output=True,
        input="\0".join(caminhos).encode("utf-8", "surrogateescape"))
    if proc.returncode not in (0, 1):  # 1 = nenhum ignorado
        raise click.ClickException(proc.stderr.decode("utf-8", "replace"))
    return set(proc.stdout.decode("utf-8", "surrogateescape").split("\0"))


MD_RAIZ_OK = {"readme.md", "third_party_notices.md", "changelog.md",
              "license.md", "contributing.md"}

def _regra_segura(caminho):
    """Padrão a ignorar sem perguntar (lixo conhecido) ou None."""
    partes = caminho.split("/")
    # .md solto na raiz: lixo (docs importantes vivem em subdiretórios)
    if len(partes) == 1 and caminho.lower().endswith(".md") \
            and caminho.lower() not in MD_RAIZ_OK:
        return caminho
    for i, parte in enumerate(partes[:-1]):
        if fnmatch(parte, "checkpoint-*"):
            return "/".join(partes[:i + 1]) + "/"
    return caminho if any(fnmatch(partes[-1].lower(), p) for p in LIXO) else None


def _auto(repo, todos, rastreados, dry_run):
    """Ignora o lixo não rastreado; o resto o dev decide, um a um."""
    ignorados = _ja_ignorados(repo, list(todos))
    pendentes = [c for c in todos if c not in ignorados]
    regras = {c: _regra_segura(c) for c in pendentes if c not in rastreados}
    seguros = sorted({r for r in regras.values() if r})
    duvidas = [c for c in pendentes if not regras.get(c)]

    click.secho(f"\nSeguros: {len(seguros)} regra(s) | Para decidir: {len(duvidas)}", bold=True)
    for regra in seguros:
        click.secho(f"  + {regra}", fg="green")
    if dry_run:
        for caminho in duvidas:
            click.secho(f"  ? {caminho}", fg="yellow")
        click.secho("[DRY-RUN] Nada no projeto foi alterado.", fg="yellow")
        return
    if seguros:
        _aplicar(repo, seguros, rastreados)

    for caminho in duvidas:
        if caminho in rastreados:
            aviso = " (rastreado: o pull APAGA nas outras máquinas)"
        else:
            aviso = ""
        resposta = click.prompt(f"{caminho}{aviso}\n  [i]gnorar, [m]anter, [s]air",
                                type=click.Choice(["i", "m", "s"]), default="m")
        if resposta == "s":
            break
        if resposta == "i":  # grava na hora: sair depois não perde a decisão
            _aplicar(repo, [caminho], rastreados)
    click.secho("Confira com 'git status' antes do commit.", fg="green")


@click.command("heavy")
@click.argument("modo", required=False, type=click.Choice(["auto"]))
@click.option("--dry-run", is_flag=True, help="No modo auto, só mostra o que faria.")
@click.option("--min-mb", type=click.FloatRange(min=0.001), default=10, show_default=True,
              help="Tamanho mínimo para ser considerado pesado.")
@click.option("--apply", "aplicar", is_flag=True, help="Grava no .gitignore e desrastreia (padrão: só lista).")
@click.option("--keep", multiple=True, help="Padrão a preservar, ex.: --keep *.dll (repetível).")
@click.option("--remote", "-r", default=None, help="Analisa o servidor, ex.: -r origin.")
@click.option("--tmp-dir", type=click.Path(exists=True, file_okay=False), help="Onde criar o clone temporário.")
@click.option("--clean-tmp", is_flag=True, help="Apaga restos de fetch interrompido em .git.")
def heavy_cmd(modo, dry_run, min_mb, aplicar, keep, remote, tmp_dir, clean_tmp):
    """🏋  Lista objetos pesados e os coloca no .gitignore. Use 'auto' para agilizar."""
    if modo == "auto" and aplicar:
        raise click.UsageError("'auto' já aplica; não use --apply.")
    if dry_run and (aplicar or clean_tmp):
        raise click.UsageError("--dry-run não combina com --apply nem --clean-tmp.")
    clean_tmp = clean_tmp or (modo == "auto" and not dry_run)
    repo = Path(_git(["rev-parse", "--show-toplevel"], os.getcwd()).strip())
    limite = int(min_mb * MB)
    click.echo(f"Livre no disco: {shutil.disk_usage(repo).free / MB:.0f} MB")

    qtd, total = _lixo_pack(repo, clean_tmp)
    if qtd:
        estado = "apagados" if clean_tmp else "use --clean-tmp para apagar"
        click.secho(f"Restos de fetch: {qtd} arquivo(s), {total / MB:.1f} MB ({estado})", fg="yellow")

    locais, rastreados = _locais(repo, limite)
    historico = _historico(repo, limite)
    if remote:
        for caminho, tam in _historico_remoto(repo, remote, limite, tmp_dir).items():
            historico.setdefault(caminho, tam)

    todos = {**historico, **locais}
    todos = {c: t for c, t in todos.items() if not any(fnmatch(c, k) for k in keep)}
    if not todos:
        click.secho(f"Nenhum objeto >= {min_mb:g} MB.", fg="green")
        return

    click.echo(f"\n{'TAMANHO':>12}  {'ONDE':<14} CAMINHO")
    for caminho, tam in sorted(todos.items(), key=lambda x: -(x[1] or float("inf"))):
        tamanho = f">={min_mb:g} MB" if tam is None else f"{tam / MB:.1f} MB"
        onde = ("rastreado" if caminho in rastreados else
                "não rastreado" if caminho in locais else "só histórico")
        click.echo(f"{tamanho:>12}  {onde:<14} {caminho}")

    if modo == "auto":
        _auto(repo, todos, rastreados, dry_run)
        return

    if not aplicar:
        click.secho("\n[DRY-RUN] Nada no projeto foi alterado. Use --apply.", fg="yellow")
        return

    ignorados, removidos = _aplicar(repo, sorted(todos), rastreados)
    click.secho(f"\n.gitignore: +{ignorados} | desrastreados: {removidos}", fg="green")
    if removidos:
        click.secho("ATENÇÃO: após commit e push, o pull nas outras máquinas APAGA esses "
                    "arquivos do disco delas. Copie o que precisar antes.", fg="red")
    if historico:
        click.secho("Os pesados continuam no histórico: clone e fetch ainda os baixam.", fg="yellow")
