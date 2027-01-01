# debug_nan_issue.py
# Debug do NaN no loss com Softmax C + Memory Pool
import sys
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)
from doxoade.research.machine_learning.ml_core.from_scratch.gelu_approx import GeluMode
from doxoade.research.machine_learning.ml_core.from_scratch.memory_pool import (
    get_global_pool, reset_global_pool
)
from doxoade.research.machine_learning.ml_core.from_scratch.c_softmax.softmax_wrapper import (
    softmax_causal_forward,
    softmax_causal_forward_numpy,
    get_causal_mask,
    HAS_C_SOFTMAX
)


def debug_nan_step_by_step():
    """Debug passo a passo para encontrar onde surge o NaN."""
    print("\n" + "=" * 80)
    print("DEBUG: Investigando NaN no Loss")
    print("=" * 80)
    
    if not HAS_C_SOFTMAX:
        print("\n[!] Biblioteca C não disponível")
        return
    
    reset_global_pool()
    
    config = NanoGPTConfig(
        vocab_size=57,
        block_size=64,
        n_layer=4,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    
    B, T = 4, 64
    np.random.seed(42)
    x = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    y = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    
    # Importar funções do teste anterior
    from test_nano_gpt_softmax_c import (
        nano_gpt_forward_softmax_c,
        nano_gpt_backward_softmax_c,
        extract_params_and_grads
    )
    from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW
    
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    print("\nExecutando 10 steps com verificação detalhada...")
    
    for step in range(10):
        print(f"\n--- Step {step} ---")
        
        # Forward
        logits, loss, hidden_states = nano_gpt_forward_softmax_c(model, x, y, GeluMode.SIGMOID_FAST)
        
        # Verificar NaN nos logits
        if np.any(np.isnan(logits)):
            print(f"  [!] NaN detectado nos LOGITS")
            print(f"      Loss: {loss}")
            
            # Investigar onde veio o NaN
            print("\n  Investigando camadas...")
            for i, block_state in enumerate(hidden_states[:-1]):  # Excluir último (ln_f)
                attn_cache = block_state['attn_cache']
                att = attn_cache['cache_softmax']['att']
                
                if np.any(np.isnan(att)):
                    print(f"    [!] NaN no block {i} - Attention weights")
                    
                    # Verificar scores
                    scores = attn_cache['scores']
                    if np.any(np.isnan(scores)):
                        print(f"        [!] NaN nos scores (antes do softmax)")
                        print(f"            Max score: {np.max(scores[~np.isnan(scores)]) if np.any(~np.isnan(scores)) else 'all NaN'}")
                        print(f"            Min score: {np.min(scores[~np.isnan(scores)]) if np.any(~np.isnan(scores)) else 'all NaN'}")
                    else:
                        print(f"        [OK] Scores sem NaN (max: {np.max(scores):.2f}, min: {np.min(scores):.2f})")
                        print(f"        [!] Softmax C produziu NaN")
                        
                        # Testar softmax NumPy nos mesmos scores
                        mask = get_causal_mask(T)
                        att_numpy = softmax_causal_forward_numpy(scores, mask)
                        
                        if np.any(np.isnan(att_numpy)):
                            print(f"            [!] Softmax NumPy também produziu NaN")
                        else:
                            print(f"            [OK] Softmax NumPy funcionou (max: {np.max(att_numpy):.6f})")
                            print(f"            [!] Problema específico do Softmax C")
                
                mlp_cache = block_state['mlp_cache']
                gelu_cache = mlp_cache['cache_gelu']
                gelu_output = gelu_cache.get('x', None)
                
                if gelu_output is not None and np.any(np.isnan(gelu_output)):
                    print(f"    [!] NaN no block {i} - GELU output")
            
            break
        
        print(f"  Loss: {loss:.4f}")
        
        # Verificar NaN no backward
        logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
        exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        grad_logits = probs.reshape(logits.shape).copy()
        grad_logits.reshape(-1, logits.shape[-1])[np.arange(B*T), y.reshape(-1)] -= 1.0
        grad_logits /= (B * T)
        
        grads = nano_gpt_backward_softmax_c(model, grad_logits, hidden_states)
        
        # Verificar NaN nos gradientes
        has_nan_grad = False
        for name, grad in grads.items():
            if np.any(np.isnan(grad)):
                print(f"  [!] NaN no gradiente: {name}")
                has_nan_grad = True
        
        if has_nan_grad:
            break
        
        # Update
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        # Verificar NaN nos pesos após update
        has_nan_params = False
        for name, param in params.items():
            if np.any(np.isnan(param)):
                print(f"  [!] NaN no parâmetro após update: {name}")
                has_nan_params = True
        
        if has_nan_params:
            break
    
    print("\n" + "=" * 80)


def test_memory_pool_reuse():
    """Testa se o Memory Pool está causando problemas de reutilização."""
    print("\n" + "=" * 80)
    print("TESTE: Memory Pool Reuse Issue")
    print("=" * 80)
    
    reset_global_pool()
    pool = get_global_pool()
    
    # Simular múltiplas chamadas ao softmax
    B, n_head, T = 4, 4, 64
    scores = np.random.randn(B, n_head, T, T).astype(np.float32) * 0.1
    mask = get_causal_mask(T)
    
    print("\nExecutando 10 chamadas ao softmax C com buffer reutilizado...")
    
    for i in range(10):
        # Modificar scores para simular diferentes inputs
        scores_modified = scores * (i + 1) * 0.1
        
        # Chamar softmax com buffer do pool
        att_buf = pool.get('test_softmax_output', (B, n_head, T, T), np.float32)
        softmax_causal_forward(scores_modified, mask, att_buf)
        
        # Verificar NaN
        if np.any(np.isnan(att_buf)):
            print(f"  [!] NaN na iteração {i}")
            print(f"      Scores max: {np.max(scores_modified):.2f}")
            print(f"      Scores min: {np.min(scores_modified):.2f}")
            
            # Verificar se o buffer tinha valores antigos
            print(f"      Buffer antes (se não zerado): pode ter valores antigos")
            break
        else:
            print(f"  [OK] Iteração {i} - max: {np.max(att_buf):.6f}, min: {np.min(att_buf):.6f}")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    debug_nan_step_by_step()
    test_memory_pool_reuse()
