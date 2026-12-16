# -*- coding: utf-8 -*-
# research/language/scripts/_probe_alignment_quality.py
"""
Sonda descartável — mede a qualidade do alinhamento do 09.
Métricas:
  - % de pares onde tradução escolhida == 1ª tradução do dicionário
  - distribuição de frequência das traduções escolhidas
  - % de pares onde a palavra tem >1 tradução (ambígua)
  - amostra de 20 pares para inspeção manual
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
    # 1) % onde tradução == 1ª do dicionário
    same_as_first = 0
    ambiguous = 0
    trans_counter = Counter()
    for p in pairs:
        tr = repo.translate(p["word"], "en", "pt")
        if not tr:
            continue
        first = tr[0]["text"].lower()
        if p["translation"] == first:
            same_as_first += 1
        if len({t["text"].lower() for t in tr}) > 1:
            ambiguous += 1
        trans_counter[p["translation"]] += 1
    total = len(pairs)
    safe_print(f"\n=== 1) Tradução escolhida == 1ª do dicionário ===")
    safe_print(f"  {same_as_first}/{total} = {same_as_first/total*100:.1f}%")
    safe_print(f"  (se ~= baseline 56.8%, o alinhamento só confirma o baseline)")
    safe_print(f"\n=== 2) Pares com palavra ambígua (>1 tradução) ===")
    safe_print(f"  {ambiguous}/{total} = {ambiguous/total*100:.1f}%")
    safe_print(f"\n=== 3) Top 15 traduções mais frequentes ===")
    for t, c in trans_counter.most_common(15):
        safe_print(f"  {t!r}: {c} ({c/total*100:.1f}%)")
    safe_print(f"\n=== 4) Amostra de 20 pares (aleatória) ===")
    random.seed(42)
    sample = random.sample(pairs, min(20, len(pairs)))
    for i, p in enumerate(sample):
        tr = repo.translate(p["word"], "en", "pt")
        cands = [t["text"] for t in tr] if tr else []
        safe_print(f"  [{i+1}] word={p['word']!r} escolhida={p['translation']!r} "
                   f"cands={cands[:5]}")
        safe_print(f"       en: {p['en_sent'][:80]}")
        safe_print(f"       pt: {p['pt_sent'][:80]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())