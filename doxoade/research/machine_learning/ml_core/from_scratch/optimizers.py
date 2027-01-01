# doxoade/research/machine_learning/ml_core/from_scratch/optimizers.py
"""
Otimizadores para NanoGPT em NumPy puro.

Implementacoes:
  - Adam: Adaptive Moment Estimation (Kingma & Ba, 2014)
  - AdamW: Adam com Weight Decay desacoplado (Loshchilov & Hutter, 2017)

Diferenca chave:
  - Adam: weight_decay e misturado com momentum adaptativo (regularizacao inconsistente)
  - AdamW: weight_decay e aplicado diretamente aos pesos (regularizacao correta)

No nanoGPT original, weight_decay e aplicado APENAS aos parametros 2D (matrizes),
nao aos biases e layernorms. Isso e uma pratica padrao.

Autor: Dionisio (Lab ML)
Data: 2026-12-31
"""
import numpy as np
from typing import Dict, Set, Optional


class Adam:
    """Adam Optimizer (baseline)."""
    
    def __init__(self, learning_rate: float = 0.001, 
                 beta1: float = 0.9, beta2: float = 0.999, 
                 eps: float = 1e-8, weight_decay: float = 0.0):
        self.lr = learning_rate
        self.beta1 = beta1
        self.beta2 = beta2
        self.eps = eps
        self.weight_decay = weight_decay
        self.t = 0
        
        # Momentos (inicializados preguicosamente)
        self.m: Dict[str, np.ndarray] = {}
        self.v: Dict[str, np.ndarray] = {}
    
    def _ensure_moments(self, name: str, param: np.ndarray):
        """Inicializa momentos se ainda nao existem."""
        if name not in self.m:
            self.m[name] = np.zeros_like(param)
            self.v[name] = np.zeros_like(param)
    
    def step(self, params: Dict[str, np.ndarray], grads: Dict[str, np.ndarray]):
        """
        Atualiza parametros usando Adam.
        
        Args:
            params: dict {name: param_array}
            grads: dict {name: grad_array}
        """
        self.t += 1
        
        for name in grads:
            if name not in params:
                continue
            
            param = params[name]
            grad = grads[name]
            
            self._ensure_moments(name, param)
            
            # Adam classico: weight_decay e aplicado ao gradiente
            if self.weight_decay > 0:
                grad = grad + self.weight_decay * param
            
            # Update moments
            self.m[name] = self.beta1 * self.m[name] + (1 - self.beta1) * grad
            self.v[name] = self.beta2 * self.v[name] + (1 - self.beta2) * (grad ** 2)
            
            # Bias correction
            m_hat = self.m[name] / (1 - self.beta1 ** self.t)
            v_hat = self.v[name] / (1 - self.beta2 ** self.t)
            
            # Update parameters
            params[name] -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)


