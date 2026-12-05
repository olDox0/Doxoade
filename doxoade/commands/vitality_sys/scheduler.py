# doxoade/commands/vitality_sys/scheduler.py
"""DRAFT — Cálculo temporal puro; sem daemon, UI, banco ou I/O."""
from datetime import datetime
from doxoade.commands.vitality_sys.models import (
    CheckInDecision, CheckInStatus, VitalitySettings,
)


def evaluate_checkin(
    now: datetime,
    settings: VitalitySettings,
    existing_status: CheckInStatus | None,
) -> CheckInDecision:
    """Converter timezone, calcular janela/tolerância e avaliar estado terminal."""
    raise NotImplementedError("DRAFT: Fase 1")


def next_checkin_at(now: datetime, settings: VitalitySettings) -> datetime:
    """Calcular próximo horário local como instante timezone-aware."""
    raise NotImplementedError("DRAFT: Fase 1")
