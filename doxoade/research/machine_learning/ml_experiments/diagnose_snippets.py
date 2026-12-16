# doxoade/research/machine_learning/ml_experiments/diagnose_snippets.py
"""
Diagnóstico do Pipeline de Snippets.
Objetivo: Identificar onde o pipeline quebra e por que 95.8% dos registros
não têm snippet_fixed preenchido.
"""
import sys
import sqlite3
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


def diagnose():
    print("\n[INFO] Diagnóstico do Pipeline de Snippets")
    print("=" * 70)
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    # 1. Schema da tabela knowledge_lexicon
    print("\n[1/6] Schema da tabela knowledge_lexicon:")
    print("-" * 70)
    cols = conn.execute('PRAGMA table_info(knowledge_lexicon)').fetchall()
    for c in cols:
        not_null = "NOT NULL" if c['notnull'] else ""
        print(f"  {c['name']:<20} {c['type']:<15} {not_null}")
    
    # 2. Contagem de snippets
    print("\n[2/6] Contagem de snippets:")
    print("-" * 70)
    total = conn.execute('SELECT COUNT(*) FROM knowledge_lexicon').fetchone()[0]
    with_snippet = conn.execute(
        'SELECT COUNT(*) FROM knowledge_lexicon WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ""'
    ).fetchone()[0]
    with_broken = conn.execute(
        'SELECT COUNT(*) FROM knowledge_lexicon WHERE snippet_broken IS NOT NULL AND snippet_broken != ""'
    ).fetchone()[0]
    with_diff = conn.execute(
        'SELECT COUNT(*) FROM knowledge_lexicon WHERE diff_patch IS NOT NULL AND diff_patch != ""'
    ).fetchone()[0]
    
    print(f"  Total registros: {total}")
    print(f"  Com snippet_fixed: {with_snippet} ({with_snippet/total*100:.1f}%)")
    print(f"  Com snippet_broken: {with_broken} ({with_broken/total*100:.1f}%)")
    print(f"  Com diff_patch: {with_diff} ({with_diff/total*100:.1f}%)")
    
    # 3. Amostra de registros COM snippet
    print("\n[3/6] Amostra de registros COM snippet (primeiros 3):")
    print("-" * 70)
    samples = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed, snippet_broken, diff_patch
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ""
        LIMIT 3
    """).fetchall()
    
    for i, s in enumerate(samples, 1):
        print(f"\n  [{i}] Hash: {s['finding_hash'][:16]}...")
        print(f"      Msg: {s['message'][:60]}...")
        print(f"      Cat: {s['category']}")
        print(f"      Snippet Fixed: {s['snippet_fixed'][:80] if s['snippet_fixed'] else 'NULL'}...")
        print(f"      Snippet Broken: {s['snippet_broken'][:80] if s['snippet_broken'] else 'NULL'}...")
        print(f"      Diff Patch: {s['diff_patch'][:80] if s['diff_patch'] else 'NULL'}...")
    
    # 4. Amostra de registros SEM snippet
    print("\n[4/6] Amostra de registros SEM snippet (primeiros 3):")
    print("-" * 70)
    samples_no = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed, snippet_broken, diff_patch
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NULL OR snippet_fixed = ""
        LIMIT 3
    """).fetchall()
    
    for i, s in enumerate(samples_no, 1):
        print(f"\n  [{i}] Hash: {s['finding_hash'][:16]}...")
        print(f"      Msg: {s['message'][:60]}...")
        print(f"      Cat: {s['category']}")
        print(f"      Snippet Fixed: {s['snippet_fixed'] if s['snippet_fixed'] else 'NULL'}")
        print(f"      Snippet Broken: {s['snippet_broken'] if s['snippet_broken'] else 'NULL'}")
        print(f"      Diff Patch: {s['diff_patch'] if s['diff_patch'] else 'NULL'}")
    
    # 5. Verificar tabela solutions (onde snippets deveriam vir)
    print("\n[5/6] Verificar tabela solutions:")
    print("-" * 70)
    try:
        solutions_count = conn.execute('SELECT COUNT(*) FROM solutions').fetchone()[0]
        print(f"  Total de soluções: {solutions_count}")
        
        # Verificar se solutions têm stable_content
        solutions_with_content = conn.execute(
            'SELECT COUNT(*) FROM solutions WHERE stable_content IS NOT NULL AND stable_content != ""'
        ).fetchone()[0]
        print(f"  Soluções com stable_content: {solutions_with_content}")
        
        # Amostra de solutions
        sample_solutions = conn.execute("""
            SELECT finding_hash, stable_content, commit_hash, file_path
            FROM solutions
            WHERE stable_content IS NOT NULL AND stable_content != ""
            LIMIT 3
        """).fetchall()
        
        if sample_solutions:
            print("\n  Amostra de soluções:")
            for i, s in enumerate(sample_solutions, 1):
                print(f"\n    [{i}] Hash: {s['finding_hash'][:16]}...")
                print(f"        File: {s['file_path']}")
                print(f"        Content: {s['stable_content'][:80]}...")
        else:
            print("\n  ⚠️  Nenhuma solução com stable_content encontrada!")
    except Exception as e:
        print(f"  ⚠️  Erro ao consultar tabela solutions: {e}")
    
    # 6. Verificar tabela open_incidents
    print("\n[6/6] Verificar tabela open_incidents:")
    print("-" * 70)
    try:
        incidents_count = conn.execute('SELECT COUNT(*) FROM open_incidents').fetchone()[0]
        print(f"  Total de incidentes: {incidents_count}")
        
        # Verificar campos de incidentes
        incident_cols = conn.execute('PRAGMA table_info(open_incidents)').fetchall()
        print(f"\n  Schema de open_incidents:")
        for c in incident_cols:
            print(f"    {c['name']:<20} {c['type']:<15}")
    except Exception as e:
        print(f"  ⚠️  Erro ao consultar tabela open_incidents: {e}")
    
    conn.close()
    
    print("\n" + "=" * 70)
    print("[DIAGNÓSTICO]")
    print("-" * 70)
    
    if with_snippet == 0:
        print("  ❌ NENHUM registro tem snippet_fixed!")
        print("  → O pipeline de ingestão não está gravando snippets")
        print("  → Verificar: learning.py, rescue.py, ou script de ingestão original")
    elif with_snippet < total * 0.1:
        print(f"  ⚠️  Apenas {with_snippet/total*100:.1f}% dos registros têm snippet")
        print("  → Pipeline parcialmente quebrado")
        print("  → Verificar: script de ingestão ou learning.py")
    else:
        print(f"  ✅ {with_snippet/total*100:.1f}% dos registros têm snippet")
        print("  → Pipeline funcional")
    
    print(f"\n[OK] Diagnóstico concluído.\n")


if __name__ == "__main__":
    diagnose()