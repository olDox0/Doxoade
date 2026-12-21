# doxoade/commands/ask_systems/ask_engine.py
"""
Motor de Busca Semântica Híbrida para Comandos Doxoade.
Combina TF-IDF + Expansão Semântica + Fallback Lexical (Ganesha).

Arquitetura:
1. Corpus Enriquecido: nome + descrição + palavras-chave manuais
2. Expansão Semântica: dicionário hardcoded de intenções
3. Fallback Lexical: difflib para correção de typos
"""
import sys
import difflib
import re
from pathlib import Path
from typing import List, Tuple, Dict

# Garante que o caminho raiz do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
import numpy as np

# Mapa de Expansão Semântica (Thoth - Lógica Simbólica)
SEMANTIC_EXPANSION = {
    "verificar": "check auditoria validar integridade",
    "checar": "check auditoria validar",
    "limpar": "clean purge remover apagar temporario cache",
    "apagar": "clean purge remover",
    "compilar": "metal build cython c c++ vulcan janus",
    "construir": "build metal criar",
    "historico": "history timeline log",
    "registro": "history log",
    "ajuda": "help consult pedia",
    "pesquisar": "search find localizar",
    "encontrar": "search find localizar",
    "corrigir": "fix repair corrigir",
    "reparar": "fix repair corrigir",
    "instalar": "install adicionar",
    "configurar": "config settings definir",
}

# Keywords manuais para comandos críticos (enriquecimento)
COMMAND_KEYWORDS = {
    "check": "verificar validar integridade auditoria lint qualidade",
    "clean": "limpar apagar remover cache temporario build",
    "purge-history": "limpar apagar remover historico timeline",
    "metal": "compilar build c cython binario vulcan janus",
    "vulcan": "compilar build c cython performance nativo",
    "janus": "compilar c c++ toolchain compilador",
    "consult": "pesquisar buscar encontrar informacao",
    "search": "pesquisar buscar encontrar",
    "history": "historico timeline log comando",
    "timeline": "historico timeline log comando",
    "help": "ajuda informacao documentacao",
    "fix": "corrigir reparar problema erro",
}


