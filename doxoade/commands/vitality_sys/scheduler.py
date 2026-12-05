# doxoade/commands/vitality_sys/scheduler.py
"""Cálculo temporal puro; não inicia daemon e não acessa banco ou UI."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from doxoade.commands.vitality_sys.models import (
    CheckInDecision,
    CheckInStatus,
    VitalitySettings,
)


UTC = timezone.utc


def _require_aware(now: datetime) -> None:
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now deve ser datetime com timezone")


def _resolve_local_datetime(local_naive: datetime, zone: ZoneInfo) -> datetime:
    """Resolver wall time com política DST explícita.

    Ambíguo: fold=0, primeira ocorrência.
    Inexistente: deslocar para frente pelo tamanho do gap, mantendo minutos.
    """
    if local_naive.tzinfo is not None:
        raise ValueError("local_naive deve ser datetime sem timezone")

    first = local_naive.replace(tzinfo=zone, fold=0)
    second = local_naive.replace(tzinfo=zone, fold=1)
    round_first = first.astimezone(UTC).astimezone(zone)
    round_second = second.astimezone(UTC).astimezone(zone)

    first_valid = round_first.replace(tzinfo=None) == local_naive
    second_valid = round_second.replace(tzinfo=None) == local_naive

    if first_valid:
        # Inclui horário normal e o primeiro fold de um horário ambíguo.
        return first
    if second_valid:
        return second

    # Horário inexistente: uma conversão retorna antes do gap e outra depois.
    after_gap = [
        candidate
        for candidate in (round_first, round_second)
        if candidate.replace(tzinfo=None) > local_naive
    ]
    if not after_gap:
        raise ValueError("Não foi possível resolver horário local inexistente")
    return min(after_gap, key=lambda item: item.replace(tzinfo=None))


def _configured_zone(settings: VitalitySettings) -> ZoneInfo:
    if not settings.timezone_name:
        raise ValueError("timezone_name não foi configurado")
    if not settings.daily_time:
        raise ValueError("daily_time não foi configurado")
    return ZoneInfo(settings.timezone_name)


def _scheduled_at(day: date, settings: VitalitySettings, zone: ZoneInfo) -> datetime:
    assert settings.daily_time is not None
    hour, minute = (int(part) for part in settings.daily_time.split(":"))
    local_naive = datetime.combine(day, time(hour=hour, minute=minute))
    return _resolve_local_datetime(local_naive, zone)


def evaluate_checkin(
    now: datetime,
    settings: VitalitySettings,
    existing_status: CheckInStatus | None,
) -> CheckInDecision:
    """Avaliar janela diária [horário, horário + tolerância).

    A tolerância é duração real decorrida (UTC), não soma de relógio de parede.
    PENDING significa que outro processo ainda mantém uma reserva ativa; a
    expiração/limpeza do lease pertence à camada de persistência posterior.
    """
    _require_aware(now)
    if not isinstance(settings, VitalitySettings):
        raise TypeError("settings deve ser VitalitySettings")
    if existing_status is not None and existing_status not in (
        CheckInStatus.PENDING, CheckInStatus.COMPLETED, CheckInStatus.SKIPPED
    ):
        raise ValueError("existing_status inválido")

    if not settings.enabled:
        return CheckInDecision(False, "disabled", None)
    if settings.daily_time is None or settings.timezone_name is None:
        return CheckInDecision(False, "not_configured", None)

    zone = _configured_zone(settings)
    local_now = now.astimezone(zone)
    scheduled = _scheduled_at(local_now.date(), settings, zone)
    scheduled_utc = scheduled.astimezone(UTC)
    closes_utc = scheduled_utc + timedelta(minutes=settings.grace_period_minutes)
    closes_local = closes_utc.astimezone(zone)
    local_day = local_now.date()

    if existing_status == CheckInStatus.COMPLETED:
        return CheckInDecision(False, "already_completed", local_day, closes_local)
    if existing_status == CheckInStatus.SKIPPED:
        return CheckInDecision(False, "already_skipped", local_day, closes_local)
    if existing_status == CheckInStatus.PENDING:
        return CheckInDecision(False, "in_progress", local_day, closes_local)

    now_utc = now.astimezone(UTC)
    if now_utc < scheduled_utc:
        return CheckInDecision(False, "not_yet_due", local_day, closes_local)
    if now_utc >= closes_utc:
        return CheckInDecision(False, "window_expired", local_day, closes_local)
    return CheckInDecision(True, "due", local_day, closes_local)


def next_checkin_at(now: datetime, settings: VitalitySettings) -> datetime:
    """Retornar a próxima ocorrência futura como datetime aware no fuso configurado."""
    _require_aware(now)
    if not isinstance(settings, VitalitySettings):
        raise TypeError("settings deve ser VitalitySettings")

    zone = _configured_zone(settings)
    local_now = now.astimezone(zone)
    candidate = _scheduled_at(local_now.date(), settings, zone)
    if candidate.astimezone(UTC) <= now.astimezone(UTC):
        candidate = _scheduled_at(local_now.date() + timedelta(days=1), settings, zone)
    return candidate
