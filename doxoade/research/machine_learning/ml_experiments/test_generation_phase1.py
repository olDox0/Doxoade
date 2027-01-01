"""
Teste de geração com modelo regularizado (Fase 1)
Compara qualidade do texto gerado vs baseline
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
    extract_params_and_grads,  # CORRIGIDO: importar como função standalone
)
from doxoade.research.machine_learning.ml_experiments.test_translation_nano_gpt import TranslationDataset


def generate_text(model, tokenizer, input_text, max_new_tokens=20, temperature=0.8):
    """Gera texto a partir de um input"""
    # Codificar input
    input_tokens = tokenizer.encode(input_text)
    idx = np.array(input_tokens, dtype=np.int32).reshape(1, -1)
    
    # Gerar tokens
    for _ in range(max_new_tokens):
        # Crop se necessário
        if idx.shape[1] > model.config.block_size:
            idx = idx[:, -model.config.block_size:]
        
        # Forward (sem dropout na geração)
        logits, _, _ = model.forward(idx, targets=None, training=False)
        
        # Pegar último logit
        logits = logits[:, -1, :] / temperature
        
        # Softmax
        probs = np.exp(logits - np.max(logits, axis=-1, keepdims=True))
        probs = probs / np.sum(probs, axis=-1, keepdims=True)
        
        # Sample
        next_token = np.random.choice(probs.shape[-1], p=probs[0])
        
        # Concatenar
        idx = np.concatenate([idx, np.array([[next_token]], dtype=np.int32)], axis=1)
        
        # Parar se gerar EOS
        if tokenizer.id_to_char[next_token] == tokenizer.EOS_TOKEN:
            break
    
    # Decodificar
    return tokenizer.decode(idx[0])


def test_generation():
    """Testa geração com modelo regularizado"""
    print("\n" + "="*80)
    print("TESTE DE GERAÇÃO - FASE 1 (Regularização)")
    print("="*80)
    
    # Carregar dataset
    DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"
    dataset = TranslationDataset(DB_PATH)
    dataset.load_from_graph(max_pairs=1000)
    
    # Configuração Fase 1
    config = NanoGPTConfig(
        vocab_size=dataset.vocab_size,
        block_size=64,
        n_layer=2,
        n_head=2,
        n_embd=32,
        bias=False
    )
    
    # Criar modelo regularizado
    model = RegularizedNanoGPT(config, dropout_rate=0.3)
    
    # Treinar rapidamente (apenas 100 steps para teste)
    print("\nTreinando modelo (100 steps)...")
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.5, decay_2d_only=True)
    
    for step in range(100):
        x, y = dataset.get_batch(batch_size=4, block_size=config.block_size)
        
        # Forward
        logits, loss, hidden_states = model.forward(x, y, training=True)
        
        # Backward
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
        
        # CORRIGIDO: usar função standalone
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        if step % 20 == 0:
            print(f"  Step {step}/100 | Loss: {loss:.4f}")
    
    # Testar geração
    print("\n" + "-"*80)
    print("TESTES DE GERAÇÃO")
    print("-"*80)
    
    test_cases = [
        ("love|", "amor"),
        ("happy|", "feliz"),
        ("house|", "casa"),
        ("water|", "água"),
        ("book|", "livro"),
    ]
    
    for input_en, expected_pt in test_cases:
        generated = generate_text(model, dataset, input_en, max_new_tokens=15, temperature=0.5)
        
        # Extrair parte PT
        if "|" in generated:
            parts = generated.split("|")
            if len(parts) > 1:
                generated_pt = parts[1].replace(".", "").strip()
            else:
                generated_pt = "?"
        else:
            generated_pt = "?"
        
        # Verificar se está correto
        is_correct = (generated_pt == expected_pt) or (expected_pt in generated_pt)
        status = "✓" if is_correct else "✗"
        
        print(f"\n{status} Input: {input_en}")
        print(f"  Esperado: {expected_pt}")
        print(f"  Gerado:   {generated_pt}")
        print(f"  Full:     {generated}")
    
    print("\n" + "="*80)
    print("ANÁLISE")
    print("="*80)
    print("\nComparar qualidade das traduções geradas:")
    print("- Baseline (sem regularização): gerava texto incoerente")
    print("- Fase 1 (com regularização): deve gerar traduções mais coerentes")
    print("\nSe as traduções ainda forem ruins, considerar:")
    print("1. Reduzir dropout para 0.1-0.2")
    print("2. Reduzir weight_decay para 0.3")
    print("3. Aumentar dataset (mais pares de tradução)")
    print("="*80)


if __name__ == "__main__":
    test_generation()
