# -*- coding: utf-8 -*-
# research/language/scripts/05_build_lexical_graph.py
"""
Capítulo 5 (fase 2.2) — Grafo léxico bilíngue.
Constrói build/lexical_graph.sqlite a partir de freedict_eng_por.sqlite e
freedict_por_eng.sqlite.

Modelo:
  nodes: 1 nó por (lemma_norm, lang); entries duplicados são agregados.
  edges: direct (EN↔PT), synonym (mesma língua via tradução compartilhada),
         variant (reservado, fase futura).
  synonym: 1 aresta por par (src, dst); meta_json = {"vias": [...], "n_vias": N};
           weight = n_vias (número de caminhos compartilhados).

Modos:
  (sem args) / --en-db / --pt-db / --out / --report / --baseline
  --max-synonyms=N
  --selftest / --selftest-baseline

Exit codes (ProDeNov §3.0): 0 ok / 1 op / 2 contrato
"""
import json
import sqlite3
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"

DEFAULT_EN_DB = BUILD / "freedict_eng_por.sqlite"
DEFAULT_PT_DB = BUILD / "freedict_por_eng.sqlite"
DEFAULT_OUT = BUILD / "lexical_graph.sqlite"
DEFAULT_REPORT = BUILD / "lexical_graph_report.json"
DEFAULT_BASELINE = BUILD / "baseline_lexical_graph.json"

EN_DB = DEFAULT_EN_DB
PT_DB = DEFAULT_PT_DB
OUT = DEFAULT_OUT
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
LOG = LOG_DIR / "05_build_lexical_graph.log"

MAX_SYNONYMS = 20
SCHEMA_VERSION = "1.0-grafo-fase1"
MIN_LOG_LINES = 5

DDL = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE nodes (
  id INTEGER PRIMARY KEY,
  lemma_norm TEXT NOT NULL,
  lang TEXT NOT NULL,
  lemma_raw TEXT,
  pos_norm TEXT,
  source TEXT NOT NULL
);
CREATE INDEX idx_nodes_norm ON nodes(lemma_norm);
CREATE INDEX idx_nodes_lang ON nodes(lang);
CREATE UNIQUE INDEX idx_nodes_norm_lang ON nodes(lemma_norm, lang);

CREATE TABLE edges (
  id INTEGER PRIMARY KEY,
  src_id INTEGER NOT NULL,
  dst_id INTEGER NOT NULL,
  type TEXT NOT NULL,
  weight REAL NOT NULL DEFAULT 1.0,
  confidence REAL NOT NULL DEFAULT 1.0,
  meta_json TEXT,
  FOREIGN KEY (src_id) REFERENCES nodes(id),
  FOREIGN KEY (dst_id) REFERENCES nodes(id)
);
CREATE INDEX idx_edges_src ON edges(src_id);
CREATE INDEX idx_edges_dst ON edges(dst_id);
CREATE INDEX idx_edges_type ON edges(type);
CREATE UNIQUE INDEX idx_edges_unique ON edges(src_id, dst_id, type);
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


def parse_args(argv: list[str]) -> dict:
    opts = {"en_db": None, "pt_db": None, "out": None, "report": None,
            "baseline": None, "max_synonyms": None,
            "selftest": False, "selftest_baseline": False}
    for a in argv[1:]:
        if a == "--selftest":
            opts["selftest"] = True
        elif a == "--selftest-baseline":
            opts["selftest_baseline"] = True
        elif a.startswith("--en-db="):
            opts["en_db"] = a.split("=", 1)[1]
        elif a.startswith("--pt-db="):
            opts["pt_db"] = a.split("=", 1)[1]
        elif a.startswith("--out="):
            opts["out"] = a.split("=", 1)[1]
        elif a.startswith("--report="):
            opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="):
            opts["baseline"] = a.split("=", 1)[1]
        elif a.startswith("--max-synonyms="):
            opts["max_synonyms"] = a.split("=", 1)[1]
        else:
            safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts


