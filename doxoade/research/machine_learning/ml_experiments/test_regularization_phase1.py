# test_regularization_phase1.py
# Fase 1: Regularização agressiva para few-shot learning
# Objetivo: Reduzir overfitting em dataset pequeno
import sys
import time
import numpy as np
import sqlite3
import re
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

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
# FUNÇÕES COM DROPOUT
# ============================================================================

def dropout_forward(x: np.ndarray, dropout_rate: float, training: bool = True):
    """Forward do dropout (inverted dropout)."""
    if not training or dropout_rate == 0.0:
        return x, None
    
    # Gerar máscara
    mask = np.random.binomial(1, 1 - dropout_rate, x.shape) / (1 - dropout_rate)
    return x * mask, mask


def dropout_backward(grad_y: np.ndarray, mask):
    """Backward do dropout."""
    if mask is None:
        return grad_y
    return grad_y * mask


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


def mlp_forward_with_dropout(x: np.ndarray, W_fc: np.ndarray, b_fc,
                              W_proj: np.ndarray, b_proj,
                              dropout_rate: float = 0.3,
                              training: bool = True,
                              gelu_mode: GeluMode = GeluMode.SIGMOID_FAST) -> tuple:
    """MLP forward com dropout."""
    if b_fc is not None:
        h = x @ W_fc + b_fc
    else:
        h = x @ W_fc
    
    # GELU
    a, gelu_cache = gelu_forward(h, gelu_mode)
    
    # Dropout após GELU
    a_drop, drop_mask = dropout_forward(a, dropout_rate, training)
    
    # Linear 2
    if b_proj is not None:
        y = a_drop @ W_proj + b_proj
    else:
        y = a_drop @ W_proj
    
    cache = {
        'cache_fc': {'x': x, 'W': W_fc, 'b': b_fc},
        'cache_gelu': gelu_cache,
        'drop_mask': drop_mask,
        'cache_proj': {'x': a_drop, 'W': W_proj, 'b': b_proj},
    }
    
    return y, cache


def mlp_backward_with_dropout(grad_y: np.ndarray, cache: dict) -> tuple:
    """MLP backward com dropout."""
    # Backward do proj
    grad_a_drop, grad_W_proj, grad_b_proj = linear_backward(grad_y, cache['cache_proj'])
    
    # Backward do dropout
    grad_a = dropout_backward(grad_a_drop, cache['drop_mask'])
    
    # Backward do GELU
    grad_h = gelu_backward(grad_a, cache['cache_gelu'])
    
    # Backward do fc
    grad_x, grad_W_fc, grad_b_fc = linear_backward(grad_h, cache['cache_fc'])
    
    return grad_x, grad_W_fc, grad_b_fc, grad_W_proj, grad_b_proj


def attention_forward_pooled(x, c_attn_w, c_proj_w, n_head, mask):
    """Forward da Attention com Memory Pool."""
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
    
    # Attention scores
    scores_buf = pool.get('attn_scores', (B, n_head, T, T), np.float32)
    np.matmul(q, k.transpose(0, 1, 3, 2), out=scores_buf)
    scores_buf *= (1.0 / np.sqrt(head_dim))
    
    # Softmax causal
    scores_masked = np.where(mask[:, :, :T, :T] == 0, -1e9, scores_buf)
    scores_max = np.max(scores_masked, axis=-1, keepdims=True)
    exp_scores = np.exp(scores_masked - scores_max)
    att_buf = pool.get('attn_weights', (B, n_head, T, T), np.float32)
    np.divide(exp_scores, np.sum(exp_scores, axis=-1, keepdims=True), out=att_buf)
    
    # Attention output
    y_buf = pool.get('attn_y', (B, n_head, T, head_dim), np.float32)
    np.matmul(att_buf, v, out=y_buf)
    
    y = y_buf.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    out = y @ c_proj_w
    
    cache = {
        'x': x, 'qkv': qkv, 'q': q, 'k': k, 'v': v, 'scores': scores_buf,
        'cache_softmax': {'att': att_buf, 'scores_masked': scores_masked},
        'y_before_proj': y, 'c_attn_w': c_attn_w, 'c_proj_w': c_proj_w,
        'n_head': n_head, 'head_dim': head_dim,
    }
    
    return out, cache


