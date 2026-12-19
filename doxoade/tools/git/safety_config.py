# -*- coding: utf-8 -*-
"""Configuração do sistema de snapshots de segurança (safety.toml)."""
from __future__ import annotations

import hashlib
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

CONFIG_REL = Path(".doxoade") / "safety.toml"
DEFAULT_MAX_MB = 5.0

DEFAULT_ALWAYS_PROTECT = [
    "doxoade/research/",
    "doxoade/tools/benzaiten_gui/",
    "doxoade/commands/web_systems/",
    "doxoade/docs/",
    "doxoade/planning/",
    "tests/",
    "studys/",
    "references/",
]

DEFAULT_IGNORE_PATHS = [
    "__pycache__/",
    ".pytest_cache/",
    ".doxoade_cache/",
    ".doxoade/cache/",
    "venv/",
    "build/",
    "*.egg-info/",
]


@dataclass
class SafetyConfig:
    max_mb: float = DEFAULT_MAX_MB
    always_protect: List[str] = field(default_factory=lambda: list(DEFAULT_ALWAYS_PROTECT))
    ignore_paths: List[str] = field(default_factory=lambda: list(DEFAULT_IGNORE_PATHS))
    gitignore_hash: str = ""


def gitignore_hash(root: Path) -> str:
    gi = root / ".gitignore"
    if not gi.exists():
        return ""
    return hashlib.sha256(gi.read_bytes()).hexdigest()

def read_only(root: Path) -> SafetyConfig:
    """Lê o safety.toml sem criar nada; se não existir, usa os padrões."""
    path = root / CONFIG_REL
    if path.exists():
        return _parse_toml(path.read_text(encoding="utf-8"))
    return SafetyConfig(gitignore_hash=gitignore_hash(root))

def _render_toml(cfg: SafetyConfig) -> str:
    def arr(items: List[str]) -> str:
        return "[\n" + "".join(f'  "{i}",\n' for i in items) + "]"

    return (
        "# Gerado pelo Doxoade. Edite à vontade; 'doxoade safety check' avisa\n"
        "# quando o .gitignore mudou desde a última sincronização.\n"
        f"max_mb = {cfg.max_mb}\n"
        f'gitignore_hash = "{cfg.gitignore_hash}"\n\n'
        f"always_protect = {arr(cfg.always_protect)}\n\n"
        f"ignore_paths = {arr(cfg.ignore_paths)}\n"
    )


def _parse_toml(text: str) -> SafetyConfig:
    import tomllib  # Python 3.11+; o projeto usa 3.12

    data = tomllib.loads(text)
    return SafetyConfig(
        max_mb=float(data.get("max_mb", DEFAULT_MAX_MB)),
        always_protect=list(data.get("always_protect", DEFAULT_ALWAYS_PROTECT)),
        ignore_paths=list(data.get("ignore_paths", DEFAULT_IGNORE_PATHS)),
        gitignore_hash=str(data.get("gitignore_hash", "")),
    )


def load_or_create(root: Path) -> tuple[SafetyConfig, bool]:
    """Retorna (config, gitignore_mudou). Cria o arquivo se não existir."""
    path = root / CONFIG_REL
    current_hash = gitignore_hash(root)
    if not path.exists():
        cfg = SafetyConfig(gitignore_hash=current_hash)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_render_toml(cfg), encoding="utf-8")
        return cfg, False
    cfg = _parse_toml(path.read_text(encoding="utf-8"))
    return cfg, cfg.gitignore_hash != current_hash


def sync_gitignore_hash(root: Path) -> None:
    """Registra o hash atual do .gitignore após o usuário revisar a lista."""
    path = root / CONFIG_REL
    cfg = _parse_toml(path.read_text(encoding="utf-8"))
    cfg.gitignore_hash = gitignore_hash(root)
    path.write_text(_render_toml(cfg), encoding="utf-8")
