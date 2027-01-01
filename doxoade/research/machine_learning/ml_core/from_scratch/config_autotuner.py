# doxoade/research/machine_learning/ml_core/from_scratch/config_autotuner.py
"""
AutoTuner: Descoberta Automática de Configuração Ótima para Produção.

Objetivo: Encontrar a melhor configuração do Micro-Transformer baseado em:
  - Objetivos de produção (latência alvo, throughput mínimo, RAM máxima)
  - Workload específico (tamanho de sequência, batch size esperado)
  - Hardware disponível (CPU cores, RAM disponível)

Abordagem:
  1. Grid search inteligente com early stopping
  2. Perfis de uso (latency-focused, throughput-focused, balanced)
  3. Validação estatística (múltiplas execuções, descarte de outliers)
  4. Recomendação final com trade-offs explícitos

Autor: Dionísio (Lab ML)
Data: 2026-12-31
Status: v1.0 - Implementação inicial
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
    def get_cpu_count():
        return psutil.cpu_count()
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    def get_ram_mb():
        return 0.0
    def get_cpu_count():
        return 1


class OptimizationProfile(Enum):
    """Perfis de otimização para diferentes casos de uso."""
    LATENCY = "latency"        # Minimizar latência por token (chat interativo)
    THROUGHPUT = "throughput"  # Maximizar throughput (batch processing)
    BALANCED = "balanced"      # Equilibrar latência e throughput
    MEMORY = "memory"          # Minimizar uso de RAM (edge devices)


@dataclass
class ProductionConstraints:
    """Restrições de produção que a config deve respeitar."""
    max_latency_ms: float = 50.0      # Latência máxima aceitável por token
    min_throughput: float = 50.0      # Throughput mínimo (tokens/s)
    max_ram_mb: float = 200.0         # RAM máxima (MB)
    max_cpu_percent: float = 80.0     # CPU máxima (%)
    target_seq_len: int = 256         # Tamanho de sequência esperado
    target_batch_size: int = 2        # Batch size esperado


@dataclass
class TransformerConfig:
    """Configuração do Micro-Transformer."""
    d_model: int
    d_ff: int
    n_layers: int
    n_heads: int
    batch_size: int
    
    def validate(self) -> bool:
        """Valida se a config é matematicamente válida."""
        if self.d_model % self.n_heads != 0:
            return False
        if self.d_ff < self.d_model:
            return False
        return True
    
    def estimate_params(self) -> int:
        """Estima número de parâmetros."""
        params_per_layer = (
            4 * self.d_model * self.d_model +  # Attention (Q,K,V,O)
            2 * self.d_model * self.d_ff +     # FFN (W1, W2)
            self.d_ff + self.d_model           # Biases
        )
        return params_per_layer * self.n_layers
    
    def to_dict(self) -> Dict:
        return {
            'd_model': self.d_model,
            'd_ff': self.d_ff,
            'n_layers': self.n_layers,
            'n_heads': self.n_heads,
            'batch_size': self.batch_size,
            'params_m': self.estimate_params() / 1_000_000,
        }


@dataclass
class BenchmarkResult:
    """Resultado de benchmark de uma config."""
    config: TransformerConfig
    avg_time_ms: float
    std_time_ms: float
    p50_ms: float
    p95_ms: float
    p99_ms: float
    throughput: float
    ram_delta_mb: float
    ram_peak_mb: float
    cpu_avg_percent: float
    cpu_peak_percent: float
    valid: bool
    error: Optional[str] = None


class ConfigAutoTuner:
    """
    AutoTuner para descoberta automática de configuração ótima.
    
    Uso:
        tuner = ConfigAutoTuner(
            constraints=ProductionConstraints(max_latency_ms=30.0),
            profile=OptimizationProfile.LATENCY
        )
        best_config = tuner.tune()
    """
    
    def __init__(
        self,
        constraints: ProductionConstraints,
        profile: OptimizationProfile = OptimizationProfile.BALANCED,
        search_space: Optional[Dict] = None
    ):
        self.constraints = constraints
        self.profile = profile
        self.results: List[BenchmarkResult] = []
        
        # Espaço de busca padrão (baseado em limites detectados)
        self.search_space = search_space or {
            'd_model': [32, 64, 128, 256],
            'd_ff_multiplier': [2, 4],  # d_ff = d_model * multiplier
            'n_layers': [2, 4, 8, 16],
            'n_heads': [1, 2, 4, 8],
            'batch_size': [1, 2, 4, 8],
        }
    
    def _generate_configs(self) -> List[TransformerConfig]:
        """Gera todas as configs válidas do espaço de busca."""
        configs = []
        
        for d_model in self.search_space['d_model']:
            for d_ff_mult in self.search_space['d_ff_multiplier']:
                d_ff = d_model * d_ff_mult
                for n_layers in self.search_space['n_layers']:
                    for n_heads in self.search_space['n_heads']:
                        # n_heads deve dividir d_model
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
    
    def _benchmark_config(
        self,
        config: TransformerConfig,
        n_tokens: int = 200,
        warmup: int = 30,
        n_runs: int = 2
    ) -> BenchmarkResult:
        """Executa benchmark de uma config com validação estatística."""
        
        # Import aqui para evitar circular dependency
        from doxoade.research.machine_learning.ml_core.from_scratch.micro_transformer import MicroTransformer
        
        all_times = []
        ram_peaks = []
        cpu_samples = []
        
        for run_idx in range(n_runs):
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
                
                if HAS_PSUTIL:
                    PROCESS.cpu_percent(interval=None)
                
                times = []
                for token_idx in range(n_tokens):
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
                    
                    if token_idx % 20 == 0 and HAS_PSUTIL:
                        cpu_samples.append(PROCESS.cpu_percent(interval=None))
                
                ram_after = get_ram_mb()
                ram_peaks.append(ram_after)
                
                times_arr = np.array(times[warmup:])
                all_times.extend(times_arr.tolist())
                
                del model, kv_caches
                gc.collect()
                
            except Exception as e:
                return BenchmarkResult(
                    config=config,
                    avg_time_ms=0, std_time_ms=0, p50_ms=0, p95_ms=0, p99_ms=0,
                    throughput=0, ram_delta_mb=0, ram_peak_mb=0,
                    cpu_avg_percent=0, cpu_peak_percent=0,
                    valid=False, error=str(e)
                )
        
        # Estatísticas agregadas
        times_arr = np.array(all_times)
        
        return BenchmarkResult(
            config=config,
            avg_time_ms=times_arr.mean(),
            std_time_ms=times_arr.std(),
            p50_ms=np.percentile(times_arr, 50),
            p95_ms=np.percentile(times_arr, 95),
            p99_ms=np.percentile(times_arr, 99),
            throughput=1000 / times_arr.mean(),
            ram_delta_mb=max(ram_peaks) - get_ram_mb() if ram_peaks else 0,
            ram_peak_mb=max(ram_peaks) if ram_peaks else 0,
            cpu_avg_percent=np.mean(cpu_samples) if cpu_samples else 0,
            cpu_peak_percent=max(cpu_samples) if cpu_samples else 0,
            valid=True
        )
    
    def _score_config(self, result: BenchmarkResult) -> float:
        """
        Calcula score de uma config baseado no perfil de otimização.
        Score maior = melhor.
        """
        if not result.valid:
            return -float('inf')
        
        # Verificar se respeita constraints
        if result.avg_time_ms > self.constraints.max_latency_ms:
            return -float('inf')
        if result.throughput < self.constraints.min_throughput:
            return -float('inf')
        if result.ram_peak_mb > self.constraints.max_ram_mb:
            return -float('inf')
        if result.cpu_avg_percent > self.constraints.max_cpu_percent:
            return -float('inf')
        
        # Score baseado no perfil
        if self.profile == OptimizationProfile.LATENCY:
            # Minimizar latência (inverso do tempo)
            return 1000.0 / result.avg_time_ms
        
        elif self.profile == OptimizationProfile.THROUGHPUT:
            # Maximizar throughput
            return result.throughput
        
        elif self.profile == OptimizationProfile.BALANCED:
            # Balancear latência e throughput
            latency_score = 1000.0 / result.avg_time_ms
            throughput_score = result.throughput / 100.0  # Normalizar
            return 0.5 * latency_score + 0.5 * throughput_score
        
        elif self.profile == OptimizationProfile.MEMORY:
            # Minimizar RAM
            return 1000.0 / result.ram_peak_mb
        
        return 0.0
    
    def tune(self, verbose: bool = True) -> Tuple[Optional[TransformerConfig], List[BenchmarkResult]]:
        """
        Executa o tuning completo.
        Retorna (melhor_config, todos_os_resultados).
        """
        configs = self._generate_configs()
        
        if verbose:
            print(f"\n[AutoTuner] Espaço de busca: {len(configs)} configurações")
            print(f"[AutoTuner] Perfil: {self.profile.value}")
            print(f"[AutoTuner] Constraints:")
            print(f"  - Latência máx: {self.constraints.max_latency_ms}ms")
            print(f"  - Throughput mín: {self.constraints.min_throughput} tok/s")
            print(f"  - RAM máx: {self.constraints.max_ram_mb}MB")
            print(f"  - CPU máx: {self.constraints.max_cpu_percent}%")
        
        best_config = None
        best_score = -float('inf')
        
        for i, config in enumerate(configs):
            if verbose and (i + 1) % 10 == 0:
                print(f"\n[AutoTuner] Progresso: {i+1}/{len(configs)} configs testadas")
                if best_config:
                    print(f"  Melhor até agora: {best_config.to_dict()}")
            
            result = self._benchmark_config(config, n_tokens=100, warmup=20, n_runs=1)
            self.results.append(result)
            
            score = self._score_config(result)
            
            if score > best_score:
                best_score = score
                best_config = config
        
        if verbose:
            print(f"\n[AutoTuner] Tuning completo. {len(self.results)} configs avaliadas.")
            if best_config:
                print(f"[AutoTuner] Melhor config encontrada:")
                print(f"  {best_config.to_dict()}")
            else:
                print(f"[AutoTuner] ❌ Nenhuma config respeita as constraints!")
        
        return best_config, self.results
    
    def generate_report(self) -> str:
        """Gera relatório detalhado do tuning."""
        lines = []
        lines.append("=" * 70)
        lines.append("📊 RELATÓRIO DE AUTO-TUNING")
        lines.append("=" * 70)
        
        # Filtrar configs válidas
        valid_results = [r for r in self.results if r.valid]
        
        if not valid_results:
            lines.append("\n❌ Nenhuma configuração válida encontrada!")
            return "\n".join(lines)
        
        # Ordenar por score
        scored = [(self._score_config(r), r) for r in valid_results]
        scored.sort(key=lambda x: x[0], reverse=True)
        
        # Top 5
        lines.append("\n🏆 TOP 5 CONFIGURAÇÕES:")
        lines.append("-" * 70)
        lines.append(f"{'Rank':<5} {'d_model':<8} {'n_layers':<9} {'n_heads':<8} "
                    f"{'batch':<6} {'Tempo(ms)':<10} {'Tok/s':<8} {'RAM(MB)':<8}")
        lines.append("-" * 70)
        
        for rank, (score, r) in enumerate(scored[:5], 1):
            c = r.config
            lines.append(f"{rank:<5} {c.d_model:<8} {c.n_layers:<9} {c.n_heads:<8} "
                        f"{c.batch_size:<6} {r.avg_time_ms:<10.2f} {r.throughput:<8.1f} "
                        f"{r.ram_peak_mb:<8.1f}")
        
        # Recomendação final
        if scored:
            best = scored[0][1]
            lines.append("\n" + "=" * 70)
            lines.append("✅ RECOMENDAÇÃO FINAL:")
            lines.append("=" * 70)
            lines.append(f"  Config: {best.config.to_dict()}")
            lines.append(f"  Latência: {best.avg_time_ms:.2f}ms ±{best.std_time_ms:.2f}ms/token")
            lines.append(f"  Throughput: {best.throughput:.1f} tokens/s")
            lines.append(f"  RAM peak: {best.ram_peak_mb:.1f}MB")
            lines.append(f"  CPU avg: {best.cpu_avg_percent:.0f}% (peak {best.cpu_peak_percent:.0f}%)")
            lines.append(f"  Parâmetros: {best.config.estimate_params()/1_000_000:.3f}M")
        
        lines.append("=" * 70)
        return "\n".join(lines)


# ============================================================================
# EXEMPLO DE USO
# ============================================================================

def demo_autotuner():
    """Demo do AutoTuner com diferentes perfis."""
    
    print("\n" + "=" * 70)
    print("🎯 DEMO: AutoTuner para Micro-Transformer")
    print("=" * 70)
    
    # Cenário 1: Chat interativo (latência crítica)
    print("\n📱 CENÁRIO 1: Chat Interativo (latência crítica)")
    print("-" * 70)
    tuner1 = ConfigAutoTuner(
        constraints=ProductionConstraints(
            max_latency_ms=20.0,
            min_throughput=50.0,
            max_ram_mb=100.0,
            target_seq_len=256,
            target_batch_size=1
        ),
        profile=OptimizationProfile.LATENCY,
        search_space={
            'd_model': [32, 64, 128],
            'd_ff_multiplier': [2],
            'n_layers': [2, 4],
            'n_heads': [2, 4],
            'batch_size': [1],
        }
    )
    best1, _ = tuner1.tune(verbose=False)
    print(tuner1.generate_report())
    
    # Cenário 2: Batch processing (throughput crítico)
    print("\n\n🏭 CENÁRIO 2: Batch Processing (throughput crítico)")
    print("-" * 70)
    tuner2 = ConfigAutoTuner(
        constraints=ProductionConstraints(
            max_latency_ms=100.0,
            min_throughput=100.0,
            max_ram_mb=300.0,
            target_seq_len=128,
            target_batch_size=8
        ),
        profile=OptimizationProfile.THROUGHPUT,
        search_space={
            'd_model': [32, 64],
            'd_ff_multiplier': [2],
            'n_layers': [2, 4],
            'n_heads': [2, 4],
            'batch_size': [4, 8],
        }
    )
    best2, _ = tuner2.tune(verbose=False)
    print(tuner2.generate_report())
    
    # Cenário 3: Edge device (memória crítica)
    print("\n\n📟 CENÁRIO 3: Edge Device (memória crítica)")
    print("-" * 70)
    tuner3 = ConfigAutoTuner(
        constraints=ProductionConstraints(
            max_latency_ms=50.0,
            min_throughput=20.0,
            max_ram_mb=50.0,
            target_seq_len=128,
            target_batch_size=1
        ),
        profile=OptimizationProfile.MEMORY,
        search_space={
            'd_model': [32, 64],
            'd_ff_multiplier': [2],
            'n_layers': [2],
            'n_heads': [2, 4],
            'batch_size': [1],
        }
    )
    best3, _ = tuner3.tune(verbose=False)
    print(tuner3.generate_report())


if __name__ == "__main__":
    demo_autotuner()
