#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de emergência: força a migração v136 (validated_corrections)
e valida que a tabela existe com as colunas corretas.
"""
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.core_database import get_db_connection
from doxoade.tools.doxcolors import Fore, Style

def fix_migration():
    print(f"\n{Fore.CYAN}=== FORÇANDO MIGRAÇÃO v136 ==={Style.RESET_ALL}")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Verifica versão atual
    cursor.execute("SELECT version FROM schema_version")
    row = cursor.fetchone()
    current_version = row[0] if row else 0
    print(f"  Versão atual do schema: {current_version}")
    
    # 2. Aplica migração v136 se necessário
    if current_version < 136:
        print(f"  {Fore.YELLOW}Aplicando migração v136...{Style.RESET_ALL}")
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS validated_corrections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                finding_hash TEXT NOT NULL,
                commit_hash TEXT NOT NULL,
                correction_type TEXT NOT NULL,
                validated_by TEXT NOT NULL,
                confidence REAL NOT NULL,
                timestamp TEXT NOT NULL,
                file_path TEXT NOT NULL,
                line_num INTEGER,
                error_type TEXT,
                error_message TEXT,
                original_code TEXT,
                corrected_code TEXT,
                git_diff TEXT
            );
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_validated_corrections_hash ON validated_corrections(finding_hash);')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_validated_corrections_commit ON validated_corrections(commit_hash);')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_validated_corrections_type ON validated_corrections(correction_type);')
        
        cursor.execute("UPDATE schema_version SET version = 136")
        conn.commit()
        print(f"  {Fore.GREEN}✅ Migração v136 aplicada com sucesso!{Style.RESET_ALL}")
    else:
        print(f"  {Fore.GREEN}✅ Schema já está na versão 136{Style.RESET_ALL}")
    
    # 3. Valida tabela
    print(f"\n{Fore.CYAN}=== VALIDANDO TABELA validated_corrections ==={Style.RESET_ALL}")
    
    cursor.execute("PRAGMA table_info(validated_corrections)")
    cols = cursor.fetchall()
    
    print(f"  Colunas encontradas: {len(cols)}")
    expected = ['id', 'finding_hash', 'commit_hash', 'correction_type', 'validated_by', 
                'confidence', 'timestamp', 'file_path', 'line_num', 'error_type', 
                'error_message', 'original_code', 'corrected_code', 'git_diff']
    
    found_cols = [c[1] for c in cols]
    missing = [c for c in expected if c not in found_cols]
    
    if missing:
        print(f"  {Fore.RED}❌ Colunas faltando: {missing}{Style.RESET_ALL}")
    else:
        print(f"  {Fore.GREEN}✅ Todas as colunas esperadas estão presentes{Style.RESET_ALL}")
    
    # 4. Conta registros
    cursor.execute("SELECT COUNT(*) FROM validated_corrections")
    count = cursor.fetchone()[0]
    print(f"  Registros na tabela: {count}")
    
    conn.close()
    
    print(f"\n{Fore.CYAN}=== MIGRAÇÃO CONCLUÍDA ==={Style.RESET_ALL}\n")
    return len(missing) == 0

if __name__ == "__main__":
    success = fix_migration()
    sys.exit(0 if success else 1)
