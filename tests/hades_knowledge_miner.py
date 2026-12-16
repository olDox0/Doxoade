# tests/hades_broken_code_miner.py
import sqlite3
import zlib
import json
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style

from doxoade.tools.alexandria.engine import alexandria_write
db_path = Path.home() / '.doxoade' / 'doxoade.db'

def run_broken_miner():
    print(f"{Fore.CYAN}⛏️  [HADES] Escavando payloads em busca do código quebrado...{Style.RESET_ALL}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 1. Busca payloads que ainda existem no histórico
    query = "SELECT compressed_payload FROM command_history WHERE compressed_payload IS NOT NULL"
    rows = cursor.execute(query).fetchall()
    
    found_count = 0
    
    for row in rows:
        try:
            # Descomprime o rastro do comando
            payload = json.loads(zlib.decompress(row['compressed_payload']).decode('utf-8'))
            findings = payload.get('output', {}).get('findings', [])
            
            for f in findings:
                f_hash = f.get('hash')
                snippet = f.get('snippet') # O Doxoade guarda o snippet do erro no log!
                
                if f_hash and snippet:
                    # O snippet vem como um dict {linha: texto}. Pegamos o texto da linha do erro.
                    line_num = str(f.get('line'))
                    broken_line = snippet.get(line_num)
                    
                    if broken_line:
                        # Atualiza o Lexicon com o código real do "ANTES"
                        alexandria_write("""
                            UPDATE knowledge_lexicon 
                            SET snippet_broken = ? 
                            WHERE finding_hash = ? AND (snippet_broken IS NULL OR snippet_broken LIKE '[PADRÃO]%')
                        """, (broken_line.strip(), f_hash))
                        if cursor.rowcount > 0:
                            found_count += 1
        except:
            continue

    conn.commit()
    conn.close()
    print(f"   {Fore.GREEN}✔ Sucesso! {found_count} exemplos de código quebrado resgatados do histórico.{Style.RESET_ALL}")

if __name__ == "__main__":
    run_broken_miner()