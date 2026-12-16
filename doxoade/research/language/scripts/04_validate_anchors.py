# -*- coding: utf-8 -*-
# research/language/scripts/04_validate_anchors.py
"""
Capítulo 4 — Validação por âncoras, parametrizado, com baseline.
Consulta --db (SQLite) para âncoras de --anchors (JSON), produz --report.
Defaults = eng-por + scripts/anchors_en.json.

Política de falha (Q102): miss = bloqueio (não dívida opcional).
near_miss acima do threshold = dívida opcional.

Modos:
  (sem args)                valida eng-por com anchors_en.json
  --db=PATH                 SQLite
  --anchors=PATH            JSON {"lang": "...", "anchors": [...]}
  --report=PATH             relatório
  --baseline=PATH           baseline
  --selftest                valida contrato + reconsulta SQLite
  --selftest-baseline       idem + compara com baseline

Exit codes (ProDeNov §3.0):
  0 = sucesso + self-test + log limpo
  1 = falha operacional
  2 = falha de contrato
"""
import json
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"

DEFAULT_SQLITE = BUILD / "freedict_eng_por.sqlite"
DEFAULT_ANCHORS = ROOT / "scripts" / "anchors_en.json"
DEFAULT_REPORT = BUILD / "anchors_report.json"
DEFAULT_BASELINE = BUILD / "baseline_anchors.json"

SQLITE = DEFAULT_SQLITE
ANCHORS_PATH = DEFAULT_ANCHORS
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
LOG = LOG_DIR / "04_validate_anchors.log"

ANCHORS: list[str] = []
NEAR_MISS_LIMIT = 5
THRESHOLD_PCT = 80
VALID_STATUSES = {"hit", "near_miss", "miss"}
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


def parse_args(argv: list[str]) -> dict:
    opts = {"db": None, "anchors": None, "report": None, "baseline": None,
            "selftest": False, "selftest_baseline": False}
    for a in argv[1:]:
        if a == "--selftest":
            opts["selftest"] = True
        elif a == "--selftest-baseline":
            opts["selftest_baseline"] = True
        elif a.startswith("--db="):
            opts["db"] = a.split("=", 1)[1]
        elif a.startswith("--anchors="):
            opts["anchors"] = a.split("=", 1)[1]
        elif a.startswith("--report="):
            opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="):
            opts["baseline"] = a.split("=", 1)[1]
        else:
            safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts


def resolve_paths(opts: dict) -> None:
    global SQLITE, ANCHORS_PATH, REPORT, BASELINE
    if opts.get("db"):
        SQLITE = Path(opts["db"]).resolve()
    if opts.get("anchors"):
        ANCHORS_PATH = Path(opts["anchors"]).resolve()
    if opts.get("report"):
        REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"):
        BASELINE = Path(opts["baseline"]).resolve()


