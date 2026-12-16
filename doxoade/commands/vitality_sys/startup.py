# doxoade/commands/vitality_sys/startup.py
"""DRAFT — Integração não intrusiva do check-in no início do Doxoade.

O hook será chamado por doxoade/__main__.py, mas toda a política de elegibilidade
e o fluxo do check-in ficam neste adaptador. Não inicia daemon.
"""
from collections.abc import Sequence


def should_offer_cli_checkin(
    argv: Sequence[str],
    *,
    stdin_is_interactive: bool,
    environment: dict[str, str] | None = None,
) -> bool:
    """Excluir help/version/autocomplete, CI, comandos vitality-sys e modo não interativo."""
    raise NotImplementedError("DRAFT: Fase 4")


def maybe_prompt_cli_checkin(argv: Sequence[str]) -> None:
    """Construir serviço somente quando elegível e iniciar fluxo sem bloquear falhas do CLI."""
    raise NotImplementedError("DRAFT: Fase 4")
