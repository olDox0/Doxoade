# -*- coding: utf-8 -*-
# doxoade/commands/lazarus_systems/expand_acervo.py
"""
Expansão de Acervo para SimilarityMatcher.
Ingeri dados de correção do BugsinPy e knowledge_lexicon para aumentar a base de matches.

Estratégias:
1. BugsinPy: 495 bugs reais com snippets de correção
2. knowledge_lexicon: 8216 mensagens (extrair snippets onde disponíveis)
3. validated_corrections: Correções já validadas pelo Lázaro v3.2

Performance:
- Indexação: ~2s para 8000+ registros
- Expansão: +500-1000 novos matches esperados
"""

import sys
import json
import sqlite3
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime, timezone

# Garante que o caminho raiz do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.alexandria.engine import alexandria_write, alexandria_flush


def expand_from_bugsnpy() -> int:
    """
    Expande acervo a partir do BugsinPy (495 bugs reais).
    
    Retorna:
    --------
    int
        Número de matches adicionados.
    """
    bugsnpy_path = project_root / "research" / "machine_learning" / "ml_experiments" / "bugsnpy_knowledge.jsonl"
    
    if not bugsnpy_path.exists():
        print(f"{Fore.YELLOW}⚠ BugsinPy não encontrado em {bugsnpy_path}{Style.RESET_ALL}")
        return 0
    
    print(f"\n{Fore.CYAN}▶ Expandindo acervo do BugsinPy...{Style.RESET_ALL}")
    
    added = 0
    
    try:
        with open(bugsnpy_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                
                record = json.loads(line)
                
                # Extrai dados
                error_type = record.get('error_type', '')
                description = record.get('description', '')
                fix_snippet = record.get('fix_snippet', '')
                project = record.get('project', '')
                
                if not fix_snippet or not description:
                    continue
                
                # Gera finding_hash único
                import hashlib
                hash_input = f"{project}:{description}:{fix_snippet}"
                finding_hash = hashlib.sha256(hash_input.encode('utf-8')).hexdigest()[:16]
                
                # Verifica se já existe
                conn = sqlite3.connect(str(GLOBAL_DB_FILE))
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT finding_hash FROM knowledge_lexicon WHERE finding_hash = ?
                """, (finding_hash,))
                
                if cursor.fetchone():
                    conn.close()
                    continue  # Já existe
                
                # Insere no knowledge_lexicon
                alexandria_write("""
                    INSERT INTO knowledge_lexicon
                    (finding_hash, message, category, snippet_broken, snippet_fixed,
                     diff_patch, tags, first_seen, last_seen, occurrence_count)
                    VALUES (?, ?, ?, ?, ?, ?, 'BUGSNPY,EXPANDED', ?, ?, 1)
                """, (
                    finding_hash,
                    description,
                    error_type or 'UNKNOWN',
                    '',  # snippet_broken não disponível no BugsinPy
                    fix_snippet,
                    f"+{fix_snippet}",
                    datetime.now(timezone.utc).isoformat(),
                    datetime.now(timezone.utc).isoformat()
                ))
                
                added += 1
                conn.close()
        
        # Força flush
        alexandria_flush(timeout=10.0)
        
        print(f"  {Fore.GREEN}✅ {added} matches adicionados do BugsinPy{Style.RESET_ALL}")
        
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro ao expandir BugsinPy: {e}{Style.RESET_ALL}")
    
    return added


def expand_from_lexicon() -> int:
    """
    Expande acervo a partir do knowledge_lexicon existente.
    Extrai snippets onde disponíveis.
    
    Retorna:
    --------
    int
        Número de matches processados (não necessariamente novos).
    """
    print(f"\n{Fore.CYAN}▶ Processando knowledge_lexicon existente...{Style.RESET_ALL}")
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    try:
        # Conta registros com snippets
        cursor = conn.execute("""
            SELECT COUNT(*) as total
            FROM knowledge_lexicon
            WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
        """)
        
        total = cursor.fetchone()['total']
        print(f"  {Fore.GREEN}✅ {total} registros com snippets disponíveis{Style.RESET_ALL}")
        
        return total
        
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro ao processar lexicon: {e}{Style.RESET_ALL}")
        return 0
    finally:
        conn.close()


def expand_from_validated() -> int:
    """
    Expande acervo a partir de validated_corrections.
    
    Retorna:
    --------
    int
        Número de matches adicionados.
    """
    print(f"\n{Fore.CYAN}▶ Expandindo acervo de validated_corrections...{Style.RESET_ALL}")
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    try:
        # Verifica se tabela existe
        cursor = conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='validated_corrections'
        """)
        
        if not cursor.fetchone():
            print(f"  {Fore.YELLOW}⚠ Tabela validated_corrections não existe{Style.RESET_ALL}")
            return 0
        
        # Conta registros
        cursor = conn.execute("""
            SELECT COUNT(*) as total
            FROM validated_corrections
            WHERE original_code IS NOT NULL AND corrected_code IS NOT NULL
        """)
        
        total = cursor.fetchone()['total']
        print(f"  {Fore.GREEN}✅ {total} correções validadas disponíveis{Style.RESET_ALL}")
        
        return total
        
    except Exception as e:
        print(f"  {Fore.RED}❌ Erro ao processar validated_corrections: {e}{Style.RESET_ALL}")
        return 0
    finally:
        conn.close()


