# doxoade/commands/vitality_sys/cli.py
"""DRAFT — Adaptador Click; não substitui o comando existente doxoade health."""
import click
from doxoade.commands.vitality_sys.service import VitalityService


@click.group(name="vitality-sys")
@click.pass_context
def vitality_sys_group(ctx: click.Context) -> None:
    """Check-in voluntário e histórico de humor/energia."""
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
