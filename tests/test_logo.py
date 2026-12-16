# tests/test_logo.py
import time
from doxoade.tools.doxcolors import colors
from doxoade.tools.nexus_frames import NEXUS_PULSE

# 1. Título
colors.UI.decode_effect("SISTEMA DE ANIMAÇÃO NEXUS")
print("\n")

# 2. Animação
print("Iniciando Core do Nexus...")
# Damos um pequeno espaço para o cursor salvar a posição correta
time.sleep(0.2) 
colors.UI.play_animation(NEXUS_PULSE, interval=0.15, loops=5)

# 3. Finalização
print("\n" + colors.UI.gradient_text("Módulos Carregados com Sucesso!"))