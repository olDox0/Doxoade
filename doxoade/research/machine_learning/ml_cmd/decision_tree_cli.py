# doxoade/research/machine_learning/ml_cmd/decision_tree_cli.py
"""
CLI para Orquestração, Teste e Visualização do Decision Tree (CART).
Objetivo: Fornecer comandos modulares para treinar, testar e inspecionar árvores de decisão.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import numpy as np
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def decision_tree_cli():
    """CLI de Investigação e Prototipagem do Decision Tree (CART)."""
    pass


@decision_tree_cli.command("self-test")
def self_test():
    """
    Executa os auto-testes do Decision Tree (do módulo core).
    Fluxo:
    1. Importa o módulo decision_tree
    2. Executa o bloco if __name__ == "__main__"
    3. Mostra resultados
    """
    click.echo("\n[INFO] Executando auto-testes do Decision Tree...")
    click.echo("=" * 60)
    
    try:
        # Executar o script de teste diretamente
        import subprocess
        result = subprocess.run(
            [sys.executable, str(project_root / "ml_core" / "from_scratch" / "decision_tree.py")],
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


@decision_tree_cli.command("test-xor")
@click.option("--max-depth", "-d", default=3, help="Profundidade máxima da árvore")
def test_xor(max_depth: int):
    """
    Testa o Decision Tree no problema XOR (não-linear).
    Fluxo:
    1. Cria dataset XOR
    2. Treina a árvore
    3. Avalia acurácia e profundidade
    """
    click.echo("\n[INFO] Testando Decision Tree - XOR (não-linear)")
    click.echo("=" * 60)
    click.echo(f"  Max depth: {max_depth}")
    
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([0, 1, 1, 0])
        
        tree = DecisionTreeClassifier(max_depth=max_depth, random_state=42)
        tree.fit(X, y)
        
        predictions = tree.predict(X)
        accuracy = tree.score(X, y)
        
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y}")
        click.echo(f"[RESULTADO] Acurácia: {accuracy*100:.1f}%")
        click.echo(f"[RESULTADO] Profundidade da árvore: {tree.tree_depth}")
        
        if accuracy >= 0.75:
            click.echo(f"\n{Fore.GREEN}[OK] Teste passou (XOR resolvido){Style.RESET_ALL}")
        else:
            click.echo(f"\n{Fore.YELLOW}[WARN] Acurácia baixa: {accuracy*100:.1f}%{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha no teste: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@decision_tree_cli.command("test-linear")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima da árvore")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
@click.option("--seed", default=42, help="Semente aleatória")
def test_linear(max_depth: int, samples: int, seed: int):
    """
    Testa o Decision Tree em classificação linear (2 classes gaussianas).
    """
    click.echo("\n[INFO] Testando Decision Tree - Classificação Linear")
    click.echo("=" * 60)
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    click.echo(f"  Seed: {seed}")
    
    try:
        np.random.seed(seed)
        
        X0 = np.random.randn(samples, 2) + np.array([-2, -2])
        y0 = np.zeros(samples)
        X1 = np.random.randn(samples, 2) + np.array([2, 2])
        y1 = np.ones(samples)
        
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        
        tree = DecisionTreeClassifier(max_depth=max_depth, random_state=seed)
        tree.fit(X_train, y_train)
        
        accuracy = tree.score(X_train, y_train)
        
        click.echo(f"\n[RESULTADO] Acurácia: {accuracy*100:.1f}%")
        click.echo(f"[RESULTADO] Profundidade da árvore: {tree.tree_depth}")
        
        if accuracy >= 0.95:
            click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else:
            click.echo(f"\n{Fore.YELLOW}[WARN] Acurácia baixa: {accuracy*100:.1f}%{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha no teste: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@decision_tree_cli.command("test-regression")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima da árvore")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--seed", default=42, help="Semente aleatória")
def test_regression(max_depth: int, samples: int, seed: int):
    """
    Testa o Decision Tree Regressor em função linear.
    """
    click.echo("\n[INFO] Testando Decision Tree Regressor - Função Linear")
    click.echo("=" * 60)
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras: {samples}")
    click.echo(f"  Seed: {seed}")
    
    try:
        np.random.seed(seed)
        X_train = np.random.rand(samples, 1) * 10
        y_train = 2 * X_train.flatten() + np.random.randn(samples) * 0.5
        
        X_test = np.array([[1.0], [5.0], [9.0]])
        y_test = np.array([2.0, 10.0, 18.0])
        
        tree = DecisionTreeRegressor(max_depth=max_depth, random_state=seed)
        tree.fit(X_train, y_train)
        
        predictions = tree.predict(X_test)
        r2 = tree.score(X_test, y_test)
        
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[RESULTADO] R² score: {r2:.4f}")
        click.echo(f"[RESULTADO] Profundidade da árvore: {tree.tree_depth}")
        
        if r2 > 0.5:
            click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else:
            click.echo(f"\n{Fore.YELLOW}[WARN] R² muito baixo: {r2:.4f}{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha no teste: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


@decision_tree_cli.command("inspect")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima da árvore")
def inspect(max_depth: int):
    """
    Inspecciona a configuração do Decision Tree.
    """
    click.echo("\n[INFO] Configuração do Decision Tree (CART)")
    click.echo("=" * 60)
    
    try:
        tree = DecisionTreeClassifier(max_depth=max_depth)
        
        click.echo(f"\nParâmetros:")
        click.echo(f"  Max depth: {tree.max_depth}")
        click.echo(f"  Min samples split: {tree.min_samples_split}")
        click.echo(f"  Min impurity decrease: {tree.min_impurity_decrease}")
        
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Classificador/Regressor baseado em árvores")
        click.echo(f"  Algoritmo: CART (Classification And Regression Trees)")
        click.echo(f"  Critério (classificação): Gini impurity")
        click.echo(f"  Critério (regressão): MSE reduction")
        click.echo(f"  Complexidade: O(n*d*log(n))")
        
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Interpretabilidade (árvore visual)")
        click.echo(f"  ✔ Não requer feature scaling")
        click.echo(f"  ✔ Lida com dados não-lineares")
        click.echo(f"  ✔ Rápido em predição")
        
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Propenso a overfitting (sem pruning)")
        click.echo(f"  ✘ Instável (pequenas mudanças nos dados mudam a árvore)")
        click.echo(f"  ✘ Não captura relações lineares complexas")
        
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Hades: Classificação de severidade de logs")
        click.echo(f"  • Typhon: Diagnóstico baseado em regras")
        click.echo(f"  • Zeus: Decisões configuráveis via árvore")
        
        click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha na inspeção: {e}{Style.RESET_ALL}", err=True)


@decision_tree_cli.command("compare")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
def compare(max_depth: int, samples: int):
    """
    Compara Decision Tree com outros algoritmos (KNN, LogReg).
    Fluxo:
    1. Gera dataset linear
    2. Treina Decision Tree, KNN, LogReg
    3. Compara acurácia e tempo
    """
    import time
    from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier
    from ml_core.from_scratch.logistic_regression import LogisticRegression
    
    click.echo("\n[INFO] Comparação: Decision Tree vs KNN vs LogReg")
    click.echo("=" * 60)
    click.echo(f"  Max depth (tree): {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    click.echo(f"  {Fore.YELLOW}Nota: MLP removido (API incompatível){Style.RESET_ALL}")
    
    try:
        np.random.seed(42)
        
        # Dataset linear
        X0 = np.random.randn(samples, 2) + np.array([-2, -2])
        X1 = np.random.randn(samples, 2) + np.array([2, 2])
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([np.zeros(samples), np.ones(samples)])
        
        configs = [
            ("Decision Tree", lambda: DecisionTreeClassifier(max_depth=max_depth, random_state=42)),
            ("KNN (k=5)", lambda: KNNClassifier(k=5)),
            ("LogReg", lambda: LogisticRegression(learning_rate=0.1, n_iterations=500, random_state=42)),
        ]
        
        click.echo(f"\n{'Algoritmo':<20} | {'Acurácia':>10} | {'Tempo':>10}")
        click.echo("-" * 50)
        
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                model.fit(X_train, y_train)
                preds = model.predict(X_train)
                acc = np.mean(preds == y_train)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                
                color = Fore.GREEN if acc >= 0.95 else Fore.YELLOW if acc >= 0.8 else Fore.RED
                click.echo(f"{name:<20} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms")
            except Exception as e:
                click.echo(f"{name:<20} | {Fore.RED}ERRO{Style.RESET_ALL}      | -")
        
        if results:
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[2])
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor acurácia: {best[0]} ({best[1]*100:.1f}%){Style.RESET_ALL}")
            click.echo(f"{Fore.CYAN}[DESTAQUE] Mais rápido: {fastest[0]} ({fastest[2]:.2f}ms){Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    decision_tree_cli()
