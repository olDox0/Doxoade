# doxoade/research/macrothon_exp/tests/test_validator.py
"""Teste da Fase 4: validador com violações artificiais."""
from pathlib import Path
import sys
import tempfile

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from validator import validate


def create_test_files():
    """Cria arquivos de teste com violações conhecidas."""
    
    # Python real (base)
    python_code = '''
def diff(path, revision_hash, show_legacy):
    """Função real com 3 parâmetros."""
    _run_standard_diff(path, revision_hash)

def _run_standard_diff(rel_path: str, revision: str):
    """Função folha."""
    pass
'''
    
    # DSL com violações
    macrothon_code = '''MODULE test.module

DEF diff
    CONTRACT path, revision_hash, show_legacy, extra_param
    RETURN None
    
    CALL _run_standard_diff
        CONTRACT rel_path, revision
    
    CALL _nonexistent_function
        CONTRACT arg0

DEF _run_standard_diff
    CONTRACT rel_path: int, revision: str
    RETURN None

DEF _orphan_function
    CONTRACT arg0
    RETURN None
'''
    
    return python_code, macrothon_code


def test_validation():
    """Testa validador com violações conhecidas."""
    print("=" * 60)
    print("TESTE: Validador com violações artificiais")
    print("=" * 60)
    
    python_code, macrothon_code = create_test_files()
    
    # Cria arquivos temporários
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        python_file = tmp_path / "test.py"
        python_file.write_text(python_code, encoding='utf-8')
        
        macrothon_file = tmp_path / "test.macrothon"
        macrothon_file.write_text(macrothon_code, encoding='utf-8')
        
        # Executa validação
        report = validate(macrothon_file, python_file)
        
        print("\n" + report.render())
        
        # Validações esperadas (com nomenclatura corrigida)
        print("\n[VIOLAÇÕES ESPERADAS]")
        expected = [
            ("extra_in_dsl", "diff", "Parâmetro 'extra_param' no DSL mas não na assinatura real"),
            ("invalid_call", "diff", "CALL para '_nonexistent_function' mas função não existe no módulo"),
            ("type_mismatch", "_run_standard_diff", "Tipo de 'rel_path' diverge"),
            ("extra_in_dsl", "_orphan_function", "Função definida no DSL mas não existe no código"),
        ]
        
        for vtype, func, detail in expected:
            found = any(
                v.type == vtype and v.function == func and detail in v.detail
                for v in report.violations
            )
            status = "✔" if found else "✘"
            print(f"  {status} {vtype} em {func}")
        
        print("\n" + "=" * 60)
        
        # Retorna status para CI
        return report.has_errors()


def test_clean_validation():
    """Testa validador com DSL correto."""
    print("\n" + "=" * 60)
    print("TESTE: Validador com DSL correto (sem violações)")
    print("=" * 60)
    
    python_code = '''
def diff(path, revision_hash):
    _run_standard_diff(path, revision_hash)

def _run_standard_diff(rel_path: str, revision: str):
    pass
'''
    
    macrothon_code = '''MODULE test.module

DEF diff
    CONTRACT path, revision_hash
    RETURN None
    
    CALL _run_standard_diff
        CONTRACT rel_path, revision

DEF _run_standard_diff
    CONTRACT rel_path: str, revision: str
    RETURN None
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        python_file = tmp_path / "test.py"
        python_file.write_text(python_code, encoding='utf-8')
        
        macrothon_file = tmp_path / "test.macrothon"
        macrothon_file.write_text(macrothon_code, encoding='utf-8')
        
        report = validate(macrothon_file, python_file)
        
        print("\n" + report.render())
        
        has_errors = report.has_errors()
        status = "✘" if has_errors else "✔"
        print(f"\n{status} Validação {'FALHOU' if has_errors else 'PASSOU'}")
        
        print("\n" + "=" * 60)
        
        return not has_errors


if __name__ == "__main__":
    test1 = test_validation()
    test2 = test_clean_validation()
    
    print("\n" + "=" * 60)
    print("RESUMO FINAL")
    print("=" * 60)
    print(f"  Teste com violações: {'✔ Detectou' if test1 else '✘ Falhou'}")
    print(f"  Teste sem violações: {'✔ Passou' if test2 else '✘ Falhou'}")
    print("=" * 60)
