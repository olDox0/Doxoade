# doxoade/research/machine_learning/ml_core/from_scratch/config_autotuner_quality.py
"""
AutoTuner com Validação de Qualidade - 3 Marchas

Marchas:
  - LATESTE: Rápido (throughput-first, pré-treino)
  - DEFAULT: Equilíbrio (balanced, produção)
  - OVERDRIVE: Qualidade (quality-first, fine-tuning)

Filosofia ORN: Treino rápido, feedback claro, generalização.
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

from doxoade.research.machine_learning.ml_core.from_scratch.config_autotuner import (
    TransformerConfig, ProductionConstraints
)


class Gear(Enum):
    """3 Marchas do AutoTuner"""
    LATESTE = "lateste"      # Rápido (throughput-first)
    DEFAULT = "default"      # Equilíbrio (balanced)
    OVERDRIVE = "overdrive"  # Qualidade (quality-first)


@dataclass
class QualityResult:
    """Resultado de validação de qualidade."""
    config: TransformerConfig
    initial_loss: float
    final_loss: float
    loss_reduction: float
    train_accuracy: float
    val_accuracy: float
    learned: bool
    steps_trained: int
    time_to_train_s: float


class QualityAutoTuner:
    """
    AutoTuner com 3 Marchas.
    
    Uso:
        tuner = QualityAutoTuner(
            constraints=ProductionConstraints(max_latency_ms=20.0),
            gear=Gear.LATESTE  # ou DEFAULT ou OVERDRIVE
        )
        best_config = tuner.tune_with_quality(train_data, val_data)
    """
    
    # Configurações de busca por marcha
    SEARCH_SPACE_BY_GEAR = {
        Gear.LATESTE: {
            'd_model': [128, 256, 512],
            'd_ff_multiplier': [2, 4],
            'n_layers': [2, 4, 8],
            'n_heads': [4, 8],
            'batch_size': [16, 32, 64],
        },
        Gear.DEFAULT: {
            'd_model': [64, 128],
            'd_ff_multiplier': [2, 4],
            'n_layers': [2, 4],
            'n_heads': [2, 4],
            'batch_size': [4, 8],
        },
        Gear.OVERDRIVE: {
            'd_model': [32, 64],
            'd_ff_multiplier': [2],
            'n_layers': [2],
            'n_heads': [2, 4],
            'batch_size': [1, 2],
        },
    }
    
    # Pesos de qualidade por marcha
    QUALITY_WEIGHT_BY_GEAR = {
        Gear.LATESTE: 0.3,      # 30% qualidade, 70% velocidade
        Gear.DEFAULT: 0.5,      # 50% qualidade, 50% velocidade
        Gear.OVERDRIVE: 0.7,    # 70% qualidade, 30% velocidade
    }
    
    def __init__(
        self,
        constraints: ProductionConstraints,
        gear: Gear = Gear.DEFAULT,
        learning_rate: float = 0.01
    ):
        self.constraints = constraints
        self.gear = gear
        self.learning_rate = learning_rate
        self.quality_weight = self.QUALITY_WEIGHT_BY_GEAR[gear]
        self.search_space = self.SEARCH_SPACE_BY_GEAR[gear]
        self.results: List[Tuple[TransformerConfig, float, QualityResult]] = []
    
    def _generate_configs(self) -> List[TransformerConfig]:
        """Gera todas as configs válidas."""
        configs = []
        
        for d_model in self.search_space['d_model']:
            for d_ff_mult in self.search_space['d_ff_multiplier']:
                d_ff = d_model * d_ff_mult
                for n_layers in self.search_space['n_layers']:
                    for n_heads in self.search_space['n_heads']:
                        if d_model % n_heads != 0:
                            continue
                        
                        for batch_size in self.search_space['batch_size']:
                            config = TransformerConfig(
                                d_model=d_model,
                                d_ff=d_ff,
                                n_layers=n_layers,
                                n_heads=n_heads,
                                batch_size=batch_size
                            )
                            if config.validate():
                                configs.append(config)
        
        return configs
    
    def _softmax(self, x: np.ndarray) -> np.ndarray:
        """Softmax numericamente estável."""
        x_max = np.max(x, axis=-1, keepdims=True)
        exp_x = np.exp(x - x_max)
        return exp_x / np.sum(exp_x, axis=-1, keepdims=True)
    
    def _cross_entropy_loss(self, logits: np.ndarray, targets: np.ndarray) -> float:
        """Cross-entropy loss."""
        batch_size = logits.shape[0]
        probs = self._softmax(logits)
        log_probs = np.log(probs[np.arange(batch_size), targets] + 1e-10)
        loss = -np.mean(log_probs)
        return loss
    
    def _train_and_evaluate(
        self,
        config: TransformerConfig,
        train_data: Tuple[np.ndarray, np.ndarray],
        val_data: Tuple[np.ndarray, np.ndarray],
        max_steps: int = 50,
        eval_every: int = 10
    ) -> QualityResult:
        """Treina um modelo rapidamente com cross-entropy real."""
        from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import MicroTransformer
        
        X_train, y_train = train_data
        X_val, y_val = val_data
        
        model = MicroTransformer(
            config.d_model, config.d_ff, config.n_layers, config.n_heads
        )
        
        vocab_size = int(np.max(y_train)) + 1
        W_cls = np.random.randn(config.d_model, vocab_size).astype(np.float32) * 0.01
        
        initial_loss = None
        final_loss = None
        train_acc = 0.0
        val_acc = 0.0
        
        t0 = time.perf_counter()
        
        for step in range(max_steps):
            sample_idx = np.random.choice(len(X_train), min(config.batch_size * 4, len(X_train)))
            X_batch = X_train[sample_idx]
            y_batch = y_train[sample_idx]
            
            try:
                hidden = model.forward(X_batch)
                last_hidden = hidden[:, -1, :]
                logits = last_hidden @ W_cls
                loss = self._cross_entropy_loss(logits, y_batch)
                
                if initial_loss is None:
                    initial_loss = loss
                
                final_loss = loss
                
                probs = self._softmax(logits)
                grad_output = probs.copy()
                grad_output[np.arange(len(y_batch)), y_batch] -= 1
                grad_output /= len(y_batch)
                
                grad_W_cls = last_hidden.T @ grad_output
                W_cls -= self.learning_rate * grad_W_cls
                
                if (step + 1) % eval_every == 0:
                    train_logits = model.forward(X_train[:20])[:, -1, :] @ W_cls
                    train_preds = np.argmax(train_logits, axis=1)
                    train_acc = np.mean(train_preds == y_train[:20])
                    
                    val_logits = model.forward(X_val)[:, -1, :] @ W_cls
                    val_preds = np.argmax(val_logits, axis=1)
                    val_acc = np.mean(val_preds == y_val)
                    
            except Exception as e:
                return QualityResult(
                    config=config,
                    initial_loss=float('inf'),
                    final_loss=float('inf'),
                    loss_reduction=0.0,
                    train_accuracy=0.0,
                    val_accuracy=0.0,
                    learned=False,
                    steps_trained=step,
                    time_to_train_s=time.perf_counter() - t0
                )
        
        time_to_train = time.perf_counter() - t0
        
        if initial_loss and final_loss:
            loss_reduction = (initial_loss - final_loss) / (initial_loss + 1e-6)
        else:
            loss_reduction = 0.0
        
        learned = loss_reduction > 0.05 or val_acc > 0.3
        
        return QualityResult(
            config=config,
            initial_loss=initial_loss if initial_loss else float('inf'),
            final_loss=final_loss if final_loss else float('inf'),
            loss_reduction=loss_reduction,
            train_accuracy=train_acc,
            val_accuracy=val_acc,
            learned=learned,
            steps_trained=step + 1,
            time_to_train_s=time_to_train
        )
    
    def _benchmark_performance(self, config: TransformerConfig) -> Tuple[float, float, float]:
        """Benchmark rápido de performance."""
        from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import MicroTransformer
        
        gc.collect()
        ram_before = get_ram_mb()
        
        try:
            model = MicroTransformer(
                config.d_model, config.d_ff, config.n_layers, config.n_heads
            )
            
            X = np.random.randn(config.batch_size, 1, config.d_model).astype(np.float32)
            kv_caches = [
                {'K': np.zeros((config.batch_size, 0, config.d_model), dtype=np.float32),
                 'V': np.zeros((config.batch_size, 0, config.d_model), dtype=np.float32)}
                for _ in range(config.n_layers)
            ]
            
            times = []
            for _ in range(50):
                t0 = time.perf_counter()
                
                x_current = X
                for layer_idx, block in enumerate(model.blocks):
                    attn_input = (x_current - np.mean(x_current, axis=-1, keepdims=True)) / \
                                 (np.std(x_current, axis=-1, keepdims=True) + 1e-5)
                    attn_out, new_cache = block.attention.forward(
                        attn_input, kv_cache=kv_caches[layer_idx]
                    )
                    kv_caches[layer_idx] = new_cache
                    x_current = x_current + attn_out
                    
                    ffn_input = (x_current - np.mean(x_current, axis=-1, keepdims=True)) / \
                                (np.std(x_current, axis=-1, keepdims=True) + 1e-5)
                    ffn_out = block.ffn.forward(ffn_input)
                    x_current = x_current + ffn_out
                
                t1 = time.perf_counter()
                times.append((t1 - t0) * 1000)
            
            ram_after = get_ram_mb()
            
            avg_time = np.mean(times[10:])
            throughput = 1000 / avg_time
            ram_peak = ram_after
            
            del model, kv_caches
            gc.collect()
            
            return avg_time, throughput, ram_peak
        
        except Exception:
            return float('inf'), 0.0, float('inf')
    
    def _score_config(
        self,
        perf_result: Tuple[float, float, float],
        quality_result: QualityResult
    ) -> float:
        """Score combinado baseado na marcha."""
        avg_time_ms, throughput, ram_peak_mb = perf_result
        
        if avg_time_ms > self.constraints.max_latency_ms:
            return -float('inf')
        if throughput < self.constraints.min_throughput:
            return -float('inf')
        if ram_peak_mb > self.constraints.max_ram_mb:
            return -float('inf')
        
        if not quality_result.learned:
            return -float('inf')
        
        # Performance score
        if self.gear == Gear.LATESTE:
            perf_score = throughput / 100.0
        elif self.gear == Gear.OVERDRIVE:
            perf_score = 1.0 / (avg_time_ms + 1e-6)
        else:  # DEFAULT
            perf_score = 0.5 * (1.0 / (avg_time_ms + 1e-6)) + 0.5 * (throughput / 100.0)
        
        # Qualidade score
        quality_score = 0.5 * quality_result.loss_reduction + 0.5 * quality_result.val_accuracy
        
        # Score combinado
        combined_score = (
            self.quality_weight * quality_score +
            (1 - self.quality_weight) * perf_score
        )
        
        return combined_score
    
    def tune_with_quality(
        self,
        train_data: Tuple[np.ndarray, np.ndarray],
        val_data: Tuple[np.ndarray, np.ndarray],
        verbose: bool = True
    ) -> Tuple[Optional[TransformerConfig], List]:
        """Executa tuning com validação de qualidade."""
        configs = self._generate_configs()
        
        if verbose:
            print(f"\n[QualityAutoTuner] Marcha: {self.gear.value.upper()}")
            print(f"[QualityAutoTuner] Espaço de busca: {len(configs)} configurações")
            print(f"[QualityAutoTuner] Peso qualidade: {self.quality_weight}")
            print(f"[QualityAutoTuner] Filosofia ORN: Treino rápido, muitos exemplos")
        
        best_config = None
        best_score = -float('inf')
        all_results = []
        
        for i, config in enumerate(configs):
            if verbose and (i + 1) % 5 == 0:
                print(f"\n[QualityAutoTuner] Progresso: {i+1}/{len(configs)}")
            
            perf_result = self._benchmark_performance(config)
            quality_result = self._train_and_evaluate(config, train_data, val_data)
            score = self._score_config(perf_result, quality_result)
            
            all_results.append((config, score, perf_result, quality_result))
            
            if score > best_score:
                best_score = score
                best_config = config
            
            if verbose and score > 0:
                avg_time, throughput, ram = perf_result
                print(f"  ✅ {config.to_dict()} | "
                      f"Score: {score:.4f} | "
                      f"Tempo: {avg_time:.2f}ms | "
                      f"Loss: {quality_result.final_loss:.3f} | "
                      f"Val Acc: {quality_result.val_accuracy:.1%}")
        
        if verbose:
            print(f"\n[QualityAutoTuner] Tuning completo.")
            if best_config:
                print(f"[QualityAutoTuner] Melhor config: {best_config.to_dict()}")
            else:
                print(f"[QualityAutoTuner] ❌ Nenhuma config válida!")
        
        return best_config, all_results
    
    def generate_report(self, all_results: List) -> str:
        """Gera relatório detalhado."""
        lines = []
        lines.append("=" * 70)
        lines.append(f"📊 RELATÓRIO DE AUTO-TUNING - MARCHA {self.gear.value.upper()}")
        lines.append("=" * 70)
        
        valid_results = [(c, s, p, q) for c, s, p, q in all_results if s > -float('inf')]
        
        if not valid_results:
            lines.append("\n❌ Nenhuma configuração válida encontrada!")
            return "\n".join(lines)
        
        valid_results.sort(key=lambda x: x[1], reverse=True)
        
        lines.append("\n🏆 TOP 5 CONFIGURAÇÕES:")
        lines.append("-" * 70)
        lines.append(f"{'Rank':<5} {'d_model':<8} {'n_layers':<9} {'n_heads':<8} "
                    f"{'Score':<8} {'Tempo(ms)':<10} {'Loss':<8} {'Val Acc':<8}")
        lines.append("-" * 70)
        
        for rank, (config, score, perf, quality) in enumerate(valid_results[:5], 1):
            avg_time, throughput, ram = perf
            lines.append(f"{rank:<5} {config.d_model:<8} {config.n_layers:<9} "
                        f"{config.n_heads:<8} {score:<8.4f} "
                        f"{avg_time:<10.2f} {quality.final_loss:<8.3f} "
                        f"{quality.val_accuracy:<8.1%}")
        
        if valid_results:
            best_config, best_score, best_perf, best_quality = valid_results[0]
            avg_time, throughput, ram = best_perf
            
            lines.append("\n" + "=" * 70)
            lines.append("✅ RECOMENDAÇÃO FINAL:")
            lines.append("=" * 70)
            lines.append(f"  Config: {best_config.to_dict()}")
            lines.append(f"  Score combinado: {best_score:.4f}")
            lines.append(f"  Latência: {avg_time:.2f}ms/token")
            lines.append(f"  Throughput: {throughput:.1f} tokens/s")
            lines.append(f"  RAM peak: {ram:.1f}MB")
            lines.append(f"  Loss final: {best_quality.final_loss:.3f}")
            lines.append(f"  Val Accuracy: {best_quality.val_accuracy:.1%}")
            lines.append(f"  Parâmetros: {best_config.estimate_params()/1_000_000:.3f}M")
        
        lines.append("=" * 70)
        return "\n".join(lines)


# ============================================================================
# DEMO: 3 MARCHAS
# ============================================================================

def demo_three_gears():
    """Demo das 3 marchas."""
    
    print("\n" + "=" * 70)
    print("🎯 DEMO: AutoTuner com 3 Marchas")
    print("=" * 70)
    
    # Dados sintéticos
    n_samples = 200
    seq_len = 4
    d_model = 32
    vocab_size = 5
    
    X_train = np.random.randn(n_samples, seq_len, d_model).astype(np.float32)
    y_train = np.random.randint(0, vocab_size, size=(n_samples,)).astype(np.int32)
    
    X_val = np.random.randn(n_samples // 5, seq_len, d_model).astype(np.float32)
    y_val = np.random.randint(0, vocab_size, size=(n_samples // 5,)).astype(np.int32)
    
    print(f"\n📊 Dados: Train={X_train.shape}, Val={X_val.shape}, Classes={vocab_size}")
    
    # MARCHA 1: LATESTE (Rápido)
    print("\n" + "=" * 70)
    print("🚀 MARCHA 1: LATESTE (Throughput-First)")
    print("=" * 70)
    
    tuner_lateste = QualityAutoTuner(
        constraints=ProductionConstraints(
            max_latency_ms=50.0,
            min_throughput=100.0,
            max_ram_mb=200.0,
        ),
        gear=Gear.LATESTE,
        learning_rate=0.01
    )
    
    best_lateste, results_lateste = tuner_lateste.tune_with_quality(
        train_data=(X_train, y_train),
        val_data=(X_val, y_val),
        verbose=False
    )
    
    print(tuner_lateste.generate_report(results_lateste))
    
    # MARCHA 2: DEFAULT (Equilíbrio)
    print("\n" + "=" * 70)
    print("⚖️  MARCHA 2: DEFAULT (Balanced)")
    print("=" * 70)
    
    tuner_default = QualityAutoTuner(
        constraints=ProductionConstraints(
            max_latency_ms=20.0,
            min_throughput=50.0,
            max_ram_mb=100.0,
        ),
        gear=Gear.DEFAULT,
        learning_rate=0.01
    )
    
    best_default, results_default = tuner_default.tune_with_quality(
        train_data=(X_train, y_train),
        val_data=(X_val, y_val),
        verbose=False
    )
    
    print(tuner_default.generate_report(results_default))
    
    # MARCHA 3: OVERDRIVE (Qualidade)
    print("\n" + "=" * 70)
    print("🎯 MARCHA 3: OVERDRIVE (Quality-First)")
    print("=" * 70)
    
    tuner_overdrive = QualityAutoTuner(
        constraints=ProductionConstraints(
            max_latency_ms=10.0,
            min_throughput=20.0,
            max_ram_mb=50.0,
        ),
        gear=Gear.OVERDRIVE,
        learning_rate=0.01
    )
    
    best_overdrive, results_overdrive = tuner_overdrive.tune_with_quality(
        train_data=(X_train, y_train),
        val_data=(X_val, y_val),
        verbose=False
    )
    
    print(tuner_overdrive.generate_report(results_overdrive))
    
    # Comparação final
    print("\n" + "=" * 70)
    print("📊 COMPARAÇÃO DAS 3 MARCHAS")
    print("=" * 70)
    
    print(f"\n{'Marcha':<12} {'d_model':<8} {'n_layers':<9} {'n_heads':<8} "
          f"{'batch':<6} {'Tempo(ms)':<10} {'Throughput':<12} {'Val Acc':<8}")
    print("-" * 70)
    
    for gear_name, best, tuner in [
        ("LATESTE", best_lateste, tuner_lateste),
        ("DEFAULT", best_default, tuner_default),
        ("OVERDRIVE", best_overdrive, tuner_overdrive)
    ]:
        if best:
            perf = next((p for c, s, p, q in tuner.results if c == best), None)
            quality = next((q for c, s, p, q in tuner.results if c == best), None)
            if perf and quality:
                avg_time, throughput, ram = perf
                print(f"{gear_name:<12} {best.d_model:<8} {best.n_layers:<9} "
                      f"{best.n_heads:<8} {best.batch_size:<6} {avg_time:<10.2f} "
                      f"{throughput:<12.1f} {quality.val_accuracy:<8.1%}")


if __name__ == "__main__":
    demo_three_gears()