def resolve_paths(opts: dict) -> None:
    global EN_DB, PT_DB, OUT, REPORT, BASELINE, MAX_SYNONYMS
    if opts.get("en_db"):
        EN_DB = Path(opts["en_db"]).resolve()
    if opts.get("pt_db"):
        PT_DB = Path(opts["pt_db"]).resolve()
    if opts.get("out"):
        OUT = Path(opts["out"]).resolve()
    if opts.get("report"):
        REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"):
        BASELINE = Path(opts["baseline"]).resolve()
    if opts.get("max_synonyms"):
        try:
            MAX_SYNONYMS = int(opts["max_synonyms"])
        except ValueError:
            safe_print(f"[WARN] --max-synonyms inválido; usando {MAX_SYNONYMS}")


def read_lemmas(db_path: Path) -> list[dict]:
    if not db_path.exists():
        raise FileNotFoundError(f"SQLite ausente: {db_path}")
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            "SELECT lemma_norm, lemma_raw, pos_norm FROM lemmas ORDER BY id"
        ).fetchall()
        return [{"lemma_norm": r[0], "lemma_raw": r[1], "pos_norm": r[2]}
                for r in rows]
    finally:
        conn.close()


def read_translations(db_path: Path) -> list[tuple]:
    if not db_path.exists():
        return []
    conn = sqlite3.connect(str(db_path))
    try:
        return conn.execute(
            "SELECT e.src_lemma_id, e.dst_norm FROM edges e WHERE e.type='direct'"
        ).fetchall()
    finally:
        conn.close()


def lemma_id_map(db_path: Path) -> dict[int, str]:
    conn = sqlite3.connect(str(db_path))
    try:
        return {r[0]: r[1] for r in conn.execute(
            "SELECT id, lemma_norm FROM lemmas").fetchall()}
    finally:
        conn.close()


