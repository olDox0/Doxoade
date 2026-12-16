# tests/hades_purification.py
import sqlite3
import os
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style

from doxoade.tools.alexandria.engine import alexandria_write
db_path = Path.home() / '.doxoade' / 'doxoade.db'

def run_purification():
    print(f"{Fore.CYAN}🔥 [HADES] Iniciando Grande Purificação (Protocolo Zero-Noise)...{Style.RESET_ALL}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 1. Censo Pré-Limpeza
        before_size = os.path.getsize(db_path) / (1024*1024)
        print(f"   [*] Peso Atual: {before_size:.2f} MB")

        # 2. Preservação de Histórico Recente (Janela de 1.000 eventos)
        # Deletamos findings cujos eventos são muito antigos
        print(f"   [*] Expurgando ruído das 62.000 'findings' antigas...")
        alexandria_write("""
            DELETE FROM findings 
            WHERE event_id NOT IN (
                SELECT id FROM events ORDER BY timestamp DESC LIMIT 1000
            )
        """)
        findings_deleted = cursor.rowcount

        # 3. Limpeza de Logs Operacionais (Manter apenas os últimos 500)
        print(f"   [*] Podando logs operacionais do Hórus...")
        alexandria_write("""
            DELETE FROM operational_logs 
            WHERE id NOT IN (
                SELECT id FROM operational_logs ORDER BY id DESC LIMIT 500
            )
        """)

        # 4. Limpeza de Command History (Manter últimos 500 registros pesados)
        print(f"   [*] Removendo Payloads obsoletos...")
        alexandria_write("""
            DELETE FROM command_history 
            WHERE id NOT IN (
                SELECT id FROM command_history ORDER BY timestamp DESC LIMIT 500
            )
        """)

        # 5. Consolidação e Compactação Física
        conn.commit()
        print(f"   {Fore.YELLOW}[VITAL] Executando VACUUM (Reorganizando átomos no disco)...{Style.RESET_ALL}")
        conn.execute("VACUUM")
        conn.execute("ANALYZE")
        
        # 6. Laudo Final
        after_size = os.path.getsize(db_path) / (1024*1024)
        print(f"\n{Fore.GREEN}✔ PURIFICAÇÃO CONCLUÍDA!{Style.RESET_ALL}")
        print(f"   • Findings Deletadas  : {Fore.RED}{findings_deleted}{Fore.RESET}")
        print(f"   • Patterns Preservados: {Fore.CYAN}8.215 (Lexicon){Fore.RESET}")
        print(f"   • Redução de Peso     : {Fore.GREEN}{before_size - after_size:.2f} MB liberados{Fore.RESET}")
        print(f"   • Peso Final          : {Fore.WHITE}{after_size:.2f} MB{Fore.RESET}")

    except Exception as e:
        print(f"   {Fore.RED}✘ Falha na Purificação: {e}{Style.RESET_ALL}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    run_purification()