def load_anchors(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    anchors = data.get("anchors")
    if not isinstance(anchors, list) or not anchors:
        raise ValueError(f"anchors.json inválido: {path}")
    return [str(a) for a in anchors]


def fetch_hit(conn: sqlite3.Connection, anchor_norm: str) -> list[dict]:
    rows = conn.execute(
        "SELECT id, lemma_raw, lemma_norm, pos_norm, pron "
        "FROM lemmas WHERE lemma_norm = ?", (anchor_norm,)
    ).fetchall()
    out = []
    for r in rows:
        lemma_id = r[0]
        trans = conn.execute(
            "SELECT e.dst_text, e.dst_norm "
            "FROM edges e WHERE e.src_lemma_id = ? AND e.type = 'direct' "
            "ORDER BY e.id", (lemma_id,)
        ).fetchall()
        out.append({
            "lemma_raw": r[1],
            "lemma_norm": r[2],
            "pos": r[3],
            "pron": r[4],
            "translations": [{"text": t[0], "norm": t[1]} for t in trans],
        })
    return out


def fetch_near_miss(conn: sqlite3.Connection, anchor_norm: str) -> list[dict]:
    rows = conn.execute(
        "SELECT id, lemma_raw, lemma_norm FROM lemmas "
        "WHERE lemma_norm LIKE ? AND lemma_norm != ? "
        "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
        (anchor_norm + "%", anchor_norm, NEAR_MISS_LIMIT)
    ).fetchall()
    mode = "prefix"
    if not rows:
        rows = conn.execute(
            "SELECT id, lemma_raw, lemma_norm FROM lemmas "
            "WHERE lemma_norm LIKE ? AND lemma_norm != ? "
            "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
            ("%" + anchor_norm + "%", anchor_norm, NEAR_MISS_LIMIT)
        ).fetchall()
        mode = "substring"
    out = []
    for r in rows:
        lemma_id, raw, norm = r[0], r[1], r[2]
        trans = conn.execute(
            "SELECT dst_text, dst_norm FROM edges "
            "WHERE src_lemma_id = ? AND type = 'direct' "
            "ORDER BY id LIMIT 5", (lemma_id,)
        ).fetchall()
        out.append({
            "lemma_raw": raw,
            "lemma_norm": norm,
            "translations": [{"text": t[0], "norm": t[1]} for t in trans],
        })
    return [{"mode": mode, "matches": out}] if out else []


def run_validate() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists():
        LOG.unlink()

    log("=== Capítulo 4 — Validação por âncoras ===")
    log(f"[CONFIG] db={SQLITE}")
    log(f"[CONFIG] anchors={ANCHORS_PATH}")
    log(f"[CONFIG] report={REPORT}")
    log(f"[CONFIG] baseline={BASELINE}")
    log(f"[CONFIG] anchors_count={len(ANCHORS)}")
    log(f"[CONFIG] threshold={THRESHOLD_PCT}%")

    if not SQLITE.exists():
        log(f"[ER] SQLite ausente: {SQLITE}")
        return 1
    if not ANCHORS:
        log("[ER] lista de âncoras vazia")
        return 1

    log(f"Fonte: {SQLITE}")

    conn = sqlite3.connect(str(SQLITE))
    try:
        results = []
        hits = near = misses = 0
        for a in ANCHORS:
            try:
                hit_rows = fetch_hit(conn, a)
            except sqlite3.Error as e:
                log(f"[WARN] erro ao consultar '{a}': {e}")
                hit_rows = []
            hit_rows_with_trans = [h for h in hit_rows if h.get("translations")]
            if hit_rows_with_trans:
                hits += 1
                results.append({"anchor": a, "status": "hit",
                                "lemmas": hit_rows_with_trans})
                n_trans = sum(len(h["translations"]) for h in hit_rows_with_trans)
                log(f"  {a:<10} hit   ({len(hit_rows_with_trans)} lema(s), {n_trans} trad.)")
                continue
            try:
                nm = fetch_near_miss(conn, a)
            except sqlite3.Error as e:
                log(f"[WARN] erro near_miss '{a}': {e}")
                nm = []
            if nm:
                near += 1
                results.append({"anchor": a, "status": "near_miss",
                                "near_miss": nm})
                log(f"  {a:<10} near  ({len(nm[0]['matches'])} match(es) "
                    f"modo={nm[0]['mode']})")
            else:
                misses += 1
                results.append({"anchor": a, "status": "miss"})
                log(f"  {a:<10} MISS")
    finally:
        conn.close()

    total = len(ANCHORS)
    hit_pct = (hits / total) * 100
    threshold_ok = hit_pct >= THRESHOLD_PCT
    fase1_ok = threshold_ok and misses == 0
    debt = [r["anchor"] for r in results if r["status"] != "hit"]
    blocking_debt = [r["anchor"] for r in results if r["status"] == "miss"]
    optional_debt = [r["anchor"] for r in results if r["status"] == "near_miss"]

    log(f"Hits: {hits}/{total} ({hit_pct:.1f}%) | near: {near} | miss: {misses}")

    if misses > 0:
        log(f"[ER] {misses} âncora(s) MISS — bloqueio até investigação (Q102): "
            f"{blocking_debt}")
    if not threshold_ok:
        log(f"[WARN] hit_pct {hit_pct:.1f}% < threshold {THRESHOLD_PCT}%")
    if fase1_ok:
        log("[OK] fase1_ok=true")
        if optional_debt:
            log(f"[INFO] Dívida OPCIONAL (near_miss): {optional_debt}")

    elapsed = time.time() - start
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(elapsed, 3),
        "config": {
            "db": str(SQLITE),
            "anchors": str(ANCHORS_PATH),
            "report": str(REPORT),
            "baseline": str(BASELINE),
            "threshold_pct": THRESHOLD_PCT,
        },
        "anchors": results,
        "summary": {
            "total": total,
            "hits": hits,
            "near_misses": near,
            "misses": misses,
            "hit_pct": round(hit_pct, 2),
            "threshold_pct": THRESHOLD_PCT,
            "threshold_ok": threshold_ok,
            "fase1_ok": fase1_ok,
            "technical_debt": debt,
            "blocking_debt": blocking_debt,
            "optional_debt": optional_debt,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"[OK] Relatório: {REPORT}")

    # baseline (cria se não existir; preserva se existir)
    baseline_data = {
        "created": datetime.now(timezone.utc).isoformat(),
        "hits": hits,
        "near_misses": near,
        "misses": misses,
        "hit_pct": round(hit_pct, 2),
        "fase1_ok": fase1_ok,
    }
    if not BASELINE.exists():
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(baseline_data, indent=2), encoding="utf-8")
        log(f"[OK] Baseline criado: {BASELINE}")
    else:
        log(f"[INFO] Baseline existente preservado: {BASELINE}")

    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    if not fase1_ok:
        if misses > 0:
            safe_print(f"[FASE1 FAIL] {misses} miss(es) — investigar (Q102)")
        else:
            safe_print(f"[FASE1 FAIL] {hits}/{total} hits < {THRESHOLD_PCT}%")
        return 2
    return 0


