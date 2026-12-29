# -*- coding: utf-8 -*-
"""COCONUT — Configuração operacional independente."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

DEFAULT_RAM_MB = 1024
MIN_RAM_MB = 256
MAX_RAM_MB = 8192
DEFAULT_SSH_PORT = 2223
DEFAULT_SERIAL_PORT = 8374
DEFAULT_QMP_PORT = 8375
DEFAULT_DISK_SIZE = "4G"
DEFAULT_ALPINE_VERSION = "3.25.1"
HOST = "127.0.0.1"
QEMU_WINDOWS_PATH = Path(r"C:\Program Files\qemu\qemu-system-x86_64.exe")
_DISK_SIZE_RE = re.compile(r"^[1-9][0-9]*(?:K|M|G|T)$", re.IGNORECASE)
_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


@dataclass(frozen=True)
class CoconutConfig:
    root: Path
    ram_mb: int = DEFAULT_RAM_MB
    ssh_port: int = DEFAULT_SSH_PORT
    serial_port: int = DEFAULT_SERIAL_PORT
    qmp_port: int = DEFAULT_QMP_PORT
    disk_size: str = DEFAULT_DISK_SIZE
    alpine_version: str = DEFAULT_ALPINE_VERSION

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
    def iso_name(self) -> str:
        return f"alpine-virt-{self.alpine_version}-x86_64.iso"

    @property
    def iso_url(self) -> str:
        branch = ".".join(self.alpine_version.split(".")[:2])
        return (
            f"https://dl-cdn.alpinelinux.org/v{branch}/"
            f"releases/x86_64/{self.iso_name}"
        )

    @property
    def iso_sha256_url(self) -> str:
        return self.iso_url + ".sha256"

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
            raise ValueError(f"RAM inválida: {self.ram_mb} MiB")
        ports = (self.ssh_port, self.serial_port, self.qmp_port)
        for port in ports:
            if not 1024 <= port <= 65535:
                raise ValueError(f"Porta inválida: {port}")
        if len(set(ports)) != len(ports):
            raise ValueError("Portas SSH, serial e QMP devem ser distintas.")
        if not _DISK_SIZE_RE.fullmatch(self.disk_size):
            raise ValueError(
                "Tamanho de disco inválido; use valor inteiro com K, M, G ou T (ex.: 4G)."
            )
        if not _VERSION_RE.fullmatch(self.alpine_version):
            raise ValueError("Versão Alpine inválida; formato esperado: X.Y.Z.")


def load_config(root: Path | None = None) -> CoconutConfig:
    """Carrega configuração sem iniciar processos nem acessar a rede."""
    if root is None:
        root = Path(os.environ.get("DOXOADE_PROJECT_ROOT", os.getcwd()))
    return CoconutConfig(
        root=root.resolve(),
        ram_mb=int(os.environ.get("COCONUT_RAM_MB", DEFAULT_RAM_MB)),
        ssh_port=int(os.environ.get("COCONUT_SSH_PORT", DEFAULT_SSH_PORT)),
        serial_port=int(os.environ.get("COCONUT_SERIAL_PORT", DEFAULT_SERIAL_PORT)),
        qmp_port=int(os.environ.get("COCONUT_QMP_PORT", DEFAULT_QMP_PORT)),
        disk_size=os.environ.get("COCONUT_DISK_SIZE", DEFAULT_DISK_SIZE),
        alpine_version=os.environ.get(
            "COCONUT_ALPINE_VERSION", DEFAULT_ALPINE_VERSION
        ),
    )
