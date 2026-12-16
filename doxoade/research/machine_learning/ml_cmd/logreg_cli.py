# doxoade/research/machine_learning/ml_cmd/logreg_cli.py
"""
CLI para Orquestração, Teste e Inspeção da Regressão Logística.
Objetivo: Fornecer comandos modulares para treinar, testar e interpretar o modelo.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import numpy as np
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.logistic_regression import LogisticRegression

@click.group()
def logreg_cli():
    """CLI de Investigação e Prototipagem da Regressão Logística."""
    pass

@logreg_cli.command("test-binary")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
@click.option("--samples", "-s", default=50, help="Amostras por classe")
@click.option("--seed", default=42, help="Semente aleatória")
def test_binary(lr: float, iters: int, samples: int, seed: int):
    """
    Testa a Regressão Logística com dataset linear sintético.
    Fluxo:
    1. Gera 2 classes gaussianas separáveis
    2. Treina o modelo
    3. Avalia acurácia e loss
    """
    click.echo("\n[INFO] Testando Regressão Logística - Dataset Linear")
    click.echo("=" * 60)
    click.echo(f"  Learning rate: {lr}")
    click.echo(f"  Iterações: {iters}")
    click.echo(f"  Amostras/classe: {samples}")
    click.echo(f"  Seed: {seed}")
    
    try:
        np.random.seed(seed)
        
        # Classe 0: centrada em (-2, -2)
        X0 = np.random.randn(samples, 2) + np.array([-2, -2])
        y0 = np.zeros(samples)
        
        # Classe 1: centrada em (2, 2)
        X1 = np.random.randn(samples, 2) + np.array([2, 2])
        y1 = np.ones(samples)
        
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        
        # Treinar
        model = LogisticRegression(learning_rate=lr, n_iterations=iters, random_state=seed)
        model.fit(X_train, y_train)
        
        # Avaliar
        accuracy = model.accuracy(X_train, y_train)
        final_loss = model.loss_history[-1]
        
        click.echo(f"\n[RESULTADO] Acurácia: {accuracy*100:.1f}%")
        click.echo(f"[RESULTADO] Loss final: {final_loss:.6f}")
        click.echo(f"[RESULTADO] Coeficientes: w={model.weights}, b={model.bias:.4f}")
        
        # Mostrar evolução do loss
        click.echo(f"\n[EVOLUÇÃO] Loss ao longo do treinamento:")
        n_checkpoints = 5
        step = max(1, len(model.loss_history) // n_checkpoints)
        for i in range(0, len(model.loss_history), step):
            click.echo(f"  Iter {i:>4}: loss = {model.loss_history[i]:.6f}")
        
        if accuracy >= 0.95:
            click.echo("\n[OK] Teste passou (acurácia >= 95%)")
        else:
            click.echo(f"\n[WARN] Acurácia baixa: {accuracy*100:.1f}%")
        
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()

@logreg_cli.command("inspect")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
def inspect(lr: float, iters: int):
    """
    Inspecciona a configuração da Regressão Logística.
    Fluxo:
    1. Mostra parâmetros configuráveis
    2. Mostra características do algoritmo
    3. Mostra casos de uso
    """
    click.echo("\n[INFO] Configuração da Regressão Logística")
    click.echo("=" * 60)
    
    try:
        model = LogisticRegression(learning_rate=lr, n_iterations=iters)
        
        click.echo(f"\nParâmetros:")
        click.echo(f"  Learning rate: {model.learning_rate}")
        click.echo(f"  Max iterações: {model.n_iterations}")
        click.echo(f"  Tolerância: {model.tol}")
        click.echo(f"  Fit intercept: {model.fit_intercept}")
        
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Classificador Linear Supervisionado")
        click.echo(f"  Função: σ(z) = 1/(1+e^(-z))")
        click.echo(f"  Loss: Binary Cross-Entropy")
        click.echo(f"  Otimização: Gradiente Descendente Batch")
        click.echo(f"  Complexidade: O(n*d*i)")
        click.echo(f"    - n = amostras")
        click.echo(f"    - d = dimensões")
        click.echo(f"    - i = iterações")
        
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Simples e rápido")
        click.echo(f"  ✔ Interpretabilidade (coeficientes)")
        click.echo(f"  ✔ Probabilísticas (não só classes)")
        click.echo(f"  ✔ Funciona bem com dados linearmente separáveis")
        click.echo(f"  ✔ Convexo (mínimo global garantido)")
        
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Apenas fronteira linear")
        click.echo(f"  ✘ Sensível a features não escaladas")
        click.echo(f"  ✘ Assume independência das features")
        click.echo(f"  ✘ Não captura interações complexas")
        
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Typhon: Classificação rápida de severidade (INFO/ERRO)")
        click.echo(f"  • Ganesha: Predição de comandos prováveis")
        click.echo(f"  • Hades: Detecção de logs anômalos")
        click.echo(f"  • Zeus: Baseline para comparação com MLP")
        
        click.echo(f"\n[OK] Inspeção concluída.\n")
        
    except Exception as e:
        click.echo(f"[ER] Falha na inspeção: {e}", err=True)

@logreg_cli.command("coefficients")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
@click.option("--seed", default=42, help="Semente aleatória")
def coefficients(lr: float, iters: int, seed: int):
    """
    Mostra os coeficientes aprendidos (interpretabilidade).
    Fluxo:
    1. Treina modelo em dataset sintético
    2. Mostra coeficientes e bias
    3. Interpreta o significado
    """
    click.echo("\n[INFO] Coeficientes Aprendidos")
    click.echo("=" * 60)
    
    try:
        np.random.seed(seed)
        
        # Dataset: classe 1 se x0 + x1 > 0
        X = np.random.randn(200, 2)
        y = (X[:, 0] + X[:, 1] > 0).astype(int)
        
        # Treinar
        model = LogisticRegression(learning_rate=lr, n_iterations=iters, random_state=seed)
        model.fit(X, y)
        
        # Mostrar coeficientes
        click.echo(f"\nCoeficientes (pesos):")
        for i, w in enumerate(model.weights):
            direction = "↑" if w > 0 else "↓" if w < 0 else "→"
            click.echo(f"  w{i} = {w:+.4f} {direction}")
        
        click.echo(f"\nBias (intercepto):")
        click.echo(f"  b = {model.bias:+.4f}")
        
        click.echo(f"\nInterpretação:")
        click.echo(f"  Fronteira de decisão: w0*x0 + w1*x1 + b = 0")
        click.echo(f"  => {model.weights[0]:+.4f}*x0 + {model.weights[1]:+.4f}*x1 + {model.bias:+.4f} = 0")
        
        # Acurácia
        accuracy = model.accuracy(X, y)
        click.echo(f"\nAcurácia no treino: {accuracy*100:.1f}%")
        
        # Mostrar feature importance (magnitude dos pesos)
        click.echo(f"\nImportância das Features (|w|):")
        importances = np.abs(model.weights)
        total = importances.sum()
        for i, (w, imp) in enumerate(zip(model.weights, importances)):
            pct = (imp / total * 100) if total > 0 else 0
            bar = '█' * int(pct / 2)
            click.echo(f"  Feature {i}: {bar} {pct:.1f}%")
        
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()

@logreg_cli.command("compare-mlp")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
def compare_mlp(lr: float, iters: int):
    """
    Compara Regressão Logística com MLP no XOR (deve falhar).
    Fluxo:
    1. Treina LogReg no XOR (não linear)
    2. Mostra que não consegue resolver
    3. Explica por quê
    """
    click.echo("\n[INFO] Comparação: LogReg vs XOR (problema não-linear)")
    click.echo("=" * 60)
    
    try:
        # XOR dataset
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([0, 1, 1, 0])
        
        click.echo("\nDataset XOR:")
        for xi, yi in zip(X, y):
            click.echo(f"  {xi} -> {yi}")
        
        # Treinar LogReg
        model = LogisticRegression(learning_rate=lr, n_iterations=iters, random_state=42)
        model.fit(X, y)
        
        predictions = model.predict(X)
        accuracy = model.accuracy(X, y)
        
        click.echo(f"\n[RESULTADO] LogReg no XOR:")
        click.echo(f"  Predições: {predictions}")
        click.echo(f"  Esperado:  {y}")
        click.echo(f"  Acurácia: {accuracy*100:.1f}%")
        
        click.echo(f"\n[ANÁLISE] Por que falha?")
        click.echo(f"  • XOR não é linearmente separável")
        click.echo(f"  • LogReg só aprende fronteiras lineares (hiperplanos)")
        click.echo(f"  • MLP com camada oculta consegue (não-linear)")
        click.echo(f"  • Conclusão: LogReg é baseline, MLP é mais expressivo")
        
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    logreg_cli()
