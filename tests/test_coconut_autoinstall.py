# -*- coding: utf-8 -*-
import json
import threading
from urllib.request import urlopen

import pytest

from doxoade.coconut import autoinstall
from doxoade.coconut.config import CoconutConfig

PUBLIC_KEY = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAITestOnly coconut-test"


def test_answerfile_has_expected_non_secret_install_settings():
    answer = autoinstall.build_answerfile(PUBLIC_KEY)
    assert "HOSTNAMEOPTS=coconut" in answer
    assert "iface eth0 inet dhcp" in answer
    assert "TIMEZONEOPTS=America/Sao_Paulo" in answer
    assert 'DISKOPTS="-m sys /dev/vda"' in answer
    assert 'SSHDOPTS=openssh' in answer
    assert f"ROOTSSHKEY='{PUBLIC_KEY}'" in answer
    assert 'KERNELOPTS="console=tty0 console=ttyS0,115200n8"' in answer
    assert "USEROPTS=none" in answer
    assert "passwd" not in answer.lower()
    assert "ERASE_DISKS" not in answer


def test_answerfile_rejects_non_ed25519_key():
    with pytest.raises(ValueError, match="ssh-ed25519"):
        autoinstall.build_answerfile("ssh-rsa AAAATEST invalid")


def test_existing_ssh_keypair_is_reused(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)
    cfg.ssh_dir.mkdir(parents=True)
    (cfg.ssh_dir / "id_ed25519").write_text("PRIVATE", encoding="utf-8")
    (cfg.ssh_dir / "id_ed25519.pub").write_text(PUBLIC_KEY, encoding="utf-8")
    monkeypatch.setattr(
        autoinstall.subprocess, "run",
        lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("should reuse key")),
    )
    assert autoinstall.ensure_ssh_keypair(cfg) == PUBLIC_KEY


def test_incomplete_ssh_keypair_is_not_overwritten(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    cfg.ssh_dir.mkdir(parents=True)
    (cfg.ssh_dir / "id_ed25519").write_text("PRIVATE", encoding="utf-8")
    with pytest.raises(RuntimeError, match="incompleto"):
        autoinstall.ensure_ssh_keypair(cfg)


def test_answerfile_server_requires_active_install_vm(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)
    monkeypatch.setattr(
        autoinstall, "get_process_status", lambda _cfg: {"state": "stopped"}
    )
    with pytest.raises(RuntimeError, match="running"):
        autoinstall.serve_answerfile(cfg, port=18376, timeout=10)


def test_answerfile_server_is_one_shot_and_returns_content(tmp_path, monkeypatch):
    cfg = CoconutConfig(root=tmp_path)
    cfg.state_dir.mkdir(parents=True)
    cfg.pid_file.write_text(json.dumps({"mode": "install"}), encoding="utf-8")
    monkeypatch.setattr(
        autoinstall, "get_process_status", lambda _cfg: {"state": "running"}
    )
    monkeypatch.setattr(autoinstall, "ensure_ssh_keypair", lambda _cfg: PUBLIC_KEY)
    ready = threading.Event()
    received = {}

    def announce(url):
        received["url"] = url
        ready.set()

    result = {}
    worker = threading.Thread(
        target=lambda: result.setdefault(
            "served",
            autoinstall.serve_answerfile(
                cfg, port=0, timeout=10, on_ready=announce
            ),
        ),
        daemon=True,
    )
    worker.start()
    assert ready.wait(3)
    guest_url = received["url"].replace("10.0.2.2", "127.0.0.1")
    with urlopen(guest_url, timeout=3) as response:
        body = response.read().decode("utf-8")
    worker.join(3)
    assert not worker.is_alive()
    assert result["served"] is True
    assert f"ROOTSSHKEY='{PUBLIC_KEY}'" in body
    assert cfg.ssh_dir.exists() is False  # key generation was replaced by the test stub
