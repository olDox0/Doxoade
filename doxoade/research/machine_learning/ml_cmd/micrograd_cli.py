# doxoade/research/machine_learning/ml_cmd/micrograd_cli.py
"""
CLI para Orquestração, Teste e Visualização do micrograd.
Objetivo: Demonstrar autodiferenciação atômica em Python puro.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import time
import random
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.micrograd.engine import Value
from ml_core.from_scratch.micrograd.nn import MLP, Neuron, Layer
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def micrograd_cli():
    """CLI de Investigação e Prototipagem do micrograd (autodiferenciação atômica)."""
    pass


@micrograd_cli.command("self-test")
def self_test():
    """
    Executa os auto-testes do micrograd (engine + nn).
    """
    click.echo("\n[INFO] Executando auto-testes do micrograd...")
    click.echo("=" * 60)

    import subprocess

    # Testar engine
    click.echo(f"\n{Fore.CYAN}[1/2] Testando engine.py{Style.RESET_ALL}")
    result_engine = subprocess.run(
        [sys.executable, str(project_root / "ml_core" / "from_scratch" / "micrograd" / "engine.py")],
        capture_output=True, text=True, cwd=str(project_root)
    )
    click.echo(result_engine.stdout)
    if result_engine.returncode != 0:
        click.echo(f"{Fore.RED}{result_engine.stderr}{Style.RESET_ALL}")

    # Testar nn
    click.echo(f"\n{Fore.CYAN}[2/2] Testando nn.py{Style.RESET_ALL}")
    result_nn = subprocess.run(
        [sys.executable, str(project_root / "ml_core" / "from_scratch" / "micrograd" / "nn.py")],
        capture_output=True, text=True, cwd=str(project_root)
    )
    click.echo(result_nn.stdout)
    if result_nn.returncode != 0:
        click.echo(f"{Fore.RED}{result_nn.stderr}{Style.RESET_ALL}")

    if result_engine.returncode == 0 and result_nn.returncode == 0:
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    else:
        click.echo(f"\n{Fore.RED}[ER] Alguns auto-testes falharam{Style.RESET_ALL}")


@micrograd_cli.command("inspect")
def inspect():
    """
    Inspecciona a arquitetura do micrograd.
    """
    click.echo("\n[INFO] Arquitetura do micrograd")
    click.echo("=" * 60)

    click.echo(f"\n{Fore.CYAN}engine.py - Motor de Autodiferenciação{Style.RESET_ALL}")
    click.echo(f"  • Value: wrapper escalar com gradient tracking")
    click.echo(f"  • Operações: +, -, *, /, **, relu, exp, log, tanh")
    click.echo(f"  • backward(): topological sort + chain rule")
    click.echo(f"  • Zero dependências externas (Python puro)")

    click.echo(f"\n{Fore.CYAN}nn.py - Redes Neurais sobre Value{Style.RESET_ALL}")
    click.echo(f"  • Module: classe base (zero_grad, parameters)")
    click.echo(f"  • Neuron: neurônio com ativação ReLU")
    click.echo(f"  • Layer: camada de neurônios")
    click.echo(f"  • MLP: rede neural feedforward completa")

    click.echo(f"\n{Fore.CYAN}Características{Style.RESET_ALL}")
    click.echo(f"  • Tipo: Autodiferenciação reversa (reverse-mode autodiff)")
    click.echo(f"  • Grafo: DAG (Directed Acyclic Graph) de operações")
    click.echo(f"  • Complexidade: O(n) para forward, O(n) para backward")
    click.echo(f"  • Inspirado em: micrograd do Andrej Karpathy")

    click.echo(f"\n{Fore.CYAN}Vantagens (vs NumPy-based){Style.RESET_ALL}")
    click.echo(f"  ✔ Didático: mostra como PyTorch/TensorFlow funcionam")
    click.echo(f"  ✔ Zero dependências: apenas Python standard library")
    click.echo(f"  ✔ Grafo explícito: fácil de visualizar e debugar")
    click.echo(f"  ✔ Base teórica: chain rule aplicada atomicamente")

    click.echo(f"\n{Fore.CYAN}Desvantagens{Style.RESET_ALL}")
    click.echo(f"  ✘ Lento: Python puro (sem vetorização NumPy)")
    click.echo(f"  ✘ Escalar: apenas um valor por Value (sem batches)")
    click.echo(f"  ✘ Limitado: poucas operações (sem conv, pool, etc)")

    click.echo(f"\n{Fore.CYAN}Casos de Uso no Doxoade{Style.RESET_ALL}")
    click.echo(f"  • Didático: ensinar backpropagation")
    click.echo(f"  • Prototipagem: testar ideias rapidamente")
    click.echo(f"  • Base: referência para implementações maiores")

    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")


@micrograd_cli.command("trace")
@click.option("--expression", "-e", default="complex", type=click.Choice(['simple', 'complex', 'relu', 'tanh']))
def trace(expression: str):
    """
    Visualiza o grafo computacional de uma expressão.
    """
    click.echo("\n[INFO] Traço do Grafo Computacional")
    click.echo("=" * 60)

    # CORREÇÃO: Criar variáveis de forma consistente e usar dicionário de mapeamento
    result_node = None

    if expression == 'simple':
        a = Value(2.0, label='a')
        b = Value(3.0, label='b')
        c = a + b; c.label = 'c'
        d = c * a; d.label = 'd'
        click.echo(f"\nExpressão: d = (a + b) * a  onde a=2, b=3")
        click.echo(f"Resultado: d = {d.data:.4f}")
        result_node = d

    elif expression == 'complex':
        x1 = Value(2.0, label='x1')
        w1 = Value(-3.0, label='w1')
        x2 = Value(0.0, label='x2')
        w2 = Value(1.0, label='w2')
        b = Value(6.8813735870195432, label='b')
        x1w1 = x1 * w1; x1w1.label = 'x1*w1'
        x2w2 = x2 * w2; x2w2.label = 'x2*w2'
        x1w1x2w2 = x1w1 + x2w2; x1w1x2w2.label = 'x1*w1 + x2*w2'
        n = x1w1x2w2 + b; n.label = 'n'
        o = n.tanh(); o.label = 'o'
        click.echo(f"\nExpressão: o = tanh(x1*w1 + x2*w2 + b)")
        click.echo(f"  x1=2, w1=-3, x2=0, w2=1, b=6.88")
        click.echo(f"Resultado: o = {o.data:.4f}")
        result_node = o

    elif expression == 'relu':
        x = Value(-1.5, label='x')
        y = x.relu(); y.label = 'y'
        click.echo(f"\nExpressão: y = ReLU(x)  onde x=-1.5")
        click.echo(f"Resultado: y = {y.data:.4f}")
        result_node = y

    elif expression == 'tanh':
        x = Value(0.5, label='x')
        y = x.tanh(); y.label = 'y'
        click.echo(f"\nExpressão: y = tanh(x)  onde x=0.5")
        click.echo(f"Resultado: y = {y.data:.4f}")
        result_node = y

    # Visualizar grafo
    click.echo(f"\n{Fore.CYAN}Grafo Computacional (top-down):{Style.RESET_ALL}")
    _print_graph(result_node, indent=0)

    # Backward pass
    click.echo(f"\n{Fore.CYAN}Backward Pass (gradientes):{Style.RESET_ALL}")
    result_node.backward()

    if expression == 'simple':
        click.echo(f"  d.grad = {d.grad:.4f}")
        click.echo(f"  c.grad = {c.grad:.4f}")
        click.echo(f"  a.grad = {a.grad:.4f}")
        click.echo(f"  b.grad = {b.grad:.4f}")
    elif expression == 'complex':
        click.echo(f"  o.grad = {o.grad:.4f}")
        click.echo(f"  n.grad = {n.grad:.4f}")
        click.echo(f"  x1.grad = {x1.grad:.4f}")
        click.echo(f"  w1.grad = {w1.grad:.4f}")
        click.echo(f"  x2.grad = {x2.grad:.4f}")
        click.echo(f"  w2.grad = {w2.grad:.4f}")
        click.echo(f"  b.grad = {b.grad:.4f}")
    elif expression == 'relu':
        click.echo(f"  y.grad = {y.grad:.4f}")
        click.echo(f"  x.grad = {x.grad:.4f}")
    elif expression == 'tanh':
        click.echo(f"  y.grad = {y.grad:.4f}")
        click.echo(f"  x.grad = {x.grad:.4f}")


def _print_graph(v: Value, indent: int = 0, visited: set = None):
    """Imprime o grafo computacional recursivamente."""
    if visited is None:
        visited = set()

    if id(v) in visited:
        return
    visited.add(id(v))

    prefix = "  " * indent
    label = v.label if v.label else f"v{len(visited)}"
    click.echo(f"{prefix}{Fore.YELLOW}{label}{Style.RESET_ALL} = {v.data:+.4f} (grad={v.grad:+.4f}) [{v._op}]")

    for child in v._prev:
        _print_graph(child, indent + 1, visited)


@micrograd_cli.command("train-xor")
@click.option("--hidden", "-h", default=8, help="Neurônios na camada oculta")
@click.option("--iterations", "-i", default=2000, help="Número de iterações")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--attempts", "-a", default=5, help="Tentativas (seeds diferentes)")
def train_xor(hidden: int, iterations: int, lr: float, attempts: int):
    """
    Treina um MLP no problema XOR.
    """
    click.echo("\n[INFO] Treinando MLP no XOR")
    click.echo("=" * 60)
    click.echo(f"  Arquitetura: 2 → {hidden} → 1")
    click.echo(f"  Iterações: {iterations}")
    click.echo(f"  Learning rate: {lr}")
    click.echo(f"  Tentativas: {attempts}")

    # Dataset XOR
    xs = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
    ys = [0.0, 1.0, 1.0, 0.0]

    click.echo(f"\n{Fore.CYAN}Dataset XOR:{Style.RESET_ALL}")
    for x, y in zip(xs, ys):
        click.echo(f"  {x} → {y}")

    converged = False
    best_loss = float('inf')
    best_mlp = None

    for attempt in range(attempts):
        t0 = time.perf_counter()
        mlp = MLP(2, [hidden, 1])

        loss_history = []
        for iteration in range(iterations):
            ypred = [mlp(x) for x in xs]
            loss = sum((yout - ygt) ** 2 for yout, ygt in zip(ypred, ys))
            loss_history.append(loss.data)

            mlp.zero_grad()
            loss.backward()

            for p in mlp.parameters():
                p.data -= lr * p.grad

        elapsed = (time.perf_counter() - t0) * 1000

        # Verificar convergência
        predictions = [mlp(x).data for x in xs]
        pred_classes = [1.0 if p > 0.5 else 0.0 for p in predictions]
        accuracy = sum(1 for pc, yt in zip(pred_classes, ys) if abs(pc - yt) < 0.5) / len(ys)

        if loss.data < best_loss:
            best_loss = loss.data
            best_mlp = mlp
            best_predictions = predictions
            best_accuracy = accuracy

        status = f"{Fore.GREEN}✓{Style.RESET_ALL}" if accuracy >= 0.75 else f"{Fore.RED}✗{Style.RESET_ALL}"
        click.echo(f"\n  Tentativa {attempt + 1}: loss={loss.data:.6f}, acc={accuracy*100:.0f}%, tempo={elapsed:.0f}ms {status}")

        if accuracy >= 1.0:
            converged = True
            break

    # Resultados finais
    click.echo(f"\n{Fore.CYAN}Melhor resultado:{Style.RESET_ALL}")
    click.echo(f"  Loss final: {best_loss:.6f}")
    click.echo(f"  Acurácia: {best_accuracy*100:.0f}%")

    click.echo(f"\n{Fore.CYAN}Predições finais:{Style.RESET_ALL}")
    for x, ygt, pred in zip(xs, ys, best_predictions):
        pred_class = 1.0 if pred > 0.5 else 0.0
        correct = f"{Fore.GREEN}✓{Style.RESET_ALL}" if abs(pred_class - ygt) < 0.5 else f"{Fore.RED}✗{Style.RESET_ALL}"
        click.echo(f"  {x} → {pred:+.4f} (esperado {ygt}) {correct}")

    if converged:
        click.echo(f"\n{Fore.GREEN}[OK] XOR resolvido perfeitamente{Style.RESET_ALL}")
    elif best_accuracy >= 0.75:
        click.echo(f"\n{Fore.YELLOW}[OK] XOR parcialmente resolvido{Style.RESET_ALL}")
    else:
        click.echo(f"\n{Fore.RED}[ER] XOR não convergiu{Style.RESET_ALL}")


@micrograd_cli.command("compare-mlp")
def compare_mlp():
    """
    Compara micrograd MLP com SimpleMLP (NumPy-based).
    """
    click.echo("\n[INFO] Comparação: micrograd vs SimpleMLP")
    click.echo("=" * 60)

    # Dataset XOR
    xs = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
    ys = [0.0, 1.0, 1.0, 0.0]

    click.echo(f"\n{Fore.CYAN}1. micrograd (Python puro){Style.RESET_ALL}")
    t0 = time.perf_counter()
    mlp_micro = MLP(2, [8, 1])
    for _ in range(1000):
        ypred = [mlp_micro(x) for x in xs]
        loss = sum((yout - ygt) ** 2 for yout, ygt in zip(ypred, ys))
        mlp_micro.zero_grad()
        loss.backward()
        for p in mlp_micro.parameters():
            p.data -= 0.1 * p.grad
    t_micro = (time.perf_counter() - t0) * 1000
    click.echo(f"  Tempo: {t_micro:.0f}ms")
    click.echo(f"  Loss final: {loss.data:.6f}")
    click.echo(f"  Implementação: Python puro, sem NumPy")
    click.echo(f"  Grafo: explícito (Value._prev)")

    click.echo(f"\n{Fore.CYAN}2. SimpleMLP (NumPy-based){Style.RESET_ALL}")
    try:
        from ml_core.from_scratch.multilayer_perceptron import SimpleMLP
        import numpy as np

        X_np = np.array(xs)
        y_np = np.array(ys).reshape(-1, 1)

        t0 = time.perf_counter()
        mlp_numpy = SimpleMLP(input_size=2, hidden_size=8, output_size=1, learning_rate=0.1)
        mlp_numpy.train(X_np, y_np, epochs=1000, verbose=False)
        t_numpy = (time.perf_counter() - t0) * 1000

        y_pred_np = mlp_numpy.predict(X_np)
        loss_np = np.mean((y_pred_np.flatten() - y_np.flatten()) ** 2)

        click.echo(f"  Tempo: {t_numpy:.0f}ms")
        click.echo(f"  Loss final: {loss_np:.6f}")
        click.echo(f"  Implementação: NumPy vetorizado")
        click.echo(f"  Grafo: implícito (matrizes)")

        speedup = t_micro / t_numpy if t_numpy > 0 else 0
        click.echo(f"\n{Fore.CYAN}Comparação:{Style.RESET_ALL}")
        click.echo(f"  Speedup NumPy: {Fore.GREEN}{speedup:.1f}x{Style.RESET_ALL} mais rápido")
        click.echo(f"  Diferença: micrograd é didático, NumPy é performático")

    except Exception as e:
        click.echo(f"  {Fore.RED}ERRO: {e}{Style.RESET_ALL}")


if __name__ == "__main__":
    micrograd_cli()
