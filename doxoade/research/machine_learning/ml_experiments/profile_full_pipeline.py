# doxoade/research/machine_learning/ml_experiments/profile_full_pipeline.py
"""
Profiling do Pipeline Completo (Edge Computing Perspective).
Objetivo: Identificar tempo "invisível" em todo o ciclo de treino.

Componentes medidos:
  1. Data loading (ler do disco/memória)
  2. Preprocessing (tokenização, batching)
  3. Forward pass
  4. Backward pass
  5. Optimizer step
  6. Total iteration time

Autor: Dionisio (Lab ML)
Data: 2027-01-01
"""
import sys
import time as time_module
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

# Importar componentes
from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)
from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW
from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
    NanoGPTDataLoader, prepare_shakespeare_data
)
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_attention_pool import (
    nano_gpt_forward_optimized,
    nano_gpt_backward_optimized,
    extract_params_and_grads
)
from doxoade.research.machine_learning.ml_core.from_scratch.gelu_approx import GeluMode
from doxoade.research.machine_learning.ml_core.from_scratch.memory_pool import (
    get_global_pool, reset_global_pool
)


def profile_pipeline(n_steps: int = 20):
    """Profile completo do pipeline de treino."""
    print("\n" + "=" * 80)
    print("PROFILING: Pipeline Completo (Edge Computing)")
    print("=" * 80)
    
    # Resetar pool
    reset_global_pool()
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        print("\nPreparando dataset Shakespeare...")
        prepare_shakespeare_data(data_dir)
    
    # Configuração
    config = NanoGPTConfig(
        vocab_size=57,
        block_size=64,
        n_layer=4,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    # Data loader
    data_loader = NanoGPTDataLoader(data_dir, block_size=config.block_size)
    
    print(f"\nConfiguração:")
    print(f"  Modelo: {model.get_num_params() / 1e6:.3f}M parâmetros")
    print(f"  Dataset: {len(data_loader.train_data)} tokens (train), {len(data_loader.val_data)} tokens (val)")
    print(f"  Batch size: 4, Block size: {config.block_size}")
    
    # Métricas
    times = {
        'data_loading': [],
        'preprocessing': [],
        'forward': [],
        'backward': [],
        'optimizer': [],
        'total': [],
    }
    
    # Chaves dos componentes (exclui 'total')
    component_keys = ['data_loading', 'preprocessing', 'forward', 'backward', 'optimizer']
    
    print(f"\nExecutando {n_steps} passos de treino...")
    print(f"{'Step':<6} {'Data Load':<12} {'Preproc':<12} {'Forward':<12} {'Backward':<12} {'Optimizer':<12} {'Total':<12}")
    print("-" * 90)
    
    for step in range(n_steps):
        # ==========================================
        # 1. DATA LOADING
        # ==========================================
        t0 = time_module.perf_counter()
        x_tokens, y_tokens = data_loader.get_batch('train', batch_size=4)
        t1 = time_module.perf_counter()
        times['data_loading'].append((t1 - t0) * 1000)
        
        # ==========================================
        # 2. PREPROCESSING
        # ==========================================
        t0 = time_module.perf_counter()
        x = x_tokens.astype(np.int64)
        y = y_tokens.astype(np.int64)
        t1 = time_module.perf_counter()
        times['preprocessing'].append((t1 - t0) * 1000)
        
        # ==========================================
        # 3. FORWARD PASS
        # ==========================================
        t0 = time_module.perf_counter()
        logits, loss, hidden_states = nano_gpt_forward_optimized(model, x, y, GeluMode.SIGMOID_FAST)
        t1 = time_module.perf_counter()
        times['forward'].append((t1 - t0) * 1000)
        
        # ==========================================
        # 4. BACKWARD PASS
        # ==========================================
        t0 = time_module.perf_counter()
        # Calcular gradiente dos logits
        logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
        exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
        probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
        
        grad_logits = probs.reshape(logits.shape).copy()
        grad_logits.reshape(-1, logits.shape[-1])[np.arange(4 * config.block_size), y.reshape(-1)] -= 1.0
        grad_logits /= (4 * config.block_size)
        
        grads = nano_gpt_backward_optimized(model, grad_logits, hidden_states)
        t1 = time_module.perf_counter()
        times['backward'].append((t1 - t0) * 1000)
        
        # ==========================================
        # 5. OPTIMIZER STEP
        # ==========================================
        t0 = time_module.perf_counter()
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        t1 = time_module.perf_counter()
        times['optimizer'].append((t1 - t0) * 1000)
        
        # ==========================================
        # TOTAL (somente dos componentes, não inclui 'total')
        # ==========================================
        total_time = sum(times[k][-1] for k in component_keys)
        times['total'].append(total_time)
        
        # Log
        if step % 5 == 0 or step == n_steps - 1:
            print(f"{step:<6} {times['data_loading'][-1]:<12.2f} {times['preprocessing'][-1]:<12.2f} "
                  f"{times['forward'][-1]:<12.2f} {times['backward'][-1]:<12.2f} "
                  f"{times['optimizer'][-1]:<12.2f} {total_time:<12.2f}")
    
    # ==========================================
    # ANÁLISE
    # ==========================================
    print("\n" + "=" * 80)
    print("ANÁLISE: Distribuição do Tempo")
    print("=" * 80)
    
    # Calcular médias
    avg_times = {k: np.mean(v) for k, v in times.items()}
    
    print(f"\n{'Componente':<20} {'Tempo Médio (ms)':<20} {'% do Total':<15}")
    print("-" * 55)
    
    total_avg = avg_times['total']
    for k in component_keys:
        pct = avg_times[k] / total_avg * 100
        print(f"{k:<20} {avg_times[k]:<20.2f} {pct:<15.1f}%")
    
    print(f"{'TOTAL':<20} {total_avg:<20.2f} {'100.0%':<15}")
    
    # Identificar gargalos
    print("\n" + "=" * 80)
    print("GARGALOS IDENTIFICADOS")
    print("=" * 80)
    
    # Ordenar por tempo
    components = [(k, avg_times[k]) for k in component_keys]
    components.sort(key=lambda x: x[1], reverse=True)
    
    print("\nOrdem de prioridade:")
    for i, (name, time_val) in enumerate(components, 1):
        pct = time_val / total_avg * 100
        print(f"  {i}. {name}: {time_val:.2f} ms ({pct:.1f}%)")
    
    # Recomendações
    print("\n" + "=" * 80)
    print("RECOMENDAÇÕES (Edge Computing)")
    print("=" * 80)
    
    if avg_times['data_loading'] > total_avg * 0.1:
        print("\n[!] Data Loading > 10% do tempo total")
        print("    -> Usar data prefetching (carregar próximo batch enquanto treina)")
        print("    -> Usar memória compartilhada ou mmap")
        print("    -> Pré-processar dados offline")
    else:
        print("\n[x] Data Loading está otimizado (< 10%)")
    
    if avg_times['preprocessing'] > total_avg * 0.05:
        print("\n[!] Preprocessing > 5% do tempo total")
        print("    -> Vetorizar operações (evitar loops Python)")
        print("    -> Usar NumPy inplace operations")
        print("    -> Pré-alocar buffers")
    else:
        print("\n[x] Preprocessing está otimizado (< 5%)")
    
    if avg_times['forward'] > total_avg * 0.3:
        print("\n[!] Forward > 30% do tempo total")
        print("    -> Otimizações já aplicadas (GELU, Attention Pool)")
        print("    -> Próximo: Softmax em C, Flash Attention")
    else:
        print("\n[x] Forward está otimizado (< 30%)")
    
    if avg_times['backward'] > total_avg * 0.3:
        print("\n[!] Backward > 30% do tempo total")
        print("    -> Otimizações já aplicadas (GELU, Attention Pool)")
        print("    -> Próximo: Softmax backward em C")
    else:
        print("\n[x] Backward está otimizado (< 30%)")
    
    if avg_times['optimizer'] > total_avg * 0.1:
        print("\n[!] Optimizer > 10% do tempo total")
        print("    -> Usar AdamW fused (se disponível)")
        print("    -> Vetorizar atualizações")
        print("    -> Usar gradient accumulation")
    else:
        print("\n[x] Optimizer está otimizado (< 10%)")
    
    # Assincronia
    print("\n" + "=" * 80)
    print("OPORTUNIDADES DE ASSINCRONIA")
    print("=" * 80)
    
    print("\n1. Data Prefetching:")
    print("   - Carregar batch N+1 enquanto treina batch N")
    print("   - Ganho esperado: 5-15% (depende do tempo de data loading)")
    
    print("\n2. Gradient Accumulation:")
    print("   - Acumular gradientes de múltiplos micro-batches")
    print("   - Simula batch maior sem aumentar RAM")
    print("   - Ganho esperado: melhor convergência, mesmo tempo")
    
    print("\n3. Pipeline Paralelo:")
    print("   - Thread 1: Data loading + preprocessing")
    print("   - Thread 2: Forward + backward")
    print("   - Thread 3: Optimizer step")
    print("   - Ganho esperado: 20-40% (se CPU multi-core)")
    
    print("\n" + "=" * 80)
    print("RESUMO")
    print("=" * 80)
    
    print(f"\nTempo total por step: {total_avg:.2f} ms")
    print(f"Throughput: {1000 / total_avg:.2f} steps/s")
    
    # Estatísticas do pool
    pool = get_global_pool()
    stats = pool.get_stats()
    print(f"\nMemory Pool:")
    print(f"  Buffers: {stats['n_buffers']}")
    print(f"  Hit Rate: {stats['hit_rate']*100:.1f}%")
    print(f"  RAM: {stats['total_mb']:.2f} MB")
    
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    profile_pipeline(n_steps=20)
