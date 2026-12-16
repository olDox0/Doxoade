# doxoade/commands/vitality_sys/renderer.py
"""DRAFT — Renderização Rich/textual; sem agregação, persistência ou descriptografia."""
from rich.console import Console
from doxoade.commands.vitality_sys.models import HeatmapCell, VitalityStatistics


class VitalityRenderer:
    """Renderer CLI com paleta vermelha para humor e amarela para energia."""
    def __init__(self, console: Console | None = None) -> None:
        """Permitir injeção de Console em testes."""
        raise NotImplementedError("DRAFT: Fase 5")

    def render_heatmap(
        self, cells: tuple[HeatmapCell, ...], indicator: str, year: int
    ) -> None:
        """Renderizar matriz, legenda e estado de ausência."""
        raise NotImplementedError("DRAFT: Fase 5")

    def render_statistics(self, statistics: VitalityStatistics) -> None:
        """Exibir estatísticas sem converter ausência em zero."""
        raise NotImplementedError("DRAFT: Fase 5")
