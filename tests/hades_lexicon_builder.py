# tests/hades_lexicon_sync.py
import sqlite3
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style

db_path = Path.home() / '.doxoade' / 'doxoade.db'

def sync_lexicon():
    print(f"{Fore.CYAN}🌪️  [HADES] Sincronizando Acervo de Conhecimento...{Style.RESET_ALL}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Move os dados de forma agregada para a nova tabela
    # Isso transforma 62k linhas em apenas N padrões únicos
    sync_query = """
        INSERT OR REPLACE INTO knowledge_lexicon (
            finding_hash, message, category, first_seen, last_seen, occurrence_count
        )
        SELECT 
            finding_hash, message, category, 
            MIN(timestamp), MAX(timestamp), COUNT(*)
        FROM (
            SELECT f.finding_hash, f.message, f.category, e.timestamp 
            FROM findings f
            JOIN events e ON f.event_id = e.id
        )
        GROUP BY finding_hash
    """
    
    try:
        cursor.execute(sync_query)
        conn.commit()
        res = cursor.execute("SELECT COUNT(*) FROM knowledge_lexicon").fetchone()[0]
        print(f"   {Fore.GREEN}✔ Sucesso! {res} padrões únicos de erro catalogados.{Style.RESET_ALL}")
        
        # O toque final: Limpeza de lixo (Opcional, mas recomendado para reduzir os 50MB)
        # print("   [*] Compactando banco de dados...")
        # conn.execute("VACUUM")
        
    except Exception as e:
        print(f"   {Fore.RED}✘ Falha na sincronização: {e}{Style.RESET_ALL}")
    finally:
        conn.close()

if __name__ == "__main__":
    sync_lexicon()