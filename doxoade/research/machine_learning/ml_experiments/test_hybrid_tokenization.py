# test_hybrid_tokenization.py
# Passo 1: Tokenização Híbrida (caracteres + padrões frequentes)
# Objetivo: Reduzir comprimento da sequência e melhorar aprendizado few-shot
import sys
import time
import numpy as np
from pathlib import Path
from collections import Counter
import pickle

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
from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
    prepare_shakespeare_data, NanoGPTDataLoader
)


class HybridTokenizer:
    """
    Tokenizador híbrido: caracteres + padrões frequentes.
    
    Estratégia:
    1. Identificar bigramas/trigramas mais frequentes no dataset
    2. Adicionar tokens estruturais especiais (ex: ": ", "\n\n")
    3. Construir vocabulário híbrido (caracteres + padrões)
    4. Codificar texto priorizando padrões longos primeiro
    """
    
    def __init__(self, top_n_patterns: int = 40):
        self.top_n_patterns = top_n_patterns
        self.char_to_id = {}
        self.id_to_char = {}
        self.pattern_to_id = {}
        self.id_to_pattern = {}
        self.vocab_size = 0
        
        # Tokens especiais
        self.special_tokens = [
            ": ",      # Marcador de diálogo
            "\n\n",    # Quebra de parágrafo
            ". ",      # Fim de frase
            ", ",      # Separação
            "  ",      # Espaço duplo
        ]
    
    def build_vocab(self, text: str):
        """Constrói vocabulário híbrido a partir do texto."""
        print(f"\nConstruindo vocabulário híbrido...")
        print(f"Texto de treino: {len(text)} caracteres")
        
        # 1. Identificar caracteres únicos
        unique_chars = sorted(list(set(text)))
        print(f"Caracteres únicos: {len(unique_chars)}")
        
        # 2. Mapear caracteres para IDs
        self.char_to_id = {ch: i for i, ch in enumerate(unique_chars)}
        self.id_to_char = {i: ch for i, ch in enumerate(unique_chars)}
        
        # 3. Adicionar tokens especiais primeiro
        self.pattern_to_id = {}
        next_id = len(unique_chars)
        
        for pattern in self.special_tokens:
            if pattern in text:
                self.pattern_to_id[pattern] = next_id
                next_id += 1
        
        # 4. Identificar bigramas mais frequentes
        bigrams = Counter()
        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            if bigram not in self.pattern_to_id:  # Não duplicar especiais
                bigrams[bigram] += 1
        
        # 5. Identificar trigramas mais frequentes
        trigrams = Counter()
        for i in range(len(text) - 2):
            trigram = text[i:i+3]
            if trigram not in self.pattern_to_id:  # Não duplicar especiais
                trigrams[trigram] += 1
        
        # 6. Selecionar top padrões (priorizando trigramas sobre bigramas)
        top_trigrams = trigrams.most_common(self.top_n_patterns // 2)
        top_bigrams = bigrams.most_common(self.top_n_patterns // 2)
        
        for pattern, count in top_trigrams + top_bigrams:
            if pattern not in self.pattern_to_id and count >= 5:  # Mínimo 5 ocorrências
                self.pattern_to_id[pattern] = next_id
                next_id += 1
        
        self.id_to_pattern = {v: k for k, v in self.pattern_to_id.items()}
        
        # 7. Calcular vocab_size total
        self.vocab_size = len(unique_chars) + len(self.pattern_to_id)
        
        print(f"Tokens especiais: {len(self.special_tokens)}")
        print(f"Padrões frequentes adicionados: {len(self.pattern_to_id) - len(self.special_tokens)}")
        print(f"Vocabulário total: {self.vocab_size} tokens")
        
        # Mostrar alguns exemplos
        print(f"\nExemplos de padrões adicionados:")
        for i, (pattern, token_id) in enumerate(list(self.pattern_to_id.items())[:10]):
            print(f"  '{pattern}' -> token {token_id}")
    
    def encode(self, text: str) -> np.ndarray:
        """Codifica texto em tokens híbridos."""
        tokens = []
        i = 0
        
        while i < len(text):
            # Tentar matching com padrões longos primeiro
            matched = False
            
            # Verificar padrões (ordenados por comprimento, maior primeiro)
            for pattern in sorted(self.pattern_to_id.keys(), key=len, reverse=True):
                if text[i:i+len(pattern)] == pattern:
                    tokens.append(self.pattern_to_id[pattern])
                    i += len(pattern)
                    matched = True
                    break
            
            # Se não encontrou padrão, usar caractere individual
            if not matched:
                char = text[i]
                tokens.append(self.char_to_id[char])
                i += 1
        
        return np.array(tokens, dtype=np.int64)
    
    def decode(self, tokens: np.ndarray) -> str:
        """Decodifica tokens em texto."""
        text = []
        for token in tokens:
            token_id = int(token)
            
            if token_id in self.id_to_pattern:
                text.append(self.id_to_pattern[token_id])
            elif token_id in self.id_to_char:
                text.append(self.id_to_char[token_id])
            else:
                text.append('?')  # Token desconhecido
        
        return ''.join(text)
    
    def save(self, filepath: str):
        """Salva o tokenizador."""
        data = {
            'char_to_id': self.char_to_id,
            'id_to_char': self.id_to_char,
            'pattern_to_id': self.pattern_to_id,
            'id_to_pattern': self.id_to_pattern,
            'vocab_size': self.vocab_size,
        }
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
    
    def load(self, filepath: str):
        """Carrega o tokenizador."""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        self.char_to_id = data['char_to_id']
        self.id_to_char = data['id_to_char']
        self.pattern_to_id = data['pattern_to_id']
        self.id_to_pattern = data['id_to_pattern']
        self.vocab_size = data['vocab_size']


def train_model_with_hybrid_tokenizer(tokenizer: HybridTokenizer, n_tokens: int = 500, n_steps: int = 200):
    """Treina modelo com tokenizador híbrido."""
    print(f"\n{'='*80}")
    print(f"TREINO: Tokenização Híbrida, {n_tokens} tokens, {n_steps} steps")
    print(f"{'='*80}")
    
    reset_global_pool()
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    
    # Pegar texto bruto e tokenizar com híbrido
    raw_text = loader.decode(loader.train_data[:n_tokens])
    tokenized_data = tokenizer.encode(raw_text)
    
    print(f"Texto original: {len(raw_text)} caracteres")
    print(f"Tokens híbridos: {len(tokenized_data)} tokens")
    print(f"Compressão: {len(raw_text) / len(tokenized_data):.2f}x")
    
    # Configuração
    config = NanoGPTConfig(
        vocab_size=tokenizer.vocab_size,
        block_size=64,
        n_layer=4,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    print(f"Configuração: vocab_size={tokenizer.vocab_size}, n_layer=4, n_head=4, n_embd=64")
    print(f"Parâmetros: {model.get_num_params() / 1e6:.3f}M")
    
    # Treinar
    losses = []
    t0 = time.perf_counter()
    
    for step in range(n_steps):
        # Sample batch
        if len(tokenized_data) < config.block_size + 1:
            break
        
        max_start = len(tokenized_data) - config.block_size
        ix = np.random.randint(0, max_start, size=4)
        
        x = np.stack([tokenized_data[i:i + config.block_size] for i in ix])
        y = np.stack([tokenized_data[i + 1:i + 1 + config.block_size] for i in ix])
        
        # Forward
        logits, loss, hidden_states = nano_gpt_forward_stable(model, x, y, GeluMode.SIGMOID_FAST)
        
        # Backward
        logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
        exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        grad_logits = probs.reshape(logits.shape).copy()
        grad_logits.reshape(-1, logits.shape[-1])[np.arange(4 * config.block_size), y.reshape(-1)] -= 1.0
        grad_logits /= (4 * config.block_size)
        
        grads = nano_gpt_backward_stable(model, grad_logits, hidden_states)
        
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        losses.append(loss)
        
        if step % 50 == 0:
            print(f"  Step {step}/{n_steps} | Loss: {loss:.4f}")
    
    t1 = time.perf_counter()
    
    print(f"\nTreino concluído:")
    print(f"  Loss inicial: {losses[0]:.4f}")
    print(f"  Loss final: {losses[-1]:.4f}")
    print(f"  Redução: {(losses[0] - losses[-1]) / losses[0] * 100:.2f}%")
    print(f"  Tempo: {t1 - t0:.2f}s")
    
    return model, tokenizer, losses, t1 - t0


def generate_text(model: NanoGPT, tokenizer: HybridTokenizer, 
                  prompt: str = "\n", max_new_tokens: int = 200,
                  temperature: float = 0.8, top_k: int = 40) -> str:
    """Gera texto com tokenizador híbrido."""
    # Codificar prompt
    prompt_tokens = tokenizer.encode(prompt)
    idx = np.array(prompt_tokens, dtype=np.int32).reshape(1, -1)
    
    # Gerar tokens
    for _ in range(max_new_tokens):
        # Crop se necessário
        if idx.shape[1] > model.config.block_size:
            idx = idx[:, -model.config.block_size:]
        
        # Forward
        logits, _, _ = nano_gpt_forward_stable(model, idx, targets=None, gelu_mode=GeluMode.SIGMOID_FAST)
        
        # Pegar último logit e aplicar temperatura
        logits = logits[0, -1, :] / temperature
        
        # Top-k filtering
        if top_k is not None:
            v = np.sort(logits)[-top_k:]
            threshold = v[0]
            logits = np.where(logits < threshold, -np.inf, logits)
        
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
    
    # Decodificar
    return tokenizer.decode(idx[0])


def analyze_generation(text: str) -> dict:
    """Analisa qualidade da geração."""
    from collections import Counter
    
    # Métricas básicas
    n_chars = len(text)
    
    # Frequência de caracteres
    char_freq = Counter(text)
    unique_chars = len(char_freq)
    
    # Entropia (diversidade)
    probs = np.array(list(char_freq.values())) / n_chars
    entropy = -np.sum(probs * np.log2(probs + 1e-10))
    
    # Palavras (split simples)
    words = text.split()
    n_words = len(words)
    unique_words = len(set(words))
    
    # Linhas
    lines = text.split('\n')
    n_lines = len(lines)
    
    # Detectar padrões Shakespeare
    shakespeare_patterns = {
        'dialogue_markers': sum(1 for line in lines if ':' in line and len(line.split(':')[0]) < 30),
        'capitalized_words': sum(1 for word in words if word and word[0].isupper()),
        'punctuation': sum(1 for char in text if char in '.,;:!?'),
    }
    
    return {
        'n_chars': n_chars,
        'unique_chars': unique_chars,
        'entropy': entropy,
        'n_words': n_words,
        'unique_words': unique_words,
        'vocab_richness': unique_words / max(1, n_words),
        'n_lines': n_lines,
        'patterns': shakespeare_patterns,
    }


def main():
    print("\n" + "=" * 80)
    print("PASSO 1: TOKENIZAÇÃO HÍBRIDA")
    print("=" * 80)
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    full_text = loader.decode(loader.train_data)
    
    # 1. Construir tokenizador híbrido
    tokenizer = HybridTokenizer(top_n_patterns=40)
    tokenizer.build_vocab(full_text)
    
    # Salvar tokenizador
    tokenizer_path = "doxoade/research/machine_learning/data/hybrid_tokenizer.pkl"
    tokenizer.save(tokenizer_path)
    print(f"\nTokenizador salvo em: {tokenizer_path}")
    
    # 2. Testar encode/decode
    test_text = "First Citizen:\nBefore we proceed any further, hear me speak."
    encoded = tokenizer.encode(test_text)
    decoded = tokenizer.decode(encoded)
    
    print(f"\nTeste de encode/decode:")
    print(f"  Original: '{test_text}'")
    print(f"  Tokens: {encoded}")
    print(f"  Decodificado: '{decoded}'")
    print(f"  Match: {test_text == decoded}")
    
    # 3. Treinar modelo
    model, tokenizer, losses, train_time = train_model_with_hybrid_tokenizer(
        tokenizer, n_tokens=500, n_steps=200
    )
    
    # 4. Gerar texto
    print(f"\n{'='*80}")
    print("GERAÇÃO DE TEXTO")
    print(f"{'='*80}")
    
    prompts = ["\n", "First Citizen:", "KING RICHARD III:"]
    configs = [
        {'temperature': 0.5, 'label': 'Conservador'},
        {'temperature': 0.8, 'label': 'Balanceado'},
        {'temperature': 1.2, 'label': 'Criativo'},
    ]
    
    all_results = []
    
    for prompt in prompts:
        for config in configs:
            np.random.seed(42)
            
            text = generate_text(
                model, tokenizer,
                prompt=prompt,
                max_new_tokens=150,
                temperature=config['temperature'],
                top_k=40
            )
            
            metrics = analyze_generation(text)
            
            all_results.append({
                'prompt': prompt,
                'config': config['label'],
                'text': text,
                'metrics': metrics,
            })
            
            print(f"\n--- {config['label']} (prompt: {repr(prompt)}) ---")
            print(text[:300] + "..." if len(text) > 300 else text)
            print(f"\nMétricas:")
            print(f"  Entropia: {metrics['entropy']:.2f} bits")
            print(f"  Diálogos: {metrics['patterns']['dialogue_markers']}")
    
    # 5. Análise comparativa
    print(f"\n{'='*80}")
    print("ANÁLISE COMPARATIVA")
    print(f"{'='*80}")
    
    avg_entropy = np.mean([r['metrics']['entropy'] for r in all_results])
    avg_dialogues = np.mean([r['metrics']['patterns']['dialogue_markers'] for r in all_results])
    avg_capitalized = np.mean([r['metrics']['patterns']['capitalized_words'] for r in all_results])
    
    print(f"\nTokenização Híbrida:")
    print(f"  Entropia média: {avg_entropy:.2f} bits")
    print(f"  Diálogos detectados: {avg_dialogues:.1f} por amostra")
    print(f"  Palavras capitalizadas: {avg_capitalized:.1f} por amostra")
    
    print(f"\nComparação com baseline (character-level):")
    print(f"  Baseline: entropia 3.79 bits, 0.8 diálogos")
    print(f"  Híbrido:  entropia {avg_entropy:.2f} bits, {avg_dialogues:.1f} diálogos")
    
    if avg_dialogues > 1.0:
        print(f"\n[x] Tokenização híbrida melhorou detecção de diálogos!")
    else:
        print(f"\n[~] Tokenização híbrida não trouxe melhoria significativa em diálogos")
    
    print(f"\n{'='*80}")
    print("[x] Passo 1 concluído!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
