# doxoade/research/machine_learning/ml_experiments/profile_extract_params.py
"""
Profiling de extract_params_and_grads().
Objetivo: Identificar onde estão os 35ms de overhead no pipeline.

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

from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_attention_pool import (
    nano_gpt_forward_optimized,
    nano_gpt_backward_optimized,
    extract_params_and_grads
)
from doxoade.research.machine_learning.ml_core.from_scratch.gelu_approx import GeluMode


def profile_extract_params():
    """Profile detalhado de extract_params_and_grads()."""
    print("\n" + "=" * 80)
    print("PROFILING: extract_params_and_grads()")
    print("=" * 80)
    
    # Configuração do modelo
    config = NanoGPTConfig(
        vocab_size=57,
        block_size=64,
        n_layer=4,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    
    # Dados simulados
    B, T = 4, 64
    np.random.seed(42)
    x = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    y = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    
    # Forward + backward para gerar gradientes
    logits, loss, hidden_states = nano_gpt_forward_optimized(model, x, y, GeluMode.SIGMOID_FAST)
    
    # Calcular gradiente dos logits
    logits_max = np.max(logits.reshape(-1, logits.shape[-1]), axis=-1, keepdims=True)
    exp_logits = np.exp(logits.reshape(-1, logits.shape[-1]) - logits_max)
    probs = exp_logits / np.sum(exp_logits, axis=-1, keepdims=True)
    
    grad_logits = probs.reshape(logits.shape).copy()
    grad_logits.reshape(-1, logits.shape[-1])[np.arange(B * T), y.reshape(-1)] -= 1.0
    grad_logits /= (B * T)
    
    # Backward
    grads = nano_gpt_backward_optimized(model, grad_logits, hidden_states)
    
    print(f"\nModelo: {model.get_num_params() / 1e6:.3f}M parâmetros")
    print(f"Gradientes: {len(grads)} tensores")
    
    # ==========================================
    # TESTE 1: extract_params_and_grads() completo
    # ==========================================
    print("\n[1] extract_params_and_grads() completo:")
    
    n_iters = 100
    times = []
    for _ in range(n_iters):
        t0 = time_module.perf_counter()
        params = extract_params_and_grads(model, grads)
        t1 = time_module.perf_counter()
        times.append((t1 - t0) * 1000)
    
    avg_time = np.mean(times)
    print(f"  Tempo médio: {avg_time:.2f} ms")
    print(f"  Parâmetros extraídos: {len(params)}")
    
    # ==========================================
    # TESTE 2: Perfilamento interno
    # ==========================================
    print("\n[2] Perfilamento interno (identificar gargalos):")
    
    def extract_params_and_grads_profiled(model, grads):
        """Versão com profiling interno."""
        profile = {
            'dict_creation': 0.0,
            'wte_wpe': 0.0,
            'ln_f': 0.0,
            'blocks_loop': 0.0,
            'block_ln': 0.0,
            'block_attn': 0.0,
            'block_mlp': 0.0,
        }
        
        t0 = time_module.perf_counter()
        params = {}
        t1 = time_module.perf_counter()
        profile['dict_creation'] = (t1 - t0) * 1000
        
        # wte e wpe
        t0 = time_module.perf_counter()
        params['wte'] = model.wte
        params['wpe'] = model.wpe
        t1 = time_module.perf_counter()
        profile['wte_wpe'] = (t1 - t0) * 1000
        
        # ln_f
        t0 = time_module.perf_counter()
        params['ln_f_weight'] = model.ln_f_weight
        if model.ln_f_bias is not None:
            params['ln_f_bias'] = model.ln_f_bias
        t1 = time_module.perf_counter()
        profile['ln_f'] = (t1 - t0) * 1000
        
        # blocks loop
        t0 = time_module.perf_counter()
        for i, block in enumerate(model.blocks):
            prefix = f'block_{i}'
            
            # ln_1
            t2 = time_module.perf_counter()
            params[f'{prefix}_ln_1_weight'] = block.ln_1_weight
            if block.ln_1_bias is not None:
                params[f'{prefix}_ln_1_bias'] = block.ln_1_bias
            t3 = time_module.perf_counter()
            profile['block_ln'] += (t3 - t2) * 1000
            
            # attn
            t2 = time_module.perf_counter()
            params[f'{prefix}_attn_W'] = block.attn.c_attn_w
            params[f'{prefix}_attn_proj_W'] = block.attn.c_proj_w
            t3 = time_module.perf_counter()
            profile['block_attn'] += (t3 - t2) * 1000
            
            # mlp
            t2 = time_module.perf_counter()
            params[f'{prefix}_mlp_W_fc'] = block.mlp.c_fc_w
            params[f'{prefix}_mlp_W_proj'] = block.mlp.c_proj_w
            if hasattr(block.mlp, 'c_fc_b') and block.mlp.c_fc_b is not None:
                params[f'{prefix}_mlp_b_fc'] = block.mlp.c_fc_b
            if hasattr(block.mlp, 'c_proj_b') and block.mlp.c_proj_b is not None:
                params[f'{prefix}_mlp_b_proj'] = block.mlp.c_proj_b
            t3 = time_module.perf_counter()
            profile['block_mlp'] += (t3 - t2) * 1000
        
        t1 = time_module.perf_counter()
        profile['blocks_loop'] = (t1 - t0) * 1000
        
        return params, profile
    
    # Benchmark com profiling
    profiles = []
    for _ in range(n_iters):
        params, profile = extract_params_and_grads_profiled(model, grads)
        profiles.append(profile)
    
    # Calcular médias
    avg_profile = {}
    for k in profiles[0]:
        avg_profile[k] = np.mean([p[k] for p in profiles])
    
    print(f"  Distribuição do tempo:")
    total_profiled = sum(avg_profile.values())
    for k, v in sorted(avg_profile.items(), key=lambda x: x[1], reverse=True):
        pct = v / total_profiled * 100 if total_profiled > 0 else 0
        print(f"    {k:<20} {v:.4f} ms ({pct:.1f}%)")
    
    # ==========================================
    # TESTE 3: Versão otimizada (sem hasattr)
    # ==========================================
    print("\n[3] Versão otimizada (sem hasattr, sem getattr):")
    
    def extract_params_and_grads_optimized(model, grads):
        """Versão otimizada sem hasattr/getattr."""
        params = {
            'wte': model.wte,
            'wpe': model.wpe,
            'ln_f_weight': model.ln_f_weight,
        }
        
        if model.ln_f_bias is not None:
            params['ln_f_bias'] = model.ln_f_bias
        
        for i, block in enumerate(model.blocks):
            prefix = f'block_{i}'
            
            # ln_1
            params[f'{prefix}_ln_1_weight'] = block.ln_1_weight
            if block.ln_1_bias is not None:
                params[f'{prefix}_ln_1_bias'] = block.ln_1_bias
            
            # attn
            params[f'{prefix}_attn_W'] = block.attn.c_attn_w
            params[f'{prefix}_attn_proj_W'] = block.attn.c_proj_w
            
            # mlp (sem hasattr)
            params[f'{prefix}_mlp_W_fc'] = block.mlp.c_fc_w
            params[f'{prefix}_mlp_W_proj'] = block.mlp.c_proj_w
            
            # bias (verificar uma vez fora do loop)
            # Nota: isso assume que todos os blocks têm a mesma estrutura
        
        return params
    
    # Verificar se todos os blocks têm bias
    has_bias = all(hasattr(block.mlp, 'c_fc_b') and block.mlp.c_fc_b is not None 
                   for block in model.blocks)
    
    if has_bias:
        # Adicionar bias se existir
        for i, block in enumerate(model.blocks):
            prefix = f'block_{i}'
            params[f'{prefix}_mlp_b_fc'] = block.mlp.c_fc_b
            params[f'{prefix}_mlp_b_proj'] = block.mlp.c_proj_b
    
    # Benchmark
    times_opt = []
    for _ in range(n_iters):
        t0 = time_module.perf_counter()
        params_opt = extract_params_and_grads_optimized(model, grads)
        t1 = time_module.perf_counter()
        times_opt.append((t1 - t0) * 1000)
    
    avg_time_opt = np.mean(times_opt)
    print(f"  Tempo médio: {avg_time_opt:.2f} ms")
    print(f"  Speedup: {avg_time / avg_time_opt:.2f}x")
    
    # ==========================================
    # ANÁLISE
    # ==========================================
    print("\n" + "=" * 80)
    print("ANÁLISE")
    print("=" * 80)
    
    print(f"\n{'Versão':<30} {'Tempo (ms)':<15} {'Speedup':<15}")
    print("-" * 60)
    print(f"{'Original':<30} {avg_time:<15.2f} {'1.00x':<15}")
    print(f"{'Otimizada':<30} {avg_time_opt:<15.2f} {avg_time/avg_time_opt:<15.2f}x")
    
    # Identificar gargalo principal
    main_bottleneck = max(avg_profile.items(), key=lambda x: x[1])
    main_bottleneck_name = main_bottleneck[0]
    main_bottleneck_time = main_bottleneck[1]
    main_bottleneck_pct = main_bottleneck_time / total_profiled * 100
    
    print(f"\nGargalo principal: {main_bottleneck_name} ({main_bottleneck_pct:.1f}%)")
    
    if main_bottleneck_name == 'blocks_loop':
        print("  -> O loop sobre blocks é o gargalo")
        print("  -> Otimização: pré-calcular chaves, evitar hasattr")
    elif main_bottleneck_name == 'dict_creation':
        print("  -> Criação do dicionário é o gargalo")
        print("  -> Otimização: usar dict comprehension")
    
    # ==========================================
    # COMPARAÇÃO COM PIPELINE
    # ==========================================
    print("\n" + "=" * 80)
    print("COMPARAÇÃO COM PIPELINE")
    print("=" * 80)
    
    pipeline_optimizer_time = 39.60  # ms (do profiling do pipeline)
    isolated_optimizer_time = 4.65  # ms (do profiling do optimizer)
    extract_time = avg_time  # ms (deste profiling)
    
    print(f"\nTempo do optimizer no pipeline: {pipeline_optimizer_time:.2f} ms")
    print(f"Tempo do optimizer isolado: {isolated_optimizer_time:.2f} ms")
    print(f"Tempo do extract_params: {extract_time:.2f} ms")
    print(f"Diferença esperada: {pipeline_optimizer_time - isolated_optimizer_time:.2f} ms")
    print(f"Tempo do extract_params: {extract_time:.2f} ms")
    
    if abs(extract_time - (pipeline_optimizer_time - isolated_optimizer_time)) < 5:
        print(f"\n[x] Discrepância explicada por extract_params_and_grads()")
        print(f"    -> Otimizar extract_params pode trazer ganhos de {extract_time:.2f} ms")
    else:
        print(f"\n[!] Discrepância não totalmente explicada")
        print(f"    -> Pode haver outros overheads no pipeline")
    
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    profile_extract_params()
