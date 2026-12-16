# doxoade/research/machine_leaning/ml_cmd/clones_cli.py
"""
CLI para Orquestração de Análise e Teste de Repositórios Clonados.
Objetivo: Fornecer comandos para analisar dependências e testar exemplos.
Separação de Concerns: Orquestração de CLI. Lógica em ml_clones/.
"""
import click
import sys
from pathlib import Path

# Adicionar raiz do projeto ao path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from ml_clones.dependency_analyzer import analyze_all_repos
from ml_clones.example_runner import test_all_repos

@click.group()
def clones_cli():
    """CLI de Análise e Teste de Repositórios Clonados."""
    pass

@clones_cli.command("analyze")
@click.option("--output", "-o", default="dependency_report.json", help="Arquivo de saída")
def analyze(output: str):
    """Analisa dependências de todos os repositórios clonados."""
    click.echo("\n[INFO] Iniciando análise de dependências...")
    click.echo("=" * 70)
    
    try:
        clones_dir = project_root / "ml_clones"
        results = analyze_all_repos(clones_dir)
        
        click.echo(f"\n[OK] Análise concluída. {len(results)} repositórios processados")
        click.echo(f"[INFO] Relatório salvo em: {clones_dir / output}")
        
    except Exception as e:
        click.echo(f"[ER] Falha na análise: {e}", err=True)
        import traceback
        traceback.print_exc()

@clones_cli.command("test-examples")
@click.option("--max-per-repo", "-m", default=3, help="Máximo de exemplos por repositório")
def test_examples(max_per_repo: int):
    """Testa exemplos reais dos repositórios clonados."""
    click.echo("\n[INFO] Iniciando teste de exemplos...")
    click.echo("=" * 70)
    
    try:
        clones_dir = project_root / "ml_clones"
        results = test_all_repos(clones_dir, max_examples_per_repo=max_per_repo)
        
        click.echo(f"\n[OK] Testes concluídos. {len(results)} repositórios testados")
        
    except Exception as e:
        click.echo(f"[ER] Falha nos testes: {e}", err=True)
        import traceback
        traceback.print_exc()

@clones_cli.command("summary")
def summary():
    """Exibe resumo dos repositórios clonados."""
    click.echo("\n[INFO] Resumo dos Repositórios Clonados")
    click.echo("=" * 70)
    
    clones_dir = project_root / "ml_clones"
    report_file = clones_dir / "dependency_report.json"
    
    if not report_file.exists():
        click.echo("[WARN] Relatório não encontrado. Execute 'analyze' primeiro.")
        return
    
    import json
    with open(report_file, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    click.echo(f"\n{'Repositório':<25} | {'Arquivos':<10} | {'Linhas':<12} | {'Deps':<8} | {'Score':<8}")
    click.echo("-" * 70)
    
    for r in sorted(results, key=lambda x: x['adaptability_score'], reverse=True):
        click.echo(
            f"{r['repo_name']:<25} | "
            f"{r['file_count']:<10} | "
            f"{r['total_lines']:>10,} | "
            f"{len(r['dependencies']):<8} | "
            f"{r['adaptability_score']:>5}/100"
        )
    
    click.echo("=" * 70)

if __name__ == "__main__":
    clones_cli()
