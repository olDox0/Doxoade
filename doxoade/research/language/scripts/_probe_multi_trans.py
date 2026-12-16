# -*- coding: utf-8 -*-
# research/language/scripts/_probe_multi_trans.py
"""Sonda: confirma a diferença 6348 vs 5726."""
import sys, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = ROOT / "build" / "src"


def lname(tag): return tag.split("}")[-1] if "}" in tag else tag


def main():
    teis = sorted(SRC_ROOT.rglob("*.tei"))
    if not teis:
        print("[ER] sem tei"); return 1
    tei = max(teis, key=lambda p: p.stat().st_size)

    multi_any = 0      # >1 quote no total (critério da sonda)
    multi_in_sense = 0 # >1 quote em uma sense (critério Cap 1)
    multi_multi_sense = 0  # >1 sense, cada com 1 quote
    only_multi_sense = 0   # total>1 mas nenhuma sense>1

    for _e, elem in ET.iterparse(str(tei), events=("end",)):
        if lname(elem.tag) != "entry":
            continue
        per_sense = []
        for s in elem:
            if lname(s.tag) != "sense":
                continue
            c = 0
            for cit in s:
                if lname(cit.tag) == "cit" and cit.get("type") == "trans":
                    for q in cit:
                        if lname(q.tag) == "quote" and (q.text or "").strip():
                            c += 1
            per_sense.append(c)
        total = sum(per_sense)
        if total > 1:
            multi_any += 1
            if any(c > 1 for c in per_sense):
                multi_in_sense += 1
            if len([c for c in per_sense if c > 0]) > 1 and all(c <= 1 for c in per_sense):
                multi_multi_sense += 1
                only_multi_sense += 1
        elem.clear()

    print(f"multi_any          (>1 no total)          : {multi_any}")
    print(f"multi_in_sense     (>1 em uma sense)      : {multi_in_sense}")
    print(f"only_multi_sense   (só múltiplas senses)  : {only_multi_sense}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
