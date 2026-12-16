# -*- coding: utf-8 -*-
# research/language/scripts/02_normalize.py
"""
Capítulo 2 — Normalização de records.jsonl, parametrizado.
Lê --input, gera --output (campos *_norm, originais preservados) e --report.
--baseline é opcional (default por idioma).

P2 (2026-12-08): lemma_norm sem casefold.
E21 (2026-12-09): strip_accents configurável por idioma — EN remove (default),
PT preserva (--strip-accents-lemma=false).
translations_norm mantém casefold + strip_accents (EN sempre).

Modos:
  (sem args)                normaliza eng-por com defaults
  --input=PATH              entrada JSONL
  --output=PATH             saída JSONL normalizada
  --report=PATH             relatório
  --baseline=PATH           baseline
  --strip-accents-lemma=B   default true (EN); false = PT
  --selftest                valida contrato do relatório e do JSONL
  --selftest-baseline       valida + compara com baseline

Exit codes (ProDeNov §3.0):
  0 = sucesso + self-test + log limpo
  1 = falha operacional
  2 = falha de contrato
"""
import json
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"

DEFAULT_JSONL_IN = BUILD / "records.jsonl"
DEFAULT_JSONL_OUT = BUILD / "records_normalized.jsonl"
DEFAULT_REPORT = BUILD / "normalize_report.json"
DEFAULT_BASELINE = BUILD / "baseline.json"

# globais resolvidas em main() via resolve_paths() — todas declaradas no topo
JSONL_IN = DEFAULT_JSONL_IN
JSONL_OUT = DEFAULT_JSONL_OUT
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
LOG = LOG_DIR / "02_normalize.log"

PUNCT_ONLY_RE = re.compile(r"^[\W_]+$", re.UNICODE)
MULTI_WS_RE = re.compile(r"\s+", re.UNICODE)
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


def validate_utf8(s: str) -> bool:
    try:
        s.encode("utf-8", errors="strict")
        return True
    except UnicodeEncodeError:
        return False


def normalize(s: str | None, strip_accents: bool = True) -> tuple[str | None, str | None]:
    """
    Retorna (norm, reject_reason).
    strip_accents=True: remove acentos via NFKD (EN default).
    strip_accents=False: preserva acentos (PT, E21).
    Sempre: strip, colapso de espaços, validação UTF-8, rejeita vazio/punct_only.
    NUNCA faz casefold (P2).
    """
    if s is None:
        return None, "null"
    if not isinstance(s, str):
        return None, f"not_str:{type(s).__name__}"
    if not validate_utf8(s):
        return None, "invalid_utf8"
    t = MULTI_WS_RE.sub(" ", s.strip())
    if not t:
        return None, "empty"
    if PUNCT_ONLY_RE.match(t):
        return None, "punct_only"
    if strip_accents:
        nfkd = unicodedata.normalize("NFKD", t)
        stripped = "".join(c for c in nfkd if not unicodedata.combining(c))
    else:
        stripped = t
    stripped = MULTI_WS_RE.sub(" ", stripped.strip())
    if not stripped:
        return None, "empty_after_norm"
    return stripped, None


def normalize_translation(s: str | None) -> tuple[str | None, str | None]:
    norm, reason = normalize(s, strip_accents=True)
    if norm is None:
        return None, reason
    cf = norm.casefold()
    nfkd = unicodedata.normalize("NFKD", cf)
    stripped = "".join(c for c in nfkd if not unicodedata.combining(c))
    stripped = MULTI_WS_RE.sub(" ", stripped.strip())
    return (stripped or None), (None if stripped else "empty_after_norm")


def normalize_record(rec: dict, rejections: list[dict], idx: int,
                     strip_accents_lemma: bool = True) -> dict:
    out = dict(rec)
    out["lemma_norm"], reason = normalize(rec.get("lemma"),
                                          strip_accents=strip_accents_lemma)
    if reason:
        rejections.append({"index": idx, "field": "lemma",
                           "value": rec.get("lemma"), "reason": reason})
    out["pos_norm"] = rec.get("pos")

    new_senses = []
    for s in rec.get("senses", []):
        ns = dict(s)
        norms = []
        for j, t in enumerate(s.get("translations", [])):
            n, reason = normalize_translation(t)
            norms.append(n)
            if reason:
                rejections.append({"index": idx,
                                   "field": f"senses[{s.get('index')}].translations[{j}]",
                                   "value": t, "reason": reason})
        ns["translations_norm"] = norms
        new_senses.append(ns)
    out["senses"] = new_senses

    new_flat = []
    for j, tf in enumerate(rec.get("translations_flat", [])):
        nf = dict(tf)
        n, reason = normalize_translation(tf.get("text"))
        nf["norm"] = n
        if reason:
            rejections.append({"index": idx,
                               "field": f"translations_flat[{j}]",
                               "value": tf.get("text"), "reason": reason})
        new_flat.append(nf)
    out["translations_flat"] = new_flat
    return out


