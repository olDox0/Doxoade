# -*- coding: utf-8 -*-
"""
Doxoade Consult Local API
Interface leve e direta para acesso programático à base de conhecimento, 
grafos e introspecção, otimizada para pipelines de Machine Learning e Agentes.
"""
from __future__ import annotations
import sys
import logging
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any, Iterator
from pathlib import Path

# ============================================================================
# IMPORTAÇÃO ROBUSTA (Funciona tanto como módulo quanto como script)
# ============================================================================

try:
    # Tentativa 1: Import relativo (quando usado como módulo dentro do pacote)
    from ..commands.consult_systems.canonical_db import CanonicalDB
    from ..commands.consult_systems.relation_graph import RelationGraph
    from ..commands.consult_systems.consult_engine import ConsultEngine
except ImportError:
    try:
        # Tentativa 2: Import absoluto (quando o pacote está no PYTHONPATH)
        from doxoade.commands.consult_systems.canonical_db import CanonicalDB
        from doxoade.commands.consult_systems.relation_graph import RelationGraph
        from doxoade.commands.consult_systems.consult_engine import ConsultEngine
    except ImportError:
        # Tentativa 3: Adicionar caminho manualmente (fallback para execução direta)
        _current_file = Path(__file__).resolve()
        _project_root = _current_file.parent.parent.parent  # Volta 3 níveis: API -> doxoade -> raiz
        _consult_path = _project_root / "doxoade" / "commands" / "consult_systems"
        
        if _consult_path.exists() and str(_consult_path) not in sys.path:
            sys.path.insert(0, str(_consult_path))
        
        from canonical_db import CanonicalDB
        from relation_graph import RelationGraph
        from consult_engine import ConsultEngine

logger = logging.getLogger("doxoade.api")

# ============================================================================
# CONTRATOS DE DADOS (Dataclasses para fácil conversão a dict/JSON/Pandas)
# ============================================================================

@dataclass
class DocumentSnippet:
    path: str
    title: str
    snippet: str

@dataclass
class DocumentFull:
    path: str
    uid: str
    category: str
    title: str
    keywords: str
    content: str

@dataclass
class RelationResult:
    target: str
    weight: float

@dataclass
class PythonObjectResult:
    term: str
    found: bool
    docstring: Optional[str] = None
    source_code: Optional[str] = None
    error: Optional[str] = None

# ============================================================================
# API LOCAL (Singleton ou Instanciável)
# ============================================================================

