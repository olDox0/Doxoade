# -*- coding: utf-8 -*-
"""
Build Graph — Script de build inicial do grafo de relações.

Este script constrói o grafo completo (co-ocorrência + Jaccard + word-tree)
a partir dos documentos existentes no banco FTS5 principal.

Fase 2 do Consult 2.0 — Algoritmo de Suporte (Grafo de Relações)

Uso:
    python doxoade/commands/consult_systems/build_graph.py
    # ou
    doxoade consult build-graph
"""
from __future__ import annotations
import os
import sys
import time
from pathlib import Path
from typing import Optional

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

try:
    from .relation_graph import RelationGraph
    from .taxonomy_builder import TaxonomyBuilder
    from .word_tree import WordTree
except ImportError:
    from relation_graph import RelationGraph
    from taxonomy_builder import TaxonomyBuilder
    from word_tree import WordTree


def build_all_graphs(db_path: Optional[Path] = None,
                     docs_db_path: Optional[Path] = None,
                     min_similarity: float = 0.12,
                     verbose: bool = True) -> dict:
    """
    Constrói todos os grafos e estruturas da Fase 2.
    
    Args:
        db_path: Caminho para o banco do grafo.
        docs_db_path: Caminho para o banco FTS5 principal.
        min_similarity: Limiar mínimo de similaridade Jaccard.
        verbose: Se True, imprime progresso.
    
    Returns:
        Dicionário com estatísticas do build.
    """
    if db_path is None:
        db_path = Path.home() / ".doxoade" / "consult_graph.db"
    if docs_db_path is None:
        docs_db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
    
    stats = {
        'graph': {},
        'taxonomy': {},
        'word_tree': {},
        'total_time_ms': 0,
    }
    
    t0 = time.perf_counter()
    
    if verbose:
        print("=" * 70)
        print("🕸️  BUILD GRAPH — Construção do Grafo de Relações (Fase 2)")
        print("=" * 70)
        print(f"\n📂 Banco FTS5: {docs_db_path}")
        print(f"📂 Banco do grafo: {db_path}")
        print(f"📊 Limiar Jaccard: {min_similarity}")
    
    # 1. Constrói o RelationGraph
    if verbose:
        print("\n" + "─" * 70)
        print("📊 [1/3] Construindo RelationGraph (co-ocorrência + Jaccard)...")
    
    try:
        graph = RelationGraph(db_path=db_path, docs_db_path=docs_db_path)
        graph_stats = graph.build_from_docs_db(min_similarity=min_similarity)
        stats['graph'] = graph_stats
        
        if verbose:
            print(f"   ✔ Docs processados: {graph_stats.get('docs', 0)}")
            print(f"   ✔ Termos únicos: {graph_stats.get('terms', 0)}")
            print(f"   ✔ Pares co-ocorrência: {graph_stats.get('cooc_pairs', 0)}")
            print(f"   ✔ Pares similaridade: {graph_stats.get('sim_pairs', 0)}")
    except Exception as e:
        if verbose:
            print(f"   ✖ Erro no RelationGraph: {e}")
        stats['graph'] = {'error': str(e)}
    
    # 2. Constrói a Taxonomia
    if verbose:
        print("\n" + "─" * 70)
        print("🌳 [2/3] Construindo Taxonomia...")
    
    try:
        taxonomy = TaxonomyBuilder()
        taxonomy_data = taxonomy.build_from_docs_db(docs_db_path)
        
        root_categories = taxonomy.get_root_categories()
        total_nodes = len(taxonomy_data)
        
        stats['taxonomy'] = {
            'root_categories': root_categories,
            'total_nodes': total_nodes,
        }
        
        if verbose:
            print(f"   ✔ Categorias raiz: {root_categories}")
            print(f"   ✔ Total de nós: {total_nodes}")
            
            # Mostra árvore resumida
            if root_categories:
                print("\n   🌲 Árvore (profundidade 2):")
                tree_str = taxonomy.render_tree(max_depth=2, prefix="   ")
                # Limita output para não poluir terminal
                lines = tree_str.split('\n')[:30]
                for line in lines:
                    print(line)
                if len(tree_str.split('\n')) > 30:
                    print(f"   ... (mais {len(tree_str.split(chr(10))) - 30} linhas)")
    except Exception as e:
        if verbose:
            print(f"   ✖ Erro na Taxonomia: {e}")
        stats['taxonomy'] = {'error': str(e)}
    
    # 3. Constrói o WordTree
    if verbose:
        print("\n" + "─" * 70)
        print("🌲 [3/3] Construindo WordTree (trie de prefixos)...")
    
    try:
        word_tree = WordTree()
        word_tree.build_from_graph_db(db_path)
        
        tree_stats = word_tree.get_stats()
        stats['word_tree'] = tree_stats
        
        if verbose:
            print(f"   ✔ Palavras na trie: {tree_stats.get('total_words', 0)}")
            
            # Testa autocomplete
            test_prefixes = ["dec", "async", "gen", "ex", "fun"]
            print("\n   🔍 Teste de autocomplete:")
            for prefix in test_prefixes:
                completions = word_tree.autocomplete(prefix, limit=5)
                if completions:
                    print(f"      '{prefix}' → {completions[:5]}")
    except Exception as e:
        if verbose:
            print(f"   ✖ Erro no WordTree: {e}")
        stats['word_tree'] = {'error': str(e)}
    
    # Estatísticas finais
    total_time = (time.perf_counter() - t0) * 1000
    stats['total_time_ms'] = round(total_time, 2)
    
    if verbose:
        print("\n" + "=" * 70)
        print(f"✅ Build concluído em {total_time:.0f}ms")
        
        # Tamanho dos arquivos
        if db_path.exists():
            db_size_mb = db_path.stat().st_size / (1024 * 1024)
            print(f"📦 Tamanho do banco do grafo: {db_size_mb:.2f} MB")
        print("=" * 70)
    
    return stats


def main():
    """Ponto de entrada principal."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Constrói o grafo de relações do Consult 2.0"
    )
    parser.add_argument(
        "--min-similarity", "-s", type=float, default=0.12,
        help="Limiar mínimo de similaridade Jaccard (padrão: 0.12)"
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true",
        help="Não imprime progresso"
    )
    
    args = parser.parse_args()
    
    stats = build_all_graphs(
        min_similarity=args.min_similarity,
        verbose=not args.quiet
    )
    
    # Retorna código de saída baseado no sucesso
    has_error = any(
        'error' in stats.get(key, {})
        for key in ['graph', 'taxonomy', 'word_tree']
    )
    
    return 1 if has_error else 0


if __name__ == "__main__":
    sys.exit(main())
