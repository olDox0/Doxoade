# doxoade/research/machine_learning/ml_cmd/random_forest_cli.py
"""
CLI para Orquestração, Teste e Comparação do Random Forest.
Objetivo: Demonstrar o benefício do ensemble vs árvore única.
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

from ml_core.from_scratch.random_forest import RandomForestClassifier, RandomForestRegressor
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def random_forest_cli():
    """CLI de Investigação e Prototipagem do Random Forest."""
    pass


@random_forest_cli.command("self-test")
def self_test():
    """
    Executa os auto-testes do Random Forest (do módulo core).
    """
    click.echo("\n[INFO] Executando auto-testes do Random Forest...")
    click.echo("=" * 60)
    
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, str(project_root / "ml_core" / "from_scratch" / "random_forest.py")],
            capture_output=True,
            text=True,
            cwd=str(project_root)
        )
        
        click.echo(result.stdout)
        if result.stderr:
            click.echo(f"{Fore.RED}{result.stderr}{Style.RESET_ALL}")
        
        if result.returncode == 0:
            click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
        else:
            click.echo(f"\n{Fore.RED}[ER] Auto-testes falharam (exit code: {result.returncode}){Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha ao executar auto-testes: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()


@random_forest_cli.command("test-classification")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
@click.option("--seed", default=42, help="Semente aleatória")
def test_classification(n_estimators: int, max_depth: int, samples: int, seed: int):
    """
    Testa o Random Forest Classifier em dataset com ruído.
    Fluxo:
    1. Gera 2 classes gaussianas com ruído
    2. Compara Árvore Única vs Random Forest
    3. Mostra benefício do ensemble
    """
    click.echo("\n[INFO] Testando Random Forest Classifier")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    
    try:
        np.random.seed(seed)
        
        # Dataset com ruído (beneficia o ensemble)
        X0 = np.random.randn(samples, 5) + np.array([-2, -2, 0, 0, 0])
        y0 = np.zeros(samples)
        X1 = np.random.randn(samples, 5) + np.array([2, 2, 0, 0, 0])
        y1 = np.ones(samples)
        
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        
        # Adicionar ruído extra (outliers)
        noise_idx = np.random.choice(len(X_train), size=10, replace=False)
        y_train[noise_idx] = 1 - y_train[noise_idx]  # Inverte labels
        
        # Árvore única
        tree = DecisionTreeClassifier(max_depth=max_depth, random_state=seed)
        t0 = time.perf_counter()
        tree.fit(X_train, y_train)
        tree_acc = tree.score(X_train, y_train)
        tree_time = (time.perf_counter() - t0) * 1000
        
        # Random Forest
        rf = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=seed)
        t0 = time.perf_counter()
        rf.fit(X_train, y_train)
        rf_acc = rf.score(X_train, y_train)
        rf_time = (time.perf_counter() - t0) * 1000
        
        click.echo(f"\n[RESULTADO] Árvore Única:")
        click.echo(f"  Acurácia: {tree_acc*100:.1f}%")
        click.echo(f"  Tempo: {tree_time:.2f}ms")
        
        click.echo(f"\n[RESULTADO] Random Forest ({n_estimators} árvores):")
        click.echo(f"  Acurácia: {rf_acc*100:.1f}%")
        click.echo(f"  Tempo: {rf_time:.2f}ms")
        
        if rf_acc >= 0.90:
            click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else:
            click.echo(f"\n{Fore.YELLOW}[WARN] Acurácia baixa: {rf_acc*100:.1f}%{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@random_forest_cli.command("test-regression")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--seed", default=42, help="Semente aleatória")
def test_regression(n_estimators: int, max_depth: int, samples: int, seed: int):
    """
    Testa o Random Forest Regressor em função não-linear.
    """
    click.echo("\n[INFO] Testando Random Forest Regressor - Função Não-Linear")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras: {samples}")
    
    try:
        np.random.seed(seed)
        X_train = np.random.rand(samples, 2) * 10
        # Função não-linear: y = x0^2 + x1
        y_train = X_train[:, 0]**2 + X_train[:, 1] + np.random.randn(samples) * 0.5
        
        X_test = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
        y_test = np.array([2.0, 6.0, 12.0])
        
        rf = RandomForestRegressor(n_estimators=n_estimators, max_depth=max_depth, random_state=seed)
        rf.fit(X_train, y_train)
        
        predictions = rf.predict(X_test)
        r2 = rf.score(X_test, y_test)
        
        click.echo(f"\n[RESULTADO] Predições: {np.round(predictions, 2)}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[RESULTADO] R² score: {r2:.4f}")
        
        if r2 > 0.5:
            click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else:
            click.echo(f"\n{Fore.YELLOW}[WARN] R² muito baixo: {r2:.4f}{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@random_forest_cli.command("compare")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
def compare(n_estimators: int, max_depth: int, samples: int):
    """
    Comporta Árvore Única vs Random Forest em dataset ruidoso.
    Demonstra o benefício do ensemble.
    """
    click.echo("\n[INFO] Comparação: Árvore Única vs Random Forest")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    
    try:
        np.random.seed(42)
        
        # Dataset com ruído
        X0 = np.random.randn(samples, 5) + np.array([-2, -2, 0, 0, 0])
        y0 = np.zeros(samples)
        X1 = np.random.randn(samples, 5) + np.array([2, 2, 0, 0, 0])
        y1 = np.ones(samples)
        
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        
        # Adicionar ruído (outliers)
        noise_idx = np.random.choice(len(X_train), size=15, replace=False)
        y_train[noise_idx] = 1 - y_train[noise_idx]
        
        configs = [
            ("Árvore Única", lambda: DecisionTreeClassifier(max_depth=max_depth, random_state=42)),
            ("RF (5 árvores)", lambda: RandomForestClassifier(n_estimators=5, max_depth=max_depth, random_state=42)),
            ("RF (10 árvores)", lambda: RandomForestClassifier(n_estimators=10, max_depth=max_depth, random_state=42)),
            ("RF (20 árvores)", lambda: RandomForestClassifier(n_estimators=20, max_depth=max_depth, random_state=42)),
        ]
        
        click.echo(f"\n{'Configuração':<20} | {'Acurácia':>10} | {'Tempo':>10}")
        click.echo("-" * 50)
        
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                model.fit(X_train, y_train)
                acc = model.score(X_train, y_train)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                
                color = Fore.GREEN if acc >= 0.95 else Fore.YELLOW if acc >= 0.85 else Fore.RED
                click.echo(f"{name:<20} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms")
            except Exception as e:
                click.echo(f"{name:<20} | {Fore.RED}ERRO{Style.RESET_ALL}      | -")
        
        if results:
            best = max(results, key=lambda x: x[1])
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor acurácia: {best[0]} ({best[1]*100:.1f}%){Style.RESET_ALL}")
            click.echo(f"\n{Fore.CYAN}[INSIGHT] Random Forest reduz overfitting via ensemble{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@random_forest_cli.command("inspect")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
def inspect(n_estimators: int):
    """
    Inspecciona a configuração do Random Forest.
    """
    click.echo("\n[INFO] Configuração do Random Forest")
    click.echo("=" * 60)
    
    try:
        rf = RandomForestClassifier(n_estimators=n_estimators)
        
        click.echo(f"\nParâmetros:")
        click.echo(f"  n_estimators: {rf.n_estimators}")
        click.echo(f"  max_depth: {rf.max_depth}")
        click.echo(f"  min_samples_split: {rf.min_samples_split}")
        click.echo(f"  max_features: {rf.max_features}")
        
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Ensemble de árvores de decisão")
        click.echo(f"  Algoritmo: Random Forest (Breiman, 2001)")
        click.echo(f"  Técnica: Bootstrap Aggregating (Bagging)")
        click.echo(f"  Votação: Majoritária (classificação) / Média (regressão)")
        click.echo(f"  Complexidade: O(n_estimators * n*d*log(n))")
        
        click.echo(f"\nVantagens (vs Árvore Única):")
        click.echo(f"  ✔ Reduz drasticamente overfitting")
        click.echo(f"  ✔ Mais robusto a ruído e outliers")
        click.echo(f"  ✔ Melhor generalização")
        click.echo(f"  ✔ Pode paralelizar treino das árvores")
        
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Mais lento que árvore única")
        click.echo(f"  ✘ Menos interpretável (múltiplas árvores)")
        click.echo(f"  ✘ Maior uso de memória")
        
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Hades: Classificação robusta de logs")
        click.echo(f"  • Horus: Detecção de padrões anômalos")
        click.echo(f"  • Typhon: Diagnóstico com alta confiança")
        
        click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)


if __name__ == "__main__":
    random_forest_cli()