def attention_backward_pooled(grad_out, cache):
    """Backward da Attention com Memory Pool."""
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
    
    y_flat = y_before_proj.reshape(-1, C)
    grad_out_flat = grad_out.reshape(-1, C)
    
    grad_c_proj_w = y_flat.T @ grad_out_flat
    grad_y = (grad_out_flat @ c_proj_w.T).reshape(B, T, C)
    
    grad_y_heads = grad_y.reshape(B, T, n_head, head_dim).transpose(0, 2, 1, 3)
    
    grad_att = grad_y_heads @ v.transpose(0, 1, 3, 2)
    grad_v = cache_softmax['att'].transpose(0, 1, 3, 2) @ grad_y_heads
    
    att = cache_softmax['att']
    sum_grad_att = np.sum(grad_att * att, axis=-1, keepdims=True)
    grad_scores = att * (grad_att - sum_grad_att)
    
    scale = 1.0 / np.sqrt(head_dim)
    grad_q = grad_scores @ k * scale
    grad_k = grad_scores.transpose(0, 1, 3, 2) @ q * scale
    
    grad_q_flat = grad_q.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_k_flat = grad_k.transpose(0, 2, 1, 3).reshape(B, T, C)
    grad_v_flat = grad_v.transpose(0, 2, 1, 3).reshape(B, T, C)
    
    grad_qkv = np.concatenate([grad_q_flat, grad_k_flat, grad_v_flat], axis=-1)
    
    x_flat = x.reshape(-1, C)
    grad_qkv_flat = grad_qkv.reshape(-1, 3 * C)
    
    grad_c_attn_w = x_flat.T @ grad_qkv_flat
    grad_x = (grad_qkv_flat @ c_attn_w.T).reshape(B, T, C)
    
    return grad_x, grad_c_attn_w, grad_c_proj_w


# ============================================================================
# MODELO COM REGULARIZAÇÃO
# ============================================================================

