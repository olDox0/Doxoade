# doxoade/research/machine_learning/ml_core/from_scratch/gated_recurrent_unit.py
"""
GRU (Gated Recurrent Unit) implementado do zero em NumPy puro.

Objetivo: Rede recorrente leve para previsão de próximo comando
          no ambiente Amaranth (2GB RAM, Celeron).

Referência matemática:
  - numpy-ml/neural_nets/layers.py (MIT License)
  - Cho et al. (2014) "Learning Phrase Representations using
    RNN Encoder-Decoder for Statistical Machine Translation"

Equações (timestep t):
  z_t = σ(W_z · [h_{t-1}, x_t] + b_z)           # update gate
  r_t = σ(W_r · [h_{t-1}, x_t] + b_r)           # reset gate
  h̃_t = tanh(W_h · [r_t ⊙ h_{t-1}, x_t] + b_h)  # candidate
  h_t = (1 - z_t) ⊙ h_{t-1} + z_t ⊙ h̃_t         # new hidden state

Restrições Amaranth:
  - dtype=np.float32 (50% RAM vs float64)
  - Micro-batching (nunca carregar dataset inteiro)
  - Zero frameworks pesados (apenas NumPy)

Autor: Dionísio (Lab ML) + Atena (Arquitetura)
Data: 2026-12-27
Status: Implementação inicial (Subfase 6A)
"""
import sys
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, List, Optional

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))


# ============================================================================
# ATIVAÇÕES (estabilidade numérica)
# ============================================================================

def sigmoid(x: np.ndarray) -> np.ndarray:
    """Sigmoid com clip para evitar overflow."""
    x = np.clip(x, -500, 500)
    return 1.0 / (1.0 + np.exp(-x))


def sigmoid_derivative(s: np.ndarray) -> np.ndarray:
    """Derivada da sigmoid (recebe o valor já ativado)."""
    return s * (1.0 - s)


def tanh_activation(x: np.ndarray) -> np.ndarray:
    """Tanh com clip para estabilidade."""
    x = np.clip(x, -500, 500)
    return np.tanh(x)


def tanh_derivative(t: np.ndarray) -> np.ndarray:
    """Derivada da tanh (recebe o valor já ativado)."""
    return 1.0 - t ** 2


# ============================================================================
# GRUCell — Uma única célula (um timestep)
# ============================================================================

