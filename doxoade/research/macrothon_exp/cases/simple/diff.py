# doxoade/research/macrothon_exp/cases/simple/diff.py

"""Caso sintético baseado no padrão observado no impact-analysis."""
from __future__ import annotations
from typing import Any

from .check_systems.legacy import _run_legacy_audit
from .check_systems.standard import _run_standard_diff


def diff(
    path: Any,
    revision_hash: Any,
    show_legacy: Any,
    limit: Any,
    show_legacy_code: Any,
    search_moved: Any,
) -> Any:
    """Entrada principal do diff."""
    if show_legacy:
        _run_legacy_audit(
            rel_path=path,
            limit=limit,
            show_code=show_legacy_code,
            search_moved=search_moved,
        )
    else:
        _run_standard_diff(rel_path=path, revision=revision_hash)
    return None


def _run_standard_diff(rel_path: str, revision: str) -> None:
    """Diff padrão (folha)."""
    pass


def _run_legacy_audit(
    rel_path: str,
    limit: int,
    show_code: bool,
    search_moved: bool,
) -> None:
    """Diff legado (folha)."""
    pass
