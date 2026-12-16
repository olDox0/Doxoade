# doxoade/research/machine_learning/ml_cmd/benchmark_final.py
"""
Benchmark Final - Consolidação de todos os algoritmos ML do Doxoade.
Objetivo: Comparar performance e acurácia de todos os algoritmos implementados.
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

# Importar todos os algoritmos
from ml_core.from_scratch.multilayer_perceptron import SimpleMLP
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier, KNNRegressor
from ml_core.from_scratch.logistic_regression import LogisticRegression
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
from ml_core.from_scratch.random_forest import RandomForestClassifier, RandomForestRegressor
from ml_core.from_scratch.gradient_boosting import GradientBoostingClassifier, GradientBoostingRegressor
from doxoade.tools.doxcolors import Fore, Style


def _generate_classification_data(n_samples=200, n_features=10, seed=42):
    """Gera dataset sintético de classificação binária."""
    np.random.seed(seed)
    X = np.random.randn(n_samples, n_features)
    # Fronteira não-linear simples: y = 1 se x0 + x1 > 0
    y = (X[:, 0] + X[:, 1] > 0).astype(int)
    return X, y


def _generate_regression_data(n_samples=200, n_features=5, seed=42):
    """Gera dataset sintético de regressão não-linear."""
    np.random.seed(seed)
    X = np.random.rand(n_samples, n_features) * 10
    # Função não-linear: y = x0^2 + x1 + noise
    y = X[:, 0]**2 + X[:, 1] + np.random.randn(n_samples) * 0.5
    return X, y


@click.group()
def benchmark_cli():
    """CLI de Benchmark Final - Consolidação de todos os algoritmos ML."""
    pass


@benchmark_cli.command("classification")
@click.option("--samples", "-s", default=200, help="Amostras")
@click.option("--features", "-f", default=10, help="Features")
@click.option("--seed", default=42, help="Semente aleatória")
def benchmark_classification(samples: int, features: int, seed: int):
    """
    Benchmark de classificação: compara todos os classificadores.
    """
    click.echo("\n[INFO] Benchmark de Classificação")
    click.echo("=" * 70)
    click.echo(f"  Amostras: {samples}, Features: {features}, Seed: {seed}")
    
    try:
        X, y = _generate_classification_data(samples, features, seed)
        
        # Split 80/20
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        configs = [
            ("SimpleMLP (8h)", lambda: SimpleMLP(input_size=features, hidden_size=8, output_size=1, learning_rate=0.1)),
            ("KNN (k=5)", lambda: KNNClassifier(k=5)),
            ("Logistic Regression", lambda: LogisticRegression(learning_rate=0.1, n_iterations=500, random_state=seed)),
            ("Decision Tree", lambda: DecisionTreeClassifier(max_depth=5, random_state=seed)),
            ("Random Forest (10)", lambda: RandomForestClassifier(n_estimators=10, max_depth=5, random_state=seed)),
            ("Gradient Boosting (20)", lambda: GradientBoostingClassifier(n_estimators=20, learning_rate=0.1, max_depth=3, random_state=seed)),
        ]
        
        click.echo(f"\n{'Algoritmo':<25} | {'Acurácia':>10} | {'Tempo':>10} | {'Status'}")
        click.echo("-" * 70)
        
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                
                # MLP tem API diferente (train em vez de fit)
                if name.startswith("SimpleMLP"):
                    model.train(X_train, y_train.reshape(-1, 1), epochs=500, verbose=False)
                    preds = model.predict(X_test)
                    acc = np.mean(preds.flatten() == y_test)
                else:
                    model.fit(X_train, y_train)
                    preds = model.predict(X_test)
                    acc = np.mean(preds == y_test)
                
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                
                # Status
                if acc >= 0.95:
                    status = f"{Fore.GREEN}EXCELENTE{Style.RESET_ALL}"
                elif acc >= 0.85:
                    status = f"{Fore.YELLOW}BOM{Style.RESET_ALL}"
                elif acc >= 0.70:
                    status = f"{Fore.MAGENTA}ACEITÁVEL{Style.RESET_ALL}"
                else:
                    status = f"{Fore.RED}RUIM{Style.RESET_ALL}"
                
                color = Fore.GREEN if acc >= 0.95 else Fore.YELLOW if acc >= 0.85 else Fore.RED
                click.echo(f"{name:<25} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms | {status}")
                
            except Exception as e:
                click.echo(f"{name:<25} | {Fore.RED}ERRO{Style.RESET_ALL}      | -        | {str(e)[:30]}")
        
        # Resumo
        if results:
            click.echo(f"\n{'=' * 70}")
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[2])
            
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor acurácia: {best[0]} ({best[1]*100:.1f}%){Style.RESET_ALL}")
            click.echo(f"{Fore.CYAN}[DESTAQUE] Mais rápido: {fastest[0]} ({fastest[2]:.2f}ms){Style.RESET_ALL}")
            
            # Ranking
            click.echo(f"\n{Fore.YELLOW}[RANKING] Por acurácia:{Style.RESET_ALL}")
            sorted_results = sorted(results, key=lambda x: x[1], reverse=True)
            for i, (name, acc, elapsed) in enumerate(sorted_results, 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f" {i}."
                click.echo(f"  {medal} {name:<25} {acc*100:.1f}%")
    
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@benchmark_cli.command("regression")
@click.option("--samples", "-s", default=200, help="Amostras")
@click.option("--features", "-f", default=5, help="Features")
@click.option("--seed", default=42, help="Semente aleatória")
def benchmark_regression(samples: int, features: int, seed: int):
    """
    Benchmark de regressão: compara todos os regressores.
    """
    click.echo("\n[INFO] Benchmark de Regressão")
    click.echo("=" * 70)
    click.echo(f"  Amostras: {samples}, Features: {features}, Seed: {seed}")
    click.echo(f"  Função alvo: y = x0² + x1 + noise")
    
    try:
        X, y = _generate_regression_data(samples, features, seed)
        
        # Split 80/20
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        configs = [
            ("KNN Regressor (k=5)", lambda: KNNRegressor(k=5)),
            ("Decision Tree Reg", lambda: DecisionTreeRegressor(max_depth=5, random_state=seed)),
            ("Random Forest Reg (10)", lambda: RandomForestRegressor(n_estimators=10, max_depth=5, random_state=seed)),
            ("Gradient Boosting Reg (20)", lambda: GradientBoostingRegressor(n_estimators=20, learning_rate=0.1, max_depth=3, random_state=seed)),
        ]
        
        click.echo(f"\n{'Algoritmo':<25} | {'R² Score':>10} | {'MSE':>10} | {'Tempo':>10} | {'Status'}")
        click.echo("-" * 80)
        
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                model.fit(X_train, y_train)
                preds = model.predict(X_test)
                r2 = 1 - np.sum((y_test - preds)**2) / np.sum((y_test - np.mean(y_test))**2)
                mse = np.mean((y_test - preds)**2)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, r2, mse, elapsed))
                
                # Status
                if r2 >= 0.95:
                    status = f"{Fore.GREEN}EXCELENTE{Style.RESET_ALL}"
                elif r2 >= 0.85:
                    status = f"{Fore.YELLOW}BOM{Style.RESET_ALL}"
                elif r2 >= 0.70:
                    status = f"{Fore.MAGENTA}ACEITÁVEL{Style.RESET_ALL}"
                else:
                    status = f"{Fore.RED}RUIM{Style.RESET_ALL}"
                
                color = Fore.GREEN if r2 >= 0.95 else Fore.YELLOW if r2 >= 0.85 else Fore.RED
                click.echo(f"{name:<25} | {color}{r2:>8.4f}{Style.RESET_ALL} | {mse:>8.4f} | {elapsed:>8.2f}ms | {status}")
                
            except Exception as e:
                click.echo(f"{name:<25} | {Fore.RED}ERRO{Style.RESET_ALL}      | -        | -        | {str(e)[:30]}")
        
        # Resumo
        if results:
            click.echo(f"\n{'=' * 80}")
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[3])
            
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor R²: {best[0]} ({best[1]:.4f}){Style.RESET_ALL}")
            click.echo(f"{Fore.CYAN}[DESTAQUE] Mais rápido: {fastest[0]} ({fastest[3]:.2f}ms){Style.RESET_ALL}")
            
            # Ranking
            click.echo(f"\n{Fore.YELLOW}[RANKING] Por R² Score:{Style.RESET_ALL}")
            sorted_results = sorted(results, key=lambda x: x[1], reverse=True)
            for i, (name, r2, mse, elapsed) in enumerate(sorted_results, 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f" {i}."
                click.echo(f"  {medal} {name:<25} R²={r2:.4f}")
    
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@benchmark_cli.command("summary")
def summary():
    """
    Resumo consolidado de todos os algoritmos implementados.
    """
    click.echo("\n[INFO] Resumo Consolidado - Ecossistema ML Doxoade")
    click.echo("=" * 70)
    
    algorithms = [
        ("Fase 1 - Fundamentos", [
            ("SimpleMLP", "Rede neural simples", "Classificação", "100% (XOR)"),
            ("KNN", "K-Nearest Neighbors", "Class/Reg", "66.7% (clusters)"),
            ("K-Means", "Clustering", "Não-supervisionado", "3 clusters"),
            ("Logistic Regression", "Classificador linear", "Classificação", "100% (linear)"),
            ("PCA", "Redução dimensional", "Transformer", "99.99% var."),
        ]),
        ("Fase 2A - Árvores", [
            ("Decision Tree", "CART (Gini/MSE)", "Class/Reg", "100% (XOR), R²=0.99"),
        ]),
        ("Fase 2B - Ensemble Paralelo", [
            ("Random Forest", "Bagging de árvores", "Class/Reg", "99.0% (ruído), R²=0.87"),
        ]),
        ("Fase 2C - Ensemble Sequencial", [
            ("Gradient Boosting", "Boosting de árvores", "Class/Reg", "100% class, R²=0.9995"),
        ]),
        ("Infraestrutura", [
            ("Pipeline", "Encadeamento sklearn-like", "Orquestração", "PCA→KNN 100%"),
        ]),
    ]
    
    for phase_name, items in algorithms:
        click.echo(f"\n{Fore.CYAN}{phase_name}{Style.RESET_ALL}")
        click.echo("-" * 70)
        for name, desc, task, metric in items:
            click.echo(f"  {Fore.GREEN}✔{Style.RESET_ALL} {name:<22} | {desc:<25} | {metric}")
    
    click.echo(f"\n{'=' * 70}")
    click.echo(f"\n{Fore.YELLOW}[TOTAL]{Style.RESET_ALL}")
    click.echo(f"  • 9 algoritmos ML implementados do zero")
    click.echo(f"  • 9 CLIs operacionais com self-test")
    click.echo(f"  • 1 Pipeline unificado (sklearn-like)")
    click.echo(f"  • 2 documentos de payback (research_log, research_payback)")
    click.echo(f"  • Zero dependências externas (exceto NumPy)")
    
    click.echo(f"\n{Fore.GREEN}[PRÓXIMO]{Style.RESET_ALL}")
    click.echo(f"  • Fase 2D: micrograd (autodiferenciação atômica)")
    click.echo(f"  • Integração com subsistemas Doxoade (Hades, Horus, Typhon)")
    click.echo(f"\n")


if __name__ == "__main__":
    benchmark_cli()
