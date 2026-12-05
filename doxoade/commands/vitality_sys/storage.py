# doxoade/commands/vitality_sys/storage.py
"""DRAFT — Persistência criptografada; sem SQL e sem resolução de caminhos."""
from collections.abc import Sequence
from doxoade.commands.vitality_sys.crypto import EnvelopeCrypto
from doxoade.commands.vitality_sys.models import (
    CheckIn, CheckInSession, VitalityContext,
)
from doxoade.commands.vitality_sys.repository import VitalityRepository


class VitalityStorage:
    """Coordenar serialização, cifra e repositório."""
    def __init__(self, repository: VitalityRepository, crypto: EnvelopeCrypto) -> None:
        """Receber dependências explícitas para testes isolados."""
        raise NotImplementedError("DRAFT: Fase 2")

    def save_completed_checkin(
        self, context: VitalityContext, session: CheckInSession, record: CheckIn
    ) -> None:
        """Cifrar e finalizar reserva + registro em uma transação do repositório."""
        raise NotImplementedError("DRAFT: Fase 2")

    def mark_skipped(self, context: VitalityContext, session: CheckInSession) -> None:
        """Finalizar reserva como skipped sem criar valores de saúde."""
        raise NotImplementedError("DRAFT: Fase 2")

    def release_session(self, session: CheckInSession) -> None:
        """Liberar reserva em cancelamento/erro antes da conclusão."""
        raise NotImplementedError("DRAFT: Fase 2")

    def load_checkins(self, context: VitalityContext) -> Sequence[CheckIn]:
        """Recuperar e autenticar registros para uso autorizado em memória."""
        raise NotImplementedError("DRAFT: Fase 2")

    def delete_context(self, context: VitalityContext) -> None:
        """Executar exclusão explícita e documentada do contexto."""
        raise NotImplementedError("DRAFT: Fase 2")
