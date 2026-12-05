# doxoade/commands/vitality_sys/models.py
"""DRAFT — Modelos de domínio compartilhados; sem I/O, SQL, UI ou criptografia."""
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum


class CheckInStatus(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class CheckInSource(StrEnum):
    CLI = "cli"
    IDE = "ide"


@dataclass(frozen=True, slots=True)
class VitalityContext:
    """Identidade e finalidade de um espaço isolado de registros."""
    context_id: str
    purpose: str


@dataclass(frozen=True, slots=True)
class VitalitySettings:
    """Preferências do check-in; nunca contém respostas pessoais."""
    enabled: bool
    daily_time: str
    timezone_name: str
    grace_period_minutes: int


@dataclass(frozen=True, slots=True)
class QuestionnaireAnswers:
    """Respostas voluntárias do desenvolvedor."""
    mood: int
    energy: int
    daily_note: str | None = None


@dataclass(frozen=True, slots=True)
class CheckInDecision:
    """Resultado puro da avaliação temporal do scheduler."""
    due: bool
    reason: str
    local_date: date
    expires_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class CheckInSession:
    """Reserva temporária para impedir prompts concorrentes."""
    reservation_token: str
    context_id: str
    local_date: date
    expires_at: datetime


@dataclass(frozen=True, slots=True)
class CheckIn:
    """Registro lógico; conteúdo deve ser cifrado antes da persistência."""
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
    """Valores autorizados e descriptografados para análise em memória."""
    local_date: date
    mood: int
    energy: int


@dataclass(frozen=True, slots=True)
class HeatmapCell:
    """None representa ausência de resposta, nunca valor zero."""
    day: date
    value: int | None


@dataclass(frozen=True, slots=True)
class VitalityStatistics:
    """Estatísticas descritivas de um período."""
    response_count: int
    skipped_count: int
    missing_count: int
    mood_mean: float | None
    energy_mean: float | None
    mood_energy_correlation: float | None


@dataclass(frozen=True, slots=True)
class VitalityPanelSnapshot:
    """DTO mínimo para apresentação pela IDE."""
    context_id: str
    period_label: str
    mood_cells: tuple[HeatmapCell, ...]
    energy_cells: tuple[HeatmapCell, ...]
    statistics: VitalityStatistics
