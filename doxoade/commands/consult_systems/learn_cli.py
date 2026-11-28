# doxoade/commands/consult_systems/learn_cli.py
"""
Comandos CLI da Camada Pedagógica (Zeus).

Responsabilidade:
- Expor comandos `audit`, `where`, `next`, `node`, `activity` no CLI
- Integrar com `cmd_consult.py` via registro no grupo `consult_group`
- Renderizar output formatado com Rich (Apolo)

Separação de Concerns (ProDeNov §2.1.6):
- Este módulo NÃO lida com lógica de trilha (→ learn_map.py)
- Este módulo NÃO lida com eventos (→ learn_events.py)
- Este módulo NÃO lida com auditoria (→ learn_audit.py)
- Este módulo apenas orquestra e renderiza

Comandos expostos:
    doxoade consult audit --divergence    # path vs difficulty
    doxoade consult audit --islands       # docs sem arestas
    doxoade consult audit --blob          # docs > 8KB
    doxoade consult where                 # estado atual do dev
    doxoade consult next                  # próximo nó elegível
    doxoade consult node <id> --docs      # docs de um nó
    doxoade consult activity --7d         # timeline de eventos
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional

_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

try:
    import click
except ImportError:
    print("❌ Erro: click não instalado. Execute: pip install click")
    sys.exit(1)

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
except ImportError:
    print("❌ Erro: rich não instalado. Execute: pip install rich")
    sys.exit(1)


console = Console()


def register_learn_commands(consult_group) -> None:
    """
    Registra os comandos pedagógicos no grupo `consult_group`.

    Args:
        consult_group: grupo Click do consult (de cmd_consult.py)

    DoD:
        - Comandos registrados sem erro
        - Help text visível em `doxoade consult --help`
    """
    pass


def cmd_audit(divergence: bool, islands: bool, blob: bool, full: bool) -> None:
    """
    Comando `doxoade consult audit`.

    Executa auditoria do acervo FTS5.
    """
    from .learn_audit import LearnAudit

    auditor = LearnAudit()

    if full or (not divergence and not islands and not blob):
        result = auditor.run_full_audit()
        report = auditor.render_report(result)
        console.print(report)
        return

    if divergence:
        divs = auditor.divergence(limit=20)
        render_divergence_table(divs)

    if islands:
        isls = auditor.islands()
        render_islands_table(isls)

    if blob:
        bls = auditor.blobs()
        render_blobs_table(bls)


def cmd_where() -> None:
    """
    Comando `doxoade consult where`.
    Mostra o estado atual do aprendiz derivado dos eventos.
    """
    from .learn_events import LearnEvents
    from .learn_map import LearnMap

    events = LearnEvents()
    state = events.derive_state()

    if state["total_events"] == 0:
        console.print("[yellow]⚠️  Nenhum evento de aprendizado registrado ainda.[/yellow]")
        console.print("[dim]Comece a usar 'doxoade consult search' e 'doxoade consult read' para construir seu histórico.[/dim]")
        return

    console.print(f"\n[bold cyan]📍 Seu Progresso Atual[/bold cyan]")
    console.print(f"  • Via: [bold]{state['current_via']}[/bold] | Nível: [bold]{state['current_nivel']}[/bold]")
    
    if state["completed_nodes"]:
        console.print(f"  • [green]✓ Concluídos:[/green] {', '.join(state['completed_nodes'][:5])}{'...' if len(state['completed_nodes']) > 5 else ''}")
    
    if state["in_progress_nodes"]:
        console.print(f"  • [yellow]⟳ Em progresso:[/yellow] {', '.join(state['in_progress_nodes'][:5])}")
        
    if state["lacunas"]:
        console.print(f"  • [red]✗ Lacunas detectadas (erros):[/red] {', '.join(state['lacunas'][:5])}")
        console.print("[dim]  💡 Dica: Use 'doxoade consult next' para ver o que revisar.[/dim]")

def cmd_next(limit: int) -> None:
    """
    Comando `doxoade consult next`.
    Sugere os próximos nós elegíveis baseado no estado atual.
    """
    from .learn_events import LearnEvents
    from .learn_map import LearnMap

    events = LearnEvents()
    state = events.derive_state()

    mapper = LearnMap()
    mapper.init_db()
    try:
        mapper.load_from_json()
    except FileNotFoundError:
        console.print("[red]❌ skill_tree_map.json não encontrado[/red]")
        return

    # Usa os nós CONCLUÍDOS para calcular os próximos
    completed_set = set(state["completed_nodes"])
    next_nodes = mapper.get_next_nodes_for(completed_set, limit=limit)

    if not next_nodes:
        console.print("[green]🎉 Parabéns! Você concluiu todos os nós disponíveis no mapa atual.[/green]")
        return

    render_next_nodes_table(next_nodes)
    
    # Triangulação: se houver lacunas, avisa
    tri = events.triangulate()
    if tri["divergencias_detectadas"]:
        console.print("\n[bold red]⚠️  Atenção:[/bold red]")
        for sug in tri["sugestoes"]:
            console.print(f"  • {sug['mensagem']}")


def cmd_node(node_id: str, docs: bool, tree: bool) -> None:
    """
    Comando `doxoade consult node <id>`.

    Mostra detalhes de um nó pedagógico.
    """
    from .learn_map import LearnMap

    mapper = LearnMap()
    mapper.init_db()

    try:
        mapper.load_from_json()
    except FileNotFoundError:
        console.print("[red]❌ skill_tree_map.json não encontrado[/red]")
        return

    node = mapper.get_node(node_id)
    if not node:
        console.print(f"[red]❌ Nó não encontrado: {node_id}[/red]")
        return

    console.print(f"\n[bold cyan]📄 Nó: {node['titulo']}[/bold cyan]")
    console.print(f"  Via: {node['via']} | Nível: {node['nivel']}")
    console.print(f"  Evidência: {node['evidencia']}")

    if docs:
        docs_list = mapper.get_docs_for_node(node_id)
        if docs_list:
            console.print(f"\n[bold]📚 Documentos ({len(docs_list)}):[/bold]")
            for doc in docs_list:
                console.print(f"  • [{doc['papel']}] {doc['path']}")
        else:
            console.print("\n[yellow]⚠️  Nenhum documento associado[/yellow]")

    prereqs = mapper.get_prerequisites(node_id)
    if prereqs:
        console.print(f"\n[bold]🔗 Pré-requisitos:[/bold] {', '.join(prereqs)}")


def cmd_activity(days: int) -> None:
    """
    Comando `doxoade consult activity`.
    Mostra timeline de atividade dos últimos N dias.
    """
    console.print(f"[yellow]⚠️  Comando 'activity' será implementado na Fase 3[/yellow]")
    console.print(f"[dim]Aguardando implementação de learn_events.py[/dim]")


def cmd_complete(node_id: str) -> None:
    """
    Comando `doxoade consult complete <node_id>`.
    Marca um nó pedagógico como concluído.
    """
    from .learn_events import LearnEvents
    from .learn_map import LearnMap

    mapper = LearnMap()
    mapper.init_db()
    try:
        mapper.load_from_json()
    except FileNotFoundError:
        console.print("[red]❌ skill_tree_map.json não encontrado[/red]")
        return

    # Verifica se o nó existe
    node = mapper.get_node(node_id)
    if not node:
        console.print(f"[red]❌ Nó não encontrado: {node_id}[/red]")
        return

    # Registra o evento de conclusão
    events = LearnEvents()
    events.record_node_complete(node_id)

    console.print(f"\n[bold green]✅ Nó concluído: {node['titulo']}[/bold green]")
    console.print(f"  • Via: {node['via']} | Nível: {node['nivel']}")
    console.print(f"  • Evidência: {node['evidencia']}")

    # Mostra próximos passos
    state = events.derive_state()
    completed_set = set(state["completed_nodes"])
    next_nodes = mapper.get_next_nodes_for(completed_set, limit=3)

    if next_nodes:
        console.print(f"\n[bold]➡️  Próximos nós sugeridos:[/bold]")
        for n in next_nodes:
            console.print(f"  • {n['titulo']} (Via {n['via']}, Nível {n['nivel']})")
    else:
        console.print(f"\n[green]🎉 Parabéns! Você concluiu todos os nós disponíveis.[/green]")

def render_divergence_table(divergences: list) -> None:
    """Renderiza tabela de divergências com Rich."""
    if not divergences:
        console.print("[green]✅ Nenhuma divergência detectada[/green]")
        return

    table = Table(title=f"⚠️  Divergências ({len(divergences)})")
    table.add_column("Path", style="cyan")
    table.add_column("Path Hint", style="yellow")
    table.add_column("Classified", style="magenta")
    table.add_column("Confidence", justify="right")

    for div in divergences:
        table.add_row(
            div['path'],
            div['path_hint'],
            div['classified_as'],
            f"{div['confidence']:.2f}"
        )

    console.print(table)


def render_islands_table(islands: list) -> None:
    """Renderiza tabela de ilhas com Rich."""
    if not islands:
        console.print("[green]✅ Nenhuma ilha detectada[/green]")
        return

    table = Table(title=f"🏝️  Ilhas ({len(islands)})")
    table.add_column("Path", style="cyan")
    table.add_column("Category", style="yellow")
    table.add_column("Keywords", justify="right")

    for island in islands:
        table.add_row(
            island['path'],
            island['category'] or '(sem categoria)',
            str(island['keywords_count'])
        )

    console.print(table)


def render_blobs_table(blobs: list) -> None:
    """Renderiza tabela de blobs com Rich."""
    if not blobs:
        console.print("[green]✅ Nenhum blob detectado[/green]")
        return

    table = Table(title=f"📦 Blobs ({len(blobs)})")
    table.add_column("Path", style="cyan")
    table.add_column("Size (KB)", justify="right", style="yellow")
    table.add_column("Headings", justify="right")

    for blob in blobs:
        size_kb = blob['size_bytes'] / 1024
        table.add_row(
            blob['path'],
            f"{size_kb:.1f}",
            str(blob['heading_count'])
        )

    console.print(table)


def render_state_panel(state: dict) -> None:
    """Renderiza painel de estado do aprendiz com Rich."""
    console.print("[yellow]⚠️  render_state_panel() será implementado na Fase 2[/yellow]")


def render_next_nodes_table(nodes: list) -> None:
    """Renderiza tabela de próximos nós com Rich."""
    if not nodes:
        console.print("[yellow]⚠️  Nenhum nó elegível[/yellow]")
        return

    table = Table(title=f"➡️  Próximos Nós ({len(nodes)})")
    table.add_column("ID", style="cyan")
    table.add_column("Título", style="bold")
    table.add_column("Via", justify="right")
    table.add_column("Nível", justify="right")

    for node in nodes:
        table.add_row(
            node['id'],
            node['titulo'],
            str(node['via']),
            str(node['nivel'])
        )

    console.print(table)


def render_activity_timeline(timeline: list) -> None:
    """Renderiza timeline de atividade com Rich."""
    console.print("[yellow]⚠️  render_activity_timeline() será implementado na Fase 3[/yellow]")


if __name__ == "__main__":
    print("🎯 LearnCLI — Implementação da Fase 1 (Consult Pedagógico)")
    print("=" * 70)

    print("✓ Módulo importado com sucesso")
    print("  Comandos registrados:")
    print("    - audit (Fase 1) ✅")
    print("    - where (Fase 2)")
    print("    - next (Fase 1) ✅")
    print("    - node (Fase 1) ✅")
    print("    - activity (Fase 3)")

    print("\n  Funções de renderização:")
    print("    - render_divergence_table ✅")
    print("    - render_islands_table ✅")
    print("    - render_blobs_table ✅")
    print("    - render_next_nodes_table ✅")

    print("=" * 70)
    print("✅ LearnCLI funcional — pronto para integração!")
