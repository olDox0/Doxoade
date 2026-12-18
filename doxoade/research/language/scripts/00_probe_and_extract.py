# -*- coding: utf-8 -*-
# research/language/scripts/00_probe_and_extract.py
"""
Capítulo 0 — Probe & Extract (FreeDict eng-por).
Extrai o tarball, valida UTF-8 byte a byte, detecta BOM/line endings,
amostra o arquivo principal e classifica o formato.
Saída: build/probe_report.json + build/logs/00_probe.log

Modos:
  (sem args)     executa a operação normal
  --selftest     valida o probe_report.json existente, sem re-extrair

Exit codes (ProDeNov §3.0):
  0 = sucesso + self-test + log limpo
  1 = falha operacional
  2 = falha de contrato (self-test ou check_log)
"""
import json
import re
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"

# defaults (eng-por) — podem ser sobrescritos por CLI
DEFAULT_TARBALL = ROOT / "freedict-eng-por-0.3.src.tar.xz"
DEFAULT_SRC_DIR = BUILD / "src" / "eng-por"
DEFAULT_REPORT = BUILD / "probe_report.json"

# resolvidos em main() a partir dos args
TARBALL = DEFAULT_TARBALL
SRC_DIR = DEFAULT_SRC_DIR
REPORT = DEFAULT_REPORT
LOG = LOG_DIR / "00_probe.log"

BOM_UTF8 = b"\xef\xbb\xbf"
VALID_FORMATS = {"xml_tei", "xml_other", "binary", "unknown"}
MIN_LOG_LINES = 5


def safe_print(msg: str) -> None:
    """Imprime sem mojibake em consoles Windows (E09)."""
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


def extract_tarball() -> dict:
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    if not TARBALL.exists():
        return {"ok": False, "mode": "none", "error": f"missing {TARBALL}"}
    try:
        with tarfile.open(TARBALL, "r:xz") as tf:
            members = tf.getnames()
            # E08: filter="data" para compatibilidade com Python 3.14+
            try:
                tf.extractall(SRC_DIR, filter="data")
            except TypeError:
                tf.extractall(SRC_DIR)  # Python < 3.12 sem filter
        return {"ok": True, "mode": "tarfile", "members": members}
    except Exception as e:
        log(f"[WARN] tarfile falhou ({type(e).__name__}: {e}). Tentando Plano B (bsdtar).")
    try:
        r = subprocess.run(
            ["tar", "-xf", str(TARBALL), "-C", str(SRC_DIR)],
            capture_output=True, text=True, timeout=60,
        )
        if r.returncode == 0:
            return {"ok": True, "mode": "bsdtar", "members": None}
        return {"ok": False, "mode": "bsdtar", "error": r.stderr.strip()}
    except Exception as e:
        return {"ok": False, "mode": "bsdtar", "error": f"{type(e).__name__}: {e}"}


def detect_bom(path: Path) -> bool:
    with open(path, "rb") as f:
        return f.read(3) == BOM_UTF8


def detect_line_endings(path: Path) -> dict:
    with open(path, "rb") as f:
        data = f.read()
    crlf = data.count(b"\r\n")
    lf_only = data.count(b"\n") - crlf
    cr_only = data.count(b"\r") - crlf
    return {"crlf": crlf, "lf": lf_only, "cr": cr_only,
            "dominant": "crlf" if crlf >= lf_only and crlf >= cr_only and crlf > 0
                        else ("cr" if cr_only > lf_only and cr_only > 0 else "lf")}


def validate_utf8(path: Path) -> dict:
    try:
        with open(path, "rb") as f:
            data = f.read()
        data.decode("utf-8", errors="strict")
        return {"ok": True, "bytes": len(data)}
    except UnicodeDecodeError as e:
        return {"ok": False, "bytes": None,
                "error": f"{e.reason} at byte {e.start}"}


def classify_format(path: Path) -> tuple[str, list[str]]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return "binary", []
    head = text[:2000]
    sample = head.splitlines()[:50]
    if re.search(r"<TEI\b", head, re.I):
        return "xml_tei", sample
    if re.search(r"<entry\b", head, re.I):
        return "xml_other", sample
    if "\x00" in head:
        return "binary", []
    return "unknown", sample


def walk_files() -> list[Path]:
    return sorted(p for p in SRC_DIR.rglob("*") if p.is_file())


def pick_primary(files: list[Path]) -> Path | None:
    if not files:
        return None
    xml_like = [f for f in files if f.suffix.lower() in {".xml", ".tei", ".dict"}]
    pool = xml_like or files
    return max(pool, key=lambda f: f.stat().st_size)


