# -*- coding: utf-8 -*-
"""
Teste direto do Classificador ML para SyntaxError.
"""
import sys
sys.path.insert(0, '.')

from doxoade.rescue_ml import find_remedy_ml

# Testar com a mensagem exata do traceback
error_msg = "invalid syntax"
error_type = "SyntaxError"

print(f"\n[TESTE] Buscando remédio para: {error_type}: {error_msg}")
print("-" * 60)

result = find_remedy_ml(error_msg, error_type, threshold=0.35)

if result["found"]:
    print(f"✅ Match encontrado!")
    print(f"   Categoria: {result['category']}")
    print(f"   Diagnóstico: {result['diagnosis']}")
    print(f"   Sugestão: {result['suggestion']}")
    print(f"   Confiança: {result['confidence']:.1%}")
else:
    print("❌ Nenhum match encontrado pelo ML.")
    print("   → Caindo no fallback _LAUDOS...")
    
    from doxoade.rescue_ml import get_diagnosis_legacy
    laudo, desc = get_diagnosis_legacy(error_type)
    print(f"   Laudo: {laudo}")
    print(f"   Descrição: {desc}")

print("\n[OK] Teste concluído.\n")