# -*- coding: utf-8 -*-
"""
Doxoade Consult API Server
Servidor FastAPI para expor os dados catalogados do consult_systems 
de forma estruturada para Assistentes de IA e pipelines de Machine Learning.
"""
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from pathlib import Path
import logging

# Importação dos motores existentes do Doxoade
# (Ajuste os caminhos de importação conforme a estrutura real do seu projeto)
try:
    from .canonical_db import CanonicalDB
    from .relation_graph import RelationGraph
    from .consult_engine import ConsultEngine
except ImportError:
    # Fallback para desenvolvimento direto
    from canonical_db import CanonicalDB
    from relation_graph import RelationGraph
    from consult_engine import ConsultEngine

# Configuração de Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("doxoade_api")

# Inicialização da Aplicação
app = FastAPI(
    title="Doxoade Consult API",
    description="API estruturada para acesso programático à base de conhecimento, grafos de relação e introspecção de código do Doxoade.",
    version="1.0.0"
)

# ============================================================================
# MODELOS PYDANTIC (O "Contrato" para a IA)
# ============================================================================

class DocumentSnippet(BaseModel):
    path: str = Field(..., description="Identificador único ou caminho do documento")
    title: str = Field(..., description="Título ou resumo curto")
    snippet: str = Field(..., description="Trecho do conteúdo com os termos de busca destacados")
    score: Optional[float] = Field(None, description="Score de relevância da busca (se aplicável)")

class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: List[DocumentSnippet]
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadados da execução")

class DocumentResponse(BaseModel):
    path: str
    category: str
    title: str
    keywords: str
    content: str

class GraphRelation(BaseModel):
    target: str = Field(..., description="O termo ou documento relacionado")
    weight: float = Field(..., description="Peso estatístico ou similaridade (0.0 a 1.0 ou inteiro)")

class GraphResponse(BaseModel):
    source: str
    relations: List[GraphRelation]

class PythonResolveResponse(BaseModel):
    term: str
    found: bool
    docstring: Optional[str] = None
    source_code: Optional[str] = None
    error: Optional[str] = None

# ============================================================================
# EVENTOS DE CICLO DE VIDA (Startup)
# ============================================================================

@app.on_event("startup")
async def startup_event():
    logger.info("Inicializando motores do Doxoade Consult...")
    # Instancia os motores (eles gerenciam suas próprias conexões SQLite)
    app.state.db = CanonicalDB()
    app.state.graph = RelationGraph()
    app.state.engine = ConsultEngine()
    logger.info("Motores inicializados com sucesso.")

# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/health", tags=["Sistema"])
async def health_check():
    """Endpoint simples para verificar se a API está no ar."""
    return {"status": "healthy", "system": "Doxoade Consult API"}

@app.get("/api/v1/search", response_model=SearchResponse, tags=["Busca"])
async def search_documents(
    query: str = Query(..., description="Termo ou frase para busca full-text (FTS5)"),
    limit: int = Query(5, description="Número máximo de resultados", le=50),
    category: Optional[str] = Query(None, description="Filtrar por categoria específica")
):
    """
    Realiza busca textual avançada. Ideal para RAG (Retrieval-Augmented Generation).
    Retorna snippets com os termos de busca contextualizados.
    """
    logger.info(f"Busca recebida: query='{query}', limit={limit}, category={category}")
    
    # Nota: Ajuste a chamada para corresponder exatamente à assinatura do seu canonical_db.py
    raw_results = app.state.db.search(query, limit=limit)
    
    results = []
    for row in raw_results:
        # row é uma tupla: (path, title, snippet) conforme o canonical_db.py
        results.append(DocumentSnippet(
            path=row[0],
            title=row[1],
            snippet=row[2],
            score=None # Pode ser adicionado se o FTS5 retornar rank
        ))
        
    return SearchResponse(
        query=query,
        total_results=len(results),
        results=results,
        metadata={"engine": "SQLite FTS5", "category_filter": category}
    )

@app.get("/api/v1/document/{path:path}", response_model=DocumentResponse, tags=["Documentos"])
async def get_document(path: str):
    """
    Recupera o conteúdo completo de um documento específico pelo seu path/UID.
    Use este endpoint após identificar o path via /api/v1/search.
    """
    doc = app.state.db.get_document(path)
    if not doc:
        raise HTTPException(status_code=404, detail=f"Documento com path '{path}' não encontrado.")
    
    return DocumentResponse(**doc)

@app.get("/api/v1/graph/related-docs/{path:path}", response_model=GraphResponse, tags=["Grafo"])
async def get_related_docs(path: str, limit: int = Query(5, le=20)):
    """
    Retorna documentos estatisticamente similares (Similaridade Jaccard) ao documento fornecido.
    Excelente para recomendação de contexto adicional para a IA.
    """
    relations = app.state.graph.get_related_docs(path, limit=limit)
    formatted_relations = [GraphRelation(target=r[0], weight=r[1]) for r in relations]
    
    return GraphResponse(source=path, relations=formatted_relations)

@app.get("/api/v1/graph/related-terms/{term}", response_model=GraphResponse, tags=["Grafo"])
async def get_related_terms(term: str, limit: int = Query(10, le=30)):
    """
    Retorna termos que co-ocorrem frequentemente com o termo fornecido.
    Útil para expansão de query (Query Expansion) antes de uma busca.
    """
    relations = app.state.graph.get_related_terms(term, limit=limit)
    formatted_relations = [GraphRelation(target=r[0], weight=float(r[1])) for r in relations]
    
    return GraphResponse(source=term, relations=formatted_relations)

@app.get("/api/v1/python/resolve/{term:path}", response_model=PythonResolveResponse, tags=["Introspecção Python"])
async def resolve_python_object(term: str):
    """
    Introspecção dinâmica de objetos Python (módulos, classes, funções).
    Extrai docstrings e código-fonte em tempo real.
    """
    obj = app.state.engine.resolve_object(term)
    
    if not obj:
        return PythonResolveResponse(term=term, found=False, error="Objeto não encontrado ou não importável.")
    
    docstring = app.state.engine.get_docstring(obj)
    source = app.state.engine.get_source(obj)
    
    # Truncar source code muito grande para não estourar o contexto da IA
    if source and len(source) > 4000:
        source = source[:4000] + "\n\n# ... [código truncado para economizar contexto da IA] ..."

    return PythonResolveResponse(
        term=term,
        found=True,
        docstring=docstring,
        source_code=source
    )
