# tests/infra_diagnostic.py
from doxoade.tools.doxcolors import Fore, Style
import sys

def run_diag():
    print(f"{Fore.CYAN}--- [INFRA DIAGNOSTIC] ---{Style.RESET_ALL}")
    print(f"1. Teste de Cores: {Fore.GREEN}VERDE{Fore.RESET} | {Fore.RED}VERMELHO{Fore.RESET}")
    print(f"2. Teste de Encoding: 🚀 Nexus Gold")
    print(f"3. Versão Python: {sys.version}")
    
    # Simula uma tag mal escrita para testar a resiliência
    try:
        from doxoade.tools.doxcolors import colors
        msg = "«TAG_INVALIDA»Este texto deve sair puro«/»"
        print(f"4. Resiliência de Tag: {colors.UI.apply_tags(msg)}")
    except Exception as e:
        print(f"4. Resiliência de Tag: FALHOU ({e})")

if __name__ == "__main__":
    run_diag()