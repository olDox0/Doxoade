# doxoade/commands/vitality_sys/service.py
"""DRAFT — Fachada de aplicação comum a CLI, IDE e inicialização."""
from datetime import datetime

from doxoade.commands.vitality_sys.models import (
    CheckIn, CheckInSession, CheckInSource, CheckInStartResult,
    QuestionnaireAnswers, VitalityContext, VitalityPanelSnapshot,
    VitalitySettings,
)
from doxoade.commands.vitality_sys.storage import VitalityStorage


class VitalityService:
    """Orquestrar casos de uso sem depender de interface concreta."""
    def __init__(self, settings: VitalitySettings, storage: VitalityStorage) -> None:
        """Receber preferências e armazenamento já construídos."""
        raise NotImplementedError("DRAFT: Fases 3–5")

    def begin_checkin(
        self, context: VitalityContext, now: datetime
    ) -> CheckInStartResult:
        """Determinar data local, avaliar janela, consultar estado e reservar lease."""
        raise NotImplementedError("DRAFT: Fase 3")

    def submit_checkin(
        self, context: VitalityContext, session: CheckInSession,
        answers: QuestionnaireAnswers, source: CheckInSource,
        timestamp: datetime,
    ) -> CheckIn:
        """Validar respostas, cifrar e concluir reserva atomicamente."""
        raise NotImplementedError("DRAFT: Fase 3")

    def skip_checkin(
        self, context: VitalityContext, session: CheckInSession
    ) -> None:
        """Concluir como skipped, sem gerar respostas."""
        raise NotImplementedError("DRAFT: Fase 3")

    def cancel_checkin(
        self, context: VitalityContext, session: CheckInSession
    ) -> None:
        """Liberar reserva sem marcar o dia como respondido."""
        raise NotImplementedError("DRAFT: Fase 3")

    def build_panel_snapshot(
        self, context: VitalityContext, year: int
    ) -> VitalityPanelSnapshot:
        """Entregar somente DTO necessário ao painel IDE."""
        raise NotImplementedError("DRAFT: Fase 5")
