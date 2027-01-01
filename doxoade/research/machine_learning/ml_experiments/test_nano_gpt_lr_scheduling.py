# doxoade/research/machine_learning/ml_experiments/test_nano_gpt_lr_scheduling.py
"""
Teste de Treino com Learning Rate Scheduling.
Objetivo: Comparar Adam com LR Fixo vs Adam com Warmup + Cosine Decay.

O scheduling ajuda a:
1. Evitar divergencia no inicio (warmup)
2. Refinar os pesos no final do treino (decay para min_lr)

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
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_adam import Adam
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


def train_model(model: NanoGPT, optimizer, scheduler, idx, targets, n_epochs: int, name: str):
    """Treina o modelo e retorna historico de losses e lrs."""
    print(f"\n{'='*80}")
    print(f"TREINO: {name}")
    print("="*80)
    
    losses = []
    lrs = []
    
    t0_total = time.perf_counter()
    
    for epoch in range(n_epochs):
        # Obter LR atual
        current_lr = optimizer.lr if scheduler is None else scheduler.get_lr(epoch)
        optimizer.lr = current_lr  # Atualizar LR do otimizador
        lrs.append(current_lr)
        
        # Forward
        logits, loss, hidden_states = nano_gpt_forward_with_cache(model, idx, targets)
        
        # Backward
        _, grad_logits = compute_loss_and_grad(logits, targets)
        grads = nano_gpt_backward(model, grad_logits, hidden_states)
        
        # Update
        optimizer.step(grads)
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
    
    return losses, lrs, total_time


def test_lr_scheduling():
    """Compara LR Fixo vs LR Scheduling."""
    print("\n" + "=" * 80)
    print("TESTE: Learning Rate Scheduling vs LR Fixo")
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
    # TESTE 1: Adam com LR Fixo
    # ==========================================
    model_fixed = NanoGPT(config)
    optimizer_fixed = Adam(model_fixed, learning_rate=0.001)
    
    losses_fixed, lrs_fixed, time_fixed = train_model(
        model_fixed, optimizer_fixed, scheduler=None, 
        idx=idx, targets=targets, n_epochs=n_epochs, 
        name="Adam com LR Fixo (0.001)"
    )
    
    # ==========================================
    # TESTE 2: Adam com LR Scheduling (Warmup + Cosine Decay)
    # ==========================================
    model_sched = NanoGPT(config)
    optimizer_sched = Adam(model_sched, learning_rate=0.001)
    
    # Configuracao do scheduler escalada para 100 epochs
    sched_config = LRSchedulerConfig(
        learning_rate=0.001,
        min_lr=0.0001,
        warmup_iters=10,      # 10% do treino em warmup
        lr_decay_iters=100    # Decay completo no final do treino
    )
    scheduler = CosineWarmupScheduler(sched_config)
    
    losses_sched, lrs_sched, time_sched = train_model(
        model_sched, optimizer_sched, scheduler=scheduler, 
        idx=idx, targets=targets, n_epochs=n_epochs, 
        name="Adam com Warmup + Cosine Decay"
    )
    
    # ==========================================
    # COMPARACAO
    # ==========================================
    print(f"\n{'='*80}")
    print("COMPARACAO FINAL")
    print("="*80)
    
    reduction_fixed = (losses_fixed[0] - losses_fixed[-1]) / losses_fixed[0] * 100
    reduction_sched = (losses_sched[0] - losses_sched[-1]) / losses_sched[0] * 100
    
    print(f"\n{'Metodo':<35} {'Loss Final':<15} {'Reducao':<15} {'Tempo':<15}")
    print("-" * 80)
    print(f"{'LR Fixo':<35} {losses_fixed[-1]:<15.4f} {reduction_fixed:<15.2f}% {time_fixed:<15.2f}s")
    print(f"{'LR Scheduling (Warmup + Decay)':<35} {losses_sched[-1]:<15.4f} {reduction_sched:<15.2f}% {time_sched:<15.2f}s")
    
    # Analise
    print(f"\n{'='*80}")
    print("ANALISE")
    print("="*80)
    
    if losses_sched[-1] < losses_fixed[-1]:
        improvement = (losses_fixed[-1] - losses_sched[-1]) / losses_fixed[-1] * 100
        print(f"\n[x] LR Scheduling alcançou loss {improvement:.2f}% menor que LR Fixo")
        print(f"[x] O decaimento suave no final permitiu refinamento dos pesos")
        print(f"[x] O warmup inicial evitou divergencia ou atualizacoes bruscas")
    else:
        degradation = (losses_sched[-1] - losses_fixed[-1]) / losses_fixed[-1] * 100
        print(f"\n[!] LR Scheduling teve performance similar ou pior ({degradation:.2f}%)")
        print(f"[!] Possivel causa: warmup muito longo ou min_lr muito alto para este dataset simples")
    
    # Visualizacao ASCII da curva de Loss
    print(f"\nCurva de Loss (ASCII) - LR Scheduling:")
    print("-" * 80)
    
    max_loss = max(losses_sched)
    min_loss = min(losses_sched)
    width = 70
    height = 15
    
    normalized = [((loss - min_loss) / (max_loss - min_loss + 1e-8)) * height for loss in losses_sched]
    
    for row in range(height, -1, -1):
        line = ""
        if row == height:
            line += f"{max_loss:.2f} |"
        elif row == 0:
            line += f"{min_loss:.2f} |"
        else:
            line += "       |"
        
        for col in range(width):
            idx_col = int(col * len(normalized) / width)
            if idx_col < len(normalized) and normalized[idx_col] >= row:
                line += "#"
            else:
                line += " "
        print(line)
    
    print("       +" + "-" * width)
    print("        0" + " " * (width // 2 - 2) + f"50" + " " * (width // 2 - 2) + f"100")
    print(" " * 35 + "epoch")
    
    # RAM
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    print(f"\n{'='*80}")
    print("CONCLUSAO")
    print("="*80)
    
    if losses_sched[-1] < losses_fixed[-1]:
        print(f"\n[x] Learning Rate Scheduling é superior ao LR Fixo")
        print(f"[x] Proximo passo: Integrar com AutoTuner e dados reais")
    else:
        print(f"\n[~] LR Scheduling nao trouxe ganho significativo neste cenario")
        print(f"[~] Dataset muito simples pode nao precisar de decay agressivo")
    
    print("="*80 + "\n")


if __name__ == "__main__":
    test_lr_scheduling()
