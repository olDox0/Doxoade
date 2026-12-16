# tests/hades_hot_backup.py
import sqlite3
import shutil
import os
from pathlib import Path
from datetime import datetime
from doxoade.tools.doxcolors import Fore, Style

db_path = Path.home() / '.doxoade' / 'doxoade.db'
backup_dir = Path.home() / '.doxoade' / 'backups'

def run_hot_backup():
    print(f"{Fore.CYAN}🛡️  [AEGIS] Iniciando Protocolo de Backup Hades...{Style.RESET_ALL}")
    
    if not db_path.exists():
        print("✘ Fonte não localizada.")
        return

    backup_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"doxoade_backup_{timestamp}.db"

    try:
        # Abre conexão com o original
        src_conn = sqlite3.connect(db_path)
        # Abre conexão com o arquivo de destino
        dst_conn = sqlite3.connect(backup_path)
        
        print(f"   [*] Clonando 62.000 registros para {backup_path.name}...")
        
        # O comando 'backup' do SQLite é atômico e seguro
        src_conn.backup(dst_conn)
        
        dst_conn.close()
        src_conn.close()
        
        size_mb = os.path.getsize(backup_path) / (1024*1024)
        print(f"   {Fore.GREEN}✔ Backup Concluído: {size_mb:.2f} MB salvos com sucesso.{Style.RESET_ALL}")
        print(f"   📍 Local: {backup_path}")

    except Exception as e:
        print(f"   {Fore.RED}✘ Falha no Backup: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    run_hot_backup()