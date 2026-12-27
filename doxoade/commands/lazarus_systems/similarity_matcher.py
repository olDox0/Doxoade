# -*- coding: utf-8 -*-
# doxoade/commands/lazarus_systems/similarity_matcher.py
"""
SimilarityMatcher - Sistema de Match por Similaridade Vetorial.
Reutiliza correções validadas do knowledge_lexicon e validated_corrections.

Arquitetura:
1. Indexa snippets broken/fixed com TF-IDF
2. Busca Top-K similares via cosine similarity
3. Ranqueia por: similaridade × confiança × frequência
4. Reutiliza correções quando similaridade > threshold

Performance:
- Indexação: ~2s para 8000+ registros
- Busca: <50ms por query
- Cache: Modelos treinados em .doxoade/cache/lazarus/
"""

import sys
import sqlite3
import pickle
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass

# Garante que o caminho raiz do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE


@dataclass
class SimilarMatch:
    """Resultado de match por similaridade."""
    finding_hash: str
    message: str
    category: str
    snippet_broken: str
    snippet_fixed: str
    similarity: float
    confidence: float
    frequency: int
    source: str  # 'lexicon', 'validated', 'bugsnpy'
    tags: str


class SimilarityMatcher:
    """Motor de busca por similaridade vetorial para correções."""
    
    def __init__(self, db_path: Optional[Path] = None, cache_dir: Optional[Path] = None):
        self.db_path = db_path or GLOBAL_DB_FILE
        self.cache_dir = cache_dir or (project_root / ".doxoade" / "cache" / "lazarus")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Modelos vetoriais
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.corpus_vectors: Optional[np.ndarray] = None
        
        # Dados indexados
        self.matches: List[SimilarMatch] = []
        self.is_initialized = False
        
        # Thresholds
        self.min_similarity = 0.75  # Mínimo para reutilizar correção
        self.top_k = 5  # Número de matches retornados
    
    def _get_cache_path(self, name: str) -> Path:
        """Retorna o caminho do arquivo de cache."""
        return self.cache_dir / f"{name}.pkl"
    
    def _load_cache(self, name: str) -> Optional[any]:
        """Carrega modelo do cache se existir."""
        cache_path = self._get_cache_path(name)
        if cache_path.exists():
            try:
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                return None
        return None
    
    def _save_cache(self, name: str, data: any) -> None:
        """Salva modelo no cache."""
        cache_path = self._get_cache_path(name)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception:
            pass
    
    def _load_lexicon_data(self) -> List[SimilarMatch]:
        """Carrega dados do knowledge_lexicon com snippets."""
        if not self.db_path.exists():
            return []
        
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        
        try:
            rows = conn.execute("""
                SELECT finding_hash, message, category, snippet_broken, snippet_fixed,
                       occurrence_count, tags
                FROM knowledge_lexicon
                WHERE snippet_broken IS NOT NULL 
                  AND snippet_fixed IS NOT NULL
                  AND snippet_broken != ''
                  AND snippet_fixed != ''
            """).fetchall()
            
            matches = []
            for row in rows:
                matches.append(SimilarMatch(
                    finding_hash=row['finding_hash'],
                    message=row['message'] or '',
                    category=row['category'] or 'UNKNOWN',
                    snippet_broken=row['snippet_broken'],
                    snippet_fixed=row['snippet_fixed'],
                    similarity=0.0,  # Será calculado na busca
                    confidence=0.80,  # Confiança base do lexicon
                    frequency=row['occurrence_count'] or 1,
                    source='lexicon',
                    tags=row['tags'] or ''
                ))
            
            return matches
        except Exception as e:
            print(f"[ER] Falha ao carregar lexicon: {e}")
            return []
        finally:
            conn.close()
    
    def _load_validated_data(self) -> List[SimilarMatch]:
        """Carrega dados do validated_corrections."""
        if not self.db_path.exists():
            return []
        
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        
        try:
            # Verifica se a tabela existe
            cursor = conn.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='validated_corrections'
            """)
            if not cursor.fetchone():
                return []
            
            rows = conn.execute("""
                SELECT finding_hash, error_type, error_message, 
                       original_code, corrected_code, confidence
                FROM validated_corrections
                WHERE original_code IS NOT NULL 
                  AND corrected_code IS NOT NULL
                  AND original_code != ''
                  AND corrected_code != ''
            """).fetchall()
            
            matches = []
            for row in rows:
                matches.append(SimilarMatch(
                    finding_hash=row['finding_hash'],
                    message=row['error_message'] or '',
                    category=row['error_type'] or 'UNKNOWN',
                    snippet_broken=row['original_code'],
                    snippet_fixed=row['corrected_code'],
                    similarity=0.0,
                    confidence=row['confidence'] or 0.85,
                    frequency=1,
                    source='validated',
                    tags='VALIDATED,LAZARO'
                ))
            
            return matches
        except Exception as e:
            print(f"[ER] Falha ao carregar validated_corrections: {e}")
            return []
        finally:
            conn.close()
    
    def initialize(self) -> bool:
        """Inicializa o matcher carregando e indexando dados."""
        if self.is_initialized:
            return True
        
        print("[INFO] Inicializando SimilarityMatcher...")
        
        # Tenta carregar do cache
        cached = self._load_cache('similarity_matcher')
        if cached:
            self.vectorizer, self.corpus_vectors, self.matches = cached
            self.is_initialized = True
            print(f"[OK] SimilarityMatcher carregado do cache ({len(self.matches)} matches)")
            return True
        
        # Carrega dados de todas as fontes
        lexicon_matches = self._load_lexicon_data()
        validated_matches = self._load_validated_data()
        
        self.matches = lexicon_matches + validated_matches
        
        if not self.matches:
            print("[WARN] Nenhum match encontrado para indexar")
            self.is_initialized = True
            return True
        
        print(f"[INFO] {len(self.matches)} matches carregados")
        print(f"  - Lexicon: {len(lexicon_matches)}")
        print(f"  - Validated: {len(validated_matches)}")
        
        # Cria corpus para vetorização
        corpus = []
        for match in self.matches:
            # Combina mensagem + snippet broken para melhor matching
            text = f"{match.message} {match.snippet_broken}"
            corpus.append(text)
        
        # Vetoriza com TF-IDF
        self.vectorizer = TfidfVectorizer(max_features=3000)
        self.corpus_vectors = self.vectorizer.fit_transform(corpus)
        
        # Salva no cache
        self._save_cache('similarity_matcher', 
                        (self.vectorizer, self.corpus_vectors, self.matches))
        
        self.is_initialized = True
        print(f"[OK] SimilarityMatcher inicializado ({len(self.matches)} matches indexados)")
        return True
    
    def find_similar(
        self, 
        error_msg: str, 
        snippet_broken: str = "",
        category: str = "",
        top_k: int = None
    ) -> List[SimilarMatch]:
        """
        Busca correções similares no acervo.
        
        Parâmetros:
        -----------
        error_msg : str
            Mensagem do erro atual.
        snippet_broken : str
            Snippet do código com erro (opcional, melhora matching).
        category : str
            Categoria do erro (opcional, filtra resultados).
        top_k : int
            Número de matches a retornar (default: self.top_k).
        
        Retorna:
        --------
        List[SimilarMatch]
            Lista de matches ordenados por score combinado.
        """
        if not self.is_initialized:
            self.initialize()
        
        if not self.matches or not self.vectorizer:
            return []
        
        top_k = top_k or self.top_k
        
        # Constrói query combinando mensagem + snippet
        query_text = f"{error_msg} {snippet_broken}".strip()
        if not query_text:
            return []
        
        # Vetoriza a query
        query_vector = self.vectorizer.transform([query_text])
        
        # Calcula similaridade de cosseno
        scores = cosine_similarity_matrix(self.corpus_vectors, query_vector[0])
        
        # Aplica filtro por categoria se especificada
        valid_indices = list(range(len(self.matches)))
        if category:
            valid_indices = [
                i for i in valid_indices 
                if self.matches[i].category == category
            ]
        
        if not valid_indices:
            return []
        
        # Calcula score combinado: similaridade × confiança × log(frequência)
        scored_matches = []
        for idx in valid_indices:
            similarity = float(scores[idx])
            if similarity < self.min_similarity:
                continue
            
            match = self.matches[idx]
            
            # Score combinado (similaridade tem peso maior)
            freq_factor = np.log1p(match.frequency) / 10.0  # Normaliza frequência
            combined_score = (
                similarity * 0.60 +           # 60% similaridade
                match.confidence * 0.25 +      # 25% confiança
                freq_factor * 0.15             # 15% frequência
            )
            
            # Cria cópia com similarity atualizada
            scored_match = SimilarMatch(
                finding_hash=match.finding_hash,
                message=match.message,
                category=match.category,
                snippet_broken=match.snippet_broken,
                snippet_fixed=match.snippet_fixed,
                similarity=similarity,
                confidence=match.confidence,
                frequency=match.frequency,
                source=match.source,
                tags=match.tags
            )
            
            scored_matches.append((scored_match, combined_score))
        
        # Ordena por score combinado (maior primeiro)
        scored_matches.sort(key=lambda x: x[1], reverse=True)
        
        # Retorna top_k
        return [match for match, score in scored_matches[:top_k]]
    
    def get_best_correction(
        self,
        error_msg: str,
        snippet_broken: str = "",
        category: str = "",
        min_similarity: float = None
    ) -> Optional[SimilarMatch]:
        """
        Retorna a melhor correção similar, se disponível.
        
        Parâmetros:
        -----------
        error_msg : str
            Mensagem do erro atual.
        snippet_broken : str
            Snippet do código com erro.
        category : str
            Categoria do erro.
        min_similarity : float
            Similaridade mínima para considerar (default: self.min_similarity).
        
        Retorna:
        --------
        Optional[SimilarMatch]
            Melhor match ou None se não houver similaridade suficiente.
        """
        min_similarity = min_similarity or self.min_similarity
        
        matches = self.find_similar(
            error_msg, 
            snippet_broken, 
            category,
            top_k=1
        )
        
        if not matches:
            return None
        
        best = matches[0]
        if best.similarity < min_similarity:
            return None
        
        return best
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas do matcher."""
        return {
            'is_initialized': self.is_initialized,
            'db_path': str(self.db_path),
            'cache_dir': str(self.cache_dir),
            'total_matches': len(self.matches),
            'lexicon_count': sum(1 for m in self.matches if m.source == 'lexicon'),
            'validated_count': sum(1 for m in self.matches if m.source == 'validated'),
            'min_similarity': self.min_similarity,
            'top_k': self.top_k,
        }


