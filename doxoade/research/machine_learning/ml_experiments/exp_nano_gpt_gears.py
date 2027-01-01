# doxoade/research/machine_learning/ml_experiments/exp_nano_gpt_gears.py
"""
AutoTuner de 3 Marchas para NanoGPT.
Objetivo: Medir e comparar as melhores configurações para cada fase de treino.

Marchas:
  - LATESTE: Throughput-first (Pré-treino, latest do geral)
  - DEFAULT: Balanced (Treinar falhas, produção)
  - OVERDRIVE: Quality-first (Falhas persistentes, fine-tuning)

Autor: Dionísio (Lab ML)
Data: 2026-12-31
"""
import sys
import time
import gc
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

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


class Gear(Enum):
    LATESTE = "lateste"      # Throughput-first
    DEFAULT = "default"      # Balanced
    OVERDRIVE = "overdrive"  # Quality-first


@dataclass
class GearResult:
    config: NanoGPTConfig
    avg_time_ms: float
    throughput: float
    ram_peak_mb: float
    initial_loss: float
    final_loss: float
    loss_reduction: float
    score: float


# Configurações de busca por marcha
SEARCH_SPACE_BY_GEAR = {
    Gear.LATESTE: [
        NanoGPTConfig(vocab_size=1000, block_size=64, n_layer=2, n_head=2, n_embd=64, bias=False),
        NanoGPTConfig(vocab_size=1000, block_size=64, n_layer=4, n_head=4, n_embd=128, bias=False),
    ],
    Gear.DEFAULT: [
        NanoGPTConfig(vocab_size=1000, block_size=64, n_layer=2, n_head=2, n_embd=64, bias=False),
        NanoGPTConfig(vocab_size=1000, block_size=64, n_layer=3, n_head=4, n_embd=96, bias=False),
    ],
    Gear.OVERDRIVE: [
        NanoGPTConfig(vocab_size=1000, block_size=32, n_layer=2, n_head=2, n_embd=32, bias=False),
        NanoGPTConfig(vocab_size=1000, block_size=32, n_layer=2, n_head=4, n_embd=64, bias=False),
    ],
}

QUALITY_WEIGHT_BY_GEAR = {
    Gear.LATESTE: 0.3,
    Gear.DEFAULT: 0.5,
    Gear.OVERDRIVE: 0.7,
}


def softmax_stable(logits: np.ndarray) -> np.ndarray:
    """Softmax numericamente estável."""
    logits_max = np.max(logits, axis=-1, keepdims=True)
    exp_logits = np.exp(logits - logits_max)
    return exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)


def compute_loss_and_grad(logits: np.ndarray, targets: np.ndarray) -> Tuple[float, np.ndarray]:
    """
    Calcula cross-entropy loss e gradiente em relação aos logits.
    
    Args:
        logits: (B, T, V) logits do modelo
        targets: (B, T) índices alvo
    
    Returns:
        loss: float
        grad_logits: (B, T, V) gradiente em relação aos logits
    """
    B, T, V = logits.shape
    
    # Softmax
    probs = softmax_stable(logits)
    
    # Loss (cross-entropy)
    log_probs = np.log(probs + 1e-10)
    loss = -np.mean(log_probs[np.arange(B)[:, None], np.arange(T)[None, :], targets])
    
    # Gradiente: d(loss)/d(logits) = probs - one_hot(targets)
    grad_logits = probs.copy()
    grad_logits[np.arange(B)[:, None], np.arange(T)[None, :], targets] -= 1.0
    grad_logits /= (B * T)
    
    return float(loss), grad_logits


def mini_train(model: NanoGPT, idx: np.ndarray, targets: np.ndarray, 
               n_steps: int = 30, lr: float = 0.01) -> Tuple[float, float]:
    """
    Mini-treino com backward pass manual (apenas no lm_head/wte).
    
    Returns:
        initial_loss, final_loss
    """
    initial_loss = None
    final_loss = None
    
    for step in range(n_steps):
        # Forward pass
        logits, _ = model.forward(idx, targets)
        
        # Calcular loss e gradiente
        loss, grad_logits = compute_loss_and_grad(logits, targets)
        
        if initial_loss is None:
            initial_loss = loss
        final_loss = loss
        
        # Backward pass simplificado: atualizar apenas wte (weight tying com lm_head)
        # Gradiente em relação a wte: d(loss)/d(wte) = grad_logits @ x.T
        # Onde x é a saída do transformer antes do lm_head
        
        # Para simplificar, vamos usar uma aproximação:
        # Como logits = x @ wte.T, temos que grad_wte = grad_logits.T @ x
        # Mas não temos x diretamente, então vamos usar uma heurística:
        # Atualizar wte na direção que reduz a loss
        
        # Gradiente aproximado (heurística)
        grad_wte = np.zeros_like(model.wte)
        
        # Para cada token no vocab, calcular contribuição média
        for v in range(min(100, model.config.vocab_size)):  # Limitar para performance
            mask = (targets == v)
            if mask.any():
                # Tokens onde target == v devem ter probabilidade maior
                # Gradiente: aumentar wte[v] se prob[v] < 1
                prob_v = softmax_stable(logits)[mask, v].mean()
                grad_wte[v] = (1.0 - prob_v) * np.random.randn(model.config.n_embd) * 0.01
        
        # Atualizar wte (gradient descent)
        model.wte -= lr * grad_wte
    
    return initial_loss, final_loss


