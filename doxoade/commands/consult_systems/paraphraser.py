# -*- coding: utf-8 -*-
"""
Paraphraser — Reformulação de queries e trechos para facilitar busca e entendimento.

Duas aplicações complementares:
    1. QUERY PARAPHRASING: reformula a query do dev para buscar de vários ângulos.
       Ex: "como faço pra ler um arquivo" → ["open", "read", "file", "arquivo"]
    2. RESULT SIMPLIFICATION: reformula trechos difíceis em linguagem mais simples,
       ajustando ao nível do dev (via DifficultyClassifier).

Trabalha em conjunto com o QueryExpander (Fase 1) e o AnswerComposer (Fase 6).

100% estatístico e baseado em dicionários/templates — ZERO IA externa.

Futura Fase 6 do Consult 2.0 — Motor de Estruturação de Respostas
"""
from __future__ import annotations
import os
import sys
import re
from typing import List, Dict, Set
from pathlib import Path

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)


class Paraphraser:
    """
    Reformula queries e trechos para facilitar busca e entendimento.

    Exemplo (uso futuro):
        >>> ph = Paraphraser()
        >>> ph.paraphrase_query("como ler arquivo em python")
        ['open', 'read', 'file', 'arquivo', 'with open']
        >>> ph.simplify("O iterador consome o gerador preguiçosamente...")
        "O for percorre a lista um item por vez, sem carregar tudo..."

    Attributes:
        level: Nível alvo para simplificação (beginner/intermediate/advanced).
    """

    # Dicionário de reformulação: termo coloquial → termos técnicos
    COLLOQUIAL_TO_TECHNICAL: Dict[str, List[str]] = {
        'ler': ['read', 'open', 'load'],
        'abrir': ['open', 'file'],
        'salvar': ['write', 'save', 'dump'],
        'guardar': ['store', 'save', 'write'],
        'juntar': ['join', 'concat', 'merge'],
        'separar': ['split', 'separate'],
        'procurar': ['search', 'find', 'lookup'],
        'achar': ['find', 'search', 'locate'],
        'ordenar': ['sort', 'order', 'sorted'],
        'contar': ['count', 'len'],
        'tamanho': ['len', 'size', 'length'],
        'repetir': ['loop', 'for', 'while', 'iterate'],
        'condição': ['if', 'condition', 'check'],
        'erro': ['exception', 'error', 'try', 'except'],
        'lista': ['list', 'array'],
        'dicionário': ['dict', 'dictionary', 'map'],
    }

    # Dicionário de simplificação: termo técnico → explicação simples
    TECHNICAL_TO_SIMPLE: Dict[str, str] = {
        'iterador': 'percorre os itens um a um',
        'lazy evaluation': 'calcula só quando precisa',
        'generator': 'lista que gera os itens aos poucos',
        'decorator': 'função que modifica outra função',
        'closure': 'função que lembra do ambiente onde foi criada',
        'imutável': 'que não pode ser alterado depois de criado',
    }

    def __init__(self, level: str = 'intermediate'):
        """
        Inicializa o Paraphraser.

        Args:
            level: Nível alvo (beginner/intermediate/advanced).
        """
        self.level = level

    def paraphrase_query(self, query: str) -> List[str]:
        """
        Reformula a query em múltiplos ângulos de busca.

        Combina o dicionário coloquial→técnico com o QueryExpander para
        gerar um conjunto rico de termos de busca.

        Args:
            query: Query original do dev.

        Returns:
            Lista de termos reformulados para busca.

        Raises:
            NotImplementedError: Método stub — será implementado na Fase 6.
        """
        raise NotImplementedError(
            "Paraphraser.paraphrase_query() será implementado na Fase 6 do Consult 2.0"
        )

    def simplify(self, text: str) -> str:
        """
        Simplifica um trecho técnico substituindo jargão por linguagem simples.

        Args:
            text: Trecho a simplificar.

        Returns:
            Texto simplificado.

        Raises:
            NotImplementedError: Método stub — será implementado na Fase 6.
        """
        raise NotImplementedError(
            "Paraphraser.simplify() será implementado na Fase 6"
        )

    def extract_key_concepts(self, text: str, limit: int = 5) -> List[str]:
        """
        Extrai os conceitos-chave de um trecho (para resumo).

        Args:
            text: Trecho a analisar.
            limit: Máximo de conceitos.

        Returns:
            Lista de conceitos-chave.

        Raises:
            NotImplementedError: Método stub — será implementado na Fase 6.
        """
        raise NotImplementedError(
            "Paraphraser.extract_key_concepts() será implementado na Fase 6"
        )

    def _normalize(self, text: str) -> str:
        """Normaliza texto para comparação."""
        return re.sub(r'[^\w\s-]', '', text.lower().strip())


# ============================================================================
# TESTES BÁSICOS (serão expandidos na Fase 6)
# ============================================================================

if __name__ == "__main__":
    print("🔁 Paraphraser — Placeholder da Fase 6")
    print("=" * 60)

    ph = Paraphraser()

    print("✓ Paraphraser instanciado com sucesso")
    print(f"  Nível alvo: {ph.level}")
    print(f"  Termos coloquiais mapeados: {len(ph.COLLOQUIAL_TO_TECHNICAL)}")
    print(f"  Termos técnicos simplificados: {len(ph.TECHNICAL_TO_SIMPLE)}")

    try:
        ph.paraphrase_query("como ler arquivo")
        print("✗ paraphrase_query() deveria levantar NotImplementedError")
    except NotImplementedError:
        print("✓ paraphrase_query() levanta NotImplementedError conforme esperado")

    try:
        ph.simplify("texto técnico")
        print("✗ simplify() deveria levantar NotImplementedError")
    except NotImplementedError:
        print("✓ simplify() levanta NotImplementedError conforme esperado")

    print("=" * 60)
    print("🟡 Placeholder funcional — aguardando implementação na Fase 6")
