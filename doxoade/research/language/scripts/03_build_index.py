# -*- coding: utf-8 -*-
# research/language/scripts/03_build_index.py
"""
Capítulo 3 — Construção do índice SQLite, parametrizado.
Lê --input (JSONL normalizado), gera --db (SQLite) e --report.
Schema: meta, lemmas, senses, translations, edges (type=direct na fase 1).
Defaults = eng-por (--lang-lemma=en --lang-trans=pt).

Modos:
  (sem args)                constrói o SQLite eng-por
  --input=PATH              entrada JSONL
  --db=PATH                 saída SQLite
  --report=PATH             relatório
  --baseline=PATH           baseline
  --tarball=PATH            tarball fonte (para hash e source)
  --lang-lemma=CODE         default 'en'
  --lang-trans=CODE         default 'pt'
  --selftest                valida contrato do relatório e SQLite
  --selftest-baseline       valida + compara com baseline

Exit codes (ProDeNov §3.0):
  0 = sucesso + self-test + log limpo
  1 = falha operacional
  2 = falha de contrato
"""
import hashlib
import json
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"

# defaults (eng-por) — sobrescrevíveis por CLI
DEFAULT_JSONL_IN = BUILD / "records_normalized.jsonl"
DEFAULT_SQLITE = BUILD / "freedict_eng_por.sqlite"
DEFAULT_REPORT = BUILD / "index_report.json"
DEFAULT_BASELINE = BUILD / "baseline_index.json"
DEFAULT_TARBALL = ROOT / "freedict-eng-por-0.3.src.tar.xz"
DEFAULT_LANG_LEMMA = "en"
DEFAULT_LANG_TRANS = "pt"

JSONL_IN = DEFAULT_JSONL_IN
SQLITE = DEFAULT_SQLITE
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
TARBALL = DEFAULT_TARBALL
LANG_LEMMA = DEFAULT_LANG_LEMMA
LANG_TRANS = DEFAULT_LANG_TRANS
LOG = LOG_DIR / "03_build_index.log"

SCHEMA_VERSION = "1.0-fase1"
MIN_LOG_LINES = 5

DDL = """
CREATE TABLE meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

CREATE TABLE lemmas (
  id INTEGER PRIMARY KEY,
  lemma_raw TEXT NOT NULL,
  lemma_norm TEXT NOT NULL,
  lang TEXT NOT NULL DEFAULT 'en',
  pos_norm TEXT,
  pos_raw TEXT,
  pron TEXT,
  meta_json TEXT
);
CREATE INDEX idx_lemmas_norm ON lemmas(lemma_norm);
CREATE INDEX idx_lemmas_raw ON lemmas(lemma_raw);

CREATE TABLE senses (
  id INTEGER PRIMARY KEY,
  lemma_id INTEGER NOT NULL,
  sense_index INTEGER NOT NULL,
  sense_n TEXT,
  FOREIGN KEY (lemma_id) REFERENCES lemmas(id)
);
CREATE INDEX idx_senses_lemma ON senses(lemma_id);

CREATE TABLE translations (
  id INTEGER PRIMARY KEY,
  sense_id INTEGER NOT NULL,
  form TEXT NOT NULL,
  norm TEXT NOT NULL,
  lang TEXT NOT NULL DEFAULT 'pt',
  weight REAL NOT NULL DEFAULT 1.0,
  confidence REAL NOT NULL DEFAULT 1.0,
  source TEXT NOT NULL,
  FOREIGN KEY (sense_id) REFERENCES senses(id)
);
CREATE INDEX idx_trans_norm ON translations(norm);
CREATE INDEX idx_trans_sense ON translations(sense_id);

CREATE TABLE edges (
  id INTEGER PRIMARY KEY,
  src_lemma_id INTEGER NOT NULL,
  dst_text TEXT NOT NULL,
  dst_norm TEXT NOT NULL,
  type TEXT NOT NULL,
  weight REAL NOT NULL DEFAULT 1.0,
  confidence REAL NOT NULL DEFAULT 1.0,
  meta_json TEXT,
  FOREIGN KEY (src_lemma_id) REFERENCES lemmas(id)
);
CREATE INDEX idx_edges_src ON edges(src_lemma_id);
CREATE INDEX idx_edges_dst_norm ON edges(dst_norm);
CREATE INDEX idx_edges_type ON edges(type);
"""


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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def source_name(tarball: Path) -> str:
    """Deriva nome de source a partir do tarball (sem extensão composta)."""
    s = tarball.name
    for suf in (".src.tar.xz", ".src.tar.gz", ".tar.xz", ".tar.gz", ".tgz", ".zip"):
        if s.endswith(suf):
            return s[: -len(suf)]
    return tarball.stem


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(SQLITE))
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.execute("PRAGMA journal_mode = WAL")
    except sqlite3.DatabaseError as e:
        log(f"[WARN] WAL indisponível ({e}); usando DELETE journal")
        conn.execute("PRAGMA journal_mode = DELETE")
    conn.execute("PRAGMA synchronous = NORMAL")
    return conn


