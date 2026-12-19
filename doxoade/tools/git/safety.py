# -*- coding: utf-8 -*-
"""Snapshots de segurança em branch local, sem tocar no índice real."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional, Tuple

from doxoade.tools.git import safety_config as sc

REF_PREFIX = "refs/heads/safety/"
MANIFEST_DIR = Path(".doxoade") / "safety"
MB = 1024 * 1024


@dataclass
class SnapshotInfo:
    id: str
    ref: str
    commit: str
    operation: str
    oversized: List[Tuple[str, float]] = field(default_factory=list)
    files: int = 0


def _git(repo: Path, *args: str, env: Optional[dict] = None, check: bool = True) -> str:
    res = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True,
        env=env, check=check,
    )
    return res.stdout.strip()


def _is_protected(path: str, protected: List[str]) -> bool:
    return any(path == p.rstrip("/") or path.startswith(p.rstrip("/") + "/") for p in protected)


def _candidate_ignored(repo: Path) -> List[str]:
    out = _git(repo, "ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z", check=False)
    return [p for p in out.split("\0") if p]


def create_snapshot(repo: Path, operation: str) -> SnapshotInfo:
    repo = Path(repo)
    cfg, _ = sc.load_or_create(repo)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    snap_id = f"{stamp}-{operation}"
    ref = REF_PREFIX + snap_id

    with tempfile.TemporaryDirectory() as tmpdir:
        index = os.path.join(tmpdir, "index")
        env = {**os.environ, "GIT_INDEX_FILE": index}
        oversized: List[Tuple[str, float]] = []
        head = _git(repo, "rev-parse", "--verify", "HEAD", check=False)
        if head:
            _git(repo, "read-tree", head, env=env)

        listed = _git(repo, "ls-files", "--others", "--exclude-standard", "-z", check=False)
        tracked = _git(repo, "ls-files", "-z", check=False)
        candidates = [p for p in (listed + "\0" + tracked).split("\0") if p]
        for p in dict.fromkeys(candidates):
            _add_checked(repo, env, p, cfg, oversized)

        for p in _candidate_ignored(repo):
            full = repo / p
            if p.endswith("/"):
                if _is_protected(p.rstrip("/"), cfg.always_protect):
                    for sub in full.rglob("*"):
                        if sub.is_file():
                            _add_checked(repo, env, sub.relative_to(repo).as_posix(), cfg, oversized)
                continue
            if _is_protected(p, cfg.always_protect):
                _add_checked(repo, env, p, cfg, oversized)

        tree = _git(repo, "write-tree", env=env)
        files = len(_git(repo, "ls-tree", "-r", "--name-only", tree).splitlines())

    parent = head or None
    args = ["commit-tree", tree, "-m", f"safety: {operation} em {stamp}"]
    if parent:
        args += ["-p", parent]
    commit = _git(repo, *args)
    _git(repo, "update-ref", ref, commit)

    info = SnapshotInfo(id=snap_id, ref=ref, commit=commit, operation=operation,
                        oversized=oversized, files=files)
    _write_manifest(repo, info)
    return info


def _add_checked(repo: Path, env: dict, rel: str, cfg: sc.SafetyConfig, oversized: list) -> None:
    full = repo / rel
    if not full.is_file():
        return
    size = full.stat().st_size
    if size > cfg.max_mb * MB:
        oversized.append((rel, size / MB))
        return
    _git(repo, "add", "-f", "--", rel, env=env)


def _write_manifest(repo: Path, info: SnapshotInfo) -> None:
    d = repo / MANIFEST_DIR
    d.mkdir(parents=True, exist_ok=True)
    data = {
        "id": info.id, "ref": info.ref, "commit": info.commit,
        "operation": info.operation, "files": info.files,
        "oversized": info.oversized,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    (d / f"{info.id}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def list_refs(repo: Path) -> List[str]:
    out = _git(repo, "for-each-ref", "--format=%(refname)", REF_PREFIX, check=False)
    return [r for r in out.splitlines() if r]


def list_snapshots(repo: Path) -> List[str]:
    return [r.removeprefix(REF_PREFIX) for r in list_refs(repo)]


def restore(repo: Path, snap_id: str, paths: Optional[List[str]] = None) -> None:
    ref = REF_PREFIX + snap_id
    if not paths:
        raise ValueError("restore exige lista de caminhos (restauração total é feita manualmente).")
    for p in paths:
        _git(repo, "checkout", ref, "--", p)


def prune(repo: Path, days: int = 30) -> int:
    limite = datetime.now() - timedelta(days=days)
    removidos = 0
    for ref in list_refs(repo):
        date_str = _git(repo, "log", "-1", "--format=%cI", ref)
        if datetime.fromisoformat(date_str).replace(tzinfo=None) < limite:
            _git(repo, "update-ref", "-d", ref)
            removidos += 1
    return removidos
