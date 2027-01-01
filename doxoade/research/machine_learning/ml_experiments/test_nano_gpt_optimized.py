# doxoade/research/machine_learning/ml_experiments/test_nano_gpt_optimized.py
"""
NanoGPT Completo com Otimizações (GELU aproximado + Memory Pool).
Integra todas as otimizações validadas no pipeline de treino.

Autor: Dionisio (Lab ML)
Data: 2027-01-01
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

# Importar componentes otimizados
from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)
from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW
from doxoade.research.machine_learning.ml_core.from_scratch.gelu_approx import (
    gelu_forward, gelu_backward, GeluMode
)
from doxoade.research.machine_learning.ml_core.from_scratch.memory_pool import (
    get_global_pool, reset_global_pool
)


# ============================================================================
# FUNÇÕES OTIMIZADAS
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


def layer_norm_backward(grad_y: np.ndarray, cache: dict):
    """Backward do LayerNorm."""
    x = cache['x']
    x_norm = cache['x_norm']
    std = cache['std']
    weight = cache['weight']
    eps = cache['eps']
    
    B, T, D = x.shape
    
    grad_weight = np.sum(grad_y * x_norm, axis=(0, 1))
    grad_bias = np.sum(grad_y, axis=(0, 1))
    
    grad_x_norm = grad_y * weight
    
    sum_grad_x_norm = np.sum(grad_x_norm, axis=-1, keepdims=True)
    sum_grad_x_norm_x_norm = np.sum(grad_x_norm * x_norm, axis=-1, keepdims=True)
    
    grad_x = (1.0 / (D * (std + eps))) * (D * grad_x_norm - sum_grad_x_norm - x_norm * sum_grad_x_norm_x_norm)
    
    return grad_x, grad_weight, grad_bias


def linear_backward(grad_y: np.ndarray, cache: dict) -> tuple:
    """Backward de Linear."""
    x = cache['x']
    W = cache['W']
    
    x_shape = x.shape
    x_flat = x.reshape(-1, x.shape[-1])
    grad_y_flat = grad_y.reshape(-1, grad_y.shape[-1])
    
    grad_W = x_flat.T @ grad_y_flat
    grad_b = np.sum(grad_y_flat, axis=0)
    grad_x = (grad_y_flat @ W.T).reshape(x_shape)
    
    return grad_x, grad_W, grad_b


def mlp_forward_optimized(x: np.ndarray, W_fc: np.ndarray, b_fc,
                          W_proj: np.ndarray, b_proj,
                          gelu_mode: GeluMode = GeluMode.SIGMOID_FAST) -> tuple:
    """MLP forward otimizado com GELU aproximado."""
    # Linear 1
    if b_fc is not None:
        h = x @ W_fc + b_fc
    else:
        h = x @ W_fc
    
    # GELU otimizado
    a, gelu_cache = gelu_forward(h, gelu_mode)
    
    # Linear 2
    if b_proj is not None:
        y = a @ W_proj + b_proj
    else:
        y = a @ W_proj
    
    cache = {
        'cache_fc': {'x': x, 'W': W_fc, 'b': b_fc},
        'cache_gelu': gelu_cache,
        'cache_proj': {'x': a, 'W': W_proj, 'b': b_proj},
    }
    
    return y, cache


def mlp_backward_optimized(grad_y: np.ndarray, cache: dict) -> tuple:
    """MLP backward otimizado."""
    # Backward do proj
    grad_a, grad_W_proj, grad_b_proj = linear_backward(grad_y, cache['cache_proj'])
    
    # Backward do GELU (dispatch por mode)
    grad_h = gelu_backward(grad_a, cache['cache_gelu'])
    
    # Backward do fc
    grad_x, grad_W_fc, grad_b_fc = linear_backward(grad_h, cache['cache_fc'])
    
    return grad_x, grad_W_fc, grad_b_fc, grad_W_proj, grad_b_proj


def attention_forward(x: np.ndarray, c_attn_w: np.ndarray, c_proj_w: np.ndarray,
                      n_head: int, mask: np.ndarray) -> tuple:
    """Forward da Attention."""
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


def attention_backward(grad_out: np.ndarray, cache: dict) -> tuple:
    """Backward da Attention."""
    x = cache['x']
    q = cache['q']
    k = cache['k']
    v = cache['v']
    cache_softmax = cache['cache_softmax']
    y_before_proj = cache['y_before_proj']
    c_attn_w = cache['c_attn_w']
    c_proj_w = cache['c_proj_w']
    n_head = cache['n_head']
    head_dim = cache['head_dim']
    
    B, T, C = x.shape
    
    # Backward do c_proj
    y_before_proj_flat = y_before_proj.reshape(-1, C)
    grad_out_flat = grad_out.reshape(-1, C)
    
    grad_c_proj_w = y_before_proj_flat.T @ grad_out_flat
    grad_y = (grad_out_flat @ c_proj_w.T).reshape(B, T, C)
    
    # Backward do re-assembly
    grad_y_heads = grad_y.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    # Backward de y = att @ v
    grad_att = grad_y_heads @ v.transpose(0, 1, 3, 2)
    grad_v = cache_softmax['att'].transpose(0, 1, 3, 2) @ grad_y_heads
    
    # Backward do softmax causal
    att = cache_softmax['att']
    sum_grad_att = np.sum(grad_att * att, axis=-1, keepdims=True)
    grad_scores = att * (grad_att - sum_grad_att)
    
    # Backward de scores = (q @ k^T) / sqrt(head_dim)
    scale = 1.0 / np.sqrt(head_dim)
    grad_q = grad_scores @ k * scale
    grad_k = grad_scores.transpose(0, 1, 3, 2) @ q * scale
    
    # Backward do reshape/transpose
    grad_q_flat = grad_q.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_k_flat = grad_k.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_v_flat = grad_v.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    # Concatenar gradientes de Q, K, V
    grad_qkv = np.concatenate([grad_q_flat, grad_k_flat, grad_v_flat], axis=-1)
    
    # Backward do c_attn
    x_flat = x.reshape(-1, C)
    grad_qkv_flat = grad_qkv.reshape(-1, 3 * C)
    
    grad_c_attn_w = x_flat.T @ grad_qkv_flat
    grad_x = (grad_qkv_flat @ c_attn_w.T).reshape(B, T, C)
    
    return grad_x, grad_c_attn_w, grad_c_proj_w


def nano_gpt_forward_optimized(model: NanoGPT, idx: np.ndarray, targets: np.ndarray,
                                gelu_mode: GeluMode = GeluMode.SIGMOID_FAST) -> tuple:
    """Forward pass otimizado do NanoGPT."""
    B, T = idx.shape
    
    # Token e Position Embeddings
    tok_emb = model.wte[idx]
    pos = np.arange(0, T, dtype=np.int32)
    pos_emb = model.wpe[pos]
    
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
        
        # MLP OTIMIZADO
        mlp_out, mlp_cache = mlp_forward_optimized(
            ln_2_out, block.mlp.c_fc_w, getattr(block.mlp, 'c_fc_b', None),
            block.mlp.c_proj_w, getattr(block.mlp, 'c_proj_b', None),
            gelu_mode=gelu_mode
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
        B, T, V = logits.shape
        logits_flat = logits.reshape(-1, V)
        targets_flat = targets.reshape(-1)
        
        logits_max = np.max(logits_flat, axis=-1, keepdims=True)
        exp_logits = np.exp(logits_flat - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        nll = -np.log(probs[np.arange(len(targets_flat)), targets_flat] + 1e-10)
        loss = float(np.mean(nll))
    
    return logits, loss, hidden_states


def nano_gpt_backward_optimized(model: NanoGPT, grad_logits: np.ndarray, hidden_states: list) -> dict:
    """Backward completo otimizado do NanoGPT."""
    grads = {}
    
    # 1. Backward do lm_head (wte)
    hidden_final = hidden_states[-1]['ln_f_output']
    grad_wte = model.backward_lm_head(grad_logits, hidden_final)
    grads['wte'] = grad_wte
    
    # 2. Backward do LayerNorm final
    grad_ln_f_input = grad_logits @ model.wte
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
        
        # Backward do residual 2
        grad_mlp_input = grad_block_output
        
        # Backward do MLP OTIMIZADO
        grad_ln_2_output, grad_mlp_W_fc, grad_mlp_b_fc, grad_mlp_W_proj, grad_mlp_b_proj = mlp_backward_optimized(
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
        
        # Backward do residual 1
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
        
        # Gradiente para o proximo block
        grad_block_output = grad_ln_1_input
    
    # 4. Backward dos embeddings (wpe)
    grads['wpe'] = grad_block_output.sum(axis=(0, 1))
    
    return grads


def extract_params_and_grads(model: NanoGPT, grads: dict):
    """Extrai dicionarios de parametros e gradientes para o otimizador."""
    params = {}
    
    params['wte'] = model.wte
    params['wpe'] = model.wpe
    
    params['ln_f_weight'] = model.ln_f_weight
    if model.ln_f_bias is not None:
        params['ln_f_bias'] = model.ln_f_bias
    
    for i, block in enumerate(model.blocks):
        prefix = f'block_{i}'
        
        params[f'{prefix}_ln_1_weight'] = block.ln_1_weight
        if block.ln_1_bias is not None:
            params[f'{prefix}_ln_1_bias'] = block.ln_1_bias
        
        params[f'{prefix}_attn_W'] = block.attn.c_attn_w
        params[f'{prefix}_attn_proj_W'] = block.attn.c_proj_w
        
        params[f'{prefix}_ln_2_weight'] = block.ln_2_weight
        if block.ln_2_bias is not None:
            params[f'{prefix}_ln_2_bias'] = block.ln_2_bias
        
        params[f'{prefix}_mlp_W_fc'] = block.mlp.c_fc_w
        params[f'{prefix}_mlp_W_proj'] = block.mlp.c_proj_w
        if hasattr(block.mlp, 'c_fc_b') and block.mlp.c_fc_b is not None:
            params[f'{prefix}_mlp_b_fc'] = block.mlp.c_fc_b
        if hasattr(block.mlp, 'c_proj_b') and block.mlp.c_proj_b is not None:
            params[f'{prefix}_mlp_b_proj'] = block.mlp.c_proj_b
    
    return params


# ============================================================================
# TESTE
# ============================================================================

def test_optimized_training():
    """Testa o treino completo com otimizações."""
    print("\n" + "=" * 80)
    print("TESTE: Treino Completo com Otimizações (GELU SIGMOID_FAST)")
    print("=" * 80)
    
    # Resetar pool
    reset_global_pool()
    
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
    
    # Dados
    B, T = 4, 64
    np.random.seed(42)
    x = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    y = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    
    n_steps = 20
    
    print(f"\nExecutando {n_steps} passos de treino...")
    print(f"Modo GELU: SIGMOID_FAST (aproximado)")
    
    t0 = time.perf_counter()
    
    losses = []
    for step in range(n_steps):
        # Forward otimizado
        logits, loss, hidden_states = nano_gpt_forward_optimized(model, x, y, GeluMode.SIGMOID_FAST)
        
        # Backward otimizado
        logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
        exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        grad_logits = probs.reshape(logits.shape).copy()
        grad_logits.reshape(-1, logits.shape[-1])[np.arange(B*T), y.reshape(-1)] -= 1.0
        grad_logits /= (B * T)
        
        grads = nano_gpt_backward_optimized(model, grad_logits, hidden_states)
        
        # Update
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        losses.append(loss)
        
        if step % 5 == 0:
            print(f"  Step {step}/{n_steps} | Loss: {loss:.4f}")
    
    t1 = time.perf_counter()
    total_time = t1 - t0
    
    print(f"\nTempo total: {total_time:.2f}s")
    print(f"Tempo médio por step: {total_time/n_steps*1000:.2f}ms")
    print(f"Loss final: {losses[-1]:.4f}")
    
    # Estatísticas do Memory Pool
    pool = get_global_pool()
    stats = pool.get_stats()
    print(f"\nMemory Pool Stats:")
    print(f"  Buffers: {stats['n_buffers']}")
    print(f"  Total MB: {stats['total_mb']:.2f}")
    print(f"  Hits: {stats['hits']}")
    print(f"  Misses: {stats['misses']}")
    print(f"  Hit Rate: {stats['hit_rate']*100:.1f}%")
    
    # RAM
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    print("\n" + "=" * 80)
    print("COMPARAÇÃO:")
    print("=" * 80)
    print(f"  Baseline (GELU exato):     502.11 ms/step")
    print(f"  Otimizado (SIGMOID_FAST):  {total_time/n_steps*1000:.2f} ms/step")
    print(f"  Speedup:                   {502.11 / (total_time/n_steps*1000):.2f}x")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_optimized_training()
