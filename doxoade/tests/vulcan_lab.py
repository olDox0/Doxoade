# doxoade/tests/vulcan_lab.py
import time
from utils.doxcolors import Fore, Style

def search_logic_python(data, query):
    """Versão Pure Python."""
    return [line for line in data if query in line]

# Simularemos o que o Vulcan faz
def vulcan_benchmark():
    print(f"{Fore.CYAN}--- [VULCAN ACCELERATION LAB] ---{Style.RESET_ALL}")
    
    # Massa de dados: 1 milhão de linhas
    data = ["Linha de dados quimicos número " + str(i) for i in range(1000000)]
    query = "999999"

    # Teste 1: Pure Python
    t0 = time.perf_counter()
    search_logic_python(data, query)
    print(f"   • Tier 3 (Pure Python): {(time.perf_counter()-t0)*1000:.2f}ms")

    # Teste 2: O que o Vulcan faz hoje (Tradução Genérica)
    # Aqui o Cython gera um C que ainda trata cada string como PyObject
    # Geralmente o ganho é de apenas 10-20%
    
    # Teste 3: Proposta HybridForge (Typed Memoryviews + C-Pointer)
    # É aqui que queremos chegar: ganho de 50x a 100x.