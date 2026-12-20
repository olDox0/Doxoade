# doxoade/research/machine_learning/ml_cmd/adaboost_cli.py
"""
CLI para AdaBoost (Adaptive Boosting).

Comandos:
- self-test: Executa auto-testes do módulo core
- inspect: Mostra arquitetura e características do algoritmo
- demo: Demonstra classificação com dataset sintético
- compare: Compara com Decision Tree, Random Forest e Gradient Boosting
- evolution: Mostra evolução do erro ao longo dos estimadores
"""

import click
import sys
import time
import numpy as np
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.adaboost import AdaBoostClassifier, DecisionStump
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def adaboost_cli():
    pass


@adaboost_cli.command("self-test")
def self_test():
    """Executa auto-testes do AdaBoost."""
    click.echo("\n[INFO] Executando auto-testes do AdaBoost...")
    click.echo("=" * 60)
    
    from ml_core.from_scratch.adaboost import test_adaboost
    
    try:
        test_adaboost()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@adaboost_cli.command("inspect")
def inspect():
    """Mostra arquitetura e características do algoritmo."""
    click.echo("\n[INFO] Arquitetura do AdaBoost")
    click.echo("=" * 60)
    
    click.echo(f"\n{Fore.CYAN}AdaBoostClassifier{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Ensemble sequencial de Decision Stumps")
    click.echo(f"  • Algoritmo SAMME (Stagewise Additive Modeling)")
    click.echo(f"  • Classificação binária")
    click.echo(f"  • Métricas: Acurácia, Probabilidades (via sigmoid)")
    
    click.echo(f"\n{Fore.CYAN}Algoritmo SAMME{Style.RESET_ALL}")
    click.echo(f"  1. Inicializar pesos das amostras: w_i = 1/n")
    click.echo(f"  2. Para cada estimador t:")
    click.echo(f"     a. Treinar stump h_t com pesos w")
    click.echo(f"     b. Calcular erro ponderado: ε_t = Σ w_i * I(y_i ≠ h_t(x_i))")
    click.echo(f"     c. Calcular peso do stump: α_t = lr * 0.5 * log((1-ε)/ε)")
    click.echo(f"     d. Atualizar pesos: w_i = w_i * exp(-α_t * y_i * h_t(x_i))")
    click.echo(f"     e. Normalizar pesos: w_i = w_i / Σ w_i")
    click.echo(f"  3. Predição final: sign(Σ α_t * h_t(x))")
    
    click.echo(f"\n{Fore.CYAN}Diferença vs Outros Ensembles{Style.RESET_ALL}")
    click.echo(f"  • vs Random Forest:")
    click.echo(f"    - RF: árvores independentes (bagging paralelo)")
    click.echo(f"    - AdaBoost: árvores sequenciais (boosting)")
    click.echo(f"    - RF: reduz variância, AdaBoost: reduz viés")
    click.echo(f"  • vs Gradient Boosting:")
    click.echo(f"    - GB: ajusta resíduos (gradiente da loss)")
    click.echo(f"    - AdaBoost: ajusta pesos das amostras")
    click.echo(f"    - GB: mais flexível (várias loss functions)")
    click.echo(f"    - AdaBoost: mais simples, stumps fracos")
    
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • n_estimators: número máximo de stumps (default: 50)")
    click.echo(f"  • learning_rate: taxa de aprendizado (default: 1.0)")
    click.echo(f"    - Valores menores → mais conservador")
    click.echo(f"    - Requer mais estimadores para convergir")
    click.echo(f"  • random_state: seed para reprodutibilidade")
    
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Rápido de treinar (stumps são simples)")
    click.echo(f"  • Reduz viés (foca nos erros anteriores)")
    click.echo(f"  • Funciona bem com dados tabulares")
    click.echo(f"  • Não requer feature scaling")
    click.echo(f"  • Interpretabilidade (feature importance)")
    
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Sensível a ruído e outliers")
    click.echo(f"  • Apenas classificação binária")
    click.echo(f"  • Stumps fracos limitam expressividade")
    click.echo(f"  • Pode overfitar se muitos estimadores")
    
    click.echo(f"\n{Fore.CYAN}Casos de Uso no Doxoade{Style.RESET_ALL}")
    click.echo(f"  • Hades: Classificação robusta de logs")
    click.echo(f"  • Typhon: Diagnóstico com ensemble leve")
    click.echo(f"  • Zeus: Decisões rápidas baseadas em regras")
    click.echo(f"  • Complemento a RF e GB em benchmarks")
    
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@adaboost_cli.command("demo")
@click.option("--n-estimators", "-n", default=50, help="Número de estimadores")
@click.option("--learning-rate", "-lr", default=1.0, help="Taxa de aprendizado")
@click.option("--n-samples", "-s", default=50, help="Amostras por classe")
def demo(n_estimators: int, learning_rate: float, n_samples: int):
    """Demonstra classificação com dataset sintético."""
    click.echo("\n[INFO] Demonstração: AdaBoost Classifier")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  learning_rate: {learning_rate}")
    click.echo(f"  Amostras por classe: {n_samples}")
    
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos (2 classes gaussianas)...{Style.RESET_ALL}")
    
    np.random.seed(42)
    X0 = np.random.randn(n_samples, 2) + np.array([-2, -2])
    y0 = np.zeros(n_samples)
    X1 = np.random.randn(n_samples, 2) + np.array([2, 2])
    y1 = np.ones(n_samples)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {np.unique(y)}")
    
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    ada = AdaBoostClassifier(
        n_estimators=n_estimators,
        learning_rate=learning_rate,
        random_state=42
    )
    ada.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    
    params = ada.get_params()
    accuracy = ada.score(X, y)
    
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy*100:.1f}%")
    click.echo(f"  Estimadores treinados: {params['n_estimators_fitted']}/{params['n_estimators']}")
    click.echo(f"  Alpha médio: {params['mean_alpha']:.4f}")
    
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = ada.predict(X[i:i+1])[0]
        proba = ada.predict_proba(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {int(pred)} (prob: {proba[int(pred)]:.3f})")
    
    click.echo(f"\n{Fore.CYAN}Feature importance:{Style.RESET_ALL}")
    importance = ada.feature_importance(n_features=X.shape[1])
    for i, imp in enumerate(importance):
        bar = '█' * int(imp * 30)
        click.echo(f"  Feature {i}: {bar} {imp*100:.1f}%")
    
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")


@adaboost_cli.command("compare")
@click.option("--n-estimators", "-n", default=50, help="Número de estimadores")
@click.option("--n-samples", "-s", default=100, help="Amostras por classe")
def compare(n_estimators: int, n_samples: int):
    """Compara AdaBoost com outros ensembles."""
    click.echo("\n[INFO] Comparação: AdaBoost vs Decision Tree vs Random Forest vs Gradient Boosting")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Amostras/classe: {n_samples}")
    
    from ml_core.from_scratch.decision_tree import DecisionTreeClassifier
    from ml_core.from_scratch.random_forest import RandomForestClassifier
    from ml_core.from_scratch.gradient_boosting import GradientBoostingClassifier
    
    click.echo(f"\n{Fore.CYAN}Gerando dados com ruído (10% labels invertidas)...{Style.RESET_ALL}")
    
    np.random.seed(42)
    X0 = np.random.randn(n_samples, 5) + np.array([-2, -2, 0, 0, 0])
    y0 = np.zeros(n_samples)
    X1 = np.random.randn(n_samples, 5) + np.array([2, 2, 0, 0, 0])
    y1 = np.ones(n_samples)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    
    # Adiciona ruído
    noise_idx = np.random.choice(len(y), size=int(0.1 * len(y)), replace=False)
    y[noise_idx] = 1 - y[noise_idx]
    
    configs = [
        ("Decision Tree (depth=3)", lambda: DecisionTreeClassifier(max_depth=3, random_state=42)),
        ("AdaBoost (50 stumps)", lambda: AdaBoostClassifier(n_estimators=50, learning_rate=1.0, random_state=42)),
        ("Random Forest (10 trees)", lambda: RandomForestClassifier(n_estimators=10, max_depth=3, random_state=42)),
        ("Gradient Boosting (20 trees)", lambda: GradientBoostingClassifier(n_estimators=20, learning_rate=0.1, max_depth=3, random_state=42)),
    ]
    
    click.echo(f"\n{Fore.CYAN}Treinando modelos...{Style.RESET_ALL}")
    click.echo(f"\n{'Algoritmo':<35} | {'Acurácia':>10} | {'Tempo':>10}")
    click.echo("-" * 65)
    
    results = []
    for name, factory in configs:
        try:
            model = factory()
            t0 = time.perf_counter()
            model.fit(X, y)
            acc = model.score(X, y)
            elapsed = (time.perf_counter() - t0) * 1000
            results.append((name, acc, elapsed))
            
            color = Fore.GREEN if acc >= 0.95 else Fore.YELLOW if acc >= 0.85 else Fore.RED
            click.echo(f"{name:<35} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms")
        except Exception as e:
            click.echo(f"{name:<35} | {Fore.RED}ERRO{Style.RESET_ALL}      | -")
            click.echo(f"  {Fore.LIGHTBLACK_EX}  → {str(e)[:60]}{Style.RESET_ALL}")
    
    if results:
        best = max(results, key=lambda x: x[1])
        fastest = min(results, key=lambda x: x[2])
        click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor acurácia: {best[0]} ({best[1]*100:.1f}%){Style.RESET_ALL}")
        click.echo(f"{Fore.CYAN}[DESTAQUE] Mais rápido: {fastest[0]} ({fastest[2]:.2f}ms){Style.RESET_ALL}")
        
        click.echo(f"\n{Fore.CYAN}[INSIGHT]{Style.RESET_ALL}")
        click.echo(f"  • AdaBoost é mais rápido que RF e GB (stumps são simples)")
        click.echo(f"  • RF e GB são mais robustos a ruído (árvores profundas)")
        click.echo(f"  • AdaBoost reduz viés, RF reduz variância")
    
    click.echo(f"\n{Fore.GREEN}[OK] Comparação concluída.{Style.RESET_ALL}\n")


@adaboost_cli.command("evolution")
@click.option("--n-estimators", "-n", default=50, help="Número de estimadores")
@click.option("--n-samples", "-s", default=50, help="Amostras por classe")
def evolution(n_estimators: int, n_samples: int):
    """Mostra evolução do erro ao longo dos estimadores."""
    click.echo("\n[INFO] Evolução do Erro: AdaBoost")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Amostras/classe: {n_samples}")
    
    click.echo(f"\n{Fore.CYAN}Gerando dados XOR-like (não-linear)...{Style.RESET_ALL}")
    
    np.random.seed(42)
    X_xor = np.vstack([
        np.random.randn(n_samples // 2, 2) + [-2, -2],
        np.random.randn(n_samples // 2, 2) + [2, 2],
        np.random.randn(n_samples // 2, 2) + [-2, 2],
        np.random.randn(n_samples // 2, 2) + [2, -2],
    ])
    y_xor = np.array([0]*(n_samples//2) + [0]*(n_samples//2) + 
                     [1]*(n_samples//2) + [1]*(n_samples//2))
    
    click.echo(f"  Features: {X_xor.shape}")
    click.echo(f"  Padrão: XOR (não-linear)")
    
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    ada = AdaBoostClassifier(n_estimators=n_estimators, learning_rate=1.0, random_state=42)
    ada.fit(X_xor, y_xor)
    elapsed = (time.perf_counter() - t0) * 1000
    
    params = ada.get_params()
    
    click.echo(f"\n{Fore.CYAN}Evolução da acurácia (staged_predict):{Style.RESET_ALL}")
    staged_scores = ada.staged_score(X_xor, y_xor)
    
    click.echo(f"\n  {'t':>3} | {'Acurácia':>10} | {'Erro Treino':>12} | {'Alpha':>8}")
    click.echo("  " + "-" * 45)
    
    for i, (score, train_err) in enumerate(zip(staged_scores, ada.training_errors_), 1):
        alpha = ada.alphas_[i-1] if i-1 < len(ada.alphas_) else 0.0
        bar = '█' * int(score * 30)
        
        # Mostra apenas alguns pontos para não poluir
        if i <= 10 or i % 10 == 0 or i == len(staged_scores):
            click.echo(f"  {i:>3} | {score*100:>8.1f}% | {train_err*100:>10.1f}% | {alpha:>8.4f}")
    
    click.echo(f"\n{Fore.CYAN}Resumo:{Style.RESET_ALL}")
    click.echo(f"  Tempo total: {elapsed:.2f}ms")
    click.echo(f"  Acurácia inicial: {staged_scores[0]*100:.1f}%")
    click.echo(f"  Acurácia final: {staged_scores[-1]*100:.1f}%")
    click.echo(f"  Ganho: +{(staged_scores[-1] - staged_scores[0])*100:.1f}%")
    click.echo(f"  Estimadores usados: {params['n_estimators_fitted']}/{params['n_estimators']}")
    
    click.echo(f"\n{Fore.CYAN}[INSIGHT]{Style.RESET_ALL}")
    click.echo(f"  • AdaBoost começa com ~50% (stump único)")
    click.echo(f"  • Acurácia melhora rapidamente nos primeiros 10-20 estimadores")
    click.echo(f"  • Estabiliza após ~30-50 estimadores (depende do dataset)")
    click.echo(f"  • Erro de treino diminui monotonicamente (boosting reduz viés)")
    
    click.echo(f"\n{Fore.GREEN}[OK] Evolução concluída.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    adaboost_cli()
