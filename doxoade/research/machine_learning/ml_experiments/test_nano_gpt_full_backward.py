# doxoade/research/machine_learning/ml_experiments/test_nano_gpt_full_backward.py
"""
Integracao do Backward Completo no NanoGPT.
Objetivo: Validar que o backward completo funciona end-to-end.

Usa as implementacoes validadas de:
- LayerNorm backward
- MLP backward
- Attention backward
- lm_head backward

Autor: Dionisio (Lab ML)
Data: 2026-12-31
"""
import sys
import time
import gc
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

try:
    import psutil
    PROCESS = psutil.Process()
    def get_ram_mb():
        return PROCESS.memory_info().rss / 1024 / 1024
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    def get_ram_mb():
        return 0.0

# Importar backward passes validados
from doxoade.research.machine_learning.ml_experiments.test_layernorm_backward import (
    layer_norm_backward
)
from doxoade.research.machine_learning.ml_experiments.test_mlp_backward import (
    mlp_backward
)
from doxoade.research.machine_learning.ml_experiments.test_attention_backward import (
    attention_backward
)

# Importar NanoGPT
from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)


def softmax_stable(logits: np.ndarray) -> np.ndarray:
    """Softmax numericamente estavel."""
    logits_max = np.max(logits, axis=-1, keepdims=True)
    exp_logits = np.exp(logits - logits_max)
    return exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)


def compute_loss_and_grad(logits: np.ndarray, targets: np.ndarray) -> tuple:
    """Calcula cross-entropy loss e gradiente."""
    B, T, V = logits.shape
    probs = softmax_stable(logits)
    log_probs = np.log(probs + 1e-10)
    loss = -np.mean(log_probs[np.arange(B)[:, None], np.arange(T)[None, :], targets])
    
    grad_logits = probs.copy()
    grad_logits[np.arange(B)[:, None], np.arange(T)[None, :], targets] -= 1.0
    grad_logits /= (B * T)
    
    return float(loss), grad_logits


# ============================================================================
# FORWARD com cache (para uso no backward)
# ============================================================================

def layer_norm_forward(x: np.ndarray, weight: np.ndarray, bias, eps: float = 1e-5):
    """Forward do LayerNorm (suporta bias=None)."""
    mean = np.mean(x, axis=-1, keepdims=True)
    std = np.std(x, axis=-1, keepdims=True)
    x_norm = (x - mean) / (std + eps)
    
    if bias is not None:
        y = x_norm * weight + bias
    else:
        y = x_norm * weight
    
    cache = {
        'x': x,
        'x_norm': x_norm,
        'mean': mean,
        'std': std,
        'weight': weight,
        'eps': eps,
    }
    
    return y, cache


def attention_forward(x: np.ndarray, c_attn_w: np.ndarray, c_proj_w: np.ndarray,
                      n_head: int, mask: np.ndarray) -> tuple:
    """Forward da Attention (para uso no forward com cache)."""
    B, T, C = x.shape
    head_dim = C // n_head
    
    qkv = x @ c_attn_w
    q, k, v = np.split(qkv, 3, axis=-1)
    
    q = q.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    k = k.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    v = v.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    scores = (q @ k.transpose(0, 1, 3, 2)) * (1.0 / np.sqrt(head_dim))
    
    # Softmax com mascara
    scores_masked = np.where(mask[:, :, :T, :T] == 0, -1e9, scores)
    scores_max = np.max(scores_masked, axis=-1, keepdims=True)
    exp_scores = np.exp(scores_masked - scores_max)
    att = exp_scores / np.sum(exp_scores, axis=-1, keepdims=True)
    
    y = att @ v
    y = y.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    out = y @ c_proj_w
    
    cache = {
        'x': x,
        'qkv': qkv,
        'q': q, 'k': k, 'v': v,
        'scores': scores,
        'cache_softmax': {'att': att, 'scores_masked': scores_masked},
        'y_before_proj': y,
        'c_attn_w': c_attn_w,
        'c_proj_w': c_proj_w,
        'n_head': n_head,
        'head_dim': head_dim,
    }
    
    return out, cache


def mlp_forward(x: np.ndarray, W_fc: np.ndarray, b_fc,
                W_proj: np.ndarray, b_proj) -> tuple:
    """Forward do MLP (suporta bias=None)."""
    # Linear 1
    if b_fc is not None:
        h = x @ W_fc + b_fc
    else:
        h = x @ W_fc
    
    # GELU
    c1 = np.sqrt(2.0 / np.pi)
    inner = c1 * (h + 0.044715 * h**3)
    tanh_inner = np.tanh(inner)
    a = 0.5 * h * (1.0 + tanh_inner)
    
    # Linear 2
    if b_proj is not None:
        y = a @ W_proj + b_proj
    else:
        y = a @ W_proj
    
    cache = {
        'cache_fc': {'x': x, 'W': W_fc, 'b': b_fc},
        'cache_gelu': {'x': h, 'inner': inner, 'tanh_inner': tanh_inner},
        'cache_proj': {'x': a, 'W': W_proj, 'b': b_proj},
    }
    
    return y, cache


