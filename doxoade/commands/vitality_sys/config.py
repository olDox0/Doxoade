# doxoade/commands/vitality_sys/config.py
"""Preferências Vitality em JSON versionado; nunca armazena respostas pessoais."""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from doxoade.commands.vitality_sys.models import VitalitySettings


CONFIG_SCHEMA_VERSION = 1


class VitalityConfigError(Exception):
    """Erro de leitura, validação, versão ou gravação da configuração."""


def resolve_config_path() -> Path:
    """Resolver settings por usuário, fora do repositório/projeto.

    DOXOADE_CONFIG_HOME pode apontar para um diretório alternativo. Sem override,
    usa ~/.doxoade/vitality/settings.json em Windows, Linux e macOS.
    """
    configured_home = os.environ.get("DOXOADE_CONFIG_HOME")
    root = Path(configured_home).expanduser() if configured_home else Path.home() / ".doxoade"
    return root / "vitality" / "settings.json"


def _settings_to_dict(settings: VitalitySettings) -> dict[str, Any]:
    return {
        "enabled": settings.enabled,
        "daily_time": settings.daily_time,
        "timezone_name": settings.timezone_name,
        "grace_period_minutes": settings.grace_period_minutes,
        "reservation_ttl_seconds": settings.reservation_ttl_seconds,
    }


def load_settings(path: Path | None = None) -> VitalitySettings:
    """Carregar configuração versionada; arquivo ausente retorna defaults seguros."""
    target = Path(path) if path is not None else resolve_config_path()
    if not target.exists():
        return VitalitySettings()

    try:
        with target.open("r", encoding="utf-8") as stream:
            document = json.load(stream)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise VitalityConfigError(f"Não foi possível ler a configuração Vitality: {type(exc).__name__}") from exc

    if not isinstance(document, dict) or type(document.get("schema_version")) is not int:
        raise VitalityConfigError("Formato de configuração Vitality inválido")
    if document["schema_version"] != CONFIG_SCHEMA_VERSION:
        raise VitalityConfigError(
            f"Versão de configuração não suportada: {document['schema_version']}"
        )

    raw_settings = document.get("settings")
    if not isinstance(raw_settings, dict):
        raise VitalityConfigError("Campo settings ausente ou inválido")

    defaults = _settings_to_dict(VitalitySettings())
    unknown = set(raw_settings) - set(defaults)
    if unknown:
        raise VitalityConfigError("Configuração contém campos desconhecidos")

    defaults.update(raw_settings)
    try:
        return VitalitySettings(**defaults)
    except (TypeError, ValueError) as exc:
        raise VitalityConfigError(f"Preferências Vitality inválidas: {exc}") from exc


def save_settings(settings: VitalitySettings, path: Path | None = None) -> None:
    """Gravar somente preferências, por substituição atômica no mesmo diretório."""
    if not isinstance(settings, VitalitySettings):
        raise VitalityConfigError("settings deve ser VitalitySettings")

    target = Path(path) if path is not None else resolve_config_path()
    document = {
        "schema_version": CONFIG_SCHEMA_VERSION,
        "settings": _settings_to_dict(settings),
    }
    temporary_path: Path | None = None

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            json.dump(document, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, target)
    except OSError as exc:
        raise VitalityConfigError(f"Não foi possível gravar a configuração Vitality: {type(exc).__name__}") from exc
    finally:
        if temporary_path is not None and temporary_path.exists():
            try:
                temporary_path.unlink()
            except OSError:
                pass
