# -*- coding: utf-8 -*-
# research/language/scripts/_probe_lr_generalization.py
"""
Sonda: por que o LR não generaliza?
Compara distribuição de contextos (word, prev, next) entre treino e teste.
- Se a maioria dos contextos do teste é NOVA (não vista no treino) → esparsidade.
- Se os contextos do teste SÃO vistos no treino mas o LR erra → sinal fraco.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "data" / "tatoeba_en_pt" / "disambig_pairs.jsonl"

sys.path.insert(0, str(ROOT / "scripts"))
from importlib import import_module
repo = import_module("06_language_repository")


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def main() -> int:
    if not PAIRS.exists():
        safe_print(f"[ER] pairs ausente: {PAIRS}")
        return 1
    pairs = [json.loads(l) for l in PAIRS.read_text(encoding="utf-8").splitlines() if l.strip()]
    safe_print(f"[INFO] {len(pairs)} pares")
    # amostra como no LR
    random.seed(42)
    ambig = []
    word_first = {}
    for p in pairs:
        w = p["word"]
        if w not in word_first:
            tr = repo.translate(w, "en", "pt")
            if tr and len({t["text"].lower() for t in tr}) > 1:
                word_first[w] = tr[0]["text"].lower()
            else:
                word_first[w] = None
        if word_first[w] is not None:
            ambig.append(p)
    random.shuffle(ambig)
    pos, neg = [], []
    for p in ambig:
        label = 0 if p["translation"] == word_first[p["word"]] else 1
        (pos if label == 1 else neg).append((p, label))
        if len(pos) >= 10000 and len(neg) >= 10000:
            break
    sample = pos[:10000] + neg[:10000]
    random.shuffle(sample)
    split = int(len(sample) * 0.8)
    train, test = sample[:split], sample[split:]
    train_ctx = Counter((p["word"], p["prev"], p["next"]) for p, _ in train)
    test_ctx = Counter((p["word"], p["prev"], p["next"]) for p, _ in test)
    total_test = len(test)
    seen = sum(1 for ctx, c in test_ctx.items() if ctx in train_ctx for _ in range(c))
    unseen = total_test - seen
    safe_print(f"\n=== 1) Contextos (word, prev, next) ===")
    safe_print(f"  treino: {len(train)} pares, {len(train_ctx)} contextos únicos")
    safe_print(f"  teste: {len(test)} pares, {len(test_ctx)} contextos únicos")
    safe_print(f"  contextos do teste VISTOS no treino: {seen}/{total_test} "
               f"({seen/total_test*100:.1f}%)")
    safe_print(f"  contextos do teste NOVOS: {unseen}/{total_test} "
               f"({unseen/total_test*100:.1f}%)")
    # só word (sem prev/next)
    train_word = Counter(p["word"] for p, _ in train)
    seen_w = sum(1 for p, _ in test if p["word"] in train_word)
    safe_print(f"\n=== 2) Só word ===")
    safe_print(f"  palavras do teste VISTAS no treino: {seen_w}/{total_test} "
               f"({seen_w/total_test*100:.1f}%)")
    # distribuição de frequência dos contextos
    freq = Counter(train_ctx.values())
    safe_print(f"\n=== 3) Frequência dos contextos no treino ===")
    for k in sorted(freq)[:10]:
        safe_print(f"  {k}x: {freq[k]} contextos")
    return 0


if __name__ == "__main__":
    sys.exit(main())