def build_graph() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists():
        LOG.unlink()

    log("=== Capítulo 5 — Grafo léxico bilíngue ===")
    log(f"[CONFIG] en_db={EN_DB}")
    log(f"[CONFIG] pt_db={PT_DB}")
    log(f"[CONFIG] out={OUT}")
    log(f"[CONFIG] max_synonyms={MAX_SYNONYMS}")

    if not EN_DB.exists() or not PT_DB.exists():
        log(f"[ER] SQLite ausente: en={EN_DB.exists()} pt={PT_DB.exists()}")
        return 1

    en_lemmas = read_lemmas(EN_DB)
    pt_lemmas = read_lemmas(PT_DB)
    log(f"entries EN lidos: {len(en_lemmas)}")
    log(f"entries PT lidos: {len(pt_lemmas)}")

    en_norm_to_id = {}
    pt_norm_to_id = {}
    nodes = []
    node_id = 0
    en_dups = defaultdict(int)
    pt_dups = defaultdict(int)
    for l in en_lemmas:
        n = l["lemma_norm"]
        if n in en_norm_to_id:
            en_dups[n] += 1
            continue
        node_id += 1
        en_norm_to_id[n] = node_id
        nodes.append((node_id, n, "en", l["lemma_raw"], l["pos_norm"],
                      "freedict-eng-por-0.3"))
    for l in pt_lemmas:
        n = l["lemma_norm"]
        if n in pt_norm_to_id:
            pt_dups[n] += 1
            continue
        node_id += 1
        pt_norm_to_id[n] = node_id
        nodes.append((node_id, n, "pt", l["lemma_raw"], l["pos_norm"],
                      "freedict-por-eng-0.2"))
    log(f"nós (norm×lang): en={len(en_norm_to_id)} pt={len(pt_norm_to_id)} "
        f"total={len(nodes)}")
    if en_dups:
        log(f"[INFO] duplicatas EN agregadas: {dict(en_dups)}")
    if pt_dups:
        log(f"[INFO] duplicatas PT agregadas: {dict(pt_dups)}")

    en_id_to_norm = lemma_id_map(EN_DB)
    pt_id_to_norm = lemma_id_map(PT_DB)

    direct_edges = []
    en_trans_by_norm = defaultdict(set)
    pt_trans_by_norm = defaultdict(set)

    for lid, dst_norm in read_translations(EN_DB):
        norm_en = en_id_to_norm.get(lid)
        node_en = en_norm_to_id.get(norm_en)
        if node_en is None:
            continue
        en_trans_by_norm[dst_norm].add(node_en)
        node_pt = pt_norm_to_id.get(dst_norm)
        if node_pt is not None:
            direct_edges.append((node_en, node_pt))

    for lid, dst_norm in read_translations(PT_DB):
        norm_pt = pt_id_to_norm.get(lid)
        node_pt = pt_norm_to_id.get(norm_pt)
        if node_pt is None:
            continue
        pt_trans_by_norm[dst_norm].add(node_pt)
        node_en = en_norm_to_id.get(dst_norm)
        if node_en is not None:
            direct_edges.append((node_pt, node_en))

    direct_seen = set()
    direct_dedup = []
    for src, dst in direct_edges:
        key = (src, dst)
        if key in direct_seen:
            continue
        direct_seen.add(key)
        direct_dedup.append((src, dst, 1.0, None))
    direct_edges = direct_dedup
    log(f"arestas direct: {len(direct_edges)}")

    # Synonym: agregar vias por par (src, dst).
    syn_pairs = defaultdict(set)  # (src, dst) -> set(via_norm)
    synonym_capped = 0
    for norm_pt, node_ids in en_trans_by_norm.items():
        ids = list(node_ids)
        if len(ids) > MAX_SYNONYMS:
            synonym_capped += 1
            ids = ids[:MAX_SYNONYMS]
        n = len(ids)
        if n < 2:
            continue
        for i in range(n):
            for j in range(i + 1, n):
                syn_pairs[(ids[i], ids[j])].add(norm_pt)
    for norm_en, node_ids in pt_trans_by_norm.items():
        ids = list(node_ids)
        if len(ids) > MAX_SYNONYMS:
            synonym_capped += 1
            ids = ids[:MAX_SYNONYMS]
        n = len(ids)
        if n < 2:
            continue
        for i in range(n):
            for j in range(i + 1, n):
                syn_pairs[(ids[i], ids[j])].add(norm_en)

    synonym_edges = []
    vias_total = 0
    for (src, dst), vias in syn_pairs.items():
        n_vias = len(vias)
        vias_total += n_vias
        synonym_edges.append((
            src, dst,
            float(n_vias),
            json.dumps({"vias": sorted(vias), "n_vias": n_vias}),
        ))
    vias_avg = round(vias_total / max(len(syn_pairs), 1), 2)
    log(f"arestas synonym: {len(synonym_edges)} (pares únicos; "
        f"vias total={vias_total}, média={vias_avg}; cortes={synonym_capped})")

    if OUT.exists():
        OUT.unlink()
    conn = sqlite3.connect(str(OUT))
    try:
        conn.executescript(DDL)
        conn.executemany(
            "INSERT INTO nodes(id, lemma_norm, lang, lemma_raw, pos_norm, source) "
            "VALUES (?, ?, ?, ?, ?, ?)", nodes)
        conn.executemany(
            "INSERT INTO edges(src_id, dst_id, type, weight, confidence, meta_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [(s, d, "direct", w, 1.0, m) for s, d, w, m in direct_edges] +
            [(s, d, "synonym", w, 1.0, m) for s, d, w, m in synonym_edges]
        )
        conn.executemany(
            "INSERT INTO meta(key, value) VALUES (?, ?)",
            [("schema_version", SCHEMA_VERSION),
             ("built_at", datetime.now(timezone.utc).isoformat()),
             ("nodes_count", len(nodes)),
             ("edges_direct", len(direct_edges)),
             ("edges_synonym", len(synonym_edges)),
             ("synonym_vias_total", vias_total),
             ("max_synonyms", MAX_SYNONYMS)])
        conn.commit()
    finally:
        conn.close()

    n_direct = len(direct_edges)
    n_syn = len(synonym_edges)
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "config": {"en_db": str(EN_DB), "pt_db": str(PT_DB),
                   "out": str(OUT), "report": str(REPORT),
                   "baseline": str(BASELINE), "max_synonyms": MAX_SYNONYMS},
        "entries_en": len(en_lemmas),
        "entries_pt": len(pt_lemmas),
        "nodes_en": len(en_norm_to_id),
        "nodes_pt": len(pt_norm_to_id),
        "nodes_total": len(nodes),
        "edges_direct": n_direct,
        "edges_synonym": n_syn,
        "edges_variant": 0,
        "edges_total": n_direct + n_syn,
        "synonym_capped_norms": synonym_capped,
        "synonym_vias_total": vias_total,
        "synonym_vias_avg": vias_avg,
        "en_dups_aggregated": dict(en_dups),
        "pt_dups_aggregated": dict(pt_dups),
        "schema_version": SCHEMA_VERSION,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False),
                      encoding="utf-8")

    baseline_data = {
        "created": datetime.now(timezone.utc).isoformat(),
        "nodes_en": len(en_norm_to_id),
        "nodes_pt": len(pt_norm_to_id),
        "nodes_total": len(nodes),
        "edges_direct": n_direct,
        "edges_synonym": n_syn,
        "edges_total": n_direct + n_syn,
        "synonym_vias_total": vias_total,
    }
    if not BASELINE.exists():
        BASELINE.write_text(json.dumps(baseline_data, indent=2), encoding="utf-8")
        log(f"[OK] Baseline criado: {BASELINE}")
    else:
        log(f"[INFO] Baseline existente preservado: {BASELINE}")

    log(f"nós: {len(nodes)} | direct: {n_direct} | synonym: {n_syn} | "
        f"vias_total: {vias_total}")
    log(f"[OK] Relatório: {REPORT}")
    log(f"[OK] Grafo: {OUT}")

    fails = validate_report_schema(report)
    fails += check_sqlite_integrity(OUT)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    return 0


