# doxoade/commands/vitality_sys/storage.py
"""DRAFT — Persistência cifrada; sem SQL e sem UI."""
from collections.abc import Sequence
from datetime import date, datetime

from doxoade.commands.vitality_sys.crypto import EnvelopeCrypto, IndexDeriver
from doxoade.commands.vitality_sys.models import (
    CheckIn, CheckInSession, CheckInStatus, VitalityContext,
)
from doxoade.commands.vitality_sys.repository import VitalityRepository


class VitalityStorage:
    """Coordenar índices HMAC, serialização, cifra e repositório."""
    def __init__(
        self, repository: VitalityRepository,
        crypto: EnvelopeCrypto, indexer: IndexDeriver,
    ) -> None:
        """Receber dependências explícitas para composição e testes."""
        raise NotImplementedError("DRAFT: Fase 2")

    def get_daily_status(
        self, context: VitalityContext, local_date: date, now: datetime
    ) -> CheckInStatus | None:
        """Expirar leases vencidos e consultar estado pelo slot_index opaco."""
        raise NotImplementedError("DRAFT: Fase 2")

    def reserve_daily_slot(
        self, context: VitalityContext, local_date: date,
        lease_expires_at: datetime,
    ) -> str | None:
        """Criar reserva atômica; retornar token aleatório somente à camada serviço."""
        raise NotImplementedError("DRAFT: Fase 2")

    def save_completed_checkin(
        self, context: VitalityContext, session: CheckInSession, record: CheckIn
    ) -> None:
        """Obter DEK ativa, cifrar payload e gravar + concluir atomicamente."""
        raise NotImplementedError("DRAFT: Fase 2")

    def mark_skipped(self, context: VitalityContext, session: CheckInSession) -> None:
        """Concluir como skipped, sem criar valores numéricos."""
        raise NotImplementedError("DRAFT: Fase 2")

    def release_session(self, context: VitalityContext, session: CheckInSession) -> None:
        """Liberar lease em cancelamento; não criar evento de pulo."""
        raise NotImplementedError("DRAFT: Fase 2")

    def load_checkins(self, context: VitalityContext) -> Sequence[CheckIn]:
        """Autenticar e recuperar registros em memória após autorização."""
        raise NotImplementedError("DRAFT: Fase 2")

    def rotate_context_data_key(self, context: VitalityContext) -> int:
        """Criar nova geração de DEK e preservar as anteriores para leitura."""
        raise NotImplementedError("DRAFT: Fase 2")

    def delete_context(self, context: VitalityContext) -> None:
        """Excluir registros, slots e envelopes do contexto explicitamente."""
        raise NotImplementedError("DRAFT: Fase 2")
