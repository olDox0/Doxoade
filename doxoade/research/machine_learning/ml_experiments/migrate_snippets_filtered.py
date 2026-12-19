# doxoade/research/machine_learning/ml_experiments/migrate_snippets_filtered.py
"""
Migração de Snippets com Filtros de Qualidade.
Objetivo: Preencher diff_patch e solution_id no knowledge_lexicon,
          filtrando placeholders e snippets de baixa qualidade.
"""
import sys
import sqlite3
import re
from pathlib import Path
from collections import Counter

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


# ==========================================
# FILTROS DE QUALIDADE
# ==========================================
PLACEHOLDER_PATTERNS = [
    r'^import antigravity\s*$',  # Easter egg do Python
    r'^#\s*placeholder\s*$',
    r'^#\s*todo\s*$',
    r'^#\s*fixme\s*$',
    r'^#\s*xxx\s*$',
    r'^pass\s*$',  # Apenas 'pass'
    r'^\.\.\.\s*$',  # Apenas '...'
]

MIN_SNIPPET_LENGTH = 10  # caracteres
MIN_CODE_LINES = 2  # linhas de código real


def is_placeholder(snippet: str) -> bool:
    """Verifica se o snippet é um placeholder conhecido."""
    if not snippet:
        return True
    
    snippet_clean = snippet.strip()
    
    # Verificar padrões conhecidos
    for pattern in PLACEHOLDER_PATTERNS:
        if re.match(pattern, snippet_clean, re.IGNORECASE):
            return True
    
    # Verificar comprimento mínimo
    if len(snippet_clean) < MIN_SNIPPET_LENGTH:
        return True
    
    # Verificar se é apenas comentários
    lines = [l.strip() for l in snippet_clean.split('\n') if l.strip()]
    code_lines = [l for l in lines if not l.startswith('#')]
    if len(code_lines) < MIN_CODE_LINES:
        return True
    
    return False


def extract_snippet_from_diff(diff_content: str) -> str:
    """
    Extrai snippet_fixed de um diff (linhas adicionadas).
    
    Args:
        diff_content: Conteúdo do diff (unified diff format)
    
    Returns:
        Snippet com as linhas adicionadas (sem o prefixo +)
    """
    if not diff_content:
        return ""
    
    # Extrair linhas adicionadas (começam com +, mas não +++ que é header)
    lines = diff_content.split('\n')
    added_lines = []
    
    for line in lines:
        # Ignorar headers do diff
        if line.startswith('+++') or line.startswith('---'):
            continue
        # Capturar linhas adicionadas
        if line.startswith('+'):
            added_lines.append(line[1:])  # Remove o '+'
    
    # Retornar snippet limpo
    snippet = '\n'.join(added_lines).strip()
    
    # Limitar tamanho (evitar snippets gigantes)
    if len(snippet) > 500:
        snippet = snippet[:500] + "..."
    
    return snippet


