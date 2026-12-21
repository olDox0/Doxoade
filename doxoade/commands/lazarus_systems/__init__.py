# doxoade/commands/lazarus_systems/__init__.py
"""
Sistema Lázaro - Diagnóstico e Resgate de Erros.

Módulos:
- bug_assistant: Assistente de bugs híbrido com 4 camadas
"""

from .bug_assistant import LazaroBugAssistant, Diagnosis, test_bug_assistant

__all__ = ['LazaroBugAssistant', 'Diagnosis', 'test_bug_assistant']
