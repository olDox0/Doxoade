# -*- coding: utf-8 -*-
"""Ciclo de vida seguro do QEMU COCONUT."""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import subprocess
import time
from typing import Any

import psutil

from .config import CoconutConfig, HOST
from doxoade.tools.emulator_systems.qemu_detector import QemuDetector

PROCESS_NAME = "doxoade-coconut"
STARTUP_GRACE_SECONDS = 0.25
DEFAULT_STOP_TIMEOUT = 8.0


def find_qemu():
    info = QemuDetector.detect("x86_64")
    if not info or not info.is_operational:
        raise RuntimeError("QEMU x86_64 operacional não encontrado.")
    return info


def build_command(cfg: CoconutConfig, executable: str) -> list[str]:
    """Constrói os argumentos sem iniciar a VM."""
    return [
        executable,
        "-name", PROCESS_NAME,
        "-m", str(cfg.ram_mb),
        "-drive", f"file={cfg.disk_file},format=qcow2,if=virtio",
        "-netdev", f"user,id=net0,hostfwd=tcp:{HOST}:{cfg.ssh_port}-:22",
        "-device", "virtio-net-pci,netdev=net0",
        "-serial", f"tcp:{HOST}:{cfg.serial_port},server=on,wait=off",
        "-monitor", "none",
        "-display", "none",
    ]


def missing_media(cfg: CoconutConfig) -> list[str]:
    return [] if cfg.disk_file.is_file() else [str(cfg.disk_file)]


