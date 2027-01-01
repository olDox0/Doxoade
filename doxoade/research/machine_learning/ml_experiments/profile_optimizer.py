# doxoade/research/machine_learning/ml_experiments/profile_optimizer.py
"""
Profiling do AdamW Optimizer.
Objetivo: Identificar oportunidades de otimização no optimizer.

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


def profile_adamw():
    """Profile do AdamW com diferentes estratégias de otimização."""
    print("\n" + "=" * 80)
    print("PROFILING: AdamW Optimizer")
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
        'block_1_attn_W': np.random.randn(64, 192).astype(np.float32),
        'block_1_attn_proj_W': np.random.randn(64, 64).astype(np.float32),
        'block_1_mlp_W_fc': np.random.randn(64, 256).astype(np.float32),
        'block_1_mlp_W_proj': np.random.randn(256, 64).astype(np.float32),
        'block_2_attn_W': np.random.randn(64, 192).astype(np.float32),
        'block_2_attn_proj_W': np.random.randn(64, 64).astype(np.float32),
        'block_2_mlp_W_fc': np.random.randn(64, 256).astype(np.float32),
        'block_2_mlp_W_proj': np.random.randn(256, 64).astype(np.float32),
        'block_3_attn_W': np.random.randn(64, 192).astype(np.float32),
        'block_3_attn_proj_W': np.random.randn(64, 64).astype(np.float32),
        'block_3_mlp_W_fc': np.random.randn(64, 256).astype(np.float32),
        'block_3_mlp_W_proj': np.random.randn(256, 64).astype(np.float32),
    }
    
    # Gradientes simulados
    grads = {k: np.random.randn(*v.shape).astype(np.float32) * 0.01 for k, v in params.items()}
    
    # ==========================================
    # TESTE 1: AdamW Original
    # ==========================================
    print("\n[1] AdamW Original:")
    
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
    print(f"  Iterações: {n_iters}")
    
    # ==========================================
    # TESTE 2: AdamW com Operações Inplace
    # ==========================================
    print("\n[2] AdamW com Operações Inplace:")
    
    class AdamWInplace(AdamW):
        """AdamW com operações inplace para reduzir alocações."""
        
        def step(self, params, grads):
            self.t += 1
            
            for name in grads:
                if name not in params:
                    continue
                
                param = params[name]
                grad = grads[name]
                
                self._ensure_moments(name, param)
                
                # Operações inplace
                self.m[name] *= self.beta1
                self.m[name] += (1 - self.beta1) * grad
                
                self.v[name] *= self.beta2
                self.v[name] += (1 - self.beta2) * (grad ** 2)
                
                # Bias correction
                m_hat = self.m[name] / (1 - self.beta1 ** self.t)
                v_hat = self.v[name] / (1 - self.beta2 ** self.t)
                
                # Update inplace
                param -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
                
                # Weight decay inplace
                if self._should_decay(name, param):
                    param -= self.lr * self.weight_decay * param
    
    optimizer_inplace = AdamWInplace(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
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
    # TESTE 3: AdamW com Vetorização
    # ==========================================
    print("\n[3] AdamW com Vetorização (processar todos parâmetros de uma vez):")
    
    class AdamWVectorized(AdamW):
        """AdamW que processa todos os parâmetros de uma vez."""
        
        def step(self, params, grads):
            self.t += 1
            
            # Concatenar todos os parâmetros e gradientes
            all_params = []
            all_grads = []
            param_shapes = []
            param_names = []
            
            for name in grads:
                if name not in params:
                    continue
                param = params[name]
                grad = grads[name]
                
                self._ensure_moments(name, param)
                param_names.append(name)
                param_shapes.append(param.shape)
                all_params.append(param.flatten())
                all_grads.append(grad.flatten())
            
            if not all_params:
                return
            
            # Concatenar
            params_flat = np.concatenate(all_params)
            grads_flat = np.concatenate(all_grads)
            
            # Atualizar momentos (vetorizado)
            # Nota: isso não funciona diretamente porque m e v são dicionários
            # Mas podemos vetorizar dentro de cada parâmetro
            
            # Para simplificar, vamos apenas mostrar que a ideia é possível
            # mas não é trivial de implementar com dicionários
            
            # Fallback: usar o método original
            for i, name in enumerate(param_names):
                param = params[name]
                grad = grads[name]
                
                self.m[name] = self.beta1 * self.m[name] + (1 - self.beta1) * grad
                self.v[name] = self.beta2 * self.v[name] + (1 - self.beta2) * (grad ** 2)
                
                m_hat = self.m[name] / (1 - self.beta1 ** self.t)
                v_hat = self.v[name] / (1 - self.beta2 ** self.t)
                
                param -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
                
                if self._should_decay(name, param):
                    param -= self.lr * self.weight_decay * param
    
    optimizer_vec = AdamWVectorized(learning_rate=0.001, weight_decay=0.1, decay_2d_only=True)
    
    # Resetar parâmetros
    for k in params:
        params[k] = np.random.randn(*params[k].shape).astype(np.float32)
    
    # Warmup
    for _ in range(10):
        optimizer_vec.step(params, grads)
    
    # Benchmark
    times_vec = []
    for _ in range(n_iters):
        t0 = time_module.perf_counter()
        optimizer_vec.step(params, grads)
        t1 = time_module.perf_counter()
        times_vec.append((t1 - t0) * 1000)
    
    avg_time_vec = np.mean(times_vec)
    print(f"  Tempo médio: {avg_time_vec:.2f} ms")
    print(f"  Speedup: {avg_time / avg_time_vec:.2f}x")
    print(f"  Nota: Vetorização completa é complexa com dicionários")
    
    # ==========================================
    # ANÁLISE
    # ==========================================
    print("\n" + "=" * 80)
    print("ANÁLISE")
    print("=" * 80)
    
    print(f"\n{'Versão':<30} {'Tempo (ms)':<15} {'Speedup':<15}")
    print("-" * 60)
    print(f"{'Original':<30} {avg_time:<15.2f} {'1.00x':<15}")
    print(f"{'Inplace':<30} {avg_time_inplace:<15.2f} {avg_time/avg_time_inplace:<15.2f}x")
    print(f"{'Vectorized':<30} {avg_time_vec:<15.2f} {avg_time/avg_time_vec:<15.2f}x")
    
    # Recomendações
    print("\n" + "=" * 80)
    print("RECOMENDAÇÕES")
    print("=" * 80)
    
    if avg_time_inplace < avg_time * 0.95:
        print(f"\n[x] Operações inplace trazem ganho de {avg_time/avg_time_inplace:.2f}x")
        print("    -> Implementar AdamWInplace no pipeline")
    else:
        print(f"\n[~] Operações inplace não trazem ganho significativo")
        print("    -> NumPy já otimiza operações internamente")
    
    print(f"\n[~] Vetorização completa é complexa com dicionários")
    print("    -> Para ganhos significativos, precisa reestruturar o optimizer")
    print("    -> Ou delegar para C/Cython")
    
    # Impacto no pipeline
    print("\n" + "=" * 80)
    print("IMPACTO NO PIPELINE")
    print("=" * 80)
    
    pipeline_total = 491.05  # ms (do profiling anterior)
    optimizer_time = 39.60  # ms
    
    print(f"\nTempo atual do optimizer: {optimizer_time:.2f} ms ({optimizer_time/pipeline_total*100:.1f}% do pipeline)")
    
    if avg_time_inplace < avg_time * 0.95:
        speedup = avg_time / avg_time_inplace
        new_optimizer_time = optimizer_time / speedup
        new_pipeline_total = pipeline_total - optimizer_time + new_optimizer_time
        
        print(f"Com AdamWInplace:")
        print(f"  Novo tempo do optimizer: {new_optimizer_time:.2f} ms")
        print(f"  Novo tempo do pipeline: {new_pipeline_total:.2f} ms")
        print(f"  Ganho no pipeline: {pipeline_total/new_pipeline_total:.2f}x")
        print(f"  Economia: {pipeline_total - new_pipeline_total:.2f} ms/step")
    else:
        print(f"\nGanho potencial: mínimo (< 5%)")
        print(f"Não vale o esforço de implementação")
    
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    profile_adamw()