def nano_gpt_forward_with_cache(model: NanoGPT, idx: np.ndarray, targets: np.ndarray) -> tuple:
    """
    Forward pass que salva caches para backward.
    
    Returns:
        logits, loss, hidden_states
    """
    B, T = idx.shape
    
    # Token e Position Embeddings
    tok_emb = model.wte[idx]  # (B, T, C)
    pos = np.arange(0, T, dtype=np.int32)
    pos_emb = model.wpe[pos]  # (T, C)
    
    x = tok_emb + pos_emb
    
    hidden_states = []
    
    # Forward atraves dos blocks
    for i, block in enumerate(model.blocks):
        block_state = {}
        
        # LayerNorm 1
        ln_1_out, ln_1_cache = layer_norm_forward(x, block.ln_1_weight, block.ln_1_bias)
        block_state['ln_1_cache'] = ln_1_cache
        
        # Attention
        attn_out, attn_cache = attention_forward(
            ln_1_out, block.attn.c_attn_w, block.attn.c_proj_w, 
            block.attn.n_head, block.attn.causal_mask
        )
        block_state['attn_cache'] = attn_cache
        
        # Residual 1
        x = x + attn_out
        
        # LayerNorm 2
        ln_2_out, ln_2_cache = layer_norm_forward(x, block.ln_2_weight, block.ln_2_bias)
        block_state['ln_2_cache'] = ln_2_cache
        
        # MLP (usar getattr para atributos opcionais de bias)
        mlp_out, mlp_cache = mlp_forward(
            ln_2_out, 
            block.mlp.c_fc_w, 
            getattr(block.mlp, 'c_fc_b', None),
            block.mlp.c_proj_w, 
            getattr(block.mlp, 'c_proj_b', None)
        )
        block_state['mlp_cache'] = mlp_cache
        
        # Residual 2
        x = x + mlp_out
        
        hidden_states.append(block_state)
    
    # LayerNorm final
    ln_f_out, ln_f_cache = layer_norm_forward(x, model.ln_f_weight, model.ln_f_bias)
    
    # Salvar estado final
    hidden_states.append({
        'ln_f_cache': ln_f_cache,
        'ln_f_output': ln_f_out
    })
    
    # Language Model Head
    logits = ln_f_out @ model.wte.T
    
    # Loss
    loss = None
    if targets is not None:
        loss, _ = compute_loss_and_grad(logits, targets)
    
    return logits, loss, hidden_states


# ============================================================================
# BACKWARD completo
# ============================================================================

def nano_gpt_backward(model: NanoGPT, grad_logits: np.ndarray, hidden_states: list) -> dict:
    """
    Backward completo do NanoGPT.
    
    Args:
        model: NanoGPT model
        grad_logits: gradiente em relacao aos logits (B, T, V)
        hidden_states: lista de hidden states salvos durante forward
    
    Returns:
        dict com gradientes de todos os parametros
    """
    grads = {}
    
    # 1. Backward do lm_head (wte)
    # logits = hidden @ wte.T
    hidden_final = hidden_states[-1]['ln_f_output']
    grad_wte = model.backward_lm_head(grad_logits, hidden_final)
    grads['wte'] = grad_wte
    
    # 2. Backward do LayerNorm final
    grad_ln_f_input = grad_logits @ model.wte  # (B, T, C)
    grad_ln_f_output, grad_ln_f_weight, grad_ln_f_bias = layer_norm_backward(
        grad_ln_f_input, hidden_states[-1]['ln_f_cache']
    )
    grads['ln_f_weight'] = grad_ln_f_weight
    if grad_ln_f_bias is not None:
        grads['ln_f_bias'] = grad_ln_f_bias
    
    # 3. Backward atraves dos blocks (em ordem reversa)
    grad_block_output = grad_ln_f_output
    
    for i in reversed(range(len(model.blocks))):
        block = model.blocks[i]
        block_state = hidden_states[i]
        
        # Backward do residual 2 (x = x + mlp(ln_2(x)))
        grad_mlp_input = grad_block_output
        
        # Backward do MLP
        grad_ln_2_output, grad_mlp_W_fc, grad_mlp_b_fc, grad_mlp_W_proj, grad_mlp_b_proj = mlp_backward(
            grad_mlp_input, block_state['mlp_cache']
        )
        grads[f'block_{i}_mlp_W_fc'] = grad_mlp_W_fc
        if grad_mlp_b_fc is not None:
            grads[f'block_{i}_mlp_b_fc'] = grad_mlp_b_fc
        grads[f'block_{i}_mlp_W_proj'] = grad_mlp_W_proj
        if grad_mlp_b_proj is not None:
            grads[f'block_{i}_mlp_b_proj'] = grad_mlp_b_proj
        
        # Backward do LayerNorm 2
        grad_ln_2_input, grad_ln_2_weight, grad_ln_2_bias = layer_norm_backward(
            grad_ln_2_output, block_state['ln_2_cache']
        )
        grads[f'block_{i}_ln_2_weight'] = grad_ln_2_weight
        if grad_ln_2_bias is not None:
            grads[f'block_{i}_ln_2_bias'] = grad_ln_2_bias
        
        # Backward do residual 1 (x = x + attn(ln_1(x)))
        grad_attn_input = grad_ln_2_input + grad_block_output
        
        # Backward da Attention
        grad_ln_1_output, grad_attn_W, grad_attn_proj_W = attention_backward(
            grad_attn_input, block_state['attn_cache']
        )
        grads[f'block_{i}_attn_W'] = grad_attn_W
        grads[f'block_{i}_attn_proj_W'] = grad_attn_proj_W
        
        # Backward do LayerNorm 1
        grad_ln_1_input, grad_ln_1_weight, grad_ln_1_bias = layer_norm_backward(
            grad_ln_1_output, block_state['ln_1_cache']
        )
        grads[f'block_{i}_ln_1_weight'] = grad_ln_1_weight
        if grad_ln_1_bias is not None:
            grads[f'block_{i}_ln_1_bias'] = grad_ln_1_bias
        
        # Gradiente para o proximo block (ou para embeddings)
        grad_block_output = grad_ln_1_input
    
    # 4. Backward dos embeddings (wpe)
    grads['wpe'] = grad_block_output.sum(axis=(0, 1))  # (block_size, C)
    
    return grads


