# doxoade/research/machine_learning/ml_experiments/test_nano_gpt_selftest.py
"""
Self-Test Abrangente do NanoGPT.
Objetivo: Validar todas as funcionalidades críticas antes de uso em produção.

Testes:
  1. Forward pass básico (shapes corretos)
  2. Máscara causal (tokens futuros não vazam)
  3. Weight tying (wte == lm_head)
  4. Loss com targets (cross-entropy)
  5. Geração autoregressiva (generate)
  6. Consistência numérica (determinismo)
  7. Testes de borda (seq_len > block_size, vocab out of range)
  8. Crop block size
  9. Estimativa de MFU
  10. Contagem de parâmetros

Autor: Dionísio (Lab ML)
Data: 2026-12-31
"""
import sys
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)


def test_1_forward_basic():
    """Teste 1: Forward pass básico - shapes corretos."""
    print("\n[TESTE 1] Forward pass básico")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    B, T = 2, 16
    idx = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    
    logits, loss = model.forward(idx)
    
    assert logits.shape == (B, T, config.vocab_size), f"Shape incorreto: {logits.shape}"
    assert loss is None, "Loss deveria ser None sem targets"
    assert np.all(np.isfinite(logits)), "Logits contém NaN ou Inf"
    
    print(f"  ✅ Forward pass: logits shape {logits.shape}")


def test_2_causal_mask():
    """Teste 2: Máscara causal - tokens futuros não vazam."""
    print("\n[TESTE 2] Máscara causal")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    # Gerar dois inputs: um normal, outro com tokens futuros modificados
    B, T = 1, 8
    idx1 = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    idx2 = idx1.copy()
    idx2[0, 4:] = 99  # Modificar tokens futuros (posição 4-7)
    
    # Forward em ambos
    logits1, _ = model.forward(idx1)
    logits2, _ = model.forward(idx2)
    
    # Os logits das posições 0-3 devem ser idênticos (máscara causal funciona)
    diff = np.abs(logits1[0, :4] - logits2[0, :4]).max()
    
    assert diff < 1e-5, f"Máscara causal falhou: diff={diff}"
    
    print(f"  ✅ Máscara causal: tokens futuros não afetam posições passadas (diff={diff:.2e})")


def test_3_weight_tying():
    """Teste 3: Weight tying - wte == lm_head."""
    print("\n[TESTE 3] Weight tying")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    # Verificar que lm_head usa wte (weight tying)
    # No forward: logits = x @ self.wte.T
    # Isso significa que o lm_head é implicitamente wte.T
    
    # Testar: modificar wte e verificar que logits mudam
    B, T = 1, 4
    idx = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    
    logits_before, _ = model.forward(idx)
    
    # Modificar wte
    model.wte[0, 0] += 1.0
    
    logits_after, _ = model.forward(idx)
    
    # Se weight tying funciona, logits devem mudar
    diff = np.abs(logits_before - logits_after).max()
    assert diff > 1e-5, "Weight tying não está funcionando (logits não mudaram)"
    
    print(f"  ✅ Weight tying: modificação em wte afeta logits (diff={diff:.2e})")


def test_4_loss_with_targets():
    """Teste 4: Loss com targets - cross-entropy funciona."""
    print("\n[TESTE 4] Loss com targets")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    B, T = 2, 8
    idx = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    targets = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    
    logits, loss = model.forward(idx, targets)
    
    assert loss is not None, "Loss deveria ser calculada com targets"
    assert np.isfinite(loss), f"Loss não é finita: {loss}"
    assert loss > 0, f"Loss deveria ser positiva: {loss}"
    
    # Loss inicial (modelo não treinado) deve ser próxima de -log(1/vocab_size)
    expected_loss = np.log(config.vocab_size)
    assert abs(loss - expected_loss) < 1.0, f"Loss muito diferente do esperado: {loss} vs {expected_loss}"
    
    print(f"  ✅ Loss com targets: {loss:.4f} (esperado ~{expected_loss:.4f})")


def test_5_generate():
    """Teste 5: Geração autoregressiva."""
    print("\n[TESTE 5] Geração autoregressiva")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    B = 1
    prompt = np.array([[1, 2, 3, 4]], dtype=np.int32)
    
    # Gerar 5 tokens
    generated = model.generate(prompt, max_new_tokens=5, temperature=1.0)
    
    assert generated.shape == (B, 4 + 5), f"Shape incorreto: {generated.shape}"
    assert np.all(generated[:, :4] == prompt), "Prompt foi modificado"
    assert np.all(np.isin(generated, np.arange(config.vocab_size))), "Tokens fora do vocab"
    
    print(f"  ✅ Geração: {prompt.tolist()} -> {generated.tolist()}")


