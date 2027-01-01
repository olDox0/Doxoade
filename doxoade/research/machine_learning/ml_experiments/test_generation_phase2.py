"""
Fase 2: Ajustes para melhorar geração
- Aumentar dataset (5000 pares)
- Reduzir regularização (dropout 0.2, weight_decay 0.3)
- Treinar por mais steps (500)
"""
import sys
import numpy as np
from pathlib import Path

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


def generate_text(model, tokenizer, input_text, max_new_tokens=20, temperature=0.5):
    """Gera texto a partir de um input"""
    input_tokens = tokenizer.encode(input_text)
    idx = np.array(input_tokens, dtype=np.int32).reshape(1, -1)
    
    for _ in range(max_new_tokens):
        if idx.shape[1] > model.config.block_size:
            idx = idx[:, -model.config.block_size:]
        
        logits, _, _ = model.forward(idx, targets=None, training=False)
        logits = logits[:, -1, :] / temperature
        
        probs = np.exp(logits - np.max(logits, axis=-1, keepdims=True))
        probs = probs / np.sum(probs, axis=-1, keepdims=True)
        
        next_token = np.random.choice(probs.shape[-1], p=probs[0])
        idx = np.concatenate([idx, np.array([[next_token]], dtype=np.int32)], axis=1)
        
        if tokenizer.id_to_char[next_token] == tokenizer.EOS_TOKEN:
            break
    
    return tokenizer.decode(idx[0])


def test_generation_phase2():
    """Testa geração com ajustes da Fase 2"""
    print("\n" + "="*80)
    print("FASE 2: Ajustes para Melhor Geração")
    print("="*80)
    
    # Carregar dataset MAIOR
    DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"
    dataset = TranslationDataset(DB_PATH)
    dataset.load_from_graph(max_pairs=5000)  # AUMENTADO: 1000 → 5000
    
    # Configuração Fase 2
    config = NanoGPTConfig(
        vocab_size=dataset.vocab_size,
        block_size=64,
        n_layer=2,
        n_head=2,
        n_embd=32,
        bias=False
    )
    
    # Modelo com regularização REDUZIDA
    model = RegularizedNanoGPT(config, dropout_rate=0.2)  # REDUZIDO: 0.3 → 0.2
    
    # Treinar
    print("\nTreinando modelo (500 steps)...")
    print(f"Dataset: {len(dataset.pairs)} pares")
    print(f"Dropout: 0.2 (era 0.3)")
    print(f"Weight decay: 0.3 (era 0.5)")
    
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.3, decay_2d_only=True)  # REDUZIDO: 0.5 → 0.3
    
    for step in range(500):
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
            print(f"  Step {step}/500 | Loss: {loss:.4f}")
    
    # Testar geração
    print("\n" + "-"*80)
    print("TESTES DE GERAÇÃO - FASE 2")
    print("-"*80)
    
    test_cases = [
        ("love|", "amor"),
        ("happy|", "feliz"),
        ("house|", "casa"),
        ("water|", "água"),
        ("book|", "livro"),
    ]
    
    correct = 0
    for input_en, expected_pt in test_cases:
        generated = generate_text(model, dataset, input_en, max_new_tokens=15, temperature=0.5)
        
        if "|" in generated:
            parts = generated.split("|")
            if len(parts) > 1:
                generated_pt = parts[1].replace(".", "").strip()
            else:
                generated_pt = "?"
        else:
            generated_pt = "?"
        
        is_correct = (generated_pt == expected_pt) or (expected_pt in generated_pt)
        if is_correct:
            correct += 1
        
        status = "✓" if is_correct else "✗"
        print(f"\n{status} Input: {input_en}")
        print(f"  Esperado: {expected_pt}")
        print(f"  Gerado:   {generated_pt}")
    
    print("\n" + "="*80)
    print(f"RESULTADO: {correct}/{len(test_cases)} traduções corretas")
    print("="*80)
    
    if correct >= 3:
        print("\n[x] Fase 2 melhorou significativamente!")
        print("    Próximo passo: testar com dataset ainda maior (10k+ pares)")
    else:
        print("\n[~] Fase 2 não trouxe melhoria suficiente")
        print("    Considerar:")
        print("    1. Dataset ainda maior (10k+ pares)")
        print("    2. Modelo maior (4 layers, 4 heads, 64 embd)")
        print("    3. Treinar por mais steps (1000+)")
    
    print("="*80)


if __name__ == "__main__":
    test_generation_phase2()
