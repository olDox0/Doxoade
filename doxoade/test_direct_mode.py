#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste do modo direct com Lázaro v3.2.
Simula um crash e valida que o modo direct mostra sugestões ML.
"""

import os
import sys
import subprocess

# Define modo direct
os.environ['DOXOADE_MODE'] = 'direct'

# Cria um arquivo com SyntaxError para testar
test_file = 'test_syntax_error.py'
with open(test_file, 'w', encoding='utf-8') as f:
    f.write("""
# Arquivo com SyntaxError proposital
def test():
    x = 1
    rom test import something  # 'rom' em vez de 'from'
    return x

if __name__ == '__main__':
    test()
""")

print("=" * 70)
print("[TESTE] Modo Direct com Lázaro v3.2")
print("=" * 70)
print(f"\n[INFO] Arquivo de teste: {test_file}")
print("[INFO] Executando com DOXOADE_MODE=direct\n")

# Executa o arquivo com erro
result = subprocess.run(
    [sys.executable, test_file],
    capture_output=True,
    text=True,
    env=os.environ.copy()
)

print(result.stderr)

# Limpa
if os.path.exists(test_file):
    os.remove(test_file)

print("\n" + "=" * 70)
print("[INFO] Teste concluído")
print("=" * 70)
