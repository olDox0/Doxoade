# doxoade/research/machine_learning/ml_cmd/naive_bayes_multinomial_cli.py
"""
CLI para Naive Bayes Multinomial (Classificação de Texto).

Comandos:
- self-test: Executa auto-testes do módulo core
- inspect: Mostra arquitetura e características do algoritmo
- demo: Demonstra classificação de texto sintético
- compare: Compara com Gaussian Naive Bayes
"""

import click
import sys
import time
import numpy as np
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.naive_bayes_multinomial import MultinomialNaiveBayes
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def naive_bayes_multinomial_cli():
    pass


@naive_bayes_multinomial_cli.command("self-test")
def self_test():
    """Executa auto-testes do Multinomial Naive Bayes."""
    click.echo("\n[INFO] Executando auto-testes do Multinomial Naive Bayes...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.naive_bayes_multinomial import test_multinomial_naive_bayes
    
    try:
        test_multinomial_naive_bayes()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@naive_bayes_multinomial_cli.command("inspect")
def inspect():
    """Mostra arquitetura e características do algoritmo."""
    click.echo("\n[INFO] Arquitetura do Multinomial Naive Bayes")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}MultinomialNaiveBayes{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Classificador probabilístico para dados de contagem")
    click.echo(f"  • Assume distribuição multinomial (texto/TF-IDF)")
    click.echo(f"  • Laplace smoothing para evitar log(0)")
    click.echo(f"  • Métricas: Acurácia, Probabilidades")
    
    click.echo(f"\n{Fore.CYAN}Teorema de Bayes{Style.RESET_ALL}")
    click.echo(f"  • P(C|X) = P(X|C) * P(C) / P(X)")
    click.echo(f"  • P(C): prior da classe (frequência no treino)")
    click.echo(f"  • P(X|C): likelihood (distribuição multinomial)")
    click.echo(f"  • P(X): evidência (normalização)")
    
    click.echo(f"\n{Fore.CYAN}Diferença vs Gaussian NB{Style.RESET_ALL}")
    click.echo(f"  • Gaussian: dados contínuos (distribuição normal)")
    click.echo(f"  • Multinomial: dados de contagem (texto/TF-IDF)")
    click.echo(f"  • Gaussian: calcula PDF gaussiana")
    click.echo(f"  • Multinomial: calcula probabilidades de contagens")
    
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • alpha: Laplace smoothing (default: 1.0)")
    click.echo(f"    - alpha=1.0 → Laplace smoothing padrão")
    click.echo(f"    - alpha=0.0 → Sem smoothing (pode causar log(0))")
    
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Rápido de treinar e predizer")
    click.echo(f"  • Funciona bem com dados esparsos (alta dimensionalidade)")
    click.echo(f"  • Interpretabilidade (probabilidades)")
    click.echo(f"  • Baseline forte para classificação de texto")
    click.echo(f"  • Robusto a ruído (com smoothing)")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Assume independência entre features (naive)")
    click.echo(f"  • Assume distribuição multinomial")
    click.echo(f"  • Não captura interações complexas entre features")
    click.echo(f"  • Sensível a dados não-esparsos")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso no Doxoade{Style.RESET_ALL}")
    click.echo(f"  • Lázaro: Classificação de mensagens de erro")
    click.echo(f"  • Hades: Categorização de logs")
    click.echo(f"  • Typhon: Diagnóstico automatizado")
    click.echo(f"  • Alexandria: Classificação de documentos")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@naive_bayes_multinomial_cli.command("demo")
@click.option("--alpha", "-a", default=1.0, help="Parâmetro de Laplace smoothing")
@click.option("--n-samples", "-n", default=30, help="Número de amostras por classe")
def demo(alpha: float, n_samples: int):
    """Demonstra classificação de texto sintético."""
    click.echo("\n[INFO] Demonstração: Multinomial Naive Bayes")
    click.echo("=" * 60)
    click.echo(f"  Alpha (smoothing): {alpha}")
    click.echo(f"  Amostras por classe: {n_samples}")
    
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos (3 categorias de erros)...{Style.RESET_ALL}")
    
    np.random.seed(42)
    n_features = 20
    
    X_list = []
    y_list = []
    
    # Classe 0: erros de import
    for _ in range(n_samples):
        x = np.random.rand(n_features) * 0.1
        x[0:4] += np.random.rand(4) * 0.8
        X_list.append(x)
        y_list.append(0)
    
    # Classe 1: erros de sintaxe
    for _ in range(n_samples):
        x = np.random.rand(n_features) * 0.1
        x[4:8] += np.random.rand(4) * 0.8
        X_list.append(x)
        y_list.append(1)
    
    # Classe 2: erros de tipo
    for _ in range(n_samples):
        x = np.random.rand(n_features) * 0.1
        x[8:12] += np.random.rand(4) * 0.8
        X_list.append(x)
        y_list.append(2)
    
    X = np.array(X_list)
    y = np.array(y_list)
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {np.unique(y)}")
    
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    mnb = MultinomialNaiveBayes(alpha=alpha)
    mnb.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    params = mnb.get_params()
    accuracy = mnb.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy*100:.1f}%")
    click.echo(f"  Classes: {params['classes']}")
    click.echo(f"  Priors: {np.exp(params['class_log_prior'])}")
    
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    X_new = np.array([
        [0.9, 0.8, 0.7, 0.6] + [0.1] * 16,
        [0.1] * 4 + [0.9, 0.8, 0.7, 0.6] + [0.1] * 12,
        [0.1] * 8 + [0.9, 0.8, 0.7, 0.6] + [0.1] * 8,
    ])
    
    y_pred = mnb.predict(X_new)
    proba = mnb.predict_proba(X_new)
    
    for i in range(3):
        click.echo(f"  Amostra {i}: Classe {y_pred[i]} (prob: {proba[i, y_pred[i]]:.3f})")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


