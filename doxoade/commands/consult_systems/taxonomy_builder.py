# -*- coding: utf-8 -*-
"""
Taxonomy Builder — Construção de taxonomia automática a partir de paths de documentos.

Este módulo analisa os paths dos documentos e constrói uma hierarquia taxonômica
que permite navegação estruturada e organização lógica do conhecimento.

Suporta também contagem de documentos por categoria e resumo de nós,
viabilizando o índice navegável (`doxoade consult map`).

Fase 2 do Consult 2.0 — Algoritmo de Suporte (Grafo de Relações)
"""
from __future__ import annotations
import os
import sys
from typing import List, Dict, Set, Optional, Any
from pathlib import Path
from collections import defaultdict

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)


class TaxonomyBuilder:
    """
    Constrói taxonomia automática baseada em paths de documentos.

    Analisa a estrutura de paths (ex: python/stdlib/asyncio) e constrói
    uma hierarquia que permite navegação por categorias e subcategorias.

    Exemplo:
        >>> builder = TaxonomyBuilder()
        >>> paths = ["python/stdlib/asyncio", "python/stdlib/os", "python/basic/variables"]
        >>> taxonomy = builder.build_taxonomy(paths)
        >>> print(builder.get_root_categories())
        ['python']

    Attributes:
        taxonomy: Dicionário mapeando paths pai para listas de filhos.
    """

    # Artefatos do CPython docs que poluem a taxonomia (índices, metadados)
    NOISE_TOKENS = {
        'genindex', 'genindex-all', 'genindex-symbols', 'py-modindex',
        'search', 'index', 'about', 'bugs', 'contents', 'copyright',
        'download', 'glossary', 'license', 'whatsnew-index',
    }

    def __init__(self, filter_noise: bool = True):
        """
        Inicializa o TaxonomyBuilder.

        Args:
            filter_noise: Se True, filtra artefatos de índice do CPython docs.
        """
        self.taxonomy: Dict[str, List[str]] = {}
        self._built = False
        self.filter_noise = filter_noise
        # Paths válidos (para contagem e navegação)
        self._all_paths: List[str] = []
        self._all_paths_set: Set[str] = set()

    def _is_noise(self, path: str) -> bool:
        """Verifica se um path é artefato de índice (ruído)."""
        if not self.filter_noise:
            return False
        # Arquivos .html soltos na raiz (sem barra) são artefatos
        if '/' not in path and path.endswith('.html'):
            stem = path[:-5].split('-')[0] if '-' in path else path[:-5]
            if stem.lower() in self.NOISE_TOKENS or path.startswith('genindex'):
                return True
        # Qualquer path que comece com genindex
        if path.startswith('genindex'):
            return True
        return False

    def build_taxonomy(self, paths: List[str]) -> Dict[str, List[str]]:
        """
        Constrói taxonomia a partir de uma lista de paths.

        Args:
            paths: Lista de paths de documentos (ex: ["python/stdlib/asyncio"]).

        Returns:
            Dicionário mapeando paths pai para listas de filhos.
        """
        self.taxonomy = {}
        self._all_paths = []
        children_map: Dict[str, Set[str]] = defaultdict(set)

        for path in paths:
            if not path or not path.strip():
                continue

            # Filtra artefatos de índice
            if self._is_noise(path):
                continue

            # Registra path válido para contagens e navegação
            self._all_paths.append(path)

            parts = path.split('/')

            # Para cada nível, registra o filho no pai
            for i in range(len(parts)):
                parent = '/'.join(parts[:i]) if i > 0 else ''
                child = parts[i]

                if parent or i == 0:  # Raiz também conta
                    children_map[parent].add(child)

        # Converte sets para listas ordenadas
        for parent in sorted(children_map.keys()):
            children = sorted(children_map[parent])
            if children:
                self.taxonomy[parent] = children

        self._all_paths_set = set(self._all_paths)
        self._built = True
        return self.taxonomy

    def build_from_docs_db(self, db_path: Optional[Path] = None) -> Dict[str, List[str]]:
        """
        Constrói taxonomia lendo todos os paths do banco FTS5 principal.

        Args:
            db_path: Caminho para o banco SQLite. Se None, usa o padrão.

        Returns:
            Dicionário da taxonomia.
        """
        import sqlite3

        if db_path is None:
            db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"

        if not db_path.exists():
            return {}

        conn = sqlite3.connect(str(db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT path FROM docs;")
            paths = [row[0] for row in cursor.fetchall() if row[0]]
            return self.build_taxonomy(paths)
        finally:
            conn.close()

    # ========================================================================
    # NAVEGAÇÃO E CONTAGEM (índice navegável)
    # ========================================================================

    def get_doc_count(self, path: str) -> int:
        """
        Conta documentos em um path (ele próprio + todos os descendentes).

        Args:
            path: Path da categoria (ex: "python"). String vazia = total.

        Returns:
            Número de documentos.
        """
        if not path:
            return len(self._all_paths)

        count = 0
        prefix = path + "/"
        for p in self._all_paths:
            if p == path or p.startswith(prefix):
                count += 1
        return count

    def get_node_summary(self, path: str) -> Dict[str, Any]:
        """
        Retorna resumo de um nó para navegação drill-down.

        Separa os filhos em subcategorias (que têm descendentes) e
        documentos folha (destinos finais).

        Args:
            path: Path da categoria (ex: "python" ou "" para raiz).

        Returns:
            Dict com keys: path, total_docs, subcategories, documents.
        """
        children = self.get_children(path)
        subcategories: Dict[str, int] = {}
        documents: List[str] = []

        for child in children:
            child_path = f"{path}/{child}" if path else child
            prefix = child_path + "/"
            # Tem descendentes? É subcategoria. Senão, é documento folha.
            has_descendants = any(p.startswith(prefix) for p in self._all_paths)
            if has_descendants:
                subcategories[child_path] = self.get_doc_count(child_path)
            else:
                documents.append(child_path)

        return {
            "path": path,
            "total_docs": self.get_doc_count(path),
            "subcategories": subcategories,
            "documents": documents,
        }

    # ========================================================================
    # NAVEGAÇÃO ESTRUTURAL
    # ========================================================================

    def get_hierarchy(self, path: str) -> List[str]:
        """
        Retorna a hierarquia completa de um path (ancestrais + self).

        Args:
            path: Path do documento (ex: "python/stdlib/asyncio").

        Returns:
            Lista de ancestrais até a raiz.
        """
        parts = path.split('/')
        hierarchy = []
        for i in range(1, len(parts) + 1):
            hierarchy.append('/'.join(parts[:i]))
        return hierarchy

    def get_children(self, path: str) -> List[str]:
        """
        Retorna os filhos diretos de um path na taxonomia.

        Args:
            path: Path pai (ex: "python/stdlib").

        Returns:
            Lista de filhos diretos.
        """
        if not self._built:
            return []
        return self.taxonomy.get(path, [])

    def get_siblings(self, path: str) -> List[str]:
        """
        Retorna os irmãos de um path (mesmo pai).

        Args:
            path: Path do documento.

        Returns:
            Lista de irmãos.
        """
        parent = self._extract_parent(path)
        children = self.get_children(parent)
        name = self._extract_name(path)
        return [c for c in children if c != name]

    def get_root_categories(self) -> List[str]:
        """
        Retorna as categorias raiz da taxonomia.

        Returns:
            Lista de categorias raiz (ex: ["python", "c", "git"]).
        """
        return self.get_children('')

    def get_depth(self, path: str) -> int:
        """
        Retorna a profundidade de um path na taxonomia.

        Args:
            path: Path do documento.

        Returns:
            Profundidade (0 = raiz).
        """
        return len(path.split('/')) - 1 if '/' in path else 0

    def is_leaf(self, path: str) -> bool:
        """
        Verifica se um path é uma folha (não tem filhos).

        Args:
            path: Path do documento.

        Returns:
            True se for folha.
        """
        return len(self.get_children(path)) == 0

    def _extract_parent(self, path: str) -> str:
        """Extrai o path pai de um path completo."""
        parts = path.rsplit('/', 1)
        return parts[0] if len(parts) > 1 else ""

    def _extract_name(self, path: str) -> str:
        """Extrai o nome final de um path."""
        return path.rsplit('/', 1)[-1]

    def render_tree(self, max_depth: int = 3, prefix: str = "") -> str:
        """
        Renderiza a taxonomia como árvore textual.

        Args:
            max_depth: Profundidade máxima a renderizar.
            prefix: Prefixo para indentação.

        Returns:
            String com a árvore formatada.
        """
        if not self._built:
            return "Taxonomia não construída."

        lines = []
        self._render_tree_recursive('', lines, max_depth, 0, prefix)
        return '\n'.join(lines)

    def _render_tree_recursive(self, path: str, lines: List[str],
                               max_depth: int, current_depth: int,
                               prefix: str) -> None:
        """Renderiza recursivamente a árvore."""
        if current_depth > max_depth:
            return

        children = self.get_children(path)

        for i, child in enumerate(children):
            is_last = (i == len(children) - 1)
            connector = "└── " if is_last else "├── "

            child_path = f"{path}/{child}" if path else child

            # Mostra contagem de docs ao lado do nome
            count = self.get_doc_count(child_path)
            count_label = f" ({count})" if count > 0 else ""

            lines.append(f"{prefix}{connector}{child}{count_label}")

            # Recursão para filhos
            next_prefix = prefix + ("    " if is_last else "│   ")
            self._render_tree_recursive(
                child_path, lines, max_depth, current_depth + 1, next_prefix
            )


# ============================================================================
# TESTES BÁSICOS
# ============================================================================

if __name__ == "__main__":
    print("🌳 TaxonomyBuilder — Implementação da Fase 2")
    print("=" * 60)

    builder = TaxonomyBuilder()

    # Teste 1: Build com paths sintéticos
    test_paths = [
        "python/basic/variables",
        "python/basic/functions",
        "python/stdlib/asyncio",
        "python/stdlib/os",
        "python/stdlib/sys",
        "python/algorithms/sorts",
        "python/algorithms/searches",
        "python/peps/pep_0008",
        "python/peps/pep_0484",
        "c/gcc/porting/gcc-13",
        "c/gcc/porting/gcc-14",
        "c/clang/diag",
        "git/github/day_01",
        "git/github/day_02",
    ]

    print("\n📊 Teste 1: Build com paths sintéticos")
    taxonomy = builder.build_taxonomy(test_paths)
    print(f"   Categorias raiz: {builder.get_root_categories()}")
    print(f"   Total de nós: {len(taxonomy)}")
    print(f"   Total de docs: {builder.get_doc_count('')}")

    print("\n📊 Teste 2: Contagem de documentos por categoria")
    print(f"   python: {builder.get_doc_count('python')} docs")
    print(f"   python/basic: {builder.get_doc_count('python/basic')} docs")
    print(f"   python/peps: {builder.get_doc_count('python/peps')} docs")
    print(f"   c: {builder.get_doc_count('c')} docs")
    print(f"   git: {builder.get_doc_count('git')} docs")

    print("\n📊 Teste 3: Resumo do nó raiz (drill-down)")
    summary = builder.get_node_summary('')
    print(f"   Total: {summary['total_docs']} docs")
    print(f"   Subcategorias: {summary['subcategories']}")
    print(f"   Documentos diretos: {summary['documents']}")

    print("\n📊 Teste 4: Resumo de 'python' (drill-down)")
    summary = builder.get_node_summary('python')
    print(f"   Total: {summary['total_docs']} docs")
    print(f"   Subcategorias: {summary['subcategories']}")
    print(f"   Documentos diretos: {summary['documents']}")

    print("\n📊 Teste 5: Resumo de 'python/peps' (folhas)")
    summary = builder.get_node_summary('python/peps')
    print(f"   Total: {summary['total_docs']} docs")
    print(f"   Subcategorias: {summary['subcategories']}")
    print(f"   Documentos: {summary['documents']}")

    print("\n📊 Teste 6: Hierarquia e irmãos")
    print(f"   Hierarquia de 'python/stdlib/asyncio': {builder.get_hierarchy('python/stdlib/asyncio')}")
    print(f"   Irmãos de 'python/stdlib/asyncio': {builder.get_siblings('python/stdlib/asyncio')}")

    print("\n📊 Teste 7: Renderização da árvore com contagens")
    tree = builder.render_tree(max_depth=3)
    print(tree)

    print("\n" + "=" * 60)
    print("✅ TaxonomyBuilder funcional — pronto para o comando 'map'!")
