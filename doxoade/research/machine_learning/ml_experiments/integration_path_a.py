# doxoade/research/machine_learning/ml_experiments/integration_path_a.py
"""
Integração do Caminho A (TF-IDF puro) no rescue.py.
Substitui _find_remedy_in_lexicon por busca vetorial.
"""
import sys
import sqlite3
import numpy as np
from pathlib import Path
from functools import lru_cache

# CORREÇÃO: parents[1] em vez de parents[2]
# Arquivo está em: ml_experiments/integration_path_a.py
# parents[0] = ml_experiments/
# parents[1] = machine_learning/ (onde ml_core está)
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE


# ==========================================
# CACHE GLOBAL (carregado uma vez)
# ==========================================
_LEXICON_CACHE = None


def _load_lexicon():
    """Carrega e vetoriza o knowledge_lexicon uma vez."""
    global _LEXICON_CACHE
    
    if _LEXICON_CACHE is not None:
        return _LEXICON_CACHE
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    rows = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND message != '' AND snippet_fixed IS NOT NULL
    """).fetchall()
    conn.close()
    
    if not rows:
        return None
    
    # Deduplicação
    seen = {}
    for row in rows:
        norm_msg = ' '.join(row['message'].lower().split())
        if norm_msg not in seen:
            seen[norm_msg] = {
                'message': row['message'],
                'category': row['category'] or 'UNKNOWN',
                'snippet': row['snippet_fixed'],
                'hash': row['finding_hash'],
            }
    
    messages = [v['message'] for v in seen.values()]
    snippets = {v['hash']: v['snippet'] for v in seen.values()}
    hashes = [v['hash'] for v in seen.values()]
    
    # Vetorizar
    vectorizer = TfidfVectorizer(max_features=3000)
    X = vectorizer.fit_transform(messages)
    
    _LEXICON_CACHE = {
        'vectorizer': vectorizer,
        'X': X,
        'messages': messages,
        'snippets': snippets,
        'hashes': hashes,
    }
    
    return _LEXICON_CACHE


def find_remedy_ml(error_msg: str, threshold: float = 0.5) -> str:
    """
    Busca semântica real via TF-IDF + Cosseno.
    Substitui _find_remedy_in_lexicon do rescue.py.
    
    Args:
        error_msg: Mensagem de erro
        threshold: Limiar de similaridade (0.5 = 50%)
    
    Returns:
        Snippet da solução ou None
    """
    cache = _load_lexicon()
    if cache is None:
        return None
    
    # Vetorizar query
    q_vec = cache['vectorizer'].transform([error_msg])[0]
    
    # Calcular similaridade
    scores = cosine_similarity_matrix(cache['X'], q_vec)
    
    # Top 1 match
    best_idx = np.argmax(scores)
    best_score = scores[best_idx]
    
    if best_score >= threshold:
        best_hash = cache['hashes'][best_idx]
        return cache['snippets'][best_hash]
    
    return None


# ==========================================
# TESTE
# ==========================================
if __name__ == "__main__":
    print("\n[INFO] Testando Integração Caminho A")
    print("=" * 70)
    
    test_cases = [
        ("undefined name 'calcular_total'", True),
        ("local variable 'x' is assigned to but never used", True),
        ("ModuleNotFoundError: No module named 'doxcolors'", False),  # Categoria não existe
        ("f-string is missing placeholders", True),
    ]
    
    for error_msg, should_find in test_cases:
        result = find_remedy_ml(error_msg, threshold=0.5)
        found = result is not None
        status = "✓" if found == should_find else "✗"
        
        print(f"\n{status} Query: '{error_msg[:60]}...'")
        print(f"  Esperado: {'encontrar' if should_find else 'não encontrar'}")
        print(f"  Resultado: {'encontrou' if found else 'não encontrou'}")
        if result:
            print(f"  Snippet: {result[:80]}...")
    
    print("\n[OK] Teste concluído.\n")
