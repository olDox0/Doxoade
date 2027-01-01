# doxoade/research/machine_learning/ml_experiments/test_nano_gpt_adam.py
"""
Teste de Treino com Adam Optimizer.
Objetivo: Comparar Adam vs SGD em eficiência de convergência.

Adam oferece:
- Momentum adaptativo por parâmetro
- Learning rate adaptativo
- Convergência mais rápida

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


class Adam:
    """Adam Optimizer para NanoGPT."""
    
    def __init__(self, model: NanoGPT, learning_rate: float = 0.001, 
                 beta1: float = 0.9, beta2: float = 0.999, eps: float = 1e-8):
        self.model = model
        self.lr = learning_rate
        self.beta1 = beta1
        self.beta2 = beta2
        self.eps = eps
        self.t = 0
        
        # Inicializar momentos (first e second moment)
        self.m = {}  # First moment (momentum)
        self.v = {}  # Second moment (RMSProp)
        
        # Inicializar para wte e wpe
        self.m['wte'] = np.zeros_like(model.wte)
        self.v['wte'] = np.zeros_like(model.wte)
        self.m['wpe'] = np.zeros_like(model.wpe)
        self.v['wpe'] = np.zeros_like(model.wpe)
        
        # Inicializar para ln_f
        self.m['ln_f_weight'] = np.zeros_like(model.ln_f_weight)
        self.v['ln_f_weight'] = np.zeros_like(model.ln_f_weight)
        if model.ln_f_bias is not None:
            self.m['ln_f_bias'] = np.zeros_like(model.ln_f_bias)
            self.v['ln_f_bias'] = np.zeros_like(model.ln_f_bias)
        
        # Inicializar para blocks
        for i, block in enumerate(model.blocks):
            prefix = f'block_{i}'
            
            # LayerNorm 1
            self.m[f'{prefix}_ln_1_weight'] = np.zeros_like(block.ln_1_weight)
            self.v[f'{prefix}_ln_1_weight'] = np.zeros_like(block.ln_1_weight)
            if block.ln_1_bias is not None:
                self.m[f'{prefix}_ln_1_bias'] = np.zeros_like(block.ln_1_bias)
                self.v[f'{prefix}_ln_1_bias'] = np.zeros_like(block.ln_1_bias)
            
            # Attention
            self.m[f'{prefix}_attn_W'] = np.zeros_like(block.attn.c_attn_w)
            self.v[f'{prefix}_attn_W'] = np.zeros_like(block.attn.c_attn_w)
            self.m[f'{prefix}_attn_proj_W'] = np.zeros_like(block.attn.c_proj_w)
            self.v[f'{prefix}_attn_proj_W'] = np.zeros_like(block.attn.c_proj_w)
            
            # LayerNorm 2
            self.m[f'{prefix}_ln_2_weight'] = np.zeros_like(block.ln_2_weight)
            self.v[f'{prefix}_ln_2_weight'] = np.zeros_like(block.ln_2_weight)
            if block.ln_2_bias is not None:
                self.m[f'{prefix}_ln_2_bias'] = np.zeros_like(block.ln_2_bias)
                self.v[f'{prefix}_ln_2_bias'] = np.zeros_like(block.ln_2_bias)
            
            # MLP
            self.m[f'{prefix}_mlp_W_fc'] = np.zeros_like(block.mlp.c_fc_w)
            self.v[f'{prefix}_mlp_W_fc'] = np.zeros_like(block.mlp.c_fc_w)
            self.m[f'{prefix}_mlp_W_proj'] = np.zeros_like(block.mlp.c_proj_w)
            self.v[f'{prefix}_mlp_W_proj'] = np.zeros_like(block.mlp.c_proj_w)
            if hasattr(block.mlp, 'c_fc_b') and block.mlp.c_fc_b is not None:
                self.m[f'{prefix}_mlp_b_fc'] = np.zeros_like(block.mlp.c_fc_b)
                self.v[f'{prefix}_mlp_b_fc'] = np.zeros_like(block.mlp.c_fc_b)
            if hasattr(block.mlp, 'c_proj_b') and block.mlp.c_proj_b is not None:
                self.m[f'{prefix}_mlp_b_proj'] = np.zeros_like(block.mlp.c_proj_b)
                self.v[f'{prefix}_mlp_b_proj'] = np.zeros_like(block.mlp.c_proj_b)
    
    def step(self, grads: dict):
        """Atualiza todos os parâmetros do modelo usando Adam."""
        self.t += 1
        
        # Atualizar wte
        self._update_param('wte', self.model.wte, grads['wte'])
        
        # Atualizar wpe
        self._update_param('wpe', self.model.wpe, grads['wpe'])
        
        # Atualizar ln_f
        self._update_param('ln_f_weight', self.model.ln_f_weight, grads['ln_f_weight'])
        if 'ln_f_bias' in grads and self.model.ln_f_bias is not None:
            self._update_param('ln_f_bias', self.model.ln_f_bias, grads['ln_f_bias'])
        
        # Atualizar blocks
        for i, block in enumerate(self.model.blocks):
            prefix = f'block_{i}'
            
            # LayerNorm 1
            self._update_param(f'{prefix}_ln_1_weight', block.ln_1_weight, grads[f'{prefix}_ln_1_weight'])
            if f'{prefix}_ln_1_bias' in grads and block.ln_1_bias is not None:
                self._update_param(f'{prefix}_ln_1_bias', block.ln_1_bias, grads[f'{prefix}_ln_1_bias'])
            
            # Attention
            self._update_param(f'{prefix}_attn_W', block.attn.c_attn_w, grads[f'{prefix}_attn_W'])
            self._update_param(f'{prefix}_attn_proj_W', block.attn.c_proj_w, grads[f'{prefix}_attn_proj_W'])
            
            # LayerNorm 2
            self._update_param(f'{prefix}_ln_2_weight', block.ln_2_weight, grads[f'{prefix}_ln_2_weight'])
            if f'{prefix}_ln_2_bias' in grads and block.ln_2_bias is not None:
                self._update_param(f'{prefix}_ln_2_bias', block.ln_2_bias, grads[f'{prefix}_ln_2_bias'])
            
            # MLP
            self._update_param(f'{prefix}_mlp_W_fc', block.mlp.c_fc_w, grads[f'{prefix}_mlp_W_fc'])
            self._update_param(f'{prefix}_mlp_W_proj', block.mlp.c_proj_w, grads[f'{prefix}_mlp_W_proj'])
            if f'{prefix}_mlp_b_fc' in grads and hasattr(block.mlp, 'c_fc_b') and block.mlp.c_fc_b is not None:
                self._update_param(f'{prefix}_mlp_b_fc', block.mlp.c_fc_b, grads[f'{prefix}_mlp_b_fc'])
            if f'{prefix}_mlp_b_proj' in grads and hasattr(block.mlp, 'c_proj_b') and block.mlp.c_proj_b is not None:
                self._update_param(f'{prefix}_mlp_b_proj', block.mlp.c_proj_b, grads[f'{prefix}_mlp_b_proj'])
    
    def _update_param(self, name: str, param: np.ndarray, grad: np.ndarray):
        """Atualiza um parâmetro específico usando Adam."""
        # Update biased first moment estimate
        self.m[name] = self.beta1 * self.m[name] + (1 - self.beta1) * grad
        
        # Update biased second raw moment estimate
        self.v[name] = self.beta2 * self.v[name] + (1 - self.beta2) * (grad ** 2)
        
        # Compute bias-corrected first moment estimate
        m_hat = self.m[name] / (1 - self.beta1 ** self.t)
        
        # Compute bias-corrected second raw moment estimate
        v_hat = self.v[name] / (1 - self.beta2 ** self.t)
        
        # Update parameters
        param -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)


def generate_learnable_data(vocab_size: int, B: int, T: int, pattern_strength: float = 0.7):
    """Gera dados com padrão aprendível."""
    idx = np.zeros((B, T), dtype=np.int32)
    targets = np.zeros((B, T), dtype=np.int32)
    
    for b in range(B):
        idx[b, 0] = np.random.randint(0, vocab_size)
        
        for t in range(1, T):
            if np.random.rand() < pattern_strength:
                idx[b, t] = idx[b, t-1]
            else:
                idx[b, t] = np.random.randint(0, vocab_size)
        
        targets[b, :-1] = idx[b, 1:]
        targets[b, -1] = np.random.randint(0, vocab_size)
    
    return idx, targets


def test_adam_vs_sgd():
    """Compara Adam vs SGD."""
    print("\n" + "=" * 80)
    print("TESTE: Adam vs SGD")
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
    
    print(f"\nConfiguração:")
    print(f"  vocab_size: {config.vocab_size}")
    print(f"  n_layer: {config.n_layer}")
    print(f"  n_head: {config.n_head}")
    print(f"  n_embd: {config.n_embd}")
    print(f"  Parametros: {NanoGPT(config).get_num_params() / 1e6:.3f}M")
    
    # Dados
    B, T = 4, 16
    np.random.seed(42)
    idx, targets = generate_learnable_data(config.vocab_size, B, T, pattern_strength=0.7)
    
    print(f"\nDados:")
    print(f"  Batch size: {B}")
    print(f"  Sequence length: {T}")
    print(f"  Pattern strength: 0.7")
    
    # Testar SGD
    print(f"\n{'='*80}")
    print("TESTE 1: SGD (lr=0.01)")
    print("="*80)
    
    from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_training import SimpleSGD
    
    model_sgd = NanoGPT(config)
    optimizer_sgd = SimpleSGD(model_sgd, learning_rate=0.01)
    
    losses_sgd = []
    n_epochs = 100
    
    t0 = time.perf_counter()
    for epoch in range(n_epochs):
        logits, loss, hidden_states = nano_gpt_forward_with_cache(model_sgd, idx, targets)
        _, grad_logits = compute_loss_and_grad(logits, targets)
        grads = nano_gpt_backward(model_sgd, grad_logits, hidden_states)
        optimizer_sgd.step(grads)
        losses_sgd.append(loss)
    t1 = time.perf_counter()
    time_sgd = t1 - t0
    
    print(f"Loss inicial: {losses_sgd[0]:.4f}")
    print(f"Loss final: {losses_sgd[-1]:.4f}")
    print(f"Redução: {(losses_sgd[0] - losses_sgd[-1]) / losses_sgd[0] * 100:.2f}%")
    print(f"Tempo total: {time_sgd:.2f}s")
    
    # Testar Adam
    print(f"\n{'='*80}")
    print("TESTE 2: Adam (lr=0.001)")
    print("="*80)
    
    model_adam = NanoGPT(config)
    optimizer_adam = Adam(model_adam, learning_rate=0.001)
    
    losses_adam = []
    
    t0 = time.perf_counter()
    for epoch in range(n_epochs):
        logits, loss, hidden_states = nano_gpt_forward_with_cache(model_adam, idx, targets)
        _, grad_logits = compute_loss_and_grad(logits, targets)
        grads = nano_gpt_backward(model_adam, grad_logits, hidden_states)
        optimizer_adam.step(grads)
        losses_adam.append(loss)
    t1 = time.perf_counter()
    time_adam = t1 - t0
    
    print(f"Loss inicial: {losses_adam[0]:.4f}")
    print(f"Loss final: {losses_adam[-1]:.4f}")
    print(f"Redução: {(losses_adam[0] - losses_adam[-1]) / losses_adam[0] * 100:.2f}%")
    print(f"Tempo total: {time_adam:.2f}s")
    
    # Comparação
    print(f"\n{'='*80}")
    print("COMPARACAO")
    print("="*80)
    
    reduction_sgd = (losses_sgd[0] - losses_sgd[-1]) / losses_sgd[0] * 100
    reduction_adam = (losses_adam[0] - losses_adam[-1]) / losses_adam[0] * 100
    
    print(f"\n{'Otimizador':<15} {'Loss Final':<15} {'Redução':<15} {'Tempo':<15}")
    print("-" * 60)
    print(f"{'SGD':<15} {losses_sgd[-1]:<15.4f} {reduction_sgd:<15.2f}% {time_sgd:<15.2f}s")
    print(f"{'Adam':<15} {losses_adam[-1]:<15.4f} {reduction_adam:<15.2f}% {time_adam:<15.2f}s")
    
    # Análise
    print(f"\n{'='*80}")
    print("ANALISE")
    print("="*80)
    
    if losses_adam[-1] < losses_sgd[-1]:
        improvement = (losses_sgd[-1] - losses_adam[-1]) / losses_sgd[-1] * 100
        print(f"\n[x] Adam alcançou loss {improvement:.2f}% menor que SGD")
    else:
        degradation = (losses_adam[-1] - losses_sgd[-1]) / losses_sgd[-1] * 100
        print(f"\n[!] Adam alcançou loss {degradation:.2f}% maior que SGD")
        print(f"    Possível causa: learning rate muito alto/baixo")
    
    # RAM
    ram_peak = get_ram_mb()
    print(f"\nRAM peak: {ram_peak:.1f} MB")
    
    print(f"\n{'='*80}")
    print("CONCLUSAO")
    print("="*80)
    
    if losses_adam[-1] < losses_sgd[-1]:
        print(f"\n[x] Adam é mais eficiente que SGD")
        print(f"[x] Próximo passo: ajustar learning rate do Adam")
    else:
        print(f"\n[!] Adam não superou SGD nesta configuração")
        print(f"[!] Tentar diferentes learning rates")
    
    print("="*80 + "\n")


if __name__ == "__main__":
    test_adam_vs_sgd()
