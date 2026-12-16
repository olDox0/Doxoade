# doxoade/commands/vitality_sys/models.py
"""Modelos e invariantes do domínio Vitality; sem I/O, SQL ou criptografia."""
from dataclasses import dataclass, field
from enum import StrEnum
from datetime import date, datetime, timedelta
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


MIN_CORRELATION_SAMPLES = 5
_PAYLOAD_SCHEMA_VERSION = 1
_TIME_PATTERN = re.compile(r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")


def _require_text(name: str, value: object) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} deve ser uma string não vazia")


def _require_aware_datetime(name: str, value: object) -> None:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} deve ser datetime com timezone")


def _require_score(name: str, value: object) -> None:
    # bool herda de int; por isso a comparação de tipo é intencionalmente estrita.
    if type(value) is not int or not 0 <= value <= 10:
        raise ValueError(f"{name} deve ser inteiro entre 0 e 10")


def _require_mean(name: str, value: object) -> None:
    if value is None:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} deve ser número entre 0 e 10 ou None")
    if not 0.0 <= float(value) <= 10.0:
        raise ValueError(f"{name} deve estar entre 0 e 10")


def _require_timezone(name: str, value: object) -> None:
    _require_text(name, value)
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError, TypeError) as exc:
        raise ValueError(f"{name} deve ser um identificador IANA válido") from exc


class CheckInStatus(StrEnum):
    """Estados lógicos do slot diário."""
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
    """Identidade lógica de um espaço isolado; não é uma chave criptográfica."""
    context_id: str
    purpose: str

    def __post_init__(self) -> None:
        _require_text("context_id", self.context_id)
        _require_text("purpose", self.purpose)


@dataclass(frozen=True, slots=True)
class VitalitySettings:
    """Preferências não pessoais; o sistema inicia desabilitado até configuração."""
    enabled: bool = False
    daily_time: str | None = None
    timezone_name: str | None = None
    grace_period_minutes: int = 60
    reservation_ttl_seconds: int = 300

    def __post_init__(self) -> None:
        if type(self.enabled) is not bool:
            raise ValueError("enabled deve ser bool")
        if self.daily_time is not None:
            if not isinstance(self.daily_time, str) or not _TIME_PATTERN.fullmatch(self.daily_time):
                raise ValueError("daily_time deve usar o formato HH:MM (24 horas)")
        if self.timezone_name is not None:
            _require_timezone("timezone_name", self.timezone_name)
        if self.enabled and (self.daily_time is None or self.timezone_name is None):
            raise ValueError("Vitality habilitado exige daily_time e timezone_name válidos")
        if type(self.grace_period_minutes) is not int or not 1 <= self.grace_period_minutes <= 1440:
            raise ValueError("grace_period_minutes deve estar entre 1 e 1440")
        if type(self.reservation_ttl_seconds) is not int or not 5 <= self.reservation_ttl_seconds <= 3600:
            raise ValueError("reservation_ttl_seconds deve estar entre 5 e 3600")


@dataclass(frozen=True, slots=True)
class QuestionnaireAnswers:
    """Respostas voluntárias; humor e energia são inteiros obrigatórios."""
    mood: int
    energy: int
    daily_note: str | None = None

    def __post_init__(self) -> None:
        _require_score("mood", self.mood)
        _require_score("energy", self.energy)
        if self.daily_note is not None and not isinstance(self.daily_note, str):
            raise ValueError("daily_note deve ser texto ou None")


class QuestionnaireAction(StrEnum):
    SUBMIT = "submit"
    SKIP = "skip"
    CANCEL = "cancel"