class DoxoadeConsultAPI:
    """
    API local leve para interação com os sistemas de consulta do Doxoade.
    Projetada para ser instanciada uma vez e reutilizada em loops de ML.
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        logger.info("Inicializando DoxoadeConsultAPI...")
        self.db = CanonicalDB(db_path)
        self.graph = RelationGraph()
        self.engine = ConsultEngine()
        logger.info("Motores (DB, Graph, Engine) prontos.")

    # ------------------------------------------------------------------------
    # 1. BUSCA E RECUPERAÇÃO (Base para RAG e Contexto)
    # ------------------------------------------------------------------------

    def search(self, query: str, limit: int = 5) -> List[DocumentSnippet]:
        """Busca textual FTS5. Retorna snippets para avaliação rápida de relevância."""
        raw_results = self.db.search(query, limit=limit)
        return [DocumentSnippet(path=r[0], title=r[1], snippet=r[2]) for r in raw_results]

    def get_document(self, path: str) -> Optional[DocumentFull]:
        """Recuperação direta O(1) via B-Tree. Ideal para fetch de contexto completo."""
        doc = self.db.get_document(path)
        if doc:
            return DocumentFull(**doc)
        return None

    # ------------------------------------------------------------------------
    # 2. GRAFO DE CONHECIMENTO (Recomendação e Expansão)
    # ------------------------------------------------------------------------

    def get_related_terms(self, term: str, limit: int = 10) -> List[RelationResult]:
        """Expansão de query baseada em co-ocorrência estatística."""
        raw = self.graph.get_related_terms(term, limit=limit)
        return [RelationResult(target=r[0], weight=float(r[1])) for r in raw]

    def get_related_docs(self, path: str, limit: int = 5) -> List[RelationResult]:
        """Documentos similares baseados em similaridade Jaccard."""
        raw = self.graph.get_related_docs(path, limit=limit)
        return [RelationResult(target=r[0], weight=float(r[1])) for r in raw]

    # ------------------------------------------------------------------------
    # 3. INTROSPECÇÃO DINÂMICA (Para Agentes de Código/Python)
    # ------------------------------------------------------------------------

    def resolve_python(self, term: str, max_source_len: int = 4000) -> PythonObjectResult:
        """Introspecção de módulos/funções Python em tempo real."""
        obj = self.engine.resolve_object(term)
        if not obj:
            return PythonObjectResult(term=term, found=False, error="Objeto não encontrado.")
        
        source = self.engine.get_source(obj)
        if source and len(source) > max_source_len:
            source = source[:max_source_len] + "\n\n# ... [TRUNCADO PARA ECONOMIA DE CONTEXTO] ..."

        return PythonObjectResult(
            term=term,
            found=True,
            docstring=self.engine.get_docstring(obj),
            source_code=source
        )

    # ------------------------------------------------------------------------
    # 4. RECURSOS AVANÇADOS PARA MACHINE LEARNING
    # ------------------------------------------------------------------------

    def batch_search(self, queries: List[str], limit: int = 5) -> Dict[str, List[DocumentSnippet]]:
        """
        Executa múltiplas pesquisas em sequência. 
        Útil para construir datasets de treino ou avaliar múltiplas hipóteses de uma vez.
        """
        results = {}
        for q in queries:
            results[q] = self.search(q, limit=limit)
        return results

    def export_corpus_iterator(self, category: Optional[str] = None) -> Iterator[DocumentFull]:
        """
        Iterador de baixa memória para exportar todo o corpus (ou por categoria).
        Ideal para treinamento de modelos (Fine-tuning) ou criação de embeddings em lote,
        sem carregar todo o banco de dados na RAM de uma vez.
        """
        conn = self.db.get_connection(bulk=False)
        cursor = conn.cursor()
        
        if category:
            cursor.execute("SELECT path FROM docs WHERE category = ?;", (category,))
        else:
            cursor.execute("SELECT path FROM docs;")
            
        for (path,) in cursor.fetchall():
            doc = self.get_document(path)
            if doc:
                yield doc
        conn.close()

    def to_dict(self, obj: Any) -> dict:
        """Helper para converter dataclasses em dicionários puros (para JSON/Pandas)."""
        return asdict(obj)


# ============================================================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov §3.1.9.1)
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] Iniciando verificação da DoxoadeConsultAPI...")
    print("=" * 70)
    
    # Inicialização
    print("\n[TESTE 1] Inicialização da API")
    try:
        api = DoxoadeConsultAPI()
        print("[OK] API inicializada com sucesso")
    except Exception as e:
        print(f"[ER] Falha na inicialização: {e}")
        exit(1)
    
    # Teste de busca textual
    print("\n[TESTE 2] Busca textual (search)")
    try:
        results = api.search("python decorator", limit=3)
        assert isinstance(results, list), "Resultado deve ser uma lista"
        if len(results) > 0:
            assert hasattr(results[0], 'path'), "DocumentSnippet deve ter 'path'"
            assert hasattr(results[0], 'title'), "DocumentSnippet deve ter 'title'"
            assert hasattr(results[0], 'snippet'), "DocumentSnippet deve ter 'snippet'"
            print(f"[OK] Busca retornou {len(results)} resultados")
        else:
            print("[OK] Busca retornou lista vazia (base pode estar vazia)")
    except Exception as e:
        print(f"[ER] Falha na busca: {e}")
    
    # Teste de recuperação de documento
    print("\n[TESTE 3] Recuperação de documento completo (get_document)")
    try:
        search_results = api.search("python", limit=1)
        if len(search_results) > 0:
            doc_path = search_results[0].path
            doc = api.get_document(doc_path)
            assert doc is not None, "Documento não deveria ser None"
            assert hasattr(doc, 'uid'), "DocumentFull deve ter 'uid'"
            assert hasattr(doc, 'path'), "DocumentFull deve ter 'path'"
            assert hasattr(doc, 'content'), "DocumentFull deve ter 'content'"
            print(f"[OK] Documento recuperado: {doc.title[:50]}...")
        else:
            print("[OK] Base vazia, pulando teste de documento completo")
    except Exception as e:
        print(f"[ER] Falha na recuperação: {e}")
    
    # Teste de documento inexistente
    print("\n[TESTE 4] Documento inexistente (None esperado)")
    try:
        doc = api.get_document("path/inexistente/que/nao/existe")
        assert doc is None, "Documento inexistente deve retornar None"
        print("[OK] Retornou None corretamente para documento inexistente")
    except Exception as e:
        print(f"[ER] Falha inesperada: {e}")
    
    # Teste de grafo de termos relacionados
    print("\n[TESTE 5] Grafo de termos relacionados (get_related_terms)")
    try:
        terms = api.get_related_terms("python", limit=5)
        assert isinstance(terms, list), "Resultado deve ser uma lista"
        if len(terms) > 0:
            assert hasattr(terms[0], 'target'), "RelationResult deve ter 'target'"
            assert hasattr(terms[0], 'weight'), "RelationResult deve ter 'weight'"
            print(f"[OK] Grafo retornou {len(terms)} termos relacionados")
        else:
            print("[OK] Grafo retornou lista vazia (grafo pode não estar construído)")
    except Exception as e:
        print(f"[ER] Falha no grafo de termos: {e}")
    
    # Teste de grafo de documentos relacionados
    print("\n[TESTE 6] Grafo de documentos relacionados (get_related_docs)")
    try:
        search_results = api.search("python", limit=1)
        if len(search_results) > 0:
            doc_path = search_results[0].path
            related = api.get_related_docs(doc_path, limit=3)
            assert isinstance(related, list), "Resultado deve ser uma lista"
            print(f"[OK] Grafo retornou {len(related)} documentos relacionados")
        else:
            print("[OK] Base vazia, pulando teste de documentos relacionados")
    except Exception as e:
        print(f"[ER] Falha no grafo de documentos: {e}")
    
    # Teste de introspecção Python
    print("\n[TESTE 7] Introspecção Python (resolve_python)")
    try:
        result = api.resolve_python("os.path.join")
        assert hasattr(result, 'found'), "PythonObjectResult deve ter 'found'"
        assert result.found == True, "os.path.join deveria ser encontrado"
        assert result.docstring is not None, "Deveria ter docstring"
        print(f"[OK] Objeto Python resolvido: {result.term}")
    except Exception as e:
        print(f"[ER] Falha na introspecção: {e}")
    
    # Teste de introspecção com objeto inexistente
    print("\n[TESTE 8] Introspecção de objeto inexistente")
    try:
        result = api.resolve_python("modulo.que.nao.existe.xyz")
        assert result.found == False, "Objeto inexistente deve ter found=False"
        assert result.error is not None, "Deveria ter mensagem de erro"
        print("[OK] Retornou erro corretamente para objeto inexistente")
    except Exception as e:
        print(f"[ER] Falha inesperada: {e}")
    
    # Teste de batch search
    print("\n[TESTE 9] Busca em lote (batch_search)")
    try:
        queries = ["python decorator", "python class", "python function"]
        batch_results = api.batch_search(queries, limit=2)
        assert isinstance(batch_results, dict), "Resultado deve ser um dicionário"
        assert len(batch_results) == 3, "Deveria ter 3 chaves"
        for q in queries:
            assert q in batch_results, f"Query '{q}' deveria estar nos resultados"
            assert isinstance(batch_results[q], list), f"Resultados de '{q}' devem ser lista"
        print(f"[OK] Batch search processou {len(batch_results)} queries")
    except Exception as e:
        print(f"[ER] Falha no batch search: {e}")
    
    # Teste de export iterator (limitado)
    print("\n[TESTE 10] Iterador de exportação (limitado a 3 documentos)")
    try:
        count = 0
        for doc in api.export_corpus_iterator():
            assert hasattr(doc, 'path'), "Documento deve ter 'path'"
            assert hasattr(doc, 'content'), "Documento deve ter 'content'"
            count += 1
            if count >= 3:
                break
        
        if count > 0:
            print(f"[OK] Iterador funcionou, processou {count} documentos")
        else:
            print("[OK] Base vazia, iterador retornou vazio")
    except Exception as e:
        print(f"[ER] Falha no iterador: {e}")
    
    # Teste de conversão para dict
    print("\n[TESTE 11] Conversão para dicionário (to_dict)")
    try:
        search_results = api.search("python", limit=1)
        if len(search_results) > 0:
            doc = api.get_document(search_results[0].path)
            if doc:
                doc_dict = api.to_dict(doc)
                assert isinstance(doc_dict, dict), "to_dict deve retornar um dicionário"
                assert 'path' in doc_dict, "Dicionário deve ter chave 'path'"
                assert 'content' in doc_dict, "Dicionário deve ter chave 'content'"
                print("[OK] Conversão para dict funcionou")
        else:
            print("[OK] Base vazia, pulando teste de to_dict")
    except Exception as e:
        print(f"[ER] Falha na conversão: {e}")
    
    print("\n" + "=" * 70)
    print("[TESTE] Verificação concluída!")
    print("=" * 70)
