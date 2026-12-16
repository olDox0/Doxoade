# tests/debug_meta_test.py
import os
import sys

def test_internal_state():
    print("[*] Iniciando teste de estado interno...")
    valor_secreto = "Chief-Gold"
    # Este print deve ser capturado pelo pai
    print(f"DEBUG_HOOK: {valor_secreto}")
    return True

if __name__ == "__main__":
    test_internal_state()