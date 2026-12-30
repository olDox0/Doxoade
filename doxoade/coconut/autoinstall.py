# -*- coding: utf-8 -*-
"""Instalacao Alpine automatizada com answerfile de uso unico."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import ipaddress
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import time
from typing import Callable

from doxoade.coconut.config import CoconutConfig
from doxoade.coconut.daemon import get_process_status

ANSWERFILE_NAME = "coconut-install.answer"
DEFAULT_ANSWER_PORT = 8376
GUEST_HOST = "10.0.2.2"
GUEST_NETWORK = ipaddress.ip_network("10.0.2.0/24")


def validate_public_key(public_key: str) -> str:
    """Aceita somente uma chave publica OpenSSH Ed25519 em uma linha."""
    value = public_key.strip()
    parts = value.split()
    if len(parts) < 2 or parts[0] != "ssh-ed25519":
        raise ValueError("A chave publica COCONUT deve ser OpenSSH ssh-ed25519.")
    if "\n" in value or "\r" in value:
        raise ValueError("A chave publica deve ocupar uma unica linha.")
    return value


def build_answerfile(public_key: str) -> str:
    """Gera answerfile sem senha; setup-alpine perguntara a senha root."""
    key = validate_public_key(public_key)
    return (
        "# COCONUT Alpine unattended answer file; generated locally.\n"
        "KEYMAPOPTS=none\n"
        "HOSTNAMEOPTS=coconut\n"
        "DEVDOPTS=mdev\n"
        'INTERFACESOPTS="auto lo\n'
        "iface lo inet loopback\n\n"
        "auto eth0\n"
        "iface eth0 inet dhcp\n"
        '"\n'
        "TIMEZONEOPTS=America/Sao_Paulo\n"
        "PROXYOPTS=none\n"
        'APKREPOSOPTS="-1"\n'
        "USEROPTS=none\n"
        "SSHDOPTS=openssh\n"
        f"ROOTSSHKEY='{key}'\n"
        "NTPOPTS=none\n"
        'DISKOPTS="-m sys /dev/vda"\n'
        'ROOTFS=ext4\n'
        'SWAP_SIZE=512\n'
        'DISKLABEL=dos\n'
        'BOOTLOADER=syslinux\n'
        'KERNELOPTS="console=tty0 console=ttyS0,115200n8"\n'
    )


def _ssh_keygen_path() -> str:
    found = shutil.which("ssh-keygen")
    if found:
        return found
    if os.name == "nt":
        candidate = Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32" / "OpenSSH" / "ssh-keygen.exe"
        if candidate.is_file():
            return str(candidate)
    raise RuntimeError(
        "ssh-keygen nao encontrado. Instale/ative o cliente OpenSSH do Windows."
    )


def ensure_ssh_keypair(cfg: CoconutConfig) -> str:
    """Gera chave COCONUT dedicada; nunca sobrescreve um par incompleto."""
    cfg.ssh_dir.mkdir(parents=True, exist_ok=True)
    private_key = cfg.ssh_dir / "id_ed25519"
    public_key = cfg.ssh_dir / "id_ed25519.pub"
    if private_key.exists() and public_key.exists():
        return validate_public_key(public_key.read_text(encoding="utf-8"))
    if private_key.exists() or public_key.exists():
        raise RuntimeError(
            f"Par SSH incompleto em {cfg.ssh_dir}; preserve os arquivos e inspecione manualmente."
        )
    command = [
        _ssh_keygen_path(), "-q", "-t", "ed25519", "-N", "",
        "-C", "doxoade-coconut", "-f", str(private_key),
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=30, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Falha ao gerar chave SSH COCONUT: {exc}") from exc
    if result.returncode != 0 or not private_key.is_file() or not public_key.is_file():
        detail = (result.stderr or result.stdout or "sem detalhes").strip()
        raise RuntimeError(f"ssh-keygen nao concluiu a geracao da chave: {detail}")
    return validate_public_key(public_key.read_text(encoding="utf-8"))


def write_answerfile(cfg: CoconutConfig) -> Path:
    public_key = ensure_ssh_keypair(cfg)
    cfg.state_dir.mkdir(parents=True, exist_ok=True)
    target = cfg.state_dir / ANSWERFILE_NAME
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(build_answerfile(public_key), encoding="utf-8", newline="\n")
    os.replace(temporary, target)
    return target


def _assert_install_vm(cfg: CoconutConfig) -> None:
    status = get_process_status(cfg)
    if status.get("state") != "running":
        raise RuntimeError(
            "A VM COCONUT nao esta confirmada como running; mantenha o instalador ativo."
        )
    try:
        record = json.loads(cfg.pid_file.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"Nao foi possivel validar o registro QEMU: {exc}") from exc
    if record.get("mode") != "install":
        raise RuntimeError(
            "A instancia ativa nao foi iniciada em modo install; answerfile nao sera servido."
        )


def _guest_client(address: str) -> bool:
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    return ip.is_loopback or (ip.version == 4 and ip in GUEST_NETWORK)


def serve_answerfile(
    cfg: CoconutConfig,
    *,
    port: int = DEFAULT_ANSWER_PORT,
    timeout: int = 300,
    on_ready: Callable[[str], None] | None = None,
) -> bool:
    """Serve answerfile uma unica vez para o QEMU SLIRP; retorna se foi entregue."""
    if port != 0 and not 1024 <= port <= 65535:
        raise ValueError("Porta do answerfile deve estar entre 1024 e 65535.")
    if port != 0 and port in {cfg.ssh_port, cfg.serial_port, cfg.qmp_port}:
        raise ValueError("Porta do answerfile conflita com SSH, serial ou QMP.")
    if not 10 <= timeout <= 1800:
        raise ValueError("Timeout deve estar entre 10 e 1800 segundos.")
    _assert_install_vm(cfg)
    answerfile = write_answerfile(cfg)
    payload = answerfile.read_bytes()
    token = secrets.token_urlsafe(24)
    expected_path = f"/{token}"

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802 - API do BaseHTTPRequestHandler
            if not _guest_client(self.client_address[0]):
                self.send_error(403, "Guest-only endpoint")
                return
            if self.path != expected_path:
                self.send_error(404)
                return
            if self.server.answer_served:
                self.send_error(410)
                return
            self.server.answer_served = True
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store, max-age=0")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, _format, *_args):
            return

    try:
        server = HTTPServer(("0.0.0.0", port), Handler)
    except OSError as exc:
        raise RuntimeError(f"Nao foi possivel abrir servidor HTTP na porta {port}: {exc}") from exc
    server.answer_served = False
    server.timeout = 1.0
    actual_port = server.server_address[1]
    url = f"http://{GUEST_HOST}:{actual_port}{expected_path}"
    if on_ready is not None:
        on_ready(url)
    deadline = time.monotonic() + timeout
    try:
        while not server.answer_served and time.monotonic() < deadline:
            server.handle_request()
            if get_process_status(cfg).get("state") != "running":
                break
    finally:
        server.server_close()
    return bool(server.answer_served)
