# doxoade/research/machine_learning/ml_experiments/test_nano_gpt_adamw.py
"""
Teste de Treino com AdamW no NanoGPT.
Objetivo: Comparar Adam vs AdamW em treino real do NanoGPT.

AdamW aplica weight_decay APENAS a parâmetros 2D (matrizes),
nao a biases e layernorms. Isso produz melhor generalização.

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

# Importar funcoes do teste anterior
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_full_backward import (
    nano_gpt_forward_with_cache,
    nano_gpt_backward,
    compute_loss_and_grad
)
from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import Adam, AdamW
from doxoade.research.machine_learning.ml_core.from_scratch.lr_scheduler import (
    LRSchedulerConfig, CosineWarmupScheduler
)

# Importar NanoGPT
from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)


def generate_learnable_data(vocab_size: int, B: int, T: int, pattern_strength: float = 0.7):
    """Gera dados com padrao aprendivel."""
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


def extract_params_and_grads(model: NanoGPT, grads: dict):
    """Extrai dicionarios de parametros e gradientes para o otimizador."""
    params = {}
    
    # wte e wpe
    params['wte'] = model.wte
    params['wpe'] = model.wpe
    
    # ln_f
    params['ln_f_weight'] = model.ln_f_weight
    if model.ln_f_bias is not None:
        params['ln_f_bias'] = model.ln_f_bias
    
    # blocks
    for i, block in enumerate(model.blocks):
        prefix = f'block_{i}'
        
        # LayerNorm 1
        params[f'{prefix}_ln_1_weight'] = block.ln_1_weight
        if block.ln_1_bias is not None:
            params[f'{prefix}_ln_1_bias'] = block.ln_1_bias
        
        # Attention
        params[f'{prefix}_attn_W'] = block.attn.c_attn_w
        params[f'{prefix}_attn_proj_W'] = block.attn.c_proj_w
        
        # LayerNorm 2
        params[f'{prefix}_ln_2_weight'] = block.ln_2_weight
        if block.ln_2_bias is not None:
            params[f'{prefix}_ln_2_bias'] = block.ln_2_bias
        
        # MLP
        params[f'{prefix}_mlp_W_fc'] = block.mlp.c_fc_w
        params[f'{prefix}_mlp_W_proj'] = block.mlp.c_proj_w
        if hasattr(block.mlp, 'c_fc_b') and block.mlp.c_fc_b is not None:
            params[f'{prefix}_mlp_b_fc'] = block.mlp.c_fc_b
        if hasattr(block.mlp, 'c_proj_b') and block.mlp.c_proj_b is not None:
            params[f'{prefix}_mlp_b_proj'] = block.mlp.c_proj_b
    
    return params


def train_model(model: NanoGPT, optimizer, scheduler, idx, targets, n_epochs: int, name: str):
    """Treina o modelo e retorna historico de losses."""
    print(f"\n{'='*80}")
    print(f"TREINO: {name}")
    print("="*80)
    
    losses = []
    
    t0_total = time.perf_counter()
    
    for epoch in range(n_epochs):
        # Obter LR atual
        current_lr = optimizer.lr if scheduler is None else scheduler.get_lr(epoch)
        optimizer.lr = current_lr
        
        # Forward
        logits, loss, hidden_states = nano_gpt_forward_with_cache(model, idx, targets)
        
        # Backward
        _, grad_logits = compute_loss_and_grad(logits, targets)
        grads = nano_gpt_backward(model, grad_logits, hidden_states)
        
        # Extrair params e grads para o otimizador
        params = extract_params_and_grads(model, grads)
        
        # Update
        optimizer.step(params, grads)
        losses.append(loss)
        
        # Log a cada 10 epochs
        if epoch % 10 == 0 or epoch == n_epochs - 1:
            print(f"Epoch {epoch:3d} | LR: {current_lr:.6f} | Loss: {loss:.4f}")
    
    t1_total = time.perf_counter()
    total_time = t1_total - t0_total
    
    print(f"\nTempo total: {total_time:.2f}s")
    print(f"Loss inicial: {losses[0]:.4f}")
    print(f"Loss final: {losses[-1]:.4f}")
    print(f"Reducao: {(losses[0] - losses[-1]) / losses[0] * 100:.2f}%")
    
    return losses, total_time


def test_adam_vs_adamw():
    """Compara Adam vs AdamW no NanoGPT."""
    print("\n" + "=" * 80)
    print("TESTE: Adam vs AdamW no NanoGPT")
    print("=" * 80)
    
    # Configuracao
    config = NanoGPTConfig(
        vocab_size=100,
        block_size=32,
        n_layer=2,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    print(f"\nConfiguracao:")
    print(f"  Parametros: {NanoGPT(config).get_num_params() / 1e6:.3f}M")
    
    # Dados
    B, T = 4, 16
    np.random.seed(42)
    idx, targets = generate_learnable_data(config.vocab_size, B, T, pattern_strength=0.7)
    
    n_epochs = 100
    
    # ==========================================
    # TESTE 1: Adam com weight_decay=0.1
    # ==========================================
    model_adam = NanoGPT(config)
    optimizer_adam = Adam(learning_rate=0.001, weight_decay=0.1)
    
    losses_adam, time_adam = train_model(
        model_adam, optimizer_adam, scheduler=None, 
        idx=idx, targets=targets, n_epochs=n_epochs, 
        name="Adam (weight_decay=0.1)"
    )
    
    # ==========================================
    # TESTE 2: AdamW com weight_decay=0.1
    # ==========================================
    model_adamw = NanoGPT(config)
    optimizer_adamw = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    losses_adamw, time_adamw = train_model(
        model_adamw, optimizer_adamw, scheduler=None, 
        idx=idx, targets=targets, n_epochs=n_epochs, 
        name="AdamW (weight_decay=0.1, decay_2d_only=True)"
    )
    
    # ==========================================
    # COMPARACAO
    # ==========================================
    print(f"\n{'='*80}")
    print("COMPARACAO FINAL")
    print("="*80)
    
    reduction_adam = (losses_adam[0] - losses_adam[-1]) / losses_adam[0] * 100
    reduction_adamw = (losses_adamw[0] - losses_adamw[-1]) / losses_adamw[0] * 100
    
    print(f"\n{'Otimizador':<35} {'Loss Final':<15} {'Reducao':<15} {'Tempo':<15}")
    print("-" * 80)
    print(f"{'Adam (wd=0.1)':<35} {losses_adam[-1]:<15.4f} {reduction_adam:<15.2f}% {time_adam:<15.2f}s")
    print(f"{'AdamW (wd=0.1, 2D only)':<35} {losses_adamw[-1]:<15.4f} {reduction_adamw:<15.2f}% {time_adamw:<15.2f}s")
    
    # Analise
    print(f"\n{'='*80}")
    print("ANALISE")
    print("="*80)
    
    if losses_adamw[-1] < losses_adam[-1]:
        improvement = (losses_adam[-1] - losses_adamw[-1]) / losses_adam[-1] * 100
        print(f"\n[x] AdamW alcançou loss {improvement:.2f}% menor que Adam")
        print(f"[x] Weight decay desacoplado produz melhor generalização")
        print(f"[x] Aplicar weight_decay apenas a 2D evita regularização excessiva de biases")
    else:
        degradation = (losses_adamw[-1] - losses_adam[-1]) / losses_adam[-1] * 100
        print(f"\n[!] AdamW teve performance similar ou pior ({degradation:.2f}%)")
        print(f"[!] Em datasets sintéticos simples, a diferença pode ser mínima")
    
    # RAM
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    print(f"\n{'='*80}")
    print("CONCLUSAO")
    print("="*80)
    
    if losses_adamw[-1] < losses_adam[-1]:
        print(f"\n[x] AdamW é superior ao Adam para este cenário")
        print(f"[x] Próximo passo: integrar com LR scheduling e dados reais")
    else:
        print(f"\n[~] AdamW teve performance similar ao Adam neste dataset sintético")
        print(f"[~] Em dados reais, AdamW geralmente produz melhor generalização")
    
    print("="*80 + "\n")


if __name__ == "__main__":
    test_adam_vs_adamw()
