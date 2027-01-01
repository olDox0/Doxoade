"""
Tradutor Léxico Simbólico (Opção A)
Usa o grafo léxico SQLite como base de conhecimento determinística.
Sem treino, 100% de precisão para palavras no dicionário.
"""
import sqlite3
import sys
import time
import re
from pathlib import Path
from collections import defaultdict

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"


class LexicalTranslator:
    """Tradutor léxico baseado em grafo SQLite."""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        if not db_path.exists():
            raise FileNotFoundError(f"Banco não encontrado: {db_path}")
        self.conn = sqlite3.connect(str(db_path))
        self._build_cache()
    
    def _build_cache(self):
        """Constrói cache de traduções para acesso rápido."""
        print("Construindo cache de traduções...")
        self.cache = defaultdict(list)
        
        # Carregar todas as traduções diretas EN→PT
        query = """
            SELECT n_src.lemma_norm, n_dst.lemma_raw, e.weight, e.confidence
            FROM edges e
            JOIN nodes n_src ON e.src_id = n_src.id
            JOIN nodes n_dst ON e.dst_id = n_dst.id
            WHERE n_src.lang = 'en' AND n_dst.lang = 'pt' AND e.type = 'direct'
        """
        
        rows = self.conn.execute(query).fetchall()
        for src_norm, dst_raw, weight, confidence in rows:
            self.cache[src_norm].append({
                'translation': dst_raw,
                'weight': weight,
                'confidence': confidence,
            })
        
        print(f"  Cache construído: {len(self.cache)} palavras EN")
    
    def translate_word(self, word: str) -> list[dict]:
        """
        Traduz uma palavra EN→PT.
        
        Returns:
            Lista de traduções com ranking:
            [{'translation': 'amor', 'weight': 1.0, 'confidence': 1.0}, ...]
        """
        word_norm = word.strip().lower()
        
        # Busca exata
        if word_norm in self.cache:
            candidates = self.cache[word_norm]
            return self._rank_translations(candidates)
        
        # Busca por prefixo (fallback)
        prefix_matches = []
        for key, translations in self.cache.items():
            if key.startswith(word_norm) and len(key) <= len(word_norm) + 3:
                prefix_matches.extend(translations)
        
        if prefix_matches:
            return self._rank_translations(prefix_matches)
        
        # Sem correspondência
        return []
    
    def _rank_translations(self, candidates: list[dict]) -> list[dict]:
        """Ranking de traduções por weight e confidence."""
        # Ordenar por confidence (desc) e weight (desc)
        ranked = sorted(
            candidates,
            key=lambda x: (x['confidence'], x['weight']),
            reverse=True
        )
        
        # Remover duplicatas (manter primeira ocorrência)
        seen = set()
        unique = []
        for c in ranked:
            if c['translation'] not in seen:
                seen.add(c['translation'])
                unique.append(c)
        
        return unique
    
    def translate_phrase(self, phrase: str) -> str:
        """
        Traduz uma frase EN→PT (palavra por palavra).
        
        Returns:
            Frase traduzida ou palavras não traduzidas entre colchetes.
        """
        # Tokenização simples
        words = re.findall(r'\b\w+\b', phrase.lower())
        
        translations = []
        for word in words:
            results = self.translate_word(word)
            if results:
                # Pegar a melhor tradução
                translations.append(results[0]['translation'])
            else:
                # Palavra não encontrada
                translations.append(f"[{word}]")
        
        return ' '.join(translations)
    
    def get_coverage(self, word_list: list[str]) -> dict:
        """
        Calcula cobertura do vocabulário.
        
        Returns:
            {'covered': int, 'total': int, 'coverage_pct': float}
        """
        covered = 0
        for word in word_list:
            if self.translate_word(word):
                covered += 1
        
        return {
            'covered': covered,
            'total': len(word_list),
            'coverage_pct': (covered / len(word_list)) * 100 if word_list else 0,
        }
    
    def close(self):
        """Fecha conexão com o banco."""
        self.conn.close()


def test_translation():
    """Testa o tradutor léxico."""
    print("\n" + "="*80)
    print("TRADUTOR LÉXICO SIMBÓLICO (Opção A)")
    print("="*80)
    
    # Inicializar tradutor
    translator = LexicalTranslator()
    
    # Testes com as 20 âncoras do FreeDict
    anchors = [
        "house", "water", "love", "run", "book",
        "time", "man", "woman", "child", "city",
        "food", "work", "light", "dark", "good",
        "bad", "big", "small", "hot", "cold"
    ]
    
    print(f"\nTestando {len(anchors)} âncoras EN→PT:")
    print("-"*80)
    
    correct = 0
    total_time = 0
    
    for word in anchors:
        t0 = time.perf_counter()
        results = translator.translate_word(word)
        t1 = time.perf_counter()
        elapsed = (t1 - t0) * 1000
        total_time += elapsed
        
        if results:
            # Pegar top 3 traduções
            top3 = [r['translation'] for r in results[:3]]
            print(f"  {word:<10} → {', '.join(top3):<30} ({elapsed:.2f}ms)")
            correct += 1
        else:
            print(f"  {word:<10} → [SEM TRADUÇÃO] ({elapsed:.2f}ms)")
    
    coverage = translator.get_coverage(anchors)
    
    print("\n" + "="*80)
    print("RESULTADOS")
    print("="*80)
    print(f"  Cobertura: {coverage['covered']}/{coverage['total']} ({coverage['coverage_pct']:.1f}%)")
    print(f"  Tempo médio: {total_time / len(anchors):.2f}ms por palavra")
    print(f"  Tempo total: {total_time:.2f}ms")
    
    # Teste de frase
    print("\n" + "-"*80)
    print("TESTE DE FRASE:")
    print("-"*80)
    
    test_phrases = [
        "I love water",
        "the big house",
        "good food and bad work",
    ]
    
    for phrase in test_phrases:
        translated = translator.translate_phrase(phrase)
        print(f"  EN: {phrase}")
        print(f"  PT: {translated}")
        print()
    
    translator.close()
    
    print("="*80)
    
    # Decisão
    if coverage['coverage_pct'] >= 80:
        print("\n[x] SUCESSO: Cobertura >= 80%")
        print("    Próximo passo: Opção B (Neuro-Simbólico com Reranking)")
    else:
        print(f"\n[~] Cobertura {coverage['coverage_pct']:.1f}% < 80%")
        print("    Considerar:")
        print("    1. Opção C (Desambiguação de Sentido)")
        print("    2. Aumentar dataset (mais pares de tradução)")
        print("    3. Melhorar fallback (sinônimos, prefixos)")
    
    print("="*80)


if __name__ == "__main__":
    test_translation()
