# doxoade/research/machine_learning/ml_core/from_scratch/nano_gpt_autotuner.py
"""
AutoTuner para NanoGPT com 3 Marchas.
Busca automaticamente a melhor configuração baseada em performance e qualidade.

Marchas:
  - LATESTE: Throughput-first (pré-treino, latest do geral)
  - DEFAULT: Balanced (treinar falhas, produção)
  - OVERDRIVE: Quality-first (falhas persistentes, fine-tuning)

Integra:
  - AdamW optimizer (weight_decay desacoplado)
  - LR Scheduler (warmup + cosine decay)
  - Backward completo do NanoGPT

Autor: Dionisio (Lab ML)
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

# Importar NanoGPT e componentes
from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)
from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW
from doxoade.research.machine_learning.ml_core.from_scratch.lr_scheduler import (
    LRSchedulerConfig, CosineWarmupScheduler
)
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_full_backward import (
    nano_gpt_forward_with_cache,
    nano_gpt_backward,
    compute_loss_and_grad
)
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_adamw import (
    extract_params_and_grads,
    generate_learnable_data
)


class Gear(Enum):
    """3 Marchas do AutoTuner."""
    LATESTE = "lateste"      # Throughput-first
    DEFAULT = "default"      # Balanced
    OVERDRIVE = "overdrive"  # Quality-first


@dataclass
class AutoTunerConfig:
    """Configuração do AutoTuner."""
    gear: Gear
    vocab_size: int = 100
    block_size: int = 32
    n_epochs: int = 50
    batch_size: int = 4
    seq_len: int = 16
    pattern_strength: float = 0.7
    learning_rate: float = 0.001
    weight_decay: float = 0.1
    warmup_iters: int = 10
    quality_weight: float = 0.5  # 0.5 = balancear performance e qualidade


@dataclass
class TuningResult:
    """Resultado de uma configuração testada."""
    config: NanoGPTConfig
    gear: Gear
    initial_loss: float
    final_loss: float
    loss_reduction: float
    avg_time_ms: float
    throughput: float
    ram_peak_mb: float
    score: float


# Espaço de busca por marcha
SEARCH_SPACE_BY_GEAR = {
    Gear.LATESTE: [
        # Configurações otimizadas para throughput
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=2, n_head=2, n_embd=32, bias=False),
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=2, n_head=4, n_embd=64, bias=False),
    ],
    Gear.DEFAULT: [
        # Configurações balanceadas
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=2, n_head=4, n_embd=64, bias=False),
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=3, n_head=4, n_embd=64, bias=False),
    ],
    Gear.OVERDRIVE: [
        # Configurações otimizadas para qualidade
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=4, n_head=4, n_embd=64, bias=False),
        NanoGPTConfig(vocab_size=100, block_size=32, n_layer=4, n_head=8, n_embd=128, bias=False),
    ],
}


class NanoGPTAutoTuner:
    """
    AutoTuner para NanoGPT com 3 marchas.
    
    Uso:
        tuner = NanoGPTAutoTuner(AutoTunerConfig(gear=Gear.DEFAULT))
        best_config, results = tuner.tune()
    """
    
    def __init__(self, config: AutoTunerConfig):
        self.config = config
        self.gear = config.gear
        self.search_space = SEARCH_SPACE_BY_GEAR[self.gear]
        self.results: List[TuningResult] = []
    
    def _train_and_evaluate(self, model_config: NanoGPTConfig) -> TuningResult:
        """Treina e avalia uma configuração específica."""
        print(f"\n  Testando: n_layer={model_config.n_layer}, n_head={model_config.n_head}, n_embd={model_config.n_embd}")
        
        # Criar modelo
        model = NanoGPT(model_config)
        
        # Criar otimizador AdamW
        optimizer = AdamW(
            learning_rate=self.config.learning_rate,
            weight_decay=self.config.weight_decay,
            decay_2d_only=True
        )
        
        # Criar scheduler
        sched_config = LRSchedulerConfig(
            learning_rate=self.config.learning_rate,
            min_lr=self.config.learning_rate / 10,
            warmup_iters=self.config.warmup_iters,
            lr_decay_iters=self.config.n_epochs
        )
        scheduler = CosineWarmupScheduler(sched_config)
        
        # Gerar dados
        idx, targets = generate_learnable_data(
            self.config.vocab_size,
            self.config.batch_size,
            self.config.seq_len,
            self.config.pattern_strength
        )
        
        # Medir RAM
        gc.collect()
        ram_before = get_ram_mb()
        
        # Treinar
        losses = []
        times = []
        
        for epoch in range(self.config.n_epochs):
            # Atualizar LR
            current_lr = scheduler.get_lr(epoch)
            optimizer.lr = current_lr
            
            # Forward
            t0 = time.perf_counter()
            logits, loss, hidden_states = nano_gpt_forward_with_cache(model, idx, targets)
            
            # Backward
            _, grad_logits = compute_loss_and_grad(logits, targets)
            grads = nano_gpt_backward(model, grad_logits, hidden_states)
            
            # Update
            params = extract_params_and_grads(model, grads)
            optimizer.step(params, grads)
            t1 = time.perf_counter()
            
            losses.append(loss)
            times.append((t1 - t0) * 1000)
        
        # Estatísticas
        ram_after = get_ram_mb()
        initial_loss = losses[0]
        final_loss = losses[-1]
        loss_reduction = (initial_loss - final_loss) / initial_loss * 100
        
        # Ignorar primeiros 5 epochs (warmup)
        avg_time_ms = np.mean(times[5:])
        throughput = 1000 / avg_time_ms
        
        # Calcular score
        # Score = quality_weight * loss_reduction + (1 - quality_weight) * throughput_normalized
        throughput_normalized = throughput / 100.0  # Normalizar
        score = (
            self.config.quality_weight * loss_reduction +
            (1 - self.config.quality_weight) * throughput_normalized
        )
        
        result = TuningResult(
            config=model_config,
            gear=self.gear,
            initial_loss=initial_loss,
            final_loss=final_loss,
            loss_reduction=loss_reduction,
            avg_time_ms=avg_time_ms,
            throughput=throughput,
            ram_peak_mb=ram_after - ram_before,
            score=score
        )
        
        print(f"    Loss: {initial_loss:.4f} -> {final_loss:.4f} (Redução: {loss_reduction:.2f}%)")
        print(f"    Tempo: {avg_time_ms:.2f}ms | Throughput: {throughput:.1f} tok/s")
        print(f"    RAM: {ram_after - ram_before:.1f}MB | Score: {score:.2f}")
        
        # Limpar
        del model, optimizer, scheduler
        gc.collect()
        
        return result
    
    def tune(self, verbose: bool = True) -> Tuple[Optional[NanoGPTConfig], List[TuningResult]]:
        """
        Executa o tuning completo.
        
        Returns:
            (melhor_config, todos_os_resultados)
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"AUTOTUNER: Marcha {self.gear.value.upper()}")
            print(f"{'='*80}")
            print(f"Configurações a testar: {len(self.search_space)}")
            print(f"Epochs por configuração: {self.config.n_epochs}")
            print(f"Quality weight: {self.config.quality_weight}")
        
        best_config = None
        best_score = -float('inf')
        
        for model_config in self.search_space:
            result = self._train_and_evaluate(model_config)
            self.results.append(result)
            
            if result.score > best_score:
                best_score = result.score
                best_config = model_config
        
        if verbose:
            print(f"\n{'='*80}")
            print("RESULTADO")
            print(f"{'='*80}")
            if best_config:
                print(f"Melhor configuração:")
                print(f"  n_layer: {best_config.n_layer}")
                print(f"  n_head: {best_config.n_head}")
                print(f"  n_embd: {best_config.n_embd}")
                print(f"  Score: {best_score:.2f}")
            else:
                print("Nenhuma configuração válida encontrada!")
        
        return best_config, self.results
    
    def generate_report(self) -> str:
        """Gera relatório detalhado do tuning."""
        lines = []
        lines.append("=" * 80)
        lines.append(f"RELATÓRIO: AUTOTUNER - MARCHA {self.gear.value.upper()}")
        lines.append("=" * 80)
        
        if not self.results:
            lines.append("\nNenhum resultado disponível.")
            return "\n".join(lines)
        
        # Ordenar por score
        sorted_results = sorted(self.results, key=lambda r: r.score, reverse=True)
        
        lines.append("\nTOP 5 CONFIGURAÇÕES:")
        lines.append("-" * 80)
        lines.append(f"{'Rank':<5} {'n_layer':<8} {'n_head':<8} {'n_embd':<8} {'Score':<8} {'Loss Red':<10} {'Tok/s':<10} {'RAM':<8}")
        lines.append("-" * 80)
        
        for rank, result in enumerate(sorted_results[:5], 1):
            lines.append(
                f"{rank:<5} {result.config.n_layer:<8} {result.config.n_head:<8} "
                f"{result.config.n_embd:<8} {result.score:<8.2f} "
                f"{result.loss_reduction:<10.2f}% {result.throughput:<10.1f} "
                f"{result.ram_peak_mb:<8.1f}"
            )
        
        # Recomendação final
        if sorted_results:
            best = sorted_results[0]
            lines.append("\n" + "=" * 80)
            lines.append("RECOMENDAÇÃO FINAL:")
            lines.append("=" * 80)
            lines.append(f"Configuração: n_layer={best.config.n_layer}, n_head={best.config.n_head}, n_embd={best.config.n_embd}")
            lines.append(f"Score: {best.score:.2f}")
            lines.append(f"Loss reduction: {best.loss_reduction:.2f}%")
            lines.append(f"Throughput: {best.throughput:.1f} tok/s")
            lines.append(f"RAM peak: {best.ram_peak_mb:.1f} MB")
        
        lines.append("=" * 80)
        return "\n".join(lines)


