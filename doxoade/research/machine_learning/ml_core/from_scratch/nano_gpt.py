# doxoade/research/machine_learning/ml_core/from_scratch/nano_gpt.py
"""
NanoGPT Implementation in NumPy (From Scratch).
Baseado no nanoGPT do Andrej Karpathy, adaptado para o pipeline Doxoade.

Diferenças do MicroTransformer anterior:
  - Causal Self-Attention (máscara triangular inferior)
  - Learnable Position Embeddings
  - GELU activation no MLP
  - Bias=False por padrão (mais eficiente, menos parâmetros)
  - Weight Tying (wte == lm_head weights)

Autor: Dionísio (Lab ML)
Data: 2026-12-31
"""
import numpy as np
from typing import Tuple, Dict, Optional
from dataclasses import dataclass


# ============================================================================
# FUNÇÕES AUXILIARES
# ============================================================================

def gelu(x: np.ndarray) -> np.ndarray:
    """Gaussian Error Linear Unit (GELU) approximation."""
    return 0.5 * x * (1.0 + np.tanh(np.sqrt(2.0 / np.pi) * (x + 0.044715 * x**3)))


def softmax_fused(x: np.ndarray, axis: int = -1, mask: Optional[np.ndarray] = None) -> np.ndarray:
    """Softmax fused com suporte a máscara causal."""
    out = np.empty_like(x)
    
    if mask is not None:
        x = np.where(mask == 0, -1e9, x)
    
    x_max = np.max(x, axis=axis, keepdims=True)
    np.subtract(x, x_max, out=out)
    np.exp(out, out=out)
    sum_exp = np.sum(out, axis=axis, keepdims=True)
    np.divide(out, sum_exp, out=out)
    return out


def layer_norm(x: np.ndarray, weight: np.ndarray, bias: Optional[np.ndarray], eps: float = 1e-5) -> np.ndarray:
    """Layer Normalization com pesos e bias opcionais."""
    mean = np.mean(x, axis=-1, keepdims=True)
    std = np.std(x, axis=-1, keepdims=True)
    x_norm = (x - mean) / (std + eps)
    
    if bias is not None:
        return x_norm * weight + bias
    return x_norm * weight


# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

@dataclass
class NanoGPTConfig:
    vocab_size: int = 50257
    block_size: int = 1024
    n_layer: int = 12
    n_head: int = 12
    n_embd: int = 768
    dropout: float = 0.0
    bias: bool = False


# ============================================================================
# CAMADAS DO MODELO
# ============================================================================

class CausalSelfAttention:
    def __init__(self, config: NanoGPTConfig):
        assert config.n_embd % config.n_head == 0
        
        self.n_head = config.n_head
        self.n_embd = config.n_embd
        self.head_dim = config.n_embd // config.n_head
        self.bias = config.bias
        
        scale = np.sqrt(2.0 / (config.n_embd + config.n_embd))
        self.c_attn_w = np.random.randn(config.n_embd, 3 * config.n_embd).astype(np.float32) * scale
        self.c_proj_w = np.random.randn(config.n_embd, config.n_embd).astype(np.float32) * scale
        
        if self.bias:
            self.c_attn_b = np.zeros(3 * config.n_embd, dtype=np.float32)
            self.c_proj_b = np.zeros(config.n_embd, dtype=np.float32)
        
        self.register_buffer(config.block_size)
    
    def register_buffer(self, block_size: int):
        mask = np.tril(np.ones((block_size, block_size), dtype=np.float32))
        self.causal_mask = mask.reshape(1, 1, block_size, block_size)
    
    def forward(self, x: np.ndarray) -> np.ndarray:
        B, T, C = x.shape
        
        if self.bias:
            qkv = x @ self.c_attn_w + self.c_attn_b
        else:
            qkv = x @ self.c_attn_w
            
        q, k, v = np.split(qkv, 3, axis=-1)
        
        q = q.reshape(B, T, self.n_head, self.head_dim).transpose(0, 2, 1, 3)
        k = k.reshape(B, T, self.n_head, self.head_dim).transpose(0, 2, 1, 3)
        v = v.reshape(B, T, self.n_head, self.head_dim).transpose(0, 2, 1, 3)
        
        att = (q @ k.transpose(0, 1, 3, 2)) * (1.0 / np.sqrt(self.head_dim))
        mask = self.causal_mask[:, :, :T, :T]
        att = softmax_fused(att, axis=-1, mask=mask)
        y = att @ v
        y = y.transpose(0, 2, 1, 3).reshape(B, T, C)
        
        if self.bias:
            y = y @ self.c_proj_w + self.c_proj_b
        else:
            y = y @ self.c_proj_w
            
        return y