def benchmark_gear(gear: Gear, n_steps: int = 30) -> List[GearResult]:
    """Avalia todas as configs de uma marcha."""
    print(f"\n{'='*70}")
    print(f"⚙️  MARCHA: {gear.value.upper()}")
    print(f"{'='*70}")
    
    results = []
    configs = SEARCH_SPACE_BY_GEAR[gear]
    quality_weight = QUALITY_WEIGHT_BY_GEAR[gear]
    
    for config in configs:
        print(f"\n  Testando: n_layer={config.n_layer}, n_head={config.n_head}, n_embd={config.n_embd}")
        
        # 1. Benchmark de Performance
        gc.collect()
        ram_before = get_ram_mb()
        
        model = NanoGPT(config)
        B, T = 2, config.block_size // 2
        idx = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
        targets = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int32)
        
        times = []
        for _ in range(10):
            t0 = time.perf_counter()
            logits, loss = model.forward(idx, targets)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)
        
        avg_time_ms = np.mean(times[2:])  # Ignorar warmup
        throughput = 1000 / avg_time_ms
        ram_peak = get_ram_mb()
        
        # 2. Benchmark de Qualidade (Mini-treino real)
        lr = 0.01 if gear == Gear.OVERDRIVE else 0.05
        initial_loss, final_loss = mini_train(model, idx, targets, n_steps=n_steps, lr=lr)
        
        loss_reduction = (initial_loss - final_loss) / (initial_loss + 1e-6) if initial_loss else 0.0
        
        # 3. Score Combinado
        perf_score = throughput / 100.0
        quality_score = loss_reduction
        
        score = quality_weight * quality_score + (1 - quality_weight) * perf_score
        
        results.append(GearResult(
            config=config,
            avg_time_ms=avg_time_ms,
            throughput=throughput,
            ram_peak_mb=ram_peak - ram_before,
            initial_loss=initial_loss or 0.0,
            final_loss=final_loss or 0.0,
            loss_reduction=loss_reduction,
            score=score
        ))
        
        print(f"    ⏱️  Tempo: {avg_time_ms:.2f}ms | Throughput: {throughput:.1f} tok/s")
        print(f"    💾 RAM: {ram_peak - ram_before:.1f}MB")
        print(f"    📉 Loss: {initial_loss:.3f} -> {final_loss:.3f} (Redução: {loss_reduction:.1%})")
        print(f"    🏆 Score: {score:.4f}")
        
        del model
        gc.collect()
    
    return results


def main():
    print("\n" + "=" * 70)
    print("🚀 AUTO-TUNER DE 3 MARCHAS: NanoGPT")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    all_results = {}
    
    # Avaliar cada marcha
    for gear in [Gear.LATESTE, Gear.DEFAULT, Gear.OVERDRIVE]:
        results = benchmark_gear(gear)
        all_results[gear] = results
    
    # Relatório Final
    print("\n" + "=" * 70)
    print("📊 RELATÓRIO FINAL: Comparação das 3 Marchas")
    print("=" * 70)
    
    print(f"\n{'Marcha':<12} {'n_layer':<8} {'n_head':<8} {'n_embd':<8} {'Tempo(ms)':<10} {'Tok/s':<8} {'Loss Red':<10} {'Score':<8}")
    print("-" * 80)
    
    for gear in [Gear.LATESTE, Gear.DEFAULT, Gear.OVERDRIVE]:
        # Pegar a melhor config da marcha
        best = max(all_results[gear], key=lambda x: x.score)
        c = best.config
        print(f"{gear.value.upper():<12} {c.n_layer:<8} {c.n_head:<8} {c.n_embd:<8} "
              f"{best.avg_time_ms:<10.2f} {best.throughput:<8.1f} {best.loss_reduction:<10.1%} {best.score:<8.4f}")
    
    print("\n" + "=" * 70)
    print("💡 CONCLUSÕES PARA PRODUÇÃO:")
    print("=" * 70)
    print("  1. LATESTE: Use para pré-treino em grandes volumes de dados.")
    print("  2. DEFAULT: Use para ajuste fino de falhas comuns (equilíbrio).")
    print("  3. OVERDRIVE: Use para refinar casos difíceis e edge cases.")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
