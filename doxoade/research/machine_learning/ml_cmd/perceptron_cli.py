# doxoade/research/machine_learning/ml_cmd/perceptron_cli.py
"""
CLI para Perceptron.
Objetivo: Demonstrar classificador linear simples.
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

from ml_core.from_scratch.perceptron import Perceptron
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def perceptron_cli():
    """CLI de Perceptron (classificador linear simples)."""
    pass


@perceptron_cli.command("self-test")
def self_test():
    """Executa os auto-testes do Perceptron."""
    click.echo("\n[INFO] Executando auto-testes do Perceptron...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.perceptron import test_perceptron
    
    try:
        test_perceptron()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@perceptron_cli.command("inspect")
def inspect():
    """Inspecciona a arquitetura do Perceptron."""
    click.echo("\n[INFO] Arquitetura do Perceptron")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}Perceptron{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Classificador linear simples")
    click.echo(f"  • Base histórica das redes neurais")
    click.echo(f"  • Métricas: Acurácia")
    
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  • Inicialização: pesos aleatórios pequenos")
    click.echo(f"  • Para cada amostra:")
    click.echo(f"    - Predição: ŷ = step(w·x + b)")
    click.echo(f"    - Erro: e = y - ŷ")
    click.echo(f"    - Atualização: w = w + lr * e * x")
    click.echo(f"    - Atualização: b = b + lr * e")
    click.echo(f"  • Repete por n_iterations épocas")
    
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Extremamente rápido")
    click.echo(f"  • Simples de implementar")
    click.echo(f"  • Interpretabilidade total")
    click.echo(f"  • Baseline para problemas lineares")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Só resolve problemas linearmente separáveis")
    click.echo(f"  • Não resolve XOR (limitação clássica)")
    click.echo(f"  • Sensível a outliers")
    click.echo(f"  • Requer feature scaling")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Baseline para classificação binária")
    click.echo(f"  • Dados linearmente separáveis")
    click.echo(f"  • Ensino de redes neurais")
    click.echo(f"  • Sistemas embarcados (simplicidade)")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@perceptron_cli.command("demo")
@click.option("--learning-rate", "-lr", default=0.1, help="Taxa de aprendizado")
@click.option("--n-iterations", "-n", default=100, help="Número de épocas")
@click.option("--n-samples", "-s", default=100, help="Número de amostras por classe")
def demo(learning_rate: float, n_iterations: int, n_samples: int):
    """Demonstra Perceptron em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: Perceptron")
    click.echo("=" * 60)
    click.echo(f"  Learning rate: {learning_rate}")
    click.echo(f"  Iterações: {n_iterations}")
    click.echo(f"  Amostras por classe: {n_samples}")
    
    # Dados sintéticos: 2 classes linearmente separáveis
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    
    X0 = np.random.randn(n_samples, 2) + [-2, -2]
    y0 = np.zeros(n_samples)
    
    X1 = np.random.randn(n_samples, 2) + [2, 2]
    y1 = np.ones(n_samples)
    
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {0, 1}")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    perceptron = Perceptron(learning_rate=learning_rate, n_iterations=n_iterations)
    perceptron.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = perceptron.get_params()
    accuracy = perceptron.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"\n{Fore.CYAN}Parâmetros aprendidos:{Style.RESET_ALL}")
    click.echo(f"  Pesos: {params['weights']}")
    click.echo(f"  Bias: {params['bias']:.4f}")
    
    # Predições
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = perceptron.predict(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {int(pred)} (esperado: {int(y[i])})")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    perceptron_cli()