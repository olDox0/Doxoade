# doxoade/research/machine_learning/ml_cmd/simple_mlp_cli.py
"""
CLI para Orquestração, Teste e Predição do SimpleMLP.
Objetivo: Fornecer comandos modulares para treinar, testar e usar o MLP.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import numpy as np
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_core.from_scratch.multilayer_perceptron import SimpleMLP

@click.group()
def simple_mlp_cli():
    """CLI de Investigação e Prototipagem do SimpleMLP."""
    pass

@simple_mlp_cli.command("test-xor")
@click.option("--epochs", "-e", default=2000, help="Número de épocas de treinamento")
@click.option("--lr", default=0.1, help="Learning rate")
def test_xor(epochs: int, lr: float):
    """
    Testa o SimpleMLP no problema XOR.
    Fluxo:
    1. Cria dataset XOR
    2. Treina o modelo
    3. Avalia acurácia
    """
    click.echo("\n[INFO] Testando SimpleMLP no problema XOR")
    click.echo("=" * 60)
    
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([[0], [1], [1], [0]])
        
        mlp = SimpleMLP(input_size=2, hidden_size=8, output_size=1, learning_rate=lr)
        mlp.train(X, y, epochs=epochs, verbose=True)
        
        predictions = mlp.predict(X)
        accuracy = np.mean(predictions == y)
        
        click.echo(f"\n[RESULTADO] Predições: {predictions.flatten()}")
        click.echo(f"[RESULTADO] Esperado:   {y.flatten()}")
        click.echo(f"[OK] Acurácia: {accuracy*100:.1f}%")
        
        if accuracy >= 0.75:
            click.echo("[OK] Teste passou (XOR resolvido)")
        else:
            click.echo(f"[WARN] Acurácia baixa: {accuracy*100:.1f}%")
        
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()

@simple_mlp_cli.command("train")
@click.option("--hidden", "-h", default=8, help="Neurônios na camada oculta")
@click.option("--epochs", "-e", default=2000, help="Número de épocas")
@click.option("--lr", default=0.1, help="Learning rate")
def train(hidden: int, epochs: int, lr: float):
    """
    Treina o SimpleMLP com dataset customizado.
    Fluxo:
    1. Gera dataset de exemplo (ou carrega de arquivo)
    2. Treina o modelo
    3. Salva pesos (futuro)
    """
    click.echo("\n[INFO] Treinando SimpleMLP")
    click.echo("=" * 60)
    click.echo(f"  Hidden units: {hidden}")
    click.echo(f"  Epochs: {epochs}")
    click.echo(f"  Learning rate: {lr}")
    
    try:
        # Dataset de exemplo: AND gate
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([[0], [0], [0], [1]])
        
        mlp = SimpleMLP(input_size=2, hidden_size=hidden, output_size=1, learning_rate=lr)
        mlp.train(X, y, epochs=epochs, verbose=True)
        
        predictions = mlp.predict(X)
        accuracy = np.mean(predictions == y)
        
        click.echo(f"\n[RESULTADO] Predições: {predictions.flatten()}")
        click.echo(f"[RESULTADO] Esperado:   {y.flatten()}")
        click.echo(f"[OK] Acurácia: {accuracy*100:.1f}%")
        
    except Exception as e:
        click.echo(f"[ER] Falha no treinamento: {e}", err=True)
        import traceback
        traceback.print_exc()

@simple_mlp_cli.command("inspect")
@click.option("--hidden", "-h", default=8, help="Neurônios na camada oculta")
def inspect(hidden: int):
    """
    Inspecciona a arquitetura do SimpleMLP.
    Fluxo:
    1. Instancia modelo
    2. Mostra contagem de parâmetros
    3. Mostra shapes das camadas
    """
    click.echo("\n[INFO] Arquitetura do SimpleMLP")
    click.echo("=" * 60)
    
    try:
        mlp = SimpleMLP(input_size=2, hidden_size=hidden, output_size=1)
        
        # Contar parâmetros
        w1_params = mlp.W1.size
        b1_params = mlp.b1.size
        w2_params = mlp.W2.size
        b2_params = mlp.b2.size
        total_params = w1_params + b1_params + w2_params + b2_params
        
        click.echo(f"\nCamada 1 (Input -> Hidden):")
        click.echo(f"  W1 shape: {mlp.W1.shape} ({w1_params} params)")
        click.echo(f"  b1 shape: {mlp.b1.shape} ({b1_params} params)")
        
        click.echo(f"\nCamada 2 (Hidden -> Output):")
        click.echo(f"  W2 shape: {mlp.W2.shape} ({w2_params} params)")
        click.echo(f"  b2 shape: {mlp.b2.shape} ({b2_params} params)")
        
        click.echo(f"\n{'=' * 60}")
        click.echo(f"[TOTAL] Parâmetros: {total_params}")
        click.echo(f"[OK] Inspeção concluída.\n")
        
    except Exception as e:
        click.echo(f"[ER] Falha na inspeção: {e}", err=True)

if __name__ == "__main__":
    simple_mlp_cli()
