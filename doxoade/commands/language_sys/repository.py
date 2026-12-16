# -*- coding: utf-8 -*-
# doxoade/commands/language_sys/repository.py
"""
Wrapper de produção para a biblioteca de linguagem.
Re-exporta a API de doxoade.tools.language_repository.
"""
from doxoade.tools.language_repository import (
    translate,
    direct_edges,
    synonyms,
    search_in_graph,
    stats,
)

__all__ = ["translate", "direct_edges", "synonyms", "search_in_graph", "stats"]
