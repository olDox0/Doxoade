# doxoade/research/machine_learning/ml_experiments/profile_nano_gpt.py
"""
Profiling do NanoGPT em NumPy.
Objetivo: Identificar gargalos de performance no forward e backward pass
para direcionar otimizações futuras (delegação C, STRAP, multi-gear).

Autor: Dionisio (Lab ML)
Data: 2027-01-01
"""
import sys
import cProfile
import pstats
import io
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Importar componentes do nosso NanoGPT
from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_full_backward import (
    nano_gpt_forward_with_cache,
    nano_gpt_backward,
    compute_loss_and_grad
)
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_adamw import (
    extract_params_and_grads
)
from doxoade.research.machine_learning.ml_core.from_scratch.optimizers import AdamW


def run_training_steps(n_steps: int = 20):
    """Executa N passos de treino para ser profilados."""
    print(f"Iniciando profiling de {n_steps} passos de treino...")
    
    # Configuração pequena para profiling rápido, mas representativa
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
    
    # Dados sintéticos simulando o dataset Shakespeare
    B, T = 4, 64
    np.random.seed(42)
    x = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    y = np.random.randint(0, config.vocab_size, size=(B, T), dtype=np.int64)
    
    for step in range(n_steps):
        # Forward
        logits, loss, hidden_states = nano_gpt_forward_with_cache(model, x, y)
        
        # Backward
        _, grad_logits = compute_loss_and_grad(logits, y)
        grads = nano_gpt_backward(model, grad_logits, hidden_states)
        
        # Update
        params = extract_params_and_grads(model, grads)
        optimizer.step(params, grads)
        
        if step % 5 == 0:
            print(f"  Step {step}/{n_steps} | Loss: {loss:.4f}")
    
    print("Profiling concluído.")


def main():
    print("\n" + "=" * 80)
    print("PROFILING: NanoGPT em NumPy")
    print("=" * 80)
    print("Isso pode levar alguns minutos. Analisando forward + backward + optimizer...\n")
    
    # Configurar o profiler
    profiler = cProfile.Profile()
    profiler.enable()
    
    # Executar o código a ser profilado
    run_training_steps(n_steps=20)
    
    profiler.disable()
    
    # Processar e formatar os resultados
    print("\n" + "=" * 80)
    print("RESULTADOS DO PROFILING (Top 30 funções por tempo cumulativo)")
    print("=" * 80)
    
    s = io.StringIO()
    # Ordenar por 'cumtime' (tempo cumulativo, incluindo chamadas de função)
    ps = pstats.Stats(profiler, stream=s).sort_stats('cumtime')
    ps.print_stats(30)
    
    print(s.getvalue())
    
    print("=" * 80)
    print("ANÁLISE DE GARGALOS")
    print("=" * 80)
    print("""
Com base no resultado acima, os gargalos típicos em NumPy puro são:

1. np.dot / @ (Matmul): Operações de matriz grandes consomem a maior parte do tempo.
   -> Solução: Delegar para BLAS otimizado (OpenBLAS, MKL) ou C puro.

2. np.transpose / reshape: Cópias de memória e reorganização de tensores (especialmente na Attention multi-head).
   -> Solução: Evitar cópias desnecessárias, usar views ou reorganizar a lógica de memória.

3. np.exp / np.log / np.tanh (Funções transcendentais): Usadas no Softmax e GELU.
   -> Solução: Implementar versões vetorizadas em C ou usar aproximações mais rápidas.

4. Overhead de loops Python: Iterar sobre batches, camadas ou tokens em Python é lento.
   -> Solução: Vetorização total (já feita) ou compilação JIT (Numba) / delegação C (STRAP).

5. Alocação de memória (np.zeros, np.empty): Criar novos arrays a cada passo (ex: no backward).
   -> Solução: Reutilização de buffers de memória (Memory Pool / Arena).

Próximos passos sugeridos:
- Identificar as 3 funções específicas com maior 'cumtime' no relatório acima.
- Implementar uma versão C/CTypes apenas para essas funções (ex: softmax_causal_forward).
- Medir o speedup e integrar ao pipeline STRAP.
""")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
