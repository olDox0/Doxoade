# tests/simd_test.py
import os

def find_marker_python(data, marker):
    """Busca lenta 1 por 1."""
    for i, byte in enumerate(data):
        if byte == marker:
            return i
    return -1

def find_marker_native(data, marker):
    """Busca ultra-rápida via Hardware SSE 4.2."""
    # O Vulcan vai redirecionar isso para o nexus_asm_search_char
    return nexus_asm_search_char(data, len(data), marker)

def benchmark_entry():
    # Cria um buffer de 10MB
    buffer = b"A" * 10000000 + b"X"
    find_marker_native(buffer, ord("X"))