class AdamW:
    """
    AdamW Optimizer (Adam com Weight Decay desacoplado).
    
    Diferenca do Adam:
      - Adam: grad = grad + weight_decay * param (weight decay misturado com momentum)
      - AdamW: param = param - lr * weight_decay * param (weight decay aplicado diretamente)
    
    Beneficios:
      - Regularizacao mais consistente
      - Melhor generalizacao
      - Padrao no nanoGPT e em modelos modernos
    
    No nanoGPT, weight_decay e aplicado APENAS aos parametros 2D (matrizes),
    nao aos biases e layernorms.
    """
    
    def __init__(self, learning_rate: float = 0.001, 
                 beta1: float = 0.9, beta2: float = 0.999, 
                 eps: float = 1e-8, weight_decay: float = 0.1,
                 decay_2d_only: bool = True):
        """
        Args:
            learning_rate: taxa de aprendizado maxima
            beta1: coeficiente do first moment (momentum)
            beta2: coeficiente do second moment (RMSProp)
            eps: estabilidade numerica
            weight_decay: coeficiente de regularizacao L2
            decay_2d_only: se True, aplica weight_decay apenas a parametros 2D (matrizes)
        """
        self.lr = learning_rate
        self.beta1 = beta1
        self.beta2 = beta2
        self.eps = eps
        self.weight_decay = weight_decay
        self.decay_2d_only = decay_2d_only
        self.t = 0
        
        self.m: Dict[str, np.ndarray] = {}
        self.v: Dict[str, np.ndarray] = {}
    
    def _ensure_moments(self, name: str, param: np.ndarray):
        """Inicializa momentos se ainda nao existem."""
        if name not in self.m:
            self.m[name] = np.zeros_like(param)
            self.v[name] = np.zeros_like(param)
    
    def _should_decay(self, name: str, param: np.ndarray) -> bool:
        """Determina se o parametro deve receber weight decay."""
        if self.weight_decay == 0:
            return False
        if not self.decay_2d_only:
            return True
        # Aplicar apenas a parametros 2D (matrizes de pesos)
        return param.ndim >= 2
    
    def step(self, params: Dict[str, np.ndarray], grads: Dict[str, np.ndarray]):
        """
        Atualiza parametros usando AdamW.
        
        Args:
            params: dict {name: param_array}
            grads: dict {name: grad_array}
        """
        self.t += 1
        
        for name in grads:
            if name not in params:
                continue
            
            param = params[name]
            grad = grads[name]
            
            self._ensure_moments(name, param)
            
            # Update moments (sem weight_decay no gradiente)
            self.m[name] = self.beta1 * self.m[name] + (1 - self.beta1) * grad
            self.v[name] = self.beta2 * self.v[name] + (1 - self.beta2) * (grad ** 2)
            
            # Bias correction
            m_hat = self.m[name] / (1 - self.beta1 ** self.t)
            v_hat = self.v[name] / (1 - self.beta2 ** self.t)
            
            # Update parameters com Adam
            params[name] -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
            
            # AdamW: weight_decay aplicado DIRETAMENTE aos pesos (apos Adam)
            # APENAS para parametros 2D
            if self._should_decay(name, params[name]):
                params[name] -= self.lr * self.weight_decay * params[name]
    
    def get_stats(self) -> Dict:
        """Retorna estatisticas do otimizador."""
        n_decay = sum(1 for name in self.m if self._should_decay(name, self.m[name]))
        n_no_decay = len(self.m) - n_decay
        return {
            't': self.t,
            'n_decay_params': n_decay,
            'n_no_decay_params': n_no_decay,
            'weight_decay': self.weight_decay,
        }


# ============================================================================
# TESTE
# ============================================================================

