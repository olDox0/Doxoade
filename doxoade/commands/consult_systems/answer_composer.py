# -*- coding: utf-8 -*-
"""
Answer Composer — Estruturador de respostas pedagógicas a partir de fragmentos.

Os documentos do Consult são fragmentos atômicos (funções, seções, capítulos).
Este módulo orquestra esses fragmentos + o grafo de relações para montar uma
resposta estruturada que ajuda o dev a APRENDER o assunto, não só achar um chunk.

Pipeline:
    1. Detecta a INTENÇÃO da query (definição? exemplo? comparação? erro?)
    2. Seleciona fragmentos complementares (não redundantes) via FTS5 + grafo
    3. Organiza em estrutura pedagógica:
         O QUÊ  (definição/conceito)
         COMO   (exemplo de código)
         POR QUÊ (contexto/motivação)
         RELACIONADOS (próximos passos)
    4. Usa o DifficultyClassifier para ajustar a profundidade ao nível do dev

100% estatístico e baseado em templates — ZERO IA externa.

Futura Fase 6 do Consult 2.0 — Motor de Estruturação de Respostas
"""
from __future__ import annotations
import os
import sys
from typing import List, Dict, Optional, Tuple
from pathlib import Path

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)


class AnswerComposer:
    """
    Estrutura respostas pedagógicas a partir de fragmentos de documentos.

    Exemplo (uso futuro):
        >>> composer = AnswerComposer()
        >>> answer = composer.compose("como usar decorador", fts_results, related)
        >>> print(answer['o_que'])    # definição
        >>> print(answer['como'])      # exemplo de código
        >>> print(answer['relacionados'])  # próximos passos

    Attributes:
        intent: Intenção detectada da query.
        level: Nível de dificuldade alvo (beginner/intermediate/advanced).
    """

    # Intenções de busca reconhecidas
    INTENT_DEFINITION = "definition"      # "o que é X?"
    INTENT_EXAMPLE = "example"            # "como usar X?" / "exemplo de X"
    INTENT_COMPARISON = "comparison"      # "X vs Y" / "diferença entre"
    INTENT_TROUBLESHOOT = "troubleshoot"  # "por que X dá erro?" / "erro X"
    INTENT_EXPLORATION = "exploration"    # navegação ampla / "aprender X"

    # Marcadores linguísticos por intenção (detecção estatística)
    INTENT_MARKERS: Dict[str, List[str]] = {
        INTENT_DEFINITION: ['o que é', 'o que sao', 'what is', 'define', 'definição', 'conceito'],
        INTENT_EXAMPLE: ['como usar', 'como fazer', 'how to', 'exemplo', 'example', 'snippet', 'uso'],
        INTENT_COMPARISON: [' vs ', 'versus', 'diferença', 'difference', 'comparar', 'ou '],
        INTENT_TROUBLESHOOT: ['erro', 'error', 'por que', 'why', 'traceback', 'exception', 'falha', 'bug'],
        INTENT_EXPLORATION: ['aprender', 'learn', 'guia', 'guide', 'tutorial', 'introdução'],
    }

    def __init__(self):
        """Inicializa o AnswerComposer."""
        self.intent: str = self.INTENT_EXPLORATION
        self.level: str = 'intermediate'

    def detect_intent(self, query: str) -> str:
        """
        Detecta a intenção da query via marcadores linguísticos.

        Args:
            query: Query do usuário.

        Returns:
            Uma das constantes INTENT_*.

        Raises:
            NotImplementedError: Método stub — será implementado na Fase 6.
        """
        raise NotImplementedError(
            "AnswerComposer.detect_intent() será implementado na Fase 6 do Consult 2.0"
        )

    def select_fragments(self, fts_results: List[Tuple[str, str, str]],
                         intent: str, limit: int = 5) -> List[Dict[str, str]]:
        """
        Seleciona fragmentos complementares e não redundantes.

        Estratégia: usar o grafo Jaccard para evitar retornar 5 chunks que
        dizem a mesma coisa; priorizar diversidade de ângulo (definição +
        exemplo + contexto).

        Args:
            fts_results: Resultados FTS5 (path, title, snippet).
            intent: Intenção detectada.
            limit: Máximo de fragmentos.

        Returns:
            Lista de dicts {path, title, snippet, role}.

        Raises:
            NotImplementedError: Método stub — será implementado na Fase 6.
        """
        raise NotImplementedError(
            "AnswerComposer.select_fragments() será implementado na Fase 6"
        )

    def compose(self, query: str,
                fts_results: List[Tuple[str, str, str]],
                related_docs: Optional[List[Tuple[str, float]]] = None) -> Dict[str, any]:
        """
        Compõe a resposta estruturada final.

        Args:
            query: Query do usuário.
            fts_results: Resultados FTS5.
            related_docs: Documentos relacionados (do RelationGraph).

        Returns:
            Dict com keys: o_que, como, por_que, relacionados, nivel, fontes.

        Raises:
            NotImplementedError: Método stub — será implementado na Fase 6.
        """
        raise NotImplementedError(
            "AnswerComposer.compose() será implementado na Fase 6 do Consult 2.0"
        )

    def render_markdown(self, answer: Dict[str, any]) -> str:
        """
        Renderiza a resposta estruturada como Markdown.

        Args:
            answer: Saída de compose().

        Returns:
            String Markdown pronta para o Doxly/terminal.

        Raises:
            NotImplementedError: Método stub — será implementado na Fase 6.
        """
        raise NotImplementedError(
            "AnswerComposer.render_markdown() será implementado na Fase 6"
        )


# ============================================================================
# TESTES BÁSICOS (serão expandidos na Fase 6)
# ============================================================================

if __name__ == "__main__":
    print("🧠 AnswerComposer — Placeholder da Fase 6")
    print("=" * 60)

    composer = AnswerComposer()

    print("✓ AnswerComposer instanciado com sucesso")
    print(f"  Intenções reconhecidas: {len(composer.INTENT_MARKERS)}")

    try:
        composer.detect_intent("como usar decorador")
        print("✗ detect_intent() deveria levantar NotImplementedError")
    except NotImplementedError:
        print("✓ detect_intent() levanta NotImplementedError conforme esperado")

    try:
        composer.compose("async", [])
        print("✗ compose() deveria levantar NotImplementedError")
    except NotImplementedError:
        print("✓ compose() levanta NotImplementedError conforme esperado")

    print("=" * 60)
    print("🟡 Placeholder funcional — aguardando implementação na Fase 6")
