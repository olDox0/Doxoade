# -*- coding: utf-8 -*-
"""COCONUT — Interface de gerenciamento."""
import subprocess

import click

from doxoade.coconut.config import load_config
from doxoade.coconut.autoinstall import serve_answerfile
from doxoade.coconut.daemon import (
    build_command,
    build_disk_command,
    build_install_command,
    create_disk,
    download_iso,
    find_qemu,
    find_qemu_img,
    get_process_status,
    missing_media,
    start_install_vm,
    start_vm,
    stop_vm,
)


@click.group("coconut")
def sandbox_group():
    """Gerenciamento do sandbox Coconut."""


@sandbox_group.command("status")
def sandbox_status():
    cfg = load_config()
    state = get_process_status(cfg)
    click.echo(f"Estado: {cfg.state_dir}")
    click.echo(f"Disco: {cfg.disk_file} ({'presente' if cfg.disk_file.is_file() else 'ausente'})")
    click.echo(f"Tamanho configurado: {cfg.disk_size}")
    click.echo(f"ISO Alpine: {cfg.iso_file} ({'presente' if cfg.iso_file.is_file() else 'ausente'})")
    click.echo(f"Versão Alpine: {cfg.alpine_version}")
    click.echo(f"RAM: {cfg.ram_mb} MiB")
    click.echo(f"SSH: {cfg.ssh_port} | Serial: {cfg.serial_port} | QMP: {cfg.qmp_port}")
    click.echo(f"Processo: {state['state']} | PID: {state['pid'] or '-'}")
    click.echo(state["detail"])


@sandbox_group.command("doctor")
def sandbox_doctor():
    cfg = load_config()
    click.echo(f"Estado: {cfg.state_dir}")
    click.echo(f"Disco: {'presente' if cfg.disk_file.is_file() else 'ausente'}")
    click.echo(f"ISO: {'presente' if cfg.iso_file.is_file() else 'ausente'} ({cfg.alpine_version})")
    try:
        info = find_qemu()
        img = find_qemu_img(info.path)
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"QEMU: {info.path}")
    click.echo(f"Versão: {info.version} | Aceleração reportada: {info.accel}")
    click.echo(f"QEMU IMG: {img}")
    state = get_process_status(cfg)
    click.echo(f"Processo: {state['state']} | PID: {state['pid'] or '-'}")
    click.echo("Portas SSH, serial e QMP são verificadas antes do start.")


@sandbox_group.command("create-disk")
@click.option("--size", default=None, help="Capacidade virtual (ex.: 4G, 8G, 512M).")
@click.option("--dry-run", is_flag=True, help="Mostra o comando sem criar o disco.")
def sandbox_create_disk(size, dry_run):
    cfg = load_config()
    try:
        img = find_qemu_img()
        if dry_run:
            click.echo("[DRY-RUN] Nenhum disco criado.")
            click.echo(subprocess.list2cmdline(build_disk_command(cfg, img, size)))
            return
        result = create_disk(cfg, executable=img, size=size)
    except (RuntimeError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"Disco criado: {result['path']} | Capacidade: {result['size']}")


@sandbox_group.command("download-iso")
@click.option("--dry-run", is_flag=True, help="Mostra URL oficial sem baixar.")
def sandbox_download_iso(dry_run):
    cfg = load_config()
    if dry_run:
        click.echo("[DRY-RUN] Nenhum download executado.")
        click.echo(f"ISO: {cfg.iso_url}")
        click.echo(f"SHA-256: {cfg.iso_sha256_url}")
        return
    try:
        result = download_iso(cfg)
    except (OSError, RuntimeError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"ISO validada: {result['path']}")
    click.echo(f"Alpine {result['version']} | SHA-256: {result['sha256']}")


@sandbox_group.command("install")
@click.option("--dry-run", is_flag=True, help="Mostra o boot pela ISO sem iniciar a VM.")
def sandbox_install(dry_run):
    cfg = load_config()
    try:
        info = find_qemu()
        command = build_install_command(cfg, info.path)
        if dry_run:
            click.echo("[DRY-RUN] Nenhuma VM iniciada.")
            click.echo(subprocess.list2cmdline(command))
            for path in missing_media(cfg, boot_iso=True):
                click.echo(f"[AVISO] Mídia ausente: {path}")
            return
        result = start_install_vm(cfg, info.path)
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"Instalador Alpine iniciado. PID: {result['pid']}")
    click.echo("Conclua setup-alpine no console gráfico QEMU; instale no disco virtio.")


@sandbox_group.command("start")
@click.option("--dry-run", is_flag=True, help="Mostra o comando sem iniciar a VM.")
def sandbox_start(dry_run):
    cfg = load_config()
    try:
        info = find_qemu()
        command = build_command(cfg, info.path)
        if dry_run:
            click.echo("[DRY-RUN] Nenhuma VM iniciada.")
            click.echo(subprocess.list2cmdline(command))
            for path in missing_media(cfg):
                click.echo(f"[AVISO] Disco ausente: {path}")
            return
        result = start_vm(cfg, info.path)
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"COCONUT iniciado. PID: {result['pid']}")


@sandbox_group.command("serve-answerfile")
@click.option(
    "--port", type=click.IntRange(1024, 65535), default=8376,
    show_default=True, help="Porta HTTP temporaria acessivel pelo QEMU.",
)
@click.option(
    "--timeout", type=click.IntRange(10, 1800), default=300,
    show_default=True, help="Tempo maximo aguardando o download pelo Alpine.",
)
def sandbox_serve_answerfile(port, timeout):
    """Serve answerfile de uso unico para automatizar setup-alpine."""
    cfg = load_config()

    def announce(url):
        click.echo("Answerfile preparado; servidor temporario ativo.")
        click.echo(f"URL para o Alpine: {url}")
        click.echo("Na janela QEMU, entre como root e execute:")
        click.echo("  udhcpc -i eth0")
        click.echo(f'  setup-alpine -f "{url}"')
        click.echo("A senha de root e a confirmacao de apagamento do /dev/vda continuarao interativas.")

    try:
        served = serve_answerfile(
            cfg, port=port, timeout=timeout, on_ready=announce
        )
    except (OSError, RuntimeError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    if not served:
        raise click.ClickException(
            "O Alpine nao solicitou o answerfile antes do timeout ou a VM foi encerrada."
        )
    click.echo("Answerfile entregue uma vez; servidor HTTP encerrado.")
    click.echo(f"Chave privada preservada em: {cfg.ssh_dir / 'id_ed25519'}")


@sandbox_group.command("stop")
@click.option(
    "--timeout", type=click.FloatRange(min=0.1, max=300.0),
    default=30.0, show_default=True,
    help="Tempo para o convidado responder ao pedido ACPI antes do fallback.",
)
def sandbox_stop(timeout):
    cfg = load_config()
    try:
        result = stop_vm(cfg, timeout=timeout)
    except (RuntimeError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(result["detail"])
    if result["pid"]:
        click.echo(f"PID: {result['pid']} | Modo: {result['shutdown']}")
