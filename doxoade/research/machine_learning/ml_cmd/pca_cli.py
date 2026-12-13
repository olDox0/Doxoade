# doxoade/research/machine_learning/ml_cmd/pca_cli.py
"""
CLI para Orquestração, Teste e Visualização do PCA.
Objetivo: Fornecer comandos modulares para reduzir, testar e visualizar o PCA.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import numpy as np
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.pca import PCA

@click.group()
def pca_cli():
    """CLI de Investigação e Prototipagem do PCA."""
    pass

@pca_cli.command("test-reduction")
@click.option("--n-features", "-f", default=5, help="Dimensões originais")
@click.option("--n-components", "-c", default=2, help="Dimensões alvo")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--seed", default=42, help="Semente aleatória")
def test_reduction(n_features: int, n_components: int, samples: int, seed: int):
    """
    Testa a redução de dimensionalidade do PCA.
    Fluxo:
    1. Gera dados correlacionados em alta dimensão
    2. Aplica PCA
    3. Mostra variância explicada e erro de reconstrução
    """
    click.echo("\n[INFO] Testando PCA - Redução de Dimensionalidade")
    click.echo("=" * 60)
    click.echo(f"  Features originais: {n_features}")
    click.echo(f"  Componentes alvo: {n_components}")
    click.echo(f"  Amostras: {samples}")
    click.echo(f"  Seed: {seed}")
    
    try:
        np.random.seed(seed)
        
        # Gerar dados correlacionados (plano inclinado em alta dimensão)
        t = np.random.rand(samples) * 10
        noise = np.random.randn(samples, n_features) * 0.1
        
        # Cada feature é uma combinação linear de t + ruído
        X = np.column_stack([
            (i + 1) * t + noise[:, i] for i in range(n_features)
        ])
        
        # Aplicar PCA
        pca = PCA(n_components=n_components)
        X_transformed = pca.fit_transform(X)
        
        click.echo(f"\n[RESULTADO] Shape original: {X.shape}")
        click.echo(f"[RESULTADO] Shape transformado: {X_transformed.shape}")
        
        click.echo(f"\n[RESULTADO] Variância explicada por componente:")
        for i, ratio in enumerate(pca.explained_variance_ratio):
            bar = '█' * int(ratio * 40)
            click.echo(f"  PC{i+1}: {bar} {ratio*100:6.2f}%")
        
        total_var = sum(pca.explained_variance_ratio) * 100
        click.echo(f"\n[RESULTADO] Variância total retida: {total_var:.2f}%")
        
        # Erro de reconstrução
        X_reconstructed = pca.inverse_transform(X_transformed)
        error = np.mean((X - X_reconstructed) ** 2)
        click.echo(f"[RESULTADO] Erro de reconstrução (MSE): {error:.6f}")
        
        if total_var > 90:
            click.echo("\n[OK] Teste passou (variância retida > 90%)")
        else:
            click.echo(f"\n[WARN] Variância retida baixa: {total_var:.2f}%")
        
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()

@pca_cli.command("inspect")
@click.option("--n-components", "-c", default=2, help="Componentes principais")
def inspect(n_components: int):
    """
    Inspecciona a configuração do PCA.
    Fluxo:
    1. Mostra parâmetros configuráveis
    2. Mostra características do algoritmo
    3. Mostra casos de uso
    """
    click.echo("\n[INFO] Configuração do PCA")
    click.echo("=" * 60)
    
    try:
        pca = PCA(n_components=n_components)
        
        click.echo(f"\nParâmetros:")
        click.echo(f"  n_components: {pca.n_components}")
        
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Redução de Dimensionalidade Não Supervisionada")
        click.echo(f"  Abordagem: Decomposição Espectral (autovalores/autovetores)")
        click.echo(f"  Base Matemática: Matriz de Covariância")
        click.echo(f"  Complexidade: O(n*d² + d³)")
        click.echo(f"    - n = amostras")
        click.echo(f"    - d = dimensões")
        
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Reduz dimensionalidade preservando variância")
        click.echo(f"  ✔ Remove correlação entre features")
        click.echo(f"  ✔ Visualização de dados em 2D/3D")
        click.echo(f"  ✔ Acelera outros algoritmos (K-Means, KNN)")
        click.echo(f"  ✔ Determinístico (sem aleatoriedade)")
        
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Apenas transformações lineares")
        click.echo(f"  ✘ Perde interpretabilidade das features originais")
        click.echo(f"  ✘ Sensível a escala (requer normalização)")
        click.echo(f"  ✘ Assume que variância = informação")
        
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Horus: Visualização de padrões de uso em 2D")
        click.echo(f"  • Hades: Redução de dimensionalidade de logs")
        click.echo(f"  • Zeus: Pré-processamento para KNN/K-Means")
        click.echo(f"  • Typhon: Compressão de features para diagnóstico")
        
        click.echo(f"\n[OK] Inspeção concluída.\n")
        
    except Exception as e:
        click.echo(f"[ER] Falha na inspeção: {e}", err=True)

@pca_cli.command("visualize")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--n-features", "-f", default=10, help="Features originais")
@click.option("--seed", default=42, help="Semente aleatória")
def visualize(samples: int, n_features: int, seed: int):
    """
    Visualiza dados de alta dimensão projetados em 2D via PCA.
    Fluxo:
    1. Gera dados em alta dimensão
    2. Aplica PCA para 2D
    3. Renderiza scatter plot em ASCII
    """
    
    click.echo("\n[INFO] Visualização ASCII do PCA (projeção 2D)")
    click.echo("=" * 60)
    
    try:
        np.random.seed(seed)
        
        # Gerar dados em alta dimensão com estrutura
        # 2 clusters em espaço de alta dimensão
        cluster1 = np.random.randn(samples // 2, n_features) + np.ones(n_features) * 2
        cluster2 = np.random.randn(samples // 2, n_features) - np.ones(n_features) * 2
        X = np.vstack([cluster1, cluster2])
        labels = np.array([0] * (samples // 2) + [1] * (samples // 2))
        
        # Aplicar PCA para 2D
        pca = PCA(n_components=2)
        X_2d = pca.fit_transform(X)
        
        click.echo(f"\n[RESULTADO] Projeção {n_features}D -> 2D")
        click.echo(f"  Variância retida: {sum(pca.explained_variance_ratio) * 100:.2f}%")
        click.echo(f"  PC1 explica: {pca.explained_variance_ratio[0] * 100:.2f}%")
        click.echo(f"  PC2 explica: {pca.explained_variance_ratio[1] * 100:.2f}%")
        
        # Definir grid ASCII
        GRID_W = 60
        GRID_H = 20
        
        x_min, x_max = X_2d[:, 0].min() - 0.5, X_2d[:, 0].max() + 0.5
        y_min, y_max = X_2d[:, 1].min() - 0.5, X_2d[:, 1].max() + 0.5
        
        # Criar grid vazio
        grid = [[' ' for _ in range(GRID_W)] for _ in range(GRID_H)]
        
        # Símbolos e cores por cluster
        symbols = ['●', '■']
        colors = [Fore.GREEN, Fore.YELLOW]
        
        # Mapear pontos para o grid
        for i, (x, y) in enumerate(X_2d):
            gx = int((x - x_min) / (x_max - x_min) * (GRID_W - 1))
            gy = int((y - y_min) / (y_max - y_min) * (GRID_H - 1))
            gy = GRID_H - 1 - gy
            
            gx = max(0, min(GRID_W - 1, gx))
            gy = max(0, min(GRID_H - 1, gy))
            
            cluster_id = labels[i]
            color = colors[cluster_id % len(colors)]
            sym = symbols[cluster_id % len(symbols)]
            grid[gy][gx] = f"{color}{sym}{Style.RESET_ALL}"
        
        # Renderizar legenda
        click.echo(f"\n  Legenda:")
        click.echo(f"    {Fore.GREEN}●{Style.RESET_ALL} = Cluster 0 (originalmente em +2)")
        click.echo(f"    {Fore.YELLOW}■{Style.RESET_ALL} = Cluster 1 (originalmente em -2)")
        
        # Renderizar grid
        click.echo(f"\n  {'─' * GRID_W}")
        for row in grid:
            line = ''.join(row)
            click.echo(f"  │ {line} │")
        click.echo(f"  {'─' * GRID_W}")
        click.echo(f"  PC1: [{x_min:.2f}, {x_max:.2f}]  PC2: [{y_min:.2f}, {y_max:.2f}]")
        
        # Verificar separabilidade
        click.echo(f"\n[RESULTADO] Separação dos clusters em 2D:")
        c0 = X_2d[labels == 0].mean(axis=0)
        c1 = X_2d[labels == 1].mean(axis=0)
        dist = np.linalg.norm(c0 - c1)
        click.echo(f"  Distância entre centróides: {dist:.2f}")
        
        if dist > 2.0:
            click.echo(f"  {Fore.GREEN}✔ Clusters bem separados em 2D{Style.RESET_ALL}")
        else:
            click.echo(f"  {Fore.YELLOW}⚠ Clusters com sobreposição parcial{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"[ER] Falha na visualização: {e}", err=True)
        import traceback
        traceback.print_exc()

@pca_cli.command("components")
@click.option("--n-features", "-f", default=5, help="Features originais")
@click.option("--n-components", "-c", default=2, help="Componentes principais")
@click.option("--samples", "-s", default=100, help="Amostras")
def components(n_features: int, n_components: int, samples: int):
    """
    Mostra os componentes principais (autovetores) aprendidos.
    Fluxo:
    1. Gera dados correlacionados
    2. Aplica PCA
    3. Mostra matriz de componentes
    """
    click.echo("\n[INFO] Componentes Principais (Autovetores)")
    click.echo("=" * 60)
    
    try:
        np.random.seed(42)
        
        # Gerar dados correlacionados
        t = np.random.rand(samples) * 10
        noise = np.random.randn(samples, n_features) * 0.1
        X = np.column_stack([
            (i + 1) * t + noise[:, i] for i in range(n_features)
        ])
        
        # Aplicar PCA
        pca = PCA(n_components=n_components)
        pca.fit(X)
        
        click.echo(f"\nMatriz de Componentes ({n_components} x {n_features}):")
        click.echo(f"(cada linha é um autovetor, cada coluna é uma feature original)")
        click.echo()
        
        # Header
        header = "         " + "  ".join([f"F{i:>2}" for i in range(n_features)])
        click.echo(header)
        click.echo("        " + "──" * (n_features * 3 + 1))
        
        # Linhas (componentes)
        for i in range(n_components):
            row = f"PC{i+1}     "
            for j in range(n_features):
                val = pca.components[i, j]
                # Colorir por magnitude
                if abs(val) > 0.5:
                    color = Fore.RED if val > 0 else Fore.BLUE
                elif abs(val) > 0.2:
                    color = Fore.YELLOW
                else:
                    color = Fore.LIGHTBLACK_EX
                row += f"{color}{val:+.2f}{Style.RESET_ALL} "
            click.echo(row)
        
        click.echo(f"\nInterpretação:")
        click.echo(f"  • Valores altos (|v| > 0.5) indicam forte contribuição")
        click.echo(f"  • Sinal (+/-) indica direção da correlação")
        click.echo(f"  • PC1 captura a direção de maior variância")
        
        # Mostrar variância explicada
        click.echo(f"\nVariância Explicada:")
        for i, ratio in enumerate(pca.explained_variance_ratio):
            bar = '█' * int(ratio * 30)
            click.echo(f"  PC{i+1}: {bar} {ratio*100:6.2f}%")
        
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    pca_cli()
