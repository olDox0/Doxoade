# doxoade/research/machine_learning/ml_experiments/profile_optimizer_revised.py
"""
Revisão do Profiling do AdamW Optimizer.
Objetivo: Identificar por que as versões "otimizadas" ficaram mais lentas.

Autor: Dionisio (Lab ML)
Data: 2027-01-01
"""
import sys
import time as time_module
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW


def profile_adamw_detailed():
    """Profile detalhado do AdamW para identificar gargalos."""
    print("\n" + "=" * 80)
    print("REVISÃO: Profiling do AdamW Optimizer")
    print("=" * 80)
    
    # Simular parâmetros e gradientes do NanoGPT
    np.random.seed(42)
    
    # Criar parâmetros simulados (tamanhos típicos do NanoGPT)
    params = {
        'wte': np.random.randn(57, 64).astype(np.float32),
        'wpe': np.random.randn(64, 64).astype(np.float32),
        'ln_f_weight': np.random.randn(64).astype(np.float32),
        'block_0_attn_W': np.random.randn(64, 192).astype(np.float32),
        'block_0_attn_proj_W': np.random.randn(64, 64).astype(np.float32),
        'block_0_mlp_W_fc': np.random.randn(64, 256).astype(np.float32),
        'block_0_mlp_W_proj': np.random.randn(256, 64).astype(np.float32),
    }
    
    # Gradientes simulados
    grads = {k: np.random.randn(*v.shape).astype(np.float32) * 0.01 for k, v in params.items()}
    
    # ==========================================
    # TESTE 1: AdamW Original (baseline)
    # ==========================================
    print("\n[1] AdamW Original (baseline):")
    
    optimizer = AdamW(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    # Warmup
    for _ in range(10):
        optimizer.step(params, grads)
    
    # Benchmark
    n_iters = 100
    times = []
    for _ in range(n_iters):
        t0 = time_module.perf_counter()
        optimizer.step(params, grads)
        t1 = time_module.perf_counter()
        times.append((t1 - t0) * 1000)
    
    avg_time = np.mean(times)
    print(f"  Tempo médio: {avg_time:.2f} ms")
    
    # ==========================================
    # TESTE 2: AdamW com Operações Inplace (CORRIGIDO)
    # ==========================================
    print("\n[2] AdamW com Operações Inplace (CORRIGIDO):")
    
    class AdamWInplaceCorrect(AdamW):
        """AdamW com operações inplace corretas."""
        
        def step(self, params, grads):
            self.t += 1
            
            for name in grads:
                if name not in params:
                    continue
                
                param = params[name]
                grad = grads[name]
                
                self._ensure_moments(name, param)
                
                # Operações inplace CORRETAS
                # m = beta1 * m + (1 - beta1) * grad
                self.m[name] *= self.beta1
                self.m[name] += (1 - self.beta1) * grad
                
                # v = beta2 * v + (1 - beta2) * grad^2
                self.v[name] *= self.beta2
                self.v[name] += (1 - self.beta2) * (grad ** 2)
                
                # Bias correction
                m_hat = self.m[name] / (1 - self.beta1 ** self.t)
                v_hat = self.v[name] / (1 - self.beta2 ** self.t)
                
                # Update
                param -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
                
                # Weight decay
                if self._should_decay(name, param):
                    param -= self.lr * self.weight_decay * param
    
    optimizer_inplace = AdamWInplaceCorrect(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    # Resetar parâmetros
    for k in params:
        params[k] = np.random.randn(*params[k].shape).astype(np.float32)
    
    # Warmup
    for _ in range(10):
        optimizer_inplace.step(params, grads)
    
    # Benchmark
    times_inplace = []
    for _ in range(n_iters):
        t0 = time_module.perf_counter()
        optimizer_inplace.step(params, grads)
        t1 = time_module.perf_counter()
        times_inplace.append((t1 - t0) * 1000)
    
    avg_time_inplace = np.mean(times_inplace)
    print(f"  Tempo médio: {avg_time_inplace:.2f} ms")
    print(f"  Speedup: {avg_time / avg_time_inplace:.2f}x")
    
    # ==========================================
    # TESTE 3: AdamW com Profiling Interno
    # ==========================================
    print("\n[3] AdamW com Profiling Interno (identificar gargalos):")
    
    class AdamWProfiled(AdamW):
        """AdamW com profiling interno."""
        
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.profile = {
                'moment_update': 0.0,
                'bias_correction': 0.0,
                'param_update': 0.0,
                'weight_decay': 0.0,
            }
        
        def step(self, params, grads):
            self.t += 1
            
            for name in grads:
                if name not in params:
                    continue
                
                param = params[name]
                grad = grads[name]
                
                self._ensure_moments(name, param)
                
                # Moment update
                t0 = time_module.perf_counter()
                self.m[name] = self.beta1 * self.m[name] + (1 - self.beta1) * grad
                self.v[name] = self.beta2 * self.v[name] + (1 - self.beta2) * (grad ** 2)
                t1 = time_module.perf_counter()
                self.profile['moment_update'] += (t1 - t0) * 1000
                
                # Bias correction
                t0 = time_module.perf_counter()
                m_hat = self.m[name] / (1 - self.beta1 ** self.t)
                v_hat = self.v[name] / (1 - self.beta2 ** self.t)
                t1 = time_module.perf_counter()
                self.profile['bias_correction'] += (t1 - t0) * 1000
                
                # Param update
                t0 = time_module.perf_counter()
                param -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
                t1 = time_module.perf_counter()
                self.profile['param_update'] += (t1 - t0) * 1000
                
                # Weight decay
                t0 = time_module.perf_counter()
                if self._should_decay(name, param):
                    param -= self.lr * self.weight_decay * param
                t1 = time_module.perf_counter()
                self.profile['weight_decay'] += (t1 - t0) * 1000
    
    optimizer_profiled = AdamWProfiled(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    # Resetar parâmetros
    for k in params:
        params[k] = np.random.randn(*params[k].shape).astype(np.float32)
    
    # Resetar profile
    optimizer_profiled.profile = {k: 0.0 for k in optimizer_profiled.profile}
    
    # Warmup
    for _ in range(10):
        optimizer_profiled.step(params, grads)
    
    # Resetar profile novamente
    optimizer_profiled.profile = {k: 0.0 for k in optimizer_profiled.profile}
    
    # Benchmark com profiling
    for _ in range(n_iters):
        optimizer_profiled.step(params, grads)
    
    # Calcular médias
    for k in optimizer_profiled.profile:
        optimizer_profiled.profile[k] /= n_iters
    
    print(f"  Distribuição do tempo (por parâmetro):")
    total_profiled = sum(optimizer_profiled.profile.values())
    for k, v in optimizer_profiled.profile.items():
        pct = v / total_profiled * 100 if total_profiled > 0 else 0
        print(f"    {k:<20} {v:.4f} ms ({pct:.1f}%)")
    
    # ==========================================
    # ANÁLISE
    # ==========================================
    print("\n" + "=" * 80)
    print("ANÁLISE")
    print("=" * 80)
    
    print(f"\n{'Versão':<30} {'Tempo (ms)':<15} {'Speedup':<15}")
    print("-" * 60)
    print(f"{'Original':<30} {avg_time:<15.2f} {'1.00x':<15}")
    print(f"{'Inplace (corrigido)':<30} {avg_time_inplace:<15.2f} {avg_time/avg_time_inplace:<15.2f}x")
    
    # Verificar se inplace é realmente mais rápido
    if avg_time_inplace < avg_time * 0.95:
        print(f"\n[x] Operações inplace trazem ganho de {avg_time/avg_time_inplace:.2f}x")
        print("    -> Implementar AdamWInplace no pipeline")
    elif avg_time_inplace > avg_time * 1.05:
        print(f"\n[!] Operações inplace ficaram MAIS LENTAS ({avg_time_inplace/avg_time:.2f}x)")
        print("    -> Investigar causa")
        print("    -> Possível causa: NumPy já otimiza internamente")
    else:
        print(f"\n[~] Operações inplace têm performance similar")
        print("    -> Ganho insignificante (< 5%)")
    
    # Análise do profiling interno
    print("\n" + "=" * 80)
    print("GARGALOS INTERNOS DO ADAMW")
    print("=" * 80)
    
    sorted_ops = sorted(optimizer_profiled.profile.items(), key=lambda x: x[1], reverse=True)
    for op, time_val in sorted_ops:
        pct = time_val / total_profiled * 100 if total_profiled > 0 else 0
        print(f"  {op:<20} {time_val:.4f} ms ({pct:.1f}%)")
    
    # Identificar gargalo principal
    main_bottleneck = sorted_ops[0][0]
    main_bottleneck_time = sorted_ops[0][1]
    main_bottleneck_pct = main_bottleneck_time / total_profiled * 100
    
    print(f"\nGargalo principal: {main_bottleneck} ({main_bottleneck_pct:.1f}%)")
    
    if main_bottleneck == 'moment_update':
        print("  -> Otimização: usar operações inplace (se ainda não usado)")
    elif main_bottleneck == 'bias_correction':
        print("  -> Otimização: pré-calcular (1 - beta^t) uma vez por step")
    elif main_bottleneck == 'param_update':
        print("  -> Otimização: fusão de operações (sqrt, divide, subtract)")
    elif main_bottleneck == 'weight_decay':
        print("  -> Otimização: aplicar weight decay em batch (se possível)")
    
    # ==========================================
    # COMPARAÇÃO COM PIPELINE
    # ==========================================
    print("\n" + "=" * 80)
    print("COMPARAÇÃO COM PIPELINE")
    print("=" * 80)
    
    pipeline_optimizer_time = 39.60  # ms (do profiling do pipeline)
    isolated_optimizer_time = avg_time  # ms (deste profiling)
    
    print(f"\nTempo do optimizer no pipeline: {pipeline_optimizer_time:.2f} ms")
    print(f"Tempo do optimizer isolado: {isolated_optimizer_time:.2f} ms")
    print(f"Diferença: {pipeline_optimizer_time - isolated_optimizer_time:.2f} ms")
    
    if pipeline_optimizer_time > isolated_optimizer_time * 1.5:
        print(f"\n[!] Discrepância significativa!")
        print("    -> Pipeline inclui overhead adicional:")
        print("       - extract_params_and_grads()")
        print("       - Chamadas de função Python")
        print("       - Alocações de memória")
        print("    -> Otimizar extract_params_and_grads() pode trazer ganhos")
    else:
        print(f"\n[x] Tempos consistentes")
        print("    -> Profiling está correto")
    
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    profile_adamw_detailed()
