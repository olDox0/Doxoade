# -*- coding: utf-8 -*-
# doxoade/commands/language_sys/spell_correction.py
"""
F3.4 — Correção ortográfica via Levenshtein.
Dada uma palavra, encontra a mais próxima no dicionário (distância <= max_dist).
"""


def _levenshtein(s1, s2, max_dist=2):
    if abs(len(s1) - len(s2)) > max_dist:
        return max_dist + 1
    if len(s1) < len(s2):
        s1, s2 = s2, s1
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        cur = [i + 1]
        for j, c2 in enumerate(s2):
            ins = prev[j + 1] + 1
            dele = cur[j] + 1
            sub = prev[j] + (0 if c1 == c2 else 1)
            cur.append(min(ins, dele, sub))
        if min(cur) > max_dist:
            return max_dist + 1
        prev = cur
    return prev[-1]


def correct_word(word, dictionary, max_dist=2):
    w = word.lower().strip()
    if not w:
        return None
    if w in dictionary:
        return w
    best = None
    best_dist = max_dist + 1
    wlen = len(w)
    for cand in dictionary:
        if abs(len(cand) - wlen) > max_dist:
            continue
        d = _levenshtein(w, cand, max_dist)
        if d < best_dist:
            best_dist = d
            best = cand
            if d == 1:
                break
    return best if best_dist <= max_dist else None
