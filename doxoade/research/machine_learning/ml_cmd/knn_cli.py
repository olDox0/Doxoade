# doxoade/research/machine_learning/ml_cmd/knn_cli.py
"""
CLI para Orquestração, Teste e Predição do KNN.
Objetivo: Fornecer comandos modulares para treinar, testar e usar o KNN.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import numpy as np
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier, KNNRegressor

@click.group()
def knn_cli():
    """CLI de Investigação e Prototipagem do KNN."""
    pass

@knn_cli.command("test-clusters")
@click.option("--k", "-k", default=3, help="Número de vizinhos")
@click.option("--metric", "-m", default="euclidean", type=click.Choice(['euclidean', 'manhattan']), help="Métrica de distância")
def test_clusters(k: int, metric: str):
    """
    Testa o KNN Classifier com clusters sintéticos 2D.
    Fluxo:
    1. Gera 2 clusters (centros em (0,0) e (5,5))
    2. Treina o modelo
    3. Avalia acurácia
    """
    click.echo("\n[INFO] Testando KNN Classifier - Clusters 2D")
    click.echo("=" * 60)
    click.echo(f"  k: {k}")
    click.echo(f"  Métrica: {metric}")
    
    try:
        # Gerar dataset sintético
        np.random.seed(42)
        
        # Cluster 0: centrado em (0, 0)
        X_cluster0 = np.random.randn(20, 2) + np.array([0, 0])
        y_cluster0 = np.zeros(20)
        
        # Cluster 1: centrado em (5, 5)
        X_cluster1 = np.random.randn(20, 2) + np.array([5, 5])
        y_cluster1 = np.ones(20)
        
        # Combinar
        X_train = np.vstack([X_cluster0, X_cluster1])
        y_train = np.concatenate([y_cluster0, y_cluster1])
        
        # Dataset de teste
        X_test = np.array([
            [0.5, 0.5],   # Deve ser cluster 0
            [4.5, 4.5],   # Deve ser cluster 1
            [2.5, 2.5],   # Meio-termo
        ])
        y_test = np.array([0, 1, 0])
        
        # Treinar e testar
        knn = KNNClassifier(k=k, metric=metric)
        knn.fit(X_train, y_train)
        
        predictions = knn.predict(X_test)
        accuracy = knn.accuracy(X_test, y_test)
        
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[OK] Acurácia: {accuracy*100:.1f}%")
        
        if accuracy >= 0.66:
            click.echo("[OK] Teste passou")
        else:
            click.echo(f"[WARN] Acurácia baixa: {accuracy*100:.1f}%")
        
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()

@knn_cli.command("test-regression")
@click.option("--k", "-k", default=5, help="Número de vizinhos")
@click.option("--metric", "-m", default="euclidean", type=click.Choice(['euclidean', 'manhattan']), help="Métrica de distância")
def test_regression(k: int, metric: str):
    """
    Testa o KNN Regressor com função linear sintética.
    Fluxo:
    1. Gera dataset y = 2*x + noise
    2. Treina o modelo
    3. Avalia MSE
    """
    click.echo("\n[INFO] Testando KNN Regressor - Função Linear")
    click.echo("=" * 60)
    click.echo(f"  k: {k}")
    click.echo(f"  Métrica: {metric}")
    
    try:
        # Dataset: y = 2*x + noise
        np.random.seed(42)
        X_train = np.random.rand(50, 1) * 10
        y_train = 2 * X_train.flatten() + np.random.randn(50) * 0.5
        
        X_test = np.array([[1.0], [5.0], [9.0]])
        y_test = np.array([2.0, 10.0, 18.0])
        
        # Treinar e testar
        knn = KNNRegressor(k=k, metric=metric)
        knn.fit(X_train, y_train)
        
        predictions = knn.predict(X_test)
        mse = knn.mse(X_test, y_test)
        
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[OK] MSE: {mse:.4f}")
        
        if mse < 5.0:
            click.echo("[OK] Teste passou")
        else:
            click.echo(f"[WARN] MSE alto: {mse:.4f}")
        
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()

@knn_cli.command("inspect")
@click.option("--k", "-k", default=3, help="Número de vizinhos")
@click.option("--metric", "-m", default="euclidean", type=click.Choice(['euclidean', 'manhattan']), help="Métrica de distância")
def inspect(k: int, metric: str):
    """
    Inspecciona a configuração do KNN.
    Fluxo:
    1. Instancia modelo
    2. Mostra configuração (k, métrica)
    3. Mostra características do algoritmo
    """
    click.echo("\n[INFO] Configuração do KNN")
    click.echo("=" * 60)
    
    try:
        knn = KNNClassifier(k=k, metric=metric)
        
        click.echo(f"\nParâmetros:")
        click.echo(f"  k (vizinhos): {knn.k}")
        click.echo(f"  Métrica: {knn.metric}")
        
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Lazy Learning (armazena dados, calcula na predição)")
        click.echo(f"  Complexidade de treino: O(1) - apenas armazena dados")
        click.echo(f"  Complexidade de predição: O(n*d) - calcula distância para n pontos")
        click.echo(f"  Vantagens: Simples, não paramétrico, adaptável")
        click.echo(f"  Desvantagens: Lento em predição, sensível a k, memória O(n)")
        
        click.echo(f"\n[OK] Inspeção concluída.\n")
        
    except Exception as e:
        click.echo(f"[ER] Falha na inspeção: {e}", err=True)

if __name__ == "__main__":
    knn_cli()
