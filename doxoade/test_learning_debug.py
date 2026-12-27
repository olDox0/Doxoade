#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug Detalhado do Pipeline de Aprendizado
Rastreia cada passo para identificar onde falha
"""
import sys
import os
import time
import traceback
from pathlib import Path

# Garante que o caminho do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.tools.doxcolors import Fore, Style

def print_step(step_num, message):
    print(f"\n{Fore.CYAN}{Style.BRIGHT}[PASSO {step_num}]{Style.RESET_ALL} {message}")
    print("-" * 70)

def test_learning_pipeline_debug():
    """Debug completo do pipeline com logging detalhado"""
    print("=" * 70)
    print(f"{Fore.CYAN}{Style.BRIGHT}DEBUG: Pipeline de Aprendizado{Style.RESET_ALL}")
    print("=" * 70)
    
    # Importa módulos necessários
    from doxoade.core_database import get_db_connection
    from doxoade.learning import LearningEngine
    from doxoade.tools.alexandria.engine import alexandria_flush
    
    # Cria incidente de teste
    incident = {
        'finding_hash': 'test_debug_123',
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
    
    print(f"\n{Fore.YELLOW}Incidente de teste:{Style.RESET_ALL}")
    print(f"  Hash: {incident['finding_hash']}")
    print(f"  Arquivo: {incident['file']}")
    print(f"  Linha: {incident['line']}")
    print(f"  Mensagem: {incident['message']}")
    print(f"  Categoria: {incident['category']}")
    
    # PASSO 1: Inicializar LearningEngine
    print_step(1, "Inicializando LearningEngine")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        engine = LearningEngine(cursor)
        print(f"  {Fore.GREEN}✅ LearningEngine criado{Style.RESET_ALL}")
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro ao criar LearningEngine: {e}{Style.RESET_ALL}")
        traceback.print_exc()
        return False
    
    # PASSO 2: Verificar se Lázaro está disponível
    print_step(2, "Verificando disponibilidade do Lázaro v3.2")
    try:
        lazaro = engine._get_lazaro()
        if lazaro:
            print(f"  {Fore.GREEN}✅ Lázaro v3.2 disponível{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ Lázaro v3.2 NÃO disponível{Style.RESET_ALL}")
            return False
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro ao carregar Lázaro: {e}{Style.RESET_ALL}")
        traceback.print_exc()
        return False
    
    # PASSO 3: Testar _learn_hardcoded_rules
    print_step(3, "Testando _learn_hardcoded_rules")
    try:
        result = engine._learn_hardcoded_rules(incident)
        print(f"  Resultado: {result}")
        if result:
            print(f"  {Fore.GREEN}✅ Aprendeu regra hardcoded{Style.RESET_ALL}")
        else:
            print(f"  {Fore.YELLOW}⚠️  Não aprendeu regra hardcoded{Style.RESET_ALL}")
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro em _learn_hardcoded_rules: {e}{Style.RESET_ALL}")
        traceback.print_exc()
    
    # PASSO 4: Testar _validate_with_lazaro
    print_step(4, "Testando _validate_with_lazaro")
    try:
        print(f"  Chamando _validate_with_lazaro...")
        result = engine._validate_with_lazaro(incident, original_code, corrected_code)
        print(f"  Resultado: {result}")
        if result:
            print(f"  {Fore.GREEN}✅ Validação com Lázaro passou{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ Validação com Lázaro FALHOU{Style.RESET_ALL}")
            print(f"  {Fore.YELLOW}Isso explica por que validated_corrections está vazio!{Style.RESET_ALL}")
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro em _validate_with_lazaro: {e}{Style.RESET_ALL}")
        traceback.print_exc()
        return False
    
    # PASSO 5: Verificar se alexandria_flush funciona
    print_step(5, "Testando alexandria_flush")
    try:
        print(f"  Chamando alexandria_flush...")
        flush_result = alexandria_flush(timeout=5.0)
        if flush_result:
            print(f"  {Fore.GREEN}✅ Flush completado{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ Flush FALHOU (timeout){Style.RESET_ALL}")
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro no flush: {e}{Style.RESET_ALL}")
        traceback.print_exc()
    
    # Aguarda um pouco mais
    time.sleep(1.0)
    
    # PASSO 6: Verificar validated_corrections
    print_step(6, "Verificando tabela validated_corrections")
    try:
        cursor = conn.execute("""
            SELECT COUNT(*) FROM validated_corrections WHERE finding_hash = ?
        """, (incident['finding_hash'],))
        count = cursor.fetchone()[0]
        print(f"  Registros encontrados: {count}")
        if count > 0:
            print(f"  {Fore.GREEN}✅ Dados persistidos em validated_corrections{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ NENHUM registro em validated_corrections{Style.RESET_ALL}")
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro ao consultar validated_corrections: {e}{Style.RESET_ALL}")
        traceback.print_exc()
    
    # PASSO 7: Verificar knowledge_lexicon
    print_step(7, "Verificando tabela knowledge_lexicon (VALIDATED)")
    try:
        cursor = conn.execute("""
            SELECT COUNT(*) FROM knowledge_lexicon 
            WHERE finding_hash = ? AND tags LIKE '%VALIDATED%'
        """, (incident['finding_hash'],))
        count = cursor.fetchone()[0]
        print(f"  Registros VALIDATED encontrados: {count}")
        if count > 0:
            print(f"  {Fore.GREEN}✅ Dados persistidos em knowledge_lexicon{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ NENHUM registro VALIDATED em knowledge_lexicon{Style.RESET_ALL}")
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro ao consultar knowledge_lexicon: {e}{Style.RESET_ALL}")
        traceback.print_exc()
    
    # PASSO 8: Testar learn_from_incident completo
    print_step(8, "Testando learn_from_incident (pipeline completo)")
    try:
        print(f"  Chamando learn_from_incident...")
        result = engine.learn_from_incident(incident, corrected_code, original_code)
        print(f"  Resultado: {result}")
        if result:
            print(f"  {Fore.GREEN}✅ learn_from_incident reportou sucesso{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ learn_from_incident reportou FALHA{Style.RESET_ALL}")
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro em learn_from_incident: {e}{Style.RESET_ALL}")
        traceback.print_exc()
    
    # PASSO 9: Flush final e verificação
    print_step(9, "Flush final e verificação")
    try:
        alexandria_flush(timeout=5.0)
        time.sleep(1.0)
        
        cursor = conn.execute("""
            SELECT COUNT(*) FROM validated_corrections WHERE finding_hash = ?
        """, (incident['finding_hash'],))
        count = cursor.fetchone()[0]
        
        if count > 0:
            print(f"  {Fore.GREEN}✅ SUCESSO: Dados persistidos!{Style.RESET_ALL}")
            return True
        else:
            print(f"  {Fore.RED}❌ FALHA: Dados NÃO persistidos{Style.RESET_ALL}")
            return False
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro na verificação final: {e}{Style.RESET_ALL}")
        traceback.print_exc()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    try:
        success = test_learning_pipeline_debug()
        
        print("\n" + "=" * 70)
        if success:
            print(f"{Fore.GREEN}{Style.BRIGHT}✅ DEBUG COMPLETO: Pipeline funcionando!{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}{Style.BRIGHT}❌ DEBUG COMPLETO: Pipeline com falhas{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Veja os logs acima para identificar o passo que falhou.{Style.RESET_ALL}")
        print("=" * 70)
        
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"\n{Fore.RED}❌ Erro fatal no debug: {e}{Style.RESET_ALL}")
        traceback.print_exc()
        sys.exit(1)
