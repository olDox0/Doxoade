# doxoade/commands/vitality_sys/service.py
"""DRAFT — Fachada de aplicação compartilhada por CLI, IDE e boot."""
from datetime import datetime
from doxoade.commands.vitality_sys.models import (
    CheckIn, CheckInSession, CheckInSource, QuestionnaireAnswers,
    VitalityContext, VitalityPanelSnapshot, VitalitySettings,
)
from doxoade.commands.vitality_sys.storage import VitalityStorage


class VitalityService:
    """Orquestrar casos de uso sem depender de interface concreta."""
    def __init__(self, settings: VitalitySettings, storage: VitalityStorage) -> None:
        """Receber dependências explícitas pelo composition root."""
        raise NotImplementedError("DRAFT: Fases 3–5")

    def begin_checkin(
        self, context: VitalityContext, now: datetime
    ) -> CheckInSession | None:
        """Avaliar janela e reivindicar reserva; None se não estiver disponível."""
        raise NotImplementedError("DRAFT: Fase 3")

    def submit_checkin(
        self, context: VitalityContext, session: CheckInSession,
        answers: QuestionnaireAnswers, source: CheckInSource,
    ) -> CheckIn:
        """Validar, cifrar e concluir a reserva de forma atômica."""
        raise NotImplementedError("DRAFT: Fase 3")

    def skip_checkin(
        self, context: VitalityContext, session: CheckInSession
    ) -> None:
        """Concluir como skipped sem criar resposta numérica."""
        raise NotImplementedError("DRAFT: Fase 3")

    def cancel_checkin(self, session: CheckInSession) -> None:
        """Liberar reserva se o usuário cancelar antes de responder."""
        raise NotImplementedError("DRAFT: Fase 3")

    def build_panel_snapshot(
        self, context: VitalityContext, year: int
    ) -> VitalityPanelSnapshot:
        """Entregar DTO de visualização para IDE."""
        raise NotImplementedError("DRAFT: Fase 5")
