# doxoade/research/machine_learning/ml_experiments/test_nano_gpt_training.py
"""
Teste de Treino End-to-End do NanoGPT.
Objetivo: Validar que o modelo realmente aprende com backward completo.

Usa:
- SGD simples (sem momentum por enquanto)
- Learning rate fixo
- Dados sintéticos com padrão aprendível

Autor: Dionisio (Lab ML)
Data: 2026-12-31
"""
import sys
import time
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

# Importar funções do teste anterior
from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_full_backward import (
    nano_gpt_forward_with_cache,
    nano_gpt_backward,
    compute_loss_and_grad
)

# Importar NanoGPT
from doxoade.research.machine_learning.ml_core.from_scratch.nano_gpt import (
    NanoGPT, NanoGPTConfig
)


class SimpleSGD:
    """Otimizador SGD simples."""
    
    def __init__(self, model: NanoGPT, learning_rate: float = 0.01):
        self.model = model
        self.lr = learning_rate
    
    def step(self, grads: dict):
        """Atualiza todos os parâmetros do modelo."""
        # Atualizar wte
        self.model.wte -= self.lr * grads['wte']
        
        # Atualizar wpe
        self.model.wpe -= self.lr * grads['wpe']
        
        # Atualizar ln_f
        self.model.ln_f_weight -= self.lr * grads['ln_f_weight']
        if 'ln_f_bias' in grads and self.model.ln_f_bias is not None:
            self.model.ln_f_bias -= self.lr * grads['ln_f_bias']
        
        # Atualizar blocks
        for i, block in enumerate(self.model.blocks):
            # LayerNorm 1
            block.ln_1_weight -= self.lr * grads[f'block_{i}_ln_1_weight']
            if f'block_{i}_ln_1_bias' in grads and block.ln_1_bias is not None:
                block.ln_1_bias -= self.lr * grads[f'block_{i}_ln_1_bias']
            
            # Attention
            block.attn.c_attn_w -= self.lr * grads[f'block_{i}_attn_W']
            block.attn.c_proj_w -= self.lr * grads[f'block_{i}_attn_proj_W']
            
            # LayerNorm 2
            block.ln_2_weight -= self.lr * grads[f'block_{i}_ln_2_weight']
            if f'block_{i}_ln_2_bias' in grads and block.ln_2_bias is not None:
                block.ln_2_bias -= self.lr * grads[f'block_{i}_ln_2_bias']
            
            # MLP
            block.mlp.c_fc_w -= self.lr * grads[f'block_{i}_mlp_W_fc']
            if f'block_{i}_mlp_b_fc' in grads and hasattr(block.mlp, 'c_fc_b') and block.mlp.c_fc_b is not None:
                block.mlp.c_fc_b -= self.lr * grads[f'block_{i}_mlp_b_fc']
            block.mlp.c_proj_w -= self.lr * grads[f'block_{i}_mlp_W_proj']
            if f'block_{i}_mlp_b_proj' in grads and hasattr(block.mlp, 'c_proj_b') and block.mlp.c_proj_b is not None:
                block.mlp.c_proj_b -= self.lr * grads[f'block_{i}_mlp_b_proj']


def generate_learnable_data(vocab_size: int, B: int, T: int, pattern_strength: float = 0.7):
    """Gera dados com padrão aprendível."""
    idx = np.zeros((B, T), dtype=np.int32)
    targets = np.zeros((B, T), dtype=np.int32)
    
    for b in range(B):
        # Primeiro token aleatório
        idx[b, 0] = np.random.randint(0, vocab_size)
        
        for t in range(1, T):
            if np.random.rand() < pattern_strength:
                # Padrão: próximo token = token atual
                idx[b, t] = idx[b, t-1]
            else:
                # Token aleatório
                idx[b, t] = np.random.randint(0, vocab_size)
        
        # Targets: prever próximo token
        targets[b, :-1] = idx[b, 1:]
        targets[b, -1] = np.random.randint(0, vocab_size)
    
    return idx, targets