def test_adam_vs_adamw():
    """Testa a diferenca entre Adam e AdamW."""
    print("\n" + "=" * 80)
    print("TESTE: Adam vs AdamW (Weight Decay)")
    print("=" * 80)
    
    # Parametros sinteticos
    np.random.seed(42)
    params = {
        'W1': np.random.randn(32, 64).astype(np.float64) * 0.1,   # 2D - deve ter decay
        'W2': np.random.randn(64, 32).astype(np.float64) * 0.1,   # 2D - deve ter decay
        'b1': np.random.randn(64).astype(np.float64) * 0.1,       # 1D - sem decay no AdamW
        'b2': np.random.randn(32).astype(np.float64) * 0.1,       # 1D - sem decay no AdamW
    }
    
    # Gradientes (simulados)
    grads = {
        'W1': np.random.randn(32, 64).astype(np.float64) * 0.01,
        'W2': np.random.randn(64, 32).astype(np.float64) * 0.01,
        'b1': np.random.randn(64).astype(np.float64) * 0.01,
        'b2': np.random.randn(32).astype(np.float64) * 0.01,
    }
    
    # Salvar pesos originais
    orig_params = {k: v.copy() for k, v in params.items()}
    
    # Teste 1: Adam com weight_decay=0.1 (aplica a TODOS)
    params_adam = {k: v.copy() for k, v in orig_params.items()}
    adam = Adam(learning_rate=0.01, weight_decay=0.1)
    
    for _ in range(100):
        adam.step(params_adam, grads)
    
    # Teste 2: AdamW com weight_decay=0.1 (aplica APENAS a 2D)
    params_adamw = {k: v.copy() for k, v in orig_params.items()}
    adamw = AdamW(learning_rate=0.01, weight_decay=0.1, decay_2d_only=True)
    
    for _ in range(100):
        adamw.step(params_adamw, grads)
    
    # Teste 3: AdamW com weight_decay=0 (baseline, sem weight_decay)
    params_adamw_no_decay = {k: v.copy() for k, v in orig_params.items()}
    adamw_no_decay = AdamW(learning_rate=0.01, weight_decay=0.0, decay_2d_only=True)
    
    for _ in range(100):
        adamw_no_decay.step(params_adamw_no_decay, grads)
    
    # Comparar
    print(f"\nDiferenca nos pesos apos 100 steps:")
    print(f"{'Param':<10} {'Adam (wd=0.1)':<15} {'AdamW (wd=0.1)':<15} {'AdamW (wd=0)':<15}")
    print("-" * 70)
    
    for name in params:
        norm_adam = np.linalg.norm(params_adam[name] - orig_params[name])
        norm_adamw = np.linalg.norm(params_adamw[name] - orig_params[name])
        norm_adamw_no_decay = np.linalg.norm(params_adamw_no_decay[name] - orig_params[name])
        print(f"{name:<10} {norm_adam:<15.4f} {norm_adamw:<15.4f} {norm_adamw_no_decay:<15.4f}")
    
    # Verificar comportamento correto
    print(f"\nVerificacao de comportamento:")
    all_ok = True
    
    # 1. Biases 1D: AdamW com weight_decay deve ser IGUAL a AdamW sem weight_decay
    for name in ['b1', 'b2']:
        diff = np.linalg.norm(params_adamw[name] - params_adamw_no_decay[name])
        status = '[OK]' if diff < 1e-6 else '[ERRO]'
        print(f"  {name} (AdamW wd=0.1 vs AdamW wd=0): diferenca = {diff:.6f} {status}")
        if diff >= 1e-6:
            all_ok = False
            print(f"    -> AdamW esta aplicando weight_decay a bias 1D (INCORRETO)")
    
    # 2. Matrizes 2D: AdamW com weight_decay deve ser DIFERENTE de AdamW sem weight_decay
    for name in ['W1', 'W2']:
        diff = np.linalg.norm(params_adamw[name] - params_adamw_no_decay[name])
        status = '[OK]' if diff > 1e-6 else '[ERRO]'
        print(f"  {name} (AdamW wd=0.1 vs AdamW wd=0): diferenca = {diff:.6f} {status}")
        if diff < 1e-6:
            all_ok = False
            print(f"    -> AdamW nao esta aplicando weight_decay a matriz 2D (INCORRETO)")
    
    # 3. Biases 1D: Adam com weight_decay deve ser DIFERENTE de AdamW com weight_decay
    for name in ['b1', 'b2']:
        diff = np.linalg.norm(params_adam[name] - params_adamw[name])
        status = '[OK]' if diff > 1e-6 else '[ERRO]'
        print(f"  {name} (Adam wd=0.1 vs AdamW wd=0.1): diferenca = {diff:.6f} {status}")
        if diff < 1e-6:
            all_ok = False
            print(f"    -> Adam e AdamW estao tratando bias 1D igual (INCORRETO)")
    
    # Estatisticas do AdamW
    stats = adamw.get_stats()
    print(f"\nEstatisticas do AdamW:")
    print(f"  Parametros com weight_decay: {stats['n_decay_params']}")
    print(f"  Parametros sem weight_decay: {stats['n_no_decay_params']}")
    print(f"  Weight decay: {stats['weight_decay']}")
    
    print("\n" + "=" * 80)
    print("CONCLUSAO")
    print("=" * 80)
    
    if all_ok:
        print("\n[x] AdamW aplica weight_decay apenas a parametros 2D (matrizes)")
        print("[x] Adam aplica weight_decay a todos os parametros (incluindo biases)")
        print("[x] AdamW e o padrao no nanoGPT e modelos modernos")
        print("[x] Comportamento correto validado!")
    else:
        print("\n[ERRO] Comportamento incorreto detectado!")
        print("[ERRO] Investigar implementacao")
    
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_adam_vs_adamw()
