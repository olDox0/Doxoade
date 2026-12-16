# -*- coding: utf-8 -*-
# doxoade/tools/language_repository.py
"""
Biblioteca de linguagem (produção) — tradução e grafo léxico.
Originada de research/language/scripts/06_language_repository.py.
Acesso aos SQLites em doxoade/research/language/build/.

API:
  translate(word, src_lang="en", dst_lang="pt") -> list[dict]
  direct_edges(word, src_lang="en") -> list[dict]
  synonyms(word, lang="en") -> list[dict]
  search_in_graph(query, limit=20) -> list[dict]
  stats() -> dict
"""
import json
import sqlite3
from pathlib import Path

# resolve o BUILD relativo ao doxoade (tools/ está em doxoade/tools/)
_DOXOADE_ROOT = Path(__file__).resolve().parents[1]        # doxoade/
_RESEARCH = _DOXOADE_ROOT / "research" / "language"
_BUILD = _RESEARCH / "build"

EN_DB = _BUILD / "freedict_eng_por.sqlite"
PT_DB = _BUILD / "freedict_por_eng.sqlite"
GRAPH_DB = _BUILD / "lexical_graph.sqlite"


def _connect(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite ausente: {path}")
    return sqlite3.connect(str(path))


def _norm(s: str) -> str:
    return " ".join(s.strip().split()).casefold()


def translate(word: str, src_lang: str = "en", dst_lang: str = "pt") -> list[dict]:
    lp = f"{src_lang}-{dst_lang}"
    if lp == "en-pt":
        db = EN_DB
    elif lp == "pt-en":
        db = PT_DB
    else:
        raise ValueError(f"lang_pair inválido: {lp}")
    w = _norm(word)
    conn = _connect(db)
    try:
        rows = conn.execute(
            "SELECT l.lemma_raw, l.lemma_norm, l.pos_norm, l.pron, "
            "       s.sense_index, s.sense_n, t.form, t.norm "
            "FROM lemmas l "
            "JOIN senses s ON s.lemma_id = l.id "
            "JOIN translations t ON t.sense_id = s.id "
            "WHERE l.lemma_norm = ? ORDER BY l.id, s.id, t.id", (w,)
        ).fetchall()
        return [{"lemma_raw": r[0], "lemma_norm": r[1], "pos": r[2],
                 "pron": r[3], "sense_index": r[4], "sense_n": r[5],
                 "text": r[6], "norm": r[7]} for r in rows]
    finally:
        conn.close()


def direct_edges(word: str, src_lang: str = "en") -> list[dict]:
    w = _norm(word)
    conn = _connect(GRAPH_DB)
    try:
        rows = conn.execute(
            "SELECT n2.id, n2.lemma_norm, n2.lang, n2.lemma_raw, e.weight, "
            "       e.confidence, e.meta_json "
            "FROM nodes n1 "
            "JOIN edges e ON e.src_id = n1.id "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE n1.lemma_norm = ? AND n1.lang = ? AND e.type = 'direct' "
            "ORDER BY e.weight DESC", (w, src_lang)
        ).fetchall()
        return [{"id": r[0], "lemma_norm": r[1], "lang": r[2],
                 "lemma_raw": r[3], "weight": r[4], "confidence": r[5],
                 "meta": json.loads(r[6]) if r[6] else None} for r in rows]
    finally:
        conn.close()


def synonyms(word: str, lang: str = "en") -> list[dict]:
    w = _norm(word)
    conn = _connect(GRAPH_DB)
    try:
        rows = conn.execute(
            "SELECT n2.id, n2.lemma_norm, n2.lemma_raw, e.weight, e.meta_json "
            "FROM nodes n1 "
            "JOIN edges e ON e.src_id = n1.id "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE n1.lemma_norm = ? AND n1.lang = ? AND e.type = 'synonym' "
            "ORDER BY e.weight DESC, n2.lemma_norm", (w, lang)
        ).fetchall()
        return [{"id": r[0], "lemma_norm": r[1], "lemma_raw": r[2],
                 "weight": r[3],
                 "vias": json.loads(r[4]).get("vias") if r[4] else None}
                for r in rows]
    finally:
        conn.close()


def search_in_graph(query: str, limit: int = 20) -> list[dict]:
    q = query.strip().lower()
    if not q:
        return []
    conn = _connect(GRAPH_DB)
    try:
        rows = conn.execute(
            "SELECT id, lemma_norm, lang, lemma_raw, pos_norm "
            "FROM nodes WHERE lemma_norm LIKE ? "
            "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
            (q + "%", limit)
        ).fetchall()
        if not rows:
            rows = conn.execute(
                "SELECT id, lemma_norm, lang, lemma_raw, pos_norm "
                "FROM nodes WHERE lemma_norm LIKE ? "
                "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
                ("%" + q + "%", limit)
            ).fetchall()
        return [{"id": r[0], "lemma_norm": r[1], "lang": r[2],
                 "lemma_raw": r[3], "pos": r[4]} for r in rows]
    finally:
        conn.close()


def stats() -> dict:
    out = {}
    for name, path in [("en-pt", EN_DB), ("pt-en", PT_DB), ("graph", GRAPH_DB)]:
        if not path.exists():
            out[name] = {"exists": False}
            continue
        conn = _connect(path)
        try:
            if name == "graph":
                nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
                edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
                by_type = dict(conn.execute(
                    "SELECT type, COUNT(*) FROM edges GROUP BY type").fetchall())
                out[name] = {"exists": True, "nodes": nodes, "edges": edges,
                             "by_type": by_type}
            else:
                lemmas = conn.execute("SELECT COUNT(*) FROM lemmas").fetchone()[0]
                trans = conn.execute(
                    "SELECT COUNT(*) FROM translations").fetchone()[0]
                out[name] = {"exists": True, "lemmas": lemmas,
                             "translations": trans}
        finally:
            conn.close()
    return out