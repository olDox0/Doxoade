# -*- coding: utf-8 -*-
# tests/stress_python.py

def trigger_unbound():
    """Vetor: UnboundLocalError."""
    print("Tentando acessar 'x' antes de definir...")
    x += 1 # Erro de escopo local

def trigger_recursion(n):
    """Vetor: RecursionError (Estouro de Córtex)."""
    return trigger_recursion(n + 1)

if __name__ == "__main__":
    import sys
    if "unbound" in sys.argv:
        trigger_unbound()
    elif "recursion" in sys.argv:
        trigger_recursion(1)