def parse_args(argv: list[str]) -> dict:
    opts = {
        "input": None, "output": None, "report": None, "baseline": None,
        "strip_accents_lemma": True,
        "selftest": False, "selftest_baseline": False,
    }
    for a in argv[1:]:
        if a == "--selftest":
            opts["selftest"] = True
        elif a == "--selftest-baseline":
            opts["selftest_baseline"] = True
        elif a.startswith("--input="):
            opts["input"] = a.split("=", 1)[1]
        elif a.startswith("--output="):
            opts["output"] = a.split("=", 1)[1]
        elif a.startswith("--report="):
            opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="):
            opts["baseline"] = a.split("=", 1)[1]
        elif a.startswith("--strip-accents-lemma="):
            v = a.split("=", 1)[1].strip().lower()
            if v in ("true", "1", "yes"):
                opts["strip_accents_lemma"] = True
            elif v in ("false", "0", "no"):
                opts["strip_accents_lemma"] = False
            else:
                safe_print(f"[WARN] --strip-accents-lemma inválido: {v}; usando true")
        else:
            safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts


def resolve_paths(opts: dict) -> None:
    global JSONL_IN, JSONL_OUT, REPORT, BASELINE
    if opts.get("input"):
        JSONL_IN = Path(opts["input"]).resolve()
    if opts.get("output"):
        JSONL_OUT = Path(opts["output"]).resolve()
    if opts.get("report"):
        REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"):
        BASELINE = Path(opts["baseline"]).resolve()


def run_normalize(strip_accents_lemma: bool) -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists():
        LOG.unlink()

    log("=== Capítulo 2 — Normalização ===")
    log(f"[CONFIG] input={JSONL_IN}")
    log(f"[CONFIG] output={JSONL_OUT}")
    log(f"[CONFIG] report={REPORT}")
    log(f"[CONFIG] baseline={BASELINE}")
    log(f"[CONFIG] strip_accents_lemma={strip_accents_lemma}")

    if not JSONL_IN.exists():
        log(f"[ER] JSONL de entrada ausente: {JSONL_IN}")
        return 1
    log(f"Entrada: {JSONL_IN}")

    records_in = 0
    records_out = 0
    rejected_records = []
    rejections_field = []
    lemmas_norm_set = set()
    trans_norm_total = 0
    trans_norm_null = 0

    JSONL_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(JSONL_IN, "r", encoding="utf-8") as fin, \
         open(JSONL_OUT, "w", encoding="utf-8") as fout:
        for line in fin:
            if not line.strip():
                continue
            records_in += 1
            idx = records_in - 1
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                rejections_field.append({"index": idx, "field": "<line>",
                                         "value": line[:80], "reason": f"json:{e}"})
                continue
            try:
                nrec = normalize_record(rec, rejections_field, idx,
                                        strip_accents_lemma=strip_accents_lemma)
            except Exception as e:
                rejections_field.append({"index": idx, "field": "<record>",
                                         "value": rec.get("lemma"),
                                         "reason": f"exc:{type(e).__name__}:{e}"})
                continue
            if nrec.get("lemma_norm") is None:
                rejected_records.append({"index": idx, "lemma": rec.get("lemma"),
                                         "reason": "lemma_norm_null"})
            else:
                lemmas_norm_set.add(nrec["lemma_norm"])
            for tf in nrec.get("translations_flat", []):
                trans_norm_total += 1
                if tf.get("norm") is None:
                    trans_norm_null += 1
            fout.write(json.dumps(nrec, ensure_ascii=False) + "\n")
            records_out += 1

    elapsed = time.time() - start
    log(f"Registros entrada: {records_in}")
    log(f"Registros saída:   {records_out}")
    log(f"Lemas norm únicos: {len(lemmas_norm_set)}")
    log(f"Traduções norm:    {trans_norm_total} (null={trans_norm_null})")
    log(f"Rejeições de campo: {len(rejections_field)}")
    log(f"Registros com lema rejeitado: {len(rejected_records)}")

    reject_rate = len(rejections_field) / max(trans_norm_total, 1)
    if reject_rate > 0.02:
        log(f"[WARN] taxa de rejeição de campo {reject_rate*100:.2f}% > 2% "
            f"— pausar para revisão humana (Plano B)")

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(elapsed, 3),
        "config": {
            "input": str(JSONL_IN),
            "output": str(JSONL_OUT),
            "report": str(REPORT),
            "baseline": str(BASELINE),
            "strip_accents_lemma": strip_accents_lemma,
        },
        "input": str(JSONL_IN.relative_to(ROOT)),
        "output": str(JSONL_OUT.relative_to(ROOT)),
        "records_in": records_in,
        "records_out": records_out,
        "lemmas_norm_unique": len(lemmas_norm_set),
        "translations_norm_total": trans_norm_total,
        "translations_norm_null": trans_norm_null,
        "field_rejections": len(rejections_field),
        "field_rejection_rate": round(reject_rate, 4),
        "rejected_records": rejected_records[:100],
        "rejected_records_count": len(rejected_records),
        "rejections_sample": rejections_field[:200],
        "rules": {
            "lemma_norm_casefold": False,
            "lemma_norm_strip_accents": strip_accents_lemma,
            "translations_norm_casefold": True,
            "translations_norm_strip_accents": True,
            "multi_ws_collapsed": True,
            "pos_transformed": False,
            "pos_original_preserved": True,
            "pron_untouched": True,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    baseline = {
        "created": datetime.now(timezone.utc).isoformat(),
        "strip_accents_lemma": strip_accents_lemma,
        "records_in": records_in,
        "records_out": records_out,
        "lemmas_norm_unique": len(lemmas_norm_set),
        "translations_norm_total": trans_norm_total,
        "translations_norm_null": trans_norm_null,
    }
    if not BASELINE.exists():
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
        log(f"[OK] Baseline criado: {BASELINE}")
    else:
        log(f"[INFO] Baseline existente preservado: {BASELINE}")

    log(f"[OK] Relatório: {REPORT}")
    log(f"[OK] JSONL normalizado: {JSONL_OUT} ({records_out} linhas)")

    fails = validate_report_schema(report)
    fails += check_jsonl(JSONL_OUT, records_out)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    return 0


def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "records_in", "records_out",
                "lemmas_norm_unique", "translations_norm_total",
                "translations_norm_null", "field_rejections",
                "rejections_sample", "rules"}
    for k in required:
        if k not in report:
            fails.append(f"missing key: {k}")
    if report.get("records_in", 0) <= 0:
        fails.append("records_in must be > 0")
    if report.get("records_out", 0) > report.get("records_in", 0):
        fails.append("records_out > records_in")
    if report.get("lemmas_norm_unique", 0) > report.get("records_out", 0):
        fails.append("lemmas_norm_unique > records_out")
    if report.get("translations_norm_total", 0) <= 0:
        fails.append("translations_norm_total must be > 0")
    rules = report.get("rules", {})
    if rules.get("translations_norm_casefold") is not True:
        fails.append("rules.translations_norm_casefold must be True")
    if rules.get("lemma_norm_casefold") is not False:
        fails.append("rules.lemma_norm_casefold must be False")
    if not isinstance(rules.get("lemma_norm_strip_accents"), bool):
        fails.append("rules.lemma_norm_strip_accents must be bool")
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


