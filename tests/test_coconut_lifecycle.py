# -*- coding: utf-8 -*-
import json
import socket

import pytest

from doxoade.coconut import daemon
from doxoade.coconut.config import CoconutConfig


def test_command_isolated_and_identifiable(tmp_path):
    cfg = CoconutConfig(root=tmp_path, ram_mb=1280)
    cmd = daemon.build_command(cfg, "qemu")
    assert cmd[0] == "qemu"
    assert cmd[cmd.index("-m") + 1] == "1280"
    assert cmd[cmd.index("-name") + 1] == daemon.PROCESS_NAME
    assert f"file={cfg.disk_file},format=qcow2,if=virtio" in cmd
    assert "user,id=net0,hostfwd=tcp:127.0.0.1:2223-:22" in cmd
    assert "tcp:127.0.0.1:8374,server=on,wait=off" in cmd
    assert cmd[cmd.index("-monitor") + 1] == "none"
    assert not cfg.state_dir.exists()


def test_missing_media(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    assert daemon.missing_media(cfg) == [str(cfg.disk_file)]
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.touch()
    assert daemon.missing_media(cfg) == []


def test_port_check_detects_occupied_port(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        occupied_port = listener.getsockname()[1]
        cfg = CoconutConfig(
            root=tmp_path,
            ssh_port=occupied_port,
            serial_port=8374,
        )
        with pytest.raises(RuntimeError, match="ocupada"):
            daemon.check_ports(cfg)


def test_pid_reuse_is_not_treated_as_coconut(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.touch()
    cfg.pid_file.write_text(json.dumps({
        "pid": 321,
        "executable": "C:/QEMU/qemu-system-x86_64.exe",
        "disk_file": str(cfg.disk_file),
        "create_time": 10.0,
    }), encoding="utf-8")

    class ReusedPid:
        pid = 321

        def create_time(self):
            return 99.0

    monkeypatch.setattr(daemon.psutil, "Process", lambda _pid: ReusedPid())
    result = daemon.process_status(cfg)
    assert result["state"] == "stale"
    assert result["pid"] == 321


def test_stop_does_not_signal_reused_pid(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.touch()
    cfg.pid_file.write_text(json.dumps({
        "pid": 654,
        "executable": "C:/QEMU/qemu-system-x86_64.exe",
        "disk_file": str(cfg.disk_file),
        "create_time": 1.0,
    }), encoding="utf-8")

    class ReusedPid:
        pid = 654
        terminated = False

        def create_time(self):
            return 2.0

        def terminate(self):
            self.terminated = True

    process = ReusedPid()
    monkeypatch.setattr(daemon.psutil, "Process", lambda _pid: process)
    result = daemon.stop_vm(cfg)
    assert result["state"] == "stopped"
    assert not process.terminated
    assert not cfg.pid_file.exists()


def test_invalid_pid_record_is_not_silently_removed(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    cfg.state_dir.mkdir(parents=True)
    cfg.pid_file.write_text("not-json", encoding="utf-8")
    result = daemon.process_status(cfg)
    assert result["state"] == "invalid"
    assert cfg.pid_file.exists()


def test_start_persists_identity_and_stop_terminates_only_that_process(
    tmp_path, monkeypatch
):
    executable = str(tmp_path / "qemu-system-x86_64.exe")
    ssh_port = _free_port()
    serial_port = _free_port()
    while serial_port == ssh_port:
        serial_port = _free_port()
    cfg = CoconutConfig(
        root=tmp_path,
        ssh_port=ssh_port,
        serial_port=serial_port,
    )
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.touch()

    class FakeChild:
        pid = 9876

        def poll(self):
            return None

    command_holder = {}

    class FakeProcess:
        pid = 9876
        terminated = False

        def create_time(self):
            return 1234.5

        def exe(self):
            return executable

        def cmdline(self):
            return command_holder["command"]

        def terminate(self):
            self.terminated = True

        def wait(self, timeout=None):
            return 0

        def kill(self):
            self.terminated = True

    fake_process = FakeProcess()

    def fake_popen(command, **_kwargs):
        command_holder["command"] = command
        return FakeChild()

    monkeypatch.setattr(daemon.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(daemon.psutil, "Process", lambda _pid: fake_process)

    started = daemon.start_vm(cfg, executable=executable)
    assert started["state"] == "running"
    assert started["pid"] == 9876
    assert daemon.process_status(cfg)["state"] == "running"
    assert cfg.pid_file.is_file()

    qmp_calls = []
    monkeypatch.setattr(daemon, "qmp_execute", lambda port, command, timeout=3.0: qmp_calls.append((port, command)) or {"return": {}})
    stopped = daemon.stop_vm(cfg)
    assert stopped["state"] == "stopped"
    assert stopped["shutdown"] == "acpi"
    assert qmp_calls == [(cfg.qmp_port, "system_powerdown")]
    assert not fake_process.terminated
    assert not cfg.pid_file.exists()


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]
