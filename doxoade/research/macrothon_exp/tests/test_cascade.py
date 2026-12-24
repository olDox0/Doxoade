"""Teste da Fase 5: análise de cascata com violações conhecidas."""
from pathlib import Path
import sys
import tempfile

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from cascade import analyze_cascade


def test_cascade_violations():
    """Testa análise de cascata com violações de chamada."""
    print("=" * 60)
    print("TESTE: Análise de cascata com violações")
    print("=" * 60)
    
    # DSL com violações de cascata
    macrothon_code = '''MODULE test.module

DEF caller_func
    CONTRACT path, revision_hash
    RETURN None
    
    CALL target_func
        CONTRACT rel_path, revision, extra_param

DEF target_func
    CONTRACT rel_path: str, revision: str, expected_param: str
    RETURN None
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        macrothon_file = tmp_path / "test.macrothon"
        macrothon_file.write_text(macrothon_code, encoding='utf-8')
        
        report = analyze_cascade(macrothon_file)
        
        print("\n" + report.render())
        
        # Validações esperadas
        print("\n[VIOLAÇÕES ESPERADAS]")
        expected = [
            ("call_extra", "caller_func", "target_func", "CALL passa 'extra_param' mas DEF não aceita"),
            ("call_missing", "caller_func", "target_func", "DEF espera 'expected_param' mas CALL não passa"),
        ]
        
        for vtype, caller, callee, detail in expected:
            found = any(
                v.type == vtype and v.caller == caller and v.callee == callee and detail in v.detail
                for v in report.violations
            )
            status = "✔" if found else "✘"
            print(f"  {status} {vtype}: {caller} → {callee}")
        
        print("\n" + "=" * 60)
        return report.has_errors()


def test_cascade_type_mismatch():
    """Testa análise de cascata com incompatibilidade de tipos."""
    print("\n" + "=" * 60)
    print("TESTE: Análise de cascata com type mismatch")
    print("=" * 60)
    
    macrothon_code = '''MODULE test.module

DEF caller_func
    CONTRACT path
    RETURN None
    
    CALL target_func
        CONTRACT rel_path: int

DEF target_func
    CONTRACT rel_path: str
    RETURN None
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        macrothon_file = tmp_path / "test.macrothon"
        macrothon_file.write_text(macrothon_code, encoding='utf-8')
        
        report = analyze_cascade(macrothon_file)
        
        print("\n" + report.render())
        
        found = any(
            v.type == 'call_type_mismatch' and 'rel_path' in v.detail
            for v in report.violations
        )
        status = "✔" if found else "✘"
        print(f"\n{status} call_type_mismatch detectado")
        
        print("\n" + "=" * 60)
        return report.has_errors()


def test_cascade_clean():
    """Testa análise de cascata sem violações."""
    print("\n" + "=" * 60)
    print("TESTE: Análise de cascata limpa (sem violações)")
    print("=" * 60)
    
    macrothon_code = '''MODULE test.module

DEF caller_func
    CONTRACT path, revision_hash
    RETURN None
    
    CALL target_func
        CONTRACT rel_path, revision

DEF target_func
    CONTRACT rel_path: str, revision: str
    RETURN None
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        macrothon_file = tmp_path / "test.macrothon"
        macrothon_file.write_text(macrothon_code, encoding='utf-8')
        
        report = analyze_cascade(macrothon_file)
        
        print("\n" + report.render())
        
        has_errors = report.has_errors()
        status = "✘" if has_errors else "✔"
        print(f"\n{status} Análise {'FALHOU' if has_errors else 'PASSOU'}")
        
        print("\n" + "=" * 60)
        return not has_errors


def test_cascade_real_diff():
    """Testa análise de cascata no diff.py real."""
    print("\n" + "=" * 60)
    print("TESTE: Análise de cascata em diff.macrothon real")
    print("=" * 60)
    
    # Gera diff.macrothon a partir do código real
    from extractor import extract_file
    
    diff_path = Path("C:/Users/Victor Alexandre/Documents/doxoade_proj/doxoade/doxoade/commands/diff.py")
    macrothon_text = extract_file(diff_path, "doxoade.commands.diff")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        macrothon_file = tmp_path / "diff.macrothon"
        macrothon_file.write_text(macrothon_text, encoding='utf-8')
        
        report = analyze_cascade(macrothon_file)
        
        print("\n" + report.render())
        
        print("\n[ANÁLISE]")
        if report.has_errors():
            print("  ⚠ Violações detectadas no código real!")
            print("  Isso indica que o DSL pode ser útil para detectar bugs.")
        else:
            print("  ✔ Código real está consistente internamente.")
        
        print("\n" + "=" * 60)
        return not report.has_errors()


if __name__ == "__main__":
    test1 = test_cascade_violations()
    test2 = test_cascade_type_mismatch()
    test3 = test_cascade_clean()
    test4 = test_cascade_real_diff()
    
    print("\n" + "=" * 60)
    print("RESUMO FINAL")
    print("=" * 60)
    print(f"  Violações de chamada: {'✔ Detectou' if test1 else '✘ Falhou'}")
    print(f"  Type mismatch: {'✔ Detectou' if test2 else '✘ Falhou'}")
    print(f"  DSL limpo: {'✔ Passou' if test3 else '✘ Falhou'}")
    print(f"  Código real: {'✔ Consistente' if test4 else '⚠ Inconsistente'}")
    print("=" * 60)
