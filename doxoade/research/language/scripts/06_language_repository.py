# -*- coding: utf-8 -*-
# research/language/scripts/06_language_repository.py
"""
Camada de alto nível do pipeline de linguagem (fase 2.3).
Expõe os SQLites (eng-por, por-eng, lexical_graph) via API Python.
Importável pelo consult_systems ou qualquer consumidor.

API:
  translate(word, src_lang="en", dst_lang="pt") -> list[dict]
  direct_edges(word, src_lang="en") -> list[dict]
  synonyms(word, lang="en") -> list[dict]
  search_in_graph(query, limit=20) -> list[dict]
  stats() -> dict

Modos CLI:
  --selftest          valida os SQLites (integridade + contagens)
  --demo-consult      chama consult search + traduz resultados
"""
import json
import sqlite3
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"

EN_DB = BUILD / "freedict_eng_por.sqlite"
PT_DB = BUILD / "freedict_por_eng.sqlite"
GRAPH_DB = BUILD / "lexical_graph.sqlite"

MIN_LOG_LINES = 5


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def _db_path(lang_pair: str) -> Path:
    if lang_pair == "en-pt":
        return EN_DB
    if lang_pair == "pt-en":
        return PT_DB
    raise ValueError(f"lang_pair inválido: {lang_pair} (use 'en-pt' ou 'pt-en')")


def _connect(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite ausente: {path}")
    return sqlite3.connect(str(path))


def _norm(s: str) -> str:
    """Normaliza uma palavra de entrada: strip + colapso de espaços + casefold."""
    return " ".join(s.strip().split()).casefold()


def translate(word: str, src_lang: str = "en", dst_lang: str = "pt") -> list[dict]:
    """
    Traduções de uma palavra via freedict_{src}_{dst}.sqlite.
    Retorna lista de dicts: {text, norm, pos, pron, sense_index}.
    """
    lp = f"{src_lang}-{dst_lang}"
    db = _db_path(lp)
    w = _norm(word)
    conn = _connect(db)
    try:
        rows = conn.execute(
            "SELECT l.id, l.lemma_raw, l.lemma_norm, l.pos_norm, l.pron, "
            "       s.sense_index, s.sense_n, t.form, t.norm "
            "FROM lemmas l "
            "JOIN senses s ON s.lemma_id = l.id "
            "JOIN translations t ON t.sense_id = s.id "
            "WHERE l.lemma_norm = ? "
            "ORDER BY l.id, s.id, t.id", (w,)
        ).fetchall()
        out = []
        for r in rows:
            out.append({
                "lemma_raw": r[1],
                "lemma_norm": r[2],
                "pos": r[3],
                "pron": r[4],
                "sense_index": r[5],
                "sense_n": r[6],
                "text": r[7],
                "norm": r[8],
            })
        return out
    finally:
        conn.close()


def direct_edges(word: str, src_lang: str = "en") -> list[dict]:
    """
    Vizinhos diretos no grafo léxico (arestas type='direct').
    Só funciona no grafo (que é bilíngue).
    """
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
                 "meta": json.loads(r[6]) if r[6] else None}
                for r in rows]
    finally:
        conn.close()


def synonyms(word: str, lang: str = "en") -> list[dict]:
    """
    Sinônimos de uma palavra no grafo (arestas type='synonym').
    """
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
    """
    Busca por prefixo/substring em lemma_norm dos nós do grafo.
    """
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
    """Estatísticas dos três SQLites."""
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


def _selftest() -> int:
    safe_print("[SELFTEST] Validando SQLites e API...")
    fails = []
    for name, path in [("en-pt", EN_DB), ("pt-en", PT_DB), ("graph", GRAPH_DB)]:
        if not path.exists():
            fails.append(f"SQLite ausente: {path}")
            continue
        conn = _connect(path)
        try:
            r = conn.execute("PRAGMA integrity_check").fetchone()
            if r[0] != "ok":
                fails.append(f"{name}: integrity_check={r[0]}")
        finally:
            conn.close()
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    st = stats()
    safe_print(f"[SELFTEST OK] stats: {st}")
    # teste de API básico
    try:
        r = translate("house", "en", "pt")
        safe_print(f"  translate('house') = {len(r)} traduções")
        if not r:
            fails.append("translate('house') vazio")
        r = direct_edges("house", "en")
        safe_print(f"  direct_edges('house') = {len(r)} arestas")
        r = synonyms("house", "en")
        safe_print(f"  synonyms('house') = {len(r)} arestas")
        r = search_in_graph("hou")
        safe_print(f"  search_in_graph('hou') = {len(r)} resultados")
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] erro na API: {type(e).__name__}: {e}")
        return 2
    if fails:
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    return 0


def _demo_consult(query: str = "asyncio") -> int:
    """Chama `doxoade consult search` e traduz palavras-chave dos resultados."""
    safe_print(f"[DEMO] consult search '{query}' + tradução")
    try:
        r = subprocess.run(
            ["doxoade", "consult", "search", query, "--md"],
            capture_output=True, text=True, timeout=60,
        )
    except FileNotFoundError:
        safe_print("[ER] 'doxoade' não encontrado no PATH")
        return 1
    except Exception as e:
        safe_print(f"[ER] subprocess: {type(e).__name__}: {e}")
        return 1
    if r.returncode != 0:
        safe_print(f"[ER] consult search exit={r.returncode}")
        safe_print(r.stderr[:500])
        return 1
    out = r.stdout
    safe_print(f"[DEMO] {len(out)} bytes de saída do consult")
    # extrai palavras do título/snippet (heurística simples: palavras longas)
    import re
    words = sorted(set(re.findall(r"[A-Za-z][a-z]{3,}", out)))
    safe_print(f"[DEMO] {len(words)} palavras candidatas; traduzindo até 10")
    for w in words[:10]:
        tr = translate(w, "en", "pt")
        if tr:
            safe_print(f"  {w} -> {tr[0]['text']} ({len(tr)} trad.)")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return _selftest()
    if "--demo-consult" in sys.argv:
        q = sys.argv[sys.argv.index("--demo-consult") + 1] if \
            len(sys.argv) > sys.argv.index("--demo-consult") + 1 else "asyncio"
        return _demo_consult(q)
    safe_print("Uso: 06_language_repository.py --selftest | --demo-consult [query]")
    return 1


if __name__ == "__main__":
    sys.exit(main())