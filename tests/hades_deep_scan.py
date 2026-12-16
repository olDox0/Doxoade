# tests/hades_deep_scan.py
import sqlite3
import os
import json
from pathlib import Path
from collections import Counter
from doxoade.tools.doxcolors import Fore, Style

db_path = Path.home() / '.doxoade' / 'doxoade.db'

def run_deep_scan():
    print(f"{Fore.CYAN}🔎 [HADES DEEP SCAN] Analisando o DNA dos erros...{Style.RESET_ALL}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 1. Análise de Recorrência (Criação de Acervo)
    print("\n1. Top 5 Erros mais frequentes (Potencial de Aprendizado):")
    query = """
        SELECT message, category, COUNT(*) as freq 
        FROM findings 
        GROUP BY message 
        ORDER BY freq DESC LIMIT 5
    """
    for row in cursor.execute(query):
        print(f"   [{row['freq']}x] {Fore.YELLOW}{row['message'][:70]}...{Fore.RESET}")

    # 2. Análise de Peso Físico (Onde estão os 50MB?)
    # Vamos verificar o tamanho médio dos payloads comprimidos
    print("\n2. Auditoria de Payload (Command History):")
    try:
        sample = cursor.execute("SELECT compressed_payload FROM command_history WHERE compressed_payload IS NOT NULL LIMIT 10").fetchall()
        if sample:
            avg_size = sum(len(s[0]) for s in sample) / len(sample)
            print(f"   Tamanho médio de snapshot: {Fore.MAGENTA}{avg_size/1024:.2f} KB{Fore.RESET}")
    except:
        print("   [!] Coluna 'compressed_payload' não localizada.")

    # 3. Análise de Tempo (Janela de Relevância)
    res = cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM events").fetchone()
    print(f"\n3. Janela de Tempo: {Fore.WHITE}{res[0][:10]} até {res[1][:10]}{Fore.RESET}")

    conn.close()

if __name__ == "__main__":
    run_deep_scan()