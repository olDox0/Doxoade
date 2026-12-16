# doxoade/research/machine_learning/ml_experiments/compare_paths_ab.py
"""
Comparação Caminho A (TF-IDF puro) vs Caminho B (híbrido com language/).
"""
import sys
import time
import numpy as np
from pathlib import Path

# CORREÇÃO: parents[1] em vez de parents[2]
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from integration_path_a import find_remedy_ml
# from integration_path_b import find_remedy_ml_hybrid  # Futuro


def compare_paths():
    print("\n[INFO] Comparação Caminho A vs Caminho B")
    print("=" * 70)
    
    test_queries = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK"),
        ("local variable 'x' is assigned to but never used", "STYLE"),
        ("ModuleNotFoundError: No module named 'doxcolors'", "IMPORT"),
        ("f-string is missing placeholders", "STYLE"),
        ("KeyError: 'invalid_key'", "CONTRACT"),
        ("AttributeError: 'NoneType' object has no attribute 'foo'", "CONTRACT"),
    ]
    
    print("\n[1/2] Caminho A (TF-IDF puro):")
    print("-" * 70)
    
    results_a = []
    for query, expected_cat in test_queries:
        t0 = time.perf_counter()
        result = find_remedy_ml(query, threshold=0.5)
        elapsed = (time.perf_counter() - t0) * 1000
        
        found = result is not None
        results_a.append({
            'query': query,
            'expected': expected_cat,
            'found': found,
            'time_ms': elapsed,
        })
        
        status = "✓" if found else "✗"
        print(f"  {status} {query[:50]:<50} {elapsed:>8.2f}ms")
    
    print(f"\n  Recall: {sum(1 for r in results_a if r['found'])}/{len(results_a)}")
    print(f"  Tempo médio: {np.mean([r['time_ms'] for r in results_a]):.2f}ms")
    
    print("\n[2/2] Caminho B (híbrido com language/):")
    print("-" * 70)
    print("  [PENDENTE] Implementar integração com motor simbólico")
    print("  [PENDENTE] Enriquecer mensagens com entidades")
    print("  [PENDENTE] Comparar métricas")
    
    print("\n[OK] Comparação concluída.\n")


if __name__ == "__main__":
    compare_paths()
