# doxoade/commands/vitality_sys/ide_adapter.py
"""DRAFT — Adaptador para Lite XL/Frameless; transporte será decidido após inspeção."""
from doxoade.commands.vitality_sys.models import (
    QuestionnaireAnswers, VitalityContext, VitalityPanelSnapshot,
)
from doxoade.commands.vitality_sys.service import VitalityService


class VitalityIDEAdapter:
    """Expor operações estreitas do mesmo VitalityService utilizado pelo CLI."""
    def __init__(self, service: VitalityService) -> None:
        """Receber serviço compartilhado."""
        raise NotImplementedError("DRAFT: Fase 6")

    def get_panel_snapshot(
        self, context: VitalityContext, year: int
    ) -> VitalityPanelSnapshot:
        """Retornar DTO mínimo para o painel Health."""
        raise NotImplementedError("DRAFT: Fase 6")

    def submit_checkin(
        self, context: VitalityContext, answers: QuestionnaireAnswers
    ) -> None:
        """Encaminhar respostas com origem IDE."""
        raise NotImplementedError("DRAFT: Fase 6")
