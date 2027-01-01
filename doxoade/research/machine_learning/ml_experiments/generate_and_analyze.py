# generate_and_analyze.py
# Geração de texto e análise de qualidade do NanoGPT
# Objetivo: Validar visual e quantitativamente o aprendizado do modelo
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


def train_model(n_tokens: int = 500, n_steps: int = 200):
    """Treina o modelo com subset de dados."""
    print(f"\n{'='*80}")
    print(f"TREINO: {n_tokens} tokens, {n_steps} steps")
    print(f"{'='*80}")
    
    reset_global_pool()
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    data_subset = loader.train_data[:n_tokens]
    
    # Configuração
    config = NanoGPTConfig(
        vocab_size=57,
        block_size=64,
        n_layer=4,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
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
    
    return model, loader, losses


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
        
        # Forward (CORREÇÃO: unpack de 3 valores)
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


def generate_random_baseline(loader: NanoGPTDataLoader, n_tokens: int = 200) -> str:
    """Gera texto aleatório como baseline."""
    random_tokens = np.random.randint(0, loader.vocab_size, size=n_tokens)
    return loader.decode(random_tokens)


def main():
    print("\n" + "=" * 80)
    print("GERAÇÃO E ANÁLISE DE TEXTO")
    print("=" * 80)
    
    # Treinar modelo
    model, loader, losses = train_model(n_tokens=500, n_steps=200)
    
    # Prompts de teste
    prompts = [
        "\n",
        "First Citizen:",
        "KING RICHARD III:",
        "ROMEO:",
    ]
    
    # Parâmetros de geração
    configs = [
        {'temperature': 0.5, 'top_k': 40, 'label': 'Conservador (temp=0.5)'},
        {'temperature': 0.8, 'top_k': 40, 'label': 'Balanceado (temp=0.8)'},
        {'temperature': 1.2, 'top_k': 40, 'label': 'Criativo (temp=1.2)'},
    ]
    
    # Gerar e analisar
    all_results = []
    
    for prompt in prompts:
        print(f"\n{'='*80}")
        print(f"PROMPT: {repr(prompt)}")
        print(f"{'='*80}")
        
        for config in configs:
            print(f"\n--- {config['label']} ---")
            
            # Gerar 3 amostras
            for sample_idx in range(3):
                np.random.seed(42 + sample_idx)
                
                text = generate_text(
                    model, loader,
                    prompt=prompt,
                    max_new_tokens=150,
                    temperature=config['temperature'],
                    top_k=config['top_k']
                )
                
                # Analisar
                metrics = analyze_generation(text, loader)
                
                all_results.append({
                    'prompt': prompt,
                    'config': config['label'],
                    'sample': sample_idx,
                    'text': text,
                    'metrics': metrics,
                })
                
                print(f"\n[Amostra {sample_idx + 1}]")
                print(text[:300] + "..." if len(text) > 300 else text)
                print(f"\nMétricas:")
                print(f"  Caracteres: {metrics['n_chars']}")
                print(f"  Tokens: {metrics['n_tokens']}")
                print(f"  Entropia: {metrics['entropy']:.2f} bits")
                print(f"  Palavras únicas: {metrics['unique_words']}/{metrics['n_words']} ({metrics['vocab_richness']:.2%})")
                print(f"  Linhas: {metrics['n_lines']}")
                print(f"  Marcadores de diálogo: {metrics['patterns']['dialogue_markers']}")
                print(f"  Palavras capitalizadas: {metrics['patterns']['capitalized_words']}")
    
    # Baseline aleatório
    print(f"\n{'='*80}")
    print("BASELINE ALEATÓRIO")
    print(f"{'='*80}")
    
    random_text = generate_random_baseline(loader, n_tokens=150)
    random_metrics = analyze_generation(random_text, loader)
    
    print(f"\n{random_text}")
    print(f"\nMétricas:")
    print(f"  Entropia: {random_metrics['entropy']:.2f} bits")
    print(f"  Palavras únicas: {random_metrics['unique_words']}/{random_metrics['n_words']} ({random_metrics['vocab_richness']:.2%})")
    
    # Análise comparativa
    print(f"\n{'='*80}")
    print("ANÁLISE COMPARATIVA")
    print(f"{'='*80}")
    
    # Agrupar por configuração
    config_metrics = {}
    for result in all_results:
        config = result['config']
        if config not in config_metrics:
            config_metrics[config] = []
        config_metrics[config].append(result['metrics'])
    
    print(f"\n{'Configuração':<30} {'Entropia':<12} {'Vocab Richness':<15} {'Diálogos':<12}")
    print("-" * 70)
    
    for config, metrics_list in config_metrics.items():
        avg_entropy = np.mean([m['entropy'] for m in metrics_list])
        avg_richness = np.mean([m['vocab_richness'] for m in metrics_list])
        avg_dialogues = np.mean([m['patterns']['dialogue_markers'] for m in metrics_list])
        
        print(f"{config:<30} {avg_entropy:<12.2f} {avg_richness:<15.2%} {avg_dialogues:<12.1f}")
    
    print(f"{'Aleatório (baseline)':<30} {random_metrics['entropy']:<12.2f} {random_metrics['vocab_richness']:<15.2%} {0:<12.1f}")
    
    # Conclusão
    print(f"\n{'='*80}")
    print("CONCLUSÃO")
    print(f"{'='*80}")
    
    # CORREÇÃO: acessar 'metrics' dentro de cada resultado
    model_entropy = np.mean([r['metrics']['entropy'] for r in all_results])
    model_richness = np.mean([r['metrics']['vocab_richness'] for r in all_results])
    model_dialogues = np.mean([r['metrics']['patterns']['dialogue_markers'] for r in all_results])
    
    print(f"\nModelo treinado (500 tokens, 200 steps):")
    print(f"  Entropia média: {model_entropy:.2f} bits")
    print(f"  Vocab richness: {model_richness:.2%}")
    print(f"  Diálogos detectados: {model_dialogues:.1f} por amostra")
    
    print(f"\nBaseline aleatório:")
    print(f"  Entropia: {random_metrics['entropy']:.2f} bits")
    print(f"  Vocab richness: {random_metrics['vocab_richness']:.2%}")
    print(f"  Diálogos detectados: 0")
    
    # Análise qualitativa
    print(f"\n{'='*80}")
    print("ANÁLISE QUALITATIVA")
    print(f"{'='*80}")
    
    if model_dialogues > 0.5:
        print(f"\n[x] Modelo aprendeu estrutura de diálogo")
        print(f"    Detectou {model_dialogues:.1f} marcadores de diálogo por amostra")
    else:
        print(f"\n[~] Modelo não aprendeu estrutura de diálogo claramente")
    
    if model_richness > random_metrics['vocab_richness'] * 1.2:
        print(f"\n[x] Modelo tem vocabulário mais rico que baseline")
        print(f"    Richness: {model_richness:.2%} vs {random_metrics['vocab_richness']:.2%}")
    else:
        print(f"\n[~] Vocabulário similar ao baseline")
    
    if abs(model_entropy - random_metrics['entropy']) < 0.5:
        print(f"\n[~] Entropia similar ao baseline (modelo não muito restritivo)")
    elif model_entropy < random_metrics['entropy'] - 0.5:
        print(f"\n[x] Modelo mais restritivo que baseline (aprendeu padrões)")
    else:
        print(f"\n[~] Modelo mais diversificado que baseline")
    
    print(f"\n{'='*80}")
    print("[x] Geração e análise concluídas!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
