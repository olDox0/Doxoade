# doxoade/research/machine_learning/ml_experiments/exp_nano_gpt_stress.py
"""
Teste de Estresse: NanoGPT com Backward REAL no lm_head.

Mudança crítica: backward pass REAL para wte (weight tying com lm_head).
Isso permite que o modelo REALMENTE aprenda (pelo menos a camada final).

Autor: Dionísio (Lab ML)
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

from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)


def softmax_stable(logits: np.ndarray) -> np.ndarray:
    logits_max = np.max(logits, axis=-1, keepdims=True)
    exp_logits = np.exp(logits - logits_max)
    return exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)


def compute_loss_and_grad(logits: np.ndarray, targets: np.ndarray) -> tuple:
    B, T, V = logits.shape
    probs = softmax_stable(logits)
    log_probs = np.log(probs + 1e-10)
    loss = -np.mean(log_probs[np.arange(B)[:, None], np.arange(T)[None, :], targets])
    
    grad_logits = probs.copy()
    grad_logits[np.arange(B)[:, None], np.arange(T)[None, :], targets] -= 1.0
    grad_logits /= (B * T)
    
    return float(loss), grad_logits


def generate_learnable_data(vocab_size: int, B: int, T: int, pattern_strength: float = 0.7) -> tuple:
    idx = np.zeros((B, T), dtype=np.int32)
    targets = np.zeros((B, T), dtype=np.int32)
    
    for b in range(B):
        idx[b, 0] = np.random.randint(0, vocab_size)
        
        for t in range(1, T):
            if np.random.rand() < pattern_strength:
                idx[b, t] = idx[b, t-1]
            else:
                idx[b, t] = np.random.randint(0, vocab_size)
        
        targets[b, :-1] = idx[b, 1:]
        targets[b, -1] = np.random.randint(0, vocab_size)
    
    return idx, targets


def mini_train_with_real_backward(
    model: NanoGPT, 
    idx: np.ndarray, 
    targets: np.ndarray, 
    n_steps: int = 100, 
    lr: float = 0.01,
    verbose: bool = True
) -> dict:
    """Mini-treino com backward REAL para o lm_head/wte."""
    losses = []
    grad_norms = []
    
    for step in range(n_steps):
        # Forward pass (retornando hidden para backward)
        logits, _, hidden = model.forward(idx, targets, return_hidden=True)
        
        # Calcular loss e gradiente
        loss, grad_logits = compute_loss_and_grad(logits, targets)
        losses.append(loss)
        
        grad_norm = np.linalg.norm(grad_logits)
        grad_norms.append(grad_norm)
        
        # Backward REAL para wte
        grad_wte = model.backward_lm_head(grad_logits, hidden)
        
        # Atualizar wte (weight tying: wte == lm_head)
        model.wte -= lr * grad_wte
        
        if verbose and (step % 20 == 0 or step == n_steps - 1):
            print(f"    Step {step:3d}: loss={loss:.4f}, grad_norm={grad_norm:.4f}, "
                  f"grad_wte_norm={np.linalg.norm(grad_wte):.4f}")
    
    initial_loss = losses[0]
    final_loss = losses[-1]
    loss_reduction = (initial_loss - final_loss) / (initial_loss + 1e-6)
    
    return {
        'initial_loss': initial_loss,
        'final_loss': final_loss,
        'loss_reduction': loss_reduction,
        'losses': losses,
        'grad_norms': grad_norms,
    }


def test_stress(config: NanoGPTConfig, n_steps: int = 100, lr: float = 0.01):
    print(f"\n{'='*70}")
    print(f"🔥 TESTE DE ESTRESSE: n_layer={config.n_layer}, n_head={config.n_head}, n_embd={config.n_embd}")
    print(f"{'='*70}")
    
    gc.collect()
    ram_before = get_ram_mb()
    
    model = NanoGPT(config)
    B, T = 4, config.block_size // 2
    idx, targets = generate_learnable_data(config.vocab_size, B, T, pattern_strength=0.7)
    
    print(f"\n  📊 Dados: B={B}, T={T}, vocab={config.vocab_size}")
    print(f"  🎯 Pattern strength: 0.7 (70% dos tokens seguem padrão)")
    
    # Benchmark de forward pass
    times = []
    for _ in range(10):
        t0 = time.perf_counter()
        logits, loss = model.forward(idx, targets)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    
    avg_time_ms = np.mean(times[2:])
    throughput = 1000 / avg_time_ms
    ram_peak = get_ram_mb()
    
    print(f"\n  ⏱️  Performance:")
    print(f"    Tempo: {avg_time_ms:.2f}ms | Throughput: {throughput:.1f} tok/s")
    print(f"    RAM: {ram_peak - ram_before:.1f}MB")
    
    # Mini-treino com backward REAL
    print(f"\n  📉 Mini-treino ({n_steps} steps, lr={lr}):")
    train_result = mini_train_with_real_backward(model, idx, targets, n_steps=n_steps, lr=lr, verbose=True)
    
    print(f"\n  📊 Resultado do Treino:")
    print(f"    Loss inicial: {train_result['initial_loss']:.4f}")
    print(f"    Loss final: {train_result['final_loss']:.4f}")
    print(f"    Redução: {train_result['loss_reduction']:.2%}")
    
    if train_result['loss_reduction'] < 0.01:
        print(f"    ❌ Modelo NÃO está aprendendo (redução < 1%)")
    elif train_result['loss_reduction'] < 0.10:
        print(f"    ⚠️  Modelo está aprendendo POUCO (redução < 10%)")
    else:
        print(f"    ✅ Modelo está aprendendo BEM (redução >= 10%)")
    
    avg_grad_norm = np.mean(train_result['grad_norms'])
    if avg_grad_norm < 1e-6:
        print(f"    ❌ Gradiente muito pequeno (média: {avg_grad_norm:.2e})")
    elif avg_grad_norm > 100:
        print(f"    ⚠️  Gradiente muito grande (média: {avg_grad_norm:.2e})")
    else:
        print(f"    ✅ Gradiente saudável (média: {avg_grad_norm:.2e})")
    
    del model
    gc.collect()
    
    return {
        'avg_time_ms': avg_time_ms,
        'throughput': throughput,
        'ram_peak_mb': ram_peak - ram_before,
        'initial_loss': train_result['initial_loss'],
        'final_loss': train_result['final_loss'],
        'loss_reduction': train_result['loss_reduction'],
        'avg_grad_norm': avg_grad_norm,
    }


def main():
    print("\n" + "=" * 70)
    print("🔥 TESTE DE ESTRESSE: NanoGPT com Backward REAL no lm_head")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    configs = [
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=32, bias=False),
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=64, bias=False),
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=4, n_head=4, n_embd=64, bias=False),
    ]
    
    results = []
    
    for config in configs:
        result = test_stress(config, n_steps=100, lr=0.01)
        results.append((config, result))
    
    print("\n" + "=" * 70)
    print("📊 RELATÓRIO FINAL: Comparação de Configurações")
    print("=" * 70)
    
    print(f"\n{'Config':<30} {'Tempo(ms)':<10} {'Tok/s':<8} {'Loss Red':<10} {'Grad Norm':<12}")
    print("-" * 80)
    
    for config, result in results:
        label = f"L{config.n_layer}_H{config.n_head}_E{config.n_embd}"
        print(f"{label:<30} {result['avg_time_ms']:<10.2f} {result['throughput']:<8.1f} "
              f"{result['loss_reduction']:<10.2%} {result['avg_grad_norm']:<12.2e}")
    
    print("\n" + "=" * 70)
    print("💡 ANÁLISE:")
    print("=" * 70)
    
    learning_models = [(c, r) for c, r in results if r['loss_reduction'] >= 0.10]
    
    if not learning_models:
        print("  ❌ NENHUM modelo está aprendendo!")
        print("  Nota: Estamos treinando APENAS o lm_head (wte).")
        print("  Os blocos do transformer NÃO estão sendo atualizados.")
        print("  Para aprendizado completo, precisamos implementar backward")
        print("  completo do transformer (projeto muito maior).")
    else:
        print(f"  ✅ {len(learning_models)}/{len(results)} modelos estão aprendendo")
        print("  (treinando apenas o lm_head/wte)")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
