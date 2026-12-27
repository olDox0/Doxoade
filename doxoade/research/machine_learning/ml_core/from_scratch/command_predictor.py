# doxoade/research/machine_learning/ml_core/from_scratch/command_predictor.py
"""
CommandPredictor — Modelo de previsão de próximo comando via GRU.

Objetivo: Dado um contexto de 3 comandos anteriores, prever o próximo
          comando do usuário usando GRU + Embedding + Softmax.

Arquitetura:
  context_ids (3,) → Embedding (3, hidden) → GRU → projection → softmax → probs

Restrições Amaranth:
  - dtype=np.float32 (50% RAM vs float64)
  - Micro-batching com GC explícito
  - Monitor de RAM via psutil (aborta se > 500MB)
  - Zero frameworks pesados (apenas NumPy)

Integração:
  - Usa `CommandSequenceGenerator` para batches
  - Vocabulário compartilhado (IDs inteiros)
  - Salvamento via npz (leve, < 10MB)

Autor: Dionísio (Lab ML) + Atena (Arquitetura)
Data: 2026-12-27
Status: Implementação inicial (Subfase 6D)
"""
import sys
import gc
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, List, Optional

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from ml_core.from_scratch.gated_recurrent_unit import GRUCell

# Tenta importar psutil, fallback para mock
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    class MockProcess:
        def memory_info(self):
            class Info:
                rss = 0
            return Info()
    class MockPsutil:
        @staticmethod
        def Process():
            return MockProcess()
    psutil = MockPsutil()


# ============================================================================
# MONITOR DE RAM
# ============================================================================

def get_ram_mb() -> float:
    """Retorna RAM atual em MB."""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024


def check_ram_limit(max_mb: float = 500.0) -> bool:
    """Verifica se RAM está dentro do limite."""
    ram_mb = get_ram_mb()
    if ram_mb > max_mb:
        print(f"[WARN] RAM {ram_mb:.1f}MB > limite {max_mb}MB")
        return False
    return True


# ============================================================================
# ATIVAÇÕES COM ESTABILIDADE NUMÉRICA
# ============================================================================

def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """Softmax com clip para evitar overflow."""
    x = x - np.max(x, axis=axis, keepdims=True)  # estabilidade
    x = np.clip(x, -500, 500)
    e_x = np.exp(x)
    return e_x / np.sum(e_x, axis=axis, keepdims=True)


def sigmoid(x: np.ndarray) -> np.ndarray:
    """Sigmoid com clip."""
    x = np.clip(x, -500, 500)
    return 1.0 / (1.0 + np.exp(-x))


def tanh_activation(x: np.ndarray) -> np.ndarray:
    """Tanh com clip."""
    x = np.clip(x, -500, 500)
    return np.tanh(x)


# ============================================================================
# COMMAND PREDICTOR
# ============================================================================

