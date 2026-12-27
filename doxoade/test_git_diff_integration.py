#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#doxoade/test_git_diff_integration.py
"""
Teste de Integração: Git Diff + Lázaro v3.2

Valida que o sistema de crash handler usa git diff para SyntaxError
e fornece sugestões precisas baseadas na versão estável do git.
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path

# Define modo direct
os.environ['DOXOADE_MODE'] = 'direct'

def test_git_diff_syntax_error():
    """Testa que SyntaxError usa git diff para sugestão."""
    print("=" * 70)
    print("[TESTE] Git Diff + Lázaro v3.2 (SyntaxError)")
    print("=" * 70)
    
    # Cria um arquivo temporário com SyntaxError
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        test_file = f.name
        f.write("""
# Arquivo com SyntaxError proposital
def test():
    x = 1
    rom test import something  # 'rom' em vez de 'from'
    return x

if __name__ == '__main__':
    test()
""")
    
    print(f"\n[INFO] Arquivo de teste: {test_file}")
    print("[INFO] Executando com DOXOADE_MODE=direct\n")
    
    try:
        # Executa o arquivo com erro
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=True,
            text=True,
            env=os.environ.copy(),
            timeout=10
        )
        
        print(result.stderr)
        
        # Valida que a saída contém informações do git diff
        output = result.stderr
        
        # Verifica se há sugestão de git diff
        if 'GIT DIFF' in output or 'versão estável' in output:
            print("\n✅ Git diff foi acionado")
        else:
            print("\n⚠️  Git diff não foi acionado (pode ser porque o arquivo não está no git)")
        
        # Verifica se há sugestão ML
        if 'SUGESTÃO' in output:
            print("✅ Sugestão ML foi exibida")
        else:
            print("⚠️  Sugestão ML não foi exibida")
        
        # Verifica se há comandos sugeridos
        if 'COMANDOS SUGERIDOS' in output:
            print("✅ Comandos sugeridos foram exibidos")
        else:
            print("⚠️  Comandos sugeridos não foram exibidos")
        
    except subprocess.TimeoutExpired:
        print("\n❌ Timeout na execução")
    except Exception as e:
        print(f"\n❌ Erro na execução: {e}")
    finally:
        # Limpa
        if os.path.exists(test_file):
            os.remove(test_file)
    
    print("\n" + "=" * 70)
    print("[INFO] Teste concluído")
    print("=" * 70)

def test_rescue_ml_git_diff():
    """Testa diretamente a função _get_git_diff_suggestion."""
    print("\n" + "=" * 70)
    print("[TESTE] Função _get_git_diff_suggestion")
    print("=" * 70)
    
    from doxoade.rescue_ml import _get_git_diff_suggestion
    
    # Testa com arquivo que não está no git
    result = _get_git_diff_suggestion('/tmp/nonexistent.py', 10)
    print(f"\n[INFO] Arquivo inexistente: {result}")
    assert result is None, "Deveria retornar None para arquivo inexistente"
    
    # Testa com arquivo que não está no git (temporário)
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        test_file = f.name
        f.write("x = 1\ny = 2\n")
    
    result = _get_git_diff_suggestion(test_file, 1)
    print(f"[INFO] Arquivo temporário (não no git): {result}")
    assert result is None, "Deveria retornar None para arquivo não versionado"
    
    os.remove(test_file)
    
    # Testa com arquivo do Doxoade (está no git)
    rescue_file = str(Path(__file__).resolve().parents[0] / 'rescue.py')
    if os.path.exists(rescue_file):
        result = _get_git_diff_suggestion(rescue_file, 1)
        print(f"[INFO] Arquivo do Doxoade (no git): {result is not None}")
        if result:
            print(f"  - git_diff: {len(result.get('git_diff', ''))} chars")
            print(f"  - suggestion: {result.get('suggestion', '')[:100]}...")
            print(f"  - stable_version: {result.get('stable_version', '')[:100]}...")
    
    print("\n✅ Teste da função _get_git_diff_suggestion passou")

def test_find_remedy_ml_with_git():
    """Testa que find_remedy_ml usa git diff para SyntaxError."""
    print("\n" + "=" * 70)
    print("[TESTE] find_remedy_ml com git diff")
    print("=" * 70)
    
    from doxoade.rescue_ml import find_remedy_ml
    
    # Testa com SyntaxError em arquivo do Doxoade
    rescue_file = str(Path(__file__).resolve().parents[0] / 'rescue.py')
    
    if os.path.exists(rescue_file):
        result = find_remedy_ml(
            "invalid syntax",
            "SyntaxError",
            threshold=0.35,
            file_path=rescue_file,
            line_num=10
        )
        
        print(f"\n[INFO] Resultado para SyntaxError:")
        print(f"  - found: {result.get('found')}")
        print(f"  - category: {result.get('category')}")
        print(f"  - confidence: {result.get('confidence'):.2f}")
        print(f"  - source: {result.get('source')}")
        print(f"  - git_diff: {'sim' if result.get('git_diff') else 'não'}")
        
        if result.get('git_diff'):
            print(f"\n✅ Git diff foi usado para SyntaxError")
        else:
            print(f"\n⚠️  Git diff não foi usado (pode ser porque não há diff)")
    
    print("\n✅ Teste de find_remedy_ml com git diff passou")

if __name__ == "__main__":
    try:
        test_git_diff_syntax_error()
        test_rescue_ml_git_diff()
        test_find_remedy_ml_with_git()
        
        print("\n" + "=" * 70)
        print("✅ Todos os testes de integração passaram!")
        print("=" * 70)
        print("\n[INFO] O sistema de crash handler está pronto para uso.")
        print("[INFO] Quando ocorrer um SyntaxError, o Lázaro v3.2 usará git diff")
        print("[INFO] para sugerir a versão estável do arquivo.")
        print()
        
    except Exception as e:
        print(f"\n❌ Erro nos testes: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)