# test_few_shot_learning.py
# Teste de aprendizado eficiente com menos amostras
# Objetivo: Validar se o modelo aprende com menos dados
import sys
import time
import numpy as np
from pathlib import Path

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


def generate_shakespeare_subset(n_tokens: int):
    """Gera subset do Shakespeare para teste few-shot."""
    from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
        prepare_shakespeare_data, NanoGPTDataLoader
    )
    
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    
    # Pegar apenas n_tokens do dataset
    full_data = loader.train_data[:n_tokens]
    
    return full_data, loader


def test_few_shot_learning():
    """Testa aprendizado com diferentes quantidades de dados."""
    print("\n" + "=" * 80)
    print("TESTE: Few-Shot Learning (Aprendizado com Menos Amostras)")
    print("=" * 80)
    
    reset_global_pool()
    
    config = NanoGPTConfig(
        vocab_size=57,
        block_size=64,
        n_layer=4,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    # Testar com diferentes quantidades de tokens
    token_amounts = [100, 500, 1000, 2039]  # 2039 = dataset completo
    
    results = []
    
    for n_tokens in token_amounts:
        print(f"\n{'='*80}")
        print(f"Testando com {n_tokens} tokens")
        print(f"{'='*80}")
        
        # Gerar subset
        data_subset, loader = generate_shakespeare_subset(n_tokens)
        
        # Criar modelo
        model = NanoGPT(config)
        optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
        
        # Treinar
        n_steps = 50
        losses = []
        
        print(f"\nTreinando por {n_steps} steps...")
        t0 = time.perf_counter()
        
        for step in range(n_steps):
            # Sample batch do subset
            if len(data_subset) < config.block_size + 1:
                print(f"  [!] Dataset muito pequeno ({len(data_subset)} tokens)")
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
            
            if step % 10 == 0:
                print(f"  Step {step}/{n_steps} | Loss: {loss:.4f}")
        
        t1 = time.perf_counter()
        total_time = t1 - t0
        
        if len(losses) > 0:
            final_loss = losses[-1]
            reduction = (losses[0] - final_loss) / losses[0] * 100
            
            results.append({
                'n_tokens': n_tokens,
                'final_loss': final_loss,
                'reduction': reduction,
                'time': total_time,
            })
            
            print(f"\nResultado:")
            print(f"  Loss inicial: {losses[0]:.4f}")
            print(f"  Loss final: {final_loss:.4f}")
            print(f"  Redução: {reduction:.2f}%")
            print(f"  Tempo: {total_time:.2f}s")
        else:
            print(f"\n[!] Não foi possível treinar com {n_tokens} tokens")
    
    # Resumo
    print(f"\n{'='*80}")
    print("RESUMO: Few-Shot Learning")
    print(f"{'='*80}")
    
    print(f"\n{'Tokens':<10} {'Loss Final':<15} {'Redução':<15} {'Tempo':<15}")
    print("-" * 60)
    
    for r in results:
        print(f"{r['n_tokens']:<10} {r['final_loss']:<15.4f} {r['reduction']:<15.2f}% {r['time']:<15.2f}s")
    
    # Análise
    print(f"\n{'='*80}")
    print("ANÁLISE")
    print(f"{'='*80}")
    
    if len(results) >= 2:
        # Comparar menor vs maior dataset
        smallest = results[0]
        largest = results[-1]
        
        print(f"\nDataset menor ({smallest['n_tokens']} tokens):")
        print(f"  Loss: {smallest['final_loss']:.4f}")
        print(f"  Tempo: {smallest['time']:.2f}s")
        
        print(f"\nDataset maior ({largest['n_tokens']} tokens):")
        print(f"  Loss: {largest['final_loss']:.4f}")
        print(f"  Tempo: {largest['time']:.2f}s")
        
        loss_diff = abs(smallest['final_loss'] - largest['final_loss'])
        time_ratio = smallest['time'] / largest['time']
        
        print(f"\nDiferença de loss: {loss_diff:.4f}")
        print(f"Ratio de tempo: {time_ratio:.2f}x")
        
        if loss_diff < 0.5:
            print(f"\n[x] Few-shot learning funciona!")
            print(f"    Modelo aprende bem com poucos dados")
            print(f"    Diferença de loss é pequena ({loss_diff:.4f})")
        else:
            print(f"\n[~] Few-shot learning tem limitações")
            print(f"    Diferença de loss é significativa ({loss_diff:.4f})")
            print(f"    Mais dados ajudam, mas não é crítico")
    
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    test_few_shot_learning()