def migrate_snippets_filtered(dry_run: bool = True):
    """
    Migra diffs de solutions para knowledge_lexicon com filtros de qualidade.
    
    Args:
        dry_run: Se True, apenas mostra o que seria feito (não grava)
    """
    print("\n[INFO] Migração de Snippets com Filtros de Qualidade")
    print("=" * 70)
    
    if dry_run:
        print("  ⚠️  Modo DRY-RUN (apenas visualização)")
    else:
        print("  🔧 Modo EXECUÇÃO (vai gravar no banco)")
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    try:
        # 1. Contar soluções disponíveis
        print("\n[1/7] Contando soluções disponíveis...")
        solutions_count = conn.execute('SELECT COUNT(*) FROM solutions').fetchone()[0]
        print(f"  → {solutions_count} soluções encontradas")
        
        # 2. Encontrar correspondências por finding_hash
        print("\n[2/7] Encontrando correspondências por finding_hash...")
        matches = conn.execute("""
            SELECT 
                kl.finding_hash,
                kl.message,
                kl.category,
                kl.snippet_fixed as current_snippet,
                s.id as solution_id,
                s.stable_content as diff_content
            FROM knowledge_lexicon kl
            JOIN solutions s ON kl.finding_hash = s.finding_hash
            WHERE kl.solution_id IS NULL
              AND s.stable_content IS NOT NULL
              AND s.stable_content != ''
        """).fetchall()
        
        print(f"  → {len(matches)} correspondências encontradas")
        
        if not matches:
            print("\n  ⚠️  Nenhuma correspondência encontrada!")
            return
        
        # 3. Aplicar filtros de qualidade
        print("\n[3/7] Aplicando filtros de qualidade...")
        
        stats = {
            'total': len(matches),
            'valid': 0,
            'placeholder': 0,
            'empty_diff': 0,
            'empty_snippet': 0,
            'already_has_snippet': 0,
        }
        
        valid_matches = []
        
        for match in matches:
            diff_content = match['diff_content']
            current_snippet = match['current_snippet']
            
            # Extrair snippet do diff
            snippet_fixed = extract_snippet_from_diff(diff_content)
            
            # Filtro 1: Diff vazio
            if not diff_content or len(diff_content.strip()) < 50:
                stats['empty_diff'] += 1
                continue
            
            # Filtro 2: Snippet extraído vazio
            if not snippet_fixed:
                stats['empty_snippet'] += 1
                continue
            
            # Filtro 3: Placeholder
            if is_placeholder(snippet_fixed):
                stats['placeholder'] += 1
                continue
            
            # Filtro 4: Já tem snippet (manter o existente)
            if current_snippet and not is_placeholder(current_snippet):
                stats['already_has_snippet'] += 1
                # Ainda assim, atualizar solution_id e diff_patch
                valid_matches.append({
                    **dict(match),
                    'snippet_fixed': current_snippet,  # Manter existente
                    'update_snippet': False,
                })
                continue
            
            # Válido
            stats['valid'] += 1
            valid_matches.append({
                **dict(match),
                'snippet_fixed': snippet_fixed,
                'update_snippet': True,
            })
        
        print(f"\n  Estatísticas de filtragem:")
        print(f"    Total de correspondências: {stats['total']}")
        print(f"    Válidas (código real): {stats['valid']}")
        print(f"    Placeholders filtrados: {stats['placeholder']}")
        print(f"    Diffs vazios: {stats['empty_diff']}")
        print(f"    Snippets vazios: {stats['empty_snippet']}")
        print(f"    Já têm snippet válido: {stats['already_has_snippet']}")
        print(f"    Total a atualizar: {len(valid_matches)}")
        
        if not valid_matches:
            print("\n  ❌ Nenhum registro válido após filtragem.")
            return
        
        # 4. Processar correspondências válidas
        print("\n[4/7] Processando correspondências válidas...")
        
        updated_count = 0
        snippet_updated_count = 0
        
        for i, match in enumerate(valid_matches, 1):
            finding_hash = match['finding_hash']
            solution_id = match['solution_id']
            diff_content = match['diff_content']
            snippet_fixed = match['snippet_fixed']
            update_snippet = match['update_snippet']
            
            if dry_run:
                if i <= 10:  # Mostrar apenas os 10 primeiros
                    print(f"\n  [{i}] Hash: {finding_hash[:16]}...")
                    print(f"      Solution ID: {solution_id}")
                    print(f"      Diff length: {len(diff_content)} chars")
                    print(f"      Snippet length: {len(snippet_fixed)} chars")
                    print(f"      Update snippet: {update_snippet}")
                    if snippet_fixed:
                        print(f"      Snippet preview: {snippet_fixed[:80]}...")
            else:
                # Atualizar knowledge_lexicon
                if update_snippet:
                    conn.execute("""
                        UPDATE knowledge_lexicon
                        SET solution_id = ?,
                            diff_patch = ?,
                            snippet_fixed = ?
                        WHERE finding_hash = ?
                    """, (solution_id, diff_content, snippet_fixed, finding_hash))
                    snippet_updated_count += 1
                else:
                    # Apenas atualizar solution_id e diff_patch
                    conn.execute("""
                        UPDATE knowledge_lexicon
                        SET solution_id = ?,
                            diff_patch = ?
                        WHERE finding_hash = ?
                    """, (solution_id, diff_content, finding_hash))
                
                updated_count += 1
            
            if i % 50 == 0:
                print(f"    Processados {i}/{len(valid_matches)}...")
        
        if dry_run and len(valid_matches) > 10:
            print(f"\n  ... e mais {len(valid_matches) - 10} registros")
        
        # 5. Commit (se não for dry-run)
        if not dry_run:
            print("\n[5/7] Gravando alterações...")
            conn.commit()
            print(f"  ✅ {updated_count} registros atualizados")
            print(f"  ✅ {snippet_updated_count} snippets extraídos de diffs")
        else:
            print("\n[5/7] Dry-run concluído (nenhuma alteração gravada)")
        
        # 6. Verificar resultado
        print("\n[6/7] Verificando resultado...")
        
        with_solution = conn.execute("""
            SELECT COUNT(*) FROM knowledge_lexicon
            WHERE solution_id IS NOT NULL
        """).fetchone()[0]
        
        with_diff = conn.execute("""
            SELECT COUNT(*) FROM knowledge_lexicon
            WHERE diff_patch IS NOT NULL AND diff_patch != ''
        """).fetchone()[0]
        
        with_snippet = conn.execute("""
            SELECT COUNT(*) FROM knowledge_lexicon
            WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
        """).fetchone()[0]
        
        print(f"  → Lexicon com solution_id: {with_solution}")
        print(f"  → Lexicon com diff_patch: {with_diff}")
        print(f"  → Lexicon com snippet_fixed: {with_snippet}")
        
        # 7. Resumo final
        print("\n[7/7] Resumo final:")
        print("-" * 70)
        print(f"  Total de solutions: {solutions_count}")
        print(f"  Correspondências encontradas: {len(matches)}")
        print(f"  Válidas após filtro: {len(valid_matches)}")
        print(f"  Placeholders excluídos: {stats['placeholder']}")
        print(f"  Taxa de qualidade: {len(valid_matches)/len(matches)*100:.1f}%")
        
    except Exception as e:
        print(f"\n  ❌ Erro durante migração: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        conn.close()
    
    print(f"\n[OK] Migração {'concluída (dry-run)' if dry_run else 'executada'}.\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Migra diffs de solutions para knowledge_lexicon com filtros de qualidade")
    parser.add_argument('--execute', action='store_true', help='Executa a migração (default: dry-run)')
    
    args = parser.parse_args()
    dry_run = not args.execute
    
    migrate_snippets_filtered(dry_run=dry_run)
