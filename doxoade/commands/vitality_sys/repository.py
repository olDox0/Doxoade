# doxoade/commands/vitality_sys/repository.py
"""DRAFT — Único módulo autorizado a executar SQL/SQLite do Vitality.

Persistir envelopes cifrados e metadados mínimos. A reserva tem lease
independente da janela diária de elegibilidade.
"""
import sqlite3
from pathlib import Path
from typing import Protocol

from doxoade.commands.vitality_sys.models import CheckInStatus


class VitalityRepository(Protocol):
    """Contrato independente do backend físico."""

    def expire_stale_reservations(self, now_utc: str) -> int:
        """Expirar leases pendentes vencidos, sem marcar check-in como concluído."""
        ...

    def get_slot_status(self, slot_index: str) -> CheckInStatus | None:
        """Obter estado usando índice opaco HMAC."""
        ...

    def reserve_slot(self, slot_index: str, lease_expires_at_utc: str) -> str | None:
        """Reservar atomicamente; retornar token aleatório ou None."""
        ...

    def commit_completed(
        self, slot_index: str, reservation_token_hash: bytes,
        record_id: str, context_index: str, key_version: int,
        encrypted_payload: bytes,
    ) -> None:
        """Inserir payload e marcar completed na mesma transação."""
        ...

    def commit_skipped(self, slot_index: str, reservation_token_hash: bytes) -> None:
        """Marcar skipped e finalizar reserva atomicamente."""
        ...

    def release_reservation(
        self, slot_index: str, reservation_token_hash: bytes
    ) -> None:
        """Liberar somente a reserva correspondente."""
        ...

    def put_key_envelope(
        self, context_index: str, key_version: int, envelope: bytes,
        *, activate: bool,
    ) -> None:
        """Persistir envelope e opcionalmente marcar geração ativa."""
        ...

    def get_key_envelope(
        self, context_index: str, key_version: int
    ) -> bytes | None:
        """Recuperar envelope cifrado de uma DEK."""
        ...

    def get_active_key_envelope(
        self, context_index: str
    ) -> tuple[int, bytes] | None:
        """Retornar versão ativa e envelope correspondente."""
        ...

    def list_encrypted_records(
        self, context_index: str
    ) -> list[tuple[str, int, bytes]]:
        """Listar id, versão da chave e payload cifrado."""
        ...

    def delete_context(self, context_index: str) -> None:
        """Remover slots, registros e envelopes de um contexto."""
        ...


class SQLiteVitalityRepository:
    """Schema, índices, migrações e transações SQLite."""
    def __init__(self, database_path: Path) -> None:
        """Receber caminho resolvido pelo composition root."""
        raise NotImplementedError("DRAFT: Fase 2")

    def initialize_schema(self) -> None:
        """Criar schema versionado para slots, records e key envelopes."""
        raise NotImplementedError("DRAFT: Fase 2")

    def transaction(self):
        """Abrir transação curta com commit/rollback explícito."""
        raise NotImplementedError("DRAFT: Fase 2")
