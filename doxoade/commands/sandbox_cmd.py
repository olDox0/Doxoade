# -*- coding: utf-8 -*-
"""COCONUT — Interface de gerenciamento."""
import subprocess

import click

from doxoade.coconut.config import load_config
from doxoade.coconut.daemon import (
    build_command,
    find_qemu,
    get_process_status,
    missing_media,
    start_vm,
    stop_vm,
)


@click.group("coconut")
def sandbox_group():
    """Gerenciamento do sandbox Coconut."""


@sandbox_group.command("status")
def sandbox_status():
    """Exibe configuração e estado do processo COCONUT."""
    cfg = load_config()
    state = get_process_status(cfg)
    click.echo(f"Estado: {cfg.state_dir}")
    click.echo(f"Disco: {cfg.disk_file} ({'presente' if cfg.disk_file.is_file() else 'ausente'})")
    click.echo(f"RAM: {cfg.ram_mb} MiB")
    click.echo(f"SSH: {cfg.ssh_port} | Serial: {cfg.serial_port}")
    click.echo(f"Processo: {state['state']} | PID: {state['pid'] or '-'}")
    click.echo(state["detail"])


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
    state = get_process_status(cfg)
    click.echo(f"Processo: {state['state']} | PID: {state['pid'] or '-'}")
    click.echo("Diagnóstico concluído; portas são verificadas no start.")


@sandbox_group.command("start")
@click.option("--dry-run", is_flag=True, help="Mostra o comando sem iniciar a VM.")
def sandbox_start(dry_run):
    """Inicia a VM ou apenas exibe o plano com --dry-run."""
    cfg = load_config()
    try:
        info = find_qemu()
        command = build_command(cfg, info.path)
        if dry_run:
            click.echo("[DRY-RUN] Nenhuma VM iniciada.")
            click.echo(subprocess.list2cmdline(command))
            for path in missing_media(cfg):
                click.echo(f"[AVISO] Disco ausente: {path}")
            click.echo("[AVISO] Instalação via ISO ainda não implementada.")
            return
        result = start_vm(cfg, info.path)
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"COCONUT iniciado. PID: {result['pid']}")


@sandbox_group.command("stop")
@click.option(
    "--timeout", type=click.FloatRange(min=0.1, max=120.0),
    default=8.0, show_default=True,
    help="Segundos aguardando encerramento gracioso antes de forçar.",
)
def sandbox_stop(timeout):
    """Encerra somente a instância COCONUT identificada."""
    cfg = load_config()
    try:
        result = stop_vm(cfg, timeout=timeout)
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(result["detail"])
    if result["pid"]:
        click.echo(f"PID: {result['pid']}")
