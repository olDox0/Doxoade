# doxoade/research/machine_learning/ml_experiments/analyze_lexicon_quality.py
"""
Análise de Qualidade do Knowledge Lexicon.
Objetivo: Diagnosticar se o problema de snippets não correspondentes é:
  (a) Falta de dados (poucos entries com snippet_fixed)
  (b) Estratégia de busca (TF-IDF encontra matches irrelevantes)
"""
import sys
import sqlite3
from pathlib import Path
from collections import Counter

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


def analyze():
    print("\n[INFO] Análise de Qualidade do Knowledge Lexicon")
    print("=" * 70)
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    # 1. Contagem total
    total = conn.execute("SELECT COUNT(*) FROM knowledge_lexicon").fetchone()[0]
    print(f"\n[1/6] Total de entries: {total}")
    
    # 2. Entries com snippet_fixed não-nulo
    with_snippet = conn.execute("""
        SELECT COUNT(*) FROM knowledge_lexicon 
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
    """).fetchone()[0]
    
    without_snippet = total - with_snippet
    pct_with = (with_snippet / total * 100) if total > 0 else 0
    
    print(f"\n[2/6] Entries com snippet_fixed:")
    print(f"  Com snippet:    {with_snippet:>6} ({pct_with:.1f}%)")
    print(f"  Sem snippet:    {without_snippet:>6} ({100-pct_with:.1f}%)")
    
    if pct_with < 50:
        print(f"\n  {Fore.YELLOW}⚠ ALERTA: Menos de 50% dos entries têm snippet_fixed{Style.RESET_ALL}")
        print(f"  Isso explica por que o TF-IDF retorna snippets não correspondentes.")
    
    # 3. Distribuição de categorias
    print(f"\n[3/6] Distribuição por categoria:")
    categories = conn.execute("""
        SELECT category, COUNT(*) as count
        FROM knowledge_lexicon
        GROUP BY category
        ORDER BY count DESC
    """).fetchall()
    
    for cat in categories:
        cat_name = cat['category'] if cat['category'] else 'NULL'
        print(f"  • {cat_name:<25} {cat['count']:>6}")
    
    # 4. Entries com snippet por categoria
    print(f"\n[4/6] Entries COM snippet por categoria:")
    with_snippet_by_cat = conn.execute("""
        SELECT category, COUNT(*) as count
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
        GROUP BY category
        ORDER BY count DESC
    """).fetchall()
    
    for cat in with_snippet_by_cat:
        cat_name = cat['category'] if cat['category'] else 'NULL'
        print(f"  • {cat_name:<25} {cat['count']:>6}")
    
    # 5. Amostras de entries SEM snippet
    print(f"\n[5/6] Amostras de entries SEM snippet (primeiros 5):")
    samples_no_snippet = conn.execute("""
        SELECT message, category
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NULL OR snippet_fixed = ''
        LIMIT 5
    """).fetchall()
    
    for i, sample in enumerate(samples_no_snippet, 1):
        msg = sample['message'][:80] if sample['message'] else 'NULL'
        cat = sample['category'] if sample['category'] else 'NULL'
        print(f"  {i}. [{cat}] {msg}...")
    
    # 6. Amostras de entries COM snippet
    print(f"\n[6/6] Amostras de entries COM snippet (primeiros 5):")
    samples_with_snippet = conn.execute("""
        SELECT message, category, snippet_fixed
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
        LIMIT 5
    """).fetchall()
    
    for i, sample in enumerate(samples_with_snippet, 1):
        msg = sample['message'][:60] if sample['message'] else 'NULL'
        cat = sample['category'] if sample['category'] else 'NULL'
        snippet = sample['snippet_fixed'][:60] if sample['snippet_fixed'] else 'NULL'
        print(f"  {i}. [{cat}] {msg}...")
        print(f"     → {snippet}...")
    
    conn.close()
    
    # Diagnóstico
    print(f"\n{'=' * 70}")
    print(f"\n[DIAGNÓSTICO]")
    
    if pct_with < 30:
        print(f"  {Fore.RED}✘ Problema CRÍTICO: Apenas {pct_with:.1f}% dos entries têm snippet{Style.RESET_ALL}")
        print(f"  → O TF-IDF encontra matches, mas não há snippets para retornar")
        print(f"  → Solução: Enriquecer o knowledge_lexicon com snippets")
    elif pct_with < 70:
        print(f"  {Fore.YELLOW}⚠ Problema MODERADO: {pct_with:.1f}% dos entries têm snippet{Style.RESET_ALL}")
        print(f"  → O TF-IDF encontra matches, mas muitos não têm snippets")
        print(f"  → Solução: Enriquecer entries críticos ou ajustar limiar")
    else:
        print(f"  {Fore.GREEN}✔ Dados SUFICIENTES: {pct_with:.1f}% dos entries têm snippet{Style.RESET_ALL}")
        print(f"  → O problema é a estratégia de busca (TF-IDF)")
        print(f"  → Solução: Caminho B (híbrido com language/) ou ajustar limiar")
    
    print(f"\n[OK] Análise concluída.\n")


if __name__ == "__main__":
    try:
        from doxoade.tools.doxcolors import Fore, Style
    except ImportError:
        class Fore:
            RED = YELLOW = GREEN = ''
        class Style:
            RESET_ALL = ''
    
    analyze()