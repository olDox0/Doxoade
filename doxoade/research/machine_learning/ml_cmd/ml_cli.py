# doxoade/research/machine_leaning/ml_cmd/ml_cli.py
"""
CLI Geral do Módulo de Machine Learning.
Objetivo: Orquestrar submódulos (mlp, futuros: cnn, rnn, etc.)
Separação de Concerns: Roteamento de comandos para CLIs específicas.
"""
import click
import sys
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

@click.group()
def ml_cli():
    """CLI Geral de Machine Learning From Scratch."""
    pass

@ml_cli.command("info")
def info():
    """Exibe informações sobre o módulo de ML."""
    click.echo("\n[INFO] Módulo de Machine Learning From Scratch")
    click.echo("=" * 50)
    click.echo("Submódulos disponíveis:")
    click.echo("  • mlp_cli.py - Perceptron Multicamadas")
    click.echo("  • (futuros) cnn, rnn, transformer, etc.")
    click.echo("\nUse: python ml_cmd/mlp_cli.py --help")
    click.echo("=" * 50 + "\n")

@ml_cli.command("tree")
def tree():
    """Exibe a árvore de diretórios do módulo."""
    click.echo("\n[INFO] Estrutura do módulo machine_learning:")
    click.echo("=" * 50)
    click.echo("ml_core/       - Núcleo matemático (MLP, ativações)")
    click.echo("ml_cmd/        - CLIs de orquestração")
    click.echo("ml_tests/      - Testes de integração")
    click.echo("ml_docs/       - Documentação e logs")
    click.echo("ml_clones/     - Repositórios de referência")
    click.echo("=" * 50 + "\n")

if __name__ == "__main__":
    ml_cli()