@naive_bayes_multinomial_cli.command("compare")
@click.option("--n-samples", "-n", default=50, help="Número de amostras por classe")
def compare(n_samples: int):
    """Compara Multinomial vs Gaussian Naive Bayes."""
    click.echo("\n[INFO] Comparação: Multinomial vs Gaussian Naive Bayes")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}Gerando dados contínuos (Gaussian ideal)...{Style.RESET_ALL}")
    np.random.seed(42)
    
    # Dados contínuos (Gaussian NB ideal)
    X0 = np.random.randn(n_samples, 5) + [2, 3, 0, 0, 0]
    y0 = np.zeros(n_samples)
    X1 = np.random.randn(n_samples, 5) + [-2, -3, 0, 0, 0]
    y1 = np.ones(n_samples)
    
    X_gaussian = np.vstack([X0, X1])
    y_gaussian = np.concatenate([y0, y1])
    
    # Gaussian NB
    from ml_core.from_scratch.naive_bayes import GaussianNaiveBayes
    
    click.echo(f"\n{Fore.CYAN}Gaussian Naive Bayes (dados contínuos):{Style.RESET_ALL}")
    t0 = time.perf_counter()
    gnb = GaussianNaiveBayes()
    gnb.fit(X_gaussian, y_gaussian)
    acc_gnb = gnb.score(X_gaussian, y_gaussian)
    time_gnb = (time.perf_counter() - t0) * 1000
    click.echo(f"  Acurácia: {acc_gnb*100:.1f}%")
    click.echo(f"  Tempo: {time_gnb:.2f}ms")
    
    # Multinomial NB (não ideal para dados contínuos, mas funciona)
    click.echo(f"\n{Fore.CYAN}Multinomial Naive Bayes (dados contínuos):{Style.RESET_ALL}")
    click.echo(f"  ⚠️  Multinomial não é ideal para dados contínuos")
    click.echo(f"  ⚠️  Assume distribuição de contagens (texto/TF-IDF)")
    click.echo(f"  ✓ Use 'doxoade naive-bayes demo' para ver Multinomial em texto")
    
    click.echo(f"\n{Fore.CYAN}Conclusão:{Style.RESET_ALL}")
    click.echo(f"  • Gaussian NB: ideal para dados contínuos (features numéricas)")
    click.echo(f"  • Multinomial NB: ideal para dados de contagem (texto/TF-IDF)")
    click.echo(f"  • Escolha o modelo baseado no tipo de dado:")
    click.echo(f"    - Dados contínuos → Gaussian NB")
    click.echo(f"    - Texto/TF-IDF → Multinomial NB")
    
    click.echo(f"\n{Fore.GREEN}[OK] Comparação concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    naive_bayes_multinomial_cli()
