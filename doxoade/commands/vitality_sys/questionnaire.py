# doxoade/commands/vitality_sys/questionnaire.py
"""DRAFT — Contrato do questionário; sem dependência de Click ou Lite XL."""
from typing import Protocol
from doxoade.commands.vitality_sys.models import QuestionnaireAnswers


class QuestionnairePort(Protocol):
    """Operações mínimas que cada interface deve fornecer."""
    def ask_score(self, prompt: str, minimum: int, maximum: int) -> int:
        """Solicitar inteiro dentro dos limites."""
        ...

    def ask_note(self, prompt: str) -> str | None:
        """Solicitar nota opcional."""
        ...

    def confirm_skip(self) -> bool:
        """Confirmar pulo voluntário."""
        ...


def validate_answers(answers: QuestionnaireAnswers) -> QuestionnaireAnswers:
    """Validar 0–10 e normalizar nota vazia."""
    raise NotImplementedError("DRAFT: Fase 1")


def collect_answers(port: QuestionnairePort) -> QuestionnaireAnswers | None:
    """Coletar pelas portas da interface; None significa pulo."""
    raise NotImplementedError("DRAFT: Fase 3")