@dataclass(frozen=True, slots=True)
class QuestionnaireResult:
    """SUBMIT exige respostas; SKIP/CANCEL não carregam respostas."""
    action: QuestionnaireAction
    answers: QuestionnaireAnswers | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.action, QuestionnaireAction):
            raise ValueError("action deve ser QuestionnaireAction")
        if self.action == QuestionnaireAction.SUBMIT and self.answers is None:
            raise ValueError("SUBMIT exige answers")
        if self.action != QuestionnaireAction.SUBMIT and self.answers is not None:
            raise ValueError("SKIP/CANCEL não podem carregar answers")
        if self.answers is not None and not isinstance(self.answers, QuestionnaireAnswers):
            raise ValueError("answers deve ser QuestionnaireAnswers ou None")


@dataclass(frozen=True, slots=True)
class CheckInDecision:
    """Decisão temporal; janela de elegibilidade é independente do lease."""
    due: bool
    reason: str
    local_date: date | None
    window_closes_at: datetime | None = None

    def __post_init__(self) -> None:
        if type(self.due) is not bool:
            raise ValueError("due deve ser bool")
        _require_text("reason", self.reason)
        if self.local_date is not None and type(self.local_date) is not date:
            raise ValueError("local_date deve ser date ou None")
        if self.window_closes_at is not None:
            _require_aware_datetime("window_closes_at", self.window_closes_at)
        if self.due and (self.local_date is None or self.window_closes_at is None):
            raise ValueError("decisão due exige local_date e window_closes_at")


@dataclass(frozen=True, slots=True)
class CheckInSession:
    """Reserva transitória; token não deve aparecer em repr/logs."""
    reservation_token: str = field(repr=False)
    context_id: str
    local_date: date
    lease_expires_at: datetime

    def __post_init__(self) -> None:
        _require_text("reservation_token", self.reservation_token)
        _require_text("context_id", self.context_id)
        if type(self.local_date) is not date:
            raise ValueError("local_date deve ser date")
        _require_aware_datetime("lease_expires_at", self.lease_expires_at)


@dataclass(frozen=True, slots=True)
class CheckInStartResult:
    """Resultado da tentativa de iniciar o check-in."""
    decision: CheckInDecision
    session: CheckInSession | None

    def __post_init__(self) -> None:
        if not isinstance(self.decision, CheckInDecision):
            raise ValueError("decision deve ser CheckInDecision")
        if self.session is not None:
            if not isinstance(self.session, CheckInSession):
                raise ValueError("session deve ser CheckInSession ou None")
            if self.decision.local_date != self.session.local_date:
                raise ValueError("session e decision devem usar a mesma data local")


@dataclass(frozen=True, slots=True)
class CheckIn:
    """Registro lógico; payload pessoal deve ser cifrado antes da persistência."""
    record_id: str
    context_id: str
    timestamp_utc: datetime
    local_date: date
    timezone_name: str
    answers: QuestionnaireAnswers
    source: CheckInSource
    schema_version: int = _PAYLOAD_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require_text("record_id", self.record_id)
        _require_text("context_id", self.context_id)
        _require_aware_datetime("timestamp_utc", self.timestamp_utc)
        if self.timestamp_utc.utcoffset() != timedelta(0):
            raise ValueError("timestamp_utc deve representar UTC")
        if type(self.local_date) is not date:
            raise ValueError("local_date deve ser date")
        _require_timezone("timezone_name", self.timezone_name)
        if not isinstance(self.answers, QuestionnaireAnswers):
            raise ValueError("answers deve ser QuestionnaireAnswers")
        if not isinstance(self.source, CheckInSource):
            raise ValueError("source deve ser CheckInSource")
        if type(self.schema_version) is not int or self.schema_version < 1:
            raise ValueError("schema_version deve ser inteiro positivo")


@dataclass(frozen=True, slots=True)
class DailyVitality:
    """Valores autorizados e descriptografados somente em memória."""
    local_date: date
    mood: int
    energy: int

    def __post_init__(self) -> None:
        if type(self.local_date) is not date:
            raise ValueError("local_date deve ser date")
        _require_score("mood", self.mood)
        _require_score("energy", self.energy)


