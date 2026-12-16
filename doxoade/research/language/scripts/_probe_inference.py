# -*- coding: utf-8 -*-
# research/language/scripts/_probe_inference.py
"""
Sonda descartável — explora o que o grafo léxico permite inferir.
Queries:
  1. Sinônimos fortes (weight > 1): pares EN que compartilham ≥2 traduções PT.
  2. Tradução indireta: palavras EN que não têm tradução direta, mas chegam
     via sinônimo a uma que tem.
  3. Distribuição de weight dos synonym (quantos têm weight=1, 2, 3, ...).
  4. Clusters: normas PT com mais parceiros EN (top 10).
  5. Caminho de 2: EN → PT → EN (para ver se há "triângulos" house-casa-home).

Uso: python scripts/_probe_inference.py
"""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "build" / "lexical_graph.sqlite"
EN_DB = ROOT / "build" / "freedict_eng_por.sqlite"


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def q1_strong_synonyms(conn, limit=20):
    safe_print("\n=== Q1: Sinônimos fortes (weight > 1) ===")
    rows = conn.execute(
        "SELECT n1.lemma_norm, n2.lemma_norm, e.weight, e.meta_json "
        "FROM edges e "
        "JOIN nodes n1 ON n1.id = e.src_id "
        "JOIN nodes n2 ON n2.id = e.dst_id "
        "WHERE e.type = 'synonym' AND e.weight > 1 "
        "ORDER BY e.weight DESC, n1.lemma_norm, n2.lemma_norm "
        "LIMIT ?", (limit,)
    ).fetchall()
    safe_print(f"total com weight>1 (limit {limit}): {len(rows)}")
    for r in rows:
        vias = json.loads(r[3]).get("vias", []) if r[3] else []
        safe_print(f"  {r[0]} <-> {r[1]}  weight={r[2]:.0f}  vias={vias}")


def q2_indirect_translation(conn, en_conn, limit=20):
    safe_print("\n=== Q2: Tradução indireta (EN sem tradução direta, via sinônimo) ===")
    # EN lemmas sem direct edge
    rows = conn.execute(
        "SELECT n.id, n.lemma_norm "
        "FROM nodes n "
        "WHERE n.lang = 'en' "
        "AND NOT EXISTS (SELECT 1 FROM edges e WHERE e.src_id = n.id AND e.type='direct') "
        "AND EXISTS (SELECT 1 FROM edges e WHERE e.src_id = n.id AND e.type='synonym') "
        "ORDER BY n.lemma_norm LIMIT ?", (limit,)
    ).fetchall()
    safe_print(f"EN sem direct mas com synonym (limit {limit}): {len(rows)}")
    for r in rows[:limit]:
        node_id, norm = r
        # pega um sinônimo que tenha direct
        syn_rows = conn.execute(
            "SELECT n2.lemma_norm, n2.id FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type='synonym' "
            "AND EXISTS (SELECT 1 FROM edges e2 WHERE e2.src_id = n2.id AND e2.type='direct') "
            "ORDER BY e.weight DESC LIMIT 3", (node_id,)
        ).fetchall()
        if not syn_rows:
            continue
        # pega traduções do primeiro sinônimo via direct
        syn_norm, syn_id = syn_rows[0][0], syn_rows[0][1]
        trans = conn.execute(
            "SELECT n3.lemma_norm FROM edges e3 "
            "JOIN nodes n3 ON n3.id = e3.dst_id "
            "WHERE e3.src_id = ? AND e3.type='direct' LIMIT 3", (syn_id,)
        ).fetchall()
        trans_list = [t[0] for t in trans]
        safe_print(f"  {norm} -> via {syn_norm} -> {trans_list}")


def q3_weight_dist(conn):
    safe_print("\n=== Q3: Distribuição de weight dos synonym ===")
    rows = conn.execute(
        "SELECT weight, COUNT(*) FROM edges WHERE type='synonym' "
        "GROUP BY weight ORDER BY weight"
    ).fetchall()
    for w, c in rows:
        safe_print(f"  weight={w:.0f}: {c} pares")


def q4_clusters(conn, limit=10):
    safe_print(f"\n=== Q4: Clusters (norm PT com mais parceiros EN), top {limit} ===")
    rows = conn.execute(
        "SELECT n2.lemma_norm, COUNT(*) as c "
        "FROM edges e JOIN nodes n2 ON n2.id = e.src_id "
        "WHERE e.type='synonym' AND n2.lang='en' "
        "GROUP BY n2.lemma_norm ORDER BY c DESC LIMIT ?", (limit,)
    ).fetchall()
    for norm, c in rows:
        safe_print(f"  {norm}: {c} sinônimos")


def q5_triangle(conn, words=("house", "home", "water", "book", "run")):
    safe_print(f"\n=== Q5: Triângulos (EN→PT→EN) para {words} ===")
    for w in words:
        # diretos do EN
        rows = conn.execute(
            "SELECT n2.lemma_norm FROM edges e "
            "JOIN nodes n1 ON n1.id = e.src_id "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE n1.lemma_norm = ? AND n1.lang = 'en' AND e.type='direct'", (w,)
        ).fetchall()
        pt_words = [r[0] for r in rows]
        # de volta pro EN via PT
        back = []
        for pt in pt_words[:5]:
            r2 = conn.execute(
                "SELECT n3.lemma_norm FROM edges e2 "
                "JOIN nodes n2 ON n2.id = e2.src_id "
                "JOIN nodes n3 ON n3.id = e2.dst_id "
                "WHERE n2.lemma_norm = ? AND n2.lang = 'pt' AND e2.type='direct'", (pt,)
            ).fetchall()
            back.extend(x[0] for x in r2)
        back = sorted(set(back))
        safe_print(f"  {w} -> PT {pt_words} -> EN {back}")


def main() -> int:
    if not GRAPH.exists():
        safe_print(f"[ER] grafo ausente: {GRAPH}")
        return 1
    conn = sqlite3.connect(str(GRAPH))
    try:
        q1_strong_synonyms(conn)
        q2_indirect_translation(conn, None)
        q3_weight_dist(conn)
        q4_clusters(conn)
        q5_triangle(conn)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())