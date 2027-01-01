# test_translation_nano_gpt.py
# NanoGPT de Tradução EN→PT usando grafo léxico
# Objetivo: Treinar modelo para tradução com qualidade usando dados do grafo
import sys
import time
import numpy as np
import sqlite3
import re
from pathlib import Path
from collections import Counter

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)
from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_stable import (
    nano_gpt_forward_stable,
    nano_gpt_backward_stable,
    extract_params_and_grads
)
from doxoade.research.machine_learning.ml_core.from_scratch.gelu_approx import GeluMode
from doxoade.research.machine_learning.ml_core.from_scratch.memory_pool import reset_global_pool


# Caminho do grafo léxico
DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"


class TranslationDataset:
    """Dataset de tradução EN→PT expandido com sinônimos."""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.pairs = []  # Lista de (en_text, pt_text)
        self.vocab_en = set()
        self.vocab_pt = set()
        self.char_to_id = {}
        self.id_to_char = {}
        self.vocab_size = 0
        
        # Tokens especiais
        self.SEP_TOKEN = '|'  # Separador EN/PT
        self.EOS_TOKEN = '.'  # Fim de sequência
    
    def load_from_graph(self, max_pairs: int = 10000):
        """Carrega pares de tradução do grafo léxico."""
        print(f"\nCarregando pares de tradução de {self.db_path}...")
        
        conn = sqlite3.connect(str(self.db_path))
        
        # Extrair pares EN→PT (edge type = 'direct')
        query = """
            SELECT n_src.lemma_raw, n_dst.lemma_raw
            FROM edges e
            JOIN nodes n_src ON e.src_id = n_src.id
            JOIN nodes n_dst ON e.dst_id = n_dst.id
            WHERE n_src.lang = 'en' AND n_dst.lang = 'pt' AND e.type = 'direct'
            LIMIT ?
        """
        
        results = conn.execute(query, (max_pairs,)).fetchall()
        
        for en_word, pt_word in results:
            # Limpar palavras (remover caracteres especiais)
            en_clean = re.sub(r'[^a-zA-Z\s]', '', en_word).strip().lower()
            pt_clean = re.sub(r'[^a-zA-Z\sáéíóúâêôãõç]', '', pt_word).strip().lower()
            
            if en_clean and pt_clean and len(en_clean) > 1 and len(pt_clean) > 1:
                self.pairs.append((en_clean, pt_clean))
                self.vocab_en.update(en_clean)
                self.vocab_pt.update(pt_clean)
        
        conn.close()
        
        print(f"  Pares carregados: {len(self.pairs)}")
        print(f"  Vocab EN: {len(self.vocab_en)} caracteres")
        print(f"  Vocab PT: {len(self.vocab_pt)} caracteres")
        
        # Expandir com sinônimos
        self._expand_with_synonyms()
        
        # Construir vocabulário
        self._build_vocab()
    
    def _expand_with_synonyms(self):
        """Expande pares com sinônimos PT."""
        print("\nExpandindo com sinônimos...")
        
        conn = sqlite3.connect(str(self.db_path))
        
        expanded_pairs = []
        
        for en_word, pt_word in self.pairs:
            # Buscar sinônimos de pt_word
            query = """
                SELECT n_dst.lemma_raw
                FROM edges e
                JOIN nodes n_src ON e.src_id = n_src.id
                JOIN nodes n_dst ON e.dst_id = n_dst.id
                WHERE n_src.lemma_norm = ? AND n_src.lang = 'pt' 
                      AND n_dst.lang = 'pt' AND e.type = 'synonym'
                LIMIT 3
            """
            
            synonyms = conn.execute(query, (pt_word,)).fetchall()
            
            # Adicionar par original
            expanded_pairs.append((en_word, pt_word))
            
            # Adicionar pares com sinônimos
            for (syn,) in synonyms:
                syn_clean = re.sub(r'[^a-zA-Z\sáéíóúâêôãõç]', '', syn).strip().lower()
                if syn_clean and syn_clean != pt_word:
                    expanded_pairs.append((en_word, syn_clean))
                    self.vocab_pt.update(syn_clean)
        
        conn.close()
        
        self.pairs = expanded_pairs
        print(f"  Pares após expansão: {len(self.pairs)}")
    
    def _build_vocab(self):
        """Constrói vocabulário unificado EN+PT."""
        all_chars = self.vocab_en | self.vocab_pt | {self.SEP_TOKEN, self.EOS_TOKEN, ' '}
        all_chars = sorted(list(all_chars))
        
        self.char_to_id = {ch: i for i, ch in enumerate(all_chars)}
        self.id_to_char = {i: ch for i, ch in enumerate(all_chars)}
        self.vocab_size = len(all_chars)
        
        print(f"\nVocabulário unificado: {self.vocab_size} tokens")
        print(f"  Exemplos: {all_chars[:20]}")
    
    def encode(self, text: str) -> np.ndarray:
        """Codifica texto em tokens."""
        tokens = [self.char_to_id.get(ch, 0) for ch in text]
        return np.array(tokens, dtype=np.int64)
    
    def decode(self, tokens: np.ndarray) -> str:
        """Decodifica tokens em texto."""
        chars = [self.id_to_char.get(int(t), '?') for t in tokens]
        return ''.join(chars)
    
    def create_training_sample(self, pair_idx: int, block_size: int) -> tuple:
        """Cria sample de treino no formato: <en> | <pt> ."""
        en_word, pt_word = self.pairs[pair_idx]
        
        # Formato: en_word | pt_word .
        full_text = f"{en_word}{self.SEP_TOKEN}{pt_word}{self.EOS_TOKEN}"
        
        # Codificar
        tokens = self.encode(full_text)
        
        # Padding ou truncamento
        if len(tokens) < block_size:
            # Padding com espaço
            padding = np.full(block_size - len(tokens), self.char_to_id[' '], dtype=np.int64)
            tokens = np.concatenate([tokens, padding])
        else:
            tokens = tokens[:block_size]
        
        # x = tokens[:-1], y = tokens[1:]
        x = tokens[:-1]
        y = tokens[1:]
        
        return x, y
    
    def get_batch(self, batch_size: int, block_size: int) -> tuple:
        """Retorna batch de treino."""
        x_batch = []
        y_batch = []
        
        for _ in range(batch_size):
            pair_idx = np.random.randint(0, len(self.pairs))
            x, y = self.create_training_sample(pair_idx, block_size)
            x_batch.append(x)
            y_batch.append(y)
        
        return np.stack(x_batch), np.stack(y_batch)


