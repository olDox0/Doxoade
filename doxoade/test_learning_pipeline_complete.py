#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste COMPLETO do Pipeline de Aprendizado
Simula o fluxo real do save.py com diff de código
"""
import sys
import os
import time
from pathlib import Path

# Garante que o caminho do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.core_database import init_db, get_db_connection
from doxoade.learning import LearningEngine
from doxoade.tools.alexandria.engine import alexandria_flush
from doxoade.tools.doxcolors import Fore, Style

def test_complete_learning_pipeline():
    """Testa o pipeline completo com diff de código"""
    print("=" * 70)
    print(f"{Fore.CYAN}{Style.BRIGHT}TESTE COMPLETO: Pipeline de Aprendizado{Style.RESET_ALL}")
    print("=" * 70)
    
    # Inicializa o banco
    init_db()
    
    # Cria um incidente simulado
    incident = {
        'finding_hash': 'test_hash_complete_123',
        'file': 'doxoade/test_syntax_crash.py',
        'line': 4,
        'message': "SyntaxError: invalid syntax",
        'category': 'SYNTAX'
    }
    
    # Simula o código ANTES da correção (com erro)
    original_code = """def test():
    x = 1
    rom test import something  # Erro: 'rom' em vez de 'from'
    return x
"""
    
    # Simula o código DEPOIS da correção
    corrected_code = """def test():
    x = 1
    from test import something  # Corrigido: 'from'
    return x