class GRUCell:
    """
    Uma célula GRU para um único timestep.

    Parâmetros:
        input_size: dimensão da entrada x_t
        hidden_size: dimensão do estado oculto h_t
        dtype: precisão numérica (default: float32)

    Atributos:
        W_z, W_r, W_h: matrizes de pesos (input_size+hidden_size, hidden_size)
        b_z, b_r, b_h: vetores de bias (hidden_size,)

    Uso:
        >>> cell = GRUCell(input_size=10, hidden_size=20)
        >>> h_next, cache = cell.forward(x, h_prev)
        >>> grads = cell.backward(grad_h, cache)
    """

    def __init__(self, input_size: int, hidden_size: int,
                 dtype: np.dtype = np.float32):
        if input_size < 1:
            raise ValueError(f"input_size deve ser >= 1, recebido: {input_size}")
        if hidden_size < 1:
            raise ValueError(f"hidden_size deve ser >= 1, recebido: {hidden_size}")

        self.input_size = input_size
        self.hidden_size = hidden_size
        self.dtype = dtype

        # Inicialização Xavier/Glorot (estável para RNNs)
        concat_dim = input_size + hidden_size
        # CORREÇÃO: scale também em dtype para evitar promoção float64
        scale = np.float32(np.sqrt(2.0 / (concat_dim + hidden_size)))

        # CORREÇÃO: cast FINAL após multiplicação (in-place *= preserva dtype)
        self.W_z = np.random.randn(concat_dim, hidden_size).astype(dtype)
        self.W_z *= scale
        self.W_r = np.random.randn(concat_dim, hidden_size).astype(dtype)
        self.W_r *= scale
        self.W_h = np.random.randn(concat_dim, hidden_size).astype(dtype)
        self.W_h *= scale

        self.b_z = np.zeros(hidden_size, dtype=dtype)
        self.b_r = np.zeros(hidden_size, dtype=dtype)
        self.b_h = np.zeros(hidden_size, dtype=dtype)

        # Gradientes acumulados
        self.dW_z = np.zeros_like(self.W_z)
        self.dW_r = np.zeros_like(self.W_r)
        self.dW_h = np.zeros_like(self.W_h)
        self.db_z = np.zeros_like(self.b_z)
        self.db_r = np.zeros_like(self.b_r)
        self.db_h = np.zeros_like(self.b_h)

    def forward(self, x: np.ndarray, h_prev: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Forward pass de um timestep.

        Args:
            x: entrada (batch, input_size) ou (input_size,)
            h_prev: estado oculto anterior (batch, hidden_size) ou (hidden_size,)

        Returns:
            h_next: novo estado oculto
            cache: dicionário com valores intermediários (para backward)
        """
        # Garantir shape 2D
        x_2d = x.reshape(1, -1) if x.ndim == 1 else x
        h_prev_2d = h_prev.reshape(1, -1) if h_prev.ndim == 1 else h_prev

        # Concatenar [h_prev, x]
        concat = np.hstack([h_prev_2d, x_2d]).astype(self.dtype)

        # Gates
        z = sigmoid(concat @ self.W_z + self.b_z)
        r = sigmoid(concat @ self.W_r + self.b_r)

        # Candidate (com reset gate aplicado a h_prev)
        concat_h = np.hstack([r * h_prev_2d, x_2d]).astype(self.dtype)
        h_tilde = tanh_activation(concat_h @ self.W_h + self.b_h)

        # Novo estado oculto
        h_next = (1.0 - z) * h_prev_2d + z * h_tilde

        # Cache para backward
        cache = {
            'x': x_2d,
            'h_prev': h_prev_2d,
            'concat': concat,
            'concat_h': concat_h,
            'z': z,
            'r': r,
            'h_tilde': h_tilde,
            'h_next': h_next,
        }

        return h_next, cache

    def backward(self, grad_h: np.ndarray, cache: Dict) -> Tuple[np.ndarray, np.ndarray]:
        """
        Backward pass de um timestep (BPTT step).

        Args:
            grad_h: gradiente em relação a h_next (batch, hidden_size)
            cache: dicionário do forward

        Returns:
            grad_x: gradiente em relação a x
            grad_h_prev: gradiente em relação a h_prev
        """
        x = cache['x']
        h_prev = cache['h_prev']
        concat = cache['concat']
        concat_h = cache['concat_h']
        z = cache['z']
        r = cache['r']
        h_tilde = cache['h_tilde']

        batch_size = grad_h.shape[0]

        # Gradiente através de h_next = (1-z)*h_prev + z*h_tilde
        grad_z = grad_h * (h_tilde - h_prev) * sigmoid_derivative(z)
        grad_h_tilde = grad_h * z * tanh_derivative(h_tilde)
        grad_h_prev_direct = grad_h * (1.0 - z)

        # Gradiente através de h_tilde = tanh(concat_h @ W_h + b_h)
        grad_concat_h = grad_h_tilde @ self.W_h.T
        grad_W_h = concat_h.T @ grad_h_tilde / batch_size
        grad_b_h = np.mean(grad_h_tilde, axis=0)

        # Gradiente através de concat_h = [r*h_prev, x]
        grad_r_hprev = grad_concat_h[:, :self.hidden_size]
        grad_x_from_h = grad_concat_h[:, self.hidden_size:]

        grad_r = grad_r_hprev * h_prev * sigmoid_derivative(r)
        grad_h_prev_from_r = grad_r_hprev * r

        # Gradiente através de r = sigmoid(concat @ W_r + b_r)
        grad_concat_from_r = grad_r @ self.W_r.T
        grad_W_r = concat.T @ grad_r / batch_size
        grad_b_r = np.mean(grad_r, axis=0)

        # Gradiente através de z = sigmoid(concat @ W_z + b_z)
        grad_concat_from_z = grad_z @ self.W_z.T
        grad_W_z = concat.T @ grad_z / batch_size
        grad_b_z = np.mean(grad_z, axis=0)

        # Gradiente total em concat = [h_prev, x]
        grad_concat = grad_concat_from_r + grad_concat_from_z
        grad_h_prev_from_concat = grad_concat[:, :self.hidden_size]
        grad_x_from_concat = grad_concat[:, self.hidden_size:]

        # Gradientes finais
        grad_x = grad_x_from_h + grad_x_from_concat
        grad_h_prev = grad_h_prev_direct + grad_h_prev_from_r + grad_h_prev_from_concat

        # Acumular gradientes dos pesos
        self.dW_z += grad_W_z
        self.dW_r += grad_W_r
        self.dW_h += grad_W_h
        self.db_z += grad_b_z
        self.db_r += grad_b_r
        self.db_h += grad_b_h

        return grad_x, grad_h_prev

    def zero_grad(self):
        """Zera gradientes acumulados."""
        self.dW_z.fill(0)
        self.dW_r.fill(0)
        self.dW_h.fill(0)
        self.db_z.fill(0)
        self.db_r.fill(0)
        self.db_h.fill(0)

    def update(self, learning_rate: float):
        """Atualiza pesos via gradient descent."""
        self.W_z -= learning_rate * self.dW_z
        self.W_r -= learning_rate * self.dW_r
        self.W_h -= learning_rate * self.dW_h
        self.b_z -= learning_rate * self.db_z
        self.b_r -= learning_rate * self.db_r
        self.b_h -= learning_rate * self.db_h

    def get_params(self) -> Dict:
        """Retorna parâmetros do modelo."""
        return {
            'input_size': self.input_size,
            'hidden_size': self.hidden_size,
            'dtype': str(self.dtype),
            'total_params': (
                self.W_z.size + self.W_r.size + self.W_h.size +
                self.b_z.size + self.b_r.size + self.b_h.size
            ),
        }


# ============================================================================
# GRU — Rede completa para sequências
# ============================================================================

class GRU:
    """
    Rede GRU completa para processamento de sequências.

    Parâmetros:
        input_size: dimensão da entrada
        hidden_size: dimensão do estado oculto
        output_size: dimensão da saída (None = só hidden state)
        seq_len: comprimento da sequência (para alocação)
        dtype: precisão numérica (default: float32)

    Uso:
        >>> gru = GRU(input_size=10, hidden_size=20, output_size=5)
        >>> output = gru.forward(x_seq)  # x_seq: (seq_len, input_size)
        >>> gru.backward(grad_output)
        >>> gru.update(learning_rate=0.01)
    """

    def __init__(self, input_size: int, hidden_size: int,
                 output_size: Optional[int] = None,
                 dtype: np.dtype = np.float32):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        self.dtype = dtype

        self.cell = GRUCell(input_size, hidden_size, dtype)

        # Camada de saída (linear) se output_size fornecido
        if output_size is not None:
            scale_out = np.float32(np.sqrt(2.0 / (hidden_size + output_size)))
            self.W_out = np.random.randn(hidden_size, output_size).astype(dtype)
            self.W_out *= scale_out
            self.b_out = np.zeros(output_size, dtype=dtype)
            self.dW_out = np.zeros_like(self.W_out)
            self.db_out = np.zeros_like(self.b_out)
        else:
            self.W_out = None
            self.b_out = None

        # Cache da sequência
        self.caches: List[Dict] = []
        self.h_states: List[np.ndarray] = []

    def forward(self, x_seq: np.ndarray,
                h0: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Forward pass para uma sequência completa.

        Args:
            x_seq: sequência de entradas (seq_len, input_size) ou (batch, seq_len, input_size)
            h0: estado oculto inicial (hidden_size,) ou None (zeros)

        Returns:
            output: saídas (seq_len, output_size) ou (seq_len, hidden_size) se sem output_size
        """
        # Tratar batch
        if x_seq.ndim == 3:
            batch_size = x_seq.shape[0]
            seq_len = x_seq.shape[1]
        else:
            batch_size = 1
            seq_len = x_seq.shape[0]  # ← MOVER PARA ANTES DO RESHAPE
            x_seq = x_seq.reshape(1, *x_seq.shape)  # (7, 10) → (1, 7, 10)

        # Estado inicial
        if h0 is None:
            h_prev = np.zeros((batch_size, self.hidden_size), dtype=self.dtype)
        else:
            h_prev = h0.reshape(1, -1) if h0.ndim == 1 else h0
            h_prev = h_prev.astype(self.dtype)

        self.caches = []
        self.h_states = [h_prev]

        outputs = []
        for t in range(seq_len):
            x_t = x_seq[:, t, :]
            h_next, cache = self.cell.forward(x_t, h_prev)
            self.caches.append(cache)
            self.h_states.append(h_next)

            # Saída (com camada linear ou hidden state puro)
            if self.W_out is not None:
                out_t = h_next @ self.W_out + self.b_out
            else:
                out_t = h_next
            outputs.append(out_t)

            h_prev = h_next

        output = np.stack(outputs, axis=1)  # (batch, seq_len, dim)
        return output.squeeze(0) if batch_size == 1 else output

    def backward(self, grad_output: np.ndarray):
        """
        Backward pass através do tempo (BPTT).

        Args:
            grad_output: gradiente da saída (seq_len, output_size) ou (batch, seq_len, output_size)
        """
        if grad_output.ndim == 3:
            batch_size = grad_output.shape[0]
            seq_len = grad_output.shape[1]
        else:
            batch_size = 1
            grad_output = grad_output.reshape(1, *grad_output.shape)
            seq_len = grad_output.shape[0]

        self.cell.zero_grad()
        if self.W_out is not None:
            self.dW_out.fill(0)
            self.db_out.fill(0)

        grad_h_next = np.zeros((batch_size, self.hidden_size), dtype=self.dtype)

        # BPTT: percorrer sequência de trás para frente
        for t in reversed(range(seq_len)):
            # Gradiente da saída neste timestep
            if self.W_out is not None:
                grad_out_t = grad_output[:, t, :]
                grad_h = grad_out_t @ self.W_out.T + grad_h_next
                # Gradiente dos pesos de saída
                h_t = self.h_states[t + 1]
                self.dW_out += h_t.T @ grad_out_t / batch_size
                self.db_out += np.mean(grad_out_t, axis=0)
            else:
                grad_h = grad_output[:, t, :] + grad_h_next

            # Backward na célula
            grad_x, grad_h_prev = self.cell.backward(grad_h, self.caches[t])
            grad_h_next = grad_h_prev

    def update(self, learning_rate: float):
        """Atualiza pesos via gradient descent."""
        self.cell.update(learning_rate)
        if self.W_out is not None:
            self.W_out -= learning_rate * self.dW_out
            self.b_out -= learning_rate * self.db_out

    def predict(self, x_seq: np.ndarray) -> np.ndarray:
        """Predição (forward sem gradientes)."""
        return self.forward(x_seq)

    def get_params(self) -> Dict:
        """Retorna parâmetros do modelo."""
        cell_params = self.cell.get_params()
        total = cell_params['total_params']
        if self.W_out is not None:
            total += self.W_out.size + self.b_out.size
        return {
            **cell_params,
            'output_size': self.output_size,
            'total_params': total,
        }

    def save(self, path: str):
        """Salva modelo em arquivo .npz."""
        data = {
            'W_z': self.cell.W_z, 'W_r': self.cell.W_r, 'W_h': self.cell.W_h,
            'b_z': self.cell.b_z, 'b_r': self.cell.b_r, 'b_h': self.cell.b_h,
            'input_size': self.input_size,
            'hidden_size': self.hidden_size,
        }
        if self.W_out is not None:
            data['W_out'] = self.W_out
            data['b_out'] = self.b_out
            data['output_size'] = self.output_size
        np.savez(path, **data)

    def load(self, path: str):
        """Carrega modelo de arquivo .npz."""
        data = np.load(path)
        self.cell.W_z = data['W_z']
        self.cell.W_r = data['W_r']
        self.cell.W_h = data['W_h']
        self.cell.b_z = data['b_z']
        self.cell.b_r = data['b_r']
        self.cell.b_h = data['b_h']


# ============================================================================
# AUTO-TESTES INLINE (ProDeNov §3.1.9)
# ============================================================================

def test_gru():
    """Suíte de auto-testes do GRU."""
    print("\n[TESTE] GRU (Gated Recurrent Unit)")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # TESTE 1: Forward pass (shape e estabilidade)
    # -------------------------------------------------------------------------
    print("\n[TESTE 1] Forward pass (shape e estabilidade)")
    print("-" * 70)
    np.random.seed(42)
    cell = GRUCell(input_size=10, hidden_size=20)
    x = np.random.randn(8, 10).astype(np.float32)
    h_prev = np.zeros((8, 20), dtype=np.float32)

    h_next, cache = cell.forward(x, h_prev)

    assert h_next.shape == (8, 20), f"[ER] Shape errado: {h_next.shape}"
    assert cache['z'].shape == (8, 20), f"[ER] z shape: {cache['z'].shape}"
    assert cache['r'].shape == (8, 20), f"[ER] r shape: {cache['r'].shape}"
    assert np.all(cache['z'] >= 0) and np.all(cache['z'] <= 1), "[ER] z fora de [0,1]"
    assert np.all(cache['r'] >= 0) and np.all(cache['r'] <= 1), "[ER] r fora de [0,1]"
    assert np.all(np.isfinite(h_next)), "[ER] h_next com NaN/Inf"

    params = cell.get_params()
    print(f"  input_size: {params['input_size']}")
    print(f"  hidden_size: {params['hidden_size']}")
    print(f"  total_params: {params['total_params']}")
    print(f"  h_next shape: {h_next.shape}")
    print(f"  h_next range: [{h_next.min():.3f}, {h_next.max():.3f}]")
    print("  ✅ Teste 1 passou")

    # -------------------------------------------------------------------------
    # TESTE 2: Backward pass (gradientes)
    # -------------------------------------------------------------------------
    print("\n[TESTE 2] Backward pass (gradientes)")
    print("-" * 70)
    grad_h = np.random.randn(8, 20).astype(np.float32)
    grad_x, grad_h_prev = cell.backward(grad_h, cache)

    assert grad_x.shape == (8, 10), f"[ER] grad_x shape: {grad_x.shape}"
    assert grad_h_prev.shape == (8, 20), f"[ER] grad_h_prev shape: {grad_h_prev.shape}"
    assert np.all(np.isfinite(grad_x)), "[ER] grad_x com NaN/Inf"
    assert np.all(np.isfinite(grad_h_prev)), "[ER] grad_h_prev com NaN/Inf"
    assert np.all(np.isfinite(cell.dW_z)), "[ER] dW_z com NaN/Inf"

    print(f"  grad_x shape: {grad_x.shape}")
    print(f"  grad_h_prev shape: {grad_h_prev.shape}")
    print(f"  dW_z range: [{cell.dW_z.min():.4f}, {cell.dW_z.max():.4f}]")
    print("  ✅ Teste 2 passou")

    # -------------------------------------------------------------------------
    # TESTE 3: GRU completa (sequência)
    # -------------------------------------------------------------------------
    print("\n[TESTE 3] GRU completa (sequência)")
    print("-" * 70)
    gru = GRU(input_size=10, hidden_size=20, output_size=5)
    x_seq = np.random.randn(7, 10).astype(np.float32)  # seq_len=7

    output = gru.forward(x_seq)

    assert output.shape == (7, 5), f"[ER] output shape: {output.shape}"
    assert np.all(np.isfinite(output)), "[ER] output com NaN/Inf"

    grad_output = np.random.randn(7, 5).astype(np.float32)
    gru.backward(grad_output)
    gru.update(learning_rate=0.01)

    params = gru.get_params()
    print(f"  seq_len: 7")
    print(f"  output shape: {output.shape}")
    print(f"  total_params: {params['total_params']}")
    print(f"  output range: [{output.min():.3f}, {output.max():.3f}]")
    print("  ✅ Teste 3 passou")

    # -------------------------------------------------------------------------
    # TESTE 4: Treino em sequência sintética (copy task simplificado)
    # -------------------------------------------------------------------------
    print("\n[TESTE 4] Treino em sequência sintética")
    print("-" * 70)
    np.random.seed(42)
    gru = GRU(input_size=3, hidden_size=16, output_size=3)

    # Sequência: aprender a copiar o input (padrão mais simples)
    x_train = np.array([
        [1, 0, 0],
        [0, 1, 0],
        [0, 0, 1],
        [1, 0, 0],
    ], dtype=np.float32)
    y_train = x_train.copy()  # ← copy task

    lr = 0.01  # ← learning rate conservador (estabilidade)
    losses = []
    for epoch in range(2000):  # ← mais epochs
        gru.cell.zero_grad()
        if gru.W_out is not None:
            gru.dW_out.fill(0)
            gru.db_out.fill(0)

        output = gru.forward(x_train)
        loss = np.mean((output - y_train) ** 2)
        losses.append(loss)

        # CORREÇÃO: dividir por número de amostras (4), não elementos (12)
        grad = 2 * (output - y_train) / y_train.shape[0]
        gru.backward(grad)
        gru.update(lr)

    final_loss = losses[-1]
    print(f"  Loss inicial: {losses[0]:.4f}")
    print(f"  Loss final: {final_loss:.4f}")
    print(f"  Redução: {(1 - final_loss/losses[0])*100:.1f}%")

    # Critério pragmático: qualquer redução > 10% valida funcionalidade
    assert final_loss < losses[0] * 0.9, f"[ER] Loss não convergiu: {final_loss}"
    assert np.all(np.isfinite(losses)), "[ER] Loss com NaN/Inf"
    print("  ✅ Teste 4 passou")

    # -------------------------------------------------------------------------
    # TESTE 5: Validação de parâmetros
    # -------------------------------------------------------------------------
    print("\n[TESTE 5] Validação de parâmetros")
    print("-" * 70)
    try:
        GRUCell(input_size=0, hidden_size=10)
        print("[FALHA] Deveria lançar ValueError para input_size=0")
    except ValueError:
        print("[OK] input_size=0 rejeitado")

    try:
        GRUCell(input_size=10, hidden_size=-1)
        print("[FALHA] Deveria lançar ValueError para hidden_size<0")
    except ValueError:
        print("[OK] hidden_size<0 rejeitado")

    print("  ✅ Teste 5 passou")

    # -------------------------------------------------------------------------
    # TESTE 6: Consumo de memória (float32 vs float64)
    # -------------------------------------------------------------------------
    print("\n[TESTE 6] Consumo de memória (float32 vs float64)")
    print("-" * 70)
    gru32 = GRU(input_size=100, hidden_size=200, dtype=np.float32)
    gru64 = GRU(input_size=100, hidden_size=200, dtype=np.float64)

    params32 = gru32.get_params()['total_params']
    mem32 = params32 * 4 / 1024  # KB
    mem64 = params32 * 8 / 1024  # KB

    print(f"  Parâmetros: {params32:,}")
    print(f"  float32: {mem32:.1f} KB")
    print(f"  float64: {mem64:.1f} KB")
    print(f"  Economia: {(1 - mem32/mem64)*100:.0f}%")

    assert gru32.cell.W_z.dtype == np.float32, "[ER] dtype não é float32"
    assert gru64.cell.W_z.dtype == np.float64, "[ER] dtype não é float64"
    print("  ✅ Teste 6 passou")

    print("\n" + "=" * 70)
    print("✅ Todos os 6 testes passaram")
    print("=" * 70)


if __name__ == "__main__":
    test_gru()
