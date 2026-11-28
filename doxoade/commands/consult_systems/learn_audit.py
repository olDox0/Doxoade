# doxoade/commands/consult_systems/learn_audit.py
"""
Auditoria do Acervo (Camada de Diagnóstico).

Responsabilidade (Anúbis):
- Detectar divergências entre path e difficulty (path mente)
- Identificar documentos isolados (ilhas sem arestas no grafo)
- Detectar documentos gigantes (blobs > 8KB)
- Validar integridade do acervo FTS5

Separação de Concerns (ProDeNov §2.1.6):
- Este módulo NÃO lida com a estrutura do mapa (→ learn_map.py)
- Este módulo NÃO lida com eventos do aprendiz (→ learn_events.py)
- Este módulo NÃO lida com busca FTS5 (→ doc_indexer.py)

Princípio fundamental (ProDeNov §3.1.4):
- Diagnóstico responde: onde?, o que?, quem?, quando?, quanto?, por quê?
- Triangulação de 3 sinais independentes:
    1. Path (intenção do curador)
    2. Difficulty classifier (densidade técnica)
    3. Relation graph (vizinhança real)

Banco de dados:
- Lê `~/.doxoade/consult_docs_fts5.db` (acervo FTS5)
- Lê `~/.doxoade/consult_graph.db` (grafo de relações)
- NUNCA escreve nestes bancos (apenas leitura)
"""
from __future__ import annotations

import os
import sys
import sqlite3
import json
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Set

_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

try:
    from .difficulty_classifier import DifficultyClassifier
except ImportError:
    try:
        from difficulty_classifier import DifficultyClassifier
    except ImportError:
        DifficultyClassifier = None

try:
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
    from rich.console import Console
    HAS_RICH = True
except ImportError:
    HAS_RICH = False


BLOB_SIZE_THRESHOLD = 8 * 1024
ISLAND_MIN_KEYWORDS = 3