class RegularizedNanoGPT:
    """NanoGPT com dropout e weight decay forte."""
    
    def __init__(self, config: NanoGPTConfig, dropout_rate: float = 0.3):
        self.config = config
        self.dropout_rate = dropout_rate
        
        # Embeddings
        self.wte = np.random.randn(config.vocab_size, config.n_embd).astype(np.float32) * 0.02
        self.wpe = np.random.randn(config.block_size, config.n_embd).astype(np.float32) * 0.02
        
        # Blocks
        self.blocks = []
        for _ in range(config.n_layer):
            block = self._create_block(config)
            self.blocks.append(block)
        
        # LayerNorm final
        self.ln_f_weight = np.ones(config.n_embd, dtype=np.float32)
        self.ln_f_bias = np.zeros(config.n_embd, dtype=np.float32) if config.bias else None
    
    def _create_block(self, config: NanoGPTConfig):
        """Cria um transformer block."""
        head_dim = config.n_embd // config.n_head
        
        # LayerNorm 1
        ln_1_weight = np.ones(config.n_embd, dtype=np.float32)
        ln_1_bias = np.zeros(config.n_embd, dtype=np.float32) if config.bias else None
        
        # Attention
        c_attn_w = np.random.randn(config.n_embd, 3 * config.n_embd).astype(np.float32) * 0.02
        c_proj_w = np.random.randn(config.n_embd, config.n_embd).astype(np.float32) * 0.02
        
        # Causal mask
        causal_mask = np.tril(np.ones((config.block_size, config.block_size), dtype=np.float32)).reshape(1, 1, config.block_size, config.block_size)
        
        attn = {
            'c_attn_w': c_attn_w,
            'c_proj_w': c_proj_w,
            'n_head': config.n_head,
            'causal_mask': causal_mask,
        }
        
        # LayerNorm 2
        ln_2_weight = np.ones(config.n_embd, dtype=np.float32)
        ln_2_bias = np.zeros(config.n_embd, dtype=np.float32) if config.bias else None
        
        # MLP
        c_fc_w = np.random.randn(config.n_embd, 4 * config.n_embd).astype(np.float32) * 0.02
        c_fc_b = np.zeros(4 * config.n_embd, dtype=np.float32) if config.bias else None
        c_proj_w_mlp = np.random.randn(4 * config.n_embd, config.n_embd).astype(np.float32) * 0.02
        c_proj_b_mlp = np.zeros(config.n_embd, dtype=np.float32) if config.bias else None
        
        mlp = {
            'c_fc_w': c_fc_w,
            'c_fc_b': c_fc_b,
            'c_proj_w': c_proj_w_mlp,
            'c_proj_b': c_proj_b_mlp,
        }
        
        return {
            'ln_1_weight': ln_1_weight,
            'ln_1_bias': ln_1_bias,
            'attn': attn,
            'ln_2_weight': ln_2_weight,
            'ln_2_bias': ln_2_bias,
            'mlp': mlp,
        }
    
    def get_num_params(self):
        """Conta parâmetros."""
        n_params = 0
        n_params += self.wte.size + self.wpe.size
        n_params += self.ln_f_weight.size
        if self.ln_f_bias is not None:
            n_params += self.ln_f_bias.size
        
        for block in self.blocks:
            n_params += block['ln_1_weight'].size
            if block['ln_1_bias'] is not None:
                n_params += block['ln_1_bias'].size
            n_params += block['attn']['c_attn_w'].size
            n_params += block['attn']['c_proj_w'].size
            n_params += block['ln_2_weight'].size
            if block['ln_2_bias'] is not None:
                n_params += block['ln_2_bias'].size
            n_params += block['mlp']['c_fc_w'].size
            if block['mlp']['c_fc_b'] is not None:
                n_params += block['mlp']['c_fc_b'].size
            n_params += block['mlp']['c_proj_w'].size
            if block['mlp']['c_proj_b'] is not None:
                n_params += block['mlp']['c_proj_b'].size
        
        return n_params
    
    def forward(self, idx: np.ndarray, targets: np.ndarray = None, training: bool = True):
        """Forward pass com dropout."""
        B, T = idx.shape
        
        # Embeddings
        tok_emb = self.wte[idx]
        pos = np.arange(0, T, dtype=np.int32)
        pos_emb = self.wpe[pos]
        
        x = tok_emb + pos_emb
        
        hidden_states = []
        
        # Blocks
        for i, block in enumerate(self.blocks):
            block_state = {}
            
            # LayerNorm 1
            ln_1_out, ln_1_cache = layer_norm_forward(x, block['ln_1_weight'], block['ln_1_bias'])
            block_state['ln_1_cache'] = ln_1_cache
            
            # Attention
            attn_out, attn_cache = attention_forward_pooled(
                ln_1_out, block['attn']['c_attn_w'], block['attn']['c_proj_w'],
                block['attn']['n_head'], block['attn']['causal_mask']
            )
            block_state['attn_cache'] = attn_cache
            
            x = x + attn_out
            
            # LayerNorm 2
            ln_2_out, ln_2_cache = layer_norm_forward(x, block['ln_2_weight'], block['ln_2_bias'])
            block_state['ln_2_cache'] = ln_2_cache
            
            # MLP com dropout
            mlp_out, mlp_cache = mlp_forward_with_dropout(
                ln_2_out, block['mlp']['c_fc_w'], block['mlp']['c_fc_b'],
                block['mlp']['c_proj_w'], block['mlp']['c_proj_b'],
                dropout_rate=self.dropout_rate,
                training=training,
                gelu_mode=GeluMode.SIGMOID_FAST
            )
            block_state['mlp_cache'] = mlp_cache
            
            x = x + mlp_out
            
            hidden_states.append(block_state)
        
        # LayerNorm final
        ln_f_out, ln_f_cache = layer_norm_forward(x, self.ln_f_weight, self.ln_f_bias)
        
        hidden_states.append({
            'ln_f_cache': ln_f_cache,
            'ln_f_output': ln_f_out
        })
        
        # LM head (weight tying)
        logits = ln_f_out @ self.wte.T
        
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
    
    def backward(self, grad_logits: np.ndarray, hidden_states: list):
        """Backward pass com dropout."""
        grads = {}
        
        # LM head - CORREÇÃO: ordem correta da multiplicação
        hidden_final = hidden_states[-1]['ln_f_output']
        hidden_flat = hidden_final.reshape(-1, self.config.n_embd)
        grad_logits_flat = grad_logits.reshape(-1, self.config.vocab_size)
        
        # grad_wte = grad_logits.T @ hidden (não hidden.T @ grad_logits)
        grad_wte = grad_logits_flat.T @ hidden_flat
        grads['wte'] = grad_wte
        
        # LayerNorm final
        grad_ln_f_input = grad_logits @ self.wte
        grad_ln_f_output, grad_ln_f_weight, grad_ln_f_bias = layer_norm_backward(
            grad_ln_f_input, hidden_states[-1]['ln_f_cache']
        )
        grads['ln_f_weight'] = grad_ln_f_weight
        if grad_ln_f_bias is not None:
            grads['ln_f_bias'] = grad_ln_f_bias
        
        grad_block_output = grad_ln_f_output
        
        # Blocks (reverso)
        for i in reversed(range(len(self.blocks))):
            block = self.blocks[i]
            block_state = hidden_states[i]
            
            # MLP com dropout
            grad_ln_2_output, grad_mlp_W_fc, grad_mlp_b_fc, grad_mlp_W_proj, grad_mlp_b_proj = mlp_backward_with_dropout(
                grad_block_output, block_state['mlp_cache']
            )
            grads[f'block_{i}_mlp_W_fc'] = grad_mlp_W_fc
            if grad_mlp_b_fc is not None:
                grads[f'block_{i}_mlp_b_fc'] = grad_mlp_b_fc
            grads[f'block_{i}_mlp_W_proj'] = grad_mlp_W_proj
            if grad_mlp_b_proj is not None:
                grads[f'block_{i}_mlp_b_proj'] = grad_mlp_b_proj
            
            # LayerNorm 2
            grad_ln_2_input, grad_ln_2_weight, grad_ln_2_bias = layer_norm_backward(
                grad_ln_2_output, block_state['ln_2_cache']
            )
            grads[f'block_{i}_ln_2_weight'] = grad_ln_2_weight
            if grad_ln_2_bias is not None:
                grads[f'block_{i}_ln_2_bias'] = grad_ln_2_bias
            
            # Attention
            grad_attn_input = grad_ln_2_input + grad_block_output
            grad_ln_1_output, grad_attn_W, grad_attn_proj_W = attention_backward_pooled(
                grad_attn_input, block_state['attn_cache']
            )
            grads[f'block_{i}_attn_W'] = grad_attn_W
            grads[f'block_{i}_attn_proj_W'] = grad_attn_proj_W
            
            # LayerNorm 1
            grad_ln_1_input, grad_ln_1_weight, grad_ln_1_bias = layer_norm_backward(
                grad_ln_1_output, block_state['ln_1_cache']
            )
            grads[f'block_{i}_ln_1_weight'] = grad_ln_1_weight
            if grad_ln_1_bias is not None:
                grads[f'block_{i}_ln_1_bias'] = grad_ln_1_bias
            
            grad_block_output = grad_ln_1_input
        
        # Position embeddings
        grads['wpe'] = grad_block_output.sum(axis=(0, 1))
        
        return grads


