#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Self-Test Completo do Database Doxoade
Valida:
1. Migração v136 (tabela validated_corrections)
2. Integridade das tabelas críticas
3. Persistência assíncrona (Alexandria)
4. Pipeline de aprendizado (LearningEngine + Lázaro v3.2)
"""
import sys
import os
import time
from pathlib import Path

# Garante que o caminho do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.tools.doxcolors import Fore, Style

def print_header(title):
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 70}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{Style.BRIGHT}{title.center(70)}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{Style.BRIGHT}{'=' * 70}{Style.RESET_ALL}\n")

def print_section(title):
    print(f"\n{Fore.YELLOW}{Style.BRIGHT}▶ {title}{Style.RESET_ALL}")
    print("-" * 70)

def test_migration():
    """Testa se a migração v136 foi aplicada corretamente."""
    print_section("TESTE 1: Migração v136 (validated_corrections)")
    
    from doxoade.core_database import init_db, get_db_connection
    
    # Força inicialização
    init_db()
    
    conn = get_db_connection()
    
    # Verifica versão do schema
    cursor = conn.execute("SELECT version FROM schema_version")
    row = cursor.fetchone()
    version = row[0] if row else 0
    
    print(f"  Versão do schema: {version}")
    if version >= 136:
        print(f"  {Fore.GREEN}✅ Schema está na versão 136 ou superior{Style.RESET_ALL}")
    else:
        print(f"  {Fore.RED}❌ Schema está na versão {version}, esperado >= 136{Style.RESET_ALL}")
        conn.close()
        return False
    
    # Verifica se a tabela validated_corrections existe
    cursor = conn.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='validated_corrections'
    """)
    table_exists = cursor.fetchone() is not None
    
    if table_exists:
        print(f"  {Fore.GREEN}✅ Tabela 'validated_corrections' existe{Style.RESET_ALL}")
    else:
        print(f"  {Fore.RED}❌ Tabela 'validated_corrections' NÃO existe{Style.RESET_ALL}")
        conn.close()
        return False
    
    # Verifica colunas da tabela
    cursor = conn.execute("PRAGMA table_info(validated_corrections)")
    cols = [row[1] for row in cursor.fetchall()]
    
    expected = ['id', 'finding_hash', 'commit_hash', 'correction_type', 'validated_by',
                'confidence', 'timestamp', 'file_path', 'line_num', 'error_type',
                'error_message', 'original_code', 'corrected_code', 'git_diff']
    
    missing = [c for c in expected if c not in cols]
    
    if not missing:
        print(f"  {Fore.GREEN}✅ Todas as {len(expected)} colunas esperadas presentes{Style.RESET_ALL}")
    else:
        print(f"  {Fore.RED}❌ Colunas faltando: {missing}{Style.RESET_ALL}")
        conn.close()
        return False
    
    # Verifica índices
    cursor = conn.execute("""
        SELECT name FROM sqlite_master
        WHERE type='index' AND tbl_name='validated_corrections'
    """)
    indexes = [row[0] for row in cursor.fetchall()]
    
    expected_indexes = [
        'idx_validated_corrections_hash',
        'idx_validated_corrections_commit',
        'idx_validated_corrections_type'
    ]
    
    missing_idx = [i for i in expected_indexes if i not in indexes]
    
    if not missing_idx:
        print(f"  {Fore.GREEN}✅ Todos os 3 índices criados{Style.RESET_ALL}")
    else:
        print(f"  {Fore.YELLOW}⚠️  Índices faltando: {missing_idx}{Style.RESET_ALL}")
    
    conn.close()
    return True

