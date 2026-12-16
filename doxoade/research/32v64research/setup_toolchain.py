#!/usr/bin/env python3
"""
setup_toolchain.py — Fase 2 do 32v64research.

Valida/instala toolchain 32 bits. Consome env_state_<ts>.json mais recente.
Produz logs/setup_<ts>.log + logs/toolchain_state_<ts>.json.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
OUT_DIR = Path("logs")
LOG_PATH = OUT_DIR / f"setup_{TS}.log"
STATE_PATH = OUT_DIR / f"toolchain_state_{TS}.json"

_estado: dict = {}
_avisos: list[dict] = []

def log(level: str, msg: str) -> None:
    linha = f"[{datetime.now().strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}] [{level}] {msg}"
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(linha + "\n")
    print(linha)

def aviso(tag: str, msg: str) -> None:
    _avisos.append({"tag": tag, "msg": msg})
    log("WARN", f"{tag} — {msg}")

def run_cmd(cmd: list[str], timeout: int = 30) -> dict:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return {"ok": r.returncode == 0, "out": r.stdout.strip(),
                "err": r.stderr.strip(), "rc": r.returncode}
    except subprocess.TimeoutExpired:
        return {"ok": False, "out": "", "err": "timeout", "rc": -1}
    except FileNotFoundError:
        return {"ok": False, "out": "", "err": "not found", "rc": -1}