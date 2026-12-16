# -*- coding: utf-8 -*-
# doxoade/tests/test_nexus_colors.py
import os
import sys
from pathlib import Path

def setup_path():
    curr = Path(__file__).resolve()
    for parent in curr.parents:
        # Modo CORE
        if (parent / "doxoade" / "tools" / "doxcolors.py").exists():
            sys.path.insert(0, str(parent))
            return "CORE"
        # Modo SILO
        if (parent / "utils" / "doxcolors.py").exists():
            sys.path.insert(0, str(parent))
            return "SILO"
    return "UNKNOWN"

mode = setup_path()

try:
    if mode == "CORE":
        from doxoade.tools.doxcolors import Fore, Style, init
    else:
        from utils.doxcolors import Fore, Style, init
    
    # Tenta importar as funções novas, mas não morre se não existirem
    try:
        from doxoade.tools.doxcolors import DoxColors, load_nexus_theme
        HAS_NEW_ENGINE = True
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace        exc_obj, exc_tb = _dox_sys.exc_info() #exc_type
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: setup_path\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
        try:
            from utils.doxcolors import DoxColors, load_nexus_theme
            HAS_NEW_ENGINE = True
        except Exception as e:
            import sys as _dox_sys, os as _dox_os
            from traceback import print_tb as exc_trace            exc_obj, exc_tb = _dox_sys.exc_info() #exc_type
            f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_n = exc_tb.tb_lineno
            exc_trace(exc_tb)            print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: setup_path\033[0m")
            print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
            HAS_NEW_ENGINE = False
except ImportError as e:
    print(f"❌ Falha crítica de Path: {e}")
    sys.exit(1)

def run_raw_test():
    init() # Tenta ativar o suporte ANSI no Windows
    
    print(f"\n{Fore.CYAN}╔════════════════════════════════════════════════════════════╗")
    print(f"║          AUDITORIA VISUAL DE CORES NEXUS                   ║")
    print(f"╚════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
    
    print(f"\n📡 [STATUS]")
    print(f"   • Ambiente: {Fore.YELLOW}{mode}{Style.RESET_ALL}")
    print(f"   • Nova Engine (Temas): {'✅ ATIVA' if HAS_NEW_ENGINE else '❌ AUSENTE (Core Standard)'}")
    
    print(f"\n🎨 [TESTE DE SAÍDA ANSI]")
    
    # Lista de cores para testar a renderização
    test_colors = [
        ('PRIMARY', Fore.PRIMARY if hasattr(Fore, 'PRIMARY') else Fore.CYAN),
        ('SUCCESS', Fore.SUCCESS if hasattr(Fore, 'SUCCESS') else Fore.GREEN),
        ('ERROR', Fore.ERROR if hasattr(Fore, 'ERROR') else Fore.RED),
        ('WARNING', Fore.WARNING if hasattr(Fore, 'WARNING') else Fore.YELLOW),
        ('ORANGE', getattr(Fore, 'ORANGE', Fore.YELLOW)),
        ('EMERALD', getattr(Fore, 'EMERALD', Fore.GREEN)),
    ]

    for name, color in test_colors:
        # Exibe o nome da cor e um bloco sólido
        print(f"   {name:<12} : {color}████████████████████████{Style.RESET_ALL}")

    print(f"\n✨ [TESTE DE BRILHO]")
    print(f"   {Style.BRIGHT}TEXTO NEGRITO (BRIGHT){Style.RESET_ALL}")
    print(f"   {Style.DIM}TEXTO FOSCO (DIM){Style.RESET_ALL}")

if __name__ == "__main__":
    run_raw_test()