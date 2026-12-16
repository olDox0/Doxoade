# doxoade/test_rescue_ml.py
"""
Self-test do classificador híbrido ML integrado ao Lázaro.
Objetivo: Validar se o motor ML está operacional antes de usar em produção.
"""
import sys
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

def test_import():
    """Teste 1: Verificar se rescue_ml.py existe e pode ser importado."""
    print("\n[TESTE 1] Importando rescue_ml...")
    try:
        from doxoade.rescue_ml import get_diagnosis_hybrid, get_diagnosis_legacy
        print("  ✅ Import OK")
        return True
    except ImportError as e:
        print(f"  ❌ Import falhou: {e}")
        print("  → Verifique se doxoade/doxoade/rescue_ml.py existe")
        return False

def test_hybrid_classifier():
    """Teste 2: Testar classificador híbrido com erros conhecidos."""
    print("\n[TESTE 2] Testando classificador híbrido...")
    try:
        from doxoade.rescue_ml import get_diagnosis_hybrid
        
        test_cases = [
            ("ModuleNotFoundError: No module named 'doxcolors'", "IMPORT"),
            ("KeyError: 'invalid_key'", "CONTRACT"),
            ("'colorama.Style' imported but unused", "DEADCODE"),
            ("local variable 'x' is assigned to but never used", "STYLE"),
            ("undefined name 'calcular_total'", "RUNTIME-RISK"),
            ("SyntaxError: invalid syntax", "SYNTAX"),
        ]
        
        correct = 0
        for error_msg, expected_cat in test_cases:
            laudo, diagnostico, sugestao = get_diagnosis_hybrid(error_msg)
            match = "✓" if laudo == expected_cat else "✗"
            if laudo == expected_cat:
                correct += 1
            print(f"  {match} {error_msg[:50]:<50} → {laudo:<15} (esperado: {expected_cat})")
        
        accuracy = correct / len(test_cases)
        print(f"\n  Acurácia: {accuracy*100:.1f}% ({correct}/{len(test_cases)})")
        
        if accuracy >= 0.8:
            print("  ✅ Classificador funcional")
            return True
        else:
            print("  ⚠️  Acurácia abaixo do esperado")
            return False
            
    except Exception as e:
        print(f"  ❌ Erro ao testar classificador: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_legacy_fallback():
    """Teste 3: Testar fallback para _LAUDOS hardcoded."""
    print("\n[TESTE 3] Testando fallback _LAUDOS...")
    try:
        from doxoade.rescue_ml import get_diagnosis_legacy
        
        laudo, desc = get_diagnosis_legacy("ModuleNotFoundError")
        if laudo == "Falha de Suprimentos":
            print(f"  ✅ Fallback OK: {laudo}")
            return True
        else:
            print(f"  ❌ Fallback inesperado: {laudo}")
            return False
            
    except Exception as e:
        print(f"  ❌ Erro ao testar fallback: {e}")
        return False

def main():
    print("=" * 70)
    print("🧪 SELF-TEST: Classificador Híbrido ML no Lázaro")
    print("=" * 70)
    
    results = []
    results.append(("Import", test_import()))
    
    if results[0][1]:  # Só testa os próximos se o import funcionou
        results.append(("Classificador", test_hybrid_classifier()))
        results.append(("Fallback", test_legacy_fallback()))
    
    print("\n" + "=" * 70)
    print("📊 RESUMO")
    print("=" * 70)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} {name}")
    
    all_passed = all(passed for _, passed in results)
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✅ TODOS OS TESTES PASSARAM")
        print("O classificador híbrido está pronto para uso em produção.")
    else:
        print("❌ ALGUNS TESTES FALHARAM")
        print("Verifique os erros acima e corrija antes de usar em produção.")
    print("=" * 70)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
