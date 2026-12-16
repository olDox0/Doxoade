# tests/hades_data_necropsy.py
import sqlite3
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style

db_path = Path.home() / '.doxoade' / 'doxoade.db'

def diagnose_data():
    print(f"{Fore.CYAN}🔬 [HADES DATA DIAG] Analisando densidade de IDs...{Style.RESET_ALL}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. Verifica versão real no banco
    v = cursor.execute("SELECT version FROM schema_version").fetchone()[0]
    print(f"   Versão do Schema: {Fore.YELLOW}v{v}{Fore.RESET}")

    # 2. Verifica Findings sem Hash (O provável culpado)
    total = cursor.execute("SELECT COUNT(*) FROM findings").fetchone()[0]
    no_hash = cursor.execute("SELECT COUNT(*) FROM findings WHERE finding_hash IS NULL OR finding_hash = ''").fetchone()[0]
    
    print(f"   Total de Findings : {total}")
    print(f"   Findings SEM Hash : {Fore.RED}{no_hash}{Fore.RESET} ({(no_hash/total*100):.1f}%)")

    # 3. Verifica se a tabela Knowledge existe e se é acessível
    try:
        cursor.execute("SELECT COUNT(*) FROM knowledge_lexicon")
        print(f"   Tabela Lexicon    : {Fore.GREEN}DISPONÍVEL{Fore.RESET}")
    except Exception as e:
        print(f"   Tabela Lexicon    : {Fore.RED}FALHA ({e}){Fore.RESET}")

    conn.close()

if __name__ == "__main__":
    diagnose_data()