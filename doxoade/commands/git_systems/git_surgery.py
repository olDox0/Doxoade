# -*- coding: utf-8 -*-
"""
doxoade/commands/git_systems/git_surgery.py

Cirurgia automatizada do histórico Git com self-test.

Fluxo:
  plan       -> mostra alvos pesados e regras de proteção
  self-test  -> testa cirurgia em clone descartável, sem tocar no original
  apply      -> backup + self-test + cirurgia + validação + push opcional
  recover    -> recupera o repositório local após push do histórico reescrito

Segurança:
  - Nunca reescreve o repositório original diretamente.
  - Self-test roda em workdir separado.
  - Apply cria bundle de backup antes.
  - Force push só com --push e confirmação explícita.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

MB = 1024 * 1024

DEFAULT_ROOT_MD_ALLOWED = (
    "readme.md",
    "third_party_notices.md",
    "license.md",
    "changelog.md",
    "contributing.md",
    "orn_planejamento.md",
)


# ═══════════════════════════════════════════════════════════════════════════
# Helpers de processo
# ═══════════════════════════════════════════════════════════════════════════

def _espaco_livre(caminho) -> int:
    """Espaço livre em bytes no volume de `caminho` (sem shutil — exigência do Aegis)."""
    if os.name == "nt":
        import ctypes
        free = ctypes.c_ulonglong(0)
        total = ctypes.c_ulonglong(0)
        root = os.path.splitdrive(os.path.abspath(caminho))[0] + "\\"
        ok = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            root, None, ctypes.byref(total), ctypes.byref(free))
        return free.value if ok else 0
    st = os.statvfs(caminho)
    return st.f_bavail * st.f_frsize


def _run(cmd, cwd=None, input_text=None, check=True, show=False):
    if show:
        click.echo("$ " + " ".join(str(x) for x in cmd))

    proc = subprocess.run(
        [str(x) for x in cmd],
        cwd=str(cwd) if cwd else None,
        input=None if input_text is None else input_text.encode("utf-8", "surrogateescape"),
        capture_output=True,
    )

    out = proc.stdout.decode("utf-8", "surrogateescape")
    err = proc.stderr.decode("utf-8", "replace")

    if check and proc.returncode != 0:
        raise click.ClickException(
            f"Comando falhou: {' '.join(str(x) for x in cmd)}\n{err.strip()}"
        )

    return out


def _git(args, cwd=None, input_text=None, check=True, show=False):
    return _run(
        ["git", "-c", "core.quotepath=off", "-c", "safe.directory=*", *args],
        cwd=cwd,
        input_text=input_text,
        check=check,
        show=show,
    )


def _filter_repo_ok(cwd="."):
    proc = subprocess.run(
        ["git", "filter-repo", "--version"],
        cwd=str(cwd),
        capture_output=True,
    )
    return proc.returncode == 0

def _compact(repo, console):
    """Expira reflog e compacta; se gc falhar, cai para repack+prune sem abortar."""
    _git(["reflog", "expire", "--expire=now", "--all"], cwd=repo)

    try:
        _git(["gc", "--prune=now"], cwd=repo)   # sem --quiet: erro visível
        return
    except click.ClickException as exc:
        console.print(f"[yellow]⚠️ git gc falhou: {exc}[/yellow]")
        console.print("[yellow]   Tentando fallback: git repack -a -d -f + git prune[/yellow]")

    try:
        _git(["repack", "-a", "-d", "-f"], cwd=repo)
        _git(["prune"], cwd=repo)
    except click.ClickException:
        console.print("[yellow]⚠️ Compactação parcial; seguindo mesmo assim.[/yellow]")


# ═══════════════════════════════════════════════════════════════════════════
# Descoberta de alvos
# ═══════════════════════════════════════════════════════════════════════════

def _discover_targets(repo, min_mb, extra_paths=(), keep=(), include_local=False):
    limit = int(min_mb * MB)
    targets = {}

    try:
        from doxoade.commands.git_systems.git_heavy import _historico

        hist = _historico(repo, limit)
        for path, size in hist.items():
            path = path.replace("\\", "/")
            targets[path] = size or limit
    except Exception as exc:
        click.secho(f"[AVISO] Falha lendo histórico via git_heavy: {exc}", fg="yellow")

    if include_local:
        try:
            from doxoade.commands.git_systems.git_heavy import _locais

            locais, _ = _locais(repo, limit)
            for path, size in locais.items():
                path = path.replace("\\", "/")
                targets[path] = size
        except Exception as exc:
            click.secho(f"[AVISO] Falha lendo arquivos locais via git_heavy: {exc}", fg="yellow")

    for path in extra_paths:
        path = path.replace("\\", "/").strip().rstrip("/")
        if path:
            targets[path] = targets.get(path, limit)

    if keep:
        targets = {
            path: size
            for path, size in targets.items()
            if not any(fnmatch.fnmatch(path, pattern) for pattern in keep)
        }

    return dict(sorted(targets.items(), key=lambda kv: -(kv[1] or 0)))


# ═══════════════════════════════════════════════════════════════════════════
# Métricas e validações
# ═══════════════════════════════════════════════════════════════════════════

def _parse_human_size(value):
    value = value.strip()
    if not value:
        return 0

    match = re.search(r"([\d.,]+)\s*([KMGTP]?)i?B?", value, re.IGNORECASE)
    if not match:
        return 0

    num = float(match.group(1).replace(",", "."))
    unit = match.group(2).upper()

    mult = {
        "": 1,
        "K": 1024,
        "M": 1024 ** 2,
        "G": 1024 ** 3,
        "T": 1024 ** 4,
        "P": 1024 ** 5,
    }.get(unit, 1)

    return int(num * mult)


def _human_bytes(num):
    num = float(num)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num < 1024 or unit == "TB":
            return f"{num:.1f} {unit}"
        num /= 1024


def _repo_stats(repo):
    txt = _git(["count-objects", "-vH"], cwd=repo)
    data = {}

    for line in txt.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()

    return data


def _verify_paths_absent(repo, paths):
    problems = []

    for path in paths:
        out = _git(
            ["log", "--all", "--raw", "--no-renames", "--format=", "--", path],
            cwd=repo,
            check=False,
        ).strip()

        if out:
            problems.append(f"{path} ainda aparece no histórico")

    return problems


def _verify_root_md(repo, allowed):
    allowed_lower = {item.lower() for item in allowed}

    out = _git(["ls-tree", "--name-only", "HEAD"], cwd=repo, check=False).strip()
    if not out:
        return ["HEAD inexistente ou vazio"]

    bad = []

    for name in out.splitlines():
        name = name.strip()
        if not name:
            continue

        if (
            "/" not in name
            and name.lower().endswith(".md")
            and name.lower() not in allowed_lower
        ):
            bad.append(name)

    return bad


# ═══════════════════════════════════════════════════════════════════════════
# Self-test
# ═══════════════════════════════════════════════════════════════════════════

def _self_test(source_root, workdir, paths, root_md_allowed, console):
    if not paths:
        raise click.ClickException("Nenhum alvo para cirurgia. Use --min-mb ou --path.")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = Path(workdir) / f"selftest_{timestamp}"
    base.mkdir(parents=True, exist_ok=True)

    rewrite = base / "rewrite"

    console.print(f"[bold cyan]1/5 Clone de teste:[/bold cyan] {rewrite}")
    _git(
        ["clone", "--quiet", "--no-local", "--no-single-branch", str(source_root), str(rewrite)],
        show=True,
    )

    before = _repo_stats(rewrite)

    console.print("[bold cyan]2/5 Aplicando git filter-repo no clone...[/bold cyan]")
    filter_args = ["filter-repo", "--force", "--invert-paths"]
    for path in paths:
        filter_args.extend(["--path", path])

    _git(filter_args, cwd=rewrite, show=True)

    console.print("[bold cyan]3/5 Expurgando refs antigas e compactando...[/bold cyan]")
    _compact(rewrite, console)

    after = _repo_stats(rewrite)

    console.print("[bold cyan]4/5 Validando integridade...[/bold cyan]")
    problems = []

    _git(["fsck", "--full"], cwd=rewrite)

    head = _git(["rev-parse", "HEAD"], cwd=rewrite, check=False).strip()
    if not head:
        problems.append("HEAD inexistente após cirurgia")

    problems += _verify_paths_absent(rewrite, paths)

    bad_root_md = _verify_root_md(rewrite, root_md_allowed)
    if bad_root_md:
        problems.append(".md na raiz não permitidos: " + ", ".join(bad_root_md))

    verify = base / "verify"
    console.print(f"[bold cyan]5/5 Clone de verificação:[/bold cyan] {verify}")
    _git(["clone", "--quiet", "--no-local", str(rewrite), str(verify)], show=True)

    files = _git(["ls-files"], cwd=verify).splitlines()
    if not files:
        problems.append("Clone de verificação sem arquivos")

    pack_before = _parse_human_size(before.get("size-pack", "0"))
    pack_after = _parse_human_size(after.get("size-pack", "0"))
    gain = max(0, pack_before - pack_after)

    console.print(
        f"[bold]Pack antes:[/bold] {_human_bytes(pack_before)} | "
        f"[bold]depois:[/bold] {_human_bytes(pack_after)} | "
        f"[bold]ganho:[/bold] {_human_bytes(gain)}"
    )

    if pack_after >= pack_before:
        console.print("[yellow]⚠️ O pack não reduziu. Verifique se os alvos realmente existem no histórico.[/yellow]")

    if problems:
        console.print("[bold red]✖ SELF-TEST FALHOU[/bold red]")
        for problem in problems:
            console.print(f"  [red]✘ {problem}[/red]")
        console.print(f"[yellow]Artefatos preservados em:[/yellow] {base}")
        return False, base

    console.print("[bold green]✔ SELF-TEST OK[/bold green]")
    console.print(f"[yellow]Artefatos preservados em:[/yellow] {base}")
    return True, base


# ═══════════════════════════════════════════════════════════════════════════
# Apply
# ═══════════════════════════════════════════════════════════════════════════

def _apply_surgery(
    source_root,
    workdir,
    backup_dir,
    targets,
    root_md_allowed,
    remote,
    push,
    skip_self_test,
    force,
    yes,
    min_mb,
    console,
):
    paths = list(targets.keys())

    if not paths:
        raise click.ClickException("Nenhum alvo para cirurgia. Use --min-mb ou --path.")

    if not _filter_repo_ok(source_root):
        raise click.ClickException(
            "git filter-repo não está disponível.\n"
            "Instale com: python -m pip install git-filter-repo\n"
            "Depois teste com: git filter-repo --version"
        )

    status = _git(["status", "--porcelain"], cwd=source_root).strip()
    if status and not force:
        raise click.ClickException(
            "Working tree sujo. Faça commit/save antes da cirurgia ou use --force (arriscado)."
        )

    if not skip_self_test:
        ok, _ = _self_test(source_root, workdir, paths, root_md_allowed, console)
        if not ok:
            raise click.ClickException(
                "Self-test falhou. Cirurgia abortada.\n"
                "Use --skip-self-test somente se você souber exatamente o que está fazendo."
            )
    else:
        console.print("[bold yellow]⚠️ Self-test pulado (--skip-self-test).[/bold yellow]")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)

    bundle = backup_dir / f"pre_surgery_{timestamp}.bundle"
    console.print(f"[bold cyan]Criando backup bundle:[/bold cyan] {bundle}")
    _git(["bundle", "create", str(bundle), "--all"], cwd=source_root, show=True)

    ignore_file = Path(source_root) / ".gitignore"
    if ignore_file.exists():
        (backup_dir / f"gitignore_{timestamp}.bak").write_bytes(ignore_file.read_bytes())

    remote_url = _git(["remote", "get-url", remote], cwd=source_root, check=False).strip()

    state_file = backup_dir / f"surgery_state_{timestamp}.json"
    state = {
        "timestamp": timestamp,
        "source_root": str(source_root),
        "remote": remote,
        "remote_url": remote_url,
        "min_mb": min_mb,
        "targets": targets,
        "backup_bundle": str(bundle),
        "push_requested": bool(push),
    }
    state_file.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")

    base = Path(workdir) / f"apply_{timestamp}"
    base.mkdir(parents=True, exist_ok=True)
    surgery = base / "surgery"

    console.print(f"[bold cyan]Clone cirúrgico:[/bold cyan] {surgery}")
    _git(
        ["clone", "--quiet", "--no-local", "--no-single-branch", str(source_root), str(surgery)],
        show=True,
    )

    console.print("[bold cyan]Aplicando git filter-repo no clone cirúrgico...[/bold cyan]")
    filter_args = ["filter-repo", "--force", "--invert-paths"]
    for path in paths:
        filter_args.extend(["--path", path])

    _git(filter_args, cwd=surgery, show=True)

    console.print("[bold cyan]Compactando repositório cirúrgico...[/bold cyan]")
    _compact(surgery, console)

    console.print("[bold cyan]Validando repositório cirúrgico...[/bold cyan]")
    problems = []

    _git(["fsck", "--full"], cwd=surgery)

    head = _git(["rev-parse", "HEAD"], cwd=surgery, check=False).strip()
    if not head:
        problems.append("HEAD inexistente após cirurgia")

    problems += _verify_paths_absent(surgery, paths)

    bad_root_md = _verify_root_md(surgery, root_md_allowed)
    if bad_root_md:
        problems.append(".md na raiz não permitidos: " + ", ".join(bad_root_md))

    if problems:
        console.print("[bold red]✖ Validação final falhou[/bold red]")
        for problem in problems:
            console.print(f"  [red]✘ {problem}[/red]")
        raise click.ClickException(f"Cirurgia abortada. Artefatos em: {base}")

    if push:
        if not remote_url:
            raise click.ClickException(f"Remote '{remote}' não tem URL configurada.")

        if not yes:
            click.confirm(
                f"⚠️ Force push para {remote_url}\n"
                "Isso reescreve o histórico remoto. Continuar?",
                abort=True,
            )

        _git(["remote", "remove", remote], cwd=surgery, check=False)
        _git(["remote", "add", remote, remote_url], cwd=surgery)

        console.print(f"[bold cyan]Push forçado para {remote}...[/bold cyan]")
        _git(["push", "--force", "--all", remote], cwd=surgery, show=True)
        _git(["push", "--force", "--tags", remote], cwd=surgery, show=True)

        console.print("[bold green]✔ Push forçado concluído.[/bold green]")
        console.print(
            "[bold cyan]Próximo passo:[/bold cyan] "
            f"doxoade git surgery recover --remote {remote}"
        )
    else:
        console.print("[bold yellow]⚠️ --push não usado: nada foi enviado ao remoto.[/bold yellow]")
        console.print(f"[bold cyan]Repositório cirúrgico pronto em:[/bold cyan] {surgery}")

    console.print(f"[bold cyan]State salvo em:[/bold cyan] {state_file}")


# ═══════════════════════════════════════════════════════════════════════════
# Recover
# ═══════════════════════════════════════════════════════════════════════════

def _recover_local(source_root, remote, branch, force, yes, console):
    if not branch:
        branch = _git(["branch", "--show-current"], cwd=source_root).strip() or "main"

    status = _git(["status", "--porcelain"], cwd=source_root).strip()
    if status and not force:
        raise click.ClickException(
            "Working tree sujo. Commit/save antes do recover ou use --force (arriscado)."
        )

    console.print(f"[bold cyan]Fetch do remote '{remote}'...[/bold cyan]")
    _git(["fetch", remote, "--prune"], cwd=source_root, show=True)

    _git(["rev-parse", "--verify", f"{remote}/{branch}"], cwd=source_root)

    if not yes:
        click.confirm(
            f"⚠️ Executar reset --hard em {source_root} para {remote}/{branch}?\n"
            "Arquivos não rastreados serão preservados, mas alterações rastreadas não commitadas serão perdidas.",
            abort=True,
        )

    console.print(f"[bold cyan]Reset para {remote}/{branch}...[/bold cyan]")
    _git(["reset", "--hard", f"{remote}/{branch}"], cwd=source_root, show=True)

    console.print("[bold cyan]Expirando reflog e compactando...[/bold cyan]")
    _git(["reflog", "expire", "--expire=now", "--all"], cwd=source_root)
    _git(["gc", "--prune=now", "--quiet"], cwd=source_root)

    console.print("[bold green]✔ Repositório local recuperado.[/bold green]")


# ═══════════════════════════════════════════════════════════════════════════
# Plan
# ═══════════════════════════════════════════════════════════════════════════

def _plan(repo, targets, root_md_allowed, min_mb, console):
    console.print(f"[bold cyan]🔍 [SURGERY PLAN] Alvos >= {min_mb:g} MB[/bold cyan]")

    if targets:
        table = Table(title="Alvos para remover do histórico")
        table.add_column("Tamanho", justify="right")
        table.add_column("Caminho")

        for path, size in targets.items():
            table.add_row(_human_bytes(size or 0), path)

        console.print(table)
    else:
        console.print("[bold green]Nenhum alvo pesado encontrado com os critérios atuais.[/bold green]")

    bad_root_md = _verify_root_md(repo, root_md_allowed)

    if bad_root_md:
        console.print("[bold red]📄 [ROOT-MD] .md na raiz atualmente rastreados e não permitidos:[/bold red]")
        for item in bad_root_md:
            console.print(f"  [red]✘ {item}[/red]")
        console.print(
            "[yellow]Adicione em --root-md-allowed se forem importantes, "
            "ou remova do índice/histórico.[/yellow]"
        )
    else:
        console.print("[bold green]✔ Nenhum .md proibido na raiz do HEAD.[/bold green]")


# ═══════════════════════════════════════════════════════════════════════════
# Comando
# ═══════════════════════════════════════════════════════════════════════════

@click.command("surgery")
@click.argument("modo", type=click.Choice(["plan", "self-test", "apply", "recover", "clean"]), required=True)
@click.option("--min-mb", type=click.FloatRange(min=0.001), default=3.0, show_default=True,
              help="Tamanho mínimo para considerar objeto pesado.")
@click.option("--path", "extra_paths", multiple=True,
              help="Caminho extra para remover. Repetível.")
@click.option("--dry-run", is_flag=True, help="Modo clean: apenas mostra o que faria.")
@click.option("--keep", multiple=True,
              help="Padrão para preservar, ex.: --keep *.md. Repetível.")
@click.option("--workdir", default="E:/git_surgery", show_default=True,
              help="Pasta de trabalho para clones de cirurgia/self-test.")
@click.option("--backup-dir", default="E:/git_surgery_backup", show_default=True,
              help="Pasta para backups pré-cirurgia.")
@click.option("--remote", default="origin", show_default=True,
              help="Remote para push/recover.")
@click.option("--branch", default=None,
              help="Branch usada no recover. Padrão: branch atual.")
@click.option("--include-local", is_flag=True,
              help="Inclui também arquivos pesados atuais do disco, não só histórico.")
@click.option("--push", is_flag=True,
              help="No modo apply, faz force push do histórico reescrito.")
@click.option("--skip-self-test", is_flag=True,
              help="Pula o self-test no modo apply. Perigoso.")
@click.option("--force", is_flag=True,
              help="Permite operar com working tree sujo. Perigoso.")
@click.option("--yes", "-y", is_flag=True,
              help="Confirma force push/reset sem perguntar.")
@click.option("--root-md-allowed", multiple=True, default=DEFAULT_ROOT_MD_ALLOWED,
              show_default=False,
              help="Nomes de .md permitidos na raiz. Repetível.")
def surgery_cmd(
    modo,
    min_mb,
    extra_paths,
    keep,
    workdir,
    backup_dir,
    remote,
    branch,
    include_local,
    push,
    skip_self_test,
    force,
    yes,
    root_md_allowed,
    dry_run,
):
    """
    🩹 Cirurgia automatizada do histórico Git com self-test.
    """
    console = Console()

    repo = Path(_git(["rev-parse", "--show-toplevel"], cwd=os.getcwd()).strip())
    root_allowed = tuple(x.lower() for x in (*DEFAULT_ROOT_MD_ALLOWED, *root_md_allowed))
#    root_allowed = tuple(item.lower() for item in root_md_allowed)

    if modo in ("self-test", "apply") and not _filter_repo_ok(repo):
        raise click.ClickException(
            "git filter-repo não está disponível.\n"
            "Instale com: python -m pip install git-filter-repo\n"
            "Depois teste com: git filter-repo --version"
        )

    targets = _discover_targets(
        repo,
        min_mb=min_mb,
        extra_paths=extra_paths,
        keep=keep,
        include_local=include_local,
    )

    if modo == "clean":
        _clean_local(repo, console, dry_run=dry_run)
        return


    if modo == "plan":
        _plan(repo, targets, root_allowed, min_mb, console)
        return

    paths = list(targets.keys())

    if modo == "self-test":
        ok, _ = _self_test(repo, workdir, paths, root_allowed, console)
        sys.exit(0 if ok else 1)

    if modo == "apply":
        _apply_surgery(
            source_root=repo,
            workdir=workdir,
            backup_dir=backup_dir,
            targets=targets,
            root_md_allowed=root_allowed,
            remote=remote,
            push=push,
            skip_self_test=skip_self_test,
            force=force,
            yes=yes,
            min_mb=min_mb,
            console=console,
        )
        return

    if modo == "recover":
        _recover_local(
            source_root=repo,
            remote=remote,
            branch=branch,
            force=force,
            yes=yes,
            console=console,
        )
        return

def _clean_local(repo, console, dry_run=False):
    """Limpa objetos lixo do .git local. Não toca no histórico."""
    git_dir = Path(repo) / ".git"
    
    # 1) tmp_packs e tmp_objs (restos de operações interrompidas)
    tmp_files = list(git_dir.glob("objects/pack/tmp_*")) + \
                list(git_dir.glob("objects/**/tmp_*"))
    tmp_size = sum(f.stat().st_size for f in tmp_files)
    
    # 2) Packs órfãos (sem .idx correspondente)
    pack_dir = git_dir / "objects" / "pack"
    orphan_packs = [p for p in pack_dir.glob("*.pack") 
                    if not p.with_suffix(".idx").exists()]
    orphan_size = sum(p.stat().st_size for p in orphan_packs)
    
    # 3) Estimativa de espaço recuperável
    total_recoverable = tmp_size + orphan_size
    
    console.print(f"\n[bold cyan]🧹 [SURGERY CLEAN] Diagnóstico do .git:[/bold cyan]")
    console.print(f"   tmp_packs/objs:  {len(tmp_files)} arquivo(s), {tmp_size/MB:.1f} MB")
    console.print(f"   Packs órfãos:    {len(orphan_packs)} arquivo(s), {orphan_size/MB:.1f} MB")
    console.print(f"   Recuperável:     {total_recoverable/MB:.1f} MB")
    
    # 4) Verificar espaço livre vs necessidade do gc
    free = _espaco_livre(repo)
    pack_size = sum(p.stat().st_size for p in pack_dir.glob("*.pack"))
    gc_needs = pack_size  # gc precisa de ~1x o pack em espaço temporário
    
    console.print(f"\n   Pack atual:      {pack_size/MB:.1f} MB")
    console.print(f"   Espaço livre:    {free/MB:.0f} MB")
    console.print(f"   GC precisa de:   ~{gc_needs/MB:.0f} MB temporários")
    
    if free < gc_needs:
        console.print(f"[bold red]   ⚠️ Espaço insuficiente para git gc.[/bold red]")
        console.print(f"[yellow]   Apenas limpeza de tmp/órfãos será feita.[/yellow]")
        can_gc = False
    else:
        can_gc = True
    
    if dry_run:
        console.print(f"\n[yellow][DRY-RUN] Nada alterado.[/yellow]")
        return
    
    # 5) Executar limpeza
    deleted = 0
    for f in tmp_files + orphan_packs:
        try:
            os.chmod(f, 0o600)
            f.unlink()
            deleted += 1
        except Exception as e:
            console.print(f"   [red]✘ {f.name}: {e}[/red]")
    
    console.print(f"[green]   ✔ {deleted} arquivo(s) lixo removido(s)[/green]")
    
    # 6) Expurgar reflog + gc (só se houver espaço)
    _git(["reflog", "expire", "--expire=now", "--all"], cwd=repo)
    
    if can_gc:
        console.print("[cyan]   Executando git gc...[/cyan]")
        try:
            _git(["gc", "--prune=now"], cwd=repo)
            console.print("[green]   ✔ git gc concluído[/green]")
        except Exception as e:
            console.print(f"[yellow]   ⚠️ gc falhou: {e}[/yellow]")
            console.print("[yellow]   Tentando repack incremental...[/yellow]")
            try:
                _git(["repack", "-d"], cwd=repo)  # -d é menos agressivo que -a -d -f
                _git(["prune"], cwd=repo)
                console.print("[green]   ✔ repack incremental concluído[/green]")
            except Exception as e2:
                console.print(f"[red]   ✘ repack também falhou: {e2}[/red]")
    else:
        console.print("[yellow]   ⚠️ git gc pulado (espaço insuficiente)[/yellow]")
    
    # 7) Resultado final
    after_pack = sum(p.stat().st_size for p in pack_dir.glob("*.pack"))
    console.print(f"\n[bold]   Pack final: {after_pack/MB:.1f} MB[/bold]")

