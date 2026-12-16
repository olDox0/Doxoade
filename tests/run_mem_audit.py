# tests/run_mem_audit.py
import subprocess
import os
import sys
from doxoade.tools.doxcolors import Fore, Style

def run_test(scenario_id, label):
    exe = os.path.join("bin", "memory_chaos_v4.exe")
    print(f"\n{Fore.CYAN}🧪 Executando {label}...{Style.RESET_ALL}")
    
    try:
        proc = subprocess.run([exe, str(scenario_id)], capture_output=True, text=True, encoding='utf-8', errors='ignore')
        output = proc.stdout + proc.stderr
        
        # Validação de Assinaturas
        checks = {
            1: "MIXED_ALLOCATOR_USAGE",
            2: "MEMORY_LEAK_REPORT",
            3: "INVALID_FREE",
            4: "DOUBLE_FREE",
            5: "USE_AFTER_FREE"
        }
        
        expected = checks.get(scenario_id)
        if expected in output:
            print(f"   {Fore.GREEN}✔ SUCESSO: Assinatura '{expected}' capturada.{Style.RESET_ALL}")
            if scenario_id == 2:
                print(f"   {Fore.WHITE}   > Detalhe: {output.split('TAG_DETAIL:')[1].split('@')[0].strip()}")
        else:
            print(f"   {Fore.RED}✘ FALHA: O sistema não identificou o erro corretamente.{Style.RESET_ALL}")
            print(output)
            
    except Exception as e:
        print(f"   {Fore.RED}❌ Erro ao disparar binário: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    if not os.path.exists("bin/memory_chaos_v4.exe"):
        print(Fore.RED + "Binário de teste não encontrado. Rode o build primeiro.")
        sys.exit(1)

    print(f"{Fore.PRIMARY}{Style.BRIGHT}--- BATERIA DE TESTES DE MEMÓRIA SOTÉRIA v4.0 ---{Style.RESET_ALL}")
    
    scenarios = [
        (1, "Mixed Allocator Usage"),
        (2, "Memory Leak Detection"),
        (3, "Invalid Free (Stack Protection)"),
        (4, "Double Free Detection"),
        (5, "Use-After-Free (Zombie Pointer)")
    ]
    
    for sid, label in scenarios:
        run_test(sid, label)
        
    print(f"\n{Fore.PRIMARY}--- Auditoria Finalizada ---{Style.RESET_ALL}")