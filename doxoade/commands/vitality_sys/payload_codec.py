# doxoade/commands/vitality_sys/payload_codec.py
"""Codec JSON versionado para CheckIn; sem pickle, I/O de arquivo ou criptografia."""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from typing import Any

from doxoade.commands.vitality_sys.models import (
    CheckIn,
    CheckInSource,
    QuestionnaireAnswers,
)


PAYLOAD_SCHEMA_VERSION = 1
_REQUIRED_ROOT_KEYS = {
    "schema_version",
    "record_id",
    "context_id",
    "timestamp_utc",
    "local_date",
    "timezone_name",
    "answers",
    "source",
}
_REQUIRED_ANSWER_KEYS = {"mood", "energy", "daily_note"}


class PayloadCodecError(ValueError):
    """Payload ausente, malformado, adulterado ou de versão não suportada."""


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise PayloadCodecError("Payload JSON contém chave duplicada")
        result[key] = value
    return result


def encode_checkin(checkin: CheckIn) -> bytes:
    """Serializar CheckIn em UTF-8 JSON determinístico para cifra posterior."""
    if not isinstance(checkin, CheckIn):
        raise TypeError("checkin deve ser CheckIn")
    if checkin.schema_version != PAYLOAD_SCHEMA_VERSION:
        raise PayloadCodecError("Versão de payload não suportada para escrita")

    document = {
        "schema_version": checkin.schema_version,
        "record_id": checkin.record_id,
        "context_id": checkin.context_id,
        "timestamp_utc": checkin.timestamp_utc.astimezone(timezone.utc).isoformat(),
        "local_date": checkin.local_date.isoformat(),
        "timezone_name": checkin.timezone_name,
        "answers": {
            "mood": checkin.answers.mood,
            "energy": checkin.answers.energy,
            "daily_note": checkin.answers.daily_note,
        },
        "source": checkin.source,
    }
    return json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def decode_checkin(payload: bytes | bytearray | memoryview | str) -> CheckIn:
    """Validar esquema e reconstruir CheckIn; nunca desserializa objetos executáveis."""
    if isinstance(payload, (bytes, bytearray, memoryview)):
        try:
            text = bytes(payload).decode("utf-8")
        except UnicodeDecodeError as exc:
            raise PayloadCodecError("Payload não é UTF-8 válido") from exc
    elif isinstance(payload, str):
        text = payload
    else:
        raise TypeError("payload deve ser bytes ou str")

    try:
        document = json.loads(text, object_pairs_hook=_reject_duplicate_keys)
    except (json.JSONDecodeError, PayloadCodecError) as exc:
        raise PayloadCodecError("Payload JSON inválido") from exc

    if not isinstance(document, dict) or set(document) != _REQUIRED_ROOT_KEYS:
        raise PayloadCodecError("Estrutura de payload inválida")
    if type(document.get("schema_version")) is not int:
        raise PayloadCodecError("Versão de payload inválida")
    if document["schema_version"] != PAYLOAD_SCHEMA_VERSION:
        raise PayloadCodecError("Versão de payload não suportada")

    raw_answers = document.get("answers")
    if not isinstance(raw_answers, dict) or set(raw_answers) != _REQUIRED_ANSWER_KEYS:
        raise PayloadCodecError("Estrutura de respostas inválida")

    try:
        timestamp_text = document["timestamp_utc"]
        local_date_text = document["local_date"]
        if not isinstance(timestamp_text, str) or not isinstance(local_date_text, str):
            raise ValueError("datas devem ser strings")
        timestamp = datetime.fromisoformat(timestamp_text)
        local_day = date.fromisoformat(local_date_text)
        source = document["source"]
        if source not in (CheckInSource.CLI, CheckInSource.IDE):
            raise ValueError("origem inválida")
        answers = QuestionnaireAnswers(
            mood=raw_answers["mood"],
            energy=raw_answers["energy"],
            daily_note=raw_answers["daily_note"],
        )
        return CheckIn(
            record_id=document["record_id"],
            context_id=document["context_id"],
            timestamp_utc=timestamp,
            local_date=local_day,
            timezone_name=document["timezone_name"],
            answers=answers,
            source=source,
            schema_version=document["schema_version"],
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise PayloadCodecError("Campos do payload inválidos") from exc
