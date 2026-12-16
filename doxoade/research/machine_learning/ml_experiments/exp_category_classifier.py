# ml_experiments/exp_category_classifier.py
"""
E3-Reformulado: Classificador de Categoria via TF-IDF + KNN.
Objetivo: Predizer categoria de mensagens de erro novas.
"""
import sys
import sqlite3
import numpy as np
from pathlib import Path
from collections import Counter

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.text_vectorizer import TfidfVectorizer
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier
from doxoade.tools.core_locator import GLOBAL_DB_FILE


def load_categorized_messages():
    """Carrega mensagens com categoria não-nula."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT message, category 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND category IS NOT NULL AND category != 'NULL'
    """).fetchall()
    conn.close()
    
    messages = [r['message'] for r in rows]
    categories = [r['category'] for r in rows]
    return messages, categories


def encode_categories(categories):
    """Mapeia categorias string → int."""
    unique = sorted(set(categories))
    cat2idx = {c: i for i, c in enumerate(unique)}
    idx2cat = {i: c for c, i in cat2idx.items()}
    encoded = np.array([cat2idx[c] for c in categories])
    return encoded, cat2idx, idx2cat


def train_test_split(X, y, test_pct=0.2, seed=42):
    """Split estratificado simples."""
    np.random.seed(seed)
    idx = np.random.permutation(len(X))
    split = int(len(X) * (1 - test_pct))
    return X[idx[:split]], X[idx[split:]], y[idx[:split]], y[idx[split:]]


def run_experiment():
    print("\n[INFO] E3-Reformulado: Classificador de Categoria")
    print("=" * 70)
    
    # 1. Carregar dados
    print("\n[1/5] Carregando mensagens categorizadas...")
    messages, categories = load_categorized_messages()
    print(f"  → {len(messages)} mensagens")
    print(f"  → {len(set(categories))} categorias")
    
    # 2. Filtrar categorias com poucos exemplos (ruído)
    cat_counts = Counter(categories)
    min_examples = 10
    valid_cats = {c for c, n in cat_counts.items() if n >= min_examples}
    filtered = [(m, c) for m, c in zip(messages, categories) if c in valid_cats]
    messages = [m for m, _ in filtered]
    categories = [c for _, c in filtered]
    print(f"  → Após filtro (≥{min_examples} exemplos): {len(messages)} mensagens, {len(valid_cats)} categorias")
    
    # 3. Vetorizar
    print("\n[2/5] Vetorizando com TF-IDF...")
    vectorizer = TfidfVectorizer(max_features=2000)
    X = vectorizer.fit_transform(messages)
    y, cat2idx, idx2cat = encode_categories(categories)
    print(f"  → Matriz: {X.shape}")
    
    # 4. Split
    print("\n[3/5] Dividindo treino/teste (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    print(f"  → Treino: {len(X_train)} | Teste: {len(X_test)}")
    
    # 5. Treinar KNN
    print("\n[4/5] Treinando KNN (k=5)...")
    knn = KNNClassifier(k=5)
    knn.fit(X_train, y_train)
    
    # 6. Avaliar
    print("\n[5/5] Avaliando no teste...")
    y_pred = knn.predict(X_test)
    accuracy = np.mean(y_pred == y_test)
    print(f"  → Acurácia: {accuracy*100:.1f}%")
    
    # 7. Matriz de confusão por categoria
    print("\n[RESULTADO] Acurácia por categoria:")
    print("-" * 50)
    for cat_name in sorted(valid_cats):
        cat_idx = cat2idx[cat_name]
        mask = y_test == cat_idx
        if mask.sum() == 0:
            continue
        cat_acc = np.mean(y_pred[mask] == y_test[mask])
        count = mask.sum()
        print(f"  {cat_name:<20} {cat_acc*100:>5.1f}%  (n={count})")
    
    # 8. Exemplos de predição
    print("\n[EXEMPLOS] Predições em mensagens novas:")
    print("-" * 50)
    test_samples = [
        "undefined name 'calcular_total'",
        "local variable 'x' is assigned to but never used",
        "[BANDIT] Try, Except, Pass detected",
        "'colorama.Style' imported but unused",
        "Uso de 'except:' genérico detectado",
    ]
    
    for msg in test_samples:
        vec = vectorizer.transform([msg])
        pred_idx = knn.predict(vec)[0]
        pred_cat = idx2cat[pred_idx]
        print(f"  Msg: '{msg[:50]}...'")
        print(f"  → Categoria: {pred_cat}\n")
    
    print(f"\n[OK] Experimento concluído. Acurácia geral: {accuracy*100:.1f}%\n")


if __name__ == "__main__":
    run_experiment()