# test_nano_gpt_softmax_c.py
# Integração otimizada do Softmax C no pipeline completo do NanoGPT
# CORREÇÃO: Buffers separados por block para evitar sobrescrita
import sys
import time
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

# Importar componentes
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
from doxoade.research.machine_learning.ml_core.from_scratch.c_softmax.softmax_wrapper import (
    softmax_causal_forward,
    softmax_causal_backward,
    get_causal_mask,
    HAS_C_SOFTMAX
)


# ============================================================================
# FUNÇÕES OTIMIZADAS (GELU + Attention Pool + Softmax C + Mask Cache)
# ============================================================================

def layer_norm_forward(x: np.ndarray, weight: np.ndarray, bias, eps: float = 1e-5):
    """Forward do LayerNorm."""
    mean = np.mean(x, axis=-1, keepdims=True)
    std = np.std(x, axis=-1, keepdims=True)
    x_norm = (x - mean) / (std + eps)
    
    if bias is not None:
        y = x_norm * weight + bias
    else:
        y = x_norm * weight
    
    cache = {
        'x': x, 'x_norm': x_norm, 'mean': mean, 'std': std,
        'weight': weight, 'eps': eps,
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
    if b_fc is not None:
        h = x @ W_fc + b_fc
    else:
        h = x @ W_fc
    
    a, gelu_cache = gelu_forward(h, gelu_mode)
    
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
    grad_a, grad_W_proj, grad_b_proj = linear_backward(grad_y, cache['cache_proj'])
    grad_h = gelu_backward(grad_a, cache['cache_gelu'])
    grad_x, grad_W_fc, grad_b_fc = linear_backward(grad_h, cache['cache_fc'])
    
    return grad_x, grad_W_fc, grad_b_fc, grad_W_proj, grad_b_proj


def attention_forward_softmax_c(x, c_attn_w, c_proj_w, n_head, mask, block_idx):
    """
    Forward da Attention com Memory Pool + Softmax C + Mask Cache.
    
    CORREÇÃO: Usa buffers separados por block_idx para evitar sobrescrita.
    """
    pool = get_global_pool()
    B, T, C = x.shape
    head_dim = C // n_head
    
    # QKV projection
    qkv = x @ c_attn_w
    q, k, v = np.split(qkv, 3, axis=-1)
    
    # Reshape para multi-head
    q = q.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    k = k.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    v = v.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    # Attention scores - buffer compartilhado (OK, pois é sobrescrito completamente)
    scores_buf = pool.get('attn_scores', (B, n_head, T, T), np.float32)
    np.matmul(q, k.transpose(0, 1, 3, 2), out=scores_buf)
    scores_buf *= (1.0 / np.sqrt(head_dim))
    
    # CORREÇÃO: Buffer SEPARADO por block para attention weights
    # Cada block precisa manter seus próprios valores para o backward
    att_buf = pool.get(f'attn_weights_block_{block_idx}', (B, n_head, T, T), np.float32)
    softmax_causal_forward(scores_buf, mask, att_buf)
    
    # Attention output - buffer compartilhado (OK)
    y_buf = pool.get('attn_y', (B, n_head, T, head_dim), np.float32)
    np.matmul(att_buf, v, out=y_buf)
    
    y = y_buf.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    out = y @ c_proj_w
    
    cache = {
        'x': x, 'qkv': qkv, 'q': q, 'k': k, 'v': v, 'scores': scores_buf,
        'cache_softmax': {'att': att_buf, 'scores_masked': scores_buf},
        'y_before_proj': y, 'c_attn_w': c_attn_w, 'c_proj_w': c_proj_w,
        'n_head': n_head, 'head_dim': head_dim,
        'block_idx': block_idx,  # Salvar para backward
    }
    
    return out, cache


def attention_backward_softmax_c(grad_out, cache):
    """
    Backward da Attention com Softmax C + buffer pré-alocado.
    
    CORREÇÃO: Usa buffer separado por block_idx.
    """
    pool = get_global_pool()
    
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
    block_idx = cache['block_idx']
    
    B, T, C = x.shape
    
    y_flat = y_before_proj.reshape(-1, C)
    grad_out_flat = grad_out.reshape(-1, C)
    
    grad_c_proj_w = y_flat.T @ grad_out_flat
    grad_y = (grad_out_flat @ c_proj_w.T).reshape(B, T, C)
    
    grad_y_heads = grad_y.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    grad_att = grad_y_heads @ v.transpose(0, 1, 3, 2)
    grad_v = cache_softmax['att'].transpose(0, 1, 3, 2) @ grad_y_heads
    
    # CORREÇÃO: Buffer SEPARADO por block para grad_scores
    att = cache_softmax['att']
    grad_scores = pool.get(f'attn_grad_scores_block_{block_idx}', (B, n_head, T, T), np.float32)
    softmax_causal_backward(grad_att, att, grad_scores)
    
    # Backward de scores = (q @ k^T) / sqrt(head_dim)
    scale = 1.0 / np.sqrt(head_dim)
    grad_q = grad_scores @ k * scale
    grad_k = grad_scores.transpose(0, 1, 3, 2) @ q * scale
    
    # Backward do reshape/transpose
    grad_q_flat = grad_q.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_k_flat = grad_k.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_v_flat = grad_v.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    grad_qkv = np.concatenate([grad_q_flat, grad_k_flat, grad_v_flat], axis=-1)
    
    x_flat = x.reshape(-1, C)
    grad_qkv_flat = grad_qkv.reshape(-1, 3 * C)
    
    grad_c_attn_w = x_flat.T @ grad_qkv_flat
    grad_x = (grad_qkv_flat @ c_attn_w.T).reshape(B, T, C)
    
    return grad_x, grad_c_attn_w, grad_c_proj_w


def nano_gpt_forward_softmax_c(model: NanoGPT, idx: np.ndarray, targets: np.ndarray,
                                gelu_mode: GeluMode = GeluMode.SIGMOID_FAST) -> tuple:
    """Forward pass com Softmax C otimizado."""
    B, T = idx.shape
    
    tok_emb = model.wte[idx]
    pos = np.arange(0, T, dtype=np.int32)
    pos_emb = model.wpe[pos]
    
    x = tok_emb + pos_emb
    
    # Cache da máscara causal (evita slice a cada bloco)
    causal_mask = get_causal_mask(T)
    
    hidden_states = []
    
    for i, block in enumerate(model.blocks):
        block_state = {}
        
        ln_1_out, ln_1_cache = layer_norm_forward(x, block.ln_1_weight, block.ln_1_bias)
        block_state['ln_1_cache'] = ln_1_cache
        
        # CORREÇÃO: Passar block_idx para attention_forward
        attn_out, attn_cache = attention_forward_softmax_c(
            ln_1_out, block.attn.c_attn_w, block.attn.c_proj_w, 
            block.attn.n_head, causal_mask, block_idx=i
        )
        block_state['attn_cache'] = attn_cache
        
        x = x + attn_out
        
        ln_2_out, ln_2_cache = layer_norm_forward(x, block.ln_2_weight, block.ln_2_bias)
        block_state['ln_2_cache'] = ln_2_cache
        
        # MLP OTIMIZADO
        mlp_out, mlp_cache = mlp_forward_optimized(
            ln_2_out, block.mlp.c_fc_w, getattr(block.mlp, 'c_fc_b', None),
            block.mlp.c_proj_w, getattr(block.mlp, 'c_proj_b', None),
            gelu_mode=gelu_mode
        )
        block_state['mlp_cache'] = mlp_cache
        
        x = x + mlp_out
        
        hidden_states.append(block_state)
    
    ln_f_out, ln_f_cache = layer_norm_forward(x, model.ln_f_weight, model.ln_f_bias)
    
    hidden_states.append({
        'ln_f_cache': ln_f_cache,
        'ln_f_output': ln_f_out
    })
    
    logits = ln_f_out @ model.wte.T
    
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


def nano_gpt_backward_softmax_c(model: NanoGPT, grad_logits: np.ndarray, hidden_states: list) -> dict:
    """Backward completo com Softmax C otimizado."""
    grads = {}
    
    hidden_final = hidden_states[-1]['ln_f_output']
    grad_wte = model.backward_lm_head(grad_logits, hidden_final)
    grads['wte'] = grad_wte
    
    grad_ln_f_input = grad_logits @ model.wte
    grad_ln_f_output, grad_ln_f_weight, grad_ln_f_bias = layer_norm_backward(
        grad_ln_f_input, hidden_states[-1]['ln_f_cache']
    )
    grads['ln_f_weight'] = grad_ln_f_weight
    if grad_ln_f_bias is not None:
        grads['ln_f_bias'] = grad_ln_f_bias
    
    grad_block_output = grad_ln_f_output
    
    for i in reversed(range(len(model.blocks))):
        block = model.blocks[i]
        block_state = hidden_states[i]
        
        grad_mlp_input = grad_block_output
        
        grad_ln_2_output, grad_mlp_W_fc, grad_mlp_b_fc, grad_mlp_W_proj, grad_mlp_b_proj = mlp_backward_optimized(
            grad_mlp_input, block_state['mlp_cache']
        )
        grads[f'block_{i}_mlp_W_fc'] = grad_mlp_W_fc
        if grad_mlp_b_fc is not None:
            grads[f'block_{i}_mlp_b_fc'] = grad_mlp_b_fc
        grads[f'block_{i}_mlp_W_proj'] = grad_mlp_W_proj
        if grad_mlp_b_proj is not None:
            grads[f'block_{i}_mlp_b_proj'] = grad_mlp_b_proj
        
        grad_ln_2_input, grad_ln_2_weight, grad_ln_2_bias = layer_norm_backward(
            grad_ln_2_output, block_state['ln_2_cache']
        )
        grads[f'block_{i}_ln_2_weight'] = grad_ln_2_weight
        if grad_ln_2_bias is not None:
            grads[f'block_{i}_ln_2_bias'] = grad_ln_2_bias
        
        grad_attn_input = grad_ln_2_input + grad_block_output
        
        # Attention com Softmax C (block_idx já está no cache)
        grad_ln_1_output, grad_attn_W, grad_attn_proj_W = attention_backward_softmax_c(
            grad_attn_input, block_state['attn_cache']
        )
        grads[f'block_{i}_attn_W'] = grad_attn_W
        grads[f'block_{i}_attn_proj_W'] = grad_attn_proj_W
        
        grad_ln_1_input, grad_ln_1_weight, grad_ln_1_bias = layer_norm_backward(
            grad_ln_1_output, block_state['ln_1_cache']
        )
        grads[f'block_{i}_ln_1_weight'] = grad_ln_1_weight
        if grad_ln_1_bias is not None:
            grads[f'block_{i}_ln_1_bias'] = grad_ln_1_bias
        
        grad_block_output = grad_ln_1_input
    
    grads['wpe'] = grad_block_output.sum(axis=(0, 1))
    
    return grads


def extract_params_and_grads(model: NanoGPT, grads: dict):
    """Extrai dicionarios de parametros e gradientes."""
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

def test_softmax_c_integration():
    """Testa o treino completo com Softmax C otimizado."""
    print("\n" + "=" * 80)
    print("TESTE: Treino Completo com Softmax C (CORRIGIDO)")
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
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    B, T = 4, 64
    np.random.seed(42)
    x = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    y = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    
    n_steps = 20
    
    print(f"\nExecutando {n_steps} passos de treino...")
    print(f"Otimizações: GELU SIGMOID_FAST + Attention Pool + Softmax C + Mask Cache")
    print(f"CORREÇÃO: Buffers separados por block (evita sobrescrita)")
    
    t0 = time.perf_counter()
    
    losses = []
    for step in range(n_steps):
        logits, loss, hidden_states = nano_gpt_forward_softmax_c(model, x, y, GeluMode.SIGMOID_FAST)
        
        # Verificar NaN
        if np.isnan(loss):
            print(f"\n[!] NaN detectado no step {step}")
            break
        
        logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
        exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        grad_logits = probs.reshape(logits.shape).copy()
        grad_logits.reshape(-1, logits.shape[-1])[np.arange(B*T), y.reshape(-1)] -= 1.0
        grad_logits /= (B * T)
        
        grads = nano_gpt_backward_softmax_c(model, grad_logits, hidden_states)
        
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        losses.append(loss)
        
        if step % 5 == 0:
            print(f"  Step {step}/{n_steps} | Loss: {loss:.4f}")
    
    t1 = time.perf_counter()
    total_time = t1 - t0
    
    if len(losses) == 0:
        print("\n[!] Nenhum step completado com sucesso")
        return
    
    print(f"\nTempo total: {total_time:.2f}s")
    print(f"Tempo médio por step: {total_time/len(losses)*1000:.2f}ms")
    print(f"Loss final: {losses[-1]:.4f}")
    
    pool = get_global_pool()
    stats = pool.get_stats()
    print(f"\nMemory Pool Stats:")
    print(f"  Buffers: {stats['n_buffers']}")
    print(f"  Total MB: {stats['total_mb']:.2f}")
    print(f"  Hits: {stats['hits']}")
    print(f"  Misses: {stats['misses']}")
    print(f"  Hit Rate: {stats['hit_rate']*100:.1f}%")
    
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    print("\n" + "=" * 80)
    print("COMPARAÇÃO:")
    print("=" * 80)
    print(f"  Baseline (GELU exato, sem pool):           502.11 ms/step")
    print(f"  GELU SIGMOID_FAST (sem pool):              442.16 ms/step")
    print(f"  GELU + Attention Pool:                     416.65 ms/step")
    print(f"  GELU + Pool + Softmax C (com bug):         762.36 ms/step")
    print(f"  GELU + Pool + Softmax C (corrigido):       {total_time/len(losses)*1000:.2f} ms/step")
    print(f"\n  Speedup vs baseline:               {502.11 / (total_time/len(losses)*1000):.2f}x")
    print(f"  Speedup vs GELU only:                {442.16 / (total_time/len(losses)*1000):.2f}x")
    print(f"  Speedup vs GELU + Pool:                {416.65 / (total_time/len(losses)*1000):.2f}x")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_softmax_c_integration()
