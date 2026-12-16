# tests/debug_ui_panel.py
import sys
import os
from pathlib import Path

# Garante que o Python encontre o doxoade local
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from doxoade.tools.doxcolors import colors, Fore, Style

def test_markup_engine():
    print("\n[1/3] TESTANDO MOTOR DE MARKUP (apply_tags)")
    test_cases = [
        "<PRIMARY>TESTE AZUL</>",
        "<SUCCESS>TESTE VERDE</>",
        "<ERROR>TESTE VERMELHO</>",
        "<STABLE>TESTE CINZA</>",
        "Texto Normal <INFO>CIANO</> e <STABLE>CINZA</>"
    ]
    
    for case in test_cases:
        rendered = colors.UI.apply_tags(case)
        # Mostra o texto renderizado e a string bruta (para ver se as tags sumiram)
        print(f"  Bruto: {case.ljust(40)} | Renderizado: {rendered}")

def test_panel_layout():
    print("\n[2/3] TESTANDO LAYOUT DO PAINEL")
    
    def echo_nexus(msg):
        # Aqui simulamos a função de renderização do diagnose
        print(colors.UI.apply_tags(msg))

    # Simulação do Header
    title = colors.UI.gradient_text(" NEXUS DEBUG MONITOR ", "#00A2FF", "#28FF78")
    echo_nexus(f"  <STABLE>╔" + "═" * 50 + "╗</>")
    echo_nexus(f"  <STABLE>║</> {title:^59} <STABLE>║</>")
    echo_nexus(f"  <STABLE>╚" + "═" * 50 + "╝</>")

    # Simulação de Integridade
    echo_nexus("\n  <PRIMARY>■</> <WHITE>INTEGRIDADE</>")
    echo_nexus("    <STABLE>├─ modulo_teste             </> <SUCCESS>● OK</>")
    echo_nexus("    <STABLE>└─ modulo_erro              </> <ERROR>○ MISSING</>")

    # Simulação de Mudanças (O seu foco principal)
    echo_nexus("\n  <PRIMARY>■</> <WHITE>MUDANÇAS (Cores Solicitadas)</>")
    
    # Nome do arquivo em AZUL
    echo_nexus("    <STABLE>│  •</> <PRIMARY>doxoade/tools/filesystem.py</> <SUCCESS>+10</> <ERROR>-2</>")
    
    # Hunks de código
    # + em VERDE CLARO
    echo_nexus("    <STABLE>│     L12  </> <SUCCESS>+</> <STABLE>def nova_funcao_nexus():</>")
    # - em VERMELHO CLARO
    echo_nexus("    <STABLE>│     L15  </> <ERROR>-</> <STABLE>def antiga_funcao():</>")

def test_colors_integrity():
    print("\n[3/3] VERIFICANDO CONSTANTES DE CORES")
    for attr in ['PRIMARY', 'SUCCESS', 'ERROR', 'STABLE', 'INFO']:
        val = getattr(Fore, attr, "NÃO DEFINIDO")
        print(f"  Fore.{attr:.<10}: {val}TESTE{Fore.RESET}")

if __name__ == "__main__":
    try:
        test_markup_engine()
        test_colors_integrity()
        test_panel_layout()
    except Exception as e:
        print(f"\n[ERRO FATAL NO TESTE]: {e}")