"""
Tradutor Léxico v2 — Melhorias incrementais
- Detecção de expressões multi-palavra
- Ranking contextual (Lesk simplificado)
- Expansão de sinônimos
- CLI interativo (REPL)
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


class LexicalTranslatorV2:
    """Tradutor léxico melhorado com expressões e contexto."""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        if not db_path.exists():
            raise FileNotFoundError(f"Banco não encontrado: {db_path}")
        self.conn = sqlite3.connect(str(db_path))
        self._build_cache()
    
    def _build_cache(self):
        """Constrói cache de traduções e expressões."""
        print("Construindo cache de traduções v2...")
        
        # Cache de traduções EN→PT
        self.translations = defaultdict(list)
        query = """
            SELECT n_src.lemma_norm, n_dst.lemma_raw, e.weight, e.confidence
            FROM edges e
            JOIN nodes n_src ON e.src_id = n_src.id
            JOIN nodes n_dst ON e.dst_id = n_dst.id
            WHERE n_src.lang = 'en' AND n_dst.lang = 'pt' AND e.type = 'direct'
        """
        for src, dst, weight, conf in self.conn.execute(query).fetchall():
            self.translations[src].append({
                'translation': dst,
                'weight': weight,
                'confidence': conf,
            })
        
        # Cache de sinônimos PT
        self.synonyms = defaultdict(list)
        query = """
            SELECT n_src.lemma_norm, n_dst.lemma_raw
            FROM edges e
            JOIN nodes n_src ON e.src_id = n_src.id
            JOIN nodes n_dst ON e.dst_id = n_dst.id
            WHERE n_src.lang = 'pt' AND n_dst.lang = 'pt' AND e.type = 'synonym'
        """
        for src, dst in self.conn.execute(query).fetchall():
            self.synonyms[src].append(dst)
        
        # Cache de expressões multi-palavra
        self.expressions = {}
        for key in self.translations:
            if ' ' in key:  # Expressão multi-palavra
                self.expressions[key] = self.translations[key]
        
        print(f"  Traduções: {len(self.translations)} palavras/enxpressões EN")
        print(f"  Expressões multi-palavra: {len(self.expressions)}")
        print(f"  Sinônimos PT: {len(self.synonyms)}")
    
    def translate_word(self, word: str, context: list[str] = None) -> list[dict]:
        """
        Traduz uma palavra EN→PT com ranking contextual.
        
        Args:
            word: Palavra em inglês
            context: Lista de palavras do contexto (para Lesk simplificado)
        
        Returns:
            Lista de traduções rankeadas
        """
        word_norm = word.strip().lower()
        
        # Busca exata
        if word_norm in self.translations:
            candidates = self.translations[word_norm]
            
            # Se há contexto, aplicar Lesk simplificado
            if context:
                candidates = self._rank_with_context(candidates, context)
            else:
                candidates = self._rank_translations(candidates)
            
            return candidates
        
        # Busca por prefixo (fallback)
        prefix_matches = []
        for key, translations in self.translations.items():
            if key.startswith(word_norm) and len(key) <= len(word_norm) + 3:
                prefix_matches.extend(translations)
        
        if prefix_matches:
            return self._rank_translations(prefix_matches)
        
        # Sem correspondência
        return []
    
    def _rank_with_context(self, candidates: list[dict], context: list[str]) -> list[dict]:
        """
        Ranking usando Lesk simplificado: comparar contexto com definições.
        """
        # Para cada candidato, calcular score baseado em sobreposição com contexto
        scored = []
        for cand in candidates:
            score = cand['confidence'] * cand['weight']
            
            # Bonus se a tradução aparece no contexto (sinônimos)
            trans_norm = cand['translation'].lower()
            if trans_norm in [c.lower() for c in context]:
                score *= 1.5
            
            # Bonus se sinônimos da tradução aparecem no contexto
            synonyms = self.synonyms.get(trans_norm, [])
            for syn in synonyms:
                if syn.lower() in [c.lower() for c in context]:
                    score *= 1.2
                    break
            
            scored.append({**cand, 'context_score': score})
        
        # Ordenar por context_score
        scored.sort(key=lambda x: x['context_score'], reverse=True)
        return scored
    
    def _rank_translations(self, candidates: list[dict]) -> list[dict]:
        """Ranking de traduções por weight e confidence."""
        ranked = sorted(
            candidates,
            key=lambda x: (x['confidence'], x['weight']),
            reverse=True
        )
        
        # Remover duplicatas
        seen = set()
        unique = []
        for c in ranked:
            if c['translation'] not in seen:
                seen.add(c['translation'])
                unique.append(c)
        
        return unique
    
    def translate_phrase(self, phrase: str, use_context: bool = True) -> dict:
        """
        Traduz uma frase EN→PT com detecção de expressões.
        
        Returns:
            {'translated': str, 'words': list, 'expressions': list}
        """
        # Tokenização simples
        words = re.findall(r'\b[\w\s]+\b', phrase.lower())
        words = [w.strip() for w in words if w.strip()]
        
        translated_parts = []
        expressions_found = []
        i = 0
        
        while i < len(words):
            # Tentar匹配 expressão multi-palavra (2-4 palavras)
            matched_expr = None
            for length in range(4, 1, -1):  # Tentar 4, 3, 2 palavras
                if i + length <= len(words):
                    expr = ' '.join(words[i:i+length])
                    if expr in self.expressions:
                        matched_expr = expr
                        break
            
            if matched_expr:
                # Traduzir expressão
                trans = self.translate_word(matched_expr)
                if trans:
                    translated_parts.append(trans[0]['translation'])
                    expressions_found.append({
                        'expression': matched_expr,
                        'translation': trans[0]['translation'],
                    })
                    i += len(matched_expr.split())
                else:
                    # Expressão não encontrada, traduzir palavra por palavra
                    trans = self.translate_word(words[i])
                    if trans:
                        translated_parts.append(trans[0]['translation'])
                    else:
                        translated_parts.append(f"[{words[i]}]")
                    i += 1
            else:
                # Traduzir palavra individual
                context = words[max(0, i-2):i] + words[i+1:min(len(words), i+3)] if use_context else None
                trans = self.translate_word(words[i], context)
                if trans:
                    translated_parts.append(trans[0]['translation'])
                else:
                    translated_parts.append(f"[{words[i]}]")
                i += 1
        
        return {
            'translated': ' '.join(translated_parts),
            'words': words,
            'expressions': expressions_found,
        }
    
    def expand_with_synonyms(self, word: str, max_synonyms: int = 3) -> list[str]:
        """Expande uma palavra PT com sinônimos."""
        word_norm = word.strip().lower()
        synonyms = self.synonyms.get(word_norm, [])
        return synonyms[:max_synonyms]
    
    def get_coverage(self, word_list: list[str]) -> dict:
        """Calcula cobertura do vocabulário."""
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


def interactive_mode(translator: LexicalTranslatorV2):
    """Modo interativo (REPL)."""
    print("\n" + "="*80)
    print("TRADUTOR LÉXICO v2 — MODO INTERATIVO")
    print("="*80)
    print("\nComandos:")
    print("  <texto>         Traduzir texto EN→PT")
    print("  :syn <palavra>  Expandir com sinônimos PT")
    print("  :cov <palavras> Verificar cobertura")
    print("  :quit           Sair")
    print("="*80 + "\n")
    
    while True:
        try:
            user_input = input("tradutor> ").strip()
            
            if not user_input:
                continue
            
            if user_input == ':quit':
                print("Até logo!")
                break
            
            if user_input.startswith(':syn '):
                word = user_input[5:].strip()
                synonyms = translator.expand_with_synonyms(word)
                if synonyms:
                    print(f"  Sinônimos de '{word}': {', '.join(synonyms)}")
                else:
                    print(f"  Sem sinônimos para '{word}'")
            
            elif user_input.startswith(':cov '):
                words = user_input[5:].strip().split()
                coverage = translator.get_coverage(words)
                print(f"  Cobertura: {coverage['covered']}/{coverage['total']} ({coverage['coverage_pct']:.1f}%)")
            
            else:
                # Traduzir frase
                result = translator.translate_phrase(user_input, use_context=True)
                print(f"  EN: {user_input}")
                print(f"  PT: {result['translated']}")
                if result['expressions']:
                    print(f"  Expressões detectadas: {len(result['expressions'])}")
                    for expr in result['expressions']:
                        print(f"    - '{expr['expression']}' → '{expr['translation']}'")
                print()
        
        except KeyboardInterrupt:
            print("\nAté logo!")
            break
        except EOFError:
            break


def test_translator_v2():
    """Testa o tradutor v2."""
    print("\n" + "="*80)
    print("TRADUTOR LÉXICO v2 — TESTES")
    print("="*80)
    
    # Inicializar tradutor
    translator = LexicalTranslatorV2()
    
    # Testes com expressões
    print("\n[1] Testes com expressões multi-palavra:")
    print("-"*80)
    
    test_phrases = [
        "I love you",
        "a lot of people",
        "the big house",
        "good food and bad work",
        "before we proceed",
    ]
    
    for phrase in test_phrases:
        result = translator.translate_phrase(phrase, use_context=True)
        print(f"\n  EN: {phrase}")
        print(f"  PT: {result['translated']}")
        if result['expressions']:
            print(f"  Expressões: {result['expressions']}")
    
    # Testes com contexto
    print("\n[2] Testes com ranking contextual:")
    print("-"*80)
    
    # "bank" pode ser banco financeiro ou margem de rio
    context1 = ["river", "water", "side"]
    context2 = ["money", "account", "loan"]
    
    trans1 = translator.translate_word("bank", context1)
    trans2 = translator.translate_word("bank", context2)
    
    print(f"\n  'bank' com contexto {context1}:")
    if trans1:
        print(f"    → {trans1[0]['translation']} (score: {trans1[0].get('context_score', 0):.2f})")
    
    print(f"\n  'bank' com contexto {context2}:")
    if trans2:
        print(f"    → {trans2[0]['translation']} (score: {trans2[0].get('context_score', 0):.2f})")
    
    # Testes de sinônimos
    print("\n[3] Testes de expansão com sinônimos:")
    print("-"*80)
    
    test_words = ["amor", "feliz", "casa"]
    for word in test_words:
        synonyms = translator.expand_with_synonyms(word, max_synonyms=5)
        print(f"\n  '{word}' → {', '.join(synonyms) if synonyms else '(sem sinônimos)'}")
    
    # Cobertura
    print("\n[4] Teste de cobertura:")
    print("-"*80)
    
    anchors = [
        "house", "water", "love", "run", "book",
        "time", "man", "woman", "child", "city",
    ]
    
    coverage = translator.get_coverage(anchors)
    print(f"\n  Cobertura: {coverage['covered']}/{coverage['total']} ({coverage['coverage_pct']:.1f}%)")
    
    translator.close()
    
    print("\n" + "="*80)
    print("[x] Testes concluídos!")
    print("="*80)
    
    # Perguntar se quer modo interativo
    try:
        response = input("\nEntrar no modo interativo? (s/n): ").strip().lower()
        if response == 's':
            translator = LexicalTranslatorV2()
            interactive_mode(translator)
            translator.close()
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    test_translator_v2()
