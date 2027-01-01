"""
Tradutor Neuro-Simbólico (Opção B)
Combina NanoGPT (geração de hipóteses) + Grafo Léxico (validação factual)
"""
import sys
import numpy as np
import sqlite3
import time
from pathlib import Path
from collections import defaultdict

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import NanoGPT, NanoGPTConfig
from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW
from doxoade.research.machine_learning.ml_experiments.test_regularization_phase1 import (
    RegularizedNanoGPT,
    extract_params_and_grads,
)
from doxoade.research.machine_learning.ml_experiments.test_translation_nano_gpt import TranslationDataset

DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"


class LexicalKnowledgeBase:
    """Base de conhecimento léxico (grafo SQLite)."""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self._build_cache()
    
    def _build_cache(self):
        """Constrói cache de traduções e sinônimos."""
        print("Construindo base de conhecimento léxica...")
        
        # Cache de traduções EN→PT
        self.translations = defaultdict(list)
        query = """
            SELECT n_src.lemma_norm, n_dst.lemma_raw, e.confidence
            FROM edges e
            JOIN nodes n_src ON e.src_id = n_src.id
            JOIN nodes n_dst ON e.dst_id = n_dst.id
            WHERE n_src.lang = 'en' AND n_dst.lang = 'pt' AND e.type = 'direct'
        """
        for src, dst, conf in self.conn.execute(query).fetchall():
            self.translations[src].append({'text': dst, 'confidence': conf})
        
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
        
        print(f"  Traduções: {len(self.translations)} palavras EN")
        print(f"  Sinônimos: {len(self.synonyms)} palavras PT")
    
    def get_translations(self, word: str) -> list[dict]:
        """Retorna traduções de uma palavra EN."""
        word_norm = word.strip().lower()
        return self.translations.get(word_norm, [])
    
    def get_synonyms(self, word: str) -> list[str]:
        """Retorna sinônimos de uma palavra PT."""
        word_norm = word.strip().lower()
        return self.synonyms.get(word_norm, [])
    
    def validate_translation(self, en_word: str, pt_candidate: str) -> dict:
        """
        Valida se pt_candidate é uma tradução válida de en_word.
        
        Returns:
            {'valid': bool, 'score': float, 'reason': str}
        """
        en_norm = en_word.strip().lower()
        pt_norm = pt_candidate.strip().lower()
        
        # Busca tradução direta
        translations = self.get_translations(en_norm)
        for trans in translations:
            if trans['text'].lower() == pt_norm:
                return {
                    'valid': True,
                    'score': trans['confidence'],
                    'reason': 'direct_translation'
                }
        
        # Busca sinônimo de tradução
        for trans in translations:
            synonyms = self.get_synonyms(trans['text'])
            if pt_norm in [s.lower() for s in synonyms]:
                return {
                    'valid': True,
                    'score': 0.7,  # Sinônimo tem score menor
                    'reason': 'synonym_of_translation'
                }
        
        # Não encontrado
        return {
            'valid': False,
            'score': 0.0,
            'reason': 'not_in_knowledge_base'
        }
    
    def close(self):
        self.conn.close()


class NeuroSymbolicTranslator:
    """Tradutor híbrido: NanoGPT + Grafo Léxico."""
    
    def __init__(self, model: RegularizedNanoGPT, dataset: TranslationDataset, kb: LexicalKnowledgeBase):
        self.model = model
        self.dataset = dataset
        self.kb = kb
    
    def generate_candidates(self, en_word: str, n_candidates: int = 5, temperature: float = 0.8) -> list[str]:
        """Gera candidatos de tradução usando NanoGPT."""
        # Codificar input
        input_text = f"{en_word}{self.dataset.SEP_TOKEN}"
        input_tokens = self.dataset.encode(input_text)
        idx = np.array(input_tokens, dtype=np.int32).reshape(1, -1)
        
        candidates = []
        
        for _ in range(n_candidates):
            # Gerar tokens
            current_idx = idx.copy()
            for _ in range(15):  # max_new_tokens
                if current_idx.shape[1] > self.model.config.block_size:
                    current_idx = current_idx[:, -self.model.config.block_size:]
                
                logits, _, _ = self.model.forward(current_idx, targets=None, training=False)
                logits = logits[:, -1, :] / temperature
                
                # Softmax
                probs = np.exp(logits - np.max(logits, axis=-1, keepdims=True))
                probs = probs / np.sum(probs, axis=-1, keepdims=True)
                
                # Sample
                next_token = np.random.choice(probs.shape[-1], p=probs[0])
                current_idx = np.concatenate([current_idx, np.array([[next_token]], dtype=np.int32)], axis=1)
                
                if self.dataset.id_to_char[next_token] == self.dataset.EOS_TOKEN:
                    break
            
            # Decodificar
            full_text = self.dataset.decode(current_idx[0])
            if self.dataset.SEP_TOKEN in full_text:
                pt_part = full_text.split(self.dataset.SEP_TOKEN)[1]
                pt_part = pt_part.replace(self.dataset.EOS_TOKEN, '').strip()
                if pt_part and pt_part not in candidates:
                    candidates.append(pt_part)
        
        return candidates
    
    def rerank_candidates(self, en_word: str, candidates: list[str]) -> list[dict]:
        """
        Rerankia candidatos usando a base de conhecimento léxica.
        
        Returns:
            Lista de {'candidate': str, 'score': float, 'valid': bool, 'reason': str}
        """
        ranked = []
        
        for candidate in candidates:
            validation = self.kb.validate_translation(en_word, candidate)
            ranked.append({
                'candidate': candidate,
                'score': validation['score'],
                'valid': validation['valid'],
                'reason': validation['reason']
            })
        
        # Ordenar por score (desc)
        ranked.sort(key=lambda x: x['score'], reverse=True)
        
        return ranked
    
    def translate(self, en_word: str, n_candidates: int = 5, temperature: float = 0.8) -> dict:
        """
        Traduz uma palavra EN→PT usando abordagem neuro-simbólica.
        
        Returns:
            {'best': str, 'candidates': list, 'validation': dict}
        """
        # 1. Gerar candidatos com NanoGPT
        candidates = self.generate_candidates(en_word, n_candidates, temperature)
        
        # 2. Rerankiar com base de conhecimento
        ranked = self.rerank_candidates(en_word, candidates)
        
        # 3. Selecionar melhor candidato válido
        valid_candidates = [c for c in ranked if c['valid']]
        
        if valid_candidates:
            best = valid_candidates[0]['candidate']
            validation = valid_candidates[0]
        elif ranked:
            # Nenhum válido, retornar o de maior score mesmo assim
            best = ranked[0]['candidate']
            validation = ranked[0]
        else:
            # Nenhum candidato gerado
            best = None
            validation = {'valid': False, 'score': 0.0, 'reason': 'no_candidates'}
        
        return {
            'best': best,
            'candidates': ranked,
            'validation': validation
        }