def insert_meta(conn: sqlite3.Connection, items: dict) -> None:
    conn.executemany(
        "INSERT INTO meta(key, value) VALUES (?, ?)",
        [(k, str(v)) for k, v in items.items()],
    )


def parse_args(argv: list[str]) -> dict:
    opts = {
        "input": None, "db": None, "report": None, "baseline": None,
        "tarball": None, "lang_lemma": None, "lang_trans": None,
        "selftest": False, "selftest_baseline": False,
    }
    for a in argv[1:]:
        if a == "--selftest":
            opts["selftest"] = True
        elif a == "--selftest-baseline":
            opts["selftest_baseline"] = True
        elif a.startswith("--input="):
            opts["input"] = a.split("=", 1)[1]
        elif a.startswith("--db="):
            opts["db"] = a.split("=", 1)[1]
        elif a.startswith("--report="):
            opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="):
            opts["baseline"] = a.split("=", 1)[1]
        elif a.startswith("--tarball="):
            opts["tarball"] = a.split("=", 1)[1]
        elif a.startswith("--lang-lemma="):
            opts["lang_lemma"] = a.split("=", 1)[1]
        elif a.startswith("--lang-trans="):
            opts["lang_trans"] = a.split("=", 1)[1]
        else:
            safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts


def resolve_paths(opts: dict) -> None:
    global JSONL_IN, SQLITE, REPORT, BASELINE, TARBALL, LANG_LEMMA, LANG_TRANS
    if opts.get("input"):
        JSONL_IN = Path(opts["input"]).resolve()
    if opts.get("db"):
        SQLITE = Path(opts["db"]).resolve()
    if opts.get("report"):
        REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"):
        BASELINE = Path(opts["baseline"]).resolve()
    if opts.get("tarball"):
        TARBALL = Path(opts["tarball"]).resolve()
    if opts.get("lang_lemma"):
        LANG_LEMMA = opts["lang_lemma"]
    if opts.get("lang_trans"):
        LANG_TRANS = opts["lang_trans"]


