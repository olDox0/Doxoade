# doxoade/research/machine_learning/ml_cmd/gradient_boosting_cli.py
"""
CLI para Gradient Boosting.
Objetivo: Demonstrar ensemble de árvores para regressão e classificação.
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

from doxoade.research.machine_learning.ml_core.from_scratch.gradient_boosting import (
    GradientBoostingRegressor,
    GradientBoostingClassifier,
    test_gradient_boosting
)
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def gradient_boosting_cli():
    """CLI de Gradient Boosting (ensemble de árvores)."""
    pass


@gradient_boosting_cli.command("self-test")
def self_test():
    """Executa os auto-testes do Gradient Boosting."""
    click.echo("\n[INFO] Executando auto-testes do Gradient Boosting...")
    click.echo("=" * 60)
    
    try:
        test_gradient_boosting()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@gradient_boosting_cli.command("inspect")
def inspect():
    """Inspecciona a arquitetura do Gradient Boosting."""
    click.echo("\n[INFO] Arquitetura do Gradient Boosting")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}GradientBoostingRegressor{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Ensemble de árvores de decisão")
    click.echo(f"  • Boosting iterativo com resíduos")
    click.echo(f"  • Métricas: R² (coeficiente de determinação)")
    
    click.echo(f"\n{Fore.CYAN}GradientBoostingClassifier{Style.RESET_ALL}")
    click.echo(f"  • Classificação binária")
    click.echo(f"  • Log-loss como função de perda")
    click.echo(f"  • Sigmoide para probabilidades")
    click.echo(f"  • Métricas: Acurácia")
    
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  1. Predição inicial: média (reg) ou log-odds (class)")
    click.echo(f"  2. Para cada estimador:")
    click.echo(f"     - Calcular resíduos (gradiente negativo)")
    click.echo(f"     - Treinar árvore nos resíduos")
    click.echo(f"     - Atualizar predição: pred += lr * tree_pred")
    click.echo(f"  3. Predição final: soma de todas as árvores")
    
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • n_estimators: número de árvores (default: 100)")
    click.echo(f"  • learning_rate: taxa de aprendizado (default: 0.1)")
    click.echo(f"  • max_depth: profundidade máxima (default: 3)")
    click.echo(f"  • min_samples_split: mínimo para split (default: 2)")
    
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Alta performance (frequentemente state-of-the-art)")
    click.echo(f"  • Robusto a overfitting (com regularização)")
    click.echo(f"  • Lida bem com features não-lineares")
    click.echo(f"  • Não requer feature scaling")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Lento para treinar (sequencial)")
    click.echo(f"  • Sensível a hiperparâmetros")
    click.echo(f"  • Não lida bem com dados muito esparsos")
    click.echo(f"  • Interpretabilidade reduzida (ensemble)")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Competições de ML (Kaggle)")
    click.echo(f"  • Ranking e recomendação")
    click.echo(f"  • Detecção de anomalias")
    click.echo(f"  • Qualquer problema tabular")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@gradient_boosting_cli.command("demo-reg")
@click.option("--n-estimators", "-n", default=50, help="Número de árvores")
@click.option("--learning-rate", "-lr", default=0.1, help="Taxa de aprendizado")
@click.option("--max-depth", "-d", default=3, help="Profundidade máxima")
@click.option("--n-samples", "-s", default=100, help="Número de amostras")
def demo_reg(n_estimators: int, learning_rate: float, max_depth: int, n_samples: int):
    """Demonstra Gradient Boosting Regressor em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: Gradient Boosting Regressor")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  learning_rate: {learning_rate}")
    click.echo(f"  max_depth: {max_depth}")
    click.echo(f"  Amostras: {n_samples}")
    
    # Dados sintéticos: y = 2*x1 + 3*x2 + 1 + ruído
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    X = np.random.randn(n_samples, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1 + np.random.randn(n_samples) * 0.5
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Target: y = 2*x1 + 3*x2 + 1 + ruído")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    gb = GradientBoostingRegressor(
        n_estimators=n_estimators,
        learning_rate=learning_rate,
        max_depth=max_depth
    )
    gb.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = gb.get_params()
    y_pred = gb.predict(X)
    r2 = gb.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  R²: {r2:.4f}")
    click.echo(f"  Árvores: {params['n_trees']}")
    
    # Predições
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, n_samples)):
        click.echo(f"  X={X[i]} → y_pred={y_pred[i]:.4f} (y_true={y[i]:.4f})")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


@gradient_boosting_cli.command("demo-class")
@click.option("--n-estimators", "-n", default=50, help="Número de árvores")
@click.option("--learning-rate", "-lr", default=0.1, help="Taxa de aprendizado")
@click.option("--max-depth", "-d", default=3, help="Profundidade máxima")
@click.option("--n-samples", "-s", default=100, help="Número de amostras por classe")
def demo_class(n_estimators: int, learning_rate: float, max_depth: int, n_samples: int):
    """Demonstra Gradient Boosting Classifier em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: Gradient Boosting Classifier")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  learning_rate: {learning_rate}")
    click.echo(f"  max_depth: {max_depth}")
    click.echo(f"  Amostras por classe: {n_samples}")
    
    # Dados sintéticos: 2 classes
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    
    # Classe 0: centrada em (-2, -2)
    X0 = np.random.randn(n_samples, 2) + [-2, -2]
    y0 = np.zeros(n_samples)
    
    # Classe 1: centrada em (2, 2)
    X1 = np.random.randn(n_samples, 2) + [2, 2]
    y1 = np.ones(n_samples)
    
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {0, 1}")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    gb = GradientBoostingClassifier(
        n_estimators=n_estimators,
        learning_rate=learning_rate,
        max_depth=max_depth
    )
    gb.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = gb.get_params()
    accuracy = gb.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"  Árvores: {params['n_trees']}")
    
    # Predições
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = gb.predict(X[i:i+1])[0]
        proba = gb.predict_proba(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {int(pred)} (prob: {proba[int(pred)]:.3f})")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    gradient_boosting_cli()