# doxoade/research/machine_learning/ml_experiments/exp_severity_classifier.py
"""
Experimento E1: Classificação de Severidade de Incidentes.
Objetivo: Classificar automaticamente severidade (WARNING/CRITICAL/INFO) de open_incidents.
Dados: 809 incidentes em open_incidents (tabela do Doxoade).
Algoritmo: Decision Tree (interpretável).
"""
import sys
import sqlite3
import numpy as np
from pathlib import Path
from collections import Counter

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.decision_tree import DecisionTreeClassifier
from doxoade.tools.core_locator import GLOBAL_DB_FILE


def load_incidents():
    """Carrega incidentes do open_incidents."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    rows = conn.execute("""
        SELECT finding_hash, message, category, severity, line
        FROM open_incidents
        WHERE message IS NOT NULL AND severity IS NOT NULL
    """).fetchall()
    conn.close()
    
    messages = [r['message'] for r in rows]
    categories = [r['category'] or 'UNKNOWN' for r in rows]
    severities = [r['severity'] for r in rows]
    lines = [r['line'] or 0 for r in rows]
    
    return messages, categories, severities, lines


def encode_severity(severities):
    """Mapeia severidade string → int."""
    severity_map = {
        'INFO': 0,
        'WARNING': 1,
        'CRITICAL': 2,
    }
    encoded = np.array([severity_map.get(s, 1) for s in severities])  # Default: WARNING
    return encoded


def extract_features(messages, categories, lines):
    """Extrai features simples para classificação."""
    features = []
    
    for msg, cat, line in zip(messages, categories, lines):
        # Feature 1: Comprimento da mensagem
        msg_len = len(msg)
        
        # Feature 2: Contagem de palavras-chave críticas
        critical_keywords = ['error', 'exception', 'critical', 'fatal', 'crash', 'fail']
        critical_count = sum(1 for kw in critical_keywords if kw in msg.lower())
        
        # Feature 3: Categoria codificada
        category_map = {
            'C-LINT': 0, 'STYLE': 1, 'COMPLEXITY': 2, 'DEADCODE': 3,
            'DOCS': 4, 'ROBUSTNESS': 5, 'SYNTAX': 6, 'RISK-EXCEPTION': 7,
            'RUNTIME-RISK': 8, 'QA-REMINDER': 9, 'UNKNOWN': 10,
        }
        cat_encoded = category_map.get(cat, 10)
        
        # Feature 4: Linha (normalizada)
        line_norm = min(line, 1000) / 1000.0  # Cap em 1000
        
        features.append([msg_len, critical_count, cat_encoded, line_norm])
    
    return np.array(features)


def train_test_split(X, y, test_pct=0.2, seed=42):
    """Split estratificado simples."""
    np.random.seed(seed)
    idx = np.random.permutation(len(X))
    split = int(len(X) * (1 - test_pct))
    return X[idx[:split]], X[idx[split:]], y[idx[:split]], y[idx[split:]]


def run_experiment():
    print("\n[INFO] E1: Classificação de Severidade")
    print("=" * 70)
    
    # 1. Carregar dados
    print("\n[1/5] Carregando incidentes...")
    messages, categories, severities, lines = load_incidents()
    print(f"  → {len(messages)} incidentes")
    print(f"  → Severidades: {Counter(severities)}")
    
    # 2. Extrair features
    print("\n[2/5] Extraindo features...")
    X = extract_features(messages, categories, lines)
    y = encode_severity(severities)
    print(f"  → Matriz: {X.shape}")
    print(f"  → Features: msg_len, critical_count, cat_encoded, line_norm")
    
    # 3. Split
    print("\n[3/5] Dividindo treino/teste (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    print(f"  → Treino: {len(X_train)} | Teste: {len(X_test)}")
    
    # 4. Treinar Decision Tree
    print("\n[4/5] Treinando Decision Tree (max_depth=5)...")
    dt = DecisionTreeClassifier(max_depth=5, random_state=42)
    dt.fit(X_train, y_train)
    
    # 5. Avaliar
    print("\n[5/5] Avaliando no teste...")
    y_pred = dt.predict(X_test)
    accuracy = np.mean(y_pred == y_test)
    print(f"  → Acurácia: {accuracy*100:.1f}%")
    
    # 6. Matriz de confusão por severidade
    print("\n[RESULTADO] Acurácia por severidade:")
    print("-" * 50)
    severity_names = ['INFO', 'WARNING', 'CRITICAL']
    for sev_idx, sev_name in enumerate(severity_names):
        mask = y_test == sev_idx
        if mask.sum() == 0:
            continue
        sev_acc = np.mean(y_pred[mask] == y_test[mask])
        count = mask.sum()
        print(f"  {sev_name:<15} {sev_acc*100:>5.1f}%  (n={count})")
    
    # 7. Exemplos de predição
    print("\n[EXEMPLOS] Predições em incidentes novos:")
    print("-" * 50)
    test_samples = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK", 100),
        ("local variable 'x' is assigned to but never used", "STYLE", 50),
        ("[BANDIT] Try, Except, Pass detected", "SECURITY", 200),
        ("Uso de 'except:' genérico detectado", "RISK-EXCEPTION", 150),
    ]
    
    for msg, cat, line in test_samples:
        features = extract_features([msg], [cat], [line])[0]
        pred_idx = dt.predict([features])[0]
        pred_sev = severity_names[pred_idx]
        print(f"  Msg: '{msg[:50]}...'")
        print(f"  Categoria: {cat} | Linha: {line}")
        print(f"  → Severidade predita: {pred_sev}\n")
    
    print(f"\n[OK] Experimento concluído. Acurácia geral: {accuracy*100:.1f}%\n")


if __name__ == "__main__":
    run_experiment()
