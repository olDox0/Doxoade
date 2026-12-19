# -*- coding: utf-8 -*-
"""
Teste de Sugestão do Lázaro - Erro de except genérico.
Objetivo: Verificar se o sistema sugere a correção baseada no diff_patch.
"""

def dividir(a, b):
    try:
        return a / b
    except:  # ❌ Erro proposital: except genérico
        pass

if __name__ == "__main__":
    print(dividir(10, 0))