def check_ports(cfg: CoconutConfig) -> None:
    """Falha antes do boot se alguma porta localhost já estiver ocupada."""
    occupied: list[int] = []
    for port in (cfg.ssh_port, cfg.serial_port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(
                    socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1
                )
            try:
                sock.bind((HOST, port))
            except OSError:
                occupied.append(port)
    if occupied:
        ports = ", ".join(str(port) for port in occupied)
        raise RuntimeError(f"Porta(s) localhost ocupada(s): {ports}.")


def _normal_path(value: str | Path) -> str:
    return os.path.normcase(os.path.abspath(os.fspath(value)))


def _read_record(cfg: CoconutConfig) -> dict[str, Any]:
    try:
        record = json.loads(cfg.pid_file.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RuntimeError(
            f"Registro COCONUT inválido em {cfg.pid_file}: {exc}"
        ) from exc
    required = {"pid", "executable", "disk_file", "create_time"}
    if not isinstance(record, dict) or not required.issubset(record):
        raise RuntimeError(
            f"Registro COCONUT incompleto em {cfg.pid_file}; "
            "não será alterado automaticamente."
        )
    try:
        record["pid"] = int(record["pid"])
        record["create_time"] = float(record["create_time"])
    except (TypeError, ValueError) as exc:
        raise RuntimeError("PID ou horário inválido no registro COCONUT.") from exc
    if record["pid"] <= 0:
        raise RuntimeError("PID inválido no registro COCONUT.")
    return record


def _process_matches(
    process: psutil.Process,
    cfg: CoconutConfig,
    record: dict[str, Any],
) -> bool:
    """Confirma PID, criação, executável, disco e marcador COCONUT."""
    if process.pid != record["pid"]:
        return False
    if abs(process.create_time() - record["create_time"]) > 0.05:
        return False
    if _normal_path(process.exe()) != _normal_path(record["executable"]):
        return False
    if _normal_path(record["disk_file"]) != _normal_path(cfg.disk_file):
        return False

    args = [os.fspath(item) for item in process.cmdline()]
    has_marker = any(
        args[index] == "-name" and args[index + 1] == PROCESS_NAME
        for index in range(len(args) - 1)
    )
    disk_marker = _normal_path(cfg.disk_file)
    has_disk = any(
        disk_marker in os.path.normcase(argument)
        for argument in args
    )
    return has_marker and has_disk


def _inspect(cfg: CoconutConfig) -> tuple[str, psutil.Process | None, dict[str, Any] | None, str]:
    if not cfg.pid_file.exists():
        return "stopped", None, None, "Nenhum registro de processo."
    record = _read_record(cfg)
    try:
        process = psutil.Process(record["pid"])
        matches = _process_matches(process, cfg, record)
    except psutil.NoSuchProcess:
        return "stale", None, record, "O processo registrado não existe mais."
    except psutil.AccessDenied:
        return "unknown", None, record, "Sem permissão para verificar o processo."
    except psutil.ZombieProcess:
        return "stale", None, record, "O processo registrado está encerrado."
    if not matches:
        return "stale", None, record, "O PID não corresponde à identidade COCONUT registrada."
    return "running", process, record, "Processo COCONUT confirmado."


def process_status(cfg: CoconutConfig) -> dict[str, Any]:
    """Retorna estado sem sinalizar ou modificar qualquer processo."""
    try:
        state, process, record, detail = _inspect(cfg)
    except RuntimeError as exc:
        return {"state": "invalid", "pid": None, "detail": str(exc)}
    return {
        "state": state,
        "pid": process.pid if process is not None else (
            record["pid"] if record else None
        ),
        "detail": detail,
    }


def get_process_status(cfg: CoconutConfig) -> dict[str, Any]:
    """Nome público usado pela interface CLI."""
    return process_status(cfg)


@contextmanager
def _state_lock(cfg: CoconutConfig):
    """Impede start/stop concorrentes; lock órfão exige inspeção manual."""
    cfg.state_dir.mkdir(parents=True, exist_ok=True)
    lock_path = cfg.pid_file.with_suffix(".lock")
    try:
        descriptor = os.open(
            lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600
        )
    except FileExistsError as exc:
        raise RuntimeError(
            f"Operação COCONUT já em andamento ou lock órfão: {lock_path}"
        ) from exc
    try:
        os.write(descriptor, str(os.getpid()).encode("ascii"))
        os.close(descriptor)
        yield
    finally:
        try:
            os.close(descriptor)
        except OSError:
            pass
        try:
            lock_path.unlink(missing_ok=True)
        except OSError:
            pass


def _write_record(cfg: CoconutConfig, record: dict[str, Any]) -> None:
    temporary = cfg.pid_file.with_suffix(".pid.tmp")
    temporary.write_text(
        json.dumps(record, indent=2, sort_keys=True), encoding="utf-8"
    )
    os.replace(temporary, cfg.pid_file)


def _terminate_untracked_child(child: subprocess.Popen) -> None:
    try:
        if child.poll() is None:
            child.terminate()
            child.wait(timeout=2.0)
    except (OSError, subprocess.TimeoutExpired):
        try:
            child.kill()
        except OSError:
            pass


def _log_tail(path: Path, lines: int = 25) -> str:
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
        return "\n".join(content.splitlines()[-lines:])
    except OSError:
        return "(log indisponível)"


def start_vm(cfg: CoconutConfig, executable: str | None = None) -> dict[str, Any]:
    """Inicia uma VM e grava metadados verificáveis da instância."""
    with _state_lock(cfg):
        if missing_media(cfg):
            raise RuntimeError(
                "Disco Alpine ausente: " + ", ".join(missing_media(cfg))
            )
        if executable is None:
            executable = find_qemu().path

        state, _, _, detail = _inspect(cfg)
        if state == "running":
            raise RuntimeError("A VM COCONUT já está em execução.")
        if state == "unknown":
            raise RuntimeError(detail)
        if state == "invalid":
            raise RuntimeError(detail)
        if state == "stale":
            # Remove somente o registro obsoleto; nunca sinaliza o PID divergente.
            cfg.pid_file.unlink(missing_ok=True)

        check_ports(cfg)
        cfg.state_dir.mkdir(parents=True, exist_ok=True)
        command = build_command(cfg, executable)
        popen_options: dict[str, Any] = {
            "stdin": subprocess.DEVNULL,
            "stdout": None,
            "stderr": subprocess.STDOUT,
            "close_fds": True,
        }
        if os.name == "nt":
            popen_options["creationflags"] = getattr(
                subprocess, "CREATE_NEW_PROCESS_GROUP", 0
            )
        else:
            popen_options["start_new_session"] = True

        try:
            with cfg.qemu_log.open("ab") as log_file:
                popen_options["stdout"] = log_file
                child = subprocess.Popen(command, **popen_options)
        except OSError as exc:
            raise RuntimeError(f"Não foi possível iniciar o QEMU: {exc}") from exc

        time.sleep(STARTUP_GRACE_SECONDS)
        if child.poll() is not None:
            raise RuntimeError(
                "QEMU encerrou durante a inicialização. Log:\n"
                + _log_tail(cfg.qemu_log)
            )

        try:
            process = psutil.Process(child.pid)
            record = {
                "pid": child.pid,
                "executable": process.exe(),
                "disk_file": str(cfg.disk_file.resolve()),
                "create_time": process.create_time(),
                "started_at": time.time(),
                "command": command,
                "process_name": PROCESS_NAME,
            }
            if not _process_matches(process, cfg, record):
                raise RuntimeError(
                    "O processo iniciado não passou na verificação de identidade."
                )
            _write_record(cfg, record)
        except Exception as exc:
            _terminate_untracked_child(child)
            if isinstance(exc, RuntimeError):
                raise
            raise RuntimeError(
                f"Falha ao registrar/validar o processo QEMU: {exc}"
            ) from exc

        return {"state": "running", "pid": child.pid, "detail": "QEMU iniciado e identificado."}


def stop_vm(
    cfg: CoconutConfig,
    timeout: float = DEFAULT_STOP_TIMEOUT,
) -> dict[str, Any]:
    """Encerra somente o processo cuja identidade confere com o registro."""
    with _state_lock(cfg):
        state, process, _, detail = _inspect(cfg)
        if state == "stopped":
            return {"state": "stopped", "pid": None, "detail": detail}
        if state == "invalid" or state == "unknown":
            raise RuntimeError(detail)
        if state == "stale":
            cfg.pid_file.unlink(missing_ok=True)
            return {"state": "stopped", "pid": None, "detail": detail + " Registro obsoleto removido; nenhum processo sinalizado."}
        assert process is not None
        pid = process.pid
        try:
            process.terminate()
            try:
                process.wait(timeout=timeout)
            except psutil.TimeoutExpired:
                # O objeto psutil mantém a identidade do processo observada.
                process.kill()
                process.wait(timeout=3.0)
        except psutil.NoSuchProcess:
            pass
        except psutil.AccessDenied as exc:
            raise RuntimeError(
                f"Sem permissão para encerrar o processo COCONUT {pid}."
            ) from exc
        cfg.pid_file.unlink(missing_ok=True)
        return {"state": "stopped", "pid": pid, "detail": "Processo COCONUT encerrado."}
