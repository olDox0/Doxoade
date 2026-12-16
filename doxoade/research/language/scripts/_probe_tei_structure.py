# -*- coding: utf-8 -*-
# research/language/scripts/_probe_tei_structure.py
"""
Sonda descartável — inspeciona a estrutura real do eng-por.tei.
NÃO é capítulo do Blitz; serve para validar hipóteses antes do Cap 1.
Saída: console + build/logs/_probe_tei.log
"""
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = ROOT / "build" / "src"
LOG = ROOT / "build" / "logs" / "_probe_tei.log"


def find_tei() -> Path | None:
    candidates = sorted(SRC_ROOT.rglob("*.tei")) + sorted(SRC_ROOT.rglob("*.xml"))
    if not candidates:
        return None
    # prioriza o maior .tei; se não houver, o maior .xml
    teis = [p for p in candidates if p.suffix.lower() == ".tei"]
    pool = teis or candidates
    return max(pool, key=lambda p: p.stat().st_size)


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def log(msg: str) -> None:
    safe_print(msg)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def lname(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def main() -> int:
    tei = find_tei()
    if tei is None:
        safe_print(f"[ER] Nenhum .tei/.xml encontrado em {SRC_ROOT}")
        return 1
    TEI = tei
    log(f"[PROBE] Arquivo: {TEI} ({TEI.stat().st_size} bytes)")

    if not TEI.exists():
        safe_print(f"[ER] TEI não encontrado: {TEI}")
        return 1
    if LOG.exists():
        LOG.unlink()

    log(f"[PROBE] Arquivo: {TEI} ({TEI.stat().st_size} bytes)")

    entries_total = 0
    lemmas = set()
    cit_types = Counter()
    forms_kinds = Counter()
    entries_with_pos = 0
    entries_with_gen = 0
    entries_no_trans = 0
    entries_with_multiple_trans = 0
    samples = []

    context = ET.iterparse(str(TEI), events=("end",))
    for _event, elem in context:
        if lname(elem.tag) != "entry":
            continue
        entries_total += 1

        # lemma: primeiro <form>/<orth>
        lemma = None
        for form in elem.iter():
            if lname(form.tag) == "form":
                orth = next((c for c in form if lname(c.tag) == "orth"), None)
                if orth is not None and orth.text:
                    lemma = orth.text.strip()
                    forms_kinds[lname(form.tag)] += 1
                    break
        if lemma:
            lemmas.add(lemma)

        # pos e gen
        has_pos = False
        has_gen = False
        for g in elem.iter():
            if lname(g.tag) == "gramGrp":
                if any(lname(c.tag) == "pos" for c in g):
                    has_pos = True
                if any(lname(c.tag) == "gen" for c in g):
                    has_gen = True
        if has_pos:
            entries_with_pos += 1
        if has_gen:
            entries_with_gen += 1

        # cits
        trans_quotes = []
        for cit in elem.iter():
            if lname(cit.tag) == "cit":
                ctype = cit.get("type", "<none>")
                cit_types[ctype] += 1
                if ctype == "trans":
                    for q in cit.iter():
                        if lname(q.tag) == "quote" and q.text:
                            trans_quotes.append(q.text.strip())
        if not trans_quotes:
            entries_no_trans += 1
        elif len(trans_quotes) > 1:
            entries_with_multiple_trans += 1

        if len(samples) < 3:
            raw = ET.tostring(elem, encoding="unicode")
            samples.append(raw)

        elem.clear()

    log("")
    log("=== RESUMO ===")
    log(f"entries_total          : {entries_total}")
    log(f"lemmas_unique          : {len(lemmas)}")
    log(f"entries_with_pos       : {entries_with_pos}")
    log(f"entries_with_gen       : {entries_with_gen}")
    log(f"entries_no_trans       : {entries_no_trans}")
    log(f"entries_multiple_trans : {entries_with_multiple_trans}")
    log("")
    log("cit types (contagem):")
    for k, v in cit_types.most_common():
        log(f"  {k:<15} : {v}")
    log("")
    log("form kinds (contagem):")
    for k, v in forms_kinds.most_common():
        log(f"  {k:<15} : {v}")
    log("")
    log("=== 3 ENTRADAS DE AMOSTRA (raw) ===")
    for i, s in enumerate(samples, 1):
        log(f"--- amostra {i} ---")
        log(s)
        log("")
    return 0


if __name__ == "__main__":
    sys.exit(main())
