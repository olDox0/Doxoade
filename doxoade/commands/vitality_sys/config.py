# doxoade/commands/vitality_sys/config.py
"""DRAFT — Preferências de agendamento; sem dados pessoais.

O caminho deve vir do resolvedor global do Doxoade. Formato físico será
decidido na Fase 1, depois de inspecionar padrões de configuração existentes.
"""
from pathlib import Path
from doxoade.commands.vitality_sys.models import VitalitySettings


class VitalityConfigError(Exception):
    """Erro de leitura, validação ou gravação da configuração."""


def resolve_config_path() -> Path:
    """Consultar resolvedor canônico e retornar caminho do config Vitality."""
    raise NotImplementedError("DRAFT: Fase 1")


def load_settings(path: Path | None = None) -> VitalitySettings:
    """Carregar e validar preferências, sem ler respostas ou notas."""
    raise NotImplementedError("DRAFT: Fase 1")


def save_settings(settings: VitalitySettings, path: Path | None = None) -> None:
    """Persistir somente preferências não sensíveis."""
    raise NotImplementedError("DRAFT: Fase 1")
