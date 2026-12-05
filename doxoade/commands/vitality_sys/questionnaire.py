# doxoade/commands/vitality_sys/questionnaire.py
"""DRAFT — Contrato do questionário; independente de Click e Lite XL."""
from typing import Protocol

from doxoade.commands.vitality_sys.models import (
    QuestionnaireAction, QuestionnaireAnswers, QuestionnaireResult,
)


class QuestionnairePort(Protocol):
    """Operações que cada adaptador de interface deve fornecer."""
    def ask_score(self, prompt: str, minimum: int, maximum: int) -> int:
        """Solicitar valor inteiro dentro dos limites."""
        ...

    def ask_note(self, prompt: str) -> str | None:
        """Solicitar nota opcional."""
        ...

    def ask_action(self) -> QuestionnaireAction:
        """Retornar SUBMIT, SKIP ou CANCEL."""
        ...


def validate_answers(answers: QuestionnaireAnswers) -> QuestionnaireAnswers:
    """Validar humor/energia 0–10 e normalizar nota opcional."""
    raise NotImplementedError("DRAFT: Fase 1")


def collect_result(port: QuestionnairePort) -> QuestionnaireResult:
    """Coletar respostas ou ação explícita de pular/cancelar."""
    raise NotImplementedError("DRAFT: Fase 3")
