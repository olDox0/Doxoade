# -*- coding: utf-8 -*-
"""
Relation Graph — Motor de grafo de co-ocorrência e similaridade entre documentos.

Este módulo constrói um grafo de relações entre termos e documentos baseado em:
1. Co-ocorrência de termos (quantas vezes aparecem juntos no mesmo documento)
2. Similaridade Jaccard entre documentos (interseção/união de keywords)

Princípio fundamental: 100% estatístico, ZERO IA, ZERO dependências externas.
Apenas SQLite + estruturas de dados nativas do Python.

Fase 2 do Consult 2.0 — Algoritmo de Suporte (Grafo de Relações)

Schema do banco do grafo (~/.doxoade/consult_graph.db):
    term_cooccurrence(term_a TEXT, term_b TEXT, weight INTEGER)
    doc_similarity(path_a TEXT, path_b TEXT, similarity REAL)
    term_freq(term TEXT, freq INTEGER)
"""
from __future__ import annotations
import os
import sys
import json
import sqlite3
from collections import defaultdict, Counter
from typing import List, Dict, Tuple, Set, Optional, Iterable
from pathlib import Path

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

# Termos genéricos demais para serem discriminativos (stopwords de domínio)
DOMAIN_STOPWORDS: Set[str] = {
    'python', 'c', 'git', 'github', 'dia', 'capítulo', 'chapter', 'day',
    'fonte', 'docs', 'doc', 'html', 'md', 'index', 'readme', 'www',
    'http', 'https', 'com', 'org', 'the', 'and', 'for', 'with',
}


