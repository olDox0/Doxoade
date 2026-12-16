# doxoade/research/machine_learning/ml_experiments/exp_similarity_v2.py
"""
Experimento E3 v2: Similaridade de Mensagens com Métricas Rigorosas.
Refinamentos:
  1. Deduplicação por mensagem normalizada
  2. Stopwords em português e inglês
  3. Métricas: Precision@K, tempo de busca
  4. Comparação com baseline LIKE
  5. Limiar adaptativo (0.3, 0.5, 0.7)
  6. Queries reais do rescue.py
"""
import sys
import sqlite3
import time
import numpy as np
from pathlib import Path
from collections import Counter

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE


# ==========================================
# STOPWORDS (português + inglês + código)
# ==========================================
STOPWORDS = {
    # Inglês
    'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'can', 'shall', 'to', 'of', 'in', 'for',
    'on', 'with', 'at', 'by', 'from', 'as', 'into', 'through', 'during',
    'before', 'after', 'above', 'below', 'between', 'under', 'again',
    'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why',
    'how', 'all', 'both', 'each', 'few', 'more', 'most', 'other', 'some',
    'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than',
    'too', 'very', 'just', 'because', 'but', 'and', 'or', 'if', 'while',
    'about', 'up', 'out', 'off', 'over', 'after', 'this', 'that', 'these',
    'those', 'i', 'me', 'my', 'myself', 'we', 'our', 'you', 'your',
    # Português
    'de', 'da', 'do', 'das', 'dos', 'em', 'na', 'no', 'nas', 'nos', 'um',
    'uma', 'uns', 'umas', 'o', 'a', 'os', 'as', 'e', 'ou', 'que', 'se',
    'para', 'por', 'com', 'sem', 'sob', 'sobre', 'entre', 'até', 'após',
    'ante', 'contra', 'segundo', 'como', 'quando', 'onde', 'porque',
    # Código (ruído comum)
    'null', 'none', 'true', 'false', 'self', 'cls', 'return', 'import',
    'from', 'def', 'class', 'if', 'else', 'elif', 'try', 'except',
    'finally', 'raise', 'pass', 'break', 'continue', 'lambda', 'yield',
}


def load_lexicon_deduplicated():
    """Carrega knowledge_lexicon com deduplicação por mensagem normalizada."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    rows = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND message != ''
    """).fetchall()
    conn.close()
    
    # Deduplicação: agrupar por mensagem normalizada
    seen = {}
    for row in rows:
        # Normalizar: minúsculas + remover espaços extras
        norm_msg = ' '.join(row['message'].lower().split())
        
        if norm_msg not in seen:
            seen[norm_msg] = {
                'message': row['message'],
                'category': row['category'] or 'UNKNOWN',
                'snippet': row['snippet_fixed'] or 'Sem snippet',
                'hash': row['finding_hash'],
                'count': 1,
            }
        else:
            seen[norm_msg]['count'] += 1
    
    messages = [v['message'] for v in seen.values()]
    categories = [v['category'] for v in seen.values()]
    snippets = [v['snippet'] for v in seen.values()]
    hashes = [v['hash'] for v in seen.values()]
    counts = [v['count'] for v in seen.values()]
    
    return messages, categories, snippets, hashes, counts


def precision_at_k(scores, true_categories, k, query_category):
    """Calcula Precision@K: fração dos top-K que pertencem à categoria esperada."""
    top_k_idx = np.argsort(scores)[-k:][::-1]
    matches = sum(1 for idx in top_k_idx if true_categories[idx] == query_category)
    return matches / k


