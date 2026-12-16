# doxoade/research/machine_learning/ml_cmd/kmeans_cli.py
"""
CLI para Orquestração, Teste e Visualização do K-Means.
Objetivo: Fornecer comandos modulares para treinar, testar e inspecionar o K-Means.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import numpy as np
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.k_means import KMeans

@click.group()
def kmeans_cli():
    """CLI de Investigação e Prototipagem do K-Means."""
    pass

@kmeans_cli.command("test-clusters")
@click.option("--k", "-k", default=3, help="Número de clusters")
@click.option("--samples", "-s", default=30, help="Amostras por cluster")
@click.option("--max-iters", "-m", default=100, help="Iterações máximas")
@click.option("--seed", default=42, help="Semente aleatória")
def test_clusters(k: int, samples: int, max_iters: int, seed: int):
    """
    Testa o K-Means com clusters sintéticos 2D.
    Fluxo:
    1. Gera k clusters gaussianos
    2. Aplica K-Means
    3. Mostra centróides encontrados vs esperados
    """
    click.echo("\n[INFO] Testando K-Means - Clusters 2D Sintéticos")
    click.echo("=" * 60)
    click.echo(f"  k: {k}")
    click.echo(f"  Amostras por cluster: {samples}")
    click.echo(f"  Max iters: {max_iters}")
    click.echo(f"  Seed: {seed}")
    
    try:
        np.random.seed(seed)
        
        # Gerar k clusters gaussianos distribuídos
        cluster_centers = []
        cluster_data = []
        
        for i in range(k):
            # Centro aleatório mas bem espaçado
            center = np.array([i * 5, (i % 2) * 5])
            cluster_centers.append(center)
            cluster_data.append(np.random.randn(samples, 2) + center)
        
        X = np.vstack(cluster_data)
        
        # Aplicar K-Means
        kmeans = KMeans(k=k, max_iters=max_iters, tol=1e-4, random_state=seed)
        kmeans.fit(X)
        
        labels = kmeans.labels
        centroids = kmeans.centroids
        
        click.echo(f"\n[RESULTADO] Centróides encontrados:")
        for i, c in enumerate(centroids):
            click.echo(f"  Cluster {i}: [{c[0]:7.3f}, {c[1]:7.3f}]")
        
        click.echo(f"\n[RESULTADO] Centróides esperados (aproximados):")
        for i, c in enumerate(cluster_centers):
            click.echo(f"  Cluster {i}: [{c[0]:7.3f}, {c[1]:7.3f}]")
        
        # Calcular métricas
        unique_labels = np.unique(labels)
        click.echo(f"\n[MÉTRICAS]")
        click.echo(f"  Clusters únicos: {len(unique_labels)}")
        click.echo(f"  Distribuição: {[np.sum(labels == i) for i in range(k)]}")
        
        # Calcular Inertia (soma das distâncias quadradas aos centróides)
        inertia = 0.0
        for i in range(k):
            points = X[labels == i]
            if len(points) > 0:
                inertia += np.sum((points - centroids[i]) ** 2)
        
        click.echo(f"  Inertia (WCSS): {inertia:.2f}")
        
        if len(unique_labels) == k:
            click.echo("[OK] Teste passou (todos os clusters identificados)")
        else:
            click.echo(f"[WARN] Apenas {len(unique_labels)} clusters encontrados (esperado {k})")
        
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()

@kmeans_cli.command("inspect")
@click.option("--k", "-k", default=3, help="Número de clusters")
def inspect(k: int):
    """
    Inspecciona a configuração do K-Means.
    Fluxo:
    1. Mostra parâmetros configuráveis
    2. Mostra características do algoritmo
    3. Mostra casos de uso
    """
    click.echo("\n[INFO] Configuração do K-Means")
    click.echo("=" * 60)
    
    try:
        kmeans = KMeans(k=k)
        
        click.echo(f"\nParâmetros:")
        click.echo(f"  k (clusters): {kmeans.k}")
        click.echo(f"  Max iters: {kmeans.max_iters}")
        click.echo(f"  Tolerância: {kmeans.tol}")
        click.echo(f"  Random state: {kmeans.random_state}")
        
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Aprendizado Não Supervisionado (Clustering)")
        click.echo(f"  Abordagem: Iterativa (Lloyd's Algorithm)")
        click.echo(f"  Complexidade: O(n * k * d * i)")
        click.echo(f"    - n = amostras")
        click.echo(f"    - k = clusters")
        click.echo(f"    - d = dimensões")
        click.echo(f"    - i = iterações")
        
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Simples e rápido")
        click.echo(f"  ✔ Escalável para grandes datasets")
        click.echo(f"  ✔ Interpretabilidade dos centróides")
        
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Requer definição prévia de k")
        click.echo(f"  ✘ Sensível a inicialização (mínimos locais)")
        click.echo(f"  ✘ Assume clusters esféricos e de tamanho similar")
        click.echo(f"  ✘ Sensível a outliers")
        
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Hades: Agrupamento de logs similares")
        click.echo(f"  • Horus: Detecção de padrões de uso")
        click.echo(f"  • Zeus: Segmentação de comandos por frequência")
        
        click.echo(f"\n[OK] Inspeção concluída.\n")
        
    except Exception as e:
        click.echo(f"[ER] Falha na inspeção: {e}", err=True)

@kmeans_cli.command("visualize")
@click.option("--k", "-k", default=3, help="Número de clusters")
@click.option("--samples", "-s", default=30, help="Amostras por cluster")
@click.option("--seed", default=42, help="Semente aleatória")
def visualize(k: int, samples: int, seed: int):
    """
    Visualiza os clusters em ASCII art (2D) com cores ANSI.
    Fluxo:
    1. Gera dados sintéticos
    2. Aplica K-Means
    3. Renderiza grid ASCII com pontos coloridos por cluster
    """
    from doxoade.tools.doxcolors import Fore, Style
    
    click.echo("\n[INFO] Visualização ASCII do K-Means")
    click.echo("=" * 60)
    
    try:
        np.random.seed(seed)
        
        # Gerar dados
        cluster_data = []
        for i in range(k):
            center = np.array([i * 5, (i % 2) * 5])
            cluster_data.append(np.random.randn(samples, 2) + center)
        
        X = np.vstack(cluster_data)
        
        # Aplicar K-Means
        kmeans = KMeans(k=k, max_iters=100, random_state=seed)
        kmeans.fit(X)
        
        labels = kmeans.labels
        centroids = kmeans.centroids
        
        # Definir grid ASCII
        GRID_W = 60
        GRID_H = 20
        
        # Limites do espaço
        x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
        y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
        
        # Criar grid vazio
        grid = [[' ' for _ in range(GRID_W)] for _ in range(GRID_H)]
        
        # Símbolos e cores ANSI por cluster
        symbols = ['●', '■', '▲', '◆', '★', '○', '□', '△']
        colors = [Fore.GREEN, Fore.YELLOW, Fore.BLUE, Fore.MAGENTA, 
                  Fore.CYAN, Fore.RED, Fore.WHITE, Fore.LIGHTBLACK_EX]
        
        # Mapear pontos para o grid
        for i, (x, y) in enumerate(X):
            gx = int((x - x_min) / (x_max - x_min) * (GRID_W - 1))
            gy = int((y - y_min) / (y_max - y_min) * (GRID_H - 1))
            gy = GRID_H - 1 - gy  # Inverter Y
            
            gx = max(0, min(GRID_W - 1, gx))
            gy = max(0, min(GRID_H - 1, gy))
            
            cluster_id = labels[i]
            color = colors[cluster_id % len(colors)]
            sym = symbols[cluster_id % len(symbols)]
            grid[gy][gx] = f"{color}{sym}{Style.RESET_ALL}"
        
        # Renderizar legenda
        click.echo("\n  Legenda:")
        for i in range(k):
            sym = symbols[i % len(symbols)]
            col = colors[i % len(colors)]
            click.echo(f"    {col}{sym}{Style.RESET_ALL} = Cluster {i} (centróide: [{centroids[i][0]:.2f}, {centroids[i][1]:.2f}])")
        
        # Renderizar grid
        click.echo(f"\n  {'─' * GRID_W}")
        for row in grid:
            line = ''.join(row)
            click.echo(f"  │ {line} │")
        click.echo(f"  {'─' * GRID_W}")
        click.echo(f"  X: [{x_min:.1f}, {x_max:.1f}]  Y: [{y_min:.1f}, {y_max:.1f}]")
        
    except Exception as e:
        click.echo(f"[ER] Falha na visualização: {e}", err=True)
        import traceback
        traceback.print_exc()

@kmeans_cli.command("predict")
@click.option("--k", "-k", default=3, help="Número de clusters")
@click.option("--points", "-p", default="0,0;5,5;2.5,2.5", help="Pontos para predição (x1,y1;x2,y2;...)")
def predict(k: int, points: str):
    """
    Prediz o cluster de novos pontos.
    Fluxo:
    1. Gera dados de treino sintéticos
    2. Treina K-Means
    3. Prediz cluster para pontos fornecidos
    """
    click.echo("\n[INFO] Predição de Clusters para Novos Pontos")
    click.echo("=" * 60)
    
    try:
        # Parsear pontos
        point_list = []
        for p in points.split(';'):
            x, y = map(float, p.split(','))
            point_list.append([x, y])
        
        X_new = np.array(point_list)
        
        click.echo(f"\nPontos para predição:")
        for i, p in enumerate(X_new):
            click.echo(f"  P{i+1}: [{p[0]:.2f}, {p[1]:.2f}]")
        
        # Gerar dados de treino (mesma distribuição do visualize)
        np.random.seed(42)
        cluster_data = []
        for i in range(k):
            center = np.array([i * 5, (i % 2) * 5])
            cluster_data.append(np.random.randn(30, 2) + center)
        
        X_train = np.vstack(cluster_data)
        
        # Treinar
        kmeans = KMeans(k=k, max_iters=100, random_state=42)
        kmeans.fit(X_train)
        
        # Predizer
        predictions = kmeans.predict(X_new)
        
        click.echo(f"\n[RESULTADO] Predições:")
        for i, (p, c) in enumerate(zip(X_new, predictions)):
            click.echo(f"  P{i+1} [{p[0]:.2f}, {p[1]:.2f}] ➔ Cluster {c}")
        
        click.echo(f"\n[RESULTADO] Centróides de referência:")
        for i, c in enumerate(kmeans.centroids):
            click.echo(f"  Cluster {i}: [{c[0]:.2f}, {c[1]:.2f}]")
        
    except Exception as e:
        click.echo(f"[ER] Falha na predição: {e}", err=True)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    kmeans_cli()
