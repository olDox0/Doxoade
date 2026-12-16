# tests/heavy_search.py
import os

# --- STUB DE COMPATIBILIDADE ---
def nexus_raw_search(haystack, h_len, needle, n_len):
    # Versão lenta em Python para o Benchmark comparar
    return haystack.find(needle)

def search_buffer(data: bytes, pattern: bytes):
    # No Tier 1 (Nativo), este loop é ignorado e o Kernel C assume.
    # No Tier 3 (Python), este loop roda.
    for i in range(len(data) - len(pattern)):
        if data[i:i+len(pattern)] == pattern:
            return i
    return -1

def benchmark_entry():
    # 10MB de dados para o teste ser brutal
    big_data = b'A' * 10000000 + b'Z'
    target = b'Z' # APENAS 1 BYTE para disparar o ASSEMBLY
    return search_buffer(big_data, target)