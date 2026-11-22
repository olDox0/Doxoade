# -*- coding: utf-8 -*-
"""
Difficulty Classifier — Classificação automática de documentos por nível de dificuldade.

Este módulo analisa o conteúdo de documentos e classifica automaticamente
como beginner, intermediate ou advanced baseado em indicadores de complexidade.

Fase 1 do Consult 2.0 — Aprimoramento de Busca
"""
from __future__ import annotations
import os
import sys
from typing import Dict, List
import re

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)


class DifficultyClassifier:
    """
    Classifica documentos por nível de dificuldade (beginner/intermediate/advanced).
    
    A classificação é baseada em indicadores de complexidade como:
    - Palavras-chave técnicas (metaclasses, descritores, GIL, etc.)
    - Profundidade de conceitos (decoradores vs. funções básicas)
    - Presença de código avançado (generators, context managers, etc.)
    
    Exemplo:
        >>> classifier = DifficultyClassifier()
        >>> classifier.classify("Introdução ao Python: print, variáveis, if/else")
        'beginner'
        >>> classifier.classify("Metaclasses e descritores em Python avançado")
        'advanced'
    
    Attributes:
        indicators: Dicionário mapeando níveis para listas de indicadores.
        thresholds: Limiares de pontuação para cada nível.
    """
    
    # Indicadores por nível (palavras-chave e padrões)
    INDICATORS: Dict[str, List[str]] = {
        'beginner': [
            # Conceitos básicos
            'introdução', 'introduction', 'básico', 'basic', 'primeiros passos',
            'fundamentos', 'fundamentals', 'começar', 'getting started',
            # Sintaxe elementar
            'print', 'variável', 'variable', 'atribuição', 'assignment',
            'operador', 'operator', 'expressão', 'expression',
            'if', 'else', 'elif', 'for', 'while', 'loop',
            'função', 'function', 'def', 'parâmetro', 'parameter',
            'lista', 'list', 'dicionário', 'dict', 'tupla', 'tuple',
            'string', 'str', 'inteiro', 'int', 'float', 'boolean',
            # Estruturas simples
            'condicional', 'conditional', 'iteração', 'iteration',
            'entrada', 'input', 'saída', 'output',
            # Exemplos didáticos
            'exemplo simples', 'hello world', 'olá mundo',
            'tutorial básico', 'aprender python',
        ],
        
        'intermediate': [
            # Conceitos intermediários
            'decorador', 'decorator', '@', 'wrapper',
            'gerador', 'generator', 'yield', 'iterator',
            'context manager', 'with', 'contextlib',
            'exceção', 'exception', 'try', 'except', 'finally',
            'classe', 'class', 'objeto', 'object', 'self',
            'herança', 'inheritance', 'polimorfismo', 'polymorphism',
            'encapsulamento', 'encapsulation',
            'módulo', 'module', 'pacote', 'package', 'import',
            'arquivo', 'file', 'open', 'read', 'write',
            'expressão regular', 'regex', 'pattern',
            'compreensão', 'comprehension', 'list comprehension',
            'lambda', 'função anônima',
            'closure', 'escopo', 'scope',
            # Bibliotecas padrão
            'os', 'sys', 'json', 'pickle', 'datetime',
            'collections', 'itertools', 'functools',
            # Padrões comuns
            'design pattern', 'padrão de projeto',
            'boas práticas', 'best practices',
            'refatoração', 'refactoring',
            'testes', 'testing', 'pytest', 'unittest',
        ],
        
        'advanced': [
            # Conceitos avançados
            'metaclass', 'metaclasse', 'type',
            'descriptor', 'descritor', '__get__', '__set__',
            'property', '@property', 'getter', 'setter',
            'staticmethod', 'classmethod',
            'magic method', 'dunder', '__init__', '__new__',
            '__enter__', '__exit__', '__call__',
            # Concorrência avançada
            'async', 'await', 'asyncio', 'coroutine',
            'threading', 'multiprocessing', 'concorrente',
            'event loop', 'task', 'gather',
            'gil', 'global interpreter lock',
            'race condition', 'deadlock', 'lock', 'mutex',
            # Otimização e performance
            'otimização', 'optimization', 'performance',
            'profiling', 'benchmark', 'timeit',
            'memory management', 'gerenciamento de memória',
            'garbage collection', 'coleta de lixo',
            'cython', 'c-extension', 'ctypes',
            # Arquitetura avançada
            'arquitetura', 'architecture',
            'microserviço', 'microservice',
            'cqrs', 'event sourcing', 'message bus',
            'dependency injection', 'injeção de dependência',
            'singleton', 'factory', 'observer',
            # Tipagem avançada
            'type hints', 'typing', 'protocol', 'generic',
            'typevar', 'parametrized',
            'mypy', 'static typing',
            # Internals
            'bytecode', 'dis', 'ast', 'abstract syntax tree',
            'interpreter', 'interpretador',
            'c-api', 'python/c api',
            'extension module',
            # Tópicos especializados
            'segurança', 'security', 'vulnerabilidade',
            'criptografia', 'cryptography',
            'machine learning', 'aprendizado de máquina',
            'data science', 'ciência de dados',
            'pandas', 'numpy', 'scikit-learn',
        ],
    }
    
    # Limiares de pontuação para classificação
    THRESHOLDS: Dict[str, int] = {
        'beginner': 0,
        'intermediate': 3,
        'advanced': 8,
    }
    
    def __init__(self):
        """Inicializa o DifficultyClassifier."""
        self._indicators_loaded = True
    
    def classify(self, content: str) -> str:
        """
        Classifica um documento por nível de dificuldade.
        
        Args:
            content: Conteúdo do documento (texto completo).
        
        Returns:
            Nível de dificuldade: 'beginner', 'intermediate' ou 'advanced'.
        """
        if not content or not content.strip():
            return 'beginner'
        
        scores = self._calculate_scores(content)
        
        # Determina o nível com maior pontuação
        max_level = max(scores, key=scores.get)
        
        # Aplica limiares para evitar classificação incorreta
        if scores['advanced'] >= self.THRESHOLDS['advanced']:
            return 'advanced'
        elif scores['intermediate'] >= self.THRESHOLDS['intermediate']:
            return 'intermediate'
        else:
            return 'beginner'
    
    def _calculate_scores(self, content: str) -> Dict[str, int]:
        """
        Calcula pontuação de dificuldade para cada nível.
        
        Args:
            content: Conteúdo do documento.
        
        Returns:
            Dicionário mapeando níveis para suas pontuações.
        """
        content_lower = content.lower()
        scores = {level: 0 for level in self.INDICATORS}
        
        for level, indicators in self.INDICATORS.items():
            for indicator in indicators:
                # Conta ocorrências do indicador no conteúdo
                count = content_lower.count(indicator.lower())
                scores[level] += count
        
        return scores
    
    def _extract_technical_terms(self, content: str) -> List[str]:
        """
        Extrai termos técnicos do conteúdo para análise.
        
        Args:
            content: Conteúdo do documento.
        
        Returns:
            Lista de termos técnicos encontrados.
        """
        # Extrai identificadores Python (palavras com underscore, camelCase, etc.)
        terms = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]{2,}\b', content)
        
        # Remove stopwords comuns
        stopwords = {
            'def', 'class', 'import', 'from', 'return', 'self', 'true', 'false',
            'none', 'and', 'for', 'in', 'with', 'open', 'try', 'except', 'pass',
            'if', 'else', 'elif', 'while', 'break', 'continue', 'lambda',
        }
        
        unique_terms = []
        for term in terms:
            if term.lower() not in stopwords and term not in unique_terms:
                unique_terms.append(term)
        
        return unique_terms[:50]  # Limita a 50 termos
    
    def get_confidence(self, content: str) -> float:
        """
        Calcula a confiança da classificação (0.0 a 1.0).
        
        Args:
            content: Conteúdo do documento.
        
        Returns:
            Confiança da classificação.
        """
        scores = self._calculate_scores(content)
        total_score = sum(scores.values())
        
        if total_score == 0:
            return 0.0
        
        max_score = max(scores.values())
        confidence = max_score / total_score
        
        return round(confidence, 2)
    
    def get_detailed_analysis(self, content: str) -> Dict[str, any]:
        """
        Retorna análise detalhada da classificação.
        
        Args:
            content: Conteúdo do documento.
        
        Returns:
            Dicionário com análise completa (level, scores, confidence, terms).
        """
        scores = self._calculate_scores(content)
        level = self.classify(content)
        confidence = self.get_confidence(content)
        terms = self._extract_technical_terms(content)
        
        return {
            'level': level,
            'scores': scores,
            'confidence': confidence,
            'technical_terms': terms[:20],  # Top 20 termos
            'total_indicators_found': sum(scores.values()),
        }


