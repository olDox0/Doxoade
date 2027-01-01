# test_multi_head_experiment.py
# Experimento 1: Testar diferentes números de heads
# Objetivo: Validar se mais heads melhora aprendizado few-shot
import sys
import time
import numpy as np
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
from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
    prepare_shakespeare_data, NanoGPTDataLoader
)


def train_model_with_n_heads(n_heads: int, n_tokens: int = 500, n_steps: int = 200):
    """Treina modelo com número específico de heads."""
    print(f"\n{'='*80}")
    print(f"TREINO: {n_heads} heads, {n_tokens} tokens, {n_steps} steps")
    print(f"{'='*80}")
    
    reset_global_pool()
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    data_subset = loader.train_data[:n_tokens]
    
    # Configuração com n_heads variável
    # Ajustar n_embd para ser divisível por n_heads
    n_embd = 64
    while n_embd % n_heads != 0:
        n_embd += 8  # Incrementar até ser divisível
    
    config = NanoGPTConfig(
        vocab_size=57,
        block_size=64,
        n_layer=4,
        n_head=n_heads,
        n_embd=n_embd,
        bias=False
    )
    
    model = NanoGPT(config)
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    print(f"Configuração: n_layer=4, n_head={n_heads}, n_embd={n_embd}")
    print(f"Parâmetros: {model.get_num_params() / 1e6:.3f}M")
    
    # Treinar
    losses = []
    t0 = time.perf_counter()
    
    for step in range(n_steps):
        # Sample batch
        if len(data_subset) < config.block_size + 1:
            break
        
        max_start = len(data_subset) - config.block_size
        ix = np.random.randint(0, max_start, size=4)
        
        x = np.stack([data_subset[i:i + config.block_size].astype(np.int64) for i in ix])
        y = np.stack([data_subset[i + 1:i + 1 + config.block_size].astype(np.int64) for i in ix])
        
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
    
    return model, loader, losses, t1 - t0


def generate_text(model: NanoGPT, loader: NanoGPTDataLoader, 
                  prompt: str = "\n", max_new_tokens: int = 200,
                  temperature: float = 0.8, top_k: int = 40) -> str:
    """Gera texto a partir de um prompt."""
    # Codificar prompt
    prompt_tokens = loader.encode(prompt)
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
    return loader.decode(idx[0])


def analyze_generation(text: str, loader: NanoGPTDataLoader) -> dict:
    """Analisa qualidade da geração."""
    # Métricas básicas
    n_chars = len(text)
    n_tokens = len(loader.encode(text))
    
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
        'n_tokens': n_tokens,
        'unique_chars': unique_chars,
        'entropy': entropy,
        'n_words': n_words,
        'unique_words': unique_words,
        'vocab_richness': unique_words / max(1, n_words),
        'n_lines': n_lines,
        'patterns': shakespeare_patterns,
    }


def run_experiment(n_heads: int):
    """Executa experimento completo para um número de heads."""
    # Treinar
    model, loader, losses, train_time = train_model_with_n_heads(n_heads, n_tokens=500, n_steps=200)
    
    # Gerar texto com diferentes temperaturas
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
                model, loader,
                prompt=prompt,
                max_new_tokens=150,
                temperature=config['temperature'],
                top_k=40
            )
            
            metrics = analyze_generation(text, loader)
            
            all_results.append({
                'prompt': prompt,
                'config': config['label'],
                'text': text,
                'metrics': metrics,
            })
    
    # Calcular métricas médias
    avg_entropy = np.mean([r['metrics']['entropy'] for r in all_results])
    avg_richness = np.mean([r['metrics']['vocab_richness'] for r in all_results])
    avg_dialogues = np.mean([r['metrics']['patterns']['dialogue_markers'] for r in all_results])
    avg_capitalized = np.mean([r['metrics']['patterns']['capitalized_words'] for r in all_results])
    
    return {
        'n_heads': n_heads,
        'n_embd': model.config.n_embd,
        'n_params': model.get_num_params() / 1e6,
        'train_time': train_time,
        'loss_initial': losses[0],
        'loss_final': losses[-1],
        'loss_reduction': (losses[0] - losses[-1]) / losses[0] * 100,
        'avg_entropy': avg_entropy,
        'avg_richness': avg_richness,
        'avg_dialogues': avg_dialogues,
        'avg_capitalized': avg_capitalized,
        'sample_texts': [r['text'] for r in all_results[:3]],  # Primeiras 3 amostras
    }


