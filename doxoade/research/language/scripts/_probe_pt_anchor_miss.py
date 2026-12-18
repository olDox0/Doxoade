# -*- coding: utf-8 -*-
# research/language/scripts/_probe_pt_anchor_miss.py
"""
Sonda descartável — investiga âncoras que deram miss.
Lista variantes próximas no corpus: case-sensitive/insensitive, com/sem acento,
prefixo, e o lemma_raw exato.
Uso: python scripts/_probe_pt_anchor_miss.py <sqlite> <anchor1> [<anchor2> ...]
"""
import sqlite3
import sys
import unicodedata
from pathlib import Path


def strip_accents(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def probe(conn, anchor: str) -> dict:
    out = {"anchor": anchor, "variants": {}}
    # 1) match exato (case-sensitive)
    out["variants"]["exact"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm = ?",
        (anchor,)).fetchall()
    # 2) case-insensitive
    out["variants"]["casefold"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE LOWER(lemma_norm) = LOWER(?)",
        (anchor,)).fetchall()
    # 3) sem acento
    no_accent = strip_accents(anchor)
    if no_accent != anchor:
        out["variants"]["no_accent"] = conn.execute(
            "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm = ?",
            (no_accent,)).fetchall()
    # 4) prefixo
    out["variants"]["prefix"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm LIKE ? LIMIT 10",
        (anchor + "%",)).fetchall()
    # 5) substring
    out["variants"]["substring"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm LIKE ? LIMIT 10",
        ("%" + anchor + "%",)).fetchall()
    return out


def main() -> int:
    if len(sys.argv) < 3:
        print("uso: _probe_pt_anchor_miss.py <sqlite> <anchor1> [<anchor2> ...]")
        return 1
    sqlite_path = Path(sys.argv[1])
    anchors = sys.argv[2:]
    if not sqlite_path.exists():
        print(f"[ER] sqlite ausente: {sqlite_path}")
        return 1
    conn = sqlite3.connect(str(sqlite_path))
    try:
        for a in anchors:
            print(f"\n=== anchor={a!r} ===")
            r = probe(conn, a)
            for name, rows in r["variants"].items():
                if rows:
                    print(f"  {name}: {len(rows)} match(es)")
                    for raw, norm in rows:
                        print(f"    raw={raw!r} norm={norm!r}")
                else:
                    print(f"  {name}: 0")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
