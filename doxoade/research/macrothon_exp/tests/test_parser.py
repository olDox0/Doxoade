# doxoade/research/macrothon_exp/tests/test_parser.py
"""Teste da Fase 2: parser DSL e validação de round-trip."""
from pathlib import Path
import sys

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import extract_file
from parser import parse_macrothon


def test_roundtrip_diff():
    """Testa round-trip: AST → .macrothon → estrutura → comparação."""
    print("=" * 60)
    print("TESTE: Round-trip diff.py")
    print("=" * 60)
    
    # 1. Extrai do Python
    diff_path = Path("C:/Users/Victor Alexandre/Documents/doxoade_proj/doxoade/doxoade/commands/diff.py")
    macrothon_text = extract_file(diff_path, "doxoade.commands.diff")
    
    print("\n[1] .macrothon gerado:")
    print(macrothon_text[:500] + "...\n")
    
    # 2. Parseia o .macrothon
    model = parse_macrothon(macrothon_text)
    
    print("[2] Estrutura parseada:")
    print(f"  MODULE: {model.module_name}")
    print(f"  IMPORTS: {len(model.imports)}")
    print(f"  FUNCTIONS: {len(model.functions)}")
    
    for func in model.functions:
        print(f"\n  DEF {func.name}")
        print(f"    Contratos: {len(func.contracts)}")
        print(f"    Calls: {len(func.calls)}")
        print(f"    Local imports: {len(func.local_imports)}")
    
    # 3. Validações básicas
    print("\n[3] Validações:")
    checks = [
        ("MODULE declarado", model.module_name == "doxoade.commands.diff"),
        ("3 funções", len(model.functions) == 3),
        ("diff tem 6 contratos", len(model.functions[0].contracts) == 6),
        ("diff tem 2 CALLs internos", sum(1 for c in model.functions[0].calls if not c.is_external) == 2),
        ("_run_legacy_audit tem imports lazy", len(model.functions[2].local_imports) > 0),
    ]
    
    for name, passed in checks:
        status = "✔" if passed else "✘"
        print(f"  {status} {name}")
    
    print("\n" + "=" * 60)


def test_roundtrip_check():
    """Testa round-trip com caso complexo."""
    print("\n" + "=" * 60)
    print("TESTE: Round-trip check.py (caso complexo)")
    print("=" * 60)
    
    check_path = Path("C:/Users/Victor Alexandre/Documents/doxoade_proj/doxoade/doxoade/commands/check.py")
    macrothon_text = extract_file(check_path, "doxoade.commands.check")
    
    model = parse_macrothon(macrothon_text)
    
    print(f"\nMODULE: {model.module_name}")
    print(f"IMPORTS: {len(model.imports)}")
    print(f"FUNCTIONS: {len(model.functions)}")
    
    # Função hub 'check'
    check_func = next((f for f in model.functions if f.name == "check"), None)
    if check_func:
        print(f"\n[hub 'check']")
        print(f"  Contratos: {len(check_func.contracts)}")
        print(f"  Calls: {len(check_func.calls)}")
        print(f"  Local imports: {len(check_func.local_imports)}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    test_roundtrip_diff()
    test_roundtrip_check()