def test_table_integrity():
    """Testa integridade de todas as tabelas críticas."""
    print_section("TESTE 2: Integridade das Tabelas Críticas")
    
    from doxoade.core_database import get_db_connection
    
    conn = get_db_connection()
    
    critical_tables = [
        'events', 'findings', 'solutions', 'open_incidents',
        'solution_templates', 'command_history', 'knowledge_lexicon',
        'validated_corrections', 'operational_logs'
    ]
    
    all_ok = True
    
    for table in critical_tables:
        try:
            cursor = conn.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  {Fore.GREEN}✅ {table:<25} {count:>6} registros{Style.RESET_ALL}")
        except Exception as e:
            print(f"  {Fore.RED}❌ {table:<25} ERRO: {e}{Style.RESET_ALL}")
            all_ok = False
    
    conn.close()
    return all_ok

def test_alexandria_persistence():
    """Testa a persistência assíncrona da Alexandria."""
    print_section("TESTE 3: Persistência Assíncrona (Alexandria)")
    
    from doxoade.core_database import get_db_connection
    from doxoade.tools.alexandria.engine import alexandria_write, alexandria_flush
    
    # Insere um registro de teste
    test_hash = f"test_alexandria_{int(time.time())}"
    
    alexandria_write("""
        INSERT INTO validated_corrections
        (finding_hash, commit_hash, correction_type, validated_by,
         confidence, timestamp, file_path, line_num,
         error_type, error_message, original_code, corrected_code)
        VALUES (?, ?, 'TEST', 'ALEXANDRIA', 0.99, ?, 'test.py', 1, 'TEST', 'Test message', 'old', 'new')
    """, (test_hash, 'TEST_COMMIT', time.strftime('%Y-%m-%dT%H:%M:%S')))
    
    print(f"  Inserido registro de teste: {test_hash}")
    
    # Força flush
    print(f"  Aguardando flush assíncrono...")
    flush_ok = alexandria_flush(timeout=5.0)
    
    if flush_ok:
        print(f"  {Fore.GREEN}✅ Flush completado{Style.RESET_ALL}")
    else:
        print(f"  {Fore.YELLOW}⚠️  Flush timeout (dados podem não estar persistidos){Style.RESET_ALL}")
    
    # Aguarda um pouco mais
    time.sleep(0.5)
    
    # Verifica se foi persistido
    conn = get_db_connection()
    cursor = conn.execute("""
        SELECT COUNT(*) FROM validated_corrections WHERE finding_hash = ?
    """, (test_hash,))
    
    count = cursor.fetchone()[0]
    conn.close()
    
    if count > 0:
        print(f"  {Fore.GREEN}✅ Registro persistido com sucesso{Style.RESET_ALL}")
        
        # Limpa registro de teste
        conn = get_db_connection()
        conn.execute("DELETE FROM validated_corrections WHERE finding_hash = ?", (test_hash,))
        conn.commit()
        conn.close()
        print(f"  {Fore.GREEN}✅ Registro de teste removido{Style.RESET_ALL}")
        
        return True
    else:
        print(f"  {Fore.RED}❌ Registro NÃO foi persistido{Style.RESET_ALL}")
        return False