def run_build() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists():
        LOG.unlink()

    log("=== Capítulo 3 — Índice SQLite ===")
    log(f"[CONFIG] input={JSONL_IN}")
    log(f"[CONFIG] db={SQLITE}")
    log(f"[CONFIG] report={REPORT}")
    log(f"[CONFIG] baseline={BASELINE}")
    log(f"[CONFIG] tarball={TARBALL}")
    log(f"[CONFIG] lang_lemma={LANG_LEMMA} lang_trans={LANG_TRANS}")

    if not JSONL_IN.exists():
        log(f"[ER] JSONL de entrada ausente: {JSONL_IN}")
        return 1
    log(f"Entrada: {JSONL_IN}")
    log(f"Saída:   {SQLITE}")

    if SQLITE.exists():
        SQLITE.unlink()
        log("[INFO] SQLite antigo removido")

    tarball_hash = sha256_file(TARBALL) if TARBALL.exists() else None
    src_name = source_name(TARBALL)

    conn = connect()
    report = None
    try:
        conn.executescript(DDL)
        conn.commit()
        log("[OK] Schema criado")

        lemma_id = 0
        sense_id = 0
        trans_id = 0
        edge_id = 0
        records_in = 0
        lemmas_count = 0
        senses_count = 0
        translations_count = 0
        edges_count = 0
        lemma_norm_seen = {}  # norm -> set de lemma_raw distintos
        CHUNK = 5000
        batch_lemmas = []
        batch_senses = []
        batch_trans = []
        batch_edges = []

        with open(JSONL_IN, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                records_in += 1
                rec = json.loads(line)
                lemma_norm = rec.get("lemma_norm")
                if lemma_norm is None:
                    continue

                lemma_id += 1
                lemmas_count += 1
                lemma_norm_seen.setdefault(lemma_norm, set()).add(rec.get("lemma", ""))
                batch_lemmas.append((
                    lemma_id, rec.get("lemma", ""), lemma_norm, LANG_LEMMA,
                    rec.get("pos_norm"),
                    rec.get("pos"),
                    rec.get("pron"),
                    None,
                ))

                for s in rec.get("senses", []):
                    sense_id += 1
                    senses_count += 1
                    batch_senses.append((
                        sense_id, lemma_id, s.get("index", 0), s.get("n"),
                    ))
                    trans_list = s.get("translations", [])
                    norm_list = s.get("translations_norm", [])
                    for j, raw_text in enumerate(trans_list):
                        norm_text = norm_list[j] if j < len(norm_list) else None
                        if norm_text is None:
                            continue
                        trans_id += 1
                        translations_count += 1
                        batch_trans.append((
                            trans_id, sense_id, raw_text, norm_text,
                            LANG_TRANS, 1.0, 1.0, src_name,
                        ))
                        edge_id += 1
                        edges_count += 1
                        batch_edges.append((
                            edge_id, lemma_id, raw_text, norm_text,
                            "direct", 1.0, 1.0, None,
                        ))

                if lemmas_count % CHUNK == 0:
                    _flush(conn, batch_lemmas, batch_senses, batch_trans, batch_edges)
                    batch_lemmas.clear(); batch_senses.clear()
                    batch_trans.clear(); batch_edges.clear()

        _flush(conn, batch_lemmas, batch_senses, batch_trans, batch_edges)
        log(f"Registros lidos: {records_in}")
        log(f"lemmas: {lemmas_count}")
        log(f"senses: {senses_count}")
        log(f"translations: {translations_count}")
        log(f"edges: {edges_count}")

        collisions = sum(1 for raws in lemma_norm_seen.values() if len(raws) > 1)
        log(f"Colisões de lemma_norm: {collisions}")
        if collisions > 0:
            log(f"[WARN] collisions_count={collisions} (esperado 0 com P2 + strip_accents por idioma)")

        insert_meta(conn, {
            "schema_version": SCHEMA_VERSION,
            "source_tarball": TARBALL.name,
            "source_name": src_name,
            "source_sha256": tarball_hash or "unavailable",
            "source_bytes": TARBALL.stat().st_size if TARBALL.exists() else 0,
            "built_at": datetime.now(timezone.utc).isoformat(),
            "lemmas_count": lemmas_count,
            "senses_count": senses_count,
            "translations_count": translations_count,
            "edges_count": edges_count,
            "collisions_count": collisions,
            "phase": "fase1",
            "edge_types": "direct",
            "lang_lemma": LANG_LEMMA,
            "lang_trans": LANG_TRANS,
        })
        conn.commit()
        log("[OK] Meta gravada")

        elapsed = time.time() - start
        report = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "elapsed_s": round(elapsed, 3),
            "config": {
                "input": str(JSONL_IN),
                "db": str(SQLITE),
                "report": str(REPORT),
                "baseline": str(BASELINE),
                "tarball": str(TARBALL),
                "lang_lemma": LANG_LEMMA,
                "lang_trans": LANG_TRANS,
            },
            "input": str(JSONL_IN.relative_to(ROOT)),
            "output": str(SQLITE.relative_to(ROOT)),
            "sqlite_bytes": SQLITE.stat().st_size,
            "records_in": records_in,
            "lemmas_count": lemmas_count,
            "senses_count": senses_count,
            "translations_count": translations_count,
            "edges_count": edges_count,
            "collisions_count": collisions,
            "schema_version": SCHEMA_VERSION,
            "source_sha256": tarball_hash,
        }
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        log(f"[OK] Relatório: {REPORT}")

        baseline = {
            "created": datetime.now(timezone.utc).isoformat(),
            "lemmas_count": lemmas_count,
            "senses_count": senses_count,
            "translations_count": translations_count,
            "edges_count": edges_count,
            "collisions_count": collisions,
        }
        if not BASELINE.exists():
            BASELINE.parent.mkdir(parents=True, exist_ok=True)
            BASELINE.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
            log(f"[OK] Baseline criado: {BASELINE}")
        else:
            log(f"[INFO] Baseline existente preservado: {BASELINE}")

    except Exception as e:
        log(f"[ER] Exceção durante build: {type(e).__name__}: {e}")
        try:
            conn.rollback()
        except Exception:
            pass
        return 1
    finally:
        conn.close()

    if report is None:
        log("[ER] report não gerado")
        return 1

    fails = validate_report_schema(report)
    fails += check_sqlite_integrity(SQLITE)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    return 0


