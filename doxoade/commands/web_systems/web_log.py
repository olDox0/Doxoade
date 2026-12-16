"""Logging por sistema web. Sem dependências externas."""
from __future__ import annotations

import logging
import sys
from pathlib import Path

LOG_ROOT = Path(".doxoade") / "websys"
CHANNELS = ("build", "runtime", "error")


def log_dir(app: str) -> Path:
    return LOG_ROOT / app


def log_file(app: str, channel: str = "build") -> Path:
    return log_dir(app) / f"{channel}.log"


def get_logger(app: str, channel: str = "build", verbose: bool = False) -> logging.Logger:
    """Logger isolado por (app, channel). Idempotente."""
    name = f"doxoade.websys.{app}.{channel}"
    lg = logging.getLogger(name)
    lg.setLevel(logging.DEBUG)
    lg.propagate = False

    if lg.handlers:  # já configurado nesta sessão
        return lg

    path = log_file(app, channel)
    path.parent.mkdir(parents=True, exist_ok=True)

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)-7s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    fh = logging.FileHandler(path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    lg.addHandler(fh)

    sh = logging.StreamHandler(sys.stderr)
    sh.setLevel(logging.DEBUG if verbose else logging.INFO)
    sh.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))
    lg.addHandler(sh)

    return lg


def read_log(app: str, channel: str = "build", tail: int | None = None) -> str:
    path = log_file(app, channel)
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    if tail:
        text = "\n".join(text.splitlines()[-tail:])
    return text


def clear_log(app: str, channel: str | None = None) -> int:
    targets = [channel] if channel else list(CHANNELS)
    n = 0
    for ch in targets:
        p = log_file(app, ch)
        if p.exists():
            p.unlink()
            n += 1
    return n
