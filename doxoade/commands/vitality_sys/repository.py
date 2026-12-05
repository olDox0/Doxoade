# doxoade/commands/vitality_sys/repository.py
"""DRAFT — Único módulo autorizado a executar SQL/SQLite.

Persistir somente envelopes cifrados e metadados mínimos. Nenhum outro módulo
do Vitality deve importar sqlite3 ou executar SQL.
"""
import sqlite3
from pathlib import Path
from typing import Protocol


class VitalityRepository(Protocol):
    """Contrato independente do backend físico."""
    def reserve_daily_slot(self, context_key: str, local_day_key: str) -> bool:
        """Reivindicar atomicamente o check-in diário."""
        ...

    def insert_encrypted_record(self, record_id: str, envelope: bytes) -> None:
        """Persistir envelope cifrado e identificador opaco."""
        ...

    def get_encrypted_record(self, record_id: str) -> bytes | None:
        """Retornar envelope ainda cifrado."""
        ...

    def list_encrypted_records(self, context_key: str) -> list[tuple[str, bytes]]:
        """Listar envelopes de um contexto sem interpretar payload."""
        ...


class SQLiteVitalityRepository:
    """Schema, migrações e transações SQLite permanecem encapsulados aqui."""
    def __init__(self, database_path: Path) -> None:
        """Receber caminho resolvido pelo composition root."""
        raise NotImplementedError("DRAFT: Fase 2")

    def initialize_schema(self) -> None:
        """Aplicar schema versionado e migrações transacionais."""
        raise NotImplementedError("DRAFT: Fase 2")

    def transaction(self):
        """Abrir transação curta com commit/rollback explícito."""
        raise NotImplementedError("DRAFT: Fase 2")
