# -*- coding: utf-8 -*-
# research/language/scripts/_probe_collisions.py
"""Sonda descartável: confirma colisões de lemma_norm e duplicatas de lemma_raw."""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "build" / "records_normalized.jsonl"


def main() -> int:
    if not JSONL.exists():
        print(f"[ER] ausente: {JSONL}")
        return 1

    norm_to_raws = defaultdict(set)
    raw_to_count = defaultdict(int)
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
            raw_to_count[raw] += 1

    dup_raws = {k: v for k, v in raw_to_count.items() if v > 1}
    collisions = {k: v for k, v in norm_to_raws.items() if len(v) > 1}

    print(f"records              : {records}")
    print(f"lemma_raw uniques    : {len(raw_to_count)}")
    print(f"lemma_norm uniques   : {len(norm_to_raws)}")
    print(f"lemma_raw duplicados : {len(dup_raws)}")
    for k, v in dup_raws.items():
        print(f"  raw dup: {k!r} x{v}")
    print(f"colisões de norm     : {len(collisions)}")
    for k, v in sorted(collisions.items()):
        print(f"  norm={k!r} -> raws={sorted(v)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
