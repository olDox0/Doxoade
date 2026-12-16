# doxoade\commands\web_systems\telemetry_desktop.py
"""Coletor de telemetria desktop — parseia o log real do HermesRouter."""
from __future__ import annotations

import json
import re
import time
import threading
from pathlib import Path
from typing import Optional, Callable

LOG_DIR = Path.cwd() / ".doxoade" / "websys" / "sysutils_gui"
LOG_FILE = LOG_DIR / "sysutils_gui.log"

# Regex robusta: captura tudo entre [" e "] no final da linha
# O .+ é greedy, então pega até o ÚLTIMO "] da linha
_JS_MSG_RE = re.compile(r'\[JS→PY\]\s+\["(.+)"\]\s*$')

# Resposta Python→JS (quando hermes_router tiver logs)
_RT_RE = re.compile(r'\[HERMES\]\s+→\s+resposta\s+id=(\S+)\s+status=(\S+)\s+len=(\d+)')


def parse_log_line(line: str) -> Optional[dict]:
    """Extrai eventos do log real."""
    # Mensagem JS→Python
    m = _JS_MSG_RE.search(line)
    if m:
        raw = m.group(1)
        # Remove escapes duplos que o logging adiciona
        raw = raw.replace('\\"', '"').replace('\\\\', '\\')
        try:
            msg = json.loads(raw)
            return {
                "kind": "js_message",
                "id": msg.get("id"),
                "action": msg.get("action"),
                "payload": msg.get("payload", {}),
                "size": len(raw),
            }
        except json.JSONDecodeError as e:
            # Fallback: tenta extrair action mesmo com JSON truncado
            action_m = re.search(r'"action"\s*:\s*"([^"]+)"', raw)
            if action_m:
                return {
                    "kind": "js_message_partial",
                    "action": action_m.group(1),
                    "parse_error": str(e),
                }
            return {"kind": "parse_fail", "raw": raw[:200]}

    # Resposta Python→JS (round-trip)
    m = _RT_RE.search(line)
    if m:
        return {
            "kind": "roundtrip",
            "id": m.group(1),
            "status": m.group(2),
            "len": int(m.group(3)),
        }

    return None


def stream_telemetry(on_event: Optional[Callable] = None,
                     stop: Optional[threading.Event] = None,
                     debug: bool = False):
    """Lê o log em tempo real e extrai eventos."""
    if not LOG_FILE.exists():
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        LOG_FILE.touch()

    stop = stop or threading.Event()
    with LOG_FILE.open("r", encoding="utf-8", errors="replace") as f:
        f.seek(0, 2)  # Vai para o final
        while not stop.is_set():
            line = f.readline()
            if line:
                if debug:
                    print(f"[DEBUG] Lendo: {line.rstrip()[:120]}")
                ev = parse_log_line(line)
                if ev:
                    if debug:
                        print(f"[DEBUG] Parseado: {ev}")
                    if on_event:
                        on_event(ev)
            else:
                time.sleep(0.3)


def start_collector(on_event: Optional[Callable] = None,
                    debug: bool = False
                    ) -> tuple[threading.Thread, threading.Event]:
    stop = threading.Event()
    t = threading.Thread(target=stream_telemetry,
                         args=(on_event, stop, debug),
                         daemon=True, name="telemetry-desktop")
    t.start()
    return t, stop
