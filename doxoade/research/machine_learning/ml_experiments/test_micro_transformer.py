# doxoade/research/machine_learning/ml_experiments/test_micro_transformer.py
"""
Teste de Validação do Micro-Transformer.
Objetivo: Validar que a implementação NumPy pura funciona corretamente.
"""
import sys
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import (
    MicroTransformer, SelfAttention, FeedForward, TransformerBlock
)


def test_self_attention():
    """Testa Self-Attention isoladamente."""
    print("\n[TESTE 1] Self-Attention")
    print("-" * 70)
    
    batch_size, seq_len, d_model = 2, 4, 16
    
    attention = SelfAttention(d_model)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    
    out, cache = attention.forward(X)
    
    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {out.shape}")
    print(f"  Cache K shape: {cache['K'].shape}")
    print(f"  Cache V shape: {cache['V'].shape}")
    
    assert out.shape == (batch_size, seq_len, d_model)
    assert cache['K'].shape == (batch_size, seq_len, d_model)
    assert cache['V'].shape == (batch_size, seq_len, d_model)
    assert np.all(np.isfinite(out))
    
    print("  ✅ Self-Attention passou")


def test_feed_forward():
    """Testa Feed-Forward isoladamente."""
    print("\n[TESTE 2] Feed-Forward")
    print("-" * 70)
    
    batch_size, seq_len, d_model, d_ff = 2, 4, 16, 32
    
    ffn = FeedForward(d_model, d_ff)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    
    out = ffn.forward(X)
    
    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {out.shape}")
    
    assert out.shape == (batch_size, seq_len, d_model)
    assert np.all(np.isfinite(out))
    
    print("  ✅ Feed-Forward passou")


def test_transformer_block():
    """Testa um bloco de Transformer."""
    print("\n[TESTE 3] Transformer Block")
    print("-" * 70)
    
    batch_size, seq_len, d_model, d_ff = 2, 4, 16, 32
    
    block = TransformerBlock(d_model, d_ff)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    
    out, cache = block.forward(X)
    
    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {out.shape}")
    
    assert out.shape == (batch_size, seq_len, d_model)
    assert np.all(np.isfinite(out))
    
    print("  ✅ Transformer Block passou")


def test_micro_transformer():
    """Testa Micro-Transformer completo."""
    print("\n[TESTE 4] Micro-Transformer")
    print("-" * 70)
    
    batch_size, seq_len, d_model, d_ff, n_layers = 2, 4, 16, 32, 2
    
    model = MicroTransformer(d_model, d_ff, n_layers)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    
    out = model.forward(X)
    
    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {out.shape}")
    print(f"  Output range: [{out.min():.4f}, {out.max():.4f}]")
    
    assert out.shape == (batch_size, seq_len, d_model)
    assert np.all(np.isfinite(out))
    
    print("  ✅ Micro-Transformer passou")


def test_kv_cache():
    """Testa KV Cache para inferência."""
    print("\n[TESTE 5] KV Cache (Inferência)")
    print("-" * 70)
    
    batch_size, d_model = 1, 16
    
    attention = SelfAttention(d_model)
    
    # Primeira token (seq_len=1)
    X1 = np.random.randn(batch_size, 1, d_model).astype(np.float32)
    out1, cache1 = attention.forward(X1)
    
    print(f"  Token 1 - Input shape: {X1.shape}")
    print(f"  Token 1 - Output shape: {out1.shape}")
    print(f"  Token 1 - Cache K shape: {cache1['K'].shape}")
    
    # Segunda token (seq_len=1, mas com cache)
    X2 = np.random.randn(batch_size, 1, d_model).astype(np.float32)
    out2, cache2 = attention.forward(X2, kv_cache=cache1)
    
    print(f"  Token 2 - Input shape: {X2.shape}")
    print(f"  Token 2 - Output shape: {out2.shape}")
    print(f"  Token 2 - Cache K shape: {cache2['K'].shape}")
    
    # Cache deve ter 2 tokens agora
    assert cache2['K'].shape == (batch_size, 2, d_model)
    assert cache2['V'].shape == (batch_size, 2, d_model)
    assert np.all(np.isfinite(out2))
    
    print("  ✅ KV Cache passou")


def main():
    """Executa todos os testes."""
    print("\n" + "=" * 70)
    print("🧪 TESTES DE VALIDAÇÃO: Micro-Transformer")
    print("=" * 70)
    
    test_self_attention()
    test_feed_forward()
    test_transformer_block()
    test_micro_transformer()
    test_kv_cache()
    
    print("\n" + "=" * 70)
    print("✅ TODOS OS TESTES PASSARAM")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
