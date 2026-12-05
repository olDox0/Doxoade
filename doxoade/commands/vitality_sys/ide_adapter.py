# doxoade/commands/vitality_sys/ide_adapter.py
"""DRAFT — Adaptador controlado para Lite XL/Frameless; sem SQL/chaves.

Tokens de reserva permanecem no processo Python. A IDE recebe somente um handle
opaco e temporário; nunca recebe token de reserva ou material criptográfico.
"""
from datetime import datetime
from doxoade.commands.vitality_sys.models import (
    CheckInSession, QuestionnaireAnswers, VitalityContext,
    VitalityPanelSnapshot,
)
from doxoade.commands.vitality_sys.service import VitalityService


class VitalityIDEAdapter:
    """Expor ciclo completo e manter mapa efêmero handle -> CheckInSession."""
    def __init__(self, service: VitalityService) -> None:
        """Receber serviço comum e criar mapa de sessões apenas em memória."""
        raise NotImplementedError("DRAFT: Fase 6")

    def poll_checkin(self, context: VitalityContext, now: datetime) -> str | None:
        """Verificar vencimento; retornar handle opaco, nunca token de reserva."""
        raise NotImplementedError("DRAFT: Fase 6")

    def submit_checkin(
        self, context: VitalityContext, handle: str,
        answers: QuestionnaireAnswers, now: datetime,
    ) -> None:
        """Resolver handle local e enviar resposta com origem IDE."""
        raise NotImplementedError("DRAFT: Fase 6")

    def skip_checkin(self, context: VitalityContext, handle: str) -> None:
        """Finalizar reserva como skipped."""
        raise NotImplementedError("DRAFT: Fase 6")

    def cancel_checkin(self, context: VitalityContext, handle: str) -> None:
        """Liberar reserva e invalidar handle."""
        raise NotImplementedError("DRAFT: Fase 6")

    def get_panel_snapshot(self, context: VitalityContext, year: int) -> VitalityPanelSnapshot:
        """Retornar DTO de apresentação sem compartilhar banco ou chaves."""
        raise NotImplementedError("DRAFT: Fase 6")
