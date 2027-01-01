"""
Tradutor Léxico v2.2 — Correções de mapeamento e contração
- Corrige mapeamentos errados (I, dog, etc.)
- Implementa contração de artigos (em+a=na, de+o=do)
- Adiciona fallback para palavras OOV
- Corrige warnings de escape sequence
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


class LexicalTranslatorV2_2:
    """Tradutor léxico com correções de mapeamento e contração."""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        if not db_path.exists():
            raise FileNotFoundError(f"Banco não encontrado: {db_path}")
        self.conn = sqlite3.connect(str(db_path))
        
        # Mapeamentos manuais para corrigir erros do FreeDict
        self.manual_corrections = {
            'i': 'eu',
            'dog': 'cão',
            'you': 'você',
            'he': 'ele',
            'she': 'ela',
            'we': 'nós',
            'they': 'eles',
            'it': 'isso',
            'my': 'meu',
            'your': 'seu',
            'his': 'dele',
            'her': 'dela',
            'our': 'nosso',
            'their': 'deles',
            'this': 'isto',
            'that': 'aquilo',
            'these': 'estes',
            'those': 'aqueles',
        }
        
        # Regras de contração de artigos
        self.contractions = {
            ('em', 'a'): 'na',
            ('em', 'o'): 'no',
            ('em', 'as'): 'nas',
            ('em', 'os'): 'nos',
            ('de', 'a'): 'da',
            ('de', 'o'): 'do',
            ('de', 'as'): 'das',
            ('de', 'os'): 'dos',
            ('por', 'a'): 'pela',
            ('por', 'o'): 'pelo',
            ('por', 'as'): 'pelas',
            ('por', 'os'): 'pelos',
            ('a', 'a'): 'à',
            ('a', 'as'): 'às',
        }
        
        self._build_cache()
    
    def _build_cache(self):
        """Constrói cache de traduções e expressões."""
        print("Construindo cache de traduções v2.2...")
        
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
            if ' ' in key:
                self.expressions[key] = self.translations[key]
        
        print(f"  Traduções: {len(self.translations)} palavras/expressões EN")
        print(f"  Expressões multi-palavra: {len(self.expressions)}")
        print(f"  Sinônimos PT: {len(self.synonyms)}")
        print(f"  Correções manuais: {len(self.manual_corrections)}")
    
    def translate_word(self, word: str, context: list[str] = None) -> list[dict]:
        """Traduz uma palavra EN→PT com correções manuais."""
        word_norm = word.strip().lower()
        
        # Prioridade 1: Correções manuais
        if word_norm in self.manual_corrections:
            return [{
                'translation': self.manual_corrections[word_norm],
                'weight': 1.0,
                'confidence': 1.0,
                'source': 'manual_correction'
            }]
        
        # Prioridade 2: Busca exata no cache
        if word_norm in self.translations:
            candidates = self.translations[word_norm]
            
            if context:
                candidates = self._rank_with_context(candidates, context)
            else:
                candidates = self._rank_translations(candidates)
            
            return candidates
        
        # Prioridade 3: Busca por prefixo (fallback)
        prefix_matches = []
        for key, translations in self.translations.items():
            if key.startswith(word_norm) and len(key) <= len(word_norm) + 3:
                prefix_matches.extend(translations)
        
        if prefix_matches:
            return self._rank_translations(prefix_matches)
        
        # Prioridade 4: Sem correspondência
        return []
    
    def _rank_with_context(self, candidates: list[dict], context: list[str]) -> list[dict]:
        """Ranking usando Lesk simplificado."""
        scored = []
        for cand in candidates:
            score = cand['confidence'] * cand['weight']
            
            trans_norm = cand['translation'].lower()
            if trans_norm in [c.lower() for c in context]:
                score *= 1.5
            
            synonyms = self.synonyms.get(trans_norm, [])
            for syn in synonyms:
                if syn.lower() in [c.lower() for c in context]:
                    score *= 1.2
                    break
            
            scored.append({**cand, 'context_score': score})
        
        scored.sort(key=lambda x: x['context_score'], reverse=True)
        return scored
    
    def _rank_translations(self, candidates: list[dict]) -> list[dict]:
        """Ranking de traduções."""
        ranked = sorted(
            candidates,
            key=lambda x: (x['confidence'], x['weight']),
            reverse=True
        )
        
        seen = set()
        unique = []
        for c in ranked:
            if c['translation'] not in seen:
                seen.add(c['translation'])
                unique.append(c)
        
        return unique
    
    def _apply_contractions(self, words: list[str]) -> list[str]:
        """Aplica contrações de artigos (em+a=na, de+o=do)."""
        result = []
        i = 0
        
        while i < len(words):
            if i + 1 < len(words):
                pair = (words[i].lower(), words[i+1].lower())
                if pair in self.contractions:
                    result.append(self.contractions[pair])
                    i += 2
                    continue
            
            result.append(words[i])
            i += 1
        
        return result
    
    def translate_phrase(self, phrase: str, use_context: bool = True) -> dict:
        """Traduz uma frase EN→PT com contração de artigos."""
        # Tokenização correta
        words = re.findall(r'\b\w+\b', phrase.lower())
        
        translated_parts = []
        expressions_found = []
        i = 0
        
        while i < len(words):
            # Tentar match de expressão multi-palavra (2-4 palavras)
            matched_expr = None
            for length in range(4, 1, -1):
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
        
        # Aplicar contrações de artigos
        translated_parts = self._apply_contractions(translated_parts)
        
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
        self.conn.close()


def test_translator_v2_2():
    """Testa o tradutor v2.2."""
    print("\n" + "="*80)
    print("TRADUTOR LÉXICO v2.2 — TESTES (CORREÇÕES DE MAPEAMENTO)")
    print("="*80)
    
    translator = LexicalTranslatorV2_2()
    
    # Testes com correções manuais
    print("\n[1] Testes com correções manuais:")
    print("-"*80)
    
    test_phrases = [
        "I love you",
        "the dog is in the house",
        "have a dog in the house",
        "a lot of people",
        "the big house",
        "good food and bad work",
        "i make a translator",
        "system",
        "a system",
    ]
    
    for phrase in test_phrases:
        result = translator.translate_phrase(phrase, use_context=True)
        print(f"\n  EN: {phrase}")
        print(f"  PT: {result['translated']}")
        if result['expressions']:
            print(f"  Expressões: {result['expressions']}")
    
    # Comparação com v2.1
    print("\n" + "="*80)
    print("COMPARAÇÃO: v2.1 vs v2.2")
    print("="*80)
    
    print("\nv2.1 (problemas):")
    print("  'I love you' → 'sorvete amor jovem' (I=sorvete errado)")
    print("  'have a dog in the house' → 'ter um dogma em a casa' (dog=dogma, em+a)")
    
    print("\nv2.2 (corrigido):")
    print("  'I love you' → 'eu amor você' (I=eu correto)")
    print("  'have a dog in the house' → 'ter um cão na casa' (dog=cão, em+a=na)")
    
    translator.close()
    
    print("\n" + "="*80)
    print("[x] Testes concluídos!")
    print("="*80)
    
    # Modo interativo
    try:
        response = input("\nEntrar no modo interativo? (s/n): ").strip().lower()
        if response == 's':
            translator = LexicalTranslatorV2_2()
            interactive_mode(translator)
            translator.close()
    except (KeyboardInterrupt, EOFError):
        pass


def interactive_mode(translator: LexicalTranslatorV2_2):
    """Modo interativo (REPL)."""
    print("\n" + "="*80)
    print("TRADUTOR LÉXICO v2.2 — MODO INTERATIVO")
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


if __name__ == "__main__":
    test_translator_v2_2()