def extract_params_and_grads(model: RegularizedNanoGPT, grads: dict):
    """Extrai dicionarios de parametros e gradientes (apenas arrays numpy)."""
    params = {}
    
    # Embeddings
    params['wte'] = model.wte
    params['wpe'] = model.wpe
    
    # LayerNorm final
    params['ln_f_weight'] = model.ln_f_weight
    if model.ln_f_bias is not None:
        params['ln_f_bias'] = model.ln_f_bias
    
    # Blocks
    for i, block in enumerate(model.blocks):
        prefix = f'block_{i}'
        
        # LayerNorm 1
        params[f'{prefix}_ln_1_weight'] = block['ln_1_weight']
        if block['ln_1_bias'] is not None:
            params[f'{prefix}_ln_1_bias'] = block['ln_1_bias']
        
        # Attention
        params[f'{prefix}_attn_W'] = block['attn']['c_attn_w']
        params[f'{prefix}_attn_proj_W'] = block['attn']['c_proj_w']
        
        # LayerNorm 2
        params[f'{prefix}_ln_2_weight'] = block['ln_2_weight']
        if block['ln_2_bias'] is not None:
            params[f'{prefix}_ln_2_bias'] = block['ln_2_bias']
        
        # MLP
        params[f'{prefix}_mlp_W_fc'] = block['mlp']['c_fc_w']
        if block['mlp']['c_fc_b'] is not None:
            params[f'{prefix}_mlp_b_fc'] = block['mlp']['c_fc_b']
        params[f'{prefix}_mlp_W_proj'] = block['mlp']['c_proj_w']
        if block['mlp']['c_proj_b'] is not None:
            params[f'{prefix}_mlp_b_proj'] = block['mlp']['c_proj_b']
    
    return params


