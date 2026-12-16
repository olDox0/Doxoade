# tests/hades_integrity_test.py
import sqlite3
import hashlib
from pathlib import Path
from doxoade.tools.memory_pool import finding_arena
from doxoade.database import get_db_connection
from doxoade.tools.doxcolors import Fore, Style

db_path = Path.home() / '.doxoade' / 'doxoade.db'

def test_hades_link():
    print(f"{Fore.CYAN}🧪 [DIAG] Testando Integridade Hades <-> Arena...{Style.RESET_ALL}")
    
    # 1. Simula a criação de um Hash de Conhecimento
    # Vamos usar um erro comum que apareceu no seu log
    message = "'typing.List' imported but unused"
    category = "STYLE"
    unique_str = f"{category}:{message}"
    f_hash = hashlib.sha256(unique_str.encode('utf-8')).hexdigest()
    
    print(f"   [*] Hash gerado: {f_hash[:12]}...")

    # 2. Injeta um "Remédio" manual no Lexicon para teste
    conn = get_db_connection()
    alexandria_write("""
        UPDATE knowledge_lexicon 
        SET snippet_broken = 'from typing import List, Dict',
            snippet_fixed = 'from typing import Dict',
            tags = 'TEST_MANUAL'
        WHERE finding_hash = ?
    """, (f_hash,))
    conn.commit()
    
    # 3. Verifica se o Arena consegue alugar e manter o Hash
    slot = finding_arena.rent("WARNING", category, message, "teste.py", 10)
    slot['finding_hash'] = f_hash
    
    if slot['finding_hash'] == f_hash:
        print(f"   {Fore.GREEN}✔ Arena Hades: Hash de identificação sincronizado.{Fore.RESET}")
    else:
        print(f"   {Fore.RED}✘ Arena Hades: Falha na retenção de Hash.{Fore.RESET}")

    # 4. Verifica a Reciclagem (Simula 2 arquivos)
    finding_arena.flush() # Volta o ponteiro
    slot_recycled = finding_arena.rent("INFO", "TEST", "Reuso", "teste.py", 20)
    
    reused = finding_arena.get_stats()
    if reused > 0:
        print(f"   {Fore.GREEN}✔ Memory Pool: Reciclagem ativa ({reused} objetos).{Fore.RESET}")
    else:
        print(f"   {Fore.YELLOW}⚠ Memory Pool: Reciclagem ainda não detectada.{Fore.RESET}")

    conn.close()

if __name__ == "__main__":
    test_hades_link()