def main():
    print("\n" + "=" * 80)
    print("EXPERIMENTO 1: Múltiplos Heads")
    print("=" * 80)
    
    # Configurações a testar
    n_heads_list = [4, 8, 13, 16]
    
    all_experiments = []
    
    for n_heads in n_heads_list:
        result = run_experiment(n_heads)
        all_experiments.append(result)
    
    # Relatório comparativo
    print("\n" + "=" * 80)
    print("RELATÓRIO COMPARATIVO")
    print("=" * 80)
    
    print(f"\n{'Heads':<8} {'n_embd':<8} {'Params':<10} {'Loss Red':<12} {'Entropy':<10} {'Dialogues':<12} {'Time':<10}")
    print("-" * 80)
    
    for exp in all_experiments:
        print(f"{exp['n_heads']:<8} {exp['n_embd']:<8} {exp['n_params']:<10.3f}M "
              f"{exp['loss_reduction']:<12.2f}% {exp['avg_entropy']:<10.2f} "
              f"{exp['avg_dialogues']:<12.1f} {exp['train_time']:<10.1f}s")
    
    # Análise
    print("\n" + "=" * 80)
    print("ANÁLISE")
    print("=" * 80)
    
    # Encontrar melhor configuração
    best_by_loss = max(all_experiments, key=lambda x: x['loss_reduction'])
    best_by_entropy = min(all_experiments, key=lambda x: abs(x['avg_entropy'] - 3.5))  # Ideal: 3.0-4.0
    best_by_dialogues = max(all_experiments, key=lambda x: x['avg_dialogues'])
    
    print(f"\nMelhor por redução de loss: {best_by_loss['n_heads']} heads ({best_by_loss['loss_reduction']:.2f}%)")
    print(f"Melhor por entropia (ideal 3.0-4.0): {best_by_entropy['n_heads']} heads ({best_by_entropy['avg_entropy']:.2f} bits)")
    print(f"Melhor por diálogos detectados: {best_by_dialogues['n_heads']} heads ({best_by_dialogues['avg_dialogues']:.1f})")
    
    # Amostras de texto
    print("\n" + "=" * 80)
    print("AMOSTRAS DE TEXTO GERADO")
    print("=" * 80)
    
    for exp in all_experiments:
        print(f"\n--- {exp['n_heads']} heads ---")
        for i, text in enumerate(exp['sample_texts'][:2], 1):
            print(f"\n[Amostra {i}]")
            print(text[:200] + "..." if len(text) > 200 else text)
    
    # Conclusão
    print("\n" + "=" * 80)
    print("CONCLUSÃO")
    print("=" * 80)
    
    # Verificar se mais heads melhorou
    baseline = all_experiments[0]  # 4 heads
    best_overall = max(all_experiments, key=lambda x: x['loss_reduction'] + x['avg_dialogues'] * 10)
    
    if best_overall['n_heads'] > baseline['n_heads']:
        improvement_loss = best_overall['loss_reduction'] - baseline['loss_reduction']
        improvement_dialogues = best_overall['avg_dialogues'] - baseline['avg_dialogues']
        
        print(f"\n[x] Mais heads melhorou o few-shot learning!")
        print(f"    Melhor configuração: {best_overall['n_heads']} heads")
        print(f"    Melhoria na redução de loss: +{improvement_loss:.2f}%")
        print(f"    Melhoria em diálogos detectados: +{improvement_dialogues:.1f}")
    else:
        print(f"\n[~] Mais heads não trouxe melhoria significativa")
        print(f"    Melhor configuração: {baseline['n_heads']} heads (baseline)")
    
    print(f"\n{'='*80}")
    print("[x] Experimento 1 concluído!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