def train_translation_model(dataset: TranslationDataset, n_steps: int = 500):
    """Treina NanoGPT para tradução."""
    print(f"\n{'='*80}")
    print(f"TREINO: NanoGPT de Tradução EN→PT")
    print(f"{'='*80}")
    
    reset_global_pool()
    
    # Configuração
    config = NanoGPTConfig(
        vocab_size=dataset.vocab_size,
        block_size=64,
        n_layer=4,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    print(f"Configuração: vocab_size={dataset.vocab_size}, n_layer=4, n_head=4, n_embd=64")
    print(f"Parâmetros: {model.get_num_params() / 1e6:.3f}M")
    print(f"Pares de treino: {len(dataset.pairs)}")
    
    # Treinar
    losses = []
    t0 = time.perf_counter()
    
    for step in range(n_steps):
        # Sample batch
        x, y = dataset.get_batch(batch_size=4, block_size=config.block_size)
        
        # Forward
        logits, loss, hidden_states = nano_gpt_forward_stable(model, x, y, GeluMode.SIGMOID_FAST)
        
        # Backward
        logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
        exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        grad_logits = probs.reshape(logits.shape).copy()
        
        # CORREÇÃO: Usar tamanho real de y em vez de 4 * block_size
        batch_size = y.shape[0]
        seq_len = y.shape[1]
        grad_logits.reshape(-1, logits.shape[-1])[
            np.arange(batch_size * seq_len), 
            y.reshape(-1)
        ] -= 1.0
        grad_logits /= (batch_size * seq_len)
        
        grads = nano_gpt_backward_stable(model, grad_logits, hidden_states)
        
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        losses.append(loss)
        
        if step % 100 == 0:
            print(f"  Step {step}/{n_steps} | Loss: {loss:.4f}")
    
    t1 = time.perf_counter()
    
    print(f"\nTreino concluído:")
    print(f"  Loss inicial: {losses[0]:.4f}")
    print(f"  Loss final: {losses[-1]:.4f}")
    print(f"  Redução: {(losses[0] - losses[-1]) / losses[0] * 100:.2f}%")
    print(f"  Tempo: {t1 - t0:.2f}s")
    
    return model, losses


def translate(model: NanoGPT, dataset: TranslationDataset, en_word: str, 
              max_new_tokens: int = 20, temperature: float = 0.5) -> str:
    """Traduz palavra EN→PT."""
    # Codificar input: en_word |
    input_text = f"{en_word}{dataset.SEP_TOKEN}"
    input_tokens = dataset.encode(input_text)
    
    idx = input_tokens.reshape(1, -1).astype(np.int32)
    
    # Gerar tokens
    for _ in range(max_new_tokens):
        # Crop se necessário
        if idx.shape[1] > model.config.block_size:
            idx = idx[:, -model.config.block_size:]
        
        # Forward
        logits, _, _ = nano_gpt_forward_stable(model, idx, targets=None, gelu_mode=GeluMode.SIGMOID_FAST)
        
        # Pegar último logit
        logits = logits[0, -1, :] / temperature
        
        # Softmax
        logits_max = np.max(logits)
        exp_logits = np.exp(logits - logits_max)
        probs = exp_logits / np.sum(exp_logits)
        
        # Sample
        cum_probs = np.cumsum(probs)
        r = np.random.rand()
        next_token = np.searchsorted(cum_probs, r)
        
        # Concatenar
        idx = np.concatenate([idx, np.array([[next_token]], dtype=np.int32)], axis=1)
        
        # Parar se gerar EOS
        if dataset.id_to_char.get(next_token) == dataset.EOS_TOKEN:
            break
    
    # Decodificar
    full_text = dataset.decode(idx[0])
    
    # Extrair apenas a parte PT (após |)
    if dataset.SEP_TOKEN in full_text:
        pt_part = full_text.split(dataset.SEP_TOKEN)[1]
        pt_part = pt_part.replace(dataset.EOS_TOKEN, '').strip()
        return pt_part
    
    return full_text


def evaluate_translation(model: NanoGPT, dataset: TranslationDataset, n_samples: int = 20):
    """Avalia qualidade da tradução."""
    print(f"\n{'='*80}")
    print(f"AVALIAÇÃO: Tradução EN→PT")
    print(f"{'='*80}")
    
    # Selecionar amostras aleatórias
    indices = np.random.choice(len(dataset.pairs), size=n_samples, replace=False)
    
    correct = 0
    total = 0
    
    print(f"\nTraduções (amostra de {n_samples}):")
    print("-" * 80)
    
    for idx in indices:
        en_word, pt_gold = dataset.pairs[idx]
        
        # Traduzir
        pt_pred = translate(model, dataset, en_word)
        
        # Verificar se está correto (pode ser sinônimo)
        is_correct = (pt_pred == pt_gold) or (pt_pred in pt_gold) or (pt_gold in pt_pred)
        
        if is_correct:
            correct += 1
        
        total += 1
        
        status = "✓" if is_correct else "✗"
        print(f"  {status} {en_word:<15} -> {pt_pred:<15} (gold: {pt_gold})")
    
    accuracy = correct / total * 100
    
    print(f"\n{'='*80}")
    print(f"RESULTADO:")
    print(f"  Acertos: {correct}/{total} ({accuracy:.1f}%)")
    print(f"{'='*80}")
    
    return accuracy


def main():
    print("\n" + "=" * 80)
    print("NanoGPT de Tradução EN→PT")
    print("=" * 80)
    
    # 1. Carregar dataset
    dataset = TranslationDataset(DB_PATH)
    dataset.load_from_graph(max_pairs=5000)
    
    # 2. Treinar modelo
    model, losses = train_translation_model(dataset, n_steps=500)
    
    # 3. Avaliar
    accuracy = evaluate_translation(model, dataset, n_samples=20)
    
    # 4. Testar com palavras específicas
    print(f"\n{'='*80}")
    print("TESTES MANUAIS")
    print(f"{'='*80}")
    
    test_words = ["love", "happy", "house", "water", "book"]
    
    for word in test_words:
        translation = translate(model, dataset, word)
        print(f"  {word} -> {translation}")
    
    print("\n" + "=" * 80)
    print("[x] Experimento de tradução concluído!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
