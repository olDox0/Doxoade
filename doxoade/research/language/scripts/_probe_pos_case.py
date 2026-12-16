# -*- coding: utf-8 -*-
# research/language/scripts/_probe_pos_case.py
"""Sonda descartável: mede variação de case em `pos` no records_normalized.jsonl."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "build" / "records_normalized.jsonl"


def main() -> int:
    if not JSONL.exists():
        print(f"[ER] ausente: {JSONL}")
        return 1

    pos_raw_counter = Counter()
    pos_norm_counter = Counter()
    case_change = Counter()  # pares (raw, norm) onde raw != norm
    records = 0
    with_pos = 0

    with open(JSONL, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            records += 1
            rec = json.loads(line)
            raw = rec.get("pos")
            norm = rec.get("pos_norm")
            if raw is None:
                continue
            with_pos += 1
            pos_raw_counter[raw] += 1
            pos_norm_counter[norm] += 1
            if raw != norm:
                case_change[(raw, norm)] += 1

    print(f"records            : {records}")
    print(f"com pos            : {with_pos} ({with_pos/max(records,1)*100:.1f}%)")
    print(f"pos_raw distintos  : {len(pos_raw_counter)}")
    print(f"pos_norm distintos : {len(pos_norm_counter)}")
    print(f"pares raw!=norm    : {len(case_change)}")
    if case_change:
        print("  exemplos raw -> norm (não-triviais):")
        for (raw, norm), n in case_change.most_common(20):
            print(f"    {raw!r} -> {norm!r} x{n}")
    print("pos_raw mais comuns (top 15):")
    for k, v in pos_raw_counter.most_common(15):
        print(f"  {k!r:<20} x{v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
