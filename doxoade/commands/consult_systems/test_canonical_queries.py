# -*- coding: utf-8 -*-
"""
Suite de Testes Canônicos para o Motor de Busca Consult.

Valida 20 queries de referência com resultados esperados,
garantindo que a busca retorne documentos relevantes.

Fase 4 - Revisão e QoL
"""
from __future__ import annotations
import sys
import os
from pathlib import Path

# Fallback de import
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

try:
    from .doc_indexer import DocIndexer
except ImportError:
    from commands.consult_systems.doc_indexer import DocIndexer


# Queries canônicas com resultados esperados
CANONICAL_QUERIES = [
    # (query, min_results, expected_paths_substring)
    ("asyncio", 5, "python"),
    ("decorator", 3, "python"),
    ("type hints", 3, "python"),
    ("PEP 8", 2, "peps"),
    ("list comprehension", 3, "python"),
    ("context manager", 3, "python"),
    ("metaclass", 2, "python"),
    ("generator yield", 3, "python"),
    ("exception handling", 3, "python"),
    ("dataclass", 2, "python"),
    ("typing Protocol", 2, "python"),
    ("binary search", 2, "algorithms"),
    ("binary tree", 2, "algorithms"),
    ("hash table", 2, "algorithms"),
    ("git commit", 2, "git"),
    ("pytest fixture", 2, "automation"),
    ("click command", 2, "automation"),
    ("rich console", 2, "automation"),
    ("sqlite3", 3, "python"),
    ("json loads", 3, "python"),
]


def run_canonical_tests(verbose: bool = True) -> dict:
    """
    Executa todos os testes canônicos e retorna estatísticas.
    
    Returns:
        Dict com keys: total, passed, failed, results
    """
    indexer = DocIndexer()
    
    if not indexer.db_path.exists():
        print(f"❌ Banco não encontrado: {indexer.db_path}")
        return {"total": 0, "passed": 0, "failed": 0, "results": []}
    
    results = []
    passed = 0
    failed = 0
    
    if verbose:
        print("\n" + "=" * 70)
        print("🧪 SUITE DE TESTES CANÔNICOS - MOTOR DE BUSCA CONSULT")
        print("=" * 70)
    
    for query, min_results, expected_substring in CANONICAL_QUERIES:
        search_results = indexer.search(query, limit=25)
        num_results = len(search_results)
        
        # Verifica se tem resultados suficientes
        has_enough = num_results >= min_results
        
        # Verifica se pelo menos um resultado contém o substring esperado
        has_expected = any(
            expected_substring in path.lower() or expected_substring in title.lower()
            for path, title, _ in search_results
        ) if search_results else False
        
        test_passed = has_enough and has_expected
        
        if test_passed:
            passed += 1
            status = "✅ PASS"
        else:
            failed += 1
            status = "❌ FAIL"
        
        result = {
            "query": query,
            "num_results": num_results,
            "min_expected": min_results,
            "expected_substring": expected_substring,
            "has_enough": has_enough,
            "has_expected": has_expected,
            "passed": test_passed,
            "top_results": [(p, t) for p, t, _ in search_results[:3]],
        }
        results.append(result)
        
        if verbose:
            print(f"\n{status} Query: '{query}'")
            print(f"   Resultados: {num_results} (mínimo: {min_results})")
            print(f"   Esperado: substring '{expected_substring}'")
            print(f"   Top 3 resultados:")
            for path, title in result["top_results"]:
                print(f"      • {title}")
                print(f"        ↳ {path}")
    
    if verbose:
        print("\n" + "=" * 70)
        print(f"📊 RESUMO: {passed}/{len(CANONICAL_QUERIES)} testes passaram ({100*passed/len(CANONICAL_QUERIES):.1f}%)")
        print("=" * 70)
    
    return {
        "total": len(CANONICAL_QUERIES),
        "passed": passed,
        "failed": failed,
        "results": results,
    }


def run_load_test(num_queries: int = 100, verbose: bool = True) -> dict:
    """
    Teste de carga: executa N buscas consecutivas e mede performance.
    
    Args:
        num_queries: Número de buscas a executar
    
    Returns:
        Dict com keys: total_queries, total_time_ms, avg_time_ms, min_time_ms, max_time_ms
    """
    import time
    
    indexer = DocIndexer()
    
    if not indexer.db_path.exists():
        print(f"❌ Banco não encontrado: {indexer.db_path}")
        return {"error": "Banco não encontrado"}
    
    # Lista de queries para o teste de carga
    load_queries = [
        "asyncio", "decorator", "type hints", "PEP 8", "list comprehension",
        "context manager", "metaclass", "generator", "exception", "dataclass",
        "typing", "binary search", "binary tree", "hash", "git",
        "pytest", "click", "rich", "sqlite3", "json",
    ]
    
    if verbose:
        print("\n" + "=" * 70)
        print(f"🚀 TESTE DE CARGA - {num_queries} BUSCAS CONSECUTIVAS")
        print("=" * 70)
    
    times = []
    
    t_start = time.perf_counter()
    
    for i in range(num_queries):
        query = load_queries[i % len(load_queries)]
        
        t_query_start = time.perf_counter()
        results = indexer.search(query, limit=25)
        t_query_end = time.perf_counter()
        
        query_time_ms = (t_query_end - t_query_start) * 1000
        times.append(query_time_ms)
        
        if verbose and (i + 1) % 10 == 0:
            print(f"   [{i+1}/{num_queries}] Query '{query}': {query_time_ms:.2f}ms ({len(results)} resultados)")
    
    t_end = time.perf_counter()
    total_time_ms = (t_end - t_start) * 1000
    
    stats = {
        "total_queries": num_queries,
        "total_time_ms": total_time_ms,
        "avg_time_ms": total_time_ms / num_queries,
        "min_time_ms": min(times),
        "max_time_ms": max(times),
        "p50_time_ms": sorted(times)[len(times) // 2],
        "p95_time_ms": sorted(times)[int(len(times) * 0.95)],
    }
    
    if verbose:
        print("\n" + "=" * 70)
        print("📊 ESTATÍSTICAS DE PERFORMANCE:")
        print(f"   Total de queries: {num_queries}")
        print(f"   Tempo total: {total_time_ms:.2f}ms")
        print(f"   Tempo médio: {stats['avg_time_ms']:.2f}ms")
        print(f"   Tempo mínimo: {stats['min_time_ms']:.2f}ms")
        print(f"   Tempo máximo: {stats['max_time_ms']:.2f}ms")
        print(f"   P50 (mediana): {stats['p50_time_ms']:.2f}ms")
        print(f"   P95: {stats['p95_time_ms']:.2f}ms")
        print("=" * 70)
    
    return stats


if __name__ == "__main__":
    print("🧪 Executando testes canônicos...")
    canonical_results = run_canonical_tests(verbose=True)
    
    print("\n" + "=" * 70)
    print("🚀 Executando teste de carga...")
    load_stats = run_load_test(num_queries=100, verbose=True)
    
    print("\n" + "=" * 70)
    print("✅ TESTES CONCLUÍDOS")
    print("=" * 70)
