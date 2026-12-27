# -*- coding: utf-8 -*-
# doxoade/commands/language_sys/word_order.py
"""
F3.2 — Ordem de palavras PT.
Em PT, adjetivo vem depois do substantivo (casa bonita).
Em EN, adjetivo vem antes (beautiful house).
Reordena adj+noun EN → noun+adj PT usando POS do dicionário.
"""
ADJ_POS = {"adj", "adjt"}
NOUN_POS = {"s"}


def reorder_translations(results):
    """Retorna lista de strings de tradução, reordenada (adj+noun → noun+adj)."""
    tlist = [r["translation"] for r in results]
    i = 0
    while i < len(results) - 1:
        p1 = (results[i].get("pos") or "").lower()
        p2 = (results[i + 1].get("pos") or "").lower()
        if p1 in ADJ_POS and p2 in NOUN_POS:
            tlist[i], tlist[i + 1] = tlist[i + 1], tlist[i]
            i += 2
        else:
            i += 1
    return tlist
