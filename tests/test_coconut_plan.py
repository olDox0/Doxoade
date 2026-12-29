# -*- coding: utf-8 -*-
from pathlib import Path

from doxoade.coconut.config import CoconutConfig
from doxoade.coconut.daemon import build_command, missing_media


def test_command_isolated(tmp_path):
    cfg = CoconutConfig(root=tmp_path, ram_mb=1280)
    cmd = build_command(cfg, "qemu")
    assert cmd[0] == "qemu"
    assert cmd[cmd.index("-m") + 1] == "1280"
    assert f"file={cfg.disk_file},format=qcow2,if=virtio" in cmd
    assert "user,id=net0,hostfwd=tcp:127.0.0.1:2223-:22" in cmd
    assert "tcp:127.0.0.1:8374,server=on,wait=off" in cmd
    assert not cfg.state_dir.exists()


def test_missing_media(tmp_path):
    cfg = CoconutConfig(root=tmp_path)
    assert missing_media(cfg) == [str(cfg.disk_file)]
    cfg.state_dir.mkdir(parents=True)
    cfg.disk_file.touch()
    assert missing_media(cfg) == []