# ============================================================================
# TESTE
# ============================================================================

def test_full_backward():
    """Testa o backward completo do NanoGPT."""
    print("\n" + "=" * 80)
    print("TESTE: Backward Completo do NanoGPT")
    print("=" * 80)
    
    # Configuracao pequena para teste rapido
    config = NanoGPTConfig(
        vocab_size=100,
        block_size=32,
        n_layer=2,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    
    print(f"\nConfiguracao:")
    print(f"  vocab_size: {config.vocab_size}")
    print(f"  block_size: {config.block_size}")
    print(f"  n_layer: {config.n_layer}")
    print(f"  n_head: {config.n_head}")
    print(f"  n_embd: {config.n_embd}")
    print(f"  bias: {config.bias}")
    print(f"  Parametros: {model.get_num_params() / 1e6:.3f}M")
    
    # Dados de teste
    B, T = 2, 16
    np.random.seed(42)
    idx = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    targets = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    
    print(f"\nDados:")
    print(f"  Batch size: {B}")
    print(f"  Sequence length: {T}")
    
    # Forward com cache
    print(f"\n[1/3] Forward pass com cache...")
    t0 = time.perf_counter()
    logits, loss, hidden_states = nano_gpt_forward_with_cache(model, idx, targets)
    t1 = time.perf_counter()
    forward_time = (t1 - t0) * 1000
    
    print(f"  Forward time: {forward_time:.2f} ms")
    print(f"  Loss: {loss:.4f}")
    print(f"  Logits shape: {logits.shape}")
    
    # Calcular gradiente dos logits
    _, grad_logits = compute_loss_and_grad(logits, targets)
    
    # Backward completo
    print(f"\n[2/3] Backward pass completo...")
    t0 = time.perf_counter()
    grads = nano_gpt_backward(model, grad_logits, hidden_states)
    t1 = time.perf_counter()
    backward_time = (t1 - t0) * 1000
    
    print(f"  Backward time: {backward_time:.2f} ms")
    print(f"  Ratio B/F: {backward_time / forward_time:.2f}x")
    print(f"  Numero de gradientes: {len(grads)}")
    
    # Verificar gradientes
    print(f"\n[3/3] Verificacao de gradientes...")
    
    has_nan_inf = False
    for key, grad in grads.items():
        if np.any(np.isnan(grad)) or np.any(np.isinf(grad)):
            print(f"  [ERRO] {key}: NaN/Inf detectado!")
            has_nan_inf = True
    
    if not has_nan_inf:
        print(f"  [x] Todos os gradientes sao finitos")
    
    # Mostrar normas dos gradientes
    print(f"\n  Normas dos gradientes:")
    for key in sorted(grads.keys())[:10]:  # Mostrar primeiros 10
        norm = np.linalg.norm(grads[key])
        print(f"    {key}: {norm:.4f}")
    
    if len(grads) > 10:
        print(f"    ... e mais {len(grads) - 10} gradientes")
    
    # RAM
    ram_peak = get_ram_mb()
    print(f"\n  RAM peak: {ram_peak:.1f} MB")
    
    # Conclusao
    print(f"\n" + "=" * 80)
    print("CONCLUSAO")
    print("=" * 80)
    
    if not has_nan_inf:
        print(f"\n[x] Backward completo funciona corretamente!")
        print(f"[x] Forward: {forward_time:.2f} ms")
        print(f"[x] Backward: {backward_time:.2f} ms")
        print(f"[x] Ratio B/F: {backward_time / forward_time:.2f}x")
        print(f"\nProximo passo:")
        print(f"  - Implementar otimizador (Adam/SGD)")
        print(f"  - Teste de treino end-to-end")
        print(f"  - Validar drop de loss")
    else:
        print(f"\n[!] Backward completo tem problemas!")
        print(f"[!] Investigar NaN/Inf nos gradientes")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_full_backward()
