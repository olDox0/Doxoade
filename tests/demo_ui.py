# tests/demo_ui.py
import time
# Forçamos o uso do módulo correto
from doxoade.tools.doxcolors import colors, Spinner, Fore, Style, ProgressBar

# 1. Efeito de Decodificação
colors.UI.decode_effect("INICIANDO PROTOCOLO VULCAN")
time.sleep(0.5)

# 2. Gradiente
print(colors.UI.gradient_text("RELATÓRIO DE IMPACTO - DOXOADE NEXUS", "#FF6700", "#FF00FF"))
print()

# 3. Spinner (Carregamento)
loader = Spinner("Analisando código")
for _ in range(30):
    loader.step()
    time.sleep(0.05)
loader.finish(success=True)

# 4. Barra de Progresso
bar = ProgressBar(total=100, label="Refatorando")
for i in range(101):
    bar.update(i)
    time.sleep(0.02)
print("\n")

# 5. Cores Semânticas
print(f"{Fore.SUCCESS}✔ Sistema Estável{Fore.RESET}")
print(f"{Fore.WARNING}⚠ 12 Débitos Técnicos Detectados{Fore.RESET}")
print(f"{Fore.ERROR}✘ Erro Crítico no Módulo Legado{Fore.RESET}")