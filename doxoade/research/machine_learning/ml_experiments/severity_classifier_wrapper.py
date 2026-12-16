# doxoade/research/machine_learning/ml_experiments/severity_classifier_wrapper.py
"""
Wrapper para integração do classificador de severidade no rescue.py.
Objetivo: Classificar automaticamente severidade de incidentes (WARNING/CRITICAL/INFO).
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


# Singleton lazy-loaded
_SEVERITY_CLASSIFIER = None


def _train_severity_classifier():
    """Treina o classificador de severidade uma única vez."""
    global _SEVERITY_CLASSIFIER
    
    if _SEVERITY_CLASSIFIER is not None:
        return _SEVERITY_CLASSIFIER
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    rows = conn.execute("""
        SELECT message, category, severity, line
        FROM open_incidents
        WHERE message IS NOT NULL AND severity IS NOT NULL
    """).fetchall()
    conn.close()
    
    if not rows:
        return None
    
    messages = [r['message'] for r in rows]
    categories = [r['category'] or 'UNKNOWN' for r in rows]
    severities = [r['severity'] for r in rows]
    lines = [r['line'] or 0 for r in rows]
    
    # Extrair features
    features = []
    for msg, cat, line in zip(messages, categories, lines):
        msg_len = len(msg)
        critical_keywords = ['error', 'exception', 'critical', 'fatal', 'crash', 'fail']
        critical_count = sum(1 for kw in critical_keywords if kw in msg.lower())
        
        category_map = {
            'C-LINT': 0, 'STYLE': 1, 'COMPLEXITY': 2, 'DEADCODE': 3,
            'DOCS': 4, 'ROBUSTNESS': 5, 'SYNTAX': 6, 'RISK-EXCEPTION': 7,
            'RUNTIME-RISK': 8, 'QA-REMINDER': 9, 'UNKNOWN': 10,
        }
        cat_encoded = category_map.get(cat, 10)
        line_norm = min(line, 1000) / 1000.0
        
        features.append([msg_len, critical_count, cat_encoded, line_norm])
    
    X = np.array(features)
    
    # Encode severities
    severity_map = {'INFO': 0, 'WARNING': 1, 'CRITICAL': 2}
    y = np.array([severity_map.get(s, 1) for s in severities])
    
    # Treinar Decision Tree
    dt = DecisionTreeClassifier(max_depth=5, random_state=42)
    dt.fit(X, y)
    
    _SEVERITY_CLASSIFIER = {
        'model': dt,
        'severity_map': severity_map,
        'reverse_map': {v: k for k, v in severity_map.items()},
    }
    
    return _SEVERITY_CLASSIFIER


def predict_severity(message: str, category: str = 'UNKNOWN', line: int = 0) -> str:
    """
    Prediz severidade de um incidente.
    
    Args:
        message: Mensagem do incidente
        category: Categoria do incidente
        line: Linha do código
    
    Returns:
        Severidade predita: 'INFO', 'WARNING', ou 'CRITICAL'
    """
    classifier = _train_severity_classifier()
    
    if classifier is None:
        return 'WARNING'  # Fallback
    
    # Extrair features
    msg_len = len(message)
    critical_keywords = ['error', 'exception', 'critical', 'fatal', 'crash', 'fail']
    critical_count = sum(1 for kw in critical_keywords if kw in message.lower())
    
    category_map = {
        'C-LINT': 0, 'STYLE': 1, 'COMPLEXITY': 2, 'DEADCODE': 3,
        'DOCS': 4, 'ROBUSTNESS': 5, 'SYNTAX': 6, 'RISK-EXCEPTION': 7,
        'RUNTIME-RISK': 8, 'QA-REMINDER': 9, 'UNKNOWN': 10,
    }
    cat_encoded = category_map.get(category, 10)
    line_norm = min(line, 1000) / 1000.0
    
    features = np.array([[msg_len, critical_count, cat_encoded, line_norm]])
    
    # Predizer
    pred_idx = classifier['model'].predict(features)[0]
    severity = classifier['reverse_map'][pred_idx]
    
    return severity


# ==========================================
# TESTE
# ==========================================
if __name__ == "__main__":
    print("\n[INFO] Testando Classificador de Severidade")
    print("=" * 70)
    
    test_cases = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK", 100, "CRITICAL"),
        ("local variable 'x' is assigned to but never used", "STYLE", 50, "WARNING"),
        ("[BANDIT] Try, Except, Pass detected", "SECURITY", 200, "CRITICAL"),
        ("Uso de 'except:' genérico detectado", "RISK-EXCEPTION", 150, "CRITICAL"),
        ("f-string is missing placeholders", "STYLE", 30, "WARNING"),
    ]
    
    correct = 0
    for msg, cat, line, expected in test_cases:
        pred = predict_severity(msg, cat, line)
        match = "✓" if pred == expected else "✗"
        if pred == expected:
            correct += 1
        print(f"{match} {msg[:50]:<50} → {pred:<10} (esperado: {expected})")
    
    accuracy = correct / len(test_cases)
    print(f"\n[RESULTADO] Acurácia: {accuracy*100:.1f}% ({correct}/{len(test_cases)})")
    
    if accuracy >= 0.8:
        print(f"\n[OK] Classificador funcional")
    else:
        print(f"\n[WARN] Acurácia abaixo do esperado")
    
    print(f"\n[INFO] Teste concluído.\n")
