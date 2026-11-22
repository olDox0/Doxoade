# -*- coding: utf-8 -*-
"""
Word Tree — Trie de prefixos para autocomplete e navegação hierárquica de termos.

Este módulo constrói uma estrutura de trie (árvore de prefixos) a partir dos
termos mais frequentes do corpus, permitindo autocomplete rápido e exploração
hierárquica de conceitos.

Fase 2 do Consult 2.0 — Algoritmo de Suporte (Grafo de Relações)
"""
from __future__ import annotations
import os
import sys
from typing import List, Dict, Set, Optional, Tuple
from collections import defaultdict
from pathlib import Path

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)


class WordTree:
    """
    Trie de prefixos para autocomplete e navegação de termos.
    
    Constrói uma estrutura de árvore de prefixos a partir dos termos
    mais frequentes do corpus, permitindo:
    - Autocomplete rápido (ex: "dec" → ["decorator", "decorators", "decoration"])
    - Navegação hierárquica (ex: "async" → ["asyncio", "async_def", "async_await"])
    
    Exemplo:
        >>> tree = WordTree()
        >>> tree.build_from_corpus(docs)
        >>> completions = tree.autocomplete("dec", limit=10)
        >>> print(completions)
        ['decorator', 'decorators', 'decoration', 'decode']
    
    Attributes:
        root: Nó raiz da trie.
        max_depth: Profundidade máxima da trie.
    """
    
    class _TrieNode:
        """Nó interno da trie."""
        __slots__ = ['children', 'is_end', 'frequency', 'word']
        
        def __init__(self):
            self.children: Dict[str, 'WordTree._TrieNode'] = {}
            self.is_end: bool = False
            self.frequency: int = 0
            self.word: str = ""
    
    def __init__(self, max_depth: int = 30):
        """
        Inicializa o WordTree.
        
        Args:
            max_depth: Profundidade máxima da trie (padrão: 30).
        """
        self.root = self._TrieNode()
        self.max_depth = max_depth
        self._built = False
        self._total_words = 0
    
    def insert(self, word: str, frequency: int = 1) -> None:
        """
        Insere uma palavra na trie.
        
        Args:
            word: Palavra a ser inserida.
            frequency: Frequência da palavra (para ordenação).
        """
        if not word or len(word) > self.max_depth:
            return
        
        node = self.root
        for char in word.lower():
            if char not in node.children:
                node.children[char] = self._TrieNode()
            node = node.children[char]
        
        node.is_end = True
        node.frequency += frequency
        node.word = word.lower()
        self._total_words += 1
        # Marcar como construída: permite autocomplete após insert() manual
        self._built = True
    
    def build_from_corpus(self, docs: List[Dict]) -> None:
        """
        Constrói a trie a partir dos termos mais frequentes do corpus.
        
        Args:
            docs: Lista de documentos com keys: path, title, keywords, content.
        """
        # Extrai todos os termos e conta frequências
        term_freq: Dict[str, int] = defaultdict(int)
        
        for doc in docs:
            # Usa keywords se disponível
            keywords = doc.get('keywords', '')
            if keywords:
                for term in keywords.lower().split():
                    if len(term) >= 2:
                        term_freq[term] += 1
            
            # Extrai termos do título
            title = doc.get('title', '')
            if title:
                for term in title.lower().split():
                    term = ''.join(c for c in term if c.isalnum() or c == '_')
                    if len(term) >= 2:
                        term_freq[term] += 1
        
        # Insere os top 5000 termos mais frequentes
        top_terms = sorted(term_freq.items(), key=lambda x: x[1], reverse=True)[:5000]
        
        for term, freq in top_terms:
            self.insert(term, freq)
        
        self._built = True
    
    def build_from_graph_db(self, db_path: Optional[Path] = None) -> None:
        """
        Constrói a trie a partir da tabela term_freq do banco do grafo.
        
        Args:
            db_path: Caminho para o banco do grafo. Se None, usa o padrão.
        """
        import sqlite3
        
        if db_path is None:
            db_path = Path.home() / ".doxoade" / "consult_graph.db"
        
        if not db_path.exists():
            return
        
        conn = sqlite3.connect(str(db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT term, freq FROM term_freq ORDER BY freq DESC LIMIT 5000;")
            
            for term, freq in cursor.fetchall():
                if term and len(term) >= 2:
                    self.insert(term, freq)
            
            self._built = True
        except Exception:
            pass
        finally:
            conn.close()
    
    def autocomplete(self, prefix: str, limit: int = 10) -> List[str]:
        """
        Retorna completions para um prefixo.
        
        Args:
            prefix: Prefixo para autocomplete (ex: "dec").
            limit: Número máximo de completions.
        
        Returns:
            Lista de termos que completam o prefixo, ordenados por frequência.
        """
        if not prefix or not self._built:
            return []
        
        prefix = prefix.lower()
        node = self._find_node(prefix)
        
        if node is None:
            return []
        
        # Coleta todas as palavras a partir do nó
        words_with_freq: List[Tuple[str, int]] = []
        self._collect_words(node, prefix, words_with_freq)
        
        # Ordena por frequência (desc) e retorna top N
        words_with_freq.sort(key=lambda x: x[1], reverse=True)
        return [word for word, _ in words_with_freq[:limit]]
    
    def get_subtree(self, term: str) -> List[str]:
        """
        Retorna todos os termos que começam com o termo especificado.
        
        Args:
            term: Termo base (ex: "async").
        
        Returns:
            Lista de termos na subárvore (ex: ["asyncio", "async_def", "async_await"]).
        """
        return self.autocomplete(term, limit=100)
    
    def search(self, word: str) -> bool:
        """
        Verifica se uma palavra existe na trie.
        
        Args:
            word: Palavra para buscar.
        
        Returns:
            True se a palavra existe, False caso contrário.
        """
        if not word or not self._built:
            return False
        
        node = self._find_node(word.lower())
        return node is not None and node.is_end
    
    def get_frequency(self, word: str) -> int:
        """
        Retorna a frequência de uma palavra na trie.
        
        Args:
            word: Palavra para buscar.
        
        Returns:
            Frequência da palavra (0 se não existir).
        """
        if not word or not self._built:
            return 0
        
        node = self._find_node(word.lower())
        return node.frequency if node and node.is_end else 0
    
    def _find_node(self, prefix: str) -> Optional['_TrieNode']:
        """
        Encontra o nó correspondente a um prefixo.
        
        Args:
            prefix: Prefixo para buscar.
        
        Returns:
            Nó correspondente ao prefixo, ou None se não encontrado.
        """
        node = self.root
        for char in prefix:
            if char not in node.children:
                return None
            node = node.children[char]
        return node
    
    def _collect_words(self, node: '_TrieNode', prefix: str,
                       result: List[Tuple[str, int]]) -> None:
        """
        Coleta todas as palavras a partir de um nó.
        
        Args:
            node: Nó de partida.
            prefix: Prefixo acumulado.
            result: Lista de resultados (word, frequency).
        """
        if node.is_end:
            result.append((node.word, node.frequency))
        
        for char, child in node.children.items():
            self._collect_words(child, prefix + char, result)
    
    def get_stats(self) -> Dict[str, int]:
        """
        Retorna estatísticas da trie.
        
        Returns:
            Dicionário com estatísticas (total_words, max_depth_used).
        """
        return {
            'total_words': self._total_words,
            'is_built': self._built,
            'max_depth': self.max_depth,
        }


# ============================================================================
# TESTES BÁSICOS
# ============================================================================

if __name__ == "__main__":
    print("🌲 WordTree — Implementação da Fase 2")
    print("=" * 60)
    
    tree = WordTree()
    
    # Teste 1: Inserção manual
    print("\n📊 Teste 1: Inserção manual")
    test_words = [
        ("async", 10), ("asyncio", 8), ("await", 7),
        ("decorator", 15), ("decorators", 12), ("decoration", 5),
        ("generator", 9), ("generators", 6), ("generate", 4),
        ("exception", 11), ("exceptions", 8), ("except", 13),
    ]
    
    for word, freq in test_words:
        tree.insert(word, freq)
    
    print(f"   Total de palavras: {tree._total_words}")
    
    # Teste 2: Autocomplete
    print("\n📊 Teste 2: Autocomplete")
    prefixes = ["dec", "asyn", "gen", "ex"]
    for prefix in prefixes:
        completions = tree.autocomplete(prefix, limit=5)
        print(f"   '{prefix}' → {completions}")
    
    # Teste 3: Search
    print("\n📊 Teste 3: Search")
    test_searches = ["async", "asyncio", "asyncio_task", "decorator"]
    for word in test_searches:
        exists = tree.search(word)
        freq = tree.get_frequency(word)
        print(f"   '{word}': existe={exists}, freq={freq}")
    
    # Teste 4: Subtree
    print("\n📊 Teste 4: Subtree")
    subtree = tree.get_subtree("async")
    print(f"   Subtree de 'async': {subtree}")
    
    # Teste 5: Build from corpus
    print("\n📊 Teste 5: Build from corpus")
    tree2 = WordTree()
    test_docs = [
        {'keywords': 'async asyncio await coroutine', 'title': 'Async Basics'},
        {'keywords': 'decorator wrapper functools', 'title': 'Decorators Guide'},
        {'keywords': 'generator yield iterator', 'title': 'Generators Tutorial'},
    ]
    tree2.build_from_corpus(test_docs)
    print(f"   Construído com {tree2._total_words} palavras")
    print(f"   Autocomplete 'dec': {tree2.autocomplete('dec', limit=5)}")
    
    print("\n" + "=" * 60)
    print("✅ WordTree funcional — pronto para integração!")
