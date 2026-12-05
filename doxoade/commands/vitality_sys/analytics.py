# doxoade/commands/vitality_sys/analytics.py
"""DRAFT — Agregações descritivas; sem banco, chaves ou diagnóstico clínico."""
from collections.abc import Sequence
from datetime import date
from doxoade.commands.vitality_sys.models import DailyVitality, HeatmapCell, VitalityStatistics


def build_heatmap(
    daily_values: Sequence[DailyVitality], year: int, indicator: str
) -> tuple[HeatmapCell, ...]:
    """Gerar série diária; dia ausente permanece None, zero é valor válido."""
    raise NotImplementedError("DRAFT: Fase 5")


def compute_statistics(
    daily_values: Sequence[DailyVitality],
    skipped_count: int,
    period_start: date,
    period_end: date,
) -> VitalityStatistics:
    """Calcular estatísticas descritivas e tratar amostras insuficientes."""
    raise NotImplementedError("DRAFT: Fase 5")


def compute_trend(
    daily_values: Sequence[DailyVitality], indicator: str
) -> tuple[float, ...]:
    """Gerar série temporal sem afirmar causalidade."""
    raise NotImplementedError("DRAFT: Fase 5")