def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "anchors", "summary"}
    for k in required:
        if k not in report:
            fails.append(f"missing key: {k}")
    anchors = report.get("anchors", [])
    if len(anchors) != len(ANCHORS):
        fails.append(f"anchors count {len(anchors)} != {len(ANCHORS)}")
    for i, a in enumerate(anchors):
        if a.get("status") not in VALID_STATUSES:
            fails.append(f"anchors[{i}].status invalid: {a.get('status')}")
    s = report.get("summary", {})
    if s.get("hits", 0) + s.get("near_misses", 0) + s.get("misses", 0) != s.get("total", -1):
        fails.append("summary counters inconsistent")
    for k in ("fase1_ok", "threshold_ok"):
        if not isinstance(s.get(k), bool):
            fails.append(f"summary.{k} must be bool")
    for k in ("technical_debt", "blocking_debt", "optional_debt"):
        if not isinstance(s.get(k), list):
            fails.append(f"summary.{k} must be list")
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
    if "[OK]" not in text and "[ER]" not in text:
        fails.append("log missing [OK] or [ER] marker")
    return fails


def check_baseline(report: dict) -> list[str]:
    fails = []
    if not BASELINE.exists():
        return [f"baseline missing: {BASELINE}"]
    try:
        base = json.loads(BASELINE.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"baseline json inválido: {type(e).__name__}: {e}"]
    s = report.get("summary", {})
    for k in ("hits", "near_misses", "misses", "hit_pct", "fase1_ok"):
        if base.get(k) != s.get(k):
            fails.append(f"baseline mismatch {k}: {s.get(k)} != {base.get(k)}")
    return fails


def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando anchors_report.json e reconsultando SQLite "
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
    fails += check_log(LOG, MIN_LOG_LINES)

    if SQLITE.exists():
        try:
            conn = sqlite3.connect(str(SQLITE))
            try:
                for entry in report.get("anchors", []):
                    a = entry.get("anchor")
                    if not a:
                        continue
                    hit_rows = fetch_hit(conn, a)
                    hit_rows_with_trans = [h for h in hit_rows if h.get("translations")]
                    if hit_rows_with_trans:
                        reproduced = "hit"
                    elif fetch_near_miss(conn, a):
                        reproduced = "near_miss"
                    else:
                        reproduced = "miss"
                    if reproduced != entry.get("status"):
                        fails.append(
                            f"anchor '{a}': report={entry.get('status')} "
                            f"mas reconsulta={reproduced}")
            finally:
                conn.close()
        except sqlite3.Error as e:
            fails.append(f"reconsulta SQLite falhou: {e}")
    else:
        fails.append(f"SQLite ausente para reconsulta: {SQLITE}")

    if baseline:
        fails += check_baseline(report)

    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    s = report["summary"]
    safe_print(f"[SELFTEST OK] hits={s['hits']}/{s['total']} "
               f"({s['hit_pct']}%) near={s['near_misses']} miss={s['misses']} "
               f"fase1_ok={s['fase1_ok']} blocking={s['blocking_debt']} "
               f"optional={s['optional_debt']} (reconsulta SQLite OK)")
    return 0


def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    global ANCHORS
    try:
        ANCHORS = load_anchors(ANCHORS_PATH)
    except Exception as e:
        safe_print(f"[ER] falha ao carregar âncoras {ANCHORS_PATH}: "
                   f"{type(e).__name__}: {e}")
        return 1
    if opts["selftest"]:
        return run_selftest(baseline=False)
    if opts["selftest_baseline"]:
        return run_selftest(baseline=True)
    return run_validate()


if __name__ == "__main__":
    sys.exit(main())
