# tests/bench_scribe.py
import time
import ctypes
import re
from pathlib import Path

def python_logic(content):
    # Simula a lógica antiga baseada em Regex
    re_func = re.compile(r'^\s*(def|cdef|cpdef)\s+(\w+)\s*\(', re.MULTILINE)
    return re_func.sub(r'\0\n    chief_heartbeat("ENTER")', content)

def run_bench():
    print("🚀 [VULCAN BENCHMARK] Python vs Native C")
    
    # 1. Prepara massa de teste (1MB de código Python falso)
    content = "def test_func():\n    pass\n" * 20000
    in_bytes = content.encode('utf-8')
    print(f"[*] Carga de Trabalho: {len(in_bytes) / 1024:.2f} KB")

    # 2. Teste Python
    t0 = time.perf_counter()
    python_logic(content)
    t_py = (time.perf_counter() - t0) * 1000
    print(f"[-] Python (Regex): {t_py:.2f} ms")

    # 3. Teste Nativo C
    dll_path = Path("doxoade/tools/vulcan/native/soteria_scribe_advance.dll")
    if not dll_path.exists():
        print("✘ DLL não encontrada. Rode 'doxoade metal build' primeiro.")
        return

    lib = ctypes.CDLL(str(dll_path))
    out_buf = ctypes.create_string_buffer(len(in_bytes) * 2)
    
    t1 = time.perf_counter()
    lib.vax_process_buffer(in_bytes, out_buf, len(in_bytes), 0)
    t_c = (time.perf_counter() - t1) * 1000
    
    print(f"[+] Native C (SSA):   {t_c:.2f} ms")
    
    # 4. Veredito
    speedup = t_py / t_c
    print(f"\n🏆 Ganho de Performance: {speedup:.1f}x mais rápido")

if __name__ == "__main__":
    run_bench()