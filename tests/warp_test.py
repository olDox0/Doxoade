# tests/warp_test.py
import time

# --- STUB DE COMPATIBILIDADE (Dublê do Assembly) ---
# Quando rodar no Python puro, ele usa esta função lenta.
# Quando rodar no Vulcan, ele usa o CMOV real de hardware.
def nexus_asm_cmov(selector, val_true, val_false):
    return val_true if selector else val_false

def slow_decision_loop(iterations: int = 1000000):
    count = 0
    for i in range(iterations):
        if i % 2 == 0:
            count += 1
        else:
            count -= 1
        
        # Agora o Python puro entende o que é essa chamada!
        x = nexus_asm_cmov(count > 0, 100, 50)
        count += x
    return count

def benchmark_entry():
    slow_decision_loop(1000000)

if __name__ == '__main__':
    benchmark_entry()