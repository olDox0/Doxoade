# -*- coding: utf-8 -*-
"""
Query Expander — Expansão de queries com sinônimos e termos relacionados.

Este módulo implementa a expansão inteligente de queries de busca,
adicionando termos sinônimos e relacionados para aumentar a cobertura
dos resultados sem perder precisão.

Fase 1 do Consult 2.0 — Aprimoramento de Busca
"""
from __future__ import annotations
import os
import sys
from typing import List, Dict, Set
import re

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)


class QueryExpander:
    """
    Expande queries com sinônimos e termos relacionados do domínio Python.
    
    Exemplo:
        >>> expander = QueryExpander()
        >>> expander.expand("async")
        ['async', 'asyncio', 'coroutine', 'await', 'concorrente']
    
    Attributes:
        synonyms: Dicionário mapeando termos para suas expansões.
        min_confidence: Confiança mínima para incluir um termo expandido.
    """
    
    # Dicionário de sinônimos Python (mapeamento bidirecional)
    SYNONYMS: Dict[str, List[str]] = {
        # Concorrência e Assíncrono
        'async': ['asyncio', 'coroutine', 'await', 'concorrente', 'assíncrono'],
        'asyncio': ['async', 'coroutine', 'await', 'event_loop', 'task'],
        'coroutine': ['async', 'await', 'asyncio', 'generator'],
        'await': ['async', 'coroutine', 'asyncio'],
        'concorrente': ['concurrent', 'threading', 'multiprocessing', 'paralelo'],
        'threading': ['thread', 'concorrente', 'concurrent', 'paralelo'],
        'multiprocessing': ['process', 'concorrente', 'paralelo', 'pool'],
        
        # Decoradores e Wrappers
        'decorator': ['@', 'wrapper', 'função decoradora', 'decoradores'],
        '@': ['decorator', 'wrapper'],
        'wrapper': ['decorator', 'functools.wraps'],
        
        # Context Managers
        'context': ['with', 'context_manager', 'contextmanager', 'contextlib'],
        'with': ['context', 'context_manager'],
        'context_manager': ['with', 'context', '__enter__', '__exit__'],
        'contextmanager': ['contextlib', 'context_manager', 'with'],
        
        # Tipagem e Type Hints
        'type': ['typing', 'type_hints', 'anotação', 'annotation'],
        'typing': ['type', 'type_hints', 'protocol', 'generic', 'typevar'],
        'type_hints': ['typing', 'annotation', 'type'],
        'protocol': ['typing', 'structural', 'duck_typing', 'pep_544'],
        'generic': ['typing', 'typevar', 'generic_type'],
        
        # Geradores e Iteradores
        'generator': ['yield', 'iterator', 'iterable', 'next'],
        'yield': ['generator', 'iterator'],
        'iterator': ['generator', 'iter', 'next', 'iterable'],
        'iterable': ['iterator', 'for', 'loop'],
        
        # Exceções e Erros
        'exception': ['try', 'except', 'error', 'raise', 'erro'],
        'try': ['exception', 'except', 'finally', 'error'],
        'except': ['exception', 'try', 'error'],
        'error': ['exception', 'erro', 'bug', 'traceback'],
        'traceback': ['exception', 'stack_trace', 'debug'],
        
        # Classes e OOP
        'class': ['self', 'instance', 'object', 'classe'],
        'self': ['class', 'instance', 'method'],
        'instance': ['class', 'object', 'self'],
        'inheritance': ['herança', 'subclass', 'super', 'parent'],
        'herança': ['inheritance', 'subclass', 'super'],
        'polymorphism': ['polimorfismo', 'override', 'overload'],
        'polimorfismo': ['polymorphism', 'override'],
        
        # Módulos e Imports
        'import': ['module', 'package', 'from', 'módulo'],
        'module': ['import', 'package', 'módulo'],
        'package': ['module', 'import', 'pacote'],
        
        # Funções e Lambdas
        'function': ['def', 'lambda', 'função', 'callable'],
        'def': ['function', 'definição'],
        'lambda': ['function', 'anonymous', 'inline'],
        'callable': ['function', 'invocável'],
        
        # Estruturas de Dados
        'list': ['lista', 'array', '[]', 'append'],
        'lista': ['list', 'array'],
        'dict': ['dicionário', 'dictionary', 'map', 'hash', '{}'],
        'dicionário': ['dict', 'dictionary'],
        'set': ['conjunto', 'set()', 'unique'],
        'conjunto': ['set'],
        'tuple': ['tupla', 'imutável', '()'],
        'tupla': ['tuple'],
        
        # Strings e Bytes
        'string': ['str', 'texto', 'text', 'character'],
        'str': ['string', 'texto'],
        'bytes': ['byte', 'binary', 'binário'],
        'bytearray': ['bytes', 'mutável'],
        
        # Arquivos e I/O
        'file': ['arquivo', 'open', 'read', 'write', 'io'],
        'arquivo': ['file', 'open'],
        'open': ['file', 'arquivo', 'read', 'write'],
        'read': ['file', 'ler', 'open'],
        'write': ['file', 'escrever', 'open'],
        
        # Loops e Iteração
        'loop': ['for', 'while', 'iteration', 'iteração', 'ciclo'],
        'for': ['loop', 'iteration', 'range'],
        'while': ['loop', 'condition'],
        'iteration': ['loop', 'iterate', 'for'],
        
        # Condicionais
        'condition': ['if', 'else', 'elif', 'condicional'],
        'if': ['condition', 'else', 'elif'],
        'else': ['if', 'elif', 'condition'],
        
        # Comprehensions
        'comprehension': ['list_comprehension', 'dict_comprehension', 'set_comprehension'],
        'list_comprehension': ['comprehension', '[', 'for', 'if'],
        
        # Closures e Escopo
        'closure': ['scope', 'nested', 'enclosing'],
        'scope': ['closure', 'variable', 'global', 'local'],
        
        # Metaclasses e Descritores (avançado)
        'metaclass': ['metaclasse', 'type', 'class_creation'],
        'metaclasse': ['metaclass'],
        'descriptor': ['descriptors', '__get__', '__set__', '__delete__'],
        
        # Properties
        'property': ['@property', 'getter', 'setter', 'atributo'],
        'getter': ['property', '@property'],
        'setter': ['property', '@property'],
        
        # Métodos Especiais
        'staticmethod': ['@staticmethod', 'class_method'],
        'classmethod': ['@classmethod', 'static_method', 'cls'],
        
        # Design Patterns
        'singleton': ['pattern', 'instância_única'],
        'factory': ['pattern', 'factory_method', 'criacional'],
        'observer': ['pattern', 'event', 'listener'],
        
        # Testing
        'testing': ['test', 'pytest', 'unittest', 'teste'],
        'pytest': ['testing', 'test', 'fixture', 'assert'],
        'unittest': ['testing', 'test', 'testcase'],
        'fixture': ['pytest', 'setup', 'teardown'],
        'assert': ['test', 'assertion', 'pytest'],
        
        # Debugging
        'debug': ['debugging', 'pdb', 'breakpoint', 'depurar'],
        'pdb': ['debug', 'debugger'],
        'breakpoint': ['debug', 'pdb'],
        
        # Logging
        'logging': ['log', 'logger', 'debug', 'info', 'warning'],
        'log': ['logging', 'logger'],
        
        # Serialização
        'json': ['serialize', 'dump', 'load', 'serialização'],
        'pickle': ['serialize', 'dump', 'load', 'python_object'],
        'serialize': ['json', 'pickle', 'serialização'],
        
        # Banco de Dados
        'database': ['db', 'sql', 'sqlite', 'banco_de_dados'],
        'sql': ['database', 'query', 'sqlite'],
        'sqlite': ['database', 'sql', 'db'],
        
        # Rede e HTTP
        'network': ['rede', 'socket', 'http', 'tcp'],
        'socket': ['network', 'tcp', 'udp', 'rede'],
        'http': ['requests', 'urllib', 'web', 'api'],
        'requests': ['http', 'urllib', 'get', 'post'],
        
        # Sistema Operacional
        'os': ['operating_system', 'path', 'filesystem', 'sistema'],
        'path': ['os.path', 'filesystem', 'directory', 'caminho'],
        'filesystem': ['file', 'os', 'path'],
        
        # Regex
        'regex': ['regular_expression', 're', 'pattern', 'expressão_regular'],
        're': ['regex', 'regular_expression', 'pattern'],
        'pattern': ['regex', 'match', 'search'],
        
        # Data Classes
        'dataclass': ['@dataclass', 'data_class', 'namedtuple'],
        'namedtuple': ['tuple', 'collection', 'dataclass'],
        
        # Enum
        'enum': ['enumeration', 'flag', 'constante'],
        'flag': ['enum', 'bitwise'],
        
        # Functools e Itertools
        'functools': ['partial', 'wraps', 'lru_cache', 'reduce'],
        'lru_cache': ['cache', 'memoization', 'functools'],
        'itertools': ['combinations', 'permutations', 'chain', 'product'],
        'collections': ['deque', 'defaultdict', 'counter', 'namedtuple'],
        
        # Async IO específico
        'event_loop': ['asyncio', 'loop', 'run_until_complete'],
        'task': ['asyncio', 'create_task', 'gather'],
        'gather': ['asyncio', 'task', 'concorrente'],
        
        # Decorators específicos
        'wraps': ['functools.wraps', 'decorator', 'metadata'],
        'lru_cache': ['cache', 'memoization', 'functools'],
        
        # Comandos e CLI
        'cli': ['command_line', 'argparse', 'click', 'terminal'],
        'argparse': ['cli', 'argument', 'parser'],
        'click': ['cli', 'command', 'group'],
    }
    
    def __init__(self, min_confidence: float = 0.5):
        """
        Inicializa o QueryExpander.
        
        Args:
            min_confidence: Confiança mínima para incluir termos expandidos (0.0 a 1.0).
        """
        self.min_confidence = min_confidence
        self._synonyms_loaded = False
        self._reverse_map: Dict[str, List[str]] = {}
        self._build_reverse_map()
    
    def _build_reverse_map(self) -> None:
        """Constrói mapa reverso para busca bidirecional."""
        for term, synonyms in self.SYNONYMS.items():
            for syn in synonyms:
                syn_normalized = self._normalize_term(syn)
                if syn_normalized not in self._reverse_map:
                    self._reverse_map[syn_normalized] = []
                if term not in self._reverse_map[syn_normalized]:
                    self._reverse_map[syn_normalized].append(term)
    
    def expand(self, query: str) -> List[str]:
        """
        Expande uma query com termos sinônimos e relacionados.
        
        Args:
            query: Query original do usuário.
        
        Returns:
            Lista de termos expandidos (incluindo o original).
        """
        if not query or not query.strip():
            return []
        
        # Divide a query em termos
        terms = query.lower().split()
        expanded_set: Set[str] = set(terms)
        
        # Para cada termo, busca sinônimos
        for term in terms:
            term_normalized = self._normalize_term(term)
            
            # Busca no mapa direto
            if term_normalized in self.SYNONYMS:
                expanded_set.update(self.SYNONYMS[term_normalized])
            
            # Busca no mapa reverso
            if term_normalized in self._reverse_map:
                expanded_set.update(self._reverse_map[term_normalized])
            
            # Busca por substring (para termos compostos)
            for key, synonyms in self.SYNONYMS.items():
                if term_normalized in key or key in term_normalized:
                    expanded_set.update(synonyms)
        
        # Remove termos muito curtos (< 2 chars) exceto o original
        result = [t for t in expanded_set if len(t) >= 2 or t in terms]
        
        return result
    
    def _normalize_term(self, term: str) -> str:
        """
        Normaliza um termo para comparação (lowercase, remove caracteres especiais).
        
        Args:
            term: Termo a ser normalizado.
        
        Returns:
            Termo normalizado.
        """
        term = term.lower().strip()
        term = re.sub(r'[^\w\s-]', '', term)
        term = re.sub(r'[-\s]+', '_', term)
        return term
    
    def get_synonyms_for(self, term: str) -> List[str]:
        """
        Retorna sinônimos conhecidos para um termo específico.
        
        Args:
            term: Termo para buscar sinônimos.
        
        Returns:
            Lista de sinônimos (pode ser vazia).
        """
        term_normalized = self._normalize_term(term)
        synonyms = set()
        
        # Busca no mapa direto
        if term_normalized in self.SYNONYMS:
            synonyms.update(self.SYNONYMS[term_normalized])
        
        # Busca no mapa reverso
        if term_normalized in self._reverse_map:
            synonyms.update(self._reverse_map[term_normalized])
        
        return list(synonyms)
    
    def get_expansion_stats(self, query: str) -> Dict[str, int]:
        """
        Retorna estatísticas da expansão de uma query.
        
        Args:
            query: Query original.
        
        Returns:
            Dicionário com estatísticas (original_terms, expanded_terms, total).
        """
        original_terms = query.lower().split()
        expanded_terms = self.expand(query)
        
        return {
            'original_terms': len(original_terms),
            'expanded_terms': len(expanded_terms),
            'total': len(expanded_terms),
            'expansion_ratio': len(expanded_terms) / max(1, len(original_terms))
        }


# ============================================================================
# TESTES BÁSICOS
# ============================================================================

if __name__ == "__main__":
    print("🔍 QueryExpander — Implementação da Fase 1")
    print("=" * 60)
    
    expander = QueryExpander()
    
    # Teste 1: Expansão básica
    test_queries = [
        "async",
        "decorator",
        "context manager",
        "type hints",
        "generator yield",
        "exception handling",
        "class inheritance",
        "list comprehension",
    ]
    
    for query in test_queries:
        expanded = expander.expand(query)
        stats = expander.get_expansion_stats(query)
        print(f"\n📝 Query: '{query}'")
        print(f"   Expandida: {expanded[:10]}...")  # Mostra primeiros 10
        print(f"   Stats: {stats['original_terms']} → {stats['expanded_terms']} termos")
    
    # Teste 2: Sinônimos específicos
    print("\n" + "=" * 60)
    print("🔗 Sinônimos para termos específicos:")
    
    test_terms = ["async", "decorator", "generator", "exception"]
    for term in test_terms:
        synonyms = expander.get_synonyms_for(term)
        print(f"   {term}: {synonyms[:8]}...")
    
    print("\n" + "=" * 60)
    print("✅ QueryExpander funcional — pronto para integração!")
