# doxoade/research/machine_learning/ml_experiments/train_shakespeare_autotuner.py
"""
Treino do NanoGPT no dataset Shakespeare com AutoTuner de 3 Marchas.

Objetivo:
  - Validar o pipeline completo com dados reais
  - Comparar as 3 marchas (LATESTE, DEFAULT, OVERDRIVE) em dados reais
  - Gerar amostras de texto Shakespeare para validar aprendizado
  - Usar validation loss como criterio principal (evitar overfitting)

Autor: Dionisio (Lab ML)
Data: 2027-01-01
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

# Importar componentes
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
    extract_params_and_grads
)
from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
    NanoGPTDataLoader, prepare_shakespeare_data
)


class Gear(Enum):
    """3 Marchas do AutoTuner."""
    LATESTE = "lateste"      # Throughput-first
    DEFAULT = "default"      # Balanced
    OVERDRIVE = "overdrive"  # Quality-first


@dataclass
class GearConfig:
    """Configuracao de uma marcha."""
    gear: Gear
    search_space: List[NanoGPTConfig]
    n_epochs: int
    batch_size: int
    learning_rate: float
    warmup_iters: int
    quality_weight: float  # 0-1: 0=throughput, 1=qualidade
    eval_interval: int = 10  # Avaliar a cada N epochs
    n_samples_generate: int = 3  # Numero de amostras para gerar


# Espaco de busca por marcha (ajustado para Shakespeare: vocab=57)
SEARCH_SPACE_BY_GEAR = {
    Gear.LATESTE: [
        NanoGPTConfig(vocab_size=57, block_size=64, n_layer=2, n_head=2, n_embd=32, bias=False),
        NanoGPTConfig(vocab_size=57, block_size=64, n_layer=2, n_head=4, n_embd=64, bias=False),
    ],
    Gear.DEFAULT: [
        NanoGPTConfig(vocab_size=57, block_size=64, n_layer=2, n_head=4, n_embd=64, bias=False),
        NanoGPTConfig(vocab_size=57, block_size=64, n_layer=3, n_head=4, n_embd=64, bias=False),
    ],
    Gear.OVERDRIVE: [
        NanoGPTConfig(vocab_size=57, block_size=64, n_layer=4, n_head=4, n_embd=64, bias=False),
        NanoGPTConfig(vocab_size=57, block_size=64, n_layer=4, n_head=8, n_embd=128, bias=False),
    ],
}


@dataclass
class TrainingResult:
    """Resultado de treino de uma configuracao."""
    config: NanoGPTConfig
    gear: Gear
    model: NanoGPT  # Modelo treinado
    train_losses: List[float]
    val_losses: List[float]
    best_val_loss: float
    best_val_epoch: int
    final_train_loss: float
    final_val_loss: float
    avg_time_ms: float
    ram_peak_mb: float
    score: float


def generate_text(model: NanoGPT, data_loader: NanoGPTDataLoader, 
                  prompt: str = "\n", max_new_tokens: int = 200,
                  temperature: float = 0.8, top_k: int = 40) -> str:
    """Gera texto a partir de um prompt."""
    # Codificar prompt
    prompt_tokens = data_loader.encode(prompt)
    idx = np.array(prompt_tokens, dtype=np.int32).reshape(1, -1)
    
    # Gerar tokens
    for _ in range(max_new_tokens):
        # Crop se necessario
        if idx.shape[1] > model.config.block_size:
            idx = idx[:, -model.config.block_size:]
        
        # Forward (CORRECAO: unpack de 3 valores)
        logits, _, _ = nano_gpt_forward_with_cache(model, idx, targets=None)
        
        # Pegar ultimo logit e aplicar temperatura
        logits = logits[0, -1, :] / temperature
        
        # Top-k filtering
        if top_k is not None:
            v = np.sort(logits)[-top_k:]
            threshold = v[0]
            logits = np.where(logits < threshold, -np.inf, logits)
        
        # Softmax
        logits_max = np.max(logits)
        exp_logits = np.exp(logits - logits_max)
        probs = exp_logits / np.sum(exp_logits)
        
        # Sample
        cum_probs = np.cumsum(probs)
        r = np.random.rand()
        next_token = np.searchsorted(cum_probs, r)
        
        # Concatenar
        idx = np.concatenate([idx, np.array([[next_token]], dtype=np.int32)], axis=1)
    
    # Decodificar
    return data_loader.decode(idx[0])


def evaluate_loss(model: NanoGPT, data_loader: NanoGPTDataLoader,
                  split: str, n_batches: int = 10, batch_size: int = 4) -> float:
    """Avalia loss em um split (train ou val)."""
    losses = []
    for _ in range(n_batches):
        x, y = data_loader.get_batch(split, batch_size)
        _, loss, _ = nano_gpt_forward_with_cache(model, x, y)
        losses.append(loss)
    return float(np.mean(losses))


def train_config(config: NanoGPTConfig, gear_config: GearConfig,
                 data_loader: NanoGPTDataLoader) -> TrainingResult:
    """Treina uma configuracao especifica."""
    print(f"\n  Treinando: n_layer={config.n_layer}, n_head={config.n_head}, n_embd={config.n_embd}")
    print(f"    Parametros: {NanoGPT(config).get_num_params() / 1e6:.3f}M")
    
    # Criar modelo
    model = NanoGPT(config)
    
    # Otimizador AdamW
    optimizer = AdamW(
        learning_rate=gear_config.learning_rate,
        weight_decay=0.1,
        decay_2d_only=True
    )
    
    # LR Scheduler
    sched_config = LRSchedulerConfig(
        learning_rate=gear_config.learning_rate,
        min_lr=gear_config.learning_rate / 10,
        warmup_iters=gear_config.warmup_iters,
        lr_decay_iters=gear_config.n_epochs
    )
    scheduler = CosineWarmupScheduler(sched_config)
    
    # Treino
    train_losses = []
    val_losses = []
    times = []
    best_val_loss = float('inf')
    best_val_epoch = 0
    
    gc.collect()
    ram_before = get_ram_mb()
    
    for epoch in range(gear_config.n_epochs):
        # Atualizar LR
        current_lr = scheduler.get_lr(epoch)
        optimizer.lr = current_lr
        
        # Sample batch
        x, y = data_loader.get_batch('train', gear_config.batch_size)
        
        # Forward
        t0 = time.perf_counter()
        logits, loss, hidden_states = nano_gpt_forward_with_cache(model, x, y)
        
        # Backward
        _, grad_logits = compute_loss_and_grad(logits, y)
        grads = nano_gpt_backward(model, grad_logits, hidden_states)
        
        # Update
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        t1 = time.perf_counter()
        
        train_losses.append(loss)
        times.append((t1 - t0) * 1000)
        
        # Avaliar em train/val periodicamente
        if (epoch + 1) % gear_config.eval_interval == 0 or epoch == gear_config.n_epochs - 1:
            train_loss_eval = evaluate_loss(model, data_loader, 'train', n_batches=5, 
                                           batch_size=gear_config.batch_size)
            val_loss_eval = evaluate_loss(model, data_loader, 'val', n_batches=5,
                                         batch_size=gear_config.batch_size)
            val_losses.append(val_loss_eval)
            
            if val_loss_eval < best_val_loss:
                best_val_loss = val_loss_eval
                best_val_epoch = epoch
            
            print(f"    Epoch {epoch+1:3d} | LR: {current_lr:.6f} | "
                  f"Train: {train_loss_eval:.4f} | Val: {val_loss_eval:.4f} | "
                  f"Time: {times[-1]:.1f}ms")
    
    # Estatisticas finais
    final_train = evaluate_loss(model, data_loader, 'train', n_batches=10,
                               batch_size=gear_config.batch_size)
    final_val = evaluate_loss(model, data_loader, 'val', n_batches=10,
                             batch_size=gear_config.batch_size)
    
    ram_after = get_ram_mb()
    avg_time = np.mean(times[gear_config.warmup_iters:])
    
    # Calcular score (usando val loss, nao train)
    # Score = quality_weight * (1/val_loss) + (1-quality_weight) * throughput
    throughput = 1000 / avg_time
    val_score = 1.0 / (final_val + 1e-6)
    throughput_score = throughput / 100.0
    
    score = (
        gear_config.quality_weight * val_score +
        (1 - gear_config.quality_weight) * throughput_score
    )
    
    result = TrainingResult(
        config=config,
        gear=gear_config.gear,
        model=model,
        train_losses=train_losses,
        val_losses=val_losses,
        best_val_loss=best_val_loss,
        best_val_epoch=best_val_epoch,
        final_train_loss=final_train,
        final_val_loss=final_val,
        avg_time_ms=avg_time,
        ram_peak_mb=ram_after - ram_before,
        score=score
    )
    
    print(f"    Resultado final: Train={final_train:.4f}, Val={final_val:.4f}, "
          f"Best Val={best_val_loss:.4f} (epoch {best_val_epoch+1})")
    print(f"    Score: {score:.4f} | Throughput: {throughput:.1f} tok/s | RAM: {ram_after - ram_before:.1f}MB")
    
    return result


def run_gear(gear_config: GearConfig, data_loader: NanoGPTDataLoader) -> Tuple[Optional[TrainingResult], List[TrainingResult]]:
    """Executa o AutoTuner para uma marcha."""
    print(f"\n{'='*80}")
    print(f"AUTOTUNER: Marcha {gear_config.gear.value.upper()}")
    print(f"{'='*80}")
    print(f"Configuracoes: {len(gear_config.search_space)}")
    print(f"Epochs: {gear_config.n_epochs}")
    print(f"Batch size: {gear_config.batch_size}")
    print(f"Learning rate: {gear_config.learning_rate}")
    print(f"Quality weight: {gear_config.quality_weight}")
    
    results = []
    for config in gear_config.search_space:
        result = train_config(config, gear_config, data_loader)
        results.append(result)
    
    # Encontrar melhor
    best = max(results, key=lambda r: r.score)
    
    print(f"\n{'='*80}")
    print(f"RESULTADO - MARCHA {gear_config.gear.value.upper()}")
    print(f"{'='*80}")
    print(f"Melhor config: n_layer={best.config.n_layer}, n_head={best.config.n_head}, n_embd={best.config.n_embd}")
    print(f"Best val loss: {best.best_val_loss:.4f} (epoch {best.best_val_epoch+1})")
    print(f"Final val loss: {best.final_val_loss:.4f}")
    print(f"Score: {best.score:.4f}")
    
    return best, results


def main():
    """Executa o AutoTuner completo no Shakespeare."""
    print("\n" + "=" * 80)
    print("TREINO SHAKESPEARE COM AUTOTUNER (3 MARCHAS)")
    print("=" * 80)
    print(f"RAM inicial: {get_ram_mb():.1f}MB")
    
    # Preparar dados (se necessario)
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        print("\nPreparando dataset Shakespeare...")
        prepare_shakespeare_data(data_dir)
    
    # Carregar data loader
    block_size = 64
    data_loader = NanoGPTDataLoader(data_dir, block_size=block_size)
    
    # Definir configuracoes das 3 marchas
    gear_configs = [
        GearConfig(
            gear=Gear.LATESTE,
            search_space=SEARCH_SPACE_BY_GEAR[Gear.LATESTE],
            n_epochs=50,
            batch_size=4,
            learning_rate=0.001,
            warmup_iters=5,
            quality_weight=0.3,  # 30% qualidade, 70% throughput
            eval_interval=10,
        ),
        GearConfig(
            gear=Gear.DEFAULT,
            search_space=SEARCH_SPACE_BY_GEAR[Gear.DEFAULT],
            n_epochs=100,
            batch_size=4,
            learning_rate=0.001,
            warmup_iters=10,
            quality_weight=0.5,  # 50/50
            eval_interval=10,
        ),
        GearConfig(
            gear=Gear.OVERDRIVE,
            search_space=SEARCH_SPACE_BY_GEAR[Gear.OVERDRIVE],
            n_epochs=200,
            batch_size=4,
            learning_rate=0.001,
            warmup_iters=20,
            quality_weight=0.7,  # 70% qualidade, 30% throughput
            eval_interval=20,
        ),
    ]
    
    # Executar cada marcha
    all_bests = {}
    all_results = {}
    
    for gear_config in gear_configs:
        best, results = run_gear(gear_config, data_loader)
        all_bests[gear_config.gear] = best
        all_results[gear_config.gear] = results
    
    # ==========================================
    # COMPARACAO FINAL
    # ==========================================
    print("\n" + "=" * 80)
    print("COMPARACAO FINAL: 3 MARCHAS")
    print("=" * 80)
    
    print(f"\n{'Marcha':<12} {'n_layer':<8} {'n_head':<8} {'n_embd':<8} "
          f"{'Best Val':<10} {'Final Val':<10} {'Score':<8} {'Time/ep':<10}")
    print("-" * 90)
    
    for gear in [Gear.LATESTE, Gear.DEFAULT, Gear.OVERDRIVE]:
        best = all_bests[gear]
        print(f"{gear.value.upper():<12} {best.config.n_layer:<8} {best.config.n_head:<8} "
              f"{best.config.n_embd:<8} {best.best_val_loss:<10.4f} {best.final_val_loss:<10.4f} "
              f"{best.score:<8.4f} {best.avg_time_ms:<10.1f}ms")
    
    # ==========================================
    # GERACAO DE TEXTO
    # ==========================================
    print("\n" + "=" * 80)
    print("GERACAO DE TEXTO SHAKESPEARE")
    print("=" * 80)
    
    prompts = ["\n", "First Citizen:", "KING RICHARD III:"]
    
    for gear in [Gear.LATESTE, Gear.DEFAULT, Gear.OVERDRIVE]:
        best = all_bests[gear]
        print(f"\n{'='*80}")
        print(f"MARCHA {gear.value.upper()}")
        print(f"{'='*80}")
        
        for prompt in prompts:
            print(f"\n[Prompt: {repr(prompt)}]")
            print("-" * 80)
            
            # Gerar 2 amostras com seeds diferentes
            for sample_idx in range(2):
                np.random.seed(42 + sample_idx)
                text = generate_text(
                    best.model, data_loader, 
                    prompt=prompt, 
                    max_new_tokens=150,
                    temperature=0.8,
                    top_k=40
                )
                print(f"\n[Amostra {sample_idx + 1}]")
                print(text)
    
    # ==========================================
    # CONCLUSAO
    # ==========================================
    print("\n" + "=" * 80)
    print("CONCLUSAO")
    print("=" * 80)
    
    # Encontrar marcha com melhor val loss
    best_gear = min(all_bests.items(), key=lambda x: x[1].best_val_loss)
    print(f"\nMelhor marcha (por val loss): {best_gear[0].value.upper()}")
    print(f"  Best val loss: {best_gear[1].best_val_loss:.4f}")
    print(f"  Config: n_layer={best_gear[1].config.n_layer}, "
          f"n_head={best_gear[1].config.n_head}, n_embd={best_gear[1].config.n_embd}")
    
    # RAM
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    print("\n" + "=" * 80)
    print("[x] Treino com dados reais concluido!")
    print("[x] As 3 marchas foram validadas em Shakespeare")
    print("[x] Amostras de texto geradas para validacao visual")
    print("\nProximos passos:")
    print("  - Implementar selecao automatica de marcha baseada em workload")
    print("  - Testar com datasets maiores")
    print("  - Migrar para tokenizacao BPE (subword-level)")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
