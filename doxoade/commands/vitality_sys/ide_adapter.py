# doxoade/commands/vitality_sys/ide_adapter.py
"""DRAFT — Optional future adapter for a native Frameless panel.

Not required by the first IDE integration. The current Frameless can invoke
shared Doxoade CLI commands through its command dispatcher and async launcher.
If a bidirectional/native panel is implemented later, session tokens and crypto
material must remain inside one long-lived Python process and never cross Lua IPC.
"""
from datetime import datetime
from doxoade.commands.vitality_sys.models import (
    QuestionnaireAnswers, VitalityContext, VitalityPanelSnapshot,
)
from doxoade.commands.vitality_sys.questionnaire import QuestionnairePort
from doxoade.commands.vitality_sys.service import VitalityService


class VitalityIDEAdapter:
    """Future in-process adapter; no transport or process lifecycle is assumed."""
    def __init__(self, service: VitalityService) -> None:
        """Receive the same service used by CLI."""
        raise NotImplementedError("DRAFT: optional native panel")

    def run_checkin(
        self, context: VitalityContext, port: QuestionnairePort, now: datetime
    ) -> bool:
        """Run the complete begin/submit/skip/cancel flow in one Python process."""
        raise NotImplementedError("DRAFT: optional native panel")

    def get_panel_snapshot(
        self, context: VitalityContext, year: int
    ) -> VitalityPanelSnapshot:
        """Return a DTO without exposing database handles or cryptographic keys."""
        raise NotImplementedError("DRAFT: optional native panel")
