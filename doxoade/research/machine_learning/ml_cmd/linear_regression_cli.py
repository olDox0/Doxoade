# doxoade/research/machine_learning/ml_cmd/linear_regression_cli.py
"""
CLI para Regressão Linear.
Objetivo: Demonstrar baseline de regressão com interpretabilidade.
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

from ml_core.from_scratch.linear_regression import LinearRegression
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def linear_regression_cli():
    """CLI de Regressão Linear (baseline para regressão)."""
    pass


@linear_regression_cli.command("self-test")
def self_test():
    """Executa os auto-testes da Regressão Linear."""
    click.echo("\n[INFO] Executando auto-testes da Regressão Linear...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.linear_regression import test_linear_regression
    
    try:
        test_linear_regression()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@linear_regression_cli.command("inspect")
def inspect():
    """Inspecciona a arquitetura da Regressão Linear."""
    click.echo("\n[INFO] Arquitetura da Regressão Linear")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}LinearRegression{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Dois métodos de otimização:")
    click.echo(f"    - Equações Normais (analítico, exato)")
    click.echo(f"    - Gradiente Descendente (iterativo, escalável)")
    click.echo(f"  • Métricas: R² (coeficiente de determinação)")
    click.echo(f"  • Interpretabilidade: coeficientes = importância das features")
    
    click.echo(f"\n{Fore.CYAN}Equações Normais{Style.RESET_ALL}")
    click.echo(f"  • Fórmula: w = (X^T X)^-1 X^T y")
    click.echo(f"  • Complexidade: O(n³) para inversão de matriz")
    click.echo(f"  • Vantagem: solução exata, sem hiperparâmetros")
    click.echo(f"  • Desvantagem: lento para n_features > 1000")
    
    click.echo(f"\n{Fore.CYAN}Gradiente Descendente{Style.RESET_ALL}")
    click.echo(f"  • Fórmula: w = w - lr * (1/n) * X^T (Xw - y)")
    click.echo(f"  • Complexidade: O(n) por iteração")
    click.echo(f"  • Vantagem: escalável, funciona com muitos features")
    click.echo(f"  • Desvantagem: requer tuning de learning_rate")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Baseline para problemas de regressão")
    click.echo(f"  • Interpretabilidade (coeficientes = pesos)")
    click.echo(f"  • Features lineares (relações lineares)")
    click.echo(f"  • Dados com poucas features (< 1000)")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Assume relação linear")
    click.echo(f"  • Sensível a outliers")
    click.echo(f"  • Não captura interações complexas")
    click.echo(f"  • Requer feature scaling para gradiente descendente")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@linear_regression_cli.command("demo")
@click.option("--method", "-m", default="normal", type=click.Choice(['normal', 'gradient']))
@click.option("--n-samples", "-n", default=100, help="Número de amostras")
@click.option("--noise", default=0.1, help="Nível de ruído")
def demo(method: str, n_samples: int, noise: float):
    """Demonstra Regressão Linear em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: Regressão Linear")
    click.echo("=" * 60)
    click.echo(f"  Método: {method}")
    click.echo(f"  Amostras: {n_samples}")
    click.echo(f"  Ruído: {noise}")
    
    # Dados sintéticos: y = 2*x1 + 3*x2 + 1 + ruído
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    X = np.random.randn(n_samples, 2)
    y_true = 2 * X[:, 0] + 3 * X[:, 1] + 1
    y = y_true + np.random.randn(n_samples) * noise
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Target: y = 2*x1 + 3*x2 + 1 + ruído")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    if method == 'normal':
        model = LinearRegression(method='normal')
    else:
        model = LinearRegression(method='gradient', learning_rate=0.1, n_iterations=1000)
    
    model.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = model.get_params()
    y_pred = model.predict(X)
    r2 = model.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  R²: {r2:.4f}")
    click.echo(f"\n{Fore.CYAN}Coeficientes aprendidos:{Style.RESET_ALL}")
    click.echo(f"  x1: {params['weights'][0]:.4f} (esperado: 2.0)")
    click.echo(f"  x2: {params['weights'][1]:.4f} (esperado: 3.0)")
    click.echo(f"  intercepto: {params['intercept']:.4f} (esperado: 1.0)")
    
    # Predições
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, n_samples)):
        click.echo(f"  X={X[i]} → y_pred={y_pred[i]:.4f} (y_true={y_true[i]:.4f})")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    linear_regression_cli()