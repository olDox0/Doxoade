# -*- coding: utf-8 -*-
"""
Teste de Sugestão do Lázaro - Erro de Sintaxe.
Objetivo: Verificar se o sistema sugere a correção baseada no diff_patch.
"""

# Erro proposital: 'rom' em vez de 'from'
rom doxoade.tools.doxcolors import Fore

def main():
    print("Se chegou aqui, a sintaxe está correta.")

if __name__ == "__main__":
    main()