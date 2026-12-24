# doxoade/research/macrothon_exp/tests/test_extractor.py
"""Teste da Fase 1: extrator AST sobre diff.py sintético."""
from pathlib import Path
import sys

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import extract_file


def main():
    case_path = Path(__file__).parent.parent / "cases" / "simple" / "diff.py"
    output = extract_file(case_path, "doxoade.commands.diff")
    print(output)
    print("\n" + "=" * 60)
    print("CHECKLIST:")
    print("  [ ] MODULE declarado")
    print("  [ ] IMPORTs internos listados")
    print("  [ ] DEF diff com 6 contratos")
    print("  [ ] CALL _run_legacy_audit com 4 contratos")
    print("  [ ] CALL _run_standard_diff com 2 contratos")
    print("  [ ] DEF _run_standard_diff com 2 contratos tipados")
    print("  [ ] DEF _run_legacy_audit com 4 contratos tipados")


if __name__ == "__main__":
    main()