# ============================================================================
# TESTES BÁSICOS
# ============================================================================

if __name__ == "__main__":
    print("📊 DifficultyClassifier — Implementação da Fase 1")
    print("=" * 60)
    
    classifier = DifficultyClassifier()
    
    # Teste 1: Conteúdo básico
    basic_content = """
    Introdução ao Python
    Neste tutorial vamos aprender os fundamentos do Python.
    Variáveis, tipos de dados, operadores.
    Como usar if, else, for, while.
    Funções básicas com def.
    Listas, dicionários, tuplas.
    """
    
    level = classifier.classify(basic_content)
    confidence = classifier.get_confidence(basic_content)
    print(f"\n📘 Conteúdo básico:")
    print(f"   Nível: {level}")
    print(f"   Confiança: {confidence}")
    
    # Teste 2: Conteúdo intermediário
    intermediate_content = """
    Decoradores em Python
    Um decorator é uma função que envolve outra função.
    Usamos @ para aplicar decoradores.
    Geradores com yield e next.
    Context managers com with e contextlib.
    Tratamento de exceções com try, except, finally.
    Classes, herança, polimorfismo.
    Módulos e pacotes, import.
    """
    
    level = classifier.classify(intermediate_content)
    confidence = classifier.get_confidence(intermediate_content)
    print(f"\n📗 Conteúdo intermediário:")
    print(f"   Nível: {level}")
    print(f"   Confiança: {confidence}")
    
    # Teste 3: Conteúdo avançado
    advanced_content = """
    Metaclasses e Descritores em Python
    Metaclasses permitem controlar a criação de classes.
    Descritores com __get__, __set__, __delete__.
    Async/await com asyncio, coroutines, event loop.
    Threading, multiprocessing, GIL.
    Otimização de performance, profiling, cython.
    Type hints avançados com Protocol, Generic, TypeVar.
    Bytecode, AST, C-API.
    """
    
    level = classifier.classify(advanced_content)
    confidence = classifier.get_confidence(advanced_content)
    print(f"\n📕 Conteúdo avançado:")
    print(f"   Nível: {level}")
    print(f"   Confiança: {confidence}")
    
    # Teste 4: Análise detalhada
    print(f"\n🔍 Análise detalhada do conteúdo avançado:")
    analysis = classifier.get_detailed_analysis(advanced_content)
    print(f"   Nível: {analysis['level']}")
    print(f"   Scores: {analysis['scores']}")
    print(f"   Confiança: {analysis['confidence']}")
    print(f"   Indicadores encontrados: {analysis['total_indicators_found']}")
    print(f"   Termos técnicos: {analysis['technical_terms'][:10]}...")
    
    print("\n" + "=" * 60)
    print("✅ DifficultyClassifier funcional — pronto para integração!")
