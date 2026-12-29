# -*- coding: utf-8 -*-
"""Planejamento do QEMU COCONUT; não inicia processos."""
from pathlib import Path

from .config import CoconutConfig, HOST
from doxoade.tools.emulator_systems.qemu_detector import QemuDetector


def find_qemu():
    info = QemuDetector.detect("x86_64")
    if not info or not info.is_operational:
        raise RuntimeError("QEMU x86_64 operacional não encontrado.")
    return info


def build_command(cfg: CoconutConfig, executable: str) -> list[str]:
    """Somente constrói argumentos; não exige mídia nem inicia a VM."""
    return [
        executable, "-m", str(cfg.ram_mb),
        "-drive", f"file={cfg.disk_file},format=qcow2,if=virtio",
        "-netdev", f"user,id=net0,hostfwd=tcp:{HOST}:{cfg.ssh_port}-:22",
        "-device", "virtio-net-pci,netdev=net0",
        "-serial", f"tcp:{HOST}:{cfg.serial_port},server=on,wait=off",
        "-display", "none",
    ]


def missing_media(cfg: CoconutConfig) -> list[str]:
    return [] if cfg.disk_file.is_file() else [str(cfg.disk_file)]
