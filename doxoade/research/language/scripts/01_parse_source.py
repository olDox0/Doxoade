# -*- coding: utf-8 -*-
# research/language/scripts/01_parse_source.py
"""
Capítulo 1 — Parser FreeDict (XML TEI), parametrizado.
Lê o .tei de --src em streaming, emite --jsonl (1 linha por <entry>)
e --report (contagens, amostras, erros). Defaults = eng-por.

Modos:
  (sem args)     executa o parsing com defaults eng-por
  --src=PATH     raiz onde procurar .tei/.xml (default: build/src)
  --jsonl=PATH   saída JSONL (default: build/records.jsonl)
  --report=PATH  saída do relatório (default: build/extraction_report.json)
  --selftest     valida contratos do relatório e do JSONL existentes

Exit codes (ProDeNov §3.0):
  0 = sucesso + self-test + log limpo
  1 = falha operacional
  2 = falha de contrato
"""
import json
import random
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"

# defaults (eng-por) — sobrescrevíveis por CLI
DEFAULT_SRC_ROOT = BUILD / "src"
DEFAULT_JSONL = BUILD / "records.jsonl"
DEFAULT_REPORT = BUILD / "extraction_report.json"

SRC_ROOT = DEFAULT_SRC_ROOT
JSONL = DEFAULT_JSONL
REPORT = DEFAULT_REPORT
LOG = LOG_DIR / "01_parse.log"

