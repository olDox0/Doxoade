# -*- coding: utf-8 -*-
"""COCONUT — Configuração operacional independente."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_RAM_MB = 1024
MIN_RAM_MB = 256
MAX_RAM_MB = 8192

DEFAULT_SSH_PORT = 2223
DEFAULT_SERIAL_PORT = 8374

HOST = "127.0.0.1"

QEMU_WINDOWS_PATH = Path(
    r"C:\Program Files\qemu\qemu-system-x86_64.exe"
)


@dataclass(frozen=True)
class CoconutConfig:
    root: Path
    ram_mb: int = DEFAULT_RAM_MB
    ssh_port: int = DEFAULT_SSH_PORT
    serial_port: int = DEFAULT_SERIAL_PORT

    @property
    def state_dir(self) -> Path:
        return self.root / ".doxoade" / "coconut"

    @property
    def disk_file(self) -> Path:
        return self.state_dir / "alpine.qcow2"

    @property
    def iso_file(self) -> Path:
        return self.state_dir / "alpine-virt.iso"

    @property
    def pid_file(self) -> Path:
        return self.state_dir / "qemu.pid"

    @property
    def serial_log(self) -> Path:
        return self.state_dir / "serial.log"

    @property
    def qemu_log(self) -> Path:
        return self.state_dir / "qemu.log"

    @property
    def daemon_log(self) -> Path:
        return self.state_dir / "daemon.log"

    @property
    def ssh_dir(self) -> Path:
        return self.state_dir / "ssh"

    def __post_init__(self) -> None:
        if not MIN_RAM_MB <= self.ram_mb <= MAX_RAM_MB:
            raise ValueError(
                f"RAM inválida: {self.ram_mb} MiB"
            )

        for port in (self.ssh_port, self.serial_port):
            if not 1024 <= port <= 65535:
                raise ValueError(f"Porta inválida: {port}")

        if self.ssh_port == self.serial_port:
            raise ValueError("Portas SSH e serial devem ser distintas.")


def load_config(root: Path | None = None) -> CoconutConfig:
    """Carrega configuração sem iniciar processos."""

    if root is None:
        root = Path(
            os.environ.get("DOXOADE_PROJECT_ROOT", os.getcwd())
        )

    return CoconutConfig(
        root=root.resolve(),
        ram_mb=int(os.environ.get(
            "COCONUT_RAM_MB", DEFAULT_RAM_MB
        )),
        ssh_port=int(os.environ.get(
            "COCONUT_SSH_PORT", DEFAULT_SSH_PORT
        )),
        serial_port=int(os.environ.get(
            "COCONUT_SERIAL_PORT", DEFAULT_SERIAL_PORT
        )),
    )