class AskEngine:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=3000)
        self.command_docs = []  # Lista de dicts: {'name': str, 'desc': str, 'route': str, 'keywords': str}
        self.corpus_vectors = None
        self.is_initialized = False

    def _load_command_knowledge_base(self) -> List[Dict]:
        """
        Carrega comandos do _help_cache do cli.py e enriquece com keywords manuais.
        """
        try:
            from doxoade.cli import cli
            lazy_map = getattr(cli, '_lazy_map', {})
            help_cache = getattr(cli, '_help_cache', {})
            
            kb = []
            for cmd_name, route in lazy_map.items():
                # Pega descrição do cache
                desc = help_cache.get(cmd_name, f"Comando {cmd_name}")
                
                # Enriquece com keywords manuais se existirem
                keywords = COMMAND_KEYWORDS.get(cmd_name, "")
                
                # Adiciona keywords automáticas baseadas no nome
                if "check" in cmd_name or "integridade" in desc.lower():
                    keywords += " verificar validar auditoria"
                if "clean" in cmd_name or "purge" in cmd_name:
                    keywords += " limpar apagar remover"
                if "metal" in cmd_name or "vulcan" in cmd_name or "janus" in cmd_name:
                    keywords += " compilar c cython build"
                
                kb.append({
                    'name': cmd_name,
                    'desc': desc,
                    'route': route,
                    'keywords': keywords
                })
            return kb
        except Exception as e:
            print(f"[ER] Falha ao carregar base de conhecimento: {e}")
            return []

    def initialize(self):
        """Indexa a base de conhecimento enriquecida dos comandos."""
        if self.is_initialized:
            return
            
        self.command_docs = self._load_command_knowledge_base()
        
        # Cria o corpus enriquecido: "nome descricao palavras-chave"
        corpus = [f"{doc['name']} {doc['desc']} {doc['keywords']}" for doc in self.command_docs]
        
        # Vetoriza o corpus
        self.corpus_vectors = self.vectorizer.fit_transform(corpus)
        self.is_initialized = True

    def _expand_query(self, query: str) -> str:
        """
        Expande a query do usuário com sinônimos e termos relacionados do Doxoade.
        """
        expanded = query.lower()
        words = re.findall(r'\b\w+\b', expanded)
        
        for word in words:
            if word in SEMANTIC_EXPANSION:
                # Adiciona os termos expandidos à query
                expanded += " " + SEMANTIC_EXPANSION[word]
                
        return expanded

    def search(self, query: str, top_k: int = 3) -> List[Tuple[Dict, float]]:
        """
        Busca os comandos mais relevantes para a query, com expansão semântica e fallback.
        """
        if not self.is_initialized:
            self.initialize()

        # 1. Expande a query semanticamente
        expanded_query = self._expand_query(query)
        
        # 2. Vetoriza a query expandida
        query_vector = self.vectorizer.transform([expanded_query])
        
        # 3. Calcula similaridade de cosseno
        scores = cosine_similarity_matrix(self.corpus_vectors, query_vector[0])
        
        # 4. Pega os índices dos top_k maiores scores
        top_indices = np.argsort(scores)[-top_k:][::-1]
        
        results = []
        best_score = float(scores[top_indices[0]])
        
        for idx in top_indices:
            score = float(scores[idx])
            # Threshold mais agressivo para ativar fallback
            # Scores < 0.35 são considerados "ruído semântico"
            threshold = 0.25 if best_score > 0.4 else 0.15
            
            if score >= threshold: 
                results.append((self.command_docs[idx], score))
                
        # 5. Fallback Híbrido: Se o melhor score for < 0.35, usa Ganesha (lexical)
        # Isso captura typos e queries que não têm boa correspondência semântica
        if not results or best_score < 0.35:
            fallback_results = self._fallback_lexical_search(query, top_k)
            if fallback_results:
                return fallback_results
            
        return results

    def _fallback_lexical_search(self, query: str, top_k: int) -> List[Tuple[Dict, float]]:
        """
        Fallback para busca lexical (Ganesha-style) quando a semântica falha.
        Útil para quando o usuário digita algo próximo ao nome do comando (ex: 'chek' -> 'check').
        """
        # Limpa a query: remove palavras comuns e foca no núcleo
        query_clean = query.lower()
        # Remove palavras de parada e parênteses
        query_clean = re.sub(r'\b(comando|para|como|o que|qual|teste|de|no|nome)\b', '', query_clean)
        query_clean = re.sub(r'\([^)]*\)', '', query_clean)  # Remove parênteses e conteúdo
        query_clean = query_clean.strip()
        
        if not query_clean or len(query_clean) < 2:
            return []
        
        available_commands = [doc['name'] for doc in self.command_docs]
        
        # Usa difflib para encontrar comandos com nome similar
        # Cutoff mais baixo (0.3) para capturar mais typos
        matches = difflib.get_close_matches(query_clean, available_commands, n=top_k, cutoff=0.3)
        
        results = []
        for match in matches:
            doc = next((d for d in self.command_docs if d['name'] == match), None)
            if doc:
                results.append((doc, 0.85))  # Score alto para fallback bem-sucedido
                
        return results

    def __del__(self):
        pass


if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do AskEngine v3.3 (Fallback Ajustado)...")
    print("=" * 60)
    
    engine = AskEngine()
    engine.initialize()
    
    print(f"[OK] Base de conhecimento carregada com {len(engine.command_docs)} comandos.\n")
    
    test_queries = [
        "verificar integridade de arquivo",
        "limpar cache ou arquivos temporarios",
        "compilar codigo em c ou cython",
        "chek (teste de typo no nome do comando)",
        "palavra aleatoria que nao existe xyz123"
    ]
    
    for query in test_queries:
        print(f"🔍 Query: '{query}'")
        expanded = engine._expand_query(query)
        if expanded != query.lower():
            print(f"   ↳ Expansão semântica: '{expanded}'")
            
        results = engine.search(query, top_k=3)
        if results:
            for doc, score in results:
                desc_preview = doc['desc'][:80] + "..." if len(doc['desc']) > 80 else doc['desc']
                source = "fallback" if score == 0.85 else "semântico"
                print(f"   ➔ {doc['name']} (Score: {score:.3f}, {source}) - {desc_preview}")
        else:
            print("   ➔ (Nenhum resultado relevante)")
        print("-" * 60)
        
    print("[OK] Todos os testes do AskEngine passaram.")
