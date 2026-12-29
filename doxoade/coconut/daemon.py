# -*- coding: utf-8 -*-
"""Ciclo de vida, QMP e armazenamento do QEMU COCONUT."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time
from typing import Any, Callable
from urllib.request import Request, urlopen

import psutil

from .config import CoconutConfig, HOST
from doxoade.tools.emulator_systems.qemu_detector import QemuDetector

PROCESS_NAME = "doxoade-coconut"
STARTUP_GRACE_SECONDS = 0.25
DEFAULT_STOP_TIMEOUT = 30.0
QMP_CONNECT_TIMEOUT = 3.0
DOWNLOAD_CHUNK_SIZE = 1024 * 1024


def find_qemu():
    info = QemuDetector.detect("x86_64")
    if not info or not info.is_operational:
        raise RuntimeError("QEMU x86_64 operacional não encontrado.")
    return info


def find_qemu_img(qemu_executable: str | None = None) -> str:
    """Localiza qemu-img ao lado do QEMU detectado ou no PATH."""
    if qemu_executable is None:
        qemu_executable = find_qemu().path
    qemu_path = Path(qemu_executable)
    img_name = "qemu-img.exe" if os.name == "nt" else "qemu-img"
    sibling = qemu_path.with_name(img_name)
    if sibling.is_file():
        return str(sibling.resolve())
    located = shutil.which("qemu-img")
    if located:
        return os.path.abspath(located)
    raise RuntimeError(
        f"qemu-img não encontrado ao lado de {qemu_executable} nem no PATH."
    )


def build_command(cfg: CoconutConfig, executable: str) -> list[str]:
    """Constrói o boot pelo disco com QMP restrito ao loopback."""
    return [
        executable,
        "-name", PROCESS_NAME,
        "-m", str(cfg.ram_mb),
        "-drive", f"file={cfg.disk_file},format=qcow2,if=virtio",
        "-netdev", f"user,id=net0,hostfwd=tcp:{HOST}:{cfg.ssh_port}-:22",
        "-device", "virtio-net-pci,netdev=net0",
        "-serial", f"tcp:{HOST}:{cfg.serial_port},server=on,wait=off",
        "-qmp", f"tcp:{HOST}:{cfg.qmp_port},server=on,wait=off",
        "-monitor", "none",
        "-display", "none",
    ]


def build_install_command(cfg: CoconutConfig, executable: str) -> list[str]:
    """Planeja boot pela ISO virt mantendo o disco qcow2 como destino."""
    command = build_command(cfg, executable)
    display_index = command.index("-display")
    del command[display_index:display_index + 2]
    command.extend(["-cdrom", str(cfg.iso_file), "-boot", "order=d,menu=on"])
    return command


def build_disk_command(cfg: CoconutConfig, executable: str, size: str | None = None) -> list[str]:
    selected_size = size or cfg.disk_size
    if not re.fullmatch(r"[1-9][0-9]*(?:K|M|G|T)", selected_size, re.IGNORECASE):
        raise ValueError("Tamanho inválido; use valor inteiro com K, M, G ou T (ex.: 4G).")
    return [executable, "create", "-f", "qcow2", str(cfg.disk_file), selected_size]


def missing_media(cfg: CoconutConfig, *, boot_iso: bool = False) -> list[str]:
    missing = []
    if not cfg.disk_file.is_file():
        missing.append(str(cfg.disk_file))
    if boot_iso and not cfg.iso_file.is_file():
        missing.append(str(cfg.iso_file))
    return missing


def check_ports(cfg: CoconutConfig) -> None:
    """Confirma que SSH, serial e QMP podem ser vinculadas no loopback."""
    occupied: list[int] = []
    for port in (cfg.ssh_port, cfg.serial_port, cfg.qmp_port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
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
        raise RuntimeError(f"Registro COCONUT inválido em {cfg.pid_file}: {exc}") from exc
    required = {"pid", "executable", "disk_file", "create_time"}
    if not isinstance(record, dict) or not required.issubset(record):
        raise RuntimeError(
            f"Registro COCONUT incompleto em {cfg.pid_file}; não será alterado automaticamente."
        )
    try:
        record["pid"] = int(record["pid"])
        record["create_time"] = float(record["create_time"])
    except (TypeError, ValueError) as exc:
        raise RuntimeError("PID ou horário inválido no registro COCONUT.") from exc
    if record["pid"] <= 0:
        raise RuntimeError("PID inválido no registro COCONUT.")
    return record


def _process_identity_base(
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
    has_disk = any(disk_marker in os.path.normcase(argument) for argument in args)
    return has_marker and has_disk


def _process_matches(
    process: psutil.Process,
    cfg: CoconutConfig,
    record: dict[str, Any],
) -> bool:
    """Confirma identidade completa, incluindo o endpoint QMP da rodada 04."""
    if not _process_identity_base(process, cfg, record):
        return False
    args = [os.fspath(item) for item in process.cmdline()]
    qmp_marker = f"tcp:{HOST}:{cfg.qmp_port},server=on,wait=off"
    return qmp_marker in args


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
        if _process_identity_base(process, cfg, record):
            return (
                "legacy", process, record,
                "Instância COCONUT de formato anterior detectada, sem endpoint QMP; registro preservado.",
            )
        return "stale", None, record, "O PID não corresponde à identidade COCONUT registrada."
    return "running", process, record, "Processo COCONUT confirmado."


def process_status(cfg: CoconutConfig) -> dict[str, Any]:
    try:
        state, process, record, detail = _inspect(cfg)
    except RuntimeError as exc:
        return {"state": "invalid", "pid": None, "detail": str(exc)}
    return {
        "state": state,
        "pid": process.pid if process is not None else (record["pid"] if record else None),
        "detail": detail,
    }


def get_process_status(cfg: CoconutConfig) -> dict[str, Any]:
    return process_status(cfg)


@contextmanager
def _state_lock(cfg: CoconutConfig):
    cfg.state_dir.mkdir(parents=True, exist_ok=True)
    lock_path = cfg.pid_file.with_suffix(".lock")
    try:
        descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise RuntimeError(f"Operação COCONUT já em andamento ou lock órfão: {lock_path}") from exc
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
    temporary.write_text(json.dumps(record, indent=2, sort_keys=True), encoding="utf-8")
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
        return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:])
    except OSError:
        return "(log indisponível)"


def _start_vm(
    cfg: CoconutConfig,
    executable: str | None,
    *,
    boot_iso: bool,
) -> dict[str, Any]:
    with _state_lock(cfg):
        missing = missing_media(cfg, boot_iso=boot_iso)
        if missing:
            raise RuntimeError("Mídia ausente: " + ", ".join(missing))
        if executable is None:
            executable = find_qemu().path
        state, _, _, detail = _inspect(cfg)
        if state == "running":
            raise RuntimeError("A VM COCONUT já está em execução.")
        if state in {"unknown", "invalid", "legacy"}:
            raise RuntimeError(detail + " Encerre a instância antiga manualmente; nenhum processo foi sinalizado.")
        if state == "stale":
            cfg.pid_file.unlink(missing_ok=True)
        check_ports(cfg)
        cfg.state_dir.mkdir(parents=True, exist_ok=True)
        command = (
            build_install_command(cfg, executable)
            if boot_iso else build_command(cfg, executable)
        )
        options: dict[str, Any] = {
            "stdin": subprocess.DEVNULL,
            "stderr": subprocess.STDOUT,
            "close_fds": True,
        }
        if os.name == "nt":
            options["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        else:
            options["start_new_session"] = True
        try:
            with cfg.qemu_log.open("ab") as log_file:
                options["stdout"] = log_file
                child = subprocess.Popen(command, **options)
        except OSError as exc:
            raise RuntimeError(f"Não foi possível iniciar o QEMU: {exc}") from exc
        time.sleep(STARTUP_GRACE_SECONDS)
        if child.poll() is not None:
            raise RuntimeError("QEMU encerrou durante a inicialização. Log:\n" + _log_tail(cfg.qemu_log))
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
                "mode": "install" if boot_iso else "disk",
            }
            if not _process_matches(process, cfg, record):
                raise RuntimeError("O processo iniciado não passou na verificação de identidade.")
            _write_record(cfg, record)
        except Exception as exc:
            _terminate_untracked_child(child)
            if isinstance(exc, RuntimeError):
                raise
            raise RuntimeError(f"Falha ao registrar/validar o processo QEMU: {exc}") from exc
        return {
            "state": "running",
            "pid": child.pid,
            "mode": record["mode"],
            "detail": "QEMU iniciado e identidade persistida.",
        }


def start_vm(cfg: CoconutConfig, executable: str | None = None) -> dict[str, Any]:
    """Inicia o sistema instalado pelo disco qcow2."""
    return _start_vm(cfg, executable, boot_iso=False)


def start_install_vm(cfg: CoconutConfig, executable: str | None = None) -> dict[str, Any]:
    """Inicia o instalador Alpine pela ISO, mantendo o qcow2 como destino."""
    return _start_vm(cfg, executable, boot_iso=True)


def _qmp_read_response(reader, request_id: str) -> dict[str, Any]:
    while True:
        line = reader.readline()
        if not line:
            raise RuntimeError("Conexão QMP encerrada antes da resposta.")
        try:
            payload = json.loads(line)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Resposta JSON inválida recebida do QMP.") from exc
        if "event" in payload:
            continue
        if payload.get("id") != request_id:
            continue
        if "error" in payload:
            raise RuntimeError(f"QMP rejeitou o comando: {payload['error']}")
        if "return" not in payload:
            raise RuntimeError(f"Resposta QMP inesperada: {payload}")
        return payload


def qmp_execute(port: int, command: str, timeout: float = QMP_CONNECT_TIMEOUT) -> dict[str, Any]:
    """Conecta ao QMP local, negocia capabilities e executa um comando."""
    with socket.create_connection((HOST, port), timeout=timeout) as connection:
        connection.settimeout(timeout)
        reader = connection.makefile("r", encoding="utf-8", newline="\n")
        writer = connection.makefile("w", encoding="utf-8", newline="\n")
        try:
            greeting_line = reader.readline()
            if not greeting_line:
                raise RuntimeError("QMP não enviou saudação.")
            greeting = json.loads(greeting_line)
            if not isinstance(greeting, dict) or "QMP" not in greeting:
                raise RuntimeError("Saudação QMP inválida.")
            writer.write(json.dumps({"execute": "qmp_capabilities", "id": "coconut-capabilities"}) + "\r\n")
            writer.flush()
            _qmp_read_response(reader, "coconut-capabilities")
            writer.write(json.dumps({"execute": command, "id": "coconut-command"}) + "\r\n")
            writer.flush()
            return _qmp_read_response(reader, "coconut-command")
        finally:
            reader.close()
            writer.close()


def stop_vm(cfg: CoconutConfig, timeout: float = DEFAULT_STOP_TIMEOUT) -> dict[str, Any]:
    """Solicita ACPI via QMP; usa encerramento forçado apenas após timeout."""
    if not 0.1 <= timeout <= 300.0:
        raise ValueError("Timeout deve estar entre 0,1 e 300 segundos.")
    with _state_lock(cfg):
        state, process, record, detail = _inspect(cfg)
        if state == "stopped":
            return {"state": "stopped", "pid": None, "shutdown": "none", "detail": detail}
        if state in {"invalid", "unknown", "legacy"}:
            raise RuntimeError(detail + " Stop automático bloqueado para preservar a instância.")
        if state == "stale":
            cfg.pid_file.unlink(missing_ok=True)
            return {
                "state": "stopped", "pid": None, "shutdown": "stale-record",
                "detail": detail + " Registro obsoleto removido; nenhum processo sinalizado.",
            }
        assert process is not None and record is not None
        pid = process.pid
        qmp_error = None
        try:
            qmp_execute(cfg.qmp_port, "system_powerdown", timeout=QMP_CONNECT_TIMEOUT)
        except (OSError, RuntimeError, ValueError) as exc:
            qmp_error = str(exc)
        try:
            process.wait(timeout=timeout)
            shutdown_mode = "acpi" if qmp_error is None else "process-exit"
        except psutil.TimeoutExpired:
            # Re-identifica imediatamente antes do fallback: nunca sinaliza um PID divergente.
            try:
                current = psutil.Process(pid)
                if not _process_matches(current, cfg, record):
                    raise RuntimeError(
                        "A identidade do processo mudou durante o shutdown; nenhum sinal foi enviado."
                    )
            except psutil.NoSuchProcess:
                current = None
            if current is not None:
                try:
                    current.terminate()
                    try:
                        current.wait(timeout=3.0)
                    except psutil.TimeoutExpired:
                        latest = psutil.Process(pid)
                        if not _process_matches(latest, cfg, record):
                            raise RuntimeError(
                                "A identidade mudou antes do kill; encerramento interrompido."
                            )
                        latest.kill()
                        latest.wait(timeout=3.0)
                except psutil.NoSuchProcess:
                    pass
                except psutil.AccessDenied as exc:
                    raise RuntimeError(f"Sem permissão para encerrar o processo COCONUT {pid}.") from exc
            shutdown_mode = "forced-fallback"
        except psutil.NoSuchProcess:
            shutdown_mode = "acpi"
        cfg.pid_file.unlink(missing_ok=True)
        if shutdown_mode == "acpi":
            message = "Desligamento do convidado concluído após solicitação ACPI via QMP."
        elif shutdown_mode == "process-exit":
            message = "Processo QEMU encerrou; solicitação ACPI foi enviada ou a VM já estava saindo."
        else:
            suffix = f" Erro QMP: {qmp_error}" if qmp_error else ""
            message = "Timeout ACPI; fallback de encerramento do processo QEMU executado." + suffix
        return {"state": "stopped", "pid": pid, "shutdown": shutdown_mode, "detail": message}


def create_disk(
    cfg: CoconutConfig,
    executable: str | None = None,
    size: str | None = None,
) -> dict[str, Any]:
    """Cria qcow2 sem sobrescrever uma imagem já existente."""
    selected_size = size or cfg.disk_size
    if cfg.disk_file.exists():
        raise RuntimeError(f"O disco já existe e não será sobrescrito: {cfg.disk_file}")
    if executable is None:
        executable = find_qemu_img()
    cfg.state_dir.mkdir(parents=True, exist_ok=True)
    command = build_disk_command(cfg, executable, selected_size)
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Falha ao executar qemu-img: {exc}") from exc
    if result.returncode != 0 or not cfg.disk_file.is_file():
        cfg.disk_file.unlink(missing_ok=True)
        detail = (result.stderr or result.stdout or "sem detalhes").strip()
        raise RuntimeError(f"qemu-img não criou o disco (código {result.returncode}): {detail}")
    return {"path": str(cfg.disk_file), "size": selected_size, "command": command}


def _open_url(url: str, timeout: float = 30.0):
    request = Request(url, headers={"User-Agent": "Doxoade-COCONUT/1.0"})
    return urlopen(request, timeout=timeout)


def download_iso(
    cfg: CoconutConfig,
    *,
    urlopen_fn: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Baixa Alpine virt e só promove o arquivo após validação SHA-256."""
    if cfg.iso_file.exists():
        raise RuntimeError(f"A ISO já existe e não será sobrescrita: {cfg.iso_file}")
    opener = urlopen_fn or _open_url
    cfg.state_dir.mkdir(parents=True, exist_ok=True)
    sidecar = opener(cfg.iso_sha256_url, timeout=30.0)
    with sidecar:
        checksum_text = sidecar.read().decode("ascii", errors="strict").strip()
    match = re.match(r"^([0-9a-fA-F]{64})\s+", checksum_text)
    if not match:
        raise RuntimeError("Arquivo oficial SHA-256 da ISO possui formato inesperado.")
    expected = match.group(1).lower()
    temporary = cfg.iso_file.with_suffix(cfg.iso_file.suffix + ".part")
    digest = hashlib.sha256()
    try:
        response = opener(cfg.iso_url, timeout=60.0)
        with response, temporary.open("wb") as output:
            while True:
                chunk = response.read(DOWNLOAD_CHUNK_SIZE)
                if not chunk:
                    break
                output.write(chunk)
                digest.update(chunk)
        actual = digest.hexdigest()
        if actual != expected:
            raise RuntimeError(
                f"SHA-256 divergente para Alpine ISO: esperado {expected}, obtido {actual}."
            )
        os.replace(temporary, cfg.iso_file)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return {
        "path": str(cfg.iso_file),
        "version": cfg.alpine_version,
        "sha256": expected,
        "url": cfg.iso_url,
    }