class RelationGraph:
    """
    Motor de grafo de relações entre termos e documentos.

    Constrói e consulta um grafo de co-ocorrência e similaridade
    para enriquecer resultados de busca com documentos relacionados.

    Exemplo:
        >>> graph = RelationGraph()
        >>> graph.build_from_docs_db()
        >>> related = graph.get_related_docs("python/peps/pep_0318", limit=5)
        >>> terms = graph.get_related_terms("decorator", limit=10)

    Attributes:
        db_path: Caminho para o banco SQLite do grafo.
        docs_db_path: Caminho para o banco FTS5 principal (fonte dos docs).
    """

    def __init__(self, db_path: Optional[Path] = None,
                 docs_db_path: Optional[Path] = None):
        """
        Inicializa o RelationGraph.

        Args:
            db_path: Caminho para o banco de dados do grafo.
                    Se None, usa ~/.doxoade/consult_graph.db
            docs_db_path: Caminho para o banco FTS5 principal.
                    Se None, usa ~/.doxoade/consult_docs_fts5.db
        """
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_graph.db")
        self.docs_db_path = docs_db_path or (
            Path.home() / ".doxoade" / "consult_docs_fts5.db"
        )
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    # ========================================================================
    # CONSTRUÇÃO DO GRAFO
    # ========================================================================

    def build_from_docs_db(self,
                           min_similarity: float = 0.12,
                           max_terms_per_doc: int = 40,
                           max_df_ratio: float = 0.25,
                           max_cooc_pairs: int = 30000,
                           max_sim_pairs: int = 60000) -> Dict[str, int]:
        """
        Constrói o grafo completo lendo todos os documentos do banco FTS5.

        Args:
            min_similarity: Limiar mínimo de Jaccard para salvar um par.
            max_terms_per_doc: Máximo de termos considerados por documento.
            max_df_ratio: Termos presentes em mais que esta fração dos docs
                          são descartados (pouco discriminativos).
            max_cooc_pairs: Máximo de pares de co-ocorrência persistidos.
            max_sim_pairs: Máximo de pares de similaridade persistidos.

        Returns:
            Dicionário com estatísticas do build.
        """
        if not self.docs_db_path.exists():
            raise FileNotFoundError(
                f"Banco de documentos não encontrado: {self.docs_db_path}"
            )

        # 1. Carrega documentos como {path: set(termos)}
        docs_terms = self._load_docs_terms(max_terms_per_doc)
        num_docs = len(docs_terms)
        if num_docs == 0:
            return {"docs": 0, "cooc_pairs": 0, "sim_pairs": 0, "terms": 0}

        # 2. Constrói índice invertido e filtra por document frequency
        inverted, term_freq = self._build_inverted_index(
            docs_terms, max_df_ratio, num_docs
        )

        # 3. Calcula co-ocorrência de termos
        cooc = self._calculate_cooccurrence(docs_terms, inverted)

        # 4. Calcula similaridade Jaccard entre documentos
        similarities = self._calculate_all_jaccard(
            docs_terms, inverted, min_similarity
        )

        # 5. Persiste tudo no banco do grafo
        self._persist(cooc, similarities, term_freq,
                      max_cooc_pairs, max_sim_pairs)

        return {
            "docs": num_docs,
            "terms": len(term_freq),
            "cooc_pairs": min(len(cooc), max_cooc_pairs),
            "sim_pairs": min(len(similarities), max_sim_pairs),
        }

    def build_from_records(self, records: Iterable[Dict],
                           min_similarity: float = 0.12,
                           max_terms_per_doc: int = 40,
                           max_df_ratio: float = 0.25) -> Dict[str, int]:
        """
        Constrói o grafo a partir de registros injetados (útil para testes).

        Args:
            records: Iterável de dicts com keys 'path' e 'terms' (lista).
            min_similarity: Limiar mínimo de Jaccard.
            max_terms_per_doc: Máximo de termos por documento.
            max_df_ratio: Fração máxima de document frequency.

        Returns:
            Dicionário com estatísticas do build.
        """
        docs_terms: Dict[str, Set[str]] = {}
        for rec in records:
            path = rec.get("path", "")
            terms = set(rec.get("terms", []))
            if path and terms:
                docs_terms[path] = set(list(terms)[:max_terms_per_doc])

        num_docs = len(docs_terms)
        if num_docs == 0:
            return {"docs": 0, "cooc_pairs": 0, "sim_pairs": 0, "terms": 0}

        inverted, term_freq = self._build_inverted_index(
            docs_terms, max_df_ratio, num_docs
        )
        cooc = self._calculate_cooccurrence(docs_terms, inverted)
        similarities = self._calculate_all_jaccard(
            docs_terms, inverted, min_similarity
        )
        self._persist(cooc, similarities, term_freq, 30000, 60000)

        return {
            "docs": num_docs,
            "terms": len(term_freq),
            "cooc_pairs": len(cooc),
            "sim_pairs": len(similarities),
        }

    # ========================================================================
    # CONSULTAS
    # ========================================================================

    def get_related_terms(self, term: str, limit: int = 10) -> List[Tuple[str, int]]:
        """
        Retorna termos relacionados a um termo específico (co-ocorrência).

        Args:
            term: Termo de busca.
            limit: Número máximo de termos relacionados.

        Returns:
            Lista de tuplas (termo_relacionado, peso), ordenada por peso.
        """
        term = self._normalize(term)
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT term_b, weight FROM term_cooccurrence
                WHERE term_a = ?
                UNION ALL
                SELECT term_a, weight FROM term_cooccurrence
                WHERE term_b = ?
                """,
                (term, term),
            )
            rows = cursor.fetchall()
        except sqlite3.OperationalError:
            return []
        finally:
            conn.close()

        # Agrega pesos (caso o termo apareça nos dois lados)
        agg: Dict[str, int] = {}
        for t, w in rows:
            agg[t] = agg.get(t, 0) + w
        ranked = sorted(agg.items(), key=lambda x: x[1], reverse=True)
        return ranked[:limit]

    def get_related_docs(self, path: str, limit: int = 5) -> List[Tuple[str, float]]:
        """
        Retorna documentos similares a um documento específico (Jaccard).

        Args:
            path: Path do documento de referência.
            limit: Número máximo de documentos relacionados.

        Returns:
            Lista de tuplas (path_relacionado, similaridade).
        """
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT path_b, similarity FROM doc_similarity
                WHERE path_a = ?
                UNION ALL
                SELECT path_a, similarity FROM doc_similarity
                WHERE path_b = ?
                ORDER BY similarity DESC
                LIMIT ?
                """,
                (path, path, limit),
            )
            return cursor.fetchall()
        except sqlite3.OperationalError:
            return []
        finally:
            conn.close()

    def get_top_terms(self, limit: int = 500) -> List[Tuple[str, int]]:
        """
        Retorna os termos mais frequentes do corpus.

        Args:
            limit: Número máximo de termos.

        Returns:
            Lista de tuplas (termo, frequência), ordenada por frequência.
        """
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT term, freq FROM term_freq ORDER BY freq DESC LIMIT ?",
                (limit,),
            )
            return cursor.fetchall()
        except sqlite3.OperationalError:
            return []
        finally:
            conn.close()

    def is_built(self) -> bool:
        """Verifica se o grafo já foi construído."""
        if not self.db_path.exists():
            return False
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM term_cooccurrence;")
            return cursor.fetchone()[0] > 0
        except sqlite3.OperationalError:
            return False
        finally:
            conn.close()

    # ========================================================================
    # MÉTODOS INTERNOS
    # ========================================================================

    def _connect(self) -> sqlite3.Connection:
        """Abre conexão com o banco do grafo."""
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.execute("PRAGMA journal_mode = WAL;")
        return conn

    def _load_docs_terms(self, max_terms_per_doc: int) -> Dict[str, Set[str]]:
        """Carrega {path: set(termos)} do banco FTS5 principal."""
        conn = sqlite3.connect(str(self.docs_db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            # Tenta usar tags (Fase 1) + keywords; se tags não existir, usa só keywords
            cursor.execute("PRAGMA table_info(docs);")
            cols = {row[1] for row in cursor.fetchall()}
            has_tags = "tags" in cols

            if has_tags:
                cursor.execute("SELECT path, keywords, tags FROM docs;")
            else:
                cursor.execute("SELECT path, keywords, NULL FROM docs;")

            docs_terms: Dict[str, Set[str]] = {}
            for path, keywords, tags in cursor.fetchall():
                terms = self._extract_terms(keywords, tags)
                if terms:
                    docs_terms[path] = set(list(terms)[:max_terms_per_doc])
            return docs_terms
        finally:
            conn.close()

    @staticmethod
    def _extract_terms(keywords: Optional[str], tags: Optional[str]) -> Set[str]:
        """Extrai conjunto de termos normalizados de keywords + tags."""
        terms: Set[str] = set()
        if keywords:
            for w in keywords.lower().split():
                w = w.strip()
                if len(w) >= 2 and w not in DOMAIN_STOPWORDS:
                    terms.add(w)
        if tags:
            try:
                tag_list = json.loads(tags)
                if isinstance(tag_list, list):
                    for t in tag_list:
                        t_norm = RelationGraph._normalize(str(t))
                        if len(t_norm) >= 2 and t_norm not in DOMAIN_STOPWORDS:
                            terms.add(t_norm)
            except (json.JSONDecodeError, TypeError):
                pass
        return terms

    @staticmethod
    def _normalize(term: str) -> str:
        """Normaliza um termo (lowercase, espaços/barras → underscore)."""
        term = term.lower().strip()
        term = term.replace("/", "_").replace(" ", "_").replace("-", "_")
        return "".join(c for c in term if c.isalnum() or c == "_")

    def _build_inverted_index(self, docs_terms: Dict[str, Set[str]],
                              max_df_ratio: float,
                              num_docs: int) -> Tuple[Dict[str, List[str]], Counter]:
        """
        Constrói índice invertido {termo: [paths]} filtrando termos
        muito frequentes (pouco discriminativos) e muito raros.

        Returns:
            Tupla (inverted_index, term_freq).
        """
        term_freq: Counter = Counter()
        term_docs: Dict[str, List[str]] = defaultdict(list)

        for path, terms in docs_terms.items():
            for term in terms:
                term_freq[term] += 1
                term_docs[term].append(path)

        max_df = max(20, int(max_df_ratio * num_docs))
        inverted: Dict[str, List[str]] = {}
        for term, paths in term_docs.items():
            # Descarta termos em 1 doc só (sem poder de relação) e onipresentes
            if 2 <= len(paths) <= max_df:
                inverted[term] = paths

        return inverted, term_freq

    def _calculate_cooccurrence(self, docs_terms: Dict[str, Set[str]],
                                inverted: Dict[str, List[str]]) -> Counter:
        """
        Calcula co-ocorrência: para cada documento, cada par de termos
        (presentes no índice invertido) incrementa o contador do par.
        """
        valid_terms = set(inverted.keys())
        cooc: Counter = Counter()

        for terms in docs_terms.values():
            # Mantém apenas termos válidos (filtrados) e ordena para par canônico
            filtered = sorted(t for t in terms if t in valid_terms)
            n = len(filtered)
            for i in range(n):
                for j in range(i + 1, n):
                    cooc[(filtered[i], filtered[j])] += 1

        return cooc

    def _calculate_all_jaccard(self, docs_terms: Dict[str, Set[str]],
                               inverted: Dict[str, List[str]],
                               min_similarity: float) -> Dict[Tuple[str, str], float]:
        """
        Calcula similaridade Jaccard entre documentos usando índice invertido.

        Otimização: só compara pares de documentos que compartilham ao menos
        um termo (via contagem de interseção no índice invertido).
        """
        # Conta interseção: quantos termos em comum cada par de docs tem
        intersection: Counter = Counter()
        for paths in inverted.values():
            n = len(paths)
            for i in range(n):
                for j in range(i + 1, n):
                    pa, pb = paths[i], paths[j]
                    key = (pa, pb) if pa < pb else (pb, pa)
                    intersection[key] += 1

        # Calcula Jaccard = |A ∩ B| / |A ∪ B|
        similarities: Dict[Tuple[str, str], float] = {}
        for (pa, pb), inter in intersection.items():
            size_a = len(docs_terms[pa])
            size_b = len(docs_terms[pb])
            union = size_a + size_b - inter
            if union > 0:
                sim = inter / union
                if sim >= min_similarity:
                    similarities[(pa, pb)] = round(sim, 4)

        return similarities

    def _persist(self, cooc: Counter,
                 similarities: Dict[Tuple[str, str], float],
                 term_freq: Counter,
                 max_cooc_pairs: int, max_sim_pairs: int) -> None:
        """Persiste o grafo no banco SQLite (reconstrói tabelas)."""
        conn = self._connect()
        try:
            conn.execute("PRAGMA synchronous = OFF;")
            conn.execute("BEGIN;")

            # Reconstrói schema
            conn.execute("DROP TABLE IF EXISTS term_cooccurrence;")
            conn.execute("DROP TABLE IF EXISTS doc_similarity;")
            conn.execute("DROP TABLE IF EXISTS term_freq;")

            conn.execute("""
                CREATE TABLE term_cooccurrence (
                    term_a TEXT NOT NULL,
                    term_b TEXT NOT NULL,
                    weight INTEGER NOT NULL,
                    PRIMARY KEY (term_a, term_b)
                );
            """)
            conn.execute("""
                CREATE TABLE doc_similarity (
                    path_a TEXT NOT NULL,
                    path_b TEXT NOT NULL,
                    similarity REAL NOT NULL,
                    PRIMARY KEY (path_a, path_b)
                );
            """)
            conn.execute("""
                CREATE TABLE term_freq (
                    term TEXT PRIMARY KEY,
                    freq INTEGER NOT NULL
                );
            """)

            # Co-ocorrência: apenas pares com weight >= 2, top N por peso
            top_cooc = [
                (a, b, w) for (a, b), w in cooc.most_common(max_cooc_pairs)
                if w >= 2
            ]
            conn.executemany(
                "INSERT INTO term_cooccurrence VALUES (?, ?, ?);", top_cooc
            )

            # Similaridade: top N por similaridade
            top_sim = sorted(
                similarities.items(), key=lambda x: x[1], reverse=True
            )[:max_sim_pairs]
            conn.executemany(
                "INSERT INTO doc_similarity VALUES (?, ?, ?);",
                [(a, b, s) for (a, b), s in top_sim],
            )

            # Frequência de termos (top 5000 para o WordTree)
            top_terms = term_freq.most_common(5000)
            conn.executemany(
                "INSERT INTO term_freq VALUES (?, ?);", top_terms
            )

            # Índices para consultas rápidas
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_cooc_a "
                "ON term_cooccurrence(term_a, weight DESC);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_cooc_b "
                "ON term_cooccurrence(term_b, weight DESC);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sim_a "
                "ON doc_similarity(path_a, similarity DESC);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sim_b "
                "ON doc_similarity(path_b, similarity DESC);"
            )

            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise
        finally:
            conn.close()


# ============================================================================
# TESTES STANDALONE (com dados sintéticos — não depende do banco real)
# ============================================================================

if __name__ == "__main__":
    import tempfile

    print("🕸️  RelationGraph — Implementação da Fase 2")
    print("=" * 60)

    # Usa um banco temporário para não tocar no banco real durante o teste
    with tempfile.TemporaryDirectory() as tmpdir:
        graph = RelationGraph(db_path=Path(tmpdir) / "test_graph.db")

        # Dados sintéticos: docs sobre temas Python
        test_records = [
            {"path": "python/async/intro",
             "terms": ["async", "asyncio", "coroutine", "await", "event_loop"]},
            {"path": "python/async/tasks",
             "terms": ["async", "asyncio", "task", "gather", "coroutine"]},
            {"path": "python/decorators/basic",
             "terms": ["decorator", "wrapper", "functools", "wraps"]},
            {"path": "python/decorators/advanced",
             "terms": ["decorator", "wrapper", "wraps", "closure"]},
            {"path": "python/generators/yield",
             "terms": ["generator", "yield", "iterator", "next"]},
        ]

        print("\n📊 Teste 1: Build com dados sintéticos")
        stats = graph.build_from_records(test_records, min_similarity=0.10)
        print(f"   Docs: {stats['docs']}")
        print(f"   Termos únicos: {stats['terms']}")
        print(f"   Pares co-ocorrência: {stats['cooc_pairs']}")
        print(f"   Pares similaridade: {stats['sim_pairs']}")

        print("\n📊 Teste 2: Termos relacionados a 'async'")
        related_terms = graph.get_related_terms("async", limit=5)
        for term, weight in related_terms:
            print(f"   • {term} (peso {weight})")

        print("\n📊 Teste 3: Documentos relacionados a 'python/async/intro'")
        related_docs = graph.get_related_docs("python/async/intro", limit=3)
        for path, sim in related_docs:
            print(f"   • {path} (Jaccard {sim:.3f})")

        print("\n📊 Teste 4: Top termos do corpus")
        top = graph.get_top_terms(8)
        print(f"   {top}")

        print("\n📊 Teste 5: is_built()")
        print(f"   Grafo construído: {graph.is_built()}")

    print("\n" + "=" * 60)
    print("✅ RelationGraph funcional — pronto para build no banco real!")
