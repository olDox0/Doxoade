# doxoade/research/machine_learning/ml_cmd/dbscan_cli.py
"""
CLI para DBSCAN Clustering.
Objetivo: Demonstrar clustering baseado em densidade.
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

from ml_core.from_scratch.dbscan import DBSCAN
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def dbscan_cli():
    """CLI de DBSCAN (clustering baseado em densidade)."""
    pass


@dbscan_cli.command("self-test")
def self_test():
    """Executa os auto-testes do DBSCAN."""
    click.echo("\n[INFO] Executando auto-testes do DBSCAN...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.dbscan import test_dbscan
    
    try:
        test_dbscan()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@dbscan_cli.command("inspect")
def inspect():
    """Inspecciona a arquitetura do DBSCAN."""
    click.echo("\n[INFO] Arquitetura do DBSCAN")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}DBSCAN{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Clustering baseado em densidade")
    click.echo(f"  • Detecta outliers automaticamente")
    click.echo(f"  • Não requer número de clusters")
    
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  1. Para cada ponto não visitado:")
    click.echo(f"     - Encontrar vizinhos dentro de eps")
    click.echo(f"     - Se >= min_samples, criar cluster")
    click.echo(f"     - Expandir cluster via BFS")
    click.echo(f"  2. Pontos sem cluster = ruído (-1)")
    
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • eps: raio de vizinhança (default: 0.5)")
    click.echo(f"  • min_samples: pontos mínimos para cluster (default: 5)")
    click.echo(f"  • metric: 'euclidean' ou 'manhattan'")
    
    click.echo(f"\n{Fore.CYAN}Vantagens vs K-Means{Style.RESET_ALL}")
    click.echo(f"  ✓ Não precisa especificar número de clusters")
    click.echo(f"  ✓ Encontra clusters de formas arbitrárias")
    click.echo(f"  ✓ Identifica outliers automaticamente")
    click.echo(f"  ✓ Robusto a ruído")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  ✗ Sensível a eps e min_samples")
    click.echo(f"  ✗ O(n²) complexidade (lento para datasets grandes)")
    click.echo(f"  ✗ Não suporta predict() direto (não-indutivo)")
    click.echo(f"  ✗ Dificuldade com clusters de densidades variadas")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Detecção de anomalias")
    click.echo(f"  • Dados com clusters não-esféricos")
    click.echo(f"  • Quando número de clusters é desconhecido")
    click.echo(f"  • Dados com ruído significativo")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@dbscan_cli.command("demo")
@click.option("--eps", "-e", default=0.8, help="Raio de vizinhança")
@click.option("--min-samples", "-m", default=5, help="Pontos mínimos por cluster")
@click.option("--n-clusters", "-c", default=3, help="Número de clusters sintéticos")
@click.option("--n-samples", "-s", default=30, help="Amostras por cluster")
def demo(eps: float, min_samples: int, n_clusters: int, n_samples: int):
    """Demonstra DBSCAN em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: DBSCAN Clustering")
    click.echo("=" * 60)
    click.echo(f"  eps: {eps}")
    click.echo(f"  min_samples: {min_samples}")
    click.echo(f"  Clusters sintéticos: {n_clusters}")
    click.echo(f"  Amostras por cluster: {n_samples}")
    
    # Dados sintéticos: clusters + ruído
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    
    clusters = []
    centers = []
    
    # Gerar clusters em posições diferentes
    for i in range(n_clusters):
        center = np.random.uniform(-10, 10, size=2)
        centers.append(center)
        cluster = np.random.randn(n_samples, 2) * 0.5 + center
        clusters.append(cluster)
    
    # Adicionar ruído
    noise = np.random.uniform(-15, 15, size=(10, 2))
    clusters.append(noise)
    
    X = np.vstack(clusters)
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Clusters reais: {n_clusters} + ruído")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Aplicando DBSCAN...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    labels = dbscan.fit_predict(X)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = dbscan.get_params()
    score = dbscan.score(X)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Clusters encontrados: {params['n_clusters']}")
    click.echo(f"  Core samples: {params['n_core_samples']}")
    click.echo(f"  Pontos de ruído: {params['n_noise']} ({params['n_noise']/len(X)*100:.1f}%)")
    click.echo(f"  Score: {score:.3f} ({score*100:.1f}% em clusters)")
    
    # Centroides
    centers_found = dbscan.get_cluster_centers(X)
    if len(centers_found) > 0:
        click.echo(f"\n{Fore.CYAN}Centroides encontrados:{Style.RESET_ALL}")
        for i, center in enumerate(centers_found):
            click.echo(f"  Cluster {i}: [{center[0]:.2f}, {center[1]:.2f}]")
    
    # Distribuição por cluster
    click.echo(f"\n{Fore.CYAN}Distribuição por cluster:{Style.RESET_ALL}")
    for cluster_id in range(params['n_clusters']):
        count = np.sum(labels == cluster_id)
        click.echo(f"  Cluster {cluster_id}: {count} pontos")
    
    click.echo(f"  Ruído: {params['n_noise']} pontos")
    
    # Exemplos
    click.echo(f"\n{Fore.CYAN}Exemplos de classificação:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        label = labels[i]
        label_str = f"Cluster {label}" if label >= 0 else "Ruído"
        click.echo(f"  X={X[i]} → {label_str}")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


@dbscan_cli.command("compare")
@click.option("--eps", "-e", default=0.8, help="Raio de vizinhança")
@click.option("--min-samples", "-m", default=5, help="Pontos mínimos por cluster")
def compare(eps: float, min_samples: int):
    """Compara DBSCAN vs K-Means em dados com outliers."""
    click.echo("\n[INFO] Comparação: DBSCAN vs K-Means")
    click.echo("=" * 60)
    
    # Dados com outliers
    click.echo(f"\n{Fore.CYAN}Gerando dados com outliers...{Style.RESET_ALL}")
    np.random.seed(42)
    
    # 2 clusters bem separados
    cluster1 = np.random.randn(50, 2) * 0.5 + [0, 0]
    cluster2 = np.random.randn(50, 2) * 0.5 + [10, 10]
    
    # Outliers espalhados
    outliers = np.random.uniform(-20, 20, size=(20, 2))
    
    X = np.vstack([cluster1, cluster2, outliers])
    
    click.echo(f"  Total: {len(X)} pontos (100 em clusters + 20 outliers)")
    
    # DBSCAN
    click.echo(f"\n{Fore.CYAN}DBSCAN (eps={eps}, min_samples={min_samples}):{Style.RESET_ALL}")
    t0 = time.perf_counter()
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    labels_db = dbscan.fit_predict(X)
    time_db = (time.perf_counter() - t0) * 1000
    
    params_db = dbscan.get_params()
    click.echo(f"  Clusters: {params_db['n_clusters']}")
    click.echo(f"  Ruído: {params_db['n_noise']} pontos")
    click.echo(f"  Tempo: {time_db:.2f}ms")
    
    # K-Means (simulado - apenas para comparação conceitual)
    click.echo(f"\n{Fore.CYAN}K-Means (k=2, forçado):{Style.RESET_ALL}")
    click.echo(f"  ⚠️  K-Means não detecta outliers nativamente")
    click.echo(f"  ⚠️  K-Means assume clusters esféricos")
    click.echo(f"  ⚠️  K-Means requer k pré-definido")
    click.echo(f"  ✓ Use 'doxoade kmeans demo' para comparação prática")
    
    # Conclusão
    click.echo(f"\n{Fore.CYAN}Conclusão:{Style.RESET_ALL}")
    if params_db['n_noise'] > 0:
        click.echo(f"  ✓ DBSCAN detectou {params_db['n_noise']} outliers automaticamente")
    else:
        click.echo(f"  ⚠️  DBSCAN não detectou outliers (ajuste eps/min_samples)")
    
    click.echo(f"\n{Fore.GREEN}[OK] Comparação concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    dbscan_cli()