def test_baseline_like(query):
    """Baseline: busca LIKE atual do rescue.py."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    t0 = time.perf_counter()
    res = conn.execute(
        "SELECT snippet_fixed FROM knowledge_lexicon WHERE ? LIKE '%' || message || '%'",
        (query,)
    ).fetchone()
    elapsed = (time.perf_counter() - t0) * 1000
    conn.close()
    
    return res[0] if res else None, elapsed


def run_experiment():
    print("\n[INFO] Experimento E3 v2: Similaridade com Métricas Rigorosas")
    print("=" * 70)
    
    # ==========================================
    # 1. Carregar dados com deduplicação
    # ==========================================
    print("\n[1/6] Carregando knowledge_lexicon (deduplicado)...")
    messages, categories, snippets, hashes, counts = load_lexicon_deduplicated()
    print(f"  → Registros originais: 8215")
    print(f"  → Após deduplicação: {len(messages)}")
    print(f"  → Redução: {((8215 - len(messages)) / 8215 * 100):.1f}%")
    
    # ==========================================
    # 2. Vetorizar com stopwords
    # ==========================================
    print("\n[2/6] Treinando TF-IDF Vectorizer (com stopwords)...")
    t0 = time.perf_counter()
    
    # Vetorizador customizado com stopwords
    vectorizer = TfidfVectorizer(max_features=3000)
    
    # Filtrar stopwords manualmente (já que o vectorizer não tem esse parâmetro)
    def remove_stopwords(text):
        tokens = text.lower().split()
        return ' '.join(t for t in tokens if t not in STOPWORDS and len(t) > 2)
    
    messages_clean = [remove_stopwords(m) for m in messages]
    X = vectorizer.fit_transform(messages_clean)
    
    t_vec = (time.perf_counter() - t0) * 1000
    print(f"  → Vocabulário: {len(vectorizer.vocabulary)} termos")
    print(f"  → Matriz shape: {X.shape}")
    print(f"  → Tempo de vetorização: {t_vec:.2f}ms")
    
    # ==========================================
    # 3. Queries reais do rescue.py
    # ==========================================
    print("\n[3/6] Queries reais (do rescue.py):")
    test_queries = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK"),
        ("local variable 'x' is assigned to but never used", "STYLE"),
        ("ModuleNotFoundError: No module named 'doxcolors'", "IMPORT"),
        ("f-string is missing placeholders", "STYLE"),
        ("KeyError: 'invalid_key'", "CONTRACT"),
        ("AttributeError: 'NoneType' object has no attribute 'foo'", "CONTRACT"),
        ("IndentationError: unexpected indent", "SYNTAX"),
        ("FileNotFoundError: [Errno 2] No such file or directory", "RESOURCE"),
    ]
    
    # ==========================================
    # 4. Testar diferentes limiares
    # ==========================================
    print("\n[4/6] Testando limiares de similaridade:")
    thresholds = [0.3, 0.5, 0.7]
    
    results_by_threshold = {t: {'precision@1': [], 'precision@3': [], 'time_ms': []} for t in thresholds}
    
    for query, expected_cat in test_queries:
        query_clean = remove_stopwords(query)
        q_vec = vectorizer.transform([query_clean])[0]
        
        t0 = time.perf_counter()
        scores = cosine_similarity_matrix(X, q_vec)
        t_search = (time.perf_counter() - t0) * 1000
        
        for thresh in thresholds:
            # Filtrar por limiar
            valid_idx = np.where(scores >= thresh)[0]
            
            if len(valid_idx) == 0:
                results_by_threshold[thresh]['precision@1'].append(0)
                results_by_threshold[thresh]['precision@3'].append(0)
            else:
                # Top 1
                top1_idx = valid_idx[np.argmax(scores[valid_idx])]
                p1 = 1 if categories[top1_idx] == expected_cat else 0
                results_by_threshold[thresh]['precision@1'].append(p1)
                
                # Top 3
                top3_idx = np.argsort(scores)[-3:][::-1]
                top3_valid = [idx for idx in top3_idx if scores[idx] >= thresh]
                p3 = sum(1 for idx in top3_valid if categories[idx] == expected_cat) / min(3, len(top3_valid)) if top3_valid else 0
                results_by_threshold[thresh]['precision@3'].append(p3)
            
            results_by_threshold[thresh]['time_ms'].append(t_search)
    
    # ==========================================
    # 5. Resultados por limiar
    # ==========================================
    print("\n[5/6] Resultados por Limiar:")
    print(f"  {'Limiar':<10} {'Prec@1':<10} {'Prec@3':<10} {'Tempo(ms)':<12}")
    print("  " + "-" * 45)
    
    for thresh in thresholds:
        p1 = np.mean(results_by_threshold[thresh]['precision@1'])
        p3 = np.mean(results_by_threshold[thresh]['precision@3'])
        t_avg = np.mean(results_by_threshold[thresh]['time_ms'])
        print(f"  {thresh:<10.1f} {p1*100:<10.1f}% {p3*100:<10.1f}% {t_avg:<12.3f}")
    
    # ==========================================
    # 6. Comparação com baseline LIKE
    # ==========================================
    print("\n[6/6] Comparação com Baseline LIKE (rescue.py atual):")
    print(f"  {'Query':<40} {'LIKE':<10} {'TF-IDF':<10} {'Speedup':<10}")
    print("  " + "-" * 70)
    
    for query, _ in test_queries[:4]:  # Apenas 4 queries para não poluir
        # Baseline LIKE
        like_res, like_time = test_baseline_like(query)
        like_found = "✓" if like_res else "✗"
        
        # TF-IDF
        query_clean = remove_stopwords(query)
        q_vec = vectorizer.transform([query_clean])[0]
        
        t0 = time.perf_counter()
        scores = cosine_similarity_matrix(X, q_vec)
        tfidf_time = (time.perf_counter() - t0) * 1000
        
        tfidf_found = "✓" if np.max(scores) >= 0.5 else "✗"
        speedup = like_time / tfidf_time if tfidf_time > 0 else 0
        
        print(f"  {query[:38]:<40} {like_found:<10} {tfidf_found:<10} {speedup:<10.1f}x")
    
    # ==========================================
    # 7. Exemplos detalhados (limiar 0.5)
    # ==========================================
    print("\n[7/7] Exemplos Detalhados (limiar=0.5):")
    print("-" * 70)
    
    for query, expected_cat in test_queries[:3]:
        print(f"\n🔍 Query: '{query}'")
        print(f"   Categoria esperada: {expected_cat}")
        
        query_clean = remove_stopwords(query)
        q_vec = vectorizer.transform([query_clean])[0]
        scores = cosine_similarity_matrix(X, q_vec)
        
        # Top 3 acima do limiar
        top_idx = np.argsort(scores)[-3:][::-1]
        
        for rank, idx in enumerate(top_idx, 1):
            score = scores[idx]
            if score >= 0.5:
                match = "✓" if categories[idx] == expected_cat else "✗"
                print(f"  {rank}. [Score: {score:.3f}] [{match}] {categories[idx]}")
                print(f"     Msg: {messages[idx][:70]}...")
                if snippets[idx] != 'Sem snippet':
                    print(f"     Fix: {snippets[idx][:50]}...")
            else:
                print(f"  {rank}. [Score: {score:.3f}] (abaixo do limiar)")
    
    print("\n[OK] Experimento E3 v2 concluído.\n")


if __name__ == "__main__":
    run_experiment()