# ============================================================================
# TESTE
# ============================================================================

def test_regularization():
    """Testa modelo com regularização."""
    print("\n" + "=" * 80)
    print("FASE 1: Regularização Agressiva")
    print("=" * 80)
    
    reset_global_pool()
    
    # Configuração menor
    config = NanoGPTConfig(
        vocab_size=39,
        block_size=64,
        n_layer=2,  # Reduzido de 4 para 2
        n_head=2,   # Reduzido de 4 para 2
        n_embd=32,  # Reduzido de 64 para 32
        bias=False
    )
    
    # Modelo com dropout
    model = RegularizedNanoGPT(config, dropout_rate=0.3)
    
    # Optimizer com weight decay forte
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.5, decay_2d_only=True)
    
    print(f"\nConfiguração:")
    print(f"  n_layer: {config.n_layer} (era 4)")
    print(f"  n_head: {config.n_head} (era 4)")
    print(f"  n_embd: {config.n_embd} (era 64)")
    print(f"  dropout: 0.3")
    print(f"  weight_decay: 0.5 (era 0.1)")
    print(f"  Parâmetros: {model.get_num_params() / 1e6:.3f}M (era 0.199M)")
    
    # Dataset de tradução
    from test_translation_nano_gpt import TranslationDataset
    DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"
    dataset = TranslationDataset(DB_PATH)
    dataset.load_from_graph(max_pairs=1000)
    
    print(f"\nDataset: {len(dataset.pairs)} pares")
    
    # Treinar
    n_steps = 200
    losses = []
    t0 = time.perf_counter()
    
    print(f"\nTreinando por {n_steps} steps...")
    
    for step in range(n_steps):
        # Sample batch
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
        
        # CORREÇÃO: Usar extract_params_and_grads em vez de model.__dict__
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
    
    # Comparar com baseline
    print(f"\n{'='*80}")
    print("COMPARAÇÃO COM BASELINE")
    print(f"{'='*80}")
    
    print(f"\nBaseline (sem regularização):")
    print(f"  Parâmetros: 0.199M")
    print(f"  Dropout: 0.0")
    print(f"  Weight decay: 0.1")
    print(f"  Loss final: 0.74 (overfitting)")
    
    print(f"\nFase 1 (com regularização):")
    print(f"  Parâmetros: {model.get_num_params() / 1e6:.3f}M")
    print(f"  Dropout: 0.3")
    print(f"  Weight decay: 0.5")
    print(f"  Loss final: {losses[-1]:.4f}")
    
    if losses[-1] > 0.74:
        print(f"\n[!] Loss final maior que baseline")
        print(f"    Possível causa: regularização muito forte")
        print(f"    Próximo passo: reduzir dropout para 0.1-0.2")
    else:
        print(f"\n[x] Loss final menor que baseline")
        print(f"    Regularização está ajudando!")
    
    print(f"\n{'='*80}")
    print("[x] Fase 1 concluída!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_regularization()