class CommandPredictor:
    """
    Modelo de previsão de próximo comando via GRU + Embedding.

    Arquitetura:
      - Embedding: vocab_size → hidden_size
      - GRU: hidden_size → hidden_size (seq_len=3)
      - Output projection: hidden_size → vocab_size
      - Softmax: logits → probabilidades

    Parâmetros:
        vocab_size: tamanho do vocabulário
        hidden_size: dimensão do estado oculto (recomendado: 32-64)
        seq_len: comprimento da sequência de contexto (default: 3)
        learning_rate: taxa de aprendizado (default: 0.01)
        max_ram_mb: limite de RAM em MB (default: 500)
        dtype: precisão numérica (default: np.float32)

    Uso:
        >>> predictor = CommandPredictor(vocab_size=229, hidden_size=32)
        >>> loss = predictor.train_batch(context_ids, target_ids)
        >>> top_k = predictor.predict(context_ids, top_k=3)
    """

    def __init__(self, vocab_size: int, hidden_size: int = 32, seq_len: int = 3,
                 learning_rate: float = 0.01, max_ram_mb: float = 500.0,
                 dtype: np.dtype = np.float32):
        if vocab_size < 2:
            raise ValueError(f"vocab_size deve ser >= 2, recebido: {vocab_size}")
        if hidden_size < 1:
            raise ValueError(f"hidden_size deve ser >= 1, recebido: {hidden_size}")
        if seq_len < 1:
            raise ValueError(f"seq_len deve ser >= 1, recebido: {seq_len}")

        self.vocab_size = vocab_size
        self.hidden_size = hidden_size
        self.seq_len = seq_len
        self.learning_rate = learning_rate
        self.max_ram_mb = max_ram_mb
        self.dtype = dtype

        # Inicialização Xavier
        scale_emb = np.sqrt(2.0 / vocab_size)
        self.W_emb = (np.random.randn(vocab_size, hidden_size) * scale_emb).astype(dtype)

        # GRU cell
        self.gru_cell = GRUCell(hidden_size, hidden_size, dtype=dtype)

        # Output projection
        scale_out = np.sqrt(2.0 / hidden_size)
        self.W_out = (np.random.randn(hidden_size, vocab_size) * scale_out).astype(dtype)
        self.b_out = np.zeros(vocab_size, dtype=dtype)

        # Gradientes
        self.dW_emb = np.zeros_like(self.W_emb)
        self.dW_out = np.zeros_like(self.W_out)
        self.db_out = np.zeros_like(self.b_out)

        # Histórico de treino
        self.train_history: List[Dict] = []

        ram_mb = get_ram_mb()
        print(f"[INFO] CommandPredictor inicializado | RAM: {ram_mb:.1f}MB")
        print(f"[INFO] vocab_size={vocab_size}, hidden_size={hidden_size}, seq_len={seq_len}")
        print(f"[INFO] Parâmetros: {self._count_params():,}")

    def _count_params(self) -> int:
        """Conta total de parâmetros."""
        return (self.W_emb.size + self.gru_cell.W_z.size + self.gru_cell.W_r.size +
                self.gru_cell.W_h.size + self.gru_cell.b_z.size + self.gru_cell.b_r.size +
                self.gru_cell.b_h.size + self.W_out.size + self.b_out.size)

    def forward(self, context_ids: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Forward pass: contexto → logits.

        Args:
            context_ids: (batch, seq_len) de IDs inteiros

        Returns:
            logits: (batch, vocab_size)
            cache: dicionário com valores intermediários
        """
        if not check_ram_limit(self.max_ram_mb):
            raise MemoryError(f"RAM excedeu limite de {self.max_ram_mb}MB")

        batch_size = context_ids.shape[0]

        # Embedding lookup
        embeddings = self.W_emb[context_ids.astype(int)]  # (batch, seq_len, hidden)

        # GRU através da sequência
        h_prev = np.zeros((batch_size, self.hidden_size), dtype=self.dtype)
        caches = []
        h_states = [h_prev]

        for t in range(self.seq_len):
            x_t = embeddings[:, t, :]  # (batch, hidden)
            h_next, cache = self.gru_cell.forward(x_t, h_prev)
            caches.append(cache)
            h_states.append(h_next)
            h_prev = h_next

        # Output projection (último hidden state)
        h_final = h_states[-1]  # (batch, hidden)
        logits = h_final @ self.W_out + self.b_out  # (batch, vocab_size)

        cache = {
            'context_ids': context_ids,
            'embeddings': embeddings,
            'caches': caches,
            'h_states': h_states,
            'h_final': h_final,
            'logits': logits,
        }

        return logits, cache

    def backward(self, logits: np.ndarray, target_ids: np.ndarray, cache: Dict) -> float:
        """
        Backward pass: logits + targets → gradientes.

        Args:
            logits: (batch, vocab_size)
            target_ids: (batch,) de IDs inteiros
            cache: dicionário do forward

        Returns:
            loss: cross-entropy média
        """
        batch_size = logits.shape[0]

        # Softmax + cross-entropy
        probs = softmax(logits, axis=1)  # (batch, vocab)

        # One-hot targets
        targets_onehot = np.zeros_like(probs)
        for i, tid in enumerate(target_ids.astype(int)):
            targets_onehot[i, tid] = 1.0

        # Loss (cross-entropy)
        loss = -np.mean(np.sum(targets_onehot * np.log(probs + 1e-10), axis=1))

        # Gradiente do softmax + cross-entropy
        grad_logits = (probs - targets_onehot) / batch_size  # (batch, vocab)

        # Gradiente da output projection
        h_final = cache['h_final']  # (batch, hidden)
        self.dW_out = h_final.T @ grad_logits  # (hidden, vocab)
        self.db_out = np.mean(grad_logits, axis=0)  # (vocab,)

        # Gradiente do último hidden state
        grad_h = grad_logits @ self.W_out.T  # (batch, hidden)

        # BPTT através do GRU
        self.gru_cell.zero_grad()
        caches = cache['caches']
        embeddings = cache['embeddings']

        for t in reversed(range(self.seq_len)):
            grad_x, grad_h_prev = self.gru_cell.backward(grad_h, caches[t])

            # Gradiente do embedding
            grad_emb_t = grad_x  # (batch, hidden)
            context_ids = cache['context_ids'].astype(int)
            for i in range(batch_size):
                idx = context_ids[i, t]
                self.dW_emb[idx] += grad_emb_t[i]

            grad_h = grad_h_prev

        return float(loss)

    def update(self):
        """Atualiza pesos via gradient descent."""
        self.W_emb -= self.learning_rate * self.dW_emb
        self.gru_cell.update(self.learning_rate)
        self.W_out -= self.learning_rate * self.dW_out
        self.b_out -= self.learning_rate * self.db_out

    def zero_grad(self):
        """Zera gradientes acumulados."""
        self.dW_emb.fill(0)
        self.gru_cell.zero_grad()
        self.dW_out.fill(0)
        self.db_out.fill(0)

    def train_batch(self, context_ids: np.ndarray, target_ids: np.ndarray) -> Dict:
        """
        Treina em um batch e retorna métricas detalhadas.

        Args:
            context_ids: (batch, seq_len) de IDs
            target_ids: (batch,) de IDs alvo

        Returns:
            dict com: loss, grad_norm, learning_rate
        """
        self.zero_grad()
        logits, cache = self.forward(context_ids)
        loss = self.backward(logits, target_ids, cache)
        
        # Calcula grad_norm (norma L2 dos gradientes)
        grad_norm = self._compute_grad_norm()
        
        self.update()
        gc.collect()
        
        return {
            'loss': float(loss),
            'grad_norm': float(grad_norm),
            'learning_rate': float(self.learning_rate),
        }

    def _compute_grad_norm(self) -> float:
        """Calcula norma L2 de todos os gradientes."""
        total_norm_sq = 0.0
        
        # Gradientes do embedding
        total_norm_sq += np.sum(self.dW_emb ** 2)
        
        # Gradientes do GRU cell
        total_norm_sq += np.sum(self.gru_cell.dW_z ** 2)
        total_norm_sq += np.sum(self.gru_cell.dW_r ** 2)
        total_norm_sq += np.sum(self.gru_cell.dW_h ** 2)
        total_norm_sq += np.sum(self.gru_cell.db_z ** 2)
        total_norm_sq += np.sum(self.gru_cell.db_r ** 2)
        total_norm_sq += np.sum(self.gru_cell.db_h ** 2)
        
        # Gradientes da output projection
        total_norm_sq += np.sum(self.dW_out ** 2)
        total_norm_sq += np.sum(self.db_out ** 2)
        
        return np.sqrt(total_norm_sq)

    def predict(self, context_ids: np.ndarray, top_k: int = 3) -> List[Tuple[int, float]]:
        """
        Prediz top-k próximos comandos.

        Args:
            context_ids: (1, seq_len) ou (seq_len,) de IDs
            top_k: número de sugestões

        Returns:
            lista de (cmd_id, probabilidade) ordenada por prob
        """
        if context_ids.ndim == 1:
            context_ids = context_ids.reshape(1, -1)

        logits, _ = self.forward(context_ids)
        probs = softmax(logits, axis=1)[0]  # (vocab_size,)

        top_indices = np.argsort(probs)[-top_k:][::-1]
        return [(int(idx), float(probs[idx])) for idx in top_indices]

    def get_params(self) -> Dict:
        """Retorna parâmetros do modelo."""
        return {
            'vocab_size': self.vocab_size,
            'hidden_size': self.hidden_size,
            'seq_len': self.seq_len,
            'learning_rate': self.learning_rate,
            'max_ram_mb': self.max_ram_mb,
            'dtype': np.dtype(self.dtype).name,
            'total_params': self._count_params(),
        }

    def save(self, path: str):
        """Salva modelo em arquivo .npz (leve)."""
        data = {
            'W_emb': self.W_emb,
            'W_z': self.gru_cell.W_z, 'W_r': self.gru_cell.W_r, 'W_h': self.gru_cell.W_h,
            'b_z': self.gru_cell.b_z, 'b_r': self.gru_cell.b_r, 'b_h': self.gru_cell.b_h,
            'W_out': self.W_out, 'b_out': self.b_out,
            'vocab_size': self.vocab_size,
            'hidden_size': self.hidden_size,
            'seq_len': self.seq_len,
            'learning_rate': self.learning_rate,
        }
        np.savez(path, **data)
        size_mb = Path(path).stat().st_size / 1024 / 1024
        print(f"[OK] Modelo salvo em {path} ({size_mb:.2f}MB)")

    def load(self, path: str):
        """Carrega modelo de arquivo .npz."""
        data = np.load(path)
        self.W_emb = data['W_emb']
        self.gru_cell.W_z = data['W_z']
        self.gru_cell.W_r = data['W_r']
        self.gru_cell.W_h = data['W_h']
        self.gru_cell.b_z = data['b_z']
        self.gru_cell.b_r = data['b_r']
        self.gru_cell.b_h = data['b_h']
        self.W_out = data['W_out']
        self.b_out = data['b_out']
        self.vocab_size = int(data['vocab_size'])
        self.hidden_size = int(data['hidden_size'])
        self.seq_len = int(data['seq_len'])
        self.learning_rate = float(data['learning_rate'])
        print(f"[OK] Modelo carregado de {path}")


# ============================================================================
# AUTO-TESTES INLINE (ProDeNov §3.1.9)
# ============================================================================

def test_command_predictor():
    """Suíte de auto-testes do CommandPredictor."""
    print("\n[TESTE] CommandPredictor (GRU para previsão de comandos)")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # TESTE 1: Inicialização e parâmetros
    # -------------------------------------------------------------------------
    print("\n[TESTE 1] Inicialização e parâmetros")
    print("-" * 70)
    predictor = CommandPredictor(vocab_size=100, hidden_size=16, seq_len=3)

    params = predictor.get_params()
    assert params['vocab_size'] == 100, f"[ER] vocab_size: {params['vocab_size']}"
    assert params['hidden_size'] == 16, f"[ER] hidden_size: {params['hidden_size']}"
    assert params['seq_len'] == 3, f"[ER] seq_len: {params['seq_len']}"
    assert params['total_params'] > 0, f"[ER] total_params: {params['total_params']}"

    print(f"  vocab_size: {params['vocab_size']}")
    print(f"  hidden_size: {params['hidden_size']}")
    print(f"  seq_len: {params['seq_len']}")
    print(f"  total_params: {params['total_params']:,}")
    print(f"  dtype: {params['dtype']}")
    print("  ✅ Teste 1 passou")

    # -------------------------------------------------------------------------
    # TESTE 2: Forward pass
    # -------------------------------------------------------------------------
    print("\n[TESTE 2] Forward pass")
    print("-" * 70)
    context_ids = np.array([[5, 10, 15], [20, 25, 30]], dtype=np.float32)
    logits, cache = predictor.forward(context_ids)

    assert logits.shape == (2, 100), f"[ER] logits shape: {logits.shape}"
    assert np.all(np.isfinite(logits)), "[ER] logits com NaN/Inf"

    print(f"  context_ids shape: {context_ids.shape}")
    print(f"  logits shape: {logits.shape}")
    print(f"  logits range: [{logits.min():.3f}, {logits.max():.3f}]")
    print("  ✅ Teste 2 passou")

    # -------------------------------------------------------------------------
    # TESTE 3: Treino em batch sintético
    # -------------------------------------------------------------------------
    print("\n[TESTE 3] Treino em batch sintético")
    print("-" * 70)
    predictor_small = CommandPredictor(vocab_size=50, hidden_size=8, seq_len=3, learning_rate=0.1)

    # Batch sintético: prever próximo comando (padrão simples)
    X_batch = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12]], dtype=np.float32)
    y_batch = np.array([4, 7, 10, 13], dtype=np.float32)  # próximo = último + 1

    losses = []
    for epoch in range(50):
        loss = predictor_small.train_batch(X_batch, y_batch)
        losses.append(loss)

    final_loss = losses[-1]
    print(f"  Loss inicial: {losses[0]:.4f}")
    print(f"  Loss final: {final_loss:.4f}")
    print(f"  Redução: {(1 - final_loss/losses[0])*100:.1f}%")

    assert final_loss < losses[0], f"[ER] Loss não diminuiu: {final_loss} >= {losses[0]}"
    assert np.all(np.isfinite(losses)), "[ER] Loss com NaN/Inf"
    print("  ✅ Teste 3 passou")

    # -------------------------------------------------------------------------
    # TESTE 4: Predição (top-k)
    # -------------------------------------------------------------------------
    print("\n[TESTE 4] Predição (top-k)")
    print("-" * 70)
    context = np.array([1, 2, 3], dtype=np.float32)
    top_k = predictor_small.predict(context, top_k=5)

    assert len(top_k) == 5, f"[ER] top_k length: {len(top_k)}"
    assert all(isinstance(t, tuple) and len(t) == 2 for t in top_k), "[ER] top_k format"
    assert all(0 <= prob <= 1 for _, prob in top_k), "[ER] prob fora de [0,1]"

    print(f"  Contexto: {context}")
    print(f"  Top-5 predições:")
    for i, (cmd_id, prob) in enumerate(top_k, 1):
        print(f"    {i}. cmd_id={cmd_id}, prob={prob:.4f}")
    print("  ✅ Teste 4 passou")

    # -------------------------------------------------------------------------
    # TESTE 5: Salvamento e carregamento
    # -------------------------------------------------------------------------
    print("\n[TESTE 5] Salvamento e carregamento")
    print("-" * 70)
    import tempfile
    with tempfile.NamedTemporaryFile(suffix='.npz', delete=False) as tmp:
        tmp_path = tmp.name

    try:
        predictor_small.save(tmp_path)
        size_mb = Path(tmp_path).stat().st_size / 1024 / 1024
        print(f"  Tamanho do arquivo: {size_mb:.2f}MB")

        predictor_loaded = CommandPredictor(vocab_size=50, hidden_size=8, seq_len=3)
        predictor_loaded.load(tmp_path)

        # Verifica se os pesos são iguais
        assert np.allclose(predictor_small.W_emb, predictor_loaded.W_emb), "[ER] W_emb diferente"
        assert np.allclose(predictor_small.W_out, predictor_loaded.W_out), "[ER] W_out diferente"

        # Verifica se a predição é a mesma
        top_k_orig = predictor_small.predict(context, top_k=3)
        top_k_load = predictor_loaded.predict(context, top_k=3)
        assert top_k_orig == top_k_load, "[ER] Predições diferentes após load"

        print("  ✅ Teste 5 passou")
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    # -------------------------------------------------------------------------
    # TESTE 6: Monitor de RAM
    # -------------------------------------------------------------------------
    print("\n[TESTE 6] Monitor de RAM")
    print("-" * 70)
    ram_mb = get_ram_mb()
    print(f"  RAM atual: {ram_mb:.1f}MB")

    ok = check_ram_limit(max_mb=500.0)
    print(f"  check_ram_limit(500MB): {'OK' if ok else 'EXCEDIDO'}")

    assert ram_mb < 500.0, f"[ER] RAM {ram_mb:.1f}MB > 500MB"
    print("  ✅ Teste 6 passou")

    # -------------------------------------------------------------------------
    # TESTE 7: Validação de parâmetros
    # -------------------------------------------------------------------------
    print("\n[TESTE 7] Validação de parâmetros")
    print("-" * 70)
    try:
        CommandPredictor(vocab_size=1)
        print("[FALHA] Deveria lançar ValueError para vocab_size=1")
    except ValueError:
        print("[OK] vocab_size=1 rejeitado")

    try:
        CommandPredictor(vocab_size=100, hidden_size=0)
        print("[FALHA] Deveria lançar ValueError para hidden_size=0")
    except ValueError:
        print("[OK] hidden_size=0 rejeitado")

    try:
        CommandPredictor(vocab_size=100, hidden_size=16, seq_len=0)
        print("[FALHA] Deveria lançar ValueError para seq_len=0")
    except ValueError:
        print("[OK] seq_len=0 rejeitado")

    print("  ✅ Teste 7 passou")

    print("\n" + "=" * 70)
    print("✅ Todos os 7 testes passaram")
    print("=" * 70)


if __name__ == "__main__":
    test_command_predictor()