def test_similarity_matcher():
    """Auto-teste do SimilarityMatcher."""
    print("\n[TESTE] SimilarityMatcher")
    print("=" * 70)
    
    matcher = SimilarityMatcher()
    init_ok = matcher.initialize()
    
    if not init_ok:
        print("[FALHA] Inicialização falhou")
        return
    
    stats = matcher.get_stats()
    print(f"\n[STATS]")
    print(f"  Total matches: {stats['total_matches']}")
    print(f"  - Lexicon: {stats['lexicon_count']}")
    print(f"  - Validated: {stats['validated_count']}")
    print(f"  Min similarity: {stats['min_similarity']}")
    
    print("\n[TESTE 1] Busca por SyntaxError")
    print("-" * 70)
    
    matches = matcher.find_similar(
        error_msg="SyntaxError: invalid syntax",
        snippet_broken="    rom test import something",
        category="SYNTAX",
        top_k=3
    )
    
    print(f"  Matches encontrados: {len(matches)}")
    for i, match in enumerate(matches, 1):
        print(f"\n  Match #{i}:")
        print(f"    Similaridade: {match.similarity:.3f}")
        print(f"    Categoria: {match.category}")
        print(f"    Fonte: {match.source}")
        print(f"    Mensagem: {match.message[:60]}...")
        print(f"    Snippet broken: {match.snippet_broken[:50]}...")
        print(f"    Snippet fixed: {match.snippet_fixed[:50]}...")
    
    print("\n[TESTE 2] Melhor correção")
    print("-" * 70)
    
    best = matcher.get_best_correction(
        error_msg="SyntaxError: invalid syntax",
        snippet_broken="    rom test import something",
        category="SYNTAX"
    )
    
    if best:
        print(f"  ✅ Melhor correção encontrada:")
        print(f"    Similaridade: {best.similarity:.3f}")
        print(f"    Confiança: {best.confidence:.2f}")
        print(f"    Fonte: {best.source}")
        print(f"    Correção: {best.snippet_fixed}")
    else:
        print(f"  ⚠️  Nenhuma correção similar encontrada")
    
    print("\n" + "=" * 70)
    print("✅ Teste do SimilarityMatcher concluído")
    print("=" * 70)


if __name__ == "__main__":
    test_similarity_matcher()
