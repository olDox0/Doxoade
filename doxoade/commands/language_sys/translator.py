# -*- coding: utf-8 -*-
# doxoade/commands/language_sys/translator.py
"""
Motor de tradução léxica EN→PT.
- Tokeniza, traduz via repository
- LR desambigua (threshold 0.5, decide sempre que tem features)
- F3.2: word order (adj+noun EN → noun+adj PT) via POS do dicionário
- F3.4: spell correction (OOV → nearest no dicionário via Levenshtein)
"""
import json
import re
from pathlib import Path

from .repository import translate
try:
    from .repository import synonyms
except ImportError:
    synonyms = None

try:
    import numpy as np
    _HAS_NUMPY = True
except ImportError:
    _HAS_NUMPY = False

try:
    from .word_order import reorder_translations
    _HAS_WORD_ORDER = True
except ImportError:
    _HAS_WORD_ORDER = False

try:
    from .spell_correction import correct_word
    _HAS_SPELL = True
except ImportError:
    _HAS_SPELL = False

ARTICLES = {"the", "a", "an"}
PREPS = {"in", "on", "at", "of", "for", "with", "by", "from", "to"}
_TOKEN_RE = re.compile(r"[A-Za-zÀ-ÿ]+(?:'[A-Za-zÀ-ÿ]+)?|[^\sA-Za-zÀ-ÿ]+")

_LR_MODEL = None
_LR_MODEL_PATH = (Path(__file__).resolve().parents[2] / "research" / "language"
                  / "build" / "disambig_lr_model.json")
_LR_CONFIDENCE_THRESHOLD = 0.5
_DICT_CACHE = None


def _load_lr_model():
    global _LR_MODEL
    if _LR_MODEL is not None:
        return _LR_MODEL
    if not _LR_MODEL_PATH.exists():
        return None
    try:
        data = json.loads(_LR_MODEL_PATH.read_text(encoding="utf-8"))
        _LR_MODEL = {
            "weights": data["weights"],
            "bias": float(data["bias"]),
            "word_vocab": data["word_vocab"],
            "prev_vocab": data["prev_vocab"],
            "next_vocab": data["next_vocab"],
            "word_first": data["word_first"],
            "n_features": data["n_features"],
        }
        return _LR_MODEL
    except Exception:
        return None


def _lr_predict(word, prev, next_):
    model = _load_lr_model()
    if model is None:
        return None
    n = model["n_features"]
    x = [0.0] * n
    w = word.lower()
    p = prev.lower() if prev else ""
    nx = next_.lower() if next_ else ""
    if w in model["word_vocab"]:
        x[model["word_vocab"][w]] = 1.0
    if p in model["prev_vocab"]:
        x[len(model["word_vocab"]) + model["prev_vocab"][p]] = 1.0
    if nx in model["next_vocab"]:
        x[len(model["word_vocab"]) + len(model["prev_vocab"]) + model["next_vocab"][nx]] = 1.0
    base = len(model["word_vocab"]) + len(model["prev_vocab"]) + len(model["next_vocab"])
    x[base + 0] = 1.0 if p == "to" else 0.0
    x[base + 1] = 1.0 if p in ARTICLES else 0.0
    x[base + 2] = 1.0 if p in PREPS else 0.0
    x[base + 3] = 1.0 if w.endswith("ing") else 0.0
    x[base + 4] = 1.0 if w.endswith("ed") else 0.0
    x[base + 5] = 1.0 if w.endswith("s") else 0.0
    x[base + 6] = 1.0 if nx == "" else 0.0
    if _HAS_NUMPY:
        z = float(np.dot(x, model["weights"]) + model["bias"])
    else:
        z = sum(xi * wi for xi, wi in zip(x, model["weights"])) + model["bias"]
    if z > 500:
        prob = 1.0
    elif z < -500:
        prob = 0.0
    else:
        prob = 1.0 / (1.0 + 2.718281828459045 ** (-z))
    label = 1 if prob >= 0.5 else 0
    return label, prob


def tokenize(text):
    return _TOKEN_RE.findall(text)


def is_word(token):
    return bool(re.match(r"^[A-Za-zÀ-ÿ]", token))


def _load_en_dict():
    import sqlite3
    db_path = (Path(__file__).resolve().parents[2] / "research" / "language"
               / "build" / "freedict_eng_por.sqlite")
    if not db_path.exists():
        return set()
    conn = sqlite3.connect(str(db_path))
    try:
        return set(r[0] for r in conn.execute("SELECT lemma_norm FROM lemmas"))
    finally:
        conn.close()


def _get_dictionary():
    global _DICT_CACHE
    if _DICT_CACHE is not None:
        return _DICT_CACHE
    if not _HAS_SPELL:
        _DICT_CACHE = set()
        return _DICT_CACHE
    try:
        _DICT_CACHE = _load_en_dict()
    except Exception:
        _DICT_CACHE = set()
    return _DICT_CACHE


def translate_token(token, src_lang, dst_lang, prev="", next_=""):
    if not is_word(token):
        return {"token": token, "translation": token, "source": "punct", "pos": None}
    base = token.lower()
    tr = translate(base, src_lang, dst_lang)
    corrected = None
    if not tr and _HAS_SPELL:
        cw = correct_word(base, _get_dictionary(), max_dist=1)
        if cw and cw != base:
            tr = translate(cw, src_lang, dst_lang)
            if tr:
                corrected = cw
                base = cw
    if not tr:
        if synonyms:
            for s in synonyms(base, src_lang):
                tr2 = translate(s["lemma_norm"], src_lang, dst_lang)
                if tr2:
                    pos = tr2[0].get("pos")
                    return {"token": token, "translation": tr2[0]["text"],
                            "source": "via_synonym", "via": s["lemma_norm"], "pos": pos}
        return {"token": token, "translation": token, "source": "miss", "pos": None}
    pos = tr[0].get("pos")
    lr = None
    if len(tr) >= 2:
        lr = _lr_predict(base, prev, next_)
    if lr is not None:
        label, prob = lr
        chosen = tr[1]["text"] if label == 1 else tr[0]["text"]
        src = f"lr(label={label},p={prob:.2f})"
        if corrected:
            src = f"spell({corrected})+lr"
        return {"token": token, "translation": chosen, "source": src, "pos": pos}
    src = f"spell({corrected})" if corrected else "direct"
    return {"token": token, "translation": tr[0]["text"], "source": src,
            "alternatives": [t["text"] for t in tr[1:3]], "pos": pos}


def translate_sentence(text, src_lang="en", dst_lang="pt"):
    tokens = tokenize(text)
    results = []
    for i, tok in enumerate(tokens):
        prev = tokens[i - 1] if i > 0 else ""
        nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
        results.append(translate_token(tok, src_lang, dst_lang, prev, nxt))
    # F3.2: reorder translations (adj+noun → noun+adj)
    if _HAS_WORD_ORDER:
        tlist = reorder_translations(results)
    else:
        tlist = [r["translation"] for r in results]
    # FIX: usar " ".join (antes era "".join — saída sem espaços)
    translated = " ".join(tlist)
    translated = re.sub(r"\s+", " ", translated).strip()
    translated = re.sub(r"\s+([,.!?;:])", r"\1", translated)
    return {
        "translated": translated,
        "tokens": results,
        "note": "tradução léxica + LR(0.5) + word_order + spell_correction",
    }
