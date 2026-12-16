# -*- coding: utf-8 -*-
# research/language/scripts/_probe_pos_disambig.py
"""
Sonda descartável — verifica se POS discrimina traduções no dicionário.
Perguntas:
  1. Cobertura de POS nos lemas EN.
  2. Palavras ambíguas (vários POS e várias traduções): POS separa?
  3. Contexto heurístico: dado (prev_word, word), o POS de prev pode inferir?
Uso: python scripts/_probe_pos_disambig.py
"""
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EN_DB = ROOT / "build" / "freedict_eng_por.sqlite"


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def main() -> int:
    if not EN_DB.exists():
        safe_print(f"[ER] ausente: {EN_DB}")
        return 1
    conn = sqlite3.connect(str(EN_DB))
    try:
        # 1) cobertura
        total = conn.execute("SELECT COUNT(*) FROM lemmas").fetchone()[0]
        with_pos = conn.execute(
            "SELECT COUNT(*) FROM lemmas WHERE pos_norm IS NOT NULL").fetchone()[0]
        safe_print(f"=== 1) Cobertura POS ===")
        safe_print(f"lemas EN: {total}, com pos: {with_pos} "
                   f"({with_pos/total*100:.1f}%)")

        # 2) palavras ambíguas: por lemma_norm, contar pos distintos e traduções
        safe_print(f"\n=== 2) Palavras ambíguas (vários POS) ===")
        rows = conn.execute(
            "SELECT lemma_norm, COUNT(DISTINCT pos_norm) as n_pos, "
            "       COUNT(DISTINCT t.norm) as n_trans "
            "FROM lemmas l "
            "LEFT JOIN senses s ON s.lemma_id = l.id "
            "LEFT JOIN translations t ON t.sense_id = s.id "
            "WHERE l.pos_norm IS NOT NULL "
            "GROUP BY lemma_norm HAVING n_pos > 1 "
            "ORDER BY n_trans DESC LIMIT 20"
        ).fetchall()
        safe_print(f"lemas com >1 POS: {len(rows)} (top 20 por traduções)")
        for r in rows:
            safe_print(f"  {r[0]}: {r[1]} POS, {r[2]} traduções")

        # 2b) detalhe de algumas palavras
        safe_print(f"\n=== 2b) Detalhe POS×tradução (amostras) ===")
        for w in ["walk", "house", "light", "book", "run", "water", "love"]:
            r = conn.execute(
                "SELECT l.pos_norm, s.id, s.sense_n, t.form "
                "FROM lemmas l JOIN senses s ON s.lemma_id = l.id "
                "JOIN translations t ON t.sense_id = s.id "
                "WHERE l.lemma_norm = ? ORDER BY s.id, t.id", (w,)
            ).fetchall()
            if not r:
                safe_print(f"  {w}: (miss)")
                continue
            by_pos = defaultdict(list)
            for pos, sid, sn, form in r:
                by_pos[pos or "<no_pos>"].append(form)
            safe_print(f"  {w}:")
            for pos, forms in by_pos.items():
                safe_print(f"    pos={pos!r}: {forms[:6]}")

        # 3) cobertura de POS em tokens de frase real
        safe_print(f"\n=== 3) Cobertura POS em tokens de frase ===")
        for phrase in ["joe walk to your mother house",
                       "the book is on the table",
                       "i love to run in the park"]:
            tokens = phrase.split()
            covered = 0
            for t in tokens:
                r = conn.execute(
                    "SELECT pos_norm FROM lemmas WHERE lemma_norm = ?",
                    (t.lower(),)).fetchall()
                if r and any(x[0] for x in r):
                    covered += 1
            safe_print(f"  '{phrase}': {covered}/{len(tokens)} tokens com pos")

        # 4) bigrams: para cada (palavra_anterior, palavra), ver se prev_pos
        #    correlaciona com cur_pos.
        safe_print(f"\n=== 4) Co-ocorrência POS prev→cur (top) ===")
        # via texto livre? não há corpus. só pistas: preposições/determinantes
        # comuns. Vou mostrar quais POS existem nos lemas comuns de contexto.
        for w in ["the", "a", "to", "of", "in", "on", "is", "are"]:
            r = conn.execute(
                "SELECT pos_norm FROM lemmas WHERE lemma_norm = ?",
                (w,)).fetchall()
            safe_print(f"  '{w}' -> {r}")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())