def _flush(conn, lemmas, senses, trans, edges):
    if lemmas:
        conn.executemany(
            "INSERT INTO lemmas(id, lemma_raw, lemma_norm, lang, pos_norm, pos_raw, pron, meta_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", lemmas)
    if senses:
        conn.executemany(
            "INSERT INTO senses(id, lemma_id, sense_index, sense_n) "
            "VALUES (?, ?, ?, ?)", senses)
    if trans:
        conn.executemany(
            "INSERT INTO translations(id, sense_id, form, norm, lang, weight, confidence, source) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", trans)
    if edges:
        conn.executemany(
            "INSERT INTO edges(id, src_lemma_id, dst_text, dst_norm, type, weight, confidence, meta_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", edges)
    conn.commit()


def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "input", "output", "sqlite_bytes",
                "records_in", "lemmas_count", "senses_count",
                "translations_count", "edges_count", "collisions_count",
                "schema_version", "source_sha256"}
    for k in required:
        if k not in report:
            fails.append(f"missing key: {k}")
    if report.get("lemmas_count", 0) <= 0:
        fails.append("lemmas_count must be > 0")
    if report.get("edges_count", 0) <= 0:
        fails.append("edges_count must be > 0")
    if report.get("translations_count", 0) != report.get("edges_count", 0):
        fails.append("translations_count != edges_count (fase 1: 1:1)")
    if report.get("collisions_count", 0) < 0:
        fails.append("collisions_count negativo")
    cfg = report.get("config", {})
    if not cfg.get("lang_lemma") or not cfg.get("lang_trans"):
        fails.append("config.lang_lemma/lang_trans ausentes")
    return fails


def check_sqlite_integrity(path: Path) -> list[str]:
    fails = []
    if not path.exists():
        return [f"sqlite missing: {path}"]
    try:
        conn = sqlite3.connect(str(path))
        r = conn.execute("PRAGMA integrity_check").fetchone()
        if r[0] != "ok":
            fails.append(f"integrity_check: {r[0]}")
        for table in ("lemmas", "senses", "translations", "edges", "meta"):
            n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            if n == 0 and table != "meta":
                fails.append(f"table {table} empty")
        conn.close()
    except Exception as e:
        fails.append(f"sqlite open error: {type(e).__name__}: {e}")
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
        return [f"baseline missing: {BASELINE}"]
    try:
        base = json.loads(BASELINE.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"baseline json inválido: {type(e).__name__}: {e}"]
    for k in ("lemmas_count", "senses_count", "translations_count",
              "edges_count", "collisions_count"):
        if base.get(k) != report.get(k):
            fails.append(f"baseline mismatch {k}: {report.get(k)} != {base.get(k)}")
    return fails


def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando index_report.json e SQLite "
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
    fails += check_sqlite_integrity(SQLITE)
    fails += check_log(LOG, MIN_LOG_LINES)
    if baseline:
        fails += check_baseline(report)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    cfg = report.get("config", {})
    safe_print(f"[SELFTEST OK] lemmas={report['lemmas_count']} "
               f"senses={report['senses_count']} "
               f"trans={report['translations_count']} "
               f"edges={report['edges_count']} "
               f"collisions={report['collisions_count']} "
               f"lang={cfg.get('lang_lemma')}/{cfg.get('lang_trans')} "
               f"sqlite={report['sqlite_bytes']}B")
    return 0


def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]:
        return run_selftest(baseline=False)
    if opts["selftest_baseline"]:
        return run_selftest(baseline=True)
    return run_build()


if __name__ == "__main__":
    sys.exit(main())