HEADWORDS_DECLARED_FALLBACK = 15766
DIVERGENCE_TOL = 0.05
N_FIRST_SAMPLES = 10
N_RANDOM_SAMPLES = 10
RANDOM_SEED = 42
MIN_LOG_LINES = 5


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    safe_print(line)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def lname(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def find_tei(src_root: Path | None = None) -> Path | None:
    root = src_root or SRC_ROOT
    candidates = sorted(root.rglob("*.tei")) + sorted(root.rglob("*.xml"))
    if not candidates:
        return None
    teis = [p for p in candidates if p.suffix.lower() == ".tei"]
    pool = teis or candidates
    return max(pool, key=lambda p: p.stat().st_size)


def text_of(elem) -> str | None:
    if elem is None or elem.text is None:
        return None
    t = elem.text.strip()
    return t or None


def parse_entry(entry) -> dict:
    """Extrai {lemma, pron, pos, senses[], translations_flat[]} de um <entry>."""
    lemma = None
    pron = None
    for form in entry:
        if lname(form.tag) == "form":
            for child in form:
                ln = lname(child.tag)
                if ln == "orth" and lemma is None:
                    lemma = text_of(child)
                elif ln == "pron" and pron is None:
                    pron = text_of(child)
            if lemma is not None:
                break

    pos = None
    for g in entry:
        if lname(g.tag) == "gramGrp":
            for child in g:
                if lname(child.tag) == "pos":
                    pos = text_of(child)
                    break
            if pos is not None:
                break

    senses = []
    translations_flat = []
    sense_idx = 0
    for child in entry:
        if lname(child.tag) != "sense":
            continue
        sense_n = child.get("n")
        trans = []
        for cit in child:
            if lname(cit.tag) == "cit" and cit.get("type") == "trans":
                for q in cit:
                    if lname(q.tag) == "quote":
                        t = text_of(q)
                        if t:
                            trans.append(t)
        if trans:
            senses.append({"index": sense_idx, "n": sense_n, "translations": trans})
            for t in trans:
                translations_flat.append({"sense_index": sense_idx,
                                          "sense_n": sense_n,
                                          "text": t})
        sense_idx += 1

    return {
        "lemma": lemma,
        "pron": pron,
        "pos": pos,
        "senses": senses,
        "translations_flat": translations_flat,
    }


def parse_args(argv: list[str]) -> dict:
    opts = {"src": None, "jsonl": None, "report": None, "selftest": False}
    for a in argv[1:]:
        if a == "--selftest":
            opts["selftest"] = True
        elif a.startswith("--src="):
            opts["src"] = a.split("=", 1)[1]
        elif a.startswith("--jsonl="):
            opts["jsonl"] = a.split("=", 1)[1]
        elif a.startswith("--report="):
            opts["report"] = a.split("=", 1)[1]
        else:
            safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts


def resolve_paths(opts: dict) -> None:
    global SRC_ROOT, JSONL, REPORT
    if opts.get("src"):
        SRC_ROOT = Path(opts["src"]).resolve()
    if opts.get("jsonl"):
        JSONL = Path(opts["jsonl"]).resolve()
    if opts.get("report"):
        REPORT = Path(opts["report"]).resolve()


def run_parse() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists():
        LOG.unlink()

    log("=== Capítulo 1 — Parser TEI ===")
    log(f"[CONFIG] src_root={SRC_ROOT}")
    log(f"[CONFIG] jsonl={JSONL}")
    log(f"[CONFIG] report={REPORT}")

    tei = find_tei()
    if tei is None:
        log(f"[ER] Nenhum .tei/.xml em {SRC_ROOT}")
        return 1
    log(f"Fonte: {tei} ({tei.stat().st_size} bytes)")

    errors: list[dict] = []
    samples_first: list[dict] = []
    samples_random_pool: list[dict] = []
    entries_total = 0
    entries_no_trans = 0
    entries_multi_in_sense = 0
    entries_multi_any = 0
    lemmas = set()
    trans_total = 0
    rng = random.Random(RANDOM_SEED)

    # estado do <extent> — inicializado antes do loop (evita UnboundLocalError)
    headwords_from_tei = None
    headwords_declared = HEADWORDS_DECLARED_FALLBACK

    JSONL.parent.mkdir(parents=True, exist_ok=True)
    with open(JSONL, "w", encoding="utf-8") as fout:
        try:
            context = ET.iterparse(str(tei), events=("end",))
            for _event, elem in context:
                # captura <extent>N headwords</extent> do teiHeader, antes do filtro
                if headwords_from_tei is None and lname(elem.tag) == "extent":
                    if elem.text:
                        m = re.search(r"(\d[\d,]*)\s+headwords?", elem.text, re.I)
                        if m:
                            headwords_from_tei = int(m.group(1).replace(",", ""))
                            headwords_declared = headwords_from_tei
                    elem.clear()
                    continue

                if lname(elem.tag) != "entry":
                    continue
                entries_total += 1
                try:
                    rec = parse_entry(elem)
                except Exception as e:
                    errors.append({
                        "index": entries_total - 1,
                        "exc_type": type(e).__name__,
                        "msg": str(e),
                    })
                    elem.clear()
                    continue

                if not rec["lemma"]:
                    errors.append({"index": entries_total - 1,
                                   "exc_type": "MissingLemma",
                                   "msg": "entry without <form><orth>"})
                    elem.clear()
                    continue

                lemmas.add(rec["lemma"])
                trans_count = len(rec["translations_flat"])
                trans_total += trans_count
                if trans_count == 0:
                    entries_no_trans += 1
                if any(len(s["translations"]) > 1 for s in rec["senses"]):
                    entries_multi_in_sense += 1
                if trans_count > 1:
                    entries_multi_any += 1

                if len(samples_first) < N_FIRST_SAMPLES:
                    samples_first.append(rec)
                else:
                    if len(samples_random_pool) < N_RANDOM_SAMPLES:
                        samples_random_pool.append(rec)
                    else:
                        j = rng.randint(0, entries_total - 1)
                        if j < N_RANDOM_SAMPLES:
                            samples_random_pool[j] = rec

                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                elem.clear()
        except ET.ParseError as e:
            log(f"[ER] ParseError fatal: {e}")
            return 1

    elapsed = time.time() - start
    log(f"Entradas processadas: {entries_total}")
    log(f"Lemas únicos: {len(lemmas)}")
    log(f"Traduções totais: {trans_total}")
    log(f"Entradas sem tradução: {entries_no_trans}")
    log(f"Entradas com múltiplas traduções em uma sense: {entries_multi_in_sense}")
    log(f"Entradas com múltiplas traduções no total: {entries_multi_any}")
    log(f"Erros: {len(errors)}")

    divergence = (abs(entries_total - headwords_declared) / headwords_declared
                  if headwords_declared else 0.0)
    divergence_warn = (headwords_from_tei is not None
                       and divergence > DIVERGENCE_TOL)
    if divergence_warn:
        log(f"[WARN] Divergência de headwords: {divergence*100:.2f}% "
            f"({entries_total} vs {headwords_declared})")

    if entries_no_trans > 0:
        log(f"[WARN] {entries_no_trans} entradas sem tradução (esperado 0 pela sonda)")

    if entries_multi_in_sense > entries_multi_any:
        log(f"[WARN] multi_in_sense ({entries_multi_in_sense}) > multi_any ({entries_multi_any})")

    all_samples = samples_first + samples_random_pool

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(elapsed, 3),
        "config": {
            "src_root": str(SRC_ROOT),
            "jsonl": str(JSONL),
            "report": str(REPORT),
        },
        "source_file": str(tei.relative_to(ROOT)),
        "source_bytes": tei.stat().st_size,
        "headwords_declared": headwords_declared,
        "headwords_source": ("tei_extent" if headwords_from_tei is not None
                             else "fallback_constant"),
        "entries_total": entries_total,
        "lemmas_unique": len(lemmas),
        "translations_total": trans_total,
        "entries_no_trans": entries_no_trans,
        "entries_multi_trans_in_sense": entries_multi_in_sense,
        "entries_multi_trans_any": entries_multi_any,
        "divergence_pct": round(divergence * 100, 4),
        "divergence_warn": divergence_warn,
        "jsonl_path": str(JSONL.relative_to(ROOT)),
        "jsonl_lines": entries_total,
        "errors": errors,
        "samples": all_samples,
        "observations": {
            "pron_present": any(s.get("pron") for s in all_samples),
            "namespace_stripped": True,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"[OK] Relatório: {REPORT}")
    log(f"[OK] JSONL: {JSONL} ({entries_total} linhas)")

    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    return 0


def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {
        "timestamp", "config", "source_file", "source_bytes",
        "headwords_declared", "headwords_source",
        "entries_total", "lemmas_unique", "translations_total",
        "divergence_pct", "jsonl_path", "jsonl_lines",
        "errors", "samples",
    }
    for k in required:
        if k not in report:
            fails.append(f"missing key: {k}")
    if report.get("headwords_source") not in ("tei_extent", "fallback_constant"):
        fails.append("headwords_source invalid")
    if report.get("entries_total", 0) <= 0:
        fails.append("entries_total must be > 0")
    if report.get("lemmas_unique", 0) > report.get("entries_total", 0):
        fails.append("lemmas_unique > entries_total")
    if report.get("entries_no_trans", 0) != 0:
        fails.append(f"entries_no_trans={report.get('entries_no_trans')} (esperado 0)")
    if not isinstance(report.get("errors"), list):
        fails.append("errors must be list")
    if len(report.get("samples", [])) != (N_FIRST_SAMPLES + N_RANDOM_SAMPLES):
        fails.append(f"samples count {len(report.get('samples', []))} != "
                     f"{N_FIRST_SAMPLES + N_RANDOM_SAMPLES}")
    if report.get("jsonl_lines", -1) != report.get("entries_total", -2):
        fails.append("jsonl_lines != entries_total")
    return fails


def check_jsonl(path: Path, expected_lines: int) -> list[str]:
    fails = []
    if not path.exists():
        return [f"jsonl missing: {path}"]
    with open(path, "r", encoding="utf-8") as f:
        count = 0
        for line in f:
            count += 1
            if not line.strip():
                fails.append(f"empty line at {count}")
                break
    if count != expected_lines:
        fails.append(f"jsonl lines {count} != expected {expected_lines}")
    return fails


def check_log(log_path: Path, min_lines: int) -> list[str]:
    fails = []
    if not log_path.exists():
        return [f"log missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < min_lines:
        fails.append(f"log has {len(lines)} lines, expected >= {min_lines}")
    if "Traceback" in text:
        fails.append("log contains Traceback")
    if "[ER]" in text:
        fails.append("log contains [ER]")
    if "[OK]" not in text:
        fails.append("log missing [OK] marker")
    return fails


def run_selftest() -> int:
    safe_print("[SELFTEST] Validando extraction_report.json e records.jsonl...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try:
        report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_jsonl(JSONL, report.get("jsonl_lines", -1))
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] entries={report['entries_total']} "
               f"lemmas={report['lemmas_unique']} "
               f"trans={report['translations_total']} "
               f"jsonl={report['jsonl_lines']} "
               f"headwords_src={report['headwords_source']}")
    return 0


def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]:
        return run_selftest()
    return run_parse()


if __name__ == "__main__":
    sys.exit(main())
