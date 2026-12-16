# research/language/scripts/_probe_pt_collisions.py
"""Sonda: lista colisões de lemma_norm no por-eng."""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "build" / "records_normalized_por_eng.jsonl"


def main() -> int:
    if not JSONL.exists():
        print(f"[ER] ausente: {JSONL}")
        return 1
    norm_to_raws = defaultdict(set)
    records = 0
    with open(JSONL, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            records += 1
            rec = json.loads(line)
            raw = rec.get("lemma")
            norm = rec.get("lemma_norm")
            if norm is None:
                continue
            norm_to_raws[norm].add(raw)
    collisions = {k: sorted(v) for k, v in norm_to_raws.items() if len(v) > 1}
    print(f"records           : {records}")
    print(f"lemma_raw uniques : {sum(len(v) for v in norm_to_raws.values())}")
    print(f"lemma_norm uniques: {len(norm_to_raws)}")
    print(f"colisões          : {len(collisions)}")
    print()
    for norm, raws in sorted(collisions.items()):
        print(f"  norm={norm!r}")
        for r in raws:
            print(f"    raw={r!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
