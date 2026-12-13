# doxoade/research/machine_learning/ml_cmd/pipeline_cli.py
"""
CLI para Orquestração, Teste e Comparação de Pipelines ML.
Objetivo: Demonstrar e validar pipelines encadeáveis (PCA→KNN, PCA→K-Means, etc).
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import time
import numpy as np
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.pipeline import Pipeline
from ml_core.from_scratch.pca import PCA
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier, KNNRegressor
from ml_core.from_scratch.k_means import KMeans
from ml_core.from_scratch.multilayer_perceptron import SimpleMLP
from ml_core.from_scratch.logistic_regression import LogisticRegression
from doxoade.tools.doxcolors import Fore, Style


def _generate_classification_data(n_samples=200, n_features=10, n_clusters=3, seed=42):
    """Gera dataset sintético de classificação em alta dimensão."""
    np.random.seed(seed)
    cluster_data = []
    labels = []
    
    for i in range(n_clusters):
        # Centro em posição diferente para cada cluster
        center = np.zeros(n_features)
        center[i % n_features] = 5.0
        center[(i + 1) % n_features] = 5.0
        
        cluster_data.append(np.random.randn(n_samples // n_clusters, n_features) + center)
        labels.extend([i] * (n_samples // n_clusters))
    
    X = np.vstack(cluster_data)
    y = np.array(labels)
    
    # Embaralhar
    idx = np.random.permutation(len(X))
    return X[idx], y[idx]


def _generate_clustering_data(n_samples=150, n_features=10, n_clusters=3, seed=42):
    """Gera dataset sintético de clustering em alta dimensão."""
    np.random.seed(seed)
    cluster_data = []
    
    for i in range(n_clusters):
        center = np.array([i * 3] * n_features)
        cluster_data.append(np.random.randn(n_samples // n_clusters, n_features) + center)
    
    return np.vstack(cluster_data)


@click.group()
def pipeline_cli():
    """CLI de Investigação e Prototipagem de Pipelines ML."""
    pass


@pipeline_cli.command("test-pca-knn")
@click.option("--n-features", "-f", default=10, help="Dimensões originais")
@click.option("--n-components", "-c", default=3, help="Componentes PCA")
@click.option("--k", "-k", default=5, help="Vizinhos do KNN")
@click.option("--samples", "-s", default=150, help="Amostras totais")
@click.option("--clusters", default=3, help="Número de classes")
@click.option("--seed", default=42, help="Semente aleatória")
def test_pca_knn(n_features, n_components, k, samples, clusters, seed):
    """
    Testa o Pipeline PCA → KNN em classificação.
    Fluxo:
    1. Gera dados sintéticos em alta dimensão
    2. Aplica PCA para redução
    3. Classifica com KNN
    4. Compara com KNN puro (baseline)
    """
    click.echo("\n[INFO] Pipeline PCA → KNN (Classificação)")
    click.echo("=" * 60)
    click.echo(f"  Features originais: {n_features}")
    click.echo(f"  Componentes PCA: {n_components}")
    click.echo(f"  KNN k: {k}")
    click.echo(f"  Amostras: {samples}, Clusters: {clusters}")
    
    try:
        X, y = _generate_classification_data(samples, n_features, clusters, seed)
        
        # Split treino/teste (80/20)
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        # Pipeline PCA → KNN
        t0 = time.perf_counter()
        pipe = Pipeline([
            ('pca', PCA(n_components=n_components)),
            ('knn', KNNClassifier(k=k))
        ])
        pipe.fit(X_train, y_train)
        preds_pipe = pipe.predict(X_test)
        acc_pipe = np.mean(preds_pipe == y_test)
        t_pipe = (time.perf_counter() - t0) * 1000
        
        # Baseline: KNN puro
        t0 = time.perf_counter()
        knn_pure = KNNClassifier(k=k)
        knn_pure.fit(X_train, y_train)
        preds_pure = knn_pure.predict(X_test)
        acc_pure = np.mean(preds_pure == y_test)
        t_pure = (time.perf_counter() - t0) * 1000
        
        # Resultados
        click.echo(f"\n[RESULTADO] Pipeline PCA → KNN:")
        click.echo(f"  Acurácia: {Fore.GREEN}{acc_pipe*100:.1f}%{Style.RESET_ALL}")
        click.echo(f"  Tempo: {t_pipe:.2f}ms")
        
        click.echo(f"\n[RESULTADO] KNN Puro (baseline):")
        click.echo(f"  Acurácia: {Fore.YELLOW}{acc_pure*100:.1f}%{Style.RESET_ALL}")
        click.echo(f"  Tempo: {t_pure:.2f}ms")
        
        # Análise
        click.echo(f"\n[ANÁLISE]")
        speedup = t_pure / t_pipe if t_pipe > 0 else 0
        click.echo(f"  Speedup: {Fore.CYAN}{speedup:.2f}x{Style.RESET_ALL} mais rápido com PCA")
        
        if acc_pipe >= acc_pure * 0.95:
            click.echo(f"  {Fore.GREEN}✔ Pipeline manteve >= 95% da acurácia{Style.RESET_ALL}")
        else:
            click.echo(f"  {Fore.YELLOW}⚠ Pipeline perdeu mais de 5% de acurácia{Style.RESET_ALL}")
        
        # Params do pipeline
        params = pipe.get_params()
        click.echo(f"\n[PARAMS] {len(params)} parâmetros extraídos")
        click.echo(f"  pca__n_components = {params.get('pca__n_components')}")
        click.echo(f"  knn__k = {params.get('knn__k')}")
        
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()


@pipeline_cli.command("test-pca-kmeans")
@click.option("--n-features", "-f", default=10, help="Dimensões originais")
@click.option("--n-components", "-c", default=3, help="Componentes PCA")
@click.option("--k", "-k", default=3, help="Clusters do K-Means")
@click.option("--samples", "-s", default=150, help="Amostras totais")
@click.option("--seed", default=42, help="Semente aleatória")
def test_pca_kmeans(n_features, n_components, k, samples, seed):
    """
    Testa o Pipeline PCA → K-Means em clustering.
    Fluxo:
    1. Gera dados sintéticos em alta dimensão
    2. Aplica PCA para redução
    3. Clusteriza com K-Means
    4. Compara com K-Means puro
    """
    click.echo("\n[INFO] Pipeline PCA → K-Means (Clustering)")
    click.echo("=" * 60)
    click.echo(f"  Features originais: {n_features}")
    click.echo(f"  Componentes PCA: {n_components}")
    click.echo(f"  K-Means k: {k}")
    click.echo(f"  Amostras: {samples}")
    
    try:
        X = _generate_clustering_data(samples, n_features, k, seed)
        
        # Pipeline PCA → K-Means
        t0 = time.perf_counter()
        pipe = Pipeline([
            ('pca', PCA(n_components=n_components)),
            ('kmeans', KMeans(k=k, random_state=seed))
        ])
        pipe.fit(X)
        labels_pipe = pipe.predict(X)
        t_pipe = (time.perf_counter() - t0) * 1000
        
        # Baseline: K-Means puro
        t0 = time.perf_counter()
        km_pure = KMeans(k=k, random_state=seed)
        km_pure.fit(X)
        labels_pure = km_pure.predict(X)
        t_pure = (time.perf_counter() - t0) * 1000
        
        # Resultados
        click.echo(f"\n[RESULTADO] Pipeline PCA → K-Means:")
        click.echo(f"  Clusters únicos: {len(np.unique(labels_pipe))}")
        click.echo(f"  Tempo: {t_pipe:.2f}ms")
        
        click.echo(f"\n[RESULTADO] K-Means Puro (baseline):")
        click.echo(f"  Clusters únicos: {len(np.unique(labels_pure))}")
        click.echo(f"  Tempo: {t_pure:.2f}ms")
        
        # Análise
        click.echo(f"\n[ANÁLISE]")
        speedup = t_pure / t_pipe if t_pipe > 0 else 0
        click.echo(f"  Speedup: {Fore.CYAN}{speedup:.2f}x{Style.RESET_ALL} mais rápido com PCA")
        
        # Distribuição de clusters
        click.echo(f"\n[DISTRIBUIÇÃO] Pipeline:")
        for i in range(k):
            count = np.sum(labels_pipe == i)
            bar = '█' * int(count / len(labels_pipe) * 30)
            click.echo(f"  Cluster {i}: {bar} {count}")
        
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()


@pipeline_cli.command("compare")
@click.option("--n-features", "-f", default=10, help="Dimensões originais")
@click.option("--samples", "-s", default=200, help="Amostras totais")
@click.option("--seed", default=42, help="Semente aleatória")
def compare(n_features, samples, seed):
    """
    Compara múltiplos pipelines e algoritmos puros.
    Fluxo:
    1. Gera dataset sintético (2 classes para LogReg)
    2. Executa: KNN puro, PCA→KNN, LogReg puro, PCA→LogReg
    3. Compara acurácia e tempo
    """
    click.echo("\n[INFO] Comparação de Pipelines e Algoritmos")
    click.echo("=" * 60)
    click.echo(f"  Features: {n_features}, Amostras: {samples}")
    
    try:
        # CORREÇÃO: Gerar dataset com 2 classes (para LogReg funcionar)
        X, y = _generate_classification_data(samples, n_features, n_clusters=2, seed=seed)
        
        # Split 80/20
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        configs = [
            ("KNN puro (k=5)", lambda: (
                KNNClassifier(k=5), X_train, y_train, X_test, y_test
            )),
            ("PCA(3) → KNN(5)", lambda: (
                Pipeline([('pca', PCA(n_components=3)), ('knn', KNNClassifier(k=5))]),
                X_train, y_train, X_test, y_test
            )),
            ("PCA(5) → KNN(5)", lambda: (
                Pipeline([('pca', PCA(n_components=5)), ('knn', KNNClassifier(k=5))]),
                X_train, y_train, X_test, y_test
            )),
            ("LogReg puro", lambda: (
                LogisticRegression(learning_rate=0.1, n_iterations=500),
                X_train, y_train, X_test, y_test
            )),
        ]
        
        click.echo(f"\n{'Configuração':<25} | {'Acurácia':>10} | {'Tempo':>10}")
        click.echo("-" * 55)
        
        results = []
        for name, factory in configs:
            try:
                model, Xtr, ytr, Xte, yte = factory()
                t0 = time.perf_counter()
                model.fit(Xtr, ytr)
                preds = model.predict(Xte)
                acc = np.mean(preds == yte)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                
                color = Fore.GREEN if acc >= 0.9 else Fore.YELLOW if acc >= 0.7 else Fore.RED
                click.echo(f"{name:<25} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms")
            except Exception as e:
                click.echo(f"{name:<25} | {Fore.RED}ERRO{Style.RESET_ALL}      | -")
                # CORREÇÃO: Mostrar erro para debug
                click.echo(f"  {Fore.LIGHTBLACK_EX}  → {str(e)[:60]}{Style.RESET_ALL}")
        
        # Melhor
        if results:
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[2])
            click.echo(f"\n[DESTAQUE] Melhor acurácia: {Fore.GREEN}{best[0]}{Style.RESET_ALL} ({best[1]*100:.1f}%)")
            click.echo(f"[DESTAQUE] Mais rápido: {Fore.CYAN}{fastest[0]}{Style.RESET_ALL} ({fastest[2]:.2f}ms)")
        
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()


@pipeline_cli.command("inspect")
def inspect():
    """
    Inspecciona os pipelines disponíveis e suas características.
    Fluxo:
    1. Lista pipelines pré-definidos
    2. Mostra características de cada um
    3. Mostra casos de uso
    """
    click.echo("\n[INFO] Pipelines Disponíveis")
    click.echo("=" * 60)
    
    pipelines = [
        {
            "name": "PCA → KNN",
            "desc": "Redução de dimensionalidade + classificação por proximidade",
            "use": "Classificação em alta dimensão com visualização",
            "complexity": "O(n*d² + d³ + n*k*d)",
        },
        {
            "name": "PCA → K-Means",
            "desc": "Redução + clustering iterativo",
            "use": "Agrupamento visualizável em 2D/3D",
            "complexity": "O(n*d² + d³ + n*k*d*i)",
        },
        {
            "name": "PCA → LogReg",
            "desc": "Redução + classificador linear",
            "use": "Classificação rápida e interpretável",
            "complexity": "O(n*d² + d³ + n*d*i)",
        },
        {
            "name": "PCA → MLP",
            "desc": "Redução + rede neural",
            "use": "Classificação não-linear complexa",
            "complexity": "O(n*d² + d³ + n*h*i)",
        },
    ]
    
    for i, p in enumerate(pipelines, 1):
        click.echo(f"\n{Fore.CYAN}{i}. {p['name']}{Style.RESET_ALL}")
        click.echo(f"   Descrição: {p['desc']}")
        click.echo(f"   Uso: {p['use']}")
        click.echo(f"   Complexidade: {p['complexity']}")
    
    click.echo(f"\n[INFO] Características do Pipeline Unificado:")
    click.echo(f"  • Duck typing (compatível com qualquer estimador)")
    click.echo(f"  • Introspecção de parâmetros (sklearn-like)")
    click.echo(f"  • Detecção automática de métodos que aceitam y")
    click.echo(f"  • Encadeamento arbitrário de transformers + estimador final")
    
    click.echo(f"\n[INFO] Casos de Uso no Doxoade:")
    click.echo(f"  • Horus: PCA → K-Means para padrões de uso")
    click.echo(f"  • Hades: PCA → KNN para classificação de logs")
    click.echo(f"  • Typhon: PCA → LogReg para diagnóstico rápido")
    click.echo(f"  • Zeus: Pipeline configurável via CLI")
    
    click.echo(f"\n[OK] Inspeção concluída.\n")


@pipeline_cli.command("list-combos")
def list_combos():
    """Lista todas as combinações possíveis de transformers e estimadores."""
    click.echo("\n[INFO] Combinações Possíveis de Pipeline")
    click.echo("=" * 60)
    
    transformers = [
        ("PCA", "Redução de dimensionalidade"),
        # Futuros:
        # ("StandardScaler", "Normalização"),
        # ("MinMaxScaler", "Escalonamento"),
    ]
    
    estimators = [
        ("KNNClassifier", "Classificação por proximidade"),
        ("KNNRegressor", "Regressão por proximidade"),
        ("KMeans", "Clustering"),
        ("LogisticRegression", "Classificação linear"),
        ("SimpleMLP", "Rede neural"),
    ]
    
    click.echo(f"\n{Fore.CYAN}Transformers disponíveis:{Style.RESET_ALL}")
    for name, desc in transformers:
        click.echo(f"  • {name:<20} - {desc}")
    
    click.echo(f"\n{Fore.YELLOW}Estimadores finais disponíveis:{Style.RESET_ALL}")
    for name, desc in estimators:
        click.echo(f"  • {name:<20} - {desc}")
    
    click.echo(f"\n{Fore.GREEN}Combinações válidas:{Style.RESET_ALL}")
    for t_name, _ in transformers:
        for e_name, _ in estimators:
            click.echo(f"  {t_name} → {e_name}")
    
    click.echo(f"\n[INFO] Total: {len(transformers) * len(estimators)} combinações")
    click.echo(f"[INFO] Para adicionar novos: implementar em ml_core/from_scratch/\n")


if __name__ == "__main__":
    pipeline_cli()