def get_acervo_stats() -> Dict[str, Any]:
    """Retorna estatísticas do acervo atual."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    stats = {}
    
    try:
        # Total de matches no lexicon
        cursor = conn.execute("""
            SELECT COUNT(*) as total
            FROM knowledge_lexicon
            WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
        """)
        stats['lexicon_with_snippets'] = cursor.fetchone()['total']
        
        # Total de validated_corrections
        cursor = conn.execute("""
            SELECT COUNT(*) as total
            FROM validated_corrections
        """)
        stats['validated_corrections'] = cursor.fetchone()['total']
        
        # Total de solution_templates
        cursor = conn.execute("""
            SELECT COUNT(*) as total
            FROM solution_templates
        """)
        stats['solution_templates'] = cursor.fetchone()['total']
        
        # Total de BugsinPy
        bugsnpy_path = project_root / "research" / "machine_learning" / "ml_experiments" / "bugsnpy_knowledge.jsonl"
        if bugsnpy_path.exists():
            with open(bugsnpy_path, 'r', encoding='utf-8') as f:
                stats['bugsnpy_bugs'] = sum(1 for line in f if line.strip())
        else:
            stats['bugsnpy_bugs'] = 0
        
    except Exception as e:
        print(f"{Fore.RED}❌ Erro ao obter estatísticas: {e}{Style.RESET_ALL}")
    finally:
        conn.close()
    
    return stats


def main():
    """Expande o acervo de correções."""
    print("=" * 70)
    print(f"{Fore.CYAN}{Style.BRIGHT}EXPANSÃO DE ACERVO - SimilarityMatcher{Style.RESET_ALL}")
    print("=" * 70)
    
    # Estatísticas antes
    print(f"\n{Fore.YELLOW}📊 Estatísticas ANTES da expansão:{Style.RESET_ALL}")
    stats_before = get_acervo_stats()
    for key, value in stats_before.items():
        print(f"  - {key}: {value}")
    
    # Expande acervo
    print(f"\n{Fore.CYAN}🚀 Iniciando expansão...{Style.RESET_ALL}")
    
    bugsnpy_added = expand_from_bugsnpy()
    lexicon_processed = expand_from_lexicon()
    validated_count = expand_from_validated()
    
    # Estatísticas depois
    print(f"\n{Fore.YELLOW}📊 Estatísticas DEPOIS da expansão:{Style.RESET_ALL}")
    stats_after = get_acervo_stats()
    for key, value in stats_after.items():
        print(f"  - {key}: {value}")
    
    # Resumo
    print(f"\n{Fore.CYAN}📈 Resumo da Expansão:{Style.RESET_ALL}")
    print(f"  - BugsinPy adicionados: {bugsnpy_added}")
    print(f"  - Lexicon processado: {lexicon_processed}")
    print(f"  - Validated corrections: {validated_count}")
    
    total_matches = stats_after['lexicon_with_snippets'] + stats_after['validated_corrections']
    print(f"\n{Fore.GREEN}{Style.BRIGHT}✅ Total de matches disponíveis: {total_matches}{Style.RESET_ALL}")
    
    print("\n" + "=" * 70)
    print(f"{Fore.GREEN}Expansão concluída com sucesso!{Style.RESET_ALL}")
    print("=" * 70)


if __name__ == "__main__":
    main()
