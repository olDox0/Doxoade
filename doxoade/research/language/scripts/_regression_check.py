# -*- coding: utf-8 -*-
# research/language/scripts/_regression_check.py
"""
Sonda de regressão cruzada (F2.B) — roda todos os selftests e selftest-baselines
de todos os caps em todos os idiomas, em sequência, e reporta falhas.

Não grava nada. Só invoca os scripts e captura exit codes.

Uso: python scripts/_regression_check.py
Exit: 0 se tudo ok, 1 se qualquer falha.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
PY = sys.executable

CASES = [
    # (label, script, args)
    # Cap 0 — eng-por e por-eng
    ("cap0 eng-por selftest", "00_probe_and_extract.py",
     ["--selftest"]),
    ("cap0 por-eng selftest", "00_probe_and_extract.py",
     ["--report=build/probe_report_por_eng.json", "--selftest"]),
    # Cap 1 — eng-por e por-eng
    ("cap1 eng-por selftest", "01_parse_source.py", ["--selftest"]),
    ("cap1 por-eng selftest", "01_parse_source.py",
     ["--src=build/src/por-eng", "--jsonl=build/records_por_eng.jsonl",
      "--report=build/extraction_report_por_eng.json", "--selftest"]),
    # Cap 2 — eng-por e por-eng
    ("cap2 eng-por selftest", "02_normalize.py", ["--selftest"]),
    ("cap2 eng-por selftest-baseline", "02_normalize.py", ["--selftest-baseline"]),
    ("cap2 por-eng selftest", "02_normalize.py",
     ["--input=build/records_por_eng.jsonl",
      "--output=build/records_normalized_por_eng.jsonl",
      "--report=build/normalize_report_por_eng.json",
      "--baseline=build/baseline_por_eng.json",
      "--strip-accents-lemma=false", "--selftest"]),
    ("cap2 por-eng selftest-baseline", "02_normalize.py",
     ["--input=build/records_por_eng.jsonl",
      "--output=build/records_normalized_por_eng.jsonl",
      "--report=build/normalize_report_por_eng.json",
      "--baseline=build/baseline_por_eng.json",
      "--strip-accents-lemma=false", "--selftest-baseline"]),
    # Cap 3 — eng-por e por-eng
    ("cap3 eng-por selftest", "03_build_index.py", ["--selftest"]),
    ("cap3 eng-por selftest-baseline", "03_build_index.py", ["--selftest-baseline"]),
    ("cap3 por-eng selftest", "03_build_index.py",
     ["--input=build/records_normalized_por_eng.jsonl",
      "--db=build/freedict_por_eng.sqlite",
      "--report=build/index_report_por_eng.json",
      "--baseline=build/baseline_index_por_eng.json",
      "--tarball=freedict-por-eng-0.2.src.tar.xz",
      "--lang-lemma=pt", "--lang-trans=en", "--selftest"]),
    ("cap3 por-eng selftest-baseline", "03_build_index.py",
     ["--input=build/records_normalized_por_eng.jsonl",
      "--db=build/freedict_por_eng.sqlite",
      "--report=build/index_report_por_eng.json",
      "--baseline=build/baseline_index_por_eng.json",
      "--tarball=freedict-por-eng-0.2.src.tar.xz",
      "--lang-lemma=pt", "--lang-trans=en", "--selftest-baseline"]),
    # Cap 4 — eng-por e por-eng
    ("cap4 eng-por selftest", "04_validate_anchors.py", ["--selftest"]),
    ("cap4 eng-por selftest-baseline", "04_validate_anchors.py", ["--selftest-baseline"]),
    ("cap4 por-eng selftest", "04_validate_anchors.py",
     ["--db=build/freedict_por_eng.sqlite",
      "--anchors=scripts/anchors_pt.json",
      "--report=build/anchors_report_por_eng.json",
      "--baseline=build/baseline_anchors_por_eng.json", "--selftest"]),
    ("cap4 por-eng selftest-baseline", "04_validate_anchors.py",
     ["--db=build/freedict_por_eng.sqlite",
      "--anchors=scripts/anchors_pt.json",
      "--report=build/anchors_report_por_eng.json",
      "--baseline=build/baseline_anchors_por_eng.json",
      "--selftest-baseline"]),
]


def run_case(label: str, script: str, args: list[str]) -> tuple[str, int, str, str]:
    cmd = [PY, str(SCRIPTS / script)] + args
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    return label, r.returncode, r.stdout, r.stderr


def main() -> int:
    print(f"== Regressão cruzada — {len(CASES)} casos ==")
    fails = []
    for label, script, args in CASES:
        _, code, stdout, stderr = run_case(label, script, args)
        status = "OK" if code == 0 else f"FAIL(exit={code})"
        print(f"  [{status}] {label}")
        if code != 0:
            fails.append((label, code, stdout, stderr))
    print()
    if fails:
        print(f"[FAIL] {len(fails)}/{len(CASES)} falharam:")
        for label, code, stdout, stderr in fails:
            print(f"\n--- {label} (exit={code}) ---")
            if stdout.strip():
                print("[stdout]")
                print(stdout)
            if stderr.strip():
                print("[stderr]")
                print(stderr)
        return 1
    print(f"[OK] {len(CASES)}/{len(CASES)} passaram")
    return 0


if __name__ == "__main__":
    sys.exit(main())
