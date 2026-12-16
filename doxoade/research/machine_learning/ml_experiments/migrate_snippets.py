# doxoade/research/machine_learning/ml_experiments/migrate_snippets.py
"""
Migração de Snippets: Propagar diffs de solutions para knowledge_lexicon.
Objetivo: Preencher diff_patch e solution_id no knowledge_lexicon.
"""
import sys
import sqlite3
import re
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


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


def migrate_snippets(dry_run: bool = True):
    """
    Migra diffs de solutions para knowledge_lexicon.
    
    Args:
        dry_run: Se True, apenas mostra o que seria feito (não grava)
    """
    print("\n[INFO] Migração de Snippets")
    print("=" * 70)
    
    if dry_run:
        print("  ⚠️  Modo DRY-RUN (apenas visualização)")
    else:
        print("  🔧 Modo EXECUÇÃO (vai gravar no banco)")
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    try:
        # 1. Contar soluções disponíveis
        print("\n[1/5] Contando soluções disponíveis...")
        solutions_count = conn.execute('SELECT COUNT(*) FROM solutions').fetchone()[0]
        print(f"  → {solutions_count} soluções encontradas")
        
        # 2. Encontrar correspondências por finding_hash
        print("\n[2/5] Encontrando correspondências por finding_hash...")
        matches = conn.execute("""
            SELECT 
                kl.finding_hash,
                kl.message,
                kl.category,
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
            print("  → Tentando matching por message...")
            
            # Fallback: matching por message
            matches = conn.execute("""
                SELECT 
                    kl.finding_hash,
                    kl.message,
                    kl.category,
                    s.id as solution_id,
                    s.stable_content as diff_content
                FROM knowledge_lexicon kl
                JOIN solutions s ON kl.message = s.message
                WHERE kl.solution_id IS NULL
                  AND s.stable_content IS NOT NULL
                  AND s.stable_content != ''
                  AND kl.message IS NOT NULL
                  AND kl.message != ''
            """).fetchall()
            
            print(f"  → {len(matches)} correspondências encontradas por message")
        
        if not matches:
            print("\n  ❌ Nenhuma correspondência encontrada. Abortando.")
            return
        
        # 3. Processar correspondências
        print("\n[3/5] Processando correspondências...")
        
        updated_count = 0
        snippet_extracted_count = 0
        
        for match in matches:
            finding_hash = match['finding_hash']
            solution_id = match['solution_id']
            diff_content = match['diff_content']
            
            # Extrair snippet do diff
            snippet_fixed = extract_snippet_from_diff(diff_content)
            
            if dry_run:
                print(f"\n  [{updated_count + 1}] Hash: {finding_hash[:16]}...")
                print(f"      Solution ID: {solution_id}")
                print(f"      Diff length: {len(diff_content)} chars")
                print(f"      Snippet extracted: {len(snippet_fixed)} chars")
                if snippet_fixed:
                    print(f"      Snippet preview: {snippet_fixed[:80]}...")
            else:
                # Atualizar knowledge_lexicon
                conn.execute("""
                    UPDATE knowledge_lexicon
                    SET solution_id = ?,
                        diff_patch = ?,
                        snippet_fixed = COALESCE(?, snippet_fixed)
                    WHERE finding_hash = ?
                """, (solution_id, diff_content, snippet_fixed or None, finding_hash))
                
                updated_count += 1
                if snippet_fixed:
                    snippet_extracted_count += 1
        
        # 4. Commit (se não for dry-run)
        if not dry_run:
            print("\n[4/5] Gravando alterações...")
            conn.commit()
            print(f"  ✅ {updated_count} registros atualizados")
            print(f"  ✅ {snippet_extracted_count} snippets extraídos de diffs")
        else:
            print("\n[4/5] Dry-run concluído (nenhuma alteração gravada)")
        
        # 5. Verificar resultado
        print("\n[5/5] Verificando resultado...")
        
        with_solution = conn.execute("""
            SELECT COUNT(*) FROM knowledge_lexicon
            WHERE solution_id IS NOT NULL
        """).fetchone()[0]
        
        with_diff = conn.execute("""
            SELECT COUNT(*) FROM knowledge_lexicon
            WHERE diff_patch IS NOT NULL AND diff_patch != ''
        """).fetchone()[0]
        
        print(f"  → Lexicon com solution_id: {with_solution}")
        print(f"  → Lexicon com diff_patch: {with_diff}")
        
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
    
    parser = argparse.ArgumentParser(description="Migra diffs de solutions para knowledge_lexicon")
    parser.add_argument('--execute', action='store_true', help='Executa a migração (default: dry-run)')
    
    args = parser.parse_args()
    dry_run = not args.execute
    
    migrate_snippets(dry_run=dry_run)