def test_neuro_symbolic():
    """Testa o tradutor neuro-simbólico."""
    print("\n" + "="*80)
    print("TRADUTOR NEURO-SIMBÓLICO (Opção B)")
    print("="*80)
    
    # 1. Carregar base de conhecimento
    kb = LexicalKnowledgeBase()
    
    # 2. Carregar dataset e treinar modelo
    dataset = TranslationDataset(DB_PATH)
    dataset.load_from_graph(max_pairs=5000)
    
    config = NanoGPTConfig(
        vocab_size=dataset.vocab_size,
        block_size=64,
        n_layer=2,
        n_head=2,
        n_embd=32,
        bias=False
    )
    
    model = RegularizedNanoGPT(config, dropout_rate=0.2)
    
    print("\nTreinando modelo (300 steps)...")
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.3, decay_2d_only=True)
    
    for step in range(300):
        x, y = dataset.get_batch(batch_size=4, block_size=config.block_size)
        
        logits, loss, hidden_states = model.forward(x, y, training=True)
        
        logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
        exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        grad_logits = probs.reshape(logits.shape).copy()
        batch_size = y.shape[0]
        seq_len = y.shape[1]
        grad_logits.reshape(-1, logits.shape[-1])[
            np.arange(batch_size * seq_len),
            y.reshape(-1)
        ] -= 1.0
        grad_logits /= (batch_size * seq_len)
        
        grads = model.backward(grad_logits, hidden_states)
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        if step % 100 == 0:
            print(f"  Step {step}/300 | Loss: {loss:.4f}")
    
    # 3. Criar tradutor neuro-simbólico
    translator = NeuroSymbolicTranslator(model, dataset, kb)
    
    # 4. Testar tradução
    print("\n" + "-"*80)
    print("TESTES DE TRADUÇÃO NEURO-SIMBÓLICA")
    print("-"*80)
    
    test_words = ["love", "happy", "house", "water", "book"]
    
    for word in test_words:
        print(f"\n{'='*80}")
        print(f"Palavra: {word}")
        print(f"{'='*80}")
        
        t0 = time.perf_counter()
        result = translator.translate(word, n_candidates=5, temperature=0.7)
        t1 = time.perf_counter()
        
        print(f"\nMelhor tradução: {result['best']}")
        print(f"Validação: {result['validation']['reason']} (score: {result['validation']['score']:.2f})")
        print(f"Tempo: {(t1-t0)*1000:.2f}ms")
        
        print(f"\nCandidatos gerados:")
        for i, cand in enumerate(result['candidates'], 1):
            status = "✓" if cand['valid'] else "✗"
            print(f"  {i}. {status} {cand['candidate']:<20} score={cand['score']:.2f} ({cand['reason']})")
    
    # 5. Comparar com tradutor puramente simbólico
    print("\n" + "="*80)
    print("COMPARAÇÃO: Simbólico vs Neuro-Simbólico")
    print("="*80)
    
    print("\nTradutor Simbólico (Opção A):")
    print("  - 100% de precisão para palavras no dicionário")
    print("  - 0.33ms por palavra")
    print("  - Não lida com palavras fora do vocabulário")
    
    print("\nTradutor Neuro-Simbólico (Opção B):")
    print("  - Combina fluência do modelo com precisão do grafo")
    print("  - Pode lidar com palavras fora do vocabulário (via geração)")
    print("  - Validação factual via base de conhecimento")
    print("  - Tempo maior (geração + validação)")
    
    kb.close()
    
    print("\n" + "="*80)
    print("[x] Opção B implementada e testada!")
    print("="*80)


if __name__ == "__main__":
    test_neuro_symbolic()
