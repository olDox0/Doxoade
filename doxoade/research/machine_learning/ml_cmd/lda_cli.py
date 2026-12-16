# doxoade/research/machine_learning/ml_cmd/lda_cli.py
"""
CLI para Linear Discriminant Analysis (LDA).
Objetivo: Demonstrar redução dimensional supervisionada.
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

from ml_core.from_scratch.lda import LDA
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def lda_cli():
    """CLI de Linear Discriminant Analysis (redução dimensional supervisionada)."""
    pass


@lda_cli.command("self-test")
def self_test():
    """Executa os auto-testes do LDA."""
    click.echo("\n[INFO] Executando auto-testes do LDA...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.lda import test_lda
    
    try:
        test_lda()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@lda_cli.command("inspect")
def inspect():
    """Inspecciona a arquitetura do LDA."""
    click.echo("\n[INFO] Arquitetura do Linear Discriminant Analysis")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}LDA (Linear Discriminant Analysis){Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Redução dimensional supervisionada")
    click.echo(f"  • Classificação multiclasse")
    click.echo(f"  • Complemento ao PCA (supervisionado vs não-supervisionado)")
    
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  1. Calcular média de cada classe: μ₁, μ₂, ..., μₖ")
    click.echo(f"  2. Calcular matriz de dispersão dentro das classes (S_W)")
    click.echo(f"  3. Calcular matriz de dispersão entre as classes (S_B)")
    click.echo(f"  4. Resolver problema de autovalor: S_W⁻¹ S_B w = λw")
    click.echo(f"  5. Selecionar top k autovetores (k = n_classes - 1)")
    click.echo(f"  6. Projetar dados no subespaço discriminante")
    
    click.echo(f"\n{Fore.CYAN}Diferença vs PCA{Style.RESET_ALL}")
    click.echo(f"  • PCA: maximiza variância total (não-supervisionado)")
    click.echo(f"  • LDA: maximiza separação entre classes (supervisionado)")
    click.echo(f"  • PCA: até n_features componentes")
    click.echo(f"  • LDA: até n_classes - 1 componentes")
    click.echo(f"  • PCA: bom para compressão e visualização")
    click.echo(f"  • LDA: bom para classificação e separação de classes")
    
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • n_components: número de componentes (default: n_classes - 1)")
    
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Redução dimensional eficaz para classificação")
    click.echo(f"  • Preserva informação discriminativa entre classes")
    click.echo(f"  • Rápido de treinar e predizer")
    click.echo(f"  • Interpretabilidade (componentes lineares)")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Assume distribuição gaussiana por classe")
    click.echo(f"  • Assume covariâncias iguais entre classes")
    click.echo(f"  • Limitado a n_classes - 1 componentes")
    click.echo(f"  • Sensível a outliers")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Classificação multiclasse com alta dimensionalidade")
    click.echo(f"  • Redução dimensional supervisionada")
    click.echo(f"  • Pré-processamento para outros classificadores")
    click.echo(f"  • Visualização de dados multiclasse (2D/3D)")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@lda_cli.command("demo")
@click.option("--n-components", "-c", default=2, help="Número de componentes")
@click.option("--n-samples", "-n", default=50, help="Número de amostras por classe")
@click.option("--n-classes", "-k", default=3, help="Número de classes")
def demo(n_components: int, n_samples: int, n_classes: int):
    """Demonstra LDA em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: Linear Discriminant Analysis")
    click.echo("=" * 60)
    click.echo(f"  n_components: {n_components}")
    click.echo(f"  Amostras por classe: {n_samples}")
    click.echo(f"  Classes: {n_classes}")
    
    # Dados sintéticos: n_classes bem separadas
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    
    n_features = 5
    X_list = []
    y_list = []
    
    # Gerar classes em posições diferentes
    for i in range(n_classes):
        center = np.random.uniform(-10, 10, size=n_features) * (i + 1)
        X_c = np.random.randn(n_samples, n_features) + center
        y_c = np.full(n_samples, i)
        X_list.append(X_c)
        y_list.append(y_c)
    
    X = np.vstack(X_list)
    y = np.concatenate(y_list)
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {np.unique(y)}")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    lda = LDA(n_components=n_components)
    lda.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = lda.get_params()
    X_transformed = lda.transform(X)
    accuracy = lda.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"  Componentes: {params['n_components']}")
    click.echo(f"  Variância explicada: {params['explained_variance_ratio']}")
    
    # Visualização da transformação
    click.echo(f"\n{Fore.CYAN}Transformação dimensional:{Style.RESET_ALL}")
    click.echo(f"  Original: {X.shape}")
    click.echo(f"  Transformado: {X_transformed.shape}")
    
    # Predições
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = lda.predict(X[i:i+1])[0]
        click.echo(f"  Classe real: {int(y[i])} | Predita: {int(pred)}")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


@lda_cli.command("compare-pca")
@click.option("--n-components", "-c", default=2, help="Número de componentes")
def compare_pca(n_components: int):
    """Compara LDA vs PCA em dados multiclasse."""
    click.echo("\n[INFO] Comparação: LDA vs PCA")
    click.echo("=" * 60)
    
    # Dados sintéticos: 3 classes
    click.echo(f"\n{Fore.CYAN}Gerando dados multiclasse...{Style.RESET_ALL}")
    np.random.seed(42)
    
    # 3 classes bem separadas
    X0 = np.random.randn(50, 4) + [0, 0, 0, 0]
    X1 = np.random.randn(50, 4) + [5, 5, 5, 5]
    X2 = np.random.randn(50, 4) + [-5, 5, -5, 5]
    
    X = np.vstack([X0, X1, X2])
    y = np.concatenate([np.zeros(50), np.ones(50), np.full(50, 2)])
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: 3")
    
    # LDA
    click.echo(f"\n{Fore.CYAN}LDA (supervisionado):{Style.RESET_ALL}")
    t0 = time.perf_counter()
    lda = LDA(n_components=n_components)
    lda.fit(X, y)
    time_lda = (time.perf_counter() - t0) * 1000
    
    accuracy_lda = lda.score(X, y)
    click.echo(f"  Tempo: {time_lda:.2f}ms")
    click.echo(f"  Acurácia: {accuracy_lda:.4f}")
    click.echo(f"  Variância explicada: {lda.explained_variance_ratio()}")
    
    # PCA (simulado - apenas para comparação conceitual)
    click.echo(f"\n{Fore.CYAN}PCA (não-supervisionado):{Style.RESET_ALL}")
    click.echo(f"  ⚠️  PCA não usa labels, então não pode ser comparado diretamente")
    click.echo(f"  ⚠️  PCA maximiza variância total, não separação entre classes")
    click.echo(f"  ✓ Use 'doxoade pca demo' para ver PCA em ação")
    
    # Conclusão
    click.echo(f"\n{Fore.CYAN}Conclusão:{Style.RESET_ALL}")
    if accuracy_lda > 0.90:
        click.echo(f"  ✓ LDA alcançou {accuracy_lda*100:.1f}% de acurácia")
        click.echo(f"  ✓ LDA é ideal para classificação multiclasse")
    else:
        click.echo(f"  ⚠️  LDA: {accuracy_lda*100:.1f}% (ajuste n_components)")
    
    click.echo(f"\n{Fore.GREEN}[OK] Comparação concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    lda_cli()