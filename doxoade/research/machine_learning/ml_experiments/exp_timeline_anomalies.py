# doxoade/research/machine_learning/ml_experiments/exp_timeline_anomalies.py
"""
Experimento: Detecção de Anomalias em command_history.
Compara 3 algoritmos:
  1. Z-score (estatística clássica, rápido)
  2. K-Means + distância ao centroide (já implementado)
  3. Isolation Forest (estado da arte)

Objetivo: Identificar comandos com comportamento anômalo (duração, memória, taxa de erro).
"""
import sys
import sqlite3
import numpy as np
import time
from pathlib import Path
from collections import defaultdict

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


def load_command_history():
    """Carrega command_history do banco, extraindo hora/dia do timestamp."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    # CORREÇÃO: Extrair hour_of_day e day_of_week do timestamp via SQL
    rows = conn.execute("""
        SELECT 
            id, command_name, timestamp, exit_code, duration_ms,
            cpu_percent, peak_memory_mb,
            CAST(strftime('%H', timestamp, 'localtime') AS INTEGER) AS hour_of_day,
            CAST(strftime('%w', timestamp, 'localtime') AS INTEGER) AS day_of_week
        FROM command_history
        WHERE duration_ms IS NOT NULL AND duration_ms > 0
    """).fetchall()
    conn.close()
    
    return rows


def extract_features(rows):
    """Extrai features numéricas para detecção de anomalias."""
    features = []
    metadata = []
    
    for row in rows:
        # Features
        duration = row['duration_ms'] or 0
        exit_code = row['exit_code'] or 0
        cpu = row['cpu_percent'] or 0
        mem = row['peak_memory_mb'] or 0
        hour = row['hour_of_day'] or 0
        day = row['day_of_week'] or 0
        
        features.append([duration, exit_code, cpu, mem, hour, day])
        
        metadata.append({
            'id': row['id'],
            'command': row['command_name'],
            'timestamp': row['timestamp'],
        })
    
    return np.array(features), metadata


def normalize_features(X):
    """Normaliza features (z-score por coluna)."""
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1  # evita divisão por zero
    return (X - mean) / std, mean, std


# ==========================================
# 1. Z-SCORE
# ==========================================
def detect_anomalies_zscore(X, threshold=3.0):
    """Detecta anomalias via Z-score (desvio padrão)."""
    t0 = time.perf_counter()
    
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1
    
    z_scores = np.abs((X - mean) / std)
    anomalies = np.any(z_scores > threshold, axis=1)
    
    elapsed = (time.perf_counter() - t0) * 1000
    
    return anomalies, elapsed


# ==========================================
# 2. K-MEANS + DISTÂNCIA
# ==========================================
def detect_anomalies_kmeans(X, k=5, threshold_percentile=95):
    """Detecta anomalias via K-Means + distância ao centroide."""
    from ml_core.from_scratch.k_means import KMeans
    
    t0 = time.perf_counter()
    
    kmeans = KMeans(k=k, max_iters=100, random_state=42)
    kmeans.fit(X)
    
    # Calcula distância de cada ponto ao seu centroide
    distances = []
    for i, point in enumerate(X):
        cluster = kmeans.predict([point])[0]
        centroid = kmeans.centroids[cluster]
        dist = np.linalg.norm(point - centroid)
        distances.append(dist)
    
    distances = np.array(distances)
    
    # Threshold baseado em percentil
    threshold = np.percentile(distances, threshold_percentile)
    anomalies = distances > threshold
    
    elapsed = (time.perf_counter() - t0) * 1000
    
    return anomalies, elapsed, distances


# ==========================================
# 3. ISOLATION FOREST
# ==========================================
class IsolationTree:
    """Árvore de isolamento simplificada."""
    
    def __init__(self, height_limit=10):
        self.height_limit = height_limit
        self.split_feature = None
        self.split_value = None
        self.left = None
        self.right = None
        self.size = 0
    
    def fit(self, X, height=0):
        self.size = len(X)
        
        if height >= self.height_limit or len(X) <= 1:
            return self
        
        # Escolhe feature aleatória
        n_features = X.shape[1]
        self.split_feature = np.random.randint(0, n_features)
        
        # Escolhe valor de split aleatório
        col = X[:, self.split_feature]
        min_val, max_val = col.min(), col.max()
        
        if min_val == max_val:
            return self
        
        self.split_value = np.random.uniform(min_val, max_val)
        
        # Divide dados
        left_mask = col < self.split_value
        right_mask = ~left_mask
        
        self.left = IsolationTree(self.height_limit).fit(X[left_mask], height + 1)
        self.right = IsolationTree(self.height_limit).fit(X[right_mask], height + 1)
        
        return self
    
    def path_length(self, x, height=0):
        if self.left is None or self.right is None:
            return height + _c(self.size)
        
        if x[self.split_feature] < self.split_value:
            return self.left.path_length(x, height + 1)
        else:
            return self.right.path_length(x, height + 1)


def _c(n):
    """Fator de normalização para caminho médio."""
    if n <= 1:
        return 0
    if n == 2:
        return 1
    return 2 * (np.log(n - 1) + 0.5772156649) - 2 * (n - 1) / n


class IsolationForest:
    """Isolation Forest simplificado."""
    
    def __init__(self, n_estimators=100, max_samples=256, random_state=42):
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.random_state = random_state
        self.trees = []
    
    def fit(self, X):
        np.random.seed(self.random_state)
        n_samples = len(X)
        
        for _ in range(self.n_estimators):
            # Amostragem
            sample_size = min(self.max_samples, n_samples)
            indices = np.random.choice(n_samples, sample_size, replace=False)
            sample = X[indices]
            
            # Constrói árvore
            tree = IsolationTree()
            tree.fit(sample)
            self.trees.append(tree)
        
        return self
    
    def anomaly_score(self, x):
        """Calcula score de anomalia para um ponto (0 = normal, 1 = anomalia)."""
        avg_path = np.mean([tree.path_length(x) for tree in self.trees])
        c_n = _c(self.max_samples)
        
        if c_n == 0:
            return 0.5
        
        score = 2 ** (-avg_path / c_n)
        return score
    
    def predict(self, X, threshold=0.6):
        """Prediz anomalias (score > threshold = anomalia)."""
        scores = np.array([self.anomaly_score(x) for x in X])
        anomalies = scores > threshold
        return anomalies, scores


def detect_anomalies_isolation_forest(X, n_estimators=100, threshold=0.6):
    """Detecta anomalias via Isolation Forest."""
    t0 = time.perf_counter()
    
    iforest = IsolationForest(n_estimators=n_estimators, random_state=42)
    iforest.fit(X)
    
    anomalies, scores = iforest.predict(X, threshold=threshold)
    
    elapsed = (time.perf_counter() - t0) * 1000
    
    return anomalies, elapsed, scores


# ==========================================
# ANÁLISE DE RESULTADOS
# ==========================================
def analyze_anomalies(anomalies, metadata, X, method_name):
    """Analisa anomalias detectadas."""
    indices = np.where(anomalies)[0]
    
    if len(indices) == 0:
        return {
            'method': method_name,
            'count': 0,
            'commands': {},
            'avg_duration': 0,
            'avg_cpu': 0,
            'avg_mem': 0,
            'error_rate': 0,
        }
    
    anom_data = X[indices]
    anom_meta = [metadata[i] for i in indices]
    
    # Estatísticas
    avg_duration = np.mean(anom_data[:, 0])
    avg_cpu = np.mean(anom_data[:, 2])
    avg_mem = np.mean(anom_data[:, 3])
    error_rate = np.mean(anom_data[:, 1] != 0)
    
    # Comandos mais frequentes
    cmd_counts = defaultdict(int)
    for m in anom_meta:
        cmd_counts[m['command']] += 1
    
    top_commands = sorted(cmd_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return {
        'method': method_name,
        'count': len(indices),
        'commands': dict(top_commands),
        'avg_duration': avg_duration,
        'avg_cpu': avg_cpu,
        'avg_mem': avg_mem,
        'error_rate': error_rate,
    }


def run_experiment():
    print("\n[INFO] Experimento: Detecção de Anomalias em command_history")
    print("=" * 70)
    
    # 1. Carregar dados
    print("\n[1/5] Carregando command_history...")
    rows = load_command_history()
    print(f"  → {len(rows)} registros carregados")
    
    # 2. Extrair features
    print("\n[2/5] Extraindo features...")
    X, metadata = extract_features(rows)
    print(f"  → Matriz: {X.shape}")
    print(f"  → Features: duration_ms, exit_code, cpu_percent, peak_memory_mb, hour_of_day, day_of_week")
    
    # 3. Normalizar
    print("\n[3/5] Normalizando features...")
    X_norm, mean, std = normalize_features(X)
    
    # 4. Aplicar algoritmos
    print("\n[4/5] Aplicando algoritmos de detecção de anomalias...")
    
    results = {}
    
    # Z-score
    print("\n  [Z-SCORE] threshold=3.0")
    anomalies_z, time_z = detect_anomalies_zscore(X_norm, threshold=3.0)
    results['zscore'] = {
        'anomalies': anomalies_z,
        'time_ms': time_z,
        'analysis': analyze_anomalies(anomalies_z, metadata, X, 'Z-score'),
    }
    print(f"    → {anomalies_z.sum()} anomalias detectadas em {time_z:.2f}ms")
    
    # K-Means
    print("\n  [K-MEANS] k=5, threshold_percentile=95")
    anomalies_k, time_k, distances_k = detect_anomalies_kmeans(X_norm, k=5, threshold_percentile=95)
    results['kmeans'] = {
        'anomalies': anomalies_k,
        'time_ms': time_k,
        'analysis': analyze_anomalies(anomalies_k, metadata, X, 'K-Means'),
    }
    print(f"    → {anomalies_k.sum()} anomalias detectadas em {time_k:.2f}ms")
    
    # Isolation Forest
    print("\n  [ISOLATION FOREST] n_estimators=100, threshold=0.6")
    anomalies_if, time_if, scores_if = detect_anomalies_isolation_forest(X_norm, n_estimators=100, threshold=0.6)
    results['isolation_forest'] = {
        'anomalies': anomalies_if,
        'time_ms': time_if,
        'analysis': analyze_anomalies(anomalies_if, metadata, X, 'Isolation Forest'),
    }
    print(f"    → {anomalies_if.sum()} anomalias detectadas em {time_if:.2f}ms")
    
    # 5. Comparação
    print("\n[5/5] Comparação de resultados:")
    print("-" * 70)
    print(f"{'Método':<20} {'Anomalias':<12} {'Tempo (ms)':<12} {'Duração Média':<15} {'CPU Média':<12} {'Mem Média':<12} {'Taxa Erro':<10}")
    print("-" * 70)
    
    for method, data in results.items():
        analysis = data['analysis']
        print(f"{method:<20} {analysis['count']:<12} {data['time_ms']:<12.2f} "
              f"{analysis['avg_duration']:<15.2f} {analysis['avg_cpu']:<12.2f} "
              f"{analysis['avg_mem']:<12.2f} {analysis['error_rate']*100:<10.1f}%")
    
    # Top comandos anômalos
    print("\n[RESULTADO] Top comandos anômalos por método:")
    print("-" * 70)
    
    for method, data in results.items():
        print(f"\n{method.upper()}:")
        top_cmds = list(data['analysis']['commands'].items())[:5]
        if top_cmds:
            for cmd, count in top_cmds:
                print(f"  • {cmd:<30} {count:>5} anomalias")
        else:
            print(f"  (nenhuma anomalia detectada)")
    
    # Exemplos de anomalias
    print("\n[EXEMPLOS] Top 5 anomalias por Isolation Forest:")
    print("-" * 70)
    
    if_indices = np.where(anomalies_if)[0]
    if len(if_indices) > 0:
        top_scores_idx = np.argsort(scores_if[if_indices])[-5:][::-1]
        top_indices = if_indices[top_scores_idx]
        
        for idx in top_indices:
            m = metadata[idx]
            x = X[idx]
            score = scores_if[idx]
            print(f"  [{score:.3f}] {m['command']:<30} dur={x[0]:>10.2f}ms "
                  f"cpu={x[2]:>5.1f}% mem={x[3]:>8.2f}MB exit={int(x[1])}")
    
    print(f"\n[OK] Experimento concluído.\n")


if __name__ == "__main__":
    run_experiment()