def test_learning_pipeline():
    """Testa o pipeline completo de aprendizado."""
    print_section("TESTE 4: Pipeline de Aprendizado (LearningEngine + Lázaro v3.2)")
    
    from doxoade.core_database import get_db_connection
    from doxoade.learning import LearningEngine
    from doxoade.tools.alexandria.engine import alexandria_flush
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Cria incidente de teste
    test_hash = f"test_learning_{int(time.time())}"
    incident = {
        'finding_hash': test_hash,
        'file': 'doxoade/test_syntax_crash.py',
        'line': 4,
        'message': "SyntaxError: invalid syntax",
        'category': 'SYNTAX'
    }
    
    original_code = """def test():
    x = 1
    rom test import something
    return x
"""
    
    corrected_code = """def test():
    x = 1
    from test import something
    return x
"""
    
    print(f"  Incidente: {incident['message']}")
    print(f"  Arquivo: {incident['file']}:{incident['line']}")
    
    # Executa LearningEngine
    engine = LearningEngine(cursor)
    success = engine.learn_from_incident(incident, corrected_code, original_code)
    
    if success:
        print(f"  {Fore.GREEN}✅ LearningEngine reportou sucesso{Style.RESET_ALL}")
    else:
        print(f"  {Fore.YELLOW}⚠️  LearningEngine não aprendeu (pode ser esperado){Style.RESET_ALL}")
    
    # Força flush
    alexandria_flush(timeout=5.0)
    time.sleep(0.5)
    
    # Verifica validated_corrections
    cursor = conn.execute("""
        SELECT COUNT(*) FROM validated_corrections WHERE finding_hash = ?
    """, (test_hash,))
    vc_count = cursor.fetchone()[0]
    
    if vc_count > 0:
        print(f"  {Fore.GREEN}✅ Registro em 'validated_corrections'{Style.RESET_ALL}")
    else:
        print(f"  {Fore.RED}❌ Nenhum registro em 'validated_corrections'{Style.RESET_ALL}")
    
    # Verifica knowledge_lexicon
    cursor = conn.execute("""
        SELECT COUNT(*) FROM knowledge_lexicon
        WHERE finding_hash = ? AND tags LIKE '%VALIDATED%'
    """, (test_hash,))
    kl_count = cursor.fetchone()[0]
    
    if kl_count > 0:
        print(f"  {Fore.GREEN}✅ Registro em 'knowledge_lexicon' (VALIDATED){Style.RESET_ALL}")
    else:
        print(f"  {Fore.YELLOW}⚠️  Nenhum registro VALIDATED em 'knowledge_lexicon'{Style.RESET_ALL}")
    
    # Limpa registros de teste
    conn.execute("DELETE FROM validated_corrections WHERE finding_hash = ?", (test_hash,))
    conn.execute("DELETE FROM knowledge_lexicon WHERE finding_hash = ?", (test_hash,))
    conn.commit()
    conn.close()
    
    return vc_count > 0 and kl_count > 0

def test_db_stats():
    """Mostra estatísticas finais do banco."""
    print_section("TESTE 5: Estatísticas Finais do Banco")
    
    from doxoade.core_database import get_db_stats
    
    stats = get_db_stats()
    
    print(f"  Integridade: {stats.get('integrity')}")
    print(f"  Tamanho: {stats.get('size_mb')} MB")
    print(f"  Bloat: {stats.get('bloat_pct')}%")
    print()
    print(f"  Contagem de Tabelas:")
    
    for table, count in stats.get('counts', {}).items():
        marker = f"{Fore.GREEN}✅{Style.RESET_ALL}" if count > 0 else f"{Fore.DIM}0{Style.RESET_ALL}"
        print(f"    - {table:<25} {count:>6} registros {marker}")
    
    return True

def main():
    print_header("SELF-TEST COMPLETO DO DATABASE DOXOADE")
    
    results = []
    
    # Executa todos os testes
    results.append(("Migração v136", test_migration()))
    results.append(("Integridade das Tabelas", test_table_integrity()))
    results.append(("Persistência Alexandria", test_alexandria_persistence()))
    results.append(("Pipeline de Aprendizado", test_learning_pipeline()))
    results.append(("Estatísticas Finais", test_db_stats()))
    
    # Resumo
    print_header("RESUMO DOS TESTES")
    
    all_passed = True
    for name, passed in results:
        status = f"{Fore.GREEN}✅ PASSOU{Style.RESET_ALL}" if passed else f"{Fore.RED}❌ FALHOU{Style.RESET_ALL}"
        print(f"  {status} : {name}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print(f"{Fore.GREEN}{Style.BRIGHT}🎉 TODOS OS TESTES PASSARAM!{Style.RESET_ALL}")
        print(f"{Fore.GREEN}O database está funcional e pronto para uso.{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}{Style.BRIGHT}⚠️  ALGUNS TESTES FALHARAM{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Verifique os logs acima para detalhes.{Style.RESET_ALL}")
    
    print()
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