def check_baseline(report: dict) -> list[str]:
    fails = []
    if not BASELINE.exists():
        fails.append(f"baseline missing: {BASELINE}")
        return fails
    try:
        base = json.loads(BASELINE.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"baseline json inválido: {type(e).__name__}: {e}"]
    for k in ("records_in", "records_out", "lemmas_norm_unique",
              "translations_norm_total", "translations_norm_null"):
        if base.get(k) != report.get(k):
            fails.append(f"baseline mismatch {k}: {report.get(k)} != {base.get(k)}")
    if base.get("strip_accents_lemma") != report.get("config", {}).get("strip_accents_lemma"):
        fails.append(f"baseline mismatch strip_accents_lemma: "
                     f"{report.get('config', {}).get('strip_accents_lemma')} "
                     f"!= {base.get('strip_accents_lemma')}")
    return fails


def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando normalize_report.json e JSONL "
               f"{'(modo baseline)' if baseline else '(modo normal)'}...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try:
        report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_jsonl(JSONL_OUT, report.get("records_out", -1))
    fails += check_log(LOG, MIN_LOG_LINES)
    if baseline:
        fails += check_baseline(report)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    sa = report.get("config", {}).get("strip_accents_lemma")
    safe_print(f"[SELFTEST OK] in={report['records_in']} out={report['records_out']} "
               f"lemmas_norm={report['lemmas_norm_unique']} "
               f"trans_norm={report['translations_norm_total']} "
               f"null={report['translations_norm_null']} "
               f"strip_accents_lemma={sa}")
    return 0


def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]:
        return run_selftest(baseline=False)
    if opts["selftest_baseline"]:
        return run_selftest(baseline=True)
    return run_normalize(opts["strip_accents_lemma"])


if __name__ == "__main__":
    sys.exit(main())