class MLP:
    def __init__(self, config: NanoGPTConfig):
        self.n_embd = config.n_embd
        self.bias = config.bias
        
        scale1 = np.sqrt(2.0 / (config.n_embd + 4 * config.n_embd))
        self.c_fc_w = np.random.randn(config.n_embd, 4 * config.n_embd).astype(np.float32) * scale1
        
        scale2 = np.sqrt(2.0 / (4 * config.n_embd + config.n_embd))
        self.c_proj_w = np.random.randn(4 * config.n_embd, config.n_embd).astype(np.float32) * scale2
        
        if self.bias:
            self.c_fc_b = np.zeros(4 * config.n_embd, dtype=np.float32)
            self.c_proj_b = np.zeros(config.n_embd, dtype=np.float32)
    
    def forward(self, x: np.ndarray) -> np.ndarray:
        if self.bias:
            x = x @ self.c_fc_w + self.c_fc_b
        else:
            x = x @ self.c_fc_w
            
        x = gelu(x)
        
        if self.bias:
            x = x @ self.c_proj_w + self.c_proj_b
        else:
            x = x @ self.c_proj_w
            
        return x


class Block:
    def __init__(self, config: NanoGPTConfig):
        self.ln_1_weight = np.ones(config.n_embd, dtype=np.float32)
        self.ln_1_bias = np.zeros(config.n_embd, dtype=np.float32) if config.bias else None
        
        self.attn = CausalSelfAttention(config)
        
        self.ln_2_weight = np.ones(config.n_embd, dtype=np.float32)
        self.ln_2_bias = np.zeros(config.n_embd, dtype=np.float32) if config.bias else None
        
        self.mlp = MLP(config)
    
    def forward(self, x: np.ndarray) -> np.ndarray:
        x = x + self.attn.forward(layer_norm(x, self.ln_1_weight, self.ln_1_bias))
        x = x + self.mlp.forward(layer_norm(x, self.ln_2_weight, self.ln_2_bias))
        return x


