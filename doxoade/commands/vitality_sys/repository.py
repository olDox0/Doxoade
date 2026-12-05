# doxoade/commands/vitality_sys/repository.py
"""DRAFT — Único módulo autorizado a executar SQL/SQLite.

Persistir envelopes cifrados e metadados mínimos. A reserva do check-in é
temporária; conclusão/pulo e gravação do envelope devem ser transacionais.
"""
import sqlite3
from pathlib import Path
from typing import Protocol

from doxoade.commands.vitality_sys.models import CheckInStatus


class VitalityRepository(Protocol):
    """Contrato independente do backend físico."""
    def get_daily_status(self, context_key: str, day_key: str) -> CheckInStatus | None:
        """Ler estado usando identificadores opacos/HMAC, não data em claro."""
        ...

    def reserve_daily_slot(
        self, context_key: str, day_key: str, expires_at_utc: str
    ) -> str | None:
        """Criar reserva atômica; retornar token ou None se já reivindicado."""
        ...

    def commit_completed_checkin(
        self, context_key: str, day_key: str, reservation_token: str,
        record_id: str, encrypted_envelope: bytes,
    ) -> None:
        """Gravar envelope e marcar completed na mesma transação."""
        ...

    def commit_skipped(
        self, context_key: str, day_key: str, reservation_token: str
    ) -> None:
        """Marcar skipped e finalizar a reserva atomicamente."""
        ...

    def release_reservation(self, reservation_token: str) -> None:
        """Liberar reserva quando usuário cancela ou falha antes de concluir."""
        ...

    def list_encrypted_records(self, context_key: str) -> list[tuple[str, bytes]]:
        """Listar envelopes do contexto sem interpretar payload."""
        ...


class SQLiteVitalityRepository:
    """Schema, migrações, transações e expiração de reservas SQLite."""
    def __init__(self, database_path: Path) -> None:
        """Receber caminho resolvido pelo composition root."""
        raise NotImplementedError("DRAFT: Fase 2")

    def initialize_schema(self) -> None:
        """Aplicar schema versionado e migrações transacionais."""
        raise NotImplementedError("DRAFT: Fase 2")

    def expire_stale_reservations(self, now_utc: str) -> int:
        """Expirar reservas abandonadas sem marcar check-in como respondido."""
        raise NotImplementedError("DRAFT: Fase 2")

    def transaction(self):
        """Abrir transação curta com commit/rollback explícito."""
        raise NotImplementedError("DRAFT: Fase 2")
