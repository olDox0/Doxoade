# tests/hades_delta_miner.py
import sqlite3
import subprocess
import os
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style

from doxoade.tools.alexandria.engine import alexandria_write
db_path = Path.home() / '.doxoade' / 'doxoade.db'

def get_git_line(commit, file_path, line_num):
    """Recupera uma linha específica de um commit passado."""
    try:
        # Comando para pegar o conteúdo do arquivo no commit anterior ao da solução
        cmd = ["git", "show", f"{commit}^:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if result.returncode == 0:
            lines = result.stdout.splitlines()
            if 0 < line_num <= len(lines):
                return lines[line_num - 1].strip()
    except: pass
    return None

def run_delta_mining():
    print(f"{Fore.CYAN}💎 [HADES] Iniciando Mineração de Delta (Antes vs Depois)...{Style.RESET_ALL}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Busca soluções que têm commit_hash válido (não PENDING)
    query = "SELECT * FROM solutions WHERE commit_hash != 'PENDING'"
    solutions = cursor.execute(query).fetchall()
    
    count = 0
    for sol in solutions:
        h = sol['finding_hash']
        # 1. O "Depois" já está no banco ou no arquivo atual
        fixed_lines = sol['stable_content'].splitlines()
        line_idx = sol['error_line'] - 1 if sol['error_line'] else -1
        
        snippet_fixed = fixed_lines[line_idx].strip() if 0 <= line_idx < len(fixed_lines) else "N/A"
        
        # 2. O "Antes" buscamos no Git
        snippet_broken = get_git_line(sol['commit_hash'], sol['file_path'], sol['error_line'])
        
        # 3. Se não achamos no Git, usamos a mensagem do erro como fallback (Padrão)
        if not snippet_broken:
            snippet_broken = "[PADRÃO] " + sol['message'].split('.')[0]

        # 4. Grava no Lexicon
        alexandria_write("""
            UPDATE knowledge_lexicon 
            SET snippet_broken = ?, snippet_fixed = ?, tags = 'DELTA_SYNC'
            WHERE finding_hash = ?
        """, (snippet_broken, snippet_fixed, h))
        count += 1

    conn.commit()
    conn.close()
    print(f"   {Fore.GREEN}✔ {count} exemplos de 'Antes e Depois' sincronizados com o Acervo.{Style.RESET_ALL}")

if __name__ == "__main__":
    run_delta_mining()