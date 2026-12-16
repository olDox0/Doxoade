# doxoade/research/machine_learning/ml_core/from_scratch/micrograd/engine.py
"""
Motor de Autodiferenciação Atômica (micrograd).
Objetivo: Implementar backpropagation atômico em Python puro.
Origem: Inspirado em micrograd do Andrej Karpathy (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import math
from typing import Union, Tuple

# CORREÇÃO: Removido "from nn import MLP" — causava import circular
# engine.py é a base; nn.py usa engine.py, não o contrário

class Value:
    """
    Wrapper around scalar with gradient tracking.
    Cada Value armazena:
    - data: valor escalar
    - grad: gradiente (inicializado em 0.0)
    - _prev: conjunto de Values pais (para backward pass)
    - _op: operação que criou este Value (para debug)
    - _backward: função de backward pass específica da operação
    """
    
    def __init__(self, data: float, _children: Tuple['Value', ...] = (), _op: str = '', label: str = ''):
        self.data = float(data)
        self.grad = 0.0
        self._backward = lambda: None
        self._prev = set(_children)
        self._op = _op
        self.label = label
    
    def __repr__(self):
        return f"Value(data={self.data:.4f}, grad={self.grad:.4f})"
    
    def __add__(self, other: Union['Value', float]) -> 'Value':
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), '+')
        
        def _backward():
            self.grad += 1.0 * out.grad
            other.grad += 1.0 * out.grad
        out._backward = _backward
        
        return out
    
    def __radd__(self, other: Union['Value', float]) -> 'Value':
        return self + other
    
    def __mul__(self, other: Union['Value', float]) -> 'Value':
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), '*')
        
        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        
        return out
    
    def __rmul__(self, other: Union['Value', float]) -> 'Value':
        return self * other
    
    def __pow__(self, other: Union[int, float]) -> 'Value':
        assert isinstance(other, (int, float)), "only supporting int/float powers for now"
        out = Value(self.data ** other, (self,), f'**{other}')
        
        def _backward():
            self.grad += (other * self.data ** (other - 1)) * out.grad
        out._backward = _backward
        
        return out
    
    def __truediv__(self, other: Union['Value', float]) -> 'Value':
        return self * (other ** -1)
    
    def __neg__(self) -> 'Value':
        return self * -1
    
    def __sub__(self, other: Union['Value', float]) -> 'Value':
        return self + (-other)
    
    def __rsub__(self, other: Union['Value', float]) -> 'Value':
        return (-self) + other
    
    def relu(self) -> 'Value':
        out = Value(0 if self.data < 0 else self.data, (self,), 'ReLU')
        
        def _backward():
            self.grad += (out.data > 0) * out.grad
        out._backward = _backward
        
        return out
    
    def exp(self) -> 'Value':
        out = Value(math.exp(self.data), (self,), 'exp')
        
        def _backward():
            self.grad += out.data * out.grad
        out._backward = _backward
        
        return out
    
    def log(self) -> 'Value':
        assert self.data > 0, "log only defined for positive values"
        out = Value(math.log(self.data), (self,), 'log')
        
        def _backward():
            self.grad += (1 / self.data) * out.grad
        out._backward = _backward
        
        return out
    
    def tanh(self) -> 'Value':
        out = Value(math.tanh(self.data), (self,), 'tanh')
        
        def _backward():
            self.grad += (1 - out.data ** 2) * out.grad
        out._backward = _backward
        
        return out
    
    def backward(self):
        """
        Backpropagation: calcula gradientes de todos os nós no grafo.
        Usa topological sort para garantir que gradientes sejam calculados na ordem correta.
        """
        topo = []
        visited = set()
        
        def build_topo(v):
            if v not in visited:
                visited.add(v)
                for child in v._prev:
                    build_topo(child)
                topo.append(v)
        
        build_topo(self)
        
        self.grad = 1.0
        for v in reversed(topo):
            v._backward()


# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# CORREÇÃO: engine.py testa APENAS Value (autodiff)
# Testes de MLP ficam em nn.py
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do micrograd engine...")
    
    # ==========================================
    # TESTE 1: Operações básicas
    # ==========================================
    print("\n[TESTE 1] Operações básicas (+, -, *, /)")
    try:
        a = Value(2.0, label='a')
        b = Value(3.0, label='b')
        c = a + b
        d = a * b
        e = a - b
        f = a / b
        
        assert abs(c.data - 5.0) < 1e-6, f"[ER] a+b = {c.data}, esperado 5.0"
        assert abs(d.data - 6.0) < 1e-6, f"[ER] a*b = {d.data}, esperado 6.0"
        assert abs(e.data - (-1.0)) < 1e-6, f"[ER] a-b = {e.data}, esperado -1.0"
        assert abs(f.data - (2.0/3.0)) < 1e-6, f"[ER] a/b = {f.data}, esperado 0.6667"
        
        print(f"  a+b = {c.data:.4f}")
        print(f"  a*b = {d.data:.4f}")
        print(f"  a-b = {e.data:.4f}")
        print(f"  a/b = {f.data:.4f}")
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 2: Backward pass simples
    # ==========================================
    print("\n[TESTE 2] Backward pass (gradientes)")
    try:
        x = Value(3.0, label='x')
        y = x * x + 2 * x + 1  # y = x² + 2x + 1 = (x+1)²
        y.backward()
        
        # dy/dx = 2x + 2 = 2*3 + 2 = 8
        expected_grad = 8.0
        assert abs(x.grad - expected_grad) < 1e-6, f"[ER] dy/dx = {x.grad}, esperado {expected_grad}"
        
        print(f"  y = x² + 2x + 1 = {y.data:.4f}")
        print(f"  dy/dx = {x.grad:.4f} (esperado {expected_grad})")
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    
    # ==========================================
    # TESTE 3: Funções não-lineares (ReLU, tanh, exp)
    # ==========================================
    print("\n[TESTE 3] Funções não-lineares (ReLU, tanh, exp)")
    try:
        # ReLU
        x = Value(2.0, label='x')
        r = x.relu()
        r.backward()
        relu_grad = x.grad
        print(f"  ReLU(2) = {r.data:.4f}, dReLU/dx = {relu_grad:.4f} (esperado 1.0)")
        assert abs(r.data - 2.0) < 1e-6, f"[ER] ReLU(2) = {r.data}, esperado 2.0"
        assert abs(relu_grad - 1.0) < 1e-6, f"[ER] dReLU/dx = {relu_grad}, esperado 1.0"
        
        # tanh
        x = Value(2.0, label='x')
        t = x.tanh()
        t.backward()
        tanh_grad = x.grad
        expected_tanh = math.tanh(2.0)
        expected_grad_tanh = 1 - expected_tanh ** 2
        print(f"  tanh(2) = {t.data:.4f}, dtanh/dx = {tanh_grad:.4f} (esperado {expected_grad_tanh:.4f})")
        assert abs(t.data - expected_tanh) < 1e-6, f"[ER] tanh(2) = {t.data}, esperado {expected_tanh}"
        assert abs(tanh_grad - expected_grad_tanh) < 1e-6, f"[ER] dtanh/dx = {tanh_grad}, esperado {expected_grad_tanh}"
        
        # exp
        x = Value(2.0, label='x')
        e = x.exp()
        e.backward()
        exp_grad = x.grad
        expected_exp = math.exp(2.0)
        print(f"  exp(2) = {e.data:.4f}, dexp/dx = {exp_grad:.4f} (esperado {expected_exp:.4f})")
        assert abs(e.data - expected_exp) < 1e-6, f"[ER] exp(2) = {e.data}, esperado {expected_exp}"
        assert abs(exp_grad - expected_exp) < 1e-6, f"[ER] dexp/dx = {exp_grad}, esperado {expected_exp}"
        
        print("[OK] Teste 3 passou")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[INFO] Todos os testes inline concluídos.")