@dataclass(frozen=True, slots=True)
class HeatmapCell:
    """None significa ausência de resposta; 0 é um valor válido."""
    day: date
    value: int | None

    def __post_init__(self) -> None:
        if type(self.day) is not date:
            raise ValueError("day deve ser date")
        if self.value is not None:
            _require_score("value", self.value)


@dataclass(frozen=True, slots=True)
class TrendPoint:
    """Ponto temporal agregado com eixo explícito."""
    period_start: date
    mood_mean: float | None
    energy_mean: float | None
    response_count: int

    def __post_init__(self) -> None:
        if type(self.period_start) is not date:
            raise ValueError("period_start deve ser date")
        if type(self.response_count) is not int or self.response_count < 0:
            raise ValueError("response_count deve ser inteiro não negativo")
        _require_mean("mood_mean", self.mood_mean)
        _require_mean("energy_mean", self.energy_mean)
        if self.response_count == 0 and (self.mood_mean is not None or self.energy_mean is not None):
            raise ValueError("período sem respostas deve ter médias None")
        if self.response_count > 0 and (self.mood_mean is None or self.energy_mean is None):
            raise ValueError("período com respostas exige ambas as médias")


@dataclass(frozen=True, slots=True)
class VitalityStatistics:
    """Estatísticas descritivas, nunca diagnóstico ou inferência causal."""
    response_count: int
    skipped_count: int
    missing_count: int
    paired_response_count: int
    mood_mean: float | None
    energy_mean: float | None
    mood_energy_correlation: float | None

    def __post_init__(self) -> None:
        counts = (self.response_count, self.skipped_count, self.missing_count, self.paired_response_count)
        if any(type(value) is not int or value < 0 for value in counts):
            raise ValueError("contagens devem ser inteiros não negativos")
        if self.paired_response_count > self.response_count:
            raise ValueError("paired_response_count não pode exceder response_count")
        _require_mean("mood_mean", self.mood_mean)
        _require_mean("energy_mean", self.energy_mean)
        if self.response_count == 0 and (self.mood_mean is not None or self.energy_mean is not None):
            raise ValueError("sem respostas, as médias devem ser None")
        if self.response_count > 0 and (self.mood_mean is None or self.energy_mean is None):
            raise ValueError("com respostas, ambas as médias são obrigatórias")
        corr = self.mood_energy_correlation
        if corr is not None:
            if isinstance(corr, bool) or not isinstance(corr, (int, float)) or not -1.0 <= float(corr) <= 1.0:
                raise ValueError("correlação deve estar entre -1 e 1 ou ser None")
            if self.paired_response_count < MIN_CORRELATION_SAMPLES:
                raise ValueError(f"correlação exige pelo menos {MIN_CORRELATION_SAMPLES} pares")


@dataclass(frozen=True, slots=True)
class VitalityPanelSnapshot:
    """DTO de apresentação; não contém chaves nem payload criptográfico."""
    context_id: str
    period_label: str
    mood_cells: tuple[HeatmapCell, ...]
    energy_cells: tuple[HeatmapCell, ...]
    trend: tuple[TrendPoint, ...]
    statistics: VitalityStatistics

    def __post_init__(self) -> None:
        _require_text("context_id", self.context_id)
        _require_text("period_label", self.period_label)
        if not isinstance(self.mood_cells, tuple) or not isinstance(self.energy_cells, tuple):
            raise ValueError("mood_cells e energy_cells devem ser tuplas")
        if not all(isinstance(cell, HeatmapCell) for cell in self.mood_cells + self.energy_cells):
            raise ValueError("heatmap deve conter HeatmapCell")
        if not all(isinstance(point, TrendPoint) for point in self.trend):
            raise ValueError("trend deve conter TrendPoint")
        if not isinstance(self.statistics, VitalityStatistics):
            raise ValueError("statistics deve ser VitalityStatistics")
