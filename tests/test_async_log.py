# tests/test_async_log.py
import time
from doxoade.tools.doxcolors import colors

path = "assets/loading.nxa" 

# Função de conveniência para não ver tags <CRUAS>
def echo(msg):
    print(colors.UI.apply_tags(msg))

echo("<PRIMARY>=== SISTEMA OPERACIONAL NEXUS ===<RESET>")
echo("<STABLE>Iniciando barramento de dados...<RESET>")

# O motor agora gerencia o próprio espaço
with colors.UI.loader(path, interval=0.05) as anim:
    
    time.sleep(1.4)
    anim.print("<YELLOW>[SISTEMA]<RESET> Varrendo diretórios críticos...")
    
    time.sleep(1.4)
    anim.print("<CYAN>[SCAN]<RESET> Vulcan Core identificado em <WHITE>v2.2<RESET>")
    
    time.sleep(1.4)
    anim.print("<SUCCESS>[OK]<RESET> Sincronização de interface concluída.")
    
    time.sleep(0.8)

# Agora não haverá buraco! O texto abaixo aparecerá colado ao último log.
echo("<PRIMARY>=== PROCESSO FINALIZADO ===<RESET>")