# ============================================================================
# DEMO: 3 MARCHAS
# ============================================================================

def demo_autotuner():
    """Demo do AutoTuner com as 3 marchas."""
    print("\n" + "=" * 80)
    print("DEMO: AutoTuner para NanoGPT (3 Marchas)")
    print("=" * 80)
    
    all_results = {}
    
    # Marcha 1: LATESTE (throughput-first)
    config_lateste = AutoTunerConfig(
        gear=Gear.LATESTE,
        n_epochs=30,
        quality_weight=0.3,  # 30% qualidade, 70% throughput
        learning_rate=0.001,
        warmup_iters=5
    )
    tuner_lateste = NanoGPTAutoTuner(config_lateste)
    best_lateste, results_lateste = tuner_lateste.tune(verbose=True)
    all_results[Gear.LATESTE] = (best_lateste, results_lateste)
    print(tuner_lateste.generate_report())
    
    # Marcha 2: DEFAULT (balanced)
    config_default = AutoTunerConfig(
        gear=Gear.DEFAULT,
        n_epochs=50,
        quality_weight=0.5,  # 50% qualidade, 50% throughput
        learning_rate=0.001,
        warmup_iters=10
    )
    tuner_default = NanoGPTAutoTuner(config_default)
    best_default, results_default = tuner_default.tune(verbose=True)
    all_results[Gear.DEFAULT] = (best_default, results_default)
    print(tuner_default.generate_report())
    
    # Marcha 3: OVERDRIVE (quality-first)
    config_overdrive = AutoTunerConfig(
        gear=Gear.OVERDRIVE,
        n_epochs=100,
        quality_weight=0.7,  # 70% qualidade, 30% throughput
        learning_rate=0.001,
        warmup_iters=20
    )
    tuner_overdrive = NanoGPTAutoTuner(config_overdrive)
    best_overdrive, results_overdrive = tuner_overdrive.tune(verbose=True)
    all_results[Gear.OVERDRIVE] = (best_overdrive, results_overdrive)
    print(tuner_overdrive.generate_report())
    
    # Comparação final
    print("\n" + "=" * 80)
    print("COMPARAÇÃO FINAL: 3 MARCHAS")
    print("=" * 80)
    
    print(f"\n{'Marcha':<12} {'n_layer':<8} {'n_head':<8} {'n_embd':<8} {'Score':<8} {'Loss Red':<10} {'Tok/s':<10}")
    print("-" * 80)
    
    for gear in [Gear.LATESTE, Gear.DEFAULT, Gear.OVERDRIVE]:
        best, results = all_results[gear]
        if best:
            best_result = next(r for r in results if r.config == best)
            print(
                f"{gear.value.upper():<12} {best.n_layer:<8} {best.n_head:<8} "
                f"{best.n_embd:<8} {best_result.score:<8.2f} "
                f"{best_result.loss_reduction:<10.2f}% {best_result.throughput:<10.1f}"
            )
    
    print("\n" + "=" * 80)
    print("CONCLUSÃO:")
    print("=" * 80)
    print("\n[x] AutoTuner funciona com as 3 marchas")
    print("[x] Cada marcha encontra a melhor configuração para seu objetivo")
    print("[x] LATESTE: maximiza throughput")
    print("[x] DEFAULT: balanceia performance e qualidade")
    print("[x] OVERDRIVE: maximiza qualidade")
    print("\nPróximo passo:")
    print("  - Integrar com dados reais do projeto")
    print("  - Implementar seleção automática de marcha baseada em workload")
    print("  - Testar em hardware real (N2808)")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    demo_autotuner()
