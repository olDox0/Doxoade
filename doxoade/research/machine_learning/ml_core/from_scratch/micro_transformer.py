# doxoade/research/machine_learning/ml_core/from_scratch/micro_transformer.py
"""
Micro-Transformer — Implementação minimalista de um bloco de Transformer.
Objetivo: Validar a matemática da Self-Attention + FFN em NumPy puro,
com otimizações validadas por benchmark (softmax fused).

Arquitetura:
  - Multi-Head Self-Attention (n_heads configurável)
  - Feed-Forward Network (2 camadas lineares)
  - Layer Normalization + Residual Connections
  - KV Cache para inferência eficiente

Otimizações:
  - Softmax fused (validado em benchmark)

Autor: Dionísio (Lab ML)
Data: 2026-12-29
Status: v1.2 - Multi-Head Attention (Fase 7)
"""
import numpy as np
from typing import Tuple, Dict, Optional


# ============================================================================
# FUNÇÕES AUXILIARES
# ============================================================================

def softmax_fused(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """
    Softmax fused: minimiza alocações intermediárias.
    """
    out = np.empty_like(x)
    x_max = np.max(x, axis=axis, keepdims=True)
    np.subtract(x, x_max, out=out)
    np.exp(out, out=out)
    sum_exp = np.sum(out, axis=axis, keepdims=True)
    np.divide(out, sum_exp, out=out)
    return out


def layer_norm(x: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    """Layer Normalization."""
    mean = np.mean(x, axis=-1, keepdims=True)
    std = np.std(x, axis=-1, keepdims=True)
    return (x - mean) / (std + eps)


# ============================================================================
# MULTI-HEAD SELF-ATTENTION
# ============================================================================

class MultiHeadSelfAttention:
    """
    Multi-Head Self-Attention.
    
    Input:  X (batch_size, seq_len, d_model)
    Output: out (batch_size, seq_len, d_model)
    
    Matemática:
      # Dividir d_model em n_heads
      d_k = d_model // n_heads
      
      # Projeções para cada head
      Q = X @ W_q  (batch_size, seq_len, d_model)
      K = X @ W_k  (batch_size, seq_len, d_model)
      V = X @ W_v  (batch_size, seq_len, d_model)
      
      # Reshape para separar heads
      Q = Q.reshape(batch_size, seq_len, n_heads, d_k).transpose(0, 2, 1, 3)
      K = K.reshape(batch_size, seq_len, n_heads, d_k).transpose(0, 2, 1, 3)
      V = V.reshape(batch_size, seq_len, n_heads, d_k).transpose(0, 2, 1, 3)
      
      # Atenção por head
      scores = Q @ K.T / sqrt(d_k)  (batch_size, n_heads, seq_len, seq_len)
      attn = softmax(scores)
      out = attn @ V  (batch_size, n_heads, seq_len, d_k)
      
      # Concatenar heads
      out = out.transpose(0, 2, 1, 3).reshape(batch_size, seq_len, d_model)
      
      # Projeção de saída
      out = out @ W_o
    """
    
    def __init__(self, d_model: int, n_heads: int):
        if d_model % n_heads != 0:
            raise ValueError(f"d_model ({d_model}) deve ser divisível por n_heads ({n_heads})")
        
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_k = d_model // n_heads
        
        # Inicialização de pesos (Xavier/Glorot)
        scale = np.sqrt(2.0 / (d_model + d_model))
        self.W_q = np.random.randn(d_model, d_model).astype(np.float32) * scale
        self.W_k = np.random.randn(d_model, d_model).astype(np.float32) * scale
        self.W_v = np.random.randn(d_model, d_model).astype(np.float32) * scale
        self.W_o = np.random.randn(d_model, d_model).astype(np.float32) * scale
    
    def forward(
        self, 
        X: np.ndarray, 
        mask: Optional[np.ndarray] = None,
        kv_cache: Optional[Dict[str, np.ndarray]] = None
    ) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """
        Forward pass da Multi-Head Self-Attention.
        
        Args:
            X: (batch_size, seq_len, d_model)
            mask: (batch_size, seq_len, seq_len) - máscara de atenção (opcional)
            kv_cache: cache de K e V para inferência (opcional)
        
        Returns:
            out: (batch_size, seq_len, d_model)
            cache: dict com K e V (para uso futuro)
        """
        batch_size, seq_len, d_model = X.shape
        
        # Projeções Q, K, V
        Q = X @ self.W_q  # (batch_size, seq_len, d_model)
        K = X @ self.W_k  # (batch_size, seq_len, d_model)
        V = X @ self.W_v  # (batch_size, seq_len, d_model)
        
        # Se há KV cache, concatenar com K e V atuais
        if kv_cache is not None:
            K = np.concatenate([kv_cache['K'], K], axis=1)
            V = np.concatenate([kv_cache['V'], V], axis=1)
        
        # Salvar K e V no cache
        cache = {'K': K, 'V': V}
        
        # Reshape para separar heads
        # (batch_size, seq_len, d_model) -> (batch_size, seq_len, n_heads, d_k)
        Q = Q.reshape(batch_size, seq_len, self.n_heads, self.d_k)
        K = K.reshape(batch_size, -1, self.n_heads, self.d_k)  # -1 porque K pode ter mais tokens (cache)
        V = V.reshape(batch_size, -1, self.n_heads, self.d_k)
        
        # Transpose para (batch_size, n_heads, seq_len, d_k)
        Q = Q.transpose(0, 2, 1, 3)  # (batch_size, n_heads, seq_len, d_k)
        K = K.transpose(0, 2, 1, 3)  # (batch_size, n_heads, seq_len_k, d_k)
        V = V.transpose(0, 2, 1, 3)  # (batch_size, n_heads, seq_len_k, d_k)
        
        # Calcular scores de atenção
        # Q: (batch_size, n_heads, seq_len, d_k)
        # K: (batch_size, n_heads, seq_len_k, d_k)
        # scores: (batch_size, n_heads, seq_len, seq_len_k)
        scores = Q @ K.transpose(0, 1, 3, 2) / np.sqrt(self.d_k)
        
        # Aplicar máscara se fornecida
        if mask is not None:
            # Expandir mask para (batch_size, 1, seq_len, seq_len_k)
            mask = mask[:, np.newaxis, :, :]
            scores = scores + mask * -1e9
        
        # Softmax (USANDO FUSED)
        attn_weights = softmax_fused(scores, axis=-1)  # (batch_size, n_heads, seq_len, seq_len_k)
        
        # Aplicar atenção aos valores
        # attn_weights: (batch_size, n_heads, seq_len, seq_len_k)
        # V: (batch_size, n_heads, seq_len_k, d_k)
        # out: (batch_size, n_heads, seq_len, d_k)
        out = attn_weights @ V
        
        # Transpose de volta para (batch_size, seq_len, n_heads, d_k)
        out = out.transpose(0, 2, 1, 3)
        
        # Concatenar heads: (batch_size, seq_len, d_model)
        out = out.reshape(batch_size, seq_len, d_model)
        
        # Projeção de saída
        out = out @ self.W_o
        
        return out, cache


# ============================================================================
# FEED-FORWARD NETWORK
# ============================================================================

class FeedForward:
    """
    Feed-Forward Network (2 camadas lineares com ReLU no meio).
    """
    
    def __init__(self, d_model: int, d_ff: int):
        self.d_model = d_model
        self.d_ff = d_ff
        
        # Inicialização de pesos (Xavier/Glorot)
        scale1 = np.sqrt(2.0 / (d_model + d_ff))
        self.W1 = np.random.randn(d_model, d_ff).astype(np.float32) * scale1
        self.b1 = np.zeros(d_ff, dtype=np.float32)
        
        scale2 = np.sqrt(2.0 / (d_ff + d_model))
        self.W2 = np.random.randn(d_ff, d_model).astype(np.float32) * scale2
        self.b2 = np.zeros(d_model, dtype=np.float32)
    
    def forward(self, X: np.ndarray) -> np.ndarray:
        """
        Forward pass do FFN.
        """
        # Primeira camada linear + ReLU
        h = X @ self.W1 + self.b1
        h = np.maximum(0, h)  # ReLU
        
        # Segunda camada linear
        out = h @ self.W2 + self.b2
        
        return out


# ============================================================================
# TRANSFORMER BLOCK
# ============================================================================

class TransformerBlock:
    """
    Bloco de Transformer completo (Attention + FFN + LayerNorm + Residual).
    """
    
    def __init__(self, d_model: int, d_ff: int, n_heads: int):
        self.d_model = d_model
        self.d_ff = d_ff
        self.n_heads = n_heads
        
        self.attention = MultiHeadSelfAttention(d_model, n_heads)
        self.ffn = FeedForward(d_model, d_ff)
    
    def forward(
        self, 
        X: np.ndarray, 
        mask: Optional[np.ndarray] = None,
        kv_cache: Optional[Dict[str, np.ndarray]] = None
    ) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """
        Forward pass do bloco de Transformer.
        """
        # Self-Attention com residual
        attn_input = layer_norm(X)
        attn_out, cache = self.attention.forward(attn_input, mask, kv_cache)
        X = X + attn_out  # Residual connection
        
        # FFN com residual
        ffn_input = layer_norm(X)
        ffn_out = self.ffn.forward(ffn_input)
        out = X + ffn_out  # Residual connection
        
        return out, cache


# ============================================================================
# MICRO-TRANSFORMER (Múltiplos Blocos)
# ============================================================================

class MicroTransformer:
    """
    Micro-Transformer com N blocos de Transformer.
    """
    
    def __init__(self, d_model: int, d_ff: int, n_layers: int, n_heads: int = 1):
        self.d_model = d_model
        self.d_ff = d_ff
        self.n_layers = n_layers
        self.n_heads = n_heads
        
        # Criar N blocos de Transformer
        self.blocks = [TransformerBlock(d_model, d_ff, n_heads) for _ in range(n_layers)]
    
    def forward(
        self, 
        X: np.ndarray, 
        mask: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """
        Forward pass do Micro-Transformer.
        """
        # Passar por todos os blocos
        for block in self.blocks:
            X, _ = block.forward(X, mask)
        
        # LayerNorm final
        out = layer_norm(X)
        
        return out


# ============================================================================
# TESTE BÁSICO
# ============================================================================

def test_micro_transformer():
    """Teste básico do Micro-Transformer com Multi-Head Attention."""
    print("\n[TESTE] Micro-Transformer (Multi-Head Attention)")
    print("=" * 70)
    
    # Hiperparâmetros
    batch_size = 2
    seq_len = 4
    d_model = 32
    d_ff = 64
    n_layers = 2
    n_heads = 4  # Novo: Multi-Head
    
    print(f"  Config:")
    print(f"    batch_size: {batch_size}")
    print(f"    seq_len: {seq_len}")
    print(f"    d_model: {d_model}")
    print(f"    d_ff: {d_ff}")
    print(f"    n_layers: {n_layers}")
    print(f"    n_heads: {n_heads}")
    
    # Criar modelo
    model = MicroTransformer(d_model, d_ff, n_layers, n_heads)
    
    # Input aleatório
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    
    print(f"\n  Input shape: {X.shape}")
    
    # Forward pass
    out = model.forward(X)
    
    print(f"  Output shape: {out.shape}")
    print(f"  Output range: [{out.min():.4f}, {out.max():.4f}]")
    print(f"  Output mean: {out.mean():.4f}")
    print(f"  Output std: {out.std():.4f}")
    
    # Verificar que output é finito
    assert np.all(np.isfinite(out)), "[ER] Output contém NaN ou Inf"
    
    # Verificar shape
    assert out.shape == (batch_size, seq_len, d_model), f"[ER] Shape incorreto: {out.shape}"
    
    print("\n  ✅ Teste passou")
    print("=" * 70)


if __name__ == "__main__":
    test_micro_transformer()