def test_training():
    """Testa o treino end-to-end do NanoGPT."""
    print("\n" + "=" * 80)
    print("TESTE: Treino End-to-End do NanoGPT")
    print("=" * 80)
    
    # Configuração
    config = NanoGPTConfig(
        vocab_size=100,
        block_size=32,
        n_layer=2,
        n_head=4,
        n_embd=64,
        bias=False
    )
    
    model = NanoGPT(config)
    optimizer = SimpleSGD(model, learning_rate=0.01)
    
    print(f"\nConfiguração:")
    print(f"  vocab_size: {config.vocab_size}")
    print(f"  block_size: {config.block_size}")
    print(f"  n_layer: {config.n_layer}")
    print(f"  n_head: {config.n_head}")
    print(f"  n_embd: {config.n_embd}")
    print(f"  Parametros: {model.get_num_params() / 1e6:.3f}M")
    print(f"  Learning rate: {optimizer.lr}")
    
    # Dados de treino
    B, T = 4, 16
    np.random.seed(42)
    idx, targets = generate_learnable_data(config.vocab_size, B, T, pattern_strength=0.7)
    
    print(f"\nDados de treino:")
    print(f"  Batch size: {B}")
    print(f"  Sequence length: {T}")
    print(f"  Pattern strength: 0.7")
    
    # Loop de treino
    n_epochs = 100
    losses = []
    
    print(f"\nTreinando por {n_epochs} epochs...")
    print(f"\n{'Epoch':<8} {'Loss':<12} {'Delta':<12} {'Time (ms)':<12}")
    print("-" * 50)
    
    t0_total = time.perf_counter()
    
    for epoch in range(n_epochs):
        t0 = time.perf_counter()
        
        # Forward
        logits, loss, hidden_states = nano_gpt_forward_with_cache(model, idx, targets)
        
        # Backward
        _, grad_logits = compute_loss_and_grad(logits, targets)
        grads = nano_gpt_backward(model, grad_logits, hidden_states)
        
        # Update
        optimizer.step(grads)
        
        t1 = time.perf_counter()
        epoch_time = (t1 - t0) * 1000
        
        losses.append(loss)
        
        # Log
        if epoch == 0:
            delta = 0.0
        else:
            delta = losses[-1] - losses[-2]
        
        if epoch % 10 == 0 or epoch == n_epochs - 1:
            print(f"{epoch:<8} {loss:<12.4f} {delta:<+12.4f} {epoch_time:<12.2f}")
    
    t1_total = time.perf_counter()
    total_time = (t1_total - t0_total)
    
    # Análise
    print(f"\n" + "=" * 80)
    print("ANALISE")
    print("=" * 80)
    
    initial_loss = losses[0]
    final_loss = losses[-1]
    loss_reduction = (initial_loss - final_loss) / initial_loss * 100
    
    print(f"\nLoss inicial: {initial_loss:.4f}")
    print(f"Loss final: {final_loss:.4f}")
    print(f"Redução: {loss_reduction:.2f}%")
    print(f"Tempo total: {total_time:.2f}s")
    print(f"Tempo médio por epoch: {total_time/n_epochs*1000:.2f}ms")
    
    # Verificar se o modelo aprendeu
    if loss_reduction > 20:
        print(f"\n[x] MODELO APRENDEU! Redução de loss > 20%")
    elif loss_reduction > 10:
        print(f"\n[~] Modelo aprendeu parcialmente. Redução de loss > 10%")
    else:
        print(f"\n[!] Modelo não aprendeu significativamente. Redução de loss < 10%")
    
    # RAM
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    # Conclusão
    print(f"\n" + "=" * 80)
    print("CONCLUSAO")
    print("=" * 80)
    
    if loss_reduction > 20:
        print(f"\n[x] Treino end-to-end funciona corretamente!")
        print(f"[x] Backward completo + SGD = modelo aprende")
        print(f"\nProximos passos:")
        print(f"  - Implementar Adam optimizer")
        print(f"  - Testar com dados reais")
        print(f"  - Implementar learning rate scheduling")
        print(f"  - Integrar com AutoTuner")
    else:
        print(f"\n[!] Treino não está funcionando como esperado")
        print(f"[!] Investigar:")
        print(f"    - Learning rate muito alto/baixo?")
        print(f"    - Gradientes muito grandes/pequenos?")
        print(f"    - Dados têm padrão aprendível?")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_training()
