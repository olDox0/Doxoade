# debug_translation.py
# Debug do problema de tradução
import sys
import numpy as np
import sqlite3
import re
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from test_translation_nano_gpt import TranslationDataset, train_translation_model
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_stable import nano_gpt_forward_stable
from doxoade.research.machine_learning.ml_core.from_scratch.gelu_approx import GeluMode


def debug_dataset(dataset: TranslationDataset):
    """Analisa o dataset para identificar problemas."""
    print("\n" + "=" * 80)
    print("DEBUG: Análise do Dataset")
    print("=" * 80)
    
    # 1. Estatísticas de comprimento
    en_lengths = [len(en) for en, pt in dataset.pairs]
    pt_lengths = [len(pt) for en, pt in dataset.pairs]
    
    print(f"\nComprimento das palavras:")
    print(f"  EN: min={min(en_lengths)}, max={max(en_lengths)}, mean={np.mean(en_lengths):.1f}")
    print(f"  PT: min={min(pt_lengths)}, max={max(pt_lengths)}, mean={np.mean(pt_lengths):.1f}")
    
    # 2. Exemplos de pares
    print(f"\nExemplos de pares (primeiros 10):")
    for i, (en, pt) in enumerate(dataset.pairs[:10]):
        print(f"  {i+1}. '{en}' -> '{pt}'")
    
    # 3. Verificar formato de treino
    print(f"\nFormato de treino (exemplo):")
    x, y = dataset.create_training_sample(0, block_size=64)
    print(f"  x (input):  {dataset.decode(x)}")
    print(f"  y (target): {dataset.decode(y)}")
    
    # 4. Verificar se há pares problemáticos
    empty_pt = [(en, pt) for en, pt in dataset.pairs if not pt.strip()]
    print(f"\nPares com PT vazio: {len(empty_pt)}")
    if empty_pt:
        print(f"  Exemplos: {empty_pt[:5]}")
    
    # 5. Distribuição de caracteres
    print(f"\nDistribuição de caracteres no vocabulário:")
    for i, char in enumerate(sorted(dataset.id_to_char.values())[:20]):
        print(f"  {i}: '{char}'")


def debug_generation(model, dataset: TranslationDataset):
    """Analisa a geração para identificar problemas."""
    print("\n" + "=" * 80)
    print("DEBUG: Análise da Geração")
    print("=" * 80)
    
    test_words = ["love", "happy", "house", "water", "book"]
    
    for word in test_words:
        print(f"\n--- Traduzindo '{word}' ---")
        
        # Codificar input
        input_text = f"{word}{dataset.SEP_TOKEN}"
        input_tokens = dataset.encode(input_text)
        
        print(f"  Input tokens: {input_tokens}")
        print(f"  Input decoded: '{dataset.decode(input_tokens)}'")
        
        # Gerar token por token
        idx = input_tokens.reshape(1, -1).astype(np.int32)
        
        print(f"  Gerando tokens:")
        for step in range(20):
            # Crop se necessário
            if idx.shape[1] > model.config.block_size:
                idx = idx[:, -model.config.block_size:]
            
            # Forward
            logits, _, _ = nano_gpt_forward_stable(model, idx, targets=None, gelu_mode=GeluMode.SIGMOID_FAST)
            
            # Pegar último logit
            last_logits = logits[0, -1, :]
            
            # Softmax
            logits_max = np.max(last_logits)
            exp_logits = np.exp(last_logits - logits_max)
            probs = exp_logits / np.sum(exp_logits)
            
            # Top 5 tokens
            top_k = 5
            top_indices = np.argsort(probs)[-top_k:][::-1]
            
            print(f"    Step {step}: top {top_k} probs = {[(dataset.id_to_char[i], f'{probs[i]:.3f}') for i in top_indices]}")
            
            # Sample
            temperature = 0.5
            logits_temp = last_logits / temperature
            logits_max = np.max(logits_temp)
            exp_logits = np.exp(logits_temp - logits_max)
            probs = exp_logits / np.sum(exp_logits)
            
            cum_probs = np.cumsum(probs)
            r = np.random.rand()
            next_token = np.searchsorted(cum_probs, r)
            
            print(f"           sampled: '{dataset.id_to_char[next_token]}' (token {next_token})")
            
            # Concatenar
            idx = np.concatenate([idx, np.array([[next_token]], dtype=np.int32)], axis=1)
            
            # Parar se gerar EOS
            if dataset.id_to_char.get(next_token) == dataset.EOS_TOKEN:
                print(f"           [EOS gerado]")
                break
        
        # Decodificar resultado
        full_text = dataset.decode(idx[0])
        print(f"  Resultado completo: '{full_text}'")
        
        if dataset.SEP_TOKEN in full_text:
            pt_part = full_text.split(dataset.SEP_TOKEN)[1]
            pt_part = pt_part.replace(dataset.EOS_TOKEN, '').strip()
            print(f"  PT extraído: '{pt_part}'")


def main():
    print("\n" + "=" * 80)
    print("DEBUG: Problema de Tradução EN→PT")
    print("=" * 80)
    
    # 1. Carregar dataset
    DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"
    dataset = TranslationDataset(DB_PATH)
    dataset.load_from_graph(max_pairs=1000)  # Dataset menor para debug
    
    # 2. Analisar dataset
    debug_dataset(dataset)
    
    # 3. Treinar modelo (poucos steps para debug)
    print("\n" + "=" * 80)
    print("TREINO (50 steps para debug)")
    print("=" * 80)
    model, losses = train_translation_model(dataset, n_steps=50)
    
    # 4. Analisar geração
    debug_generation(model, dataset)
    
    print("\n" + "=" * 80)
    print("CONCLUSÕES")
    print("=" * 80)
    print("""
    Problemas identificados:
    1. Verificar se o dataset tem pares válidos
    2. Verificar se o formato 'en|pt.' está correto
    3. Verificar se o modelo está gerando EOS muito cedo
    4. Verificar se a temperatura está adequada
    
    Próximos passos:
    - Aumentar dataset (5000+ pares)
    - Aumentar steps de treino (500+)
    - Ajustar temperatura (0.5-0.8)
    - Verificar se há overfitting
    """)
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
