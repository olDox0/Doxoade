# doxoade/commands/vitality_sys/cli.py
"""DRAFT — Adaptador Click; não substitui o comando existente doxoade health."""
import click

from doxoade.commands.vitality_sys.factory import build_vitality_service


@click.group(name="vitality-sys")
def vitality_sys_group() -> None:
    """Check-in voluntário e histórico pessoal de humor/energia."""
    raise NotImplementedError("DRAFT: Fase 4")


@vitality_sys_group.command("checkin")
@click.option(
    "--source",
    type=click.Choice(["cli", "ide"]),
    default="cli",
    hidden=True,
    help="Origem interna do acionamento.",
)
def checkin_command(source: str) -> None:
    """Iniciar check-in manual ou acionado pelo Frameless."""
    raise NotImplementedError("DRAFT: Fase 4")


@vitality_sys_group.command("status")
def status_command() -> None:
    """Exibir estado/configuração sem revelar respostas."""
    raise NotImplementedError("DRAFT: Fase 4")


@vitality_sys_group.command("settings")
def settings_command() -> None:
    """Consultar ou alterar preferências de agendamento."""
    raise NotImplementedError("DRAFT: Fase 4")


@vitality_sys_group.command("timeline")
def timeline_command() -> None:
    """Consultar histórico por período."""
    raise NotImplementedError("DRAFT: Fase 5")


@vitality_sys_group.command("heatmap")
def heatmap_command() -> None:
    """Exibir heatmaps de humor e energia."""
    raise NotImplementedError("DRAFT: Fase 5")


@vitality_sys_group.command("export")
def export_command() -> None:
    """Exportar dados somente mediante ação explícita."""
    raise NotImplementedError("DRAFT: Fase 7")