class NanoGPT:
    def __init__(self, config: NanoGPTConfig):
        self.config = config
        
        scale = np.sqrt(2.0 / (config.vocab_size + config.n_embd))
        self.wte = np.random.randn(config.vocab_size, config.n_embd).astype(np.float32) * scale
        self.wpe = np.random.randn(config.block_size, config.n_embd).astype(np.float32) * scale
        
        self.blocks = [Block(config) for _ in range(config.n_layer)]
        
        self.ln_f_weight = np.ones(config.n_embd, dtype=np.float32)
        self.ln_f_bias = np.zeros(config.n_embd, dtype=np.float32) if config.bias else None
    
    def get_num_params(self, non_embedding: bool = True) -> int:
        n_params = self.wte.size + self.wpe.size
        n_params += sum(
            block.attn.c_attn_w.size + block.attn.c_proj_w.size +
            block.mlp.c_fc_w.size + block.mlp.c_proj_w.size
            for block in self.blocks
        )
        if self.config.bias:
            n_params += sum(
                block.attn.c_attn_b.size + block.attn.c_proj_b.size +
                block.mlp.c_fc_b.size + block.mlp.c_proj_b.size +
                block.ln_1_bias.size + block.ln_2_bias.size
                for block in self.blocks
            )
            n_params += self.ln_f_bias.size
        
        if non_embedding:
            n_params -= self.wpe.size
        
        return n_params
    
    def forward(self, idx: np.ndarray, targets: Optional[np.ndarray] = None, 
                return_hidden: bool = False) -> Tuple:
        """
        Forward pass.
        
        Args:
            idx: (B, T) array de índices de tokens
            targets: (B, T) array de índices alvo (para cálculo de loss)
            return_hidden: se True, retorna também a hidden state antes do lm_head
            
        Returns:
            Se return_hidden=False: (logits, loss)
            Se return_hidden=True: (logits, loss, hidden)
        """
        B, T = idx.shape
        assert T <= self.config.block_size
        
        tok_emb = self.wte[idx]
        pos = np.arange(0, T, dtype=np.int32)
        pos_emb = self.wpe[pos]
        
        x = tok_emb + pos_emb
        
        for block in self.blocks:
            x = block.forward(x)
        
        x = layer_norm(x, self.ln_f_weight, self.ln_f_bias)
        
        # Salvar hidden state ANTES do lm_head (para backward)
        hidden = x
        
        logits = x @ self.wte.T
        
        loss = None
        if targets is not None:
            B, T, C = logits.shape
            logits_flat = logits.reshape(-1, C)
            targets_flat = targets.reshape(-1)
            
            logits_max = np.max(logits_flat, axis=-1, keepdims=True)
            exp_logits = np.exp(logits_flat - logits_max)
            probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
            
            nll = -np.log(probs[np.arange(len(targets_flat)), targets_flat] + 1e-10)
            loss = float(np.mean(nll))
        
        if return_hidden:
            return logits, loss, hidden
        return logits, loss
    
    def backward_lm_head(self, grad_logits: np.ndarray, hidden: np.ndarray) -> np.ndarray:
        """
        Backward pass REAL apenas para o lm_head (weight tying com wte).
        
        Args:
            grad_logits: (B, T, V) gradiente em relação aos logits
            hidden: (B, T, n_embd) hidden state antes do lm_head
            
        Returns:
            grad_wte: (V, n_embd) gradiente em relação a wte
        """
        # logits = hidden @ wte.T
        # d(loss)/d(wte) = grad_logits.T @ hidden
        # grad_logits: (B, T, V), hidden: (B, T, n_embd)
        # grad_wte: (V, n_embd)
        
        B, T, V = grad_logits.shape
        n_embd = hidden.shape[-1]
        
        # Reshape para facilitar: (B*T, V) e (B*T, n_embd)
        grad_logits_flat = grad_logits.reshape(-1, V)
        hidden_flat = hidden.reshape(-1, n_embd)
        
        # grad_wte = grad_logits.T @ hidden
        grad_wte = grad_logits_flat.T @ hidden_flat
        
        return grad_wte
    
    def crop_block_size(self, block_size: int):
        assert block_size <= self.config.block_size
        self.config.block_size = block_size
        self.wpe = self.wpe[:block_size]
        for block in self.blocks:
            block.attn.causal_mask = block.attn.causal_mask[:, :, :block_size, :block_size]
    
    def estimate_mfu(self, fwdbwd_per_iter: int, dt: float) -> float:
        N = self.get_num_params()
        cfg = self.config
        L, H, Q, T = cfg.n_layer, cfg.n_head, cfg.n_embd // cfg.n_head, cfg.block_size
        
        flops_per_token = 6 * N + 12 * L * H * Q * T
        flops_per_fwdbwd = flops_per_token * T
        flops_per_iter = flops_per_fwdbwd * fwdbwd_per_iter
        
        flops_achieved = flops_per_iter * (1.0 / dt)
        flops_promised = 312e12
        
        mfu = flops_achieved / flops_promised
        return mfu
    
    def generate(self, idx: np.ndarray, max_new_tokens: int, 
                 temperature: float = 1.0, top_k: Optional[int] = None) -> np.ndarray:
        for _ in range(max_new_tokens):
            idx_cond = idx if idx.shape[1] <= self.config.block_size else idx[:, -self.config.block_size:]
            logits, _ = self.forward(idx_cond)
            logits = logits[:, -1, :] / temperature
            
            if top_k is not None:
                v = np.sort(logits, axis=-1)[:, -top_k:]
                threshold = v[:, [0]]
                logits = np.where(logits < threshold, -np.inf, logits)
            
            logits_max = np.max(logits, axis=-1, keepdims=True)
            exp_logits = np.exp(logits - logits_max)
            probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
            
            B = probs.shape[0]
            idx_next = np.zeros((B, 1), dtype=np.int32)
            for b in range(B):
                cum_probs = np.cumsum(probs[b])
                r = np.random.rand()
                idx_next[b, 0] = np.searchsorted(cum_probs, r)
            
            idx = np.concatenate([idx, idx_next], axis=1)
        
        return idx


# ============================================================================
# TESTE BÁSICO
# ============================================================================

def test_nano_gpt():
    print("\n[TESTE] NanoGPT (Causal, GELU, Weight Tying, Bias=False)")
    print("=" * 70)
    
    config = NanoGPTConfig(
        vocab_size=1000, block_size=64, n_layer=4, n_head=4, n_embd=64, dropout=0.0, bias=False
    )
    
    model = NanoGPT(config)
    print(f"  Parâmetros: {model.get_num_params() / 1e6:.3f}M")
    
    B, T = 2, 32
    idx = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    targets = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    
    print(f"  Input shape: {idx.shape}")
    
    logits, loss = model.forward(idx, targets)
    
    print(f"  Logits shape: {logits.shape}")
    print(f"  Loss: {loss:.4f}")
    
    assert np.all(np.isfinite(logits)), "[ER] Logits contém NaN ou Inf"
    assert np.isfinite(loss), "[ER] Loss contém NaN ou Inf"
    
    # Testar backward_lm_head
    grad_logits = np.random.randn(*logits.shape).astype(np.float32) * 0.01
    logits2, loss2, hidden = model.forward(idx, targets, return_hidden=True)
    grad_wte = model.backward_lm_head(grad_logits, hidden)
    
    print(f"  grad_wte shape: {grad_wte.shape}")
    assert grad_wte.shape == model.wte.shape, f"Shape incorreto: {grad_wte.shape}"
    assert np.all(np.isfinite(grad_wte)), "[ER] grad_wte contém NaN ou Inf"
    
    print("\n  ✅ Teste passou (forward + backward_lm_head)")
    print("=" * 70)


if __name__ == "__main__":
    test_nano_gpt()
