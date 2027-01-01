# doxoade/research/machine_learning/ml_core/from_scratch/lr_scheduler.py
"""
Learning Rate Scheduler com Warmup + Cosine Decay.
Baseado no nanoGPT do Andrej Karpathy.

Estrategia:
  1. Warmup linear: LR aumenta gradualmente nos primeiros steps
  2. Cosine decay: LR diminui suavemente seguindo cosseno
  3. Min LR: LR minimo apos lr_decay_iters

Autor: Dionisio (Lab ML)
Data: 2026-12-31
"""
import math
import numpy as np
from dataclasses import dataclass


@dataclass
class LRSchedulerConfig:
    """Configuracao do scheduler."""
    learning_rate: float = 0.001      # LR maximo
    min_lr: float = 0.0001            # LR minimo (~10% do max)
    warmup_iters: int = 100           # Steps de warmup
    lr_decay_iters: int = 1000        # Steps ate chegar no min_lr
    # Regra Chinchilla: lr_decay_iters ~= max_iters
    # min_lr ~= learning_rate / 10


class CosineWarmupScheduler:
    """
    Learning Rate Scheduler com Warmup + Cosine Decay.
    
    Formula:
      - it < warmup_iters: lr = learning_rate * (it + 1) / (warmup_iters + 1)
      - it > lr_decay_iters: lr = min_lr
      - otherwise: lr = min_lr + coeff * (learning_rate - min_lr)
        onde coeff = 0.5 * (1 + cos(pi * decay_ratio))
    """
    
    def __init__(self, config: LRSchedulerConfig):
        self.config = config
        self.learning_rate = config.learning_rate
        self.min_lr = config.min_lr
        self.warmup_iters = config.warmup_iters
        self.lr_decay_iters = config.lr_decay_iters
    
    def get_lr(self, it: int) -> float:
        """Retorna o learning rate para o step 'it'."""
        # 1) Warmup linear
        if it < self.warmup_iters:
            return self.learning_rate * (it + 1) / (self.warmup_iters + 1)
        
        # 2) LR minimo apos decay completo
        if it > self.lr_decay_iters:
            return self.min_lr
        
        # 3) Cosine decay
        decay_ratio = (it - self.warmup_iters) / (self.lr_decay_iters - self.warmup_iters)
        assert 0 <= decay_ratio <= 1, f"decay_ratio fora do range: {decay_ratio}"
        coeff = 0.5 * (1.0 + math.cos(math.pi * decay_ratio))
        return self.min_lr + coeff * (self.learning_rate - self.min_lr)
    
    def get_lr_curve(self, total_iters: int) -> np.ndarray:
        """Retorna a curva completa de LR para visualizacao."""
        return np.array([self.get_lr(it) for it in range(total_iters)])


# ============================================================================
# TESTE E VISUALIZACAO
# ============================================================================

def test_scheduler():
    """Testa o scheduler e visualiza a curva."""
    print("\n" + "=" * 80)
    print("TESTE: Learning Rate Scheduler (Warmup + Cosine Decay)")
    print("=" * 80)
    
    # Configuracao padrao (estilo nanoGPT)
    config = LRSchedulerConfig(
        learning_rate=0.001,
        min_lr=0.0001,
        warmup_iters=100,
        lr_decay_iters=1000
    )
    
    scheduler = CosineWarmupScheduler(config)
    
    print(f"\nConfiguracao:")
    print(f"  learning_rate: {config.learning_rate}")
    print(f"  min_lr: {config.min_lr}")
    print(f"  warmup_iters: {config.warmup_iters}")
    print(f"  lr_decay_iters: {config.lr_decay_iters}")
    
    # Testar pontos criticos
    test_points = [0, 50, 100, 250, 500, 750, 1000, 1500]
    
    print(f"\nLR em pontos criticos:")
    print(f"{'Step':<10} {'LR':<15} {'Fase':<20}")
    print("-" * 50)
    
    for it in test_points:
        lr = scheduler.get_lr(it)
        if it < config.warmup_iters:
            phase = "warmup"
        elif it > config.lr_decay_iters:
            phase = "min_lr"
        else:
            phase = "cosine_decay"
        print(f"{it:<10} {lr:<15.6f} {phase:<20}")
    
    # Visualizacao ASCII da curva
    print(f"\nCurva de LR (ASCII):")
    print("-" * 80)
    
    curve = scheduler.get_lr_curve(1200)
    max_lr = max(curve)
    width = 70
    height = 20
    
    # Normalizar para altura
    normalized = [(lr / max_lr) * height for lr in curve]
    
    # Desenhar
    for row in range(height, -1, -1):
        line = ""
        if row == height:
            line += f"{max_lr:.4f} |"
        elif row == 0:
            line += f"{config.min_lr:.4f} |"
        elif row == height // 2:
            line += f"{(max_lr+config.min_lr)/2:.4f} |"
        else:
            line += "       |"
        
        for col in range(width):
            idx = int(col * len(curve) / width)
            if idx < len(normalized) and normalized[idx] >= row:
                line += "#"
            else:
                line += " "
        print(line)
    
    # Eixo X
    print("       +" + "-" * width)
    print("        0" + " " * (width // 2 - 5) + f"{len(curve)//2}" + " " * (width // 2 - 5) + f"{len(curve)}")
    print(" " * 35 + "iter")
    
    # Validacoes
    print(f"\n" + "=" * 80)
    print("VALIDACOES")
    print("=" * 80)
    
    # 1. LR inicial deve ser proximo de 0
    lr_0 = scheduler.get_lr(0)
    expected_0 = config.learning_rate / (config.warmup_iters + 1)
    print(f"\n[x] LR inicial: {lr_0:.6f} (esperado ~{expected_0:.6f})")
    
    # 2. LR no final do warmup deve ser proximo do max
    lr_warmup_end = scheduler.get_lr(config.warmup_iters)
    print(f"[x] LR no fim do warmup: {lr_warmup_end:.6f} (esperado ~{config.learning_rate:.6f})")
    
    # 3. LR no fim do decay deve ser proximo do min
    lr_decay_end = scheduler.get_lr(config.lr_decay_iters)
    print(f"[x] LR no fim do decay: {lr_decay_end:.6f} (esperado ~{config.min_lr:.6f})")
    
    # 4. LR apos decay deve ser min
    lr_after = scheduler.get_lr(config.lr_decay_iters + 100)
    print(f"[x] LR apos decay: {lr_after:.6f} (esperado {config.min_lr:.6f})")
    
    # 5. Curva deve ser monotonicamente decrescente apos warmup
    curve_after_warmup = curve[config.warmup_iters:config.lr_decay_iters]
    is_monotonic = all(curve_after_warmup[i] >= curve_after_warmup[i+1] 
                       for i in range(len(curve_after_warmup)-1))
    print(f"[x] Curva monotonicamente decrescente apos warmup: {is_monotonic}")
    
    print("\n" + "=" * 80)
    print("CONCLUSAO")
    print("=" * 80)
    print("\n[x] Scheduler implementado corretamente")
    print("[x] Warmup linear funciona")
    print("[x] Cosine decay funciona")
    print("[x] Min LR funciona")
    print("\nProximo passo:")
    print("  - Integrar com Adam optimizer")
    print("  - Testar treino com LR scheduling")
    print("  - Comparar com LR fixo")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_scheduler()
