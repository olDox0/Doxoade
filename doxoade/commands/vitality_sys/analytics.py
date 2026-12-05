# doxoade/commands/vitality_sys/analytics.py
"""DRAFT — Agregações descritivas; sem banco, chaves ou diagnóstico clínico."""
from collections.abc import Sequence
from datetime import date

from doxoade.commands.vitality_sys.models import (
    DailyVitality, HeatmapCell, TrendPoint, VitalityIndicator,
    VitalityStatistics,
)


def build_heatmap(
    daily_values: Sequence[DailyVitality], year: int, indicator: VitalityIndicator
) -> tuple[HeatmapCell, ...]:
    """Construir série diária; dia ausente é None e zero é nota válida."""
    raise NotImplementedError("DRAFT: Fase 5")


def compute_statistics(
    daily_values: Sequence[DailyVitality],
    skipped_count: int,
    period_start: date,
    period_end: date,
) -> VitalityStatistics:
    """Calcular médias, cobertura e correlação somente com amostras suficientes."""
    raise NotImplementedError("DRAFT: Fase 5")


def compute_trend(
    daily_values: Sequence[DailyVitality], bucket: str
) -> tuple[TrendPoint, ...]:
    """Retornar períodos com datas e médias; não apenas uma tupla sem eixo."""
    raise NotImplementedError("DRAFT: Fase 5")
