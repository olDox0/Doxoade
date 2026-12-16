# doxoade/research/machine_learning/ml_cmd/naive_bayes_cli.py
"""
CLI para Naive Bayes Gaussiano.
Objetivo: Demonstrar classificador probabilístico.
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

from ml_core.from_scratch.naive_bayes import GaussianNaiveBayes
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def naive_bayes_cli():
    """CLI de Naive Bayes Gaussiano (classificador probabilístico)."""
    pass


@naive_bayes_cli.command("self-test")
def self_test():
    """Executa os auto-testes do Naive Bayes."""
    click.echo("\n[INFO] Executando auto-testes do Naive Bayes...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.naive_bayes import test_naive_bayes
    
    try:
        test_naive_bayes()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@naive_bayes_cli.command("inspect")
def inspect():
    """Inspecciona a arquitetura do Naive Bayes."""
    click.echo("\n[INFO] Arquitetura do Naive Bayes Gaussiano")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}GaussianNaiveBayes{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Classificador probabilístico")
    click.echo(f"  • Assume distribuição gaussiana por classe")
    click.echo(f"  • Métricas: Acurácia, Probabilidades")
    
    click.echo(f"\n{Fore.CYAN}Teorema de Bayes{Style.RESET_ALL}")
    click.echo(f"  • P(C|X) = P(X|C) * P(C) / P(X)")
    click.echo(f"  • P(C): prior da classe (frequência no treino)")
    click.echo(f"  • P(X|C): likelihood (distribuição gaussiana)")
    click.echo(f"  • P(X): evidência (normalização)")
    
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Rápido de treinar e predizer")
    click.echo(f"  • Funciona bem com poucas amostras")
    click.echo(f"  • Interpretabilidade (probabilidades)")
    click.echo(f"  • Baseline forte para classificação")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Assume independência entre features (naive)")
    click.echo(f"  • Assume distribuição gaussiana")
    click.echo(f"  • Não captura interações complexas")
    click.echo(f"  • Sensível a features correlacionadas")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Classificação de texto (spam detection)")
    click.echo(f"  • Baseline para problemas de classificação")
    click.echo(f"  • Dados com features contínuas")
    click.echo(f"  • Quando probabilidades são necessárias")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@naive_bayes_cli.command("demo")
@click.option("--n-samples", "-n", default=100, help="Número de amostras por classe")
@click.option("--n-features", "-f", default=2, help="Número de features")
def demo(n_samples: int, n_features: int):
    """Demonstra Naive Bayes em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: Naive Bayes Gaussiano")
    click.echo("=" * 60)
    click.echo(f"  Amostras por classe: {n_samples}")
    click.echo(f"  Features: {n_features}")
    
    # Dados sintéticos: 2 classes
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    
    # Classe 0: centrada em (2, 3, ...)
    center0 = np.arange(n_features) * 2
    X0 = np.random.randn(n_samples, n_features) + center0
    y0 = np.zeros(n_samples)
    
    # Classe 1: centrada em (-2, -3, ...)
    center1 = -np.arange(n_features) * 2
    X1 = np.random.randn(n_samples, n_features) + center1
    y1 = np.ones(n_samples)
    
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Centro Classe 0: {center0}")
    click.echo(f"  Centro Classe 1: {center1}")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    model = GaussianNaiveBayes()
    model.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = model.get_params()
    y_pred = model.predict(X)
    accuracy = model.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"\n{Fore.CYAN}Parâmetros aprendidos:{Style.RESET_ALL}")
    click.echo(f"  Priors: {params['class_priors']}")
    click.echo(f"  Means:")
    for i, mean in enumerate(params['means']):
        click.echo(f"    Classe {i}: {mean}")
    
    # Predições
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        proba = model.predict_proba(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {y_pred[i]} (prob: {proba[int(y_pred[i])]:.3f})")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    naive_bayes_cli()