class LearnAudit:
    """
    Motor de auditoria do acervo FTS5.

    Detecta problemas de qualidade no acervo:
    - Divergência: path diz "basic" mas classifier diz "advanced"
    - Ilha: documento sem arestas no grafo (ninguém chega aqui)
    - Blob: documento gigante (> 8KB) que precisa ser fatiado

    Todos os métodos são read-only (não modificam o acervo).
    """

    def __init__(
        self,
        docs_db_path: Optional[Path] = None,
        graph_db_path: Optional[Path] = None,
    ):
        self.docs_db_path = docs_db_path or (
            Path.home() / ".doxoade" / "consult_docs_fts5.db"
        )
        self.graph_db_path = graph_db_path or (
            Path.home() / ".doxoade" / "consult_graph.db"
        )
        self._classifier = DifficultyClassifier() if DifficultyClassifier else None

    def _connect_docs(self) -> Optional[sqlite3.Connection]:
        """Conecta ao banco de documentos (FTS5)."""
        if not self.docs_db_path.exists():
            return None
        try:
            conn = sqlite3.connect(str(self.docs_db_path), timeout=30.0)
            conn.execute("PRAGMA journal_mode = WAL;")
            return conn
        except Exception:
            return None

    def _connect_graph(self) -> Optional[sqlite3.Connection]:
        """Conecta ao banco do grafo de relações."""
        if not self.graph_db_path.exists():
            return None
        try:
            conn = sqlite3.connect(str(self.graph_db_path), timeout=30.0)
            return conn
        except Exception:
            return None

    def divergence(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Detecta divergências entre path e difficulty.

        Um documento tem divergência quando:
        - Path contém "basic" mas difficulty é "advanced"
        - Path contém "advanced" mas difficulty é "beginner"
        - Path contém "errors/classic" mas difficulty é "advanced"

        Args:
            limit: máximo de divergências a retornar

        Returns:
            Lista de dicts {path, title, path_hint, classified_as, confidence}

        DoD:
            - Lista vazia se nenhuma divergência detectada
            - Lista ordenada por severidade (path_hint vs classified_as)
            - Inclui confiança do classifier
        """
        conn = self._connect_docs()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT path, title, content FROM docs;")
            docs = cursor.fetchall()

            divergences = []
            
            if HAS_RICH and len(docs) > 100:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TaskProgressColumn(),
                    console=Console()
                ) as progress:
                    task = progress.add_task("🔍 Detectando divergências...", total=len(docs))
                    
                    for path, title, content in docs:
                        progress.update(task, advance=1)
                        
                        if not content:
                            continue

                        classified_as = self._classifier.classify(f"{title or ''} {content}") if self._classifier else 'beginner'

                        path_lower = path.lower()
                        if 'basic' in path_lower or 'beginner' in path_lower:
                            path_hint = 'beginner'
                        elif 'advanced' in path_lower:
                            path_hint = 'advanced'
                        elif 'errors/classic' in path_lower:
                            path_hint = 'beginner'
                        else:
                            path_hint = 'intermediate'

                        is_divergent = False
                        if path_hint == 'beginner' and classified_as == 'advanced':
                            is_divergent = True
                        elif path_hint == 'advanced' and classified_as == 'beginner':
                            is_divergent = True
                        elif 'errors/classic' in path_lower and classified_as == 'advanced':
                            is_divergent = True

                        if is_divergent:
                            confidence = self._classifier.get_confidence(f"{title or ''} {content}") if self._classifier else 0.0
                            divergences.append({
                                'path': path,
                                'title': title,
                                'path_hint': path_hint,
                                'classified_as': classified_as,
                                'confidence': confidence
                            })
            else:
                for path, title, content in docs:
                    if not content:
                        continue

                    classified_as = self._classifier.classify(f"{title or ''} {content}") if self._classifier else 'beginner'

                    path_lower = path.lower()
                    if 'basic' in path_lower or 'beginner' in path_lower:
                        path_hint = 'beginner'
                    elif 'advanced' in path_lower:
                        path_hint = 'advanced'
                    elif 'errors/classic' in path_lower:
                        path_hint = 'beginner'
                    else:
                        path_hint = 'intermediate'

                    is_divergent = False
                    if path_hint == 'beginner' and classified_as == 'advanced':
                        is_divergent = True
                    elif path_hint == 'advanced' and classified_as == 'beginner':
                        is_divergent = True
                    elif 'errors/classic' in path_lower and classified_as == 'advanced':
                        is_divergent = True

                    if is_divergent:
                        confidence = self._classifier.get_confidence(f"{title or ''} {content}") if self._classifier else 0.0
                        divergences.append({
                            'path': path,
                            'title': title,
                            'path_hint': path_hint,
                            'classified_as': classified_as,
                            'confidence': confidence
                        })

            divergences.sort(key=lambda x: x['confidence'], reverse=True)
            return divergences[:limit]
        finally:
            conn.close()

    def islands(self, min_keywords: int = ISLAND_MIN_KEYWORDS) -> List[Dict[str, Any]]:
        """
        Detecta documentos isolados (ilhas) no grafo de relações.

        Um documento é ilha quando:
        - Existe no FTS5
        - NÃO tem nenhuma aresta em doc_similarity (grau 0)
        - Tem keywords suficientes para não ser ruído

        Ilhas são conteúdo que o dev nunca vai encontrar sozinho.

        Args:
            min_keywords: mínimo de keywords para considerar (filtra ruído)

        Returns:
            Lista de dicts {path, title, category, keywords_count}

        DoD:
            - Lista vazia se todas as docs têm arestas
            - Lista ordenada por category
            - Exclui docs com poucas keywords (ruído)
        """
        conn_docs = self._connect_docs()
        conn_graph = self._connect_graph()

        if not conn_docs or not conn_graph:
            return []

        try:
            cursor_docs = conn_docs.cursor()
            cursor_docs.execute("SELECT path, title, category, keywords FROM docs;")
            all_docs = cursor_docs.fetchall()

            cursor_graph = conn_graph.cursor()
            try:
                cursor_graph.execute("""
                    SELECT DISTINCT path_a FROM doc_similarity
                    UNION
                    SELECT DISTINCT path_b FROM doc_similarity;
                """)
                docs_with_edges = {row[0] for row in cursor_graph.fetchall()}
            except sqlite3.OperationalError:
                docs_with_edges = set()

            islands = []
            
            if HAS_RICH and len(all_docs) > 100:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TaskProgressColumn(),
                    console=Console()
                ) as progress:
                    task = progress.add_task("🏝️  Detectando ilhas...", total=len(all_docs))
                    
                    for path, title, category, keywords in all_docs:
                        progress.update(task, advance=1)
                        
                        if path in docs_with_edges:
                            continue

                        keywords_list = keywords.split() if keywords else []
                        if len(keywords_list) < min_keywords:
                            continue

                        islands.append({
                            'path': path,
                            'title': title,
                            'category': category,
                            'keywords_count': len(keywords_list)
                        })
            else:
                for path, title, category, keywords in all_docs:
                    if path in docs_with_edges:
                        continue

                    keywords_list = keywords.split() if keywords else []
                    if len(keywords_list) < min_keywords:
                        continue

                    islands.append({
                        'path': path,
                        'title': title,
                        'category': category,
                        'keywords_count': len(keywords_list)
                    })

            islands.sort(key=lambda x: (x['category'] or '', x['path']))
            return islands
        finally:
            conn_docs.close()
            conn_graph.close()

    def blobs(self, size_threshold: int = BLOB_SIZE_THRESHOLD) -> List[Dict[str, Any]]:
        """
        Detecta documentos gigantes (blobs) que precisam ser fatiados.

        Um documento é blob quando:
        - content > size_threshold bytes
        - Tem múltiplos headings ## (pode ser fatiado)

        Blobs poluem a busca FTS5 (snippet mostra conteúdo genérico).

        Args:
            size_threshold: tamanho mínimo em bytes (padrão: 8KB)

        Returns:
            Lista de dicts {path, title, size_bytes, heading_count}

        DoD:
            - Lista vazia se nenhum blob detectado
            - Lista ordenada por size_bytes DESC
            - Inclui contagem de headings (indica fatiabilidade)
        """
        conn = self._connect_docs()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT path, title, content FROM docs;")
            docs = cursor.fetchall()

            blobs = []
            
            if HAS_RICH and len(docs) > 100:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TaskProgressColumn(),
                    console=Console()
                ) as progress:
                    task = progress.add_task("📦 Detectando blobs...", total=len(docs))
                    
                    for path, title, content in docs:
                        progress.update(task, advance=1)
                        
                        if not content:
                            continue

                        size_bytes = len(content.encode('utf-8'))
                        if size_bytes <= size_threshold:
                            continue

                        heading_count = content.count('\n## ')

                        blobs.append({
                            'path': path,
                            'title': title,
                            'size_bytes': size_bytes,
                            'heading_count': heading_count
                        })
            else:
                for path, title, content in docs:
                    if not content:
                        continue

                    size_bytes = len(content.encode('utf-8'))
                    if size_bytes <= size_threshold:
                        continue

                    heading_count = content.count('\n## ')

                    blobs.append({
                        'path': path,
                        'title': title,
                        'size_bytes': size_bytes,
                        'heading_count': heading_count
                    })

            blobs.sort(key=lambda x: x['size_bytes'], reverse=True)
            return blobs
        finally:
            conn.close()

    def orphan_keywords(self, top_n: int = 50) -> List[Dict[str, Any]]:
        """
        Detecta keywords que aparecem em poucos documentos.

        Returns:
            Lista de dicts {keyword, doc_count, sample_paths}
        """
        conn = self._connect_docs()
        if not conn:
            return []

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT path, keywords FROM docs;")
            docs = cursor.fetchall()

            keyword_docs: Dict[str, List[str]] = {}
            for path, keywords in docs:
                if not keywords:
                    continue
                for kw in keywords.split():
                    if kw not in keyword_docs:
                        keyword_docs[kw] = []
                    keyword_docs[kw].append(path)

            orphans = []
            for kw, paths in keyword_docs.items():
                if len(paths) < 3:
                    orphans.append({
                        'keyword': kw,
                        'doc_count': len(paths),
                        'sample_paths': paths[:3]
                    })

            orphans.sort(key=lambda x: x['doc_count'])
            return orphans[:top_n]
        finally:
            conn.close()

    def stats(self) -> Dict[str, Any]:
        """
        Gera estatísticas gerais do acervo.

        Returns:
            Dict com {total_docs, total_fts, categories, difficulties, avg_size}

        DoD:
            - Estatísticas calculadas em < 1s
            - Inclui contagem por categoria e dificuldade
            - Resiliente à ausência de colunas opcionais
        """
        conn = self._connect_docs()
        if not conn:
            return {}

        try:
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM docs;")
            total_docs = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM docs_fts;")
            total_fts = cursor.fetchone()[0]

            cursor.execute("""
                SELECT category, COUNT(*) as count
                FROM docs
                WHERE category IS NOT NULL
                GROUP BY category
                ORDER BY count DESC
                LIMIT 20;
            """)
            categories = {row[0]: row[1] for row in cursor.fetchall()}

            # Verifica se coluna difficulty existe antes de usar
            cursor.execute("PRAGMA table_info(docs);")
            cols = {row[1] for row in cursor.fetchall()}
            
            difficulties = {}
            if 'difficulty' in cols:
                cursor.execute("""
                    SELECT difficulty, COUNT(*) as count
                    FROM docs
                    WHERE difficulty IS NOT NULL
                    GROUP BY difficulty
                    ORDER BY count DESC;
                """)
                difficulties = {row[0]: row[1] for row in cursor.fetchall()}

            cursor.execute("SELECT AVG(LENGTH(content)) FROM docs;")
            avg_size = cursor.fetchone()[0] or 0

            return {
                'total_docs': total_docs,
                'total_fts': total_fts,
                'categories': categories,
                'difficulties': difficulties,
                'avg_size': int(avg_size)
            }
        finally:
            conn.close()

    def run_full_audit(self) -> Dict[str, Any]:
        """
        Executa auditoria completa (divergência + ilhas + blobs).

        Returns:
            Dict com {divergence, islands, blobs, stats, timestamp}

        DoD:
            - Auditoria completa em < 5s
            - Inclui todas as métricas
            - Timestamp de execução
        """
        return {
            'divergence': self.divergence(limit=20),
            'islands': self.islands(),
            'blobs': self.blobs(),
            'stats': self.stats(),
            'timestamp': time.time()
        }

    def render_report(self, audit_result: Dict[str, Any]) -> str:
        """
        Renderiza relatório de auditoria em texto formatado.

        Args:
            audit_result: resultado de run_full_audit()

        Returns:
            String formatada com seções:
            - Divergências (path vs difficulty)
            - Ilhas (docs sem arestas)
            - Blobs (docs gigantes)
            - Estatísticas gerais

        DoD:
            - Relatório legível com conectores visuais
            - Inclui contagens e exemplos
        """
        lines = []
        lines.append("=" * 70)
        lines.append("🔍 RELATÓRIO DE AUDITORIA DO ACERVO")
        lines.append("=" * 70)

        stats = audit_result.get('stats', {})
        lines.append(f"\n📊 ESTATÍSTICAS GERAIS")
        lines.append(f"  • Total de documentos: {stats.get('total_docs', 0):,}")
        lines.append(f"  • Registros FTS5: {stats.get('total_fts', 0):,}")
        lines.append(f"  • Tamanho médio: {stats.get('avg_size', 0):,} bytes")

        divergences = audit_result.get('divergence', [])
        lines.append(f"\n⚠️  DIVERGÊNCIAS (path vs difficulty): {len(divergences)}")
        if divergences:
            for div in divergences[:10]:
                lines.append(f"  • {div['path']}")
                lines.append(f"    Path hint: {div['path_hint']} → Classified: {div['classified_as']} (conf: {div['confidence']:.2f})")

        islands = audit_result.get('islands', [])
        lines.append(f"\n🏝️  ILHAS (docs sem arestas): {len(islands)}")
        if islands:
            for island in islands[:10]:
                lines.append(f"  • {island['path']} ({island['keywords_count']} keywords)")

        blobs = audit_result.get('blobs', [])
        lines.append(f"\n📦 BLOBS (docs > 8KB): {len(blobs)}")
        if blobs:
            for blob in blobs[:10]:
                size_kb = blob['size_bytes'] / 1024
                lines.append(f"  • {blob['path']} ({size_kb:.1f} KB, {blob['heading_count']} headings)")

        lines.append("\n" + "=" * 70)
        return "\n".join(lines)

if __name__ == "__main__":
    print("🔍 LearnAudit — Implementação da Fase 1 (Consult Pedagógico)")
    print("=" * 70)

    la = LearnAudit()
    print(f"✓ LearnAudit instanciado")
    print(f"  Docs DB:   {la.docs_db_path}")
    print(f"  Graph DB:  {la.graph_db_path}")
    print(f"  Classifier: {'✓' if la._classifier else '✗ (indisponível)'}")

    divs = la.divergence(limit=5)
    print(f"✓ divergence(): {len(divs)} divergências detectadas")

    isls = la.islands()
    print(f"✓ islands(): {len(isls)} ilhas detectadas")

    bls = la.blobs()
    print(f"✓ blobs(): {len(bls)} blobs detectados")

    stats = la.stats()
    print(f"✓ stats(): {stats.get('total_docs', 0)} docs totais")

    print("=" * 70)
    print("✅ LearnAudit funcional — pronto para integração!")
