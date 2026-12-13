# doxoade/research/machine_leaning/ml_cmd/mlp_cli.py
"""
Interface CLI para Orquestração, Inspeção e Diagnóstico do MLP.
Objetivo: Fornecer comandos modulares para treinar, inspecionar e testar o MLP.
Separação de Concerns: Apenas orquestração e I/O. Lógica matemática em ml_core.
"""
import click
import sys
import traceback
from pathlib import Path

# Adicionar raiz do projeto ao path para imports relativos
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

try:
    from ml_core.mlp import MLP
    import numpy as np
    IMPORT_SUCCESS = True
except Exception as e:
    print(f"[ERRO CRÍTICO] Falha na importação: {e}", file=sys.stderr)
    traceback.print_exc()
    IMPORT_SUCCESS = False

@click.group()
def mlp_cli():
    """CLI de Investigação e Prototipagem de MLP From Scratch."""
    if not IMPORT_SUCCESS:
        click.echo("[ER] Módulos não carregados. Verifique os erros acima.", err=True)
        sys.exit(1)

@mlp_cli.command("inspect")
@click.option("--layers", "-l", default="2,4,1", help="Arquitetura da rede (ex: 2,4,1)")
def inspect(layers: str):
    """
    Inspecciona a arquitetura, shapes e contagem de parâmetros do modelo.
    Fluxo:
    1. Parseia string de camadas
    2. Instancia MLP
    3. Calcula e exibe contagem de parâmetros por camada
    """
    try:
        layer_sizes = [int(x) for x in layers.split(",")]
        model = MLP(layer_sizes=layer_sizes)
        
        click.echo(f"\n[INFO] Arquitetura: {layer_sizes}")
        click.echo("=" * 50)
        
        total_params = 0
        for i, layer in enumerate(model.layers):
            w_params = layer.W.size
            b_params = layer.b.size
            layer_total = w_params + b_params
            total_params += layer_total
            
            click.echo(f"Camada {i+1}:")
            click.echo(f"  W shape: {layer.W.shape} ({w_params} params)")
            click.echo(f"  b shape: {layer.b.shape} ({b_params} params)")
            click.echo(f"  Total: {layer_total} params\n")
        
        click.echo("=" * 50)
        click.echo(f"[TOTAL] Parâmetros: {total_params}")
        click.echo("[OK] Inspeção concluída.\n")
        
    except ValueError as e:
        click.echo(f"[ER] Formato inválido de camadas: {layers}", err=True)
        click.echo("Use: --layers 2,4,1", err=True)
    except Exception as e:
        click.echo(f"[ER] Falha na inspeção: {e}", err=True)
        traceback.print_exc()

@mlp_cli.command("test-core")
def test_core():
    """
    Executa o auto-teste do núcleo para validar integridade.
    Fluxo:
    1. Importa e executa ml_core.mlp como script
    2. Reporta status
    """
    click.echo("[INFO] Executando suíte de testes inline do core...")
    click.echo("=" * 50)
    
    try:
        import ml_core.mlp as mlp_module
        import importlib
        importlib.reload(mlp_module)
        
        # Chamar o bloco __main__ manualmente
        exec(open(mlp_module.__file__).read())
        
        click.echo("=" * 50)
        click.echo("[OK] Testes do núcleo finalizados.\n")
    except Exception as e:
        click.echo(f"[ER] Falha nos testes: {e}", err=True)
        traceback.print_exc()

@mlp_cli.command("forward-test")
@click.option("--layers", "-l", default="2,4,1", help="Arquitetura da rede")
@click.option("--batch", "-b", default=3, help="Tamanho do batch de teste")
def forward_test(layers: str, batch: int):
    """
    Testa o forward pass com dados fictícios.
    Fluxo:
    1. Instancia modelo
    2. Gera dados aleatórios
    3. Executa forward e exibe output shape
    """
    try:
        layer_sizes = [int(x) for x in layers.split(",")]
        model = MLP(layer_sizes=layer_sizes)
        
        input_size = layer_sizes[0]
        dummy_x = np.random.randn(batch, input_size)
        
        click.echo(f"\n[INFO] Forward Test")
        click.echo(f"  Input shape: {dummy_x.shape}")
        
        output = model.forward(dummy_x)
        
        click.echo(f"  Output shape: {output.shape}")
        click.echo(f"  Output sample: {output[0]}")
        click.echo("[OK] Forward pass executado com sucesso.\n")
        
    except Exception as e:
        click.echo(f"[ER] Falha no forward test: {e}", err=True)
        traceback.print_exc()

if __name__ == "__main__":
    mlp_cli()
