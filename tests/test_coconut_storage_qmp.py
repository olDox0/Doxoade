# -*- coding: utf-8 -*-
import hashlib
import json
import socket
import threading
import pytest

from doxoade.coconut import daemon
from doxoade.coconut.config import CoconutConfig


def test_config_has_distinct_qmp_port_and_alpine_virt_version(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    assert cfg.qmp_port == 8375
    assert cfg.alpine_version == "3.25.1"
    assert cfg.iso_name == "alpine-virt-3.25.1-x86_64.iso"
    assert cfg.iso_url == "https://dl-cdn.alpinelinux.org/v3.25/releases/x86_64/alpine-virt-3.25.1-x86_64.iso"


def test_duplicate_qmp_port_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="distintas"):
        CoconutConfig(root=tmp_path, qmp_port=2223)


def test_qmp_and_install_command_are_isolated(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    command = daemon.build_command(cfg, "qemu")
    assert command[command.index("-qmp") + 1] == "tcp:127.0.0.1:8375,server=on,wait=off"
    install = daemon.build_install_command(cfg, "qemu")
    assert install[install.index("-cdrom") + 1] == str(cfg.iso_file)
    assert install[install.index("-boot") + 1] == "order=d,menu=on"
    assert "-display" not in install
    assert not cfg.state_dir.exists()


def test_check_ports_checks_qmp_port(tmp_path):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        occupied = listener.getsockname()[1]
        cfg = CoconutConfig(root=tmp_path, qmp_port=occupied)
        with pytest.raises(RuntimeError, match="ocupada"):
            daemon.check_ports(cfg)


def test_legacy_instance_is_preserved_and_not_stopped_automatically(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.touch()
    old_command = [
        "qemu", "-name", daemon.PROCESS_NAME,
        "-drive", f"file={cfg.disk_file},format=qcow2,if=virtio",
    ]
    cfg.pid_file.write_text(json.dumps({
        "pid": 765, "executable": "C:/QEMU/qemu.exe",
        "disk_file": str(cfg.disk_file), "create_time": 10.0,
    }), encoding="utf-8")

    class LegacyProcess:
        pid = 765
        def create_time(self): return 10.0
        def exe(self): return "C:/QEMU/qemu.exe"
        def cmdline(self): return old_command

    monkeypatch.setattr(daemon.psutil, "Process", lambda _pid: LegacyProcess())
    assert daemon.process_status(cfg)["state"] == "legacy"
    with pytest.raises(RuntimeError, match="Stop automático bloqueado"):
        daemon.stop_vm(cfg, timeout=0.1)
    assert cfg.pid_file.exists()


def test_stop_uses_forced_fallback_only_after_acpi_timeout(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.touch()
    executable = "C:/QEMU/qemu.exe"
    command = daemon.build_command(cfg, executable)
    cfg.pid_file.write_text(json.dumps({
        "pid": 876, "executable": executable,
        "disk_file": str(cfg.disk_file.resolve()), "create_time": 42.0,
    }), encoding="utf-8")

    class FakeProcess:
        pid = 876
        terminated = False
        waits = 0
        def create_time(self): return 42.0
        def exe(self): return executable
        def cmdline(self): return command
        def wait(self, timeout=None):
            self.waits += 1
            if self.waits == 1:
                raise daemon.psutil.TimeoutExpired(timeout, pid=self.pid)
            return 0
        def terminate(self): self.terminated = True
        def kill(self): self.terminated = True

    process = FakeProcess()
    qmp_calls = []
    monkeypatch.setattr(daemon.psutil, "Process", lambda _pid: process)
    monkeypatch.setattr(daemon, "qmp_execute", lambda port, name, timeout=3.0: qmp_calls.append((port, name)) or {"return": {}})
    result = daemon.stop_vm(cfg, timeout=0.1)
    assert result["shutdown"] == "forced-fallback"
    assert process.terminated
    assert qmp_calls == [(cfg.qmp_port, "system_powerdown")]
    assert not cfg.pid_file.exists()


def test_qmp_exec_negotiates_capabilities_and_skips_events():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]
    received = []
    failures = []

    def serve():
        try:
            connection, _ = server.accept()
            with connection:
                stream = connection.makefile("rwb")
                stream.write(b'{"QMP":{"version":{},"capabilities":[]}}\r\n')
                stream.flush()
                first = json.loads(stream.readline())
                received.append(first)
                stream.write(b'{"return":{},"id":"coconut-capabilities"}\r\n')
                stream.flush()
                second = json.loads(stream.readline())
                received.append(second)
                stream.write(b'{"event":"RESET","data":{}}\r\n')
                stream.write(b'{"return":{},"id":"coconut-command"}\r\n')
                stream.flush()
        except Exception as exc:  # pragma: no cover - surfaced in assertion below
            failures.append(exc)
        finally:
            server.close()

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    result = daemon.qmp_execute(port, "system_powerdown", timeout=2.0)
    thread.join(timeout=2.0)
    assert not failures
    assert received[0]["execute"] == "qmp_capabilities"
    assert received[1]["execute"] == "system_powerdown"
    assert result == {"return": {}, "id": "coconut-command"}


def test_disk_command_uses_qcow2_and_selected_size(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    command = daemon.build_disk_command(cfg, "qemu-img", "8G")
    assert command == ["qemu-img", "create", "-f", "qcow2", str(cfg.disk_file), "8G"]


def test_create_disk_refuses_to_overwrite_existing_image(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.write_bytes(b"existing")
    with pytest.raises(RuntimeError, match="não será sobrescrito"):
        daemon.create_disk(cfg, executable="qemu-img")
    assert cfg.disk_file.read_bytes() == b"existing"


def test_create_disk_executes_qemu_img_and_checks_output(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)

    class Result:
        returncode = 0
        stdout = "Formatting qcow2"
        stderr = ""

    def fake_run(command, **kwargs):
        assert command[-1] == "4G"
        assert kwargs["timeout"] == 180
        cfg.disk_file.write_bytes(b"qcow2-test")
        return Result()

    monkeypatch.setattr(daemon.subprocess, "run", fake_run)
    result = daemon.create_disk(cfg, executable="qemu-img")
    assert result["size"] == "4G"
    assert cfg.disk_file.is_file()


def test_download_iso_verifies_sha256_before_promoting_file(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    payload = b"synthetic-alpine-iso-for-test"
    checksum = hashlib.sha256(payload).hexdigest()

    class FakeResponse:
        def __init__(self, content):
            self.content = content
            self.offset = 0

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self, size=-1):
            if size < 0:
                chunk = self.content[self.offset:]
                self.offset = len(self.content)
                return chunk
            chunk = self.content[self.offset:self.offset + size]
            self.offset += len(chunk)
            return chunk

    def fake_open(url, timeout=30.0):
        if url == cfg.iso_sha256_url:
            return FakeResponse(f"{checksum}  {cfg.iso_name}\n".encode("ascii"))
        if url == cfg.iso_url:
            return FakeResponse(payload)
        raise AssertionError(url)

    result = daemon.download_iso(cfg, urlopen_fn=fake_open)
    assert cfg.iso_file.read_bytes() == payload
    assert result["sha256"] == checksum
    assert not cfg.iso_file.with_suffix(".iso.part").exists()


def test_download_iso_rejects_checksum_mismatch(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    payload = b"incorrect-payload"
    expected = "0" * 64

    class FakeResponse:
        def __init__(self, content):
            self.content = content
        def __enter__(self):
            return self
        def __exit__(self, *_args):
            return False
        def read(self, _size=-1):
            data, self.content = self.content, b""
            return data

    def fake_open(url, timeout=30.0):
        if url == cfg.iso_sha256_url:
            return FakeResponse(f"{expected}  {cfg.iso_name}".encode("ascii"))
        return FakeResponse(payload)

    with pytest.raises(RuntimeError, match="SHA-256 divergente"):
        daemon.download_iso(cfg, urlopen_fn=fake_open)
    assert not cfg.iso_file.exists()
    assert not cfg.iso_file.with_suffix(".iso.part").exists()
