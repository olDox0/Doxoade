# doxoade/tools/git/safety_plan.py
# -*- coding: utf-8 -*-
"""Planeja operações git destrutivas sem executá-las."""
from __future__ import annotations

import shlex
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

from doxoade.tools.git import safety_config as sc

MB = 1024 * 1024


@dataclass
class DestructivePlan:
    operation: Optional[str]           # None = não destrutivo
    affected: List[str] = field(default_factory=list)
    oversized: List[Tuple[str, float]] = field(default_factory=list)
    staged_deletes: List[str] = field(default_factory=list)
    needs_snapshot: bool = False


def classify(args: List[str]) -> Optional[str]:
    """Identifica a operação destrutiva a partir dos argumentos do git."""
    if not args:
        return None
    sub = args[0]
    rest = args[1:]
    if sub == "reset" and "--hard" in rest:
        return "reset-hard"
    if sub == "clean" and any(a.startswith("-") and "f" in a for a in rest):
        return "clean-force"
    if sub == "checkout" and "--" in rest:
        return "checkout-path"
    return None


def _git(repo: Path, *args: str) -> str:
    res = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    return res.stdout


def _lines(text: str) -> List[str]:
    return [l for l in text.splitlines() if l.strip()]


def plan(repo: Path, args: List[str]) -> DestructivePlan:
    repo = Path(repo)
    op = classify(args)
    if op is None:
        return DestructivePlan(operation=None)

    cfg, _ = sc.load_or_create(repo)
    affected: List[str] = []
    if op == "reset-hard":
        affected = _lines(_git(repo, "diff", "--name-only", "HEAD"))
    elif op == "checkout-path":
        idx = args.index("--")
        paths = args[idx + 1:]
        affected = [p for p in _lines(_git(repo, "diff", "--name-only", "HEAD", "--", *paths))]
    elif op == "clean-force":
        affected = _lines(_git(repo, "ls-files", "--others", "--exclude-standard"))

    staged = _lines(_git(repo, "diff", "--cached", "--diff-filter=D", "--name-only"))

    oversized: List[Tuple[str, float]] = []
    kept: List[str] = []
    for rel in affected:
        full = repo / rel
        if full.is_file():
            size = full.stat().st_size
            if size > cfg.max_mb * MB:
                oversized.append((rel, size / MB))
                continue
        kept.append(rel)

    return DestructivePlan(
        operation=op,
        affected=kept,
        oversized=oversized,
        staged_deletes=staged,
        needs_snapshot=True,
    )
