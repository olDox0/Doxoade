# tests/nexus_ui_lab.py
import sys
from pathlib import Path

# Adiciona a raiz do projeto ao path para importar o doxcolors local
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doxoade.tools.doxcolors import colors, Fore

def test_palette():
    print("\n--- [1] VALIDANDO PALETA DE CORES ---")
    # Cores solicitadas pelo usuário
    print(f"{Fore.PRIMARY}AZUL NEXUS (Arquivos){Fore.RESET}")
    print(f"{Fore.SUCCESS}VERDE CLARO (Adições){Fore.RESET}")
    print(f"{Fore.ERROR}VERMELHO CLARO (Remoções){Fore.RESET}")
    print(f"{Fore.STABLE}CINZA SÓBRIO (Código){Fore.RESET}")

def test_markup():
    print("\n--- [2] VALIDANDO MARKUP « » ---")
    msg = "«PRIMARY»[ARQUIVO]«/» «WHITE»main.py«/» «SUCCESS»+10«/» «ERROR»-5«/»"
    print(colors.UI.apply_tags(msg))

def simulate_diagnose_line():
    print("\n--- [3] SIMULANDO LINHA DO DIAGNOSE ---")
    file_path = "doxoade/commands/vulcan.py"
    added, removed = 12, 4
    
    # Renderização estilo Painel
    header = f"  «STABLE»│ • «/»«PRIMARY»{file_path}«/» «SUCCESS»+{added}«/» «ERROR»-{removed}«/»"
    print(colors.UI.apply_tags(header))
    
    # Simulação de código (Note que o código em si NÃO tem tags, ele é envolvido por elas)
    code_line = "def start_engine():"
    rendered_code = f"  «STABLE»│     L120  «/»«SUCCESS»+ «/»«STABLE»{code_line}«/»"
    print(colors.UI.apply_tags(rendered_code))

if __name__ == "__main__":
    test_palette()
    test_markup()
    simulate_diagnose_line()