def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "nodes_en", "nodes_pt", "nodes_total",
                "edges_direct", "edges_synonym", "edges_variant",
                "edges_total", "synonym_vias_total", "synonym_vias_avg",
                "schema_version"}
    for k in required:
        if k not in report:
            fails.append(f"missing key: {k}")
    if report.get("nodes_total", 0) <= 0:
        fails.append("nodes_total must be > 0")
    if report.get("edges_total", 0) <= 0:
        fails.append("edges_total must be > 0")
    if report.get("edges_total") != report.get("edges_direct", 0) + \
                                 report.get("edges_synonym", 0) + \
                                 report.get("edges_variant", 0):
        fails.append("edges_total inconsistent")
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
        for table in ("nodes", "edges", "meta"):
            n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            if n == 0:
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
    for k in ("nodes_en", "nodes_pt", "nodes_total",
              "edges_direct", "edges_synonym", "edges_total",
              "synonym_vias_total"):
        if base.get(k) != report.get(k):
            fails.append(f"baseline mismatch {k}: {report.get(k)} != {base.get(k)}")
    return fails


def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando lexical_graph_report.json e SQLite "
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
    fails += check_sqlite_integrity(OUT)
    fails += check_log(LOG, MIN_LOG_LINES)
    if baseline:
        fails += check_baseline(report)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] nodes={report['nodes_total']} "
               f"direct={report['edges_direct']} "
               f"synonym={report['edges_synonym']} "
               f"vias={report['synonym_vias_total']} "
               f"total={report['edges_total']}")
    return 0


def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]:
        return run_selftest(baseline=False)
    if opts["selftest_baseline"]:
        return run_selftest(baseline=True)
    return build_graph()


if __name__ == "__main__":
    sys.exit(main())