def validate_report_schema(report: dict) -> list[str]:
    """Self-test: valida invariantes do relatório. Retorna lista de falhas."""
    fails = []
    required = {"timestamp", "source_tarball", "source_bytes",
                "extraction", "files_count", "primary_file",
                "format", "files"}
    for k in required:
        if k not in report:
            fails.append(f"missing key: {k}")
    if "extraction" in report and not isinstance(report["extraction"].get("ok"), bool):
        fails.append("extraction.ok must be bool")
    if report.get("format") not in VALID_FORMATS:
        fails.append(f"format {report.get('format')!r} not in {VALID_FORMATS}")
    if "files" in report:
        if not isinstance(report["files"], list) or len(report["files"]) != report.get("files_count"):
            fails.append("files_count mismatch with len(files)")
        for i, f in enumerate(report["files"]):
            for k in ("path", "size", "bom_utf8", "line_endings", "primary"):
                if k not in f:
                    fails.append(f"files[{i}] missing {k}")
            if not isinstance(f.get("bom_utf8"), bool):
                fails.append(f"files[{i}].bom_utf8 must be bool")
            if "line_endings" in f:
                le = f["line_endings"]
                if le.get("dominant") not in {"crlf", "lf", "cr"}:
                    fails.append(f"files[{i}].line_endings.dominant invalid")
    if report.get("primary_file"):
        prim = [f for f in report.get("files", []) if f.get("primary")]
        if len(prim) != 1:
            fails.append(f"expected exactly 1 primary file, got {len(prim)}")
        elif "utf8" in prim[0] and not isinstance(prim[0]["utf8"].get("ok"), bool):
            fails.append("primary.utf8.ok must be bool")
    return fails


def check_log(log_path: Path, min_lines: int) -> list[str]:
    """Verifica contrato do log. Retorna lista de falhas."""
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
    safe_print("[SELFTEST] Validando probe_report.json e log...")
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
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] format={report['format']} "
               f"files={report['files_count']} primary={report['primary_file']}")
    return 0


def parse_args(argv: list[str]) -> dict:
    """Parser mínimo de --key=valor (Q57: defaults + overrides)."""
    opts = {
        "tarball": None,
        "src": None,
        "report": None,
        "selftest": False,
    }
    for a in argv[1:]:
        if a == "--selftest":
            opts["selftest"] = True
        elif a.startswith("--tarball="):
            opts["tarball"] = a.split("=", 1)[1]
        elif a.startswith("--src="):
            opts["src"] = a.split("=", 1)[1]
        elif a.startswith("--report="):
            opts["report"] = a.split("=", 1)[1]
        else:
            safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts


def resolve_paths(opts: dict) -> None:
    """Resolve TARBALL, SRC_DIR, REPORT a partir de opts (defaults = eng-por)."""
    global TARBALL, SRC_DIR, REPORT
    if opts.get("tarball"):
        TARBALL = Path(opts["tarball"]).resolve()
    if opts.get("src"):
        SRC_DIR = Path(opts["src"]).resolve()
    if opts.get("report"):
        REPORT = Path(opts["report"]).resolve()


def main() -> int:
    opts = parse_args(sys.argv)
    if opts["selftest"]:
        resolve_paths(opts)  # permite --selftest --report=...
        return run_selftest()

    resolve_paths(opts)
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists():
        LOG.unlink()

    log("=== Capítulo 0 — Probe & Extract ===")
    log(f"[CONFIG] tarball={TARBALL}")
    log(f"[CONFIG] src_dir={SRC_DIR}")
    log(f"[CONFIG] report={REPORT}")
    log(f"Fonte: {TARBALL} ({TARBALL.stat().st_size if TARBALL.exists() else 'MISSING'} bytes)")

    extraction = extract_tarball()
    log(f"Extração: ok={extraction['ok']} mode={extraction['mode']}")

    if not extraction["ok"]:
        report = {"status": "extract_failed", "extraction": extraction,
                  "timestamp": datetime.now(timezone.utc).isoformat()}
        REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        log("[ER] Extração falhou.")
        return 1

    files = walk_files()
    log(f"Arquivos extraídos: {len(files)}")

    primary = pick_primary(files)
    file_reports = []
    for f in files:
        rel = str(f.relative_to(SRC_DIR))
        entry = {
            "path": rel,
            "size": f.stat().st_size,
            "bom_utf8": detect_bom(f),
            "line_endings": detect_line_endings(f),
            "primary": (f == primary),
        }
        if f == primary:
            entry["utf8"] = validate_utf8(f)
            entry["format"], entry["sample_lines"] = classify_format(f)
        file_reports.append(entry)

    fmt = next((e["format"] for e in file_reports if e.get("primary")), "unknown")
    log(f"Arquivo principal: {primary.relative_to(SRC_DIR) if primary else 'nenhum'} | formato={fmt}")

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(time.time() - start, 3),
        "source_tarball": TARBALL.name,
        "source_bytes": TARBALL.stat().st_size,
        "extraction": extraction,
        "files_count": len(files),
        "primary_file": str(primary.relative_to(SRC_DIR)) if primary else None,
        "format": fmt,
        "files": file_reports,
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"[OK] Relatório em {REPORT}")

    # --- verificação de contrato pós-execução ---
    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações detectadas:")
        for f in fails:
            safe_print(f"  - {f}")
        return 2

    if fmt == "binary":
        log("[WARN] Formato binário — Capítulo 1 assume Plano C.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
