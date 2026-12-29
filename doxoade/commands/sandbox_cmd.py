# -*- coding: utf-8 -*-
"""COCONUT — Interface de gerenciamento."""
import subprocess

import click

from doxoade.coconut.config import load_config
from doxoade.coconut.daemon import build_command, find_qemu, missing_media


@click.group("coconut")
def sandbox_group():
    """Gerenciamento do sandbox Coconut."""


@sandbox_group.command("status")
def sandbox_status():
    """Exibe a configuração e a presença do disco."""
    cfg = load_config()
    click.echo(f"Estado: {cfg.state_dir}")
    click.echo(f"Disco: {cfg.disk_file} ({'presente' if cfg.disk_file.is_file() else 'ausente'})")
    click.echo(f"RAM: {cfg.ram_mb} MiB")
    click.echo(f"SSH: {cfg.ssh_port} | Serial: {cfg.serial_port}")
    click.echo("Processo: gerenciamento ainda não implementado.")


@sandbox_group.command("doctor")
def sandbox_doctor():
    """Diagnostica configuração e disponibilidade do QEMU."""
    cfg = load_config()
    click.echo(f"Estado: {cfg.state_dir}")
    click.echo(f"Disco: {'presente' if cfg.disk_file.is_file() else 'ausente'}")
    try:
        info = find_qemu()
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"QEMU: {info.path}")
    click.echo(f"Versão: {info.version} | Aceleração reportada: {info.accel}")
    click.echo("Diagnóstico concluído; portas e execução não verificadas.")


@sandbox_group.command("start")
@click.option("--dry-run", is_flag=True, help="Mostra o comando sem iniciar a VM.")
def sandbox_start(dry_run):
    """Planeja a inicialização; execução real ainda não habilitada."""
    if not dry_run:
        raise click.ClickException("Inicialização real ainda não habilitada. Use --dry-run.")
    cfg = load_config()
    try:
        info = find_qemu()
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    cmd = build_command(cfg, info.path)
    click.echo("[DRY-RUN] Nenhuma VM iniciada.")
    click.echo(subprocess.list2cmdline(cmd))
    for path in missing_media(cfg):
        click.echo(f"[AVISO] Disco ausente: {path}")
    click.echo("[AVISO] Plano de boot do disco; instalação via ISO ainda não implementada.")
