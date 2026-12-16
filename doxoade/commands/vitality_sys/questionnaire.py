# doxoade/commands/vitality_sys/questionnaire.py
"""Contrato e validação do questionário; sem Click, Lite XL, I/O ou armazenamento."""
from typing import Protocol

from doxoade.commands.vitality_sys.models import (
    QuestionnaireAction,
    QuestionnaireAnswers,
    QuestionnaireResult,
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
    """Validar escala e normalizar nota vazia para None, preservando Unicode."""
    if not isinstance(answers, QuestionnaireAnswers):
        raise TypeError("answers deve ser QuestionnaireAnswers")
    note = answers.daily_note
    normalized_note = note.strip() if note is not None else None
    if normalized_note == "":
        normalized_note = None
    return QuestionnaireAnswers(
        mood=answers.mood,
        energy=answers.energy,
        daily_note=normalized_note,
    )


def collect_result(port: QuestionnairePort) -> QuestionnaireResult:
    """Coletar SUBMIT/SKIP/CANCEL; implementação de UI pertence à Fase 3."""
    raise NotImplementedError("DRAFT: Fase 3")
