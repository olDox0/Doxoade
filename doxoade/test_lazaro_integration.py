#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste de Integração: Lázaro Bug Assistant v3.2 + rescue.py

Valida que o sistema de crash handler funciona corretamente com o novo motor ML.
"""

import sys
import os

# Garante que o caminho do projeto esteja no sys.path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

def test_find_remedy_ml():
    """Testa a função find_remedy_ml do rescue_ml.py"""
    print("\n[TESTE 1] find_remedy_ml()")
    print("-" * 70)
    
    from doxoade.rescue_ml import find_remedy_ml
    
    # Teste 1: Erro de import
    result = find_remedy_ml("ModuleNotFoundError: No module named 'requests'", "ModuleNotFoundError")
    print(f"  Query: 'ModuleNotFoundError: No module named 'requests''")
    print(f"  → found: {result.get('found')}")
    print(f"  → category: {result.get('category')}")
    print(f"  → confidence: {result.get('confidence'):.2f}")
    print(f"  → related_commands: {result.get('related_commands', [])[:3]}")
    assert result.get('found') == True
    assert result.get('category') == 'IMPORT'
    print("  ✅ Teste 1 passou\n")
    
    # Teste 2: Erro de sintaxe
    result = find_remedy_ml("SyntaxError: invalid syntax at line 10", "SyntaxError")
    print(f"  Query: 'SyntaxError: invalid syntax at line 10'")
    print(f"  → found: {result.get('found')}")
    print(f"  → category: {result.get('category')}")
    print(f"  → confidence: {result.get('confidence'):.2f}")
    assert result.get('found') == True
    assert result.get('category') == 'SYNTAX'
    print("  ✅ Teste 2 passou\n")
    
    # Teste 3: Erro desconhecido
    result = find_remedy_ml("Erro completamente desconhecido", "UnknownError")
    print(f"  Query: 'Erro completamente desconhecido'")
    print(f"  → found: {result.get('found')}")
    print(f"  → category: {result.get('category')}")
    print(f"  → confidence: {result.get('confidence'):.2f}")
    # Pode ou não encontrar, mas não deve crashar
    print("  ✅ Teste 3 passou (não crashou)\n")

def test_get_related_commands():
    """Testa a função get_related_commands()"""
    print("\n[TESTE 2] get_related_commands()")
    print("-" * 70)
    
    from doxoade.rescue_ml import get_related_commands
    
    commands = get_related_commands("ModuleNotFoundError: No module named 'requests'", "ModuleNotFoundError")
    print(f"  Query: 'ModuleNotFoundError: No module named 'requests''")
    print(f"  → Comandos sugeridos: {commands}")
    assert len(commands) > 0
    assert any('check' in cmd or 'install' in cmd for cmd in commands)
    print("  ✅ Teste passou\n")

def test_get_diagnosis_legacy():
    """Testa a função get_diagnosis_legacy() (fallback)"""
    print("\n[TESTE 3] get_diagnosis_legacy()")
    print("-" * 70)
    
    from doxoade.rescue_ml import get_diagnosis_legacy
    
    laudo, diagnostico = get_diagnosis_legacy("ModuleNotFoundError")
    print(f"  Error type: 'ModuleNotFoundError'")
    print(f"  → Laudo: {laudo}")
    print(f"  → Diagnóstico: {diagnostico}")
    assert laudo == 'Falha de Suprimentos'
    print("  ✅ Teste passou\n")

def test_rescue_py_integration():
    """Testa que rescue.py pode importar e usar o novo motor ML"""
    print("\n[TESTE 4] Integração com rescue.py")
    print("-" * 70)
    
    # Simula o que rescue.py faz em _render_tactical_dossier
    from doxoade.rescue_ml import find_remedy_ml, get_diagnosis_legacy
    
    error_msg = "ModuleNotFoundError: No module named 'requests'"
    error_type = "ModuleNotFoundError"
    
    ml_remedy = find_remedy_ml(error_msg, error_type, threshold=0.35)
    
    if ml_remedy["found"]:
        laudo = ml_remedy["category"]
        diagnostico = ml_remedy["diagnosis"]
        sugestao = ml_remedy["suggestion"]
        comandos = ml_remedy.get("related_commands", [])
    else:
        laudo, diagnostico = get_diagnosis_legacy(error_type)
        sugestao = None
        comandos = []
    
    print(f"  Query: '{error_msg}'")
    print(f"  → Laudo: {laudo}")
    print(f"  → Diagnóstico: {diagnostico}")
    print(f"  → Sugestão: {sugestao}")
    print(f"  → Comandos: {comandos}")
    
    assert laudo == 'IMPORT'
    assert len(comandos) > 0
    print("  ✅ Teste passou\n")

def main():
    print("=" * 70)
    print("[INFO] Teste de Integração: Lázaro Bug Assistant v3.2 + rescue.py")
    print("=" * 70)
    
    try:
        test_find_remedy_ml()
        test_get_related_commands()
        test_get_diagnosis_legacy()
        test_rescue_py_integration()
        
        print("=" * 70)
        print("✅ Todos os testes de integração passaram!")
        print("=" * 70)
        print("\n[INFO] O sistema de crash handler está pronto para uso.")
        print("[INFO] Quando ocorrer um crash, o Lázaro v3.2 será acionado automaticamente.")
        print("[INFO] Ele fornecerá:")
        print("  - Diagnóstico preciso (4 camadas híbridas)")
        print("  - Snippet de correção (se disponível)")
        print("  - Comandos sugeridos (ranqueados por frequência)")
        print("  - Contexto do projeto (se bug do BugsinPy)")
        print()
        
    except Exception as e:
        print(f"\n❌ Erro nos testes: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
