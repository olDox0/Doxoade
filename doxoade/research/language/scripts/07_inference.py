# -*- coding: utf-8 -*-
# research/language/scripts/07_inference.py
"""
Capítulo 7 (fase 2.4) — Inferência sobre o grafo léxico.
Expõe inferência via sinônimos e campo semântico.

API:
  synonyms_strong(word, lang="en", min_weight=2) -> list[dict]
  translate_with_inference(word, src_lang, dst_lang) -> dict
  semantic_field(word, src_lang, dst_lang) -> dict
  stats() -> dict

Modos CLI:
  --selftest
"""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
GRAPH_DB = BUILD / "lexical_graph.sqlite"
EN_DB = BUILD / "freedict_eng_por.sqlite"
PT_DB = BUILD / "freedict_por_eng.sqlite"

DEFAULT_MIN_WEIGHT = 2


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def _norm(s: str) -> str:
    return " ".join(s.strip().split()).casefold()


def _connect(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite ausente: {path}")
    return sqlite3.connect(str(path))


def _node_id(conn, word: str, lang: str) -> int | None:
    r = conn.execute(
        "SELECT id FROM nodes WHERE lemma_norm = ? AND lang = ?",
        (_norm(word), lang)
    ).fetchone()
    return r[0] if r else None


def synonyms_strong(word: str, lang: str = "en",
                    min_weight: int = DEFAULT_MIN_WEIGHT) -> list[dict]:
    """
    Sinônimos com weight >= min_weight (número de traduções compartilhadas).
    Ordena por weight desc, lemma_norm.
    """
    conn = _connect(GRAPH_DB)
    try:
        nid = _node_id(conn, word, lang)
        if nid is None:
            return []
        rows = conn.execute(
            "SELECT n2.lemma_norm, n2.lemma_raw, e.weight, e.meta_json "
            "FROM edges e JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'synonym' AND e.weight >= ? "
            "ORDER BY e.weight DESC, n2.lemma_norm",
            (nid, min_weight)
        ).fetchall()
        out = []
        for r in rows:
            vias = json.loads(r[3]).get("vias", []) if r[3] else []
            out.append({"lemma_norm": r[0], "lemma_raw": r[1],
                        "weight": r[2], "vias": vias})
        return out
    finally:
        conn.close()


def translate_with_inference(word: str, src_lang: str = "en",
                              dst_lang: str = "pt") -> dict:
    """
    Tradução com inferência via sinônimo (só OOV).
    - Se a palavra TEM tradução direta: retorna {"source": "direct", "translations": [...]}.
    - Se NÃO tem: procura sinônimos que tenham tradução direta; retorna
      {"source": "via_synonym", "translations": [...], "via": [synonyms]}.
    - Se nada: {"source": "miss", "translations": []}.
    """
    w = _norm(word)
    # 1) tradução direta? (via grafos direct)
    conn_g = _connect(GRAPH_DB)
    try:
        nid = _node_id(conn_g, w, src_lang)
        if nid is None:
            return {"word": word, "source": "miss",
                    "translations": [], "via": []}
        direct = conn_g.execute(
            "SELECT n2.lemma_norm, e.weight FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'direct' "
            "ORDER BY e.weight DESC", (nid,)
        ).fetchall()
        if direct:
            return {"word": word, "source": "direct",
                    "translations": [{"text": r[0], "via": None}
                                     for r in direct],
                    "via": []}
        # 2) OOV — procurar sinônimos com direct
        syns = conn_g.execute(
            "SELECT n2.id, n2.lemma_norm, e.weight FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'synonym' "
            "ORDER BY e.weight DESC", (nid,)
        ).fetchall()
        out_trans = []
        vias = []
        seen = set()
        for syn_id, syn_norm, syn_w in syns:
            d = conn_g.execute(
                "SELECT n3.lemma_norm FROM edges e2 "
                "JOIN nodes n3 ON n3.id = e2.dst_id "
                "WHERE e2.src_id = ? AND e2.type = 'direct'", (syn_id,)
            ).fetchall()
            for (t,) in d:
                key = (t, syn_norm)
                if key in seen:
                    continue
                seen.add(key)
                out_trans.append({"text": t, "via": syn_norm})
            if d:
                vias.append(syn_norm)
        return {"word": word, "source": "via_synonym",
                "translations": out_trans, "via": vias}
    finally:
        conn_g.close()


def semantic_field(word: str, src_lang: str = "en",
                   dst_lang: str = "pt") -> dict:
    """
    Campo semântico: traduções diretas PT + palavras EN que voltam via PT
    (triângulos EN→PT→EN).
    """
    w = _norm(word)
    conn = _connect(GRAPH_DB)
    try:
        nid = _node_id(conn, w, src_lang)
        if nid is None:
            return {"word": word, "field_pt": [], "back_en": []}
        # PT diretos
        pts = conn.execute(
            "SELECT n2.lemma_norm FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'direct'", (nid,)
        ).fetchall()
        field_pt = [r[0] for r in pts]
        # EN de volta via PT
        back = set()
        for pt in field_pt:
            rows = conn.execute(
                "SELECT n3.lemma_norm FROM edges e2 "
                "JOIN nodes n2 ON n2.id = e2.src_id "
                "JOIN nodes n3 ON n3.id = e2.dst_id "
                "WHERE n2.lemma_norm = ? AND n2.lang = ? AND e2.type = 'direct'",
                (pt, dst_lang)
            ).fetchall()
            for r in rows:
                back.add(r[0])
        return {"word": word, "field_pt": field_pt,
                "back_en": sorted(back)}
    finally:
        conn.close()


def stats() -> dict:
    if not GRAPH_DB.exists():
        return {"exists": False}
    conn = _connect(GRAPH_DB)
    try:
        nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        strong = conn.execute(
            "SELECT COUNT(*) FROM edges WHERE type='synonym' AND weight >= ?",
            (DEFAULT_MIN_WEIGHT,)).fetchone()[0]
        return {"exists": True, "nodes": nodes, "edges": edges,
                "strong_synonyms": strong,
                "default_min_weight": DEFAULT_MIN_WEIGHT}
    finally:
        conn.close()


def _selftest() -> int:
    safe_print("[SELFTEST] Validando 07_inference...")
    if not GRAPH_DB.exists():
        safe_print(f"[SELFTEST FAIL] grafo ausente: {GRAPH_DB}")
        return 2
    fails = []
    try:
        s = synonyms_strong("house", "en", 1)
        safe_print(f"  synonyms_strong('house', min=1) = {len(s)}")
        if not s:
            fails.append("house sem sinônimos (min=1)")
        t = translate_with_inference("house", "en", "pt")
        safe_print(f"  translate_with_inference('house') source={t['source']} "
                   f"trans={len(t['translations'])}")
        if t["source"] != "direct":
            fails.append("house deveria ser direct")
        f = semantic_field("house", "en", "pt")
        safe_print(f"  semantic_field('house') field_pt={f['field_pt']} "
                   f"back_en={f['back_en']}")
        if not f["field_pt"]:
            fails.append("house sem field_pt")
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] {type(e).__name__}: {e}")
        return 2
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for x in fails:
            safe_print(f"  - {x}")
        return 2
    safe_print("[SELFTEST OK]")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return _selftest()
    safe_print("Uso: 07_inference.py --selftest")
    return 1


if __name__ == "__main__":
    sys.exit(main())