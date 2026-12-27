#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script seguro para verificar a existência das tabelas do banco de dados.
Evita o uso do REPL interativo que dispara o Lázaro em loops de crash.
"""
import sys
from pathlib import Path

# Garante que o caminho raiz esteja no sys.path
project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    from doxoade.core_database import init_db, get_db_connection
    from doxoade.tools.doxcolors import Fore, Style

    print(f"\n{Fore.CYAN}=== Inicializando Banco de Dados (Migrações) ==={Style.RESET_ALL}")
    init_db()  # Garante que a versão 136 e a tabela validated_corrections sejam criadas

    print(f"\n{Fore.CYAN}=== Conectando e Verificando Tabelas ==={Style.RESET_ALL}")
    conn = get_db_connection()
    
    # Busca todas as tabelas
    tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    
    print(f"\n{Fore.WHITE}Tabelas encontradas no banco:{Style.RESET_ALL}")
    target_found = False
    for t in tables:
        table_name = t[0]
        if table_name == 'validated_corrections':
            print(f"  {Fore.GREEN}✔ {table_name} (NOVA - Fase 6B){Style.RESET_ALL}")
            target_found = True
        elif table_name.startswith('sqlite_'):
            continue # Ignora tabelas internas do SQLite
        else:
            print(f"  {Fore.WHITE}  - {table_name}{Style.RESET_ALL}")

    print("\n" + "="*60)
    if target_found:
        print(f"{Fore.GREEN}{Style.BRIGHT}✅ SUCESSO: A tabela 'validated_corrections' existe e está pronta!{Style.RESET_ALL}")
        
        # Verifica colunas da tabela nova
        cols = conn.execute("PRAGMA table_info(validated_corrections)").fetchall()
        print(f"\n{Fore.CYAN}Colunas da tabela 'validated_corrections':{Style.RESET_ALL}")
        for col in cols:
            print(f"  - {col[1]} ({col[2]})")
            
    else:
        print(f"{Fore.RED}{Style.BRIGHT}❌ ERRO: A tabela 'validated_corrections' NÃO foi encontrada.{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Execute 'doxoade db-query \"SELECT version FROM schema_version\"' para verificar a versão do schema.{Style.RESET_ALL}")
    print("="*60 + "\n")

    conn.close()

except Exception as e:
    print(f"\n{Fore.RED}❌ Erro fatal ao verificar o banco de dados:{Style.RESET_ALL}")
    print(f"   {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