"""
    
    print(f"\n{Fore.YELLOW}Incidente:{Style.RESET_ALL}")
    print(f"  Arquivo: {incident['file']}")
    print(f"  Linha: {incident['line']}")
    print(f"  Mensagem: {incident['message']}")
    print(f"  Categoria: {incident['category']}")
    
    print(f"\n{Fore.YELLOW}Código Original (com erro):{Style.RESET_ALL}")
    for i, line in enumerate(original_code.splitlines(), 1):
        marker = ">>>" if i == incident['line'] else "   "
        print(f"  {marker} {i:3} | {line}")
    
    print(f"\n{Fore.YELLOW}Código Corrigido:{Style.RESET_ALL}")
    for i, line in enumerate(corrected_code.splitlines(), 1):
        marker = ">>>" if i == incident['line'] else "   "
        print(f"  {marker} {i:3} | {line}")
    
    # Executa o LearningEngine
    print(f"\n{Fore.CYAN}▶ Executando LearningEngine.learn_from_incident...{Style.RESET_ALL}")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        engine = LearningEngine(cursor)
        success = engine.learn_from_incident(incident, corrected_code, original_code)
        
        if success:
            print(f"  {Fore.GREEN}✅ LearningEngine reportou sucesso!{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ LearningEngine NÃO aprendeu{Style.RESET_ALL}")
        
        # 🛑 FORÇA PERSISTÊNCIA ASSÍNCRONA
        print(f"\n{Fore.CYAN}▶ Aguardando persistência assíncrona (Alexandria flush)...{Style.RESET_ALL}")
        flush_success = alexandria_flush(timeout=5.0)
        
        if flush_success:
            print(f"  {Fore.GREEN}✅ Flush completado com sucesso{Style.RESET_ALL}")
        else:
            print(f"  {Fore.YELLOW}⚠️  Flush timeout (dados podem não estar persistidos){Style.RESET_ALL}")
        
        # Aguarda um pouco mais para garantir que o worker terminou
        time.sleep(0.5)
        
        # Verifica se foi inserido em validated_corrections
        print(f"\n{Fore.CYAN}▶ Consultando tabela 'validated_corrections'...{Style.RESET_ALL}")
        cursor = conn.execute("""
            SELECT finding_hash, commit_hash, correction_type, validated_by, 
                   confidence, file_path, line_num, error_type
            FROM validated_corrections 
            WHERE finding_hash = ?
        """, (incident['finding_hash'],))
        
        row = cursor.fetchone()
        if row:
            print(f"  {Fore.GREEN}✅ Registro encontrado em 'validated_corrections':{Style.RESET_ALL}")
            print(f"     - Validado por: {row['validated_by']}")
            print(f"     - Confiança: {row['confidence']}")
            print(f"     - Tipo: {row['correction_type']}")
            print(f"     - Arquivo: {row['file_path']}")
            print(f"     - Linha: {row['line_num']}")
            print(f"     - Tipo de Erro: {row['error_type']}")
        else:
            print(f"  {Fore.RED}❌ Nenhum registro encontrado em 'validated_corrections'{Style.RESET_ALL}")
        
        # Verifica se foi inserido em knowledge_lexicon
        print(f"\n{Fore.CYAN}▶ Consultando tabela 'knowledge_lexicon' (snippets)...{Style.RESET_ALL}")
        cursor = conn.execute("""
            SELECT finding_hash, message, category, snippet_broken, snippet_fixed, tags
            FROM knowledge_lexicon 
            WHERE finding_hash = ?
        """, (incident['finding_hash'],))
        
        lex_row = cursor.fetchone()
        if lex_row and lex_row['snippet_fixed']:
            print(f"  {Fore.GREEN}✅ Snippet de correção salvo no 'knowledge_lexicon':{Style.RESET_ALL}")
            print(f"     - Mensagem: {lex_row['message'][:50]}...")
            print(f"     - Categoria: {lex_row['category']}")
            print(f"     - Tags: {lex_row['tags']}")
            print(f"     - Snippet Broken: {repr(lex_row['snippet_broken'][:40])}...")
            print(f"     - Snippet Fixed: {repr(lex_row['snippet_fixed'][:40])}...")
        else:
            print(f"  {Fore.YELLOW}⚠️  Snippet não encontrado ou vazio no 'knowledge_lexicon'{Style.RESET_ALL}")
        
        # Verifica se foi inserido em solution_templates
        print(f"\n{Fore.CYAN}▶ Consultando tabela 'solution_templates'...{Style.RESET_ALL}")
        cursor = conn.execute("""
            SELECT problem_pattern, solution_template, category, confidence, type
            FROM solution_templates 
            WHERE problem_pattern LIKE '%SyntaxError%'
        """)
        
        templates = cursor.fetchall()
        if templates:
            print(f"  {Fore.GREEN}✅ {len(templates)} template(s) encontrado(s):{Style.RESET_ALL}")
            for t in templates:
                print(f"     - Pattern: {t['problem_pattern'][:50]}...")
                print(f"       Template: {t['solution_template']}")
                print(f"       Categoria: {t['category']}")
                print(f"       Confiança: {t['confidence']}")
                print(f"       Tipo: {t['type']}")
        else:
            print(f"  {Fore.YELLOW}⚠️  Nenhum template encontrado{Style.RESET_ALL}")
        
        # Estatísticas finais
        print(f"\n{Fore.CYAN}▶ Estatísticas do Banco de Dados:{Style.RESET_ALL}")
        cursor = conn.execute("SELECT COUNT(*) FROM validated_corrections")
        vc_count = cursor.fetchone()[0]
        
        cursor = conn.execute("SELECT COUNT(*) FROM solution_templates")
        st_count = cursor.fetchone()[0]
        
        cursor = conn.execute("SELECT COUNT(*) FROM knowledge_lexicon WHERE tags LIKE '%VALIDATED%'")
        kl_count = cursor.fetchone()[0]
        
        print(f"     - validated_corrections: {vc_count} registros")
        print(f"     - solution_templates: {st_count} registros")
        print(f"     - knowledge_lexicon (VALIDATED): {kl_count} registros")
        
        conn.close()
        
        # Resultado final
        print("\n" + "=" * 70)
        if row and lex_row and templates:
            print(f"{Fore.GREEN}{Style.BRIGHT}🎉 TODOS OS TESTES PASSARAM!{Style.RESET_ALL}")
            print(f"{Fore.GREEN}O sistema de aprendizado está funcionando corretamente.{Style.RESET_ALL}")
            return True
        else:
            print(f"{Fore.RED}{Style.BRIGHT}⚠️  ALGUNS TESTES FALHARAM{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Verifique os logs acima para detalhes.{Style.RESET_ALL}")
            return False
            
    except Exception as e:
        print(f"\n{Fore.RED}❌ Erro no teste: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_complete_learning_pipeline()
    sys.exit(0 if success else 1)
