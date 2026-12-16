# -*- coding: utf-8 -*-
# doxoade/commands/language_sys/translator.py
"""
Motor de tradução léxica de frases (EN→PT).
Tokeniza a frase, traduz cada token via repository, reconstrói.
Sem gramática (tradução palavra-a-palavra) — nota explícita.
"""
import re
import json
from pathlib import Path

from .repository import translate

_LR_MODEL = None
_LR_MODEL_PATH = (Path(__file__).resolve().parents[3] / "research" / "language"
                  / "build" / "disambig_lr_model.json")
# regex de tokenização: palavras (inclui apóstrofo interno), pontuação
_TOKEN_RE = re.compile(r"[A-Za-zÀ-ÿ]+(?:'[A-Za-zÀ-ÿ]+)?|[^\sA-Za-zÀ-ÿ]+")


def tokenize(text: str) -> list[str]:
    """Retorna lista de tokens (palavras, pontuação, espaços não)."""
    return _TOKEN_RE.findall(text)


def is_word(token: str) -> bool:
    return bool(re.match(r"^[A-Za-zÀ-ÿ]", token))


def translate_token(token: str, src_lang: str, dst_lang: str) -> dict:
    """Traduz um token (palavra) ou devolve miss."""
    if not is_word(token):
        return {"token": token, "translation": token, "source": "punct"}
    base = token.lower()
    tr = translate(base, src_lang, dst_lang)
    if tr:
        return {"token": token, "translation": tr[0]["text"],
                "source": "direct", "alternatives": [t["text"] for t in tr[1:3]]}
    # OOV: via sinônimo
    from .repository import synonyms
    syns = synonyms(base, src_lang)
    for s in syns:
        tr2 = translate(s["lemma_norm"], src_lang, dst_lang)
        if tr2:
            return {"token": token, "translation": tr2[0]["text"],
                    "source": "via_synonym",
                    "via": s["lemma_norm"]}
    return {"token": token, "translation": token, "source": "miss"}


def translate_sentence(text: str, src_lang: str = "en",
                       dst_lang: str = "pt") -> dict:
    """
    Traduz uma frase palavra-a-palavra.
    Retorna {"translated": str, "tokens": [...], "note": "..."}.
    """
    tokens = tokenize(text)
    results = []
    out_parts = []
    for tok in tokens:
        r = translate_token(tok, src_lang, dst_lang)
        results.append(r)
        out_parts.append(r["translation"])
    translated = "".join(out_parts)
    # colapsa espaços duplicados e limpa antes de pontuação
    translated = re.sub(r"\s+", " ", translated).strip()
    translated = re.sub(r"\s+([,.!?;:])", r"\1", translated)
    return {
        "translated": translated,
        "tokens": results,
        "note": "tradução léxica (palavra-a-palavra); sem gramática",
    }

def _load_lr_model():
    global _LR_MODEL
    if _LR_MODEL is not None:
        return _LR_MODEL
    if not _LR_MODEL_PATH.exists():
        return None
    try:
        data = json.loads(_LR_MODEL_PATH.read_text(encoding="utf-8"))
        _LR_MODEL = {
            "weights": np.array(data["weights"]),
            "bias": float(data["bias"]),
            "vocab": {tuple(k) for k in data["vocab"]},
            "n_features": data["n_features"],
        }
        return _LR_MODEL
    except Exception:
        return None


def _lr_predict(word, prev, next):
    """Retorna (label, prob) ou None se LR não cobre."""
    model = _load_lr_model()
    if model is None:
        return None
    key = (word, prev, next)
    if key not in model["vocab"]:
        return None
    idx = list(model["vocab"]).index(key) if key in model["vocab"] else -1
    # features one-hot
    x = np.zeros(model["n_features"] + 1)
    # o vocab do modelo é lista de (word, prev, next); precisamos do índice
    # (aqui, simplificação: o vocab salvo é lista; para lookup, melhor dict)
    # TODO: o modelo salvo tem vocab como lista; vamos salvar como dict no 10
    z = np.dot(x, model["weights"]) + model["bias"]
    prob = 1.0 / (1.0 + np.exp(-z))
    return (1 if prob >= 0.6 else 0), prob
