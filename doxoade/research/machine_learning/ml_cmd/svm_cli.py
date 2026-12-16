# doxoade/research/machine_learning/ml_cmd/svm_cli.py
"""
CLI para Support Vector Machine.
Objetivo: Demonstrar classificador de margem máxima com kernels.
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

from ml_core.from_scratch.svm import SVM
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def svm_cli():
    """CLI de Support Vector Machine (classificador de margem máxima)."""
    pass


@svm_cli.command("self-test")
def self_test():
    """Executa os auto-testes do SVM."""
    click.echo("\n[INFO] Executando auto-testes do SVM...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.svm import test_svm
    
    try:
        test_svm()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@svm_cli.command("inspect")
def inspect():
    """Inspecciona a arquitetura do SVM."""
    click.echo("\n[INFO] Arquitetura do Support Vector Machine")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}SVM{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Classificador de margem máxima")
    click.echo(f"  • Suporte a kernels (linear, RBF)")
    click.echo(f"  • Regularização L2 (parâmetro C)")
    
    click.echo(f"\n{Fore.CYAN}SVM Linear{Style.RESET_ALL}")
    click.echo(f"  • Hinge loss: max(0, 1 - y * (w·x + b))")
    click.echo(f"  • Gradiente descendente para otimização")
    click.echo(f"  • Suporta dados linearmente separáveis")
    click.echo(f"  • Interpretabilidade: pesos = importância das features")
    
    click.echo(f"\n{Fore.CYAN}SVM com Kernel RBF{Style.RESET_ALL}")
    click.echo(f"  • Kernel Gaussiano: K(x, y) = exp(-gamma * ||x - y||²)")
    click.echo(f"  • Mapeia dados para espaço de alta dimensão")
    click.echo(f"  • Captura relações não-lineares")
    click.echo(f"  • Parâmetro gamma controla largura do kernel")
    
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • C: Regularização (maior C = menos regularização)")
    click.echo(f"  • gamma: Largura do kernel RBF")
    click.echo(f"  • learning_rate: Taxa de aprendizado")
    click.echo(f"  • n_iterations: Número de iterações")
    
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Efetivo em espaços de alta dimensão")
    click.echo(f"  • Robusto a overfitting (com regularização)")
    click.echo(f"  • Funciona bem com poucos dados")
    click.echo(f"  • Kernels permitem modelar relações complexas")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Lento para datasets muito grandes")
    click.echo(f"  • Sensível à escolha de hiperparâmetros")
    click.echo(f"  • Não fornece probabilidades diretamente")
    click.echo(f"  • Requer feature scaling para melhor performance")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Classificação de texto (spam, sentimentos)")
    click.echo(f"  • Reconhecimento de imagens")
    click.echo(f"  • Bioinformática (classificação de genes)")
    click.echo(f"  • Qualquer problema com margens claras entre classes")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@svm_cli.command("demo")
@click.option("--kernel", "-k", default="linear", type=click.Choice(['linear', 'rbf']))
@click.option("--C", "C", default=1.0, help="Parâmetro de regularização")  # ← Forçar nome do parâmetro
@click.option("--n-samples", "-n", default=100, help="Número de amostras por classe")
def demo(kernel: str, C: float, n_samples: int):
    """Demonstra SVM em dados sintéticos."""
    click.echo("\n[INFO] Demonstração: Support Vector Machine")
    click.echo("=" * 60)
    click.echo(f"  Kernel: {kernel}")
    click.echo(f"  C: {C}")
    click.echo(f"  Amostras por classe: {n_samples}")
    
    # Dados sintéticos: 2 classes
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    
    if kernel == 'linear':
        # Classes linearmente separáveis
        X_neg = np.random.randn(n_samples, 2) + [-2, -2]
        y_neg = -np.ones(n_samples)
        
        X_pos = np.random.randn(n_samples, 2) + [2, 2]
        y_pos = np.ones(n_samples)
    else:
        # Padrão XOR (não-linear)
        X_neg = np.vstack([
            np.random.randn(n_samples // 2, 2) + [-1, -1],
            np.random.randn(n_samples // 2, 2) + [1, 1]
        ])
        y_neg = -np.ones(n_samples)
        
        X_pos = np.vstack([
            np.random.randn(n_samples // 2, 2) + [-1, 1],
            np.random.randn(n_samples // 2, 2) + [1, -1]
        ])
        y_pos = np.ones(n_samples)
    
    X = np.vstack([X_neg, X_pos])
    y = np.concatenate([y_neg, y_pos])
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {-1, 1}")
    
    # Treinar modelo
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    
    gamma = 0.5 if kernel == 'rbf' else None
    svm = SVM(C=C, kernel=kernel, gamma=gamma, learning_rate=0.01, n_iterations=1000)
    svm.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Resultados
    params = svm.get_params()
    accuracy = svm.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"  Support Vectors: {params['n_support_vectors']}")
    
    # Predições
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = svm.predict(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {int(pred)} (esperado: {int(y[i])})")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    svm_cli()