def test_6_determinism():
    """Teste 6: Consistência numérica - mesmo input = mesmo output."""
    print("\n[TESTE 6] Consistência numérica (determinismo)")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    B, T = 2, 8
    idx = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
    
    # Forward duas vezes
    logits1, loss1 = model.forward(idx)
    logits2, loss2 = model.forward(idx)
    
    diff_logits = np.abs(logits1 - logits2).max()
    diff_loss = abs(loss1 - loss2) if loss1 is not None else 0
    
    assert diff_logits < 1e-6, f"Logits não determinísticos: diff={diff_logits}"
    assert diff_loss < 1e-6, f"Loss não determinística: diff={diff_loss}"
    
    print(f"  ✅ Determinismo: diff_logits={diff_logits:.2e}, diff_loss={diff_loss:.2e}")


def test_7_edge_cases():
    """Teste 7: Testes de borda."""
    print("\n[TESTE 7] Testes de borda")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    # Teste 7a: seq_len > block_size deve falhar
    try:
        idx = np.random.randint(0, config.vocab_size, size=(1, 50), dtype=np.int32)
        model.forward(idx)
        assert False, "Deveria falhar com seq_len > block_size"
    except AssertionError as e:
        if "block size" in str(e):
            print(f"  ✅ Teste 7a: seq_len > block_size corretamente rejeitado")
        else:
            raise
    
    # Teste 7b: vocab out of range
    try:
        idx = np.array([[999]], dtype=np.int32)  # vocab_size=100
        model.forward(idx)
        assert False, "Deveria falhar com vocab out of range"
    except IndexError:
        print(f"  ✅ Teste 7b: vocab out of range corretamente rejeitado")
    
    # Teste 7c: seq_len = 1 (edge case)
    idx = np.random.randint(0, config.vocab_size, size=(1, 1), dtype=np.int32)
    logits, _ = model.forward(idx)
    assert logits.shape == (1, 1, config.vocab_size)
    print(f"  ✅ Teste 7c: seq_len=1 funciona")


def test_8_crop_block_size():
    """Teste 8: Crop block size."""
    print("\n[TESTE 8] Crop block size")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=64, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    assert model.config.block_size == 64
    assert model.wpe.shape[0] == 64
    
    # Crop para 32
    model.crop_block_size(32)
    
    assert model.config.block_size == 32
    assert model.wpe.shape[0] == 32
    
    # Verificar que máscara causal também foi cropada
    for block in model.blocks:
        assert block.attn.causal_mask.shape[-1] == 32
    
    print(f"  ✅ Crop block size: 64 -> 32 (wpe e máscara causal atualizados)")


def test_9_estimate_mfu():
    """Teste 9: Estimativa de MFU."""
    print("\n[TESTE 9] Estimativa de MFU")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    # Estimar MFU com parâmetros fictícios
    fwdbwd_per_iter = 10
    dt = 1.0  # 1 segundo
    
    mfu = model.estimate_mfu(fwdbwd_per_iter, dt)
    
    assert np.isfinite(mfu), f"MFU não é finito: {mfu}"
    assert mfu >= 0, f"MFU não pode ser negativo: {mfu}"
    
    print(f"  ✅ MFU estimado: {mfu:.6f} ({mfu*100:.4f}% do pico A100)")


def test_10_param_count():
    """Teste 10: Contagem de parâmetros."""
    print("\n[TESTE 10] Contagem de parâmetros")
    print("-" * 70)
    
    config = NanoGPTConfig(
        vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=16
    )
    model = NanoGPT(config)
    
    # Contar manualmente
    n_params_manual = 0
    n_params_manual += model.wte.size  # vocab_size * n_embd
    n_params_manual += model.wpe.size  # block_size * n_embd
    
    for block in model.blocks:
        n_params_manual += block.attn.c_attn_w.size  # n_embd * 3*n_embd
        n_params_manual += block.attn.c_proj_w.size  # n_embd * n_embd
        n_params_manual += block.mlp.c_fc_w.size     # n_embd * 4*n_embd
        n_params_manual += block.mlp.c_proj_w.size   # 4*n_embd * n_embd
    
    # Subtrair wpe (non_embedding=True por padrão)
    n_params_manual -= model.wpe.size
    
    n_params_model = model.get_num_params()
    
    assert n_params_model == n_params_manual, f"Contagem incorreta: {n_params_model} vs {n_params_manual}"
    
    print(f"  ✅ Contagem de parâmetros: {n_params_model:,} ({n_params_model/1e6:.3f}M)")


def main():
    """Executa todos os testes."""
    print("\n" + "=" * 70)
    print("🧪 SELF-TEST ABRANGENTE: NanoGPT")
    print("=" * 70)
    
    tests = [
        test_1_forward_basic,
        test_2_causal_mask,
        test_3_weight_tying,
        test_4_loss_with_targets,
        test_5_generate,
        test_6_determinism,
        test_7_edge_cases,
        test_8_crop_block_size,
        test_9_estimate_mfu,
        test_10_param_count,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"  ❌ FALHOU: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"[RESULTADO] {passed}/{len(tests)} testes passaram")
    print("=" * 70)
    
    if failed > 0:
        print(f"\n❌ {failed} teste(s) falharam - bugs detectados!")
        return 1
    else:
        print(f"\n✅ Todos os testes passaram - NanoGPT está funcional!")
        return 0


if __name__ == "__main__":
    sys.exit(main())
