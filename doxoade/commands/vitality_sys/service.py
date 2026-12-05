# doxoade/commands/vitality_sys/service.py
"""DRAFT — Fachada de aplicação compartilhada por CLI, IDE e boot."""
from datetime import datetime
from doxoade.commands.vitality_sys.models import (
    CheckIn, CheckInDecision, CheckInSource, QuestionnaireAnswers,
    VitalityContext, VitalityPanelSnapshot, VitalitySettings,
)
from doxoade.commands.vitality_sys.storage import VitalityStorage


class VitalityService:
    """Orquestrar casos de uso sem depender de interface concreta."""
    def __init__(self, settings: VitalitySettings, storage: VitalityStorage) -> None:
        """Receber dependências explícitas pelo composition root."""
        raise NotImplementedError("DRAFT: Fases 3–5")

    def evaluate_prompt(self, now: datetime, context: VitalityContext) -> CheckInDecision:
        """Consultar scheduler e estado diário; não abrir interface."""
        raise NotImplementedError("DRAFT: Fase 3")

    def submit_checkin(
        self, context: VitalityContext, answers: QuestionnaireAnswers,
        source: CheckInSource,
    ) -> CheckIn:
        """Validar, criar e persistir um check-in único."""
        raise NotImplementedError("DRAFT: Fase 3")

    def skip_checkin(self, context: VitalityContext, source: CheckInSource) -> None:
        """Registrar estado de pulo sem criar resposta numérica."""
        raise NotImplementedError("DRAFT: Fase 3")

    def build_panel_snapshot(self, context: VitalityContext, year: int) -> VitalityPanelSnapshot:
        """Entregar DTO de visualização para IDE."""
        raise NotImplementedError("DRAFT: Fase 5")
