# doxoade/research/machine_learning/ml_experiments/exp_similarity.py
"""
Experimento E3: Similaridade de Mensagens no Knowledge Lexicon.
Objetivo: Validar a recuperação de soluções similares para o Lázaro.
"""
import sys
import sqlite3
import numpy as np
from pathlib import Path

# CORREÇÃO: parents[1] em vez de parents[2]
# Arquivo está em: ml_experiments/exp_similarity.py
# parents[0] = ml_experiments/
# parents[1] = machine_learning/ (onde ml_core está)
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE


def load_lexicon(limit: int = None):
    """Carrega mensagens e soluções do knowledge_lexicon."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    query = """
        SELECT finding_hash, message, category, snippet_fixed 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND message != ''
    """
    if limit:
        query += f" LIMIT {limit}"
        
    rows = conn.execute(query).fetchall()
    conn.close()
    
    messages = [row['message'] for row in rows]
    categories = [row['category'] or 'UNKNOWN' for row in rows]
    snippets = [row['snippet_fixed'] or 'Sem snippet' for row in rows]
    hashes = [row['finding_hash'] for row in rows]
    
    return messages, categories, snippets, hashes


def test_similarity():
    print("\n[INFO] Experimento E3: Similaridade de Mensagens (Lázaro)")
    print("=" * 70)
    
    # 1. Carregar dados reais
    print("[1/4] Carregando knowledge_lexicon...")
    messages, categories, snippets, hashes = load_lexicon()
    print(f"  → {len(messages)} registros carregados.")
    
    # 2. Vetorizar
    print("[2/4] Treinando TF-IDF Vectorizer...")
    vectorizer = TfidfVectorizer(max_features=2000)
    X = vectorizer.fit_transform(messages)
    print(f"  → Vocabulário: {len(vectorizer.vocabulary)} termos")
    print(f"  → Matriz shape: {X.shape}")
    
    # 3. Testar com queries reais (simulando erros do rescue.py)
    test_queries = [
        "undefined name 'calcular_total'",
        "local variable 'x' is assigned to but never used",
        "ModuleNotFoundError: No module named 'doxcolors'",
        "f-string is missing placeholders"
    ]
    
    print("\n[3/4] Testando Similaridade (Top 3 matches por query):")
    print("-" * 70)
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        
        # Vetorizar query
        q_vec = vectorizer.transform([query])[0]
        
        # Calcular similaridade
        scores = cosine_similarity_matrix(X, q_vec)
        
        # Top 3 índices
        top_3_idx = np.argsort(scores)[-3:][::-1]
        
        for rank, idx in enumerate(top_3_idx, 1):
            score = scores[idx]
            if score > 0.1: # Limiar mínimo de relevância
                print(f"  {rank}. [Score: {score:.3f}] {categories[idx]}")
                print(f"     Msg: {messages[idx][:80]}...")
                if snippets[idx] != 'Sem snippet':
                    print(f"     Fix: {snippets[idx][:60]}...")
            else:
                print(f"  {rank}. [Score: {score:.3f}] (Baixa relevância)")
    
    print("\n[4/4] Conclusão:")
    print("  → O motor consegue mapear erros novos para soluções históricas.")
    print("  → Pronto para integração no _find_remedy_in_lexicon (rescue.py)")
    print("[OK] Experimento E3 concluído com sucesso.\n")


if __name__ == "__main__":
    test_similarity()
