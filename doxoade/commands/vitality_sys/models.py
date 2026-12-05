# doxoade/commands/vitality_sys/models.py
"""DRAFT — Modelos de domínio compartilhados; sem I/O, SQL, UI ou criptografia."""
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum


class CheckInStatus(StrEnum):
    """Estado persistido do ciclo diário."""
    PENDING = "pending"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class CheckInSource(StrEnum):
    CLI = "cli"
    IDE = "ide"


class VitalityIndicator(StrEnum):
    MOOD = "mood"
    ENERGY = "energy"


@dataclass(frozen=True, slots=True)
class VitalityContext:
    """Identidade lógica de um espaço isolado; não é chave de armazenamento."""
    context_id: str
    purpose: str


@dataclass(frozen=True, slots=True)
class VitalitySettings:
    """Preferências sem respostas pessoais."""
    enabled: bool
    daily_time: str
    timezone_name: str
    grace_period_minutes: int
    reservation_ttl_seconds: int


@dataclass(frozen=True, slots=True)
class QuestionnaireAnswers:
    """Respostas voluntárias; humor e energia são obrigatórios."""
    mood: int
    energy: int
    daily_note: str | None = None


class QuestionnaireAction(StrEnum):
    SUBMIT = "submit"
    SKIP = "skip"
    CANCEL = "cancel"


@dataclass(frozen=True, slots=True)
class QuestionnaireResult:
    """Resultado inequívoco da interação do questionário."""
    action: QuestionnaireAction
    answers: QuestionnaireAnswers | None = None


@dataclass(frozen=True, slots=True)
class CheckInDecision:
    """Decisão temporal; window_closes_at é limite de elegibilidade."""
    due: bool
    reason: str
    local_date: date
    window_closes_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class CheckInSession:
    """Reserva transitória; lease_expires_at controla concorrência, não elegibilidade."""
    reservation_token: str
    context_id: str
    local_date: date
    lease_expires_at: datetime


@dataclass(frozen=True, slots=True)
class CheckInStartResult:
    """Resultado da tentativa de iniciar o check-in."""
    decision: CheckInDecision
    session: CheckInSession | None


@dataclass(frozen=True, slots=True)
class CheckIn:
    """Registro lógico; payload pessoal é cifrado antes de persistir."""
    record_id: str
    context_id: str
    timestamp_utc: datetime
    local_date: date
    timezone_name: str
    answers: QuestionnaireAnswers
    source: CheckInSource
    schema_version: int


@dataclass(frozen=True, slots=True)
class DailyVitality:
    """Valores autorizados e descriptografados em memória."""
    local_date: date
    mood: int
    energy: int


@dataclass(frozen=True, slots=True)
class HeatmapCell:
    """None significa ausência de resposta; 0 é um valor válido."""
    day: date
    value: int | None


@dataclass(frozen=True, slots=True)
class TrendPoint:
    """Ponto temporal agregado com eixo explícito."""
    period_start: date
    mood_mean: float | None
    energy_mean: float | None
    response_count: int


@dataclass(frozen=True, slots=True)
class VitalityStatistics:
    """Estatísticas descritivas, nunca diagnóstico."""
    response_count: int
    skipped_count: int
    missing_count: int
    paired_response_count: int
    mood_mean: float | None
    energy_mean: float | None
    mood_energy_correlation: float | None


@dataclass(frozen=True, slots=True)
class VitalityPanelSnapshot:
    """DTO de apresentação; não contém chaves nem payload criptográfico."""
    context_id: str
    period_label: str
    mood_cells: tuple[HeatmapCell, ...]
    energy_cells: tuple[HeatmapCell, ...]
    trend: tuple[TrendPoint, ...]
    statistics: VitalityStatistics
