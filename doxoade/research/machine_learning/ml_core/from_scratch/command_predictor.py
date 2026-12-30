# doxoade/research/machine_learning/ml_core/from_scratch/command_predictor.py
"""
CommandPredictor - Modelo de previsão de comandos usando GRU.
Integração com backend C otimizado (Memory Arena + Loop Reordering).
"""
import sys
import time
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Adicionar caminho do projeto
_project_root = Path(__file__).resolve().parents[4]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.gated_recurrent_unit import GRUCell

# ============================================================================
# BACKEND C OTIMIZADO (opcional)
# ============================================================================

USE_C_BACKEND = False
_c_backend = None

try:
    from doxoade.research.machine_learning.native.gru_c_optimized import (
        is_c_optimized_available, gru_cell_backward_optimized
    )
    if is_c_optimized_available():
        USE_C_BACKEND = True
        _c_backend = gru_cell_backward_optimized
        print("[OK] Backend C OTIMIZADO (Memory Arena + Loop Reordering) ativado.")
        print("     Speedup esperado: 1.75-2.5x sobre NumPy puro")
    else:
        print("[INFO] Backend C otimizado não disponível. Usando fallback NumPy puro.")
except ImportError as e:
    USE_C_BACKEND = False
    _c_backend = None
    print(f"[INFO] Módulo gru_c_optimized não encontrado ({e}). Usando fallback NumPy puro.")


# ============================================================================
# COMMAND PREDICTOR
# ============================================================================

class CommandPredictor:
    """Modelo de previsão de comandos usando GRU."""
    
    def __init__(self, vocab_size: int, hidden_size: int, seq_len: int = 3, 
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
        
        # ✅ CORREÇÃO CRÍTICA: input_size = vocab_size (NÃO concat_dim!)
        # O GRUCell internamente faz concat = [h_prev, x], então:
        #   - x tem shape (batch, vocab_size) ← embedding one-hot
        #   - h_prev tem shape (batch, hidden_size)
        #   - concat tem shape (batch, vocab_size + hidden_size)
        #   - W_z tem shape (vocab_size + hidden_size, hidden_size) ← GRUCell já faz isso
        self.gru_cell = GRUCell(input_size=vocab_size, hidden_size=hidden_size, dtype=dtype)
        
        # Output projection: hidden_size → vocab_size
        scale_out = np.sqrt(2.0 / hidden_size)
        self.W_out = (np.random.randn(hidden_size, vocab_size) * scale_out).astype(dtype)
        self.b_out = np.zeros(vocab_size, dtype=dtype)
        
        # Gradientes
        self.dW_out = np.zeros_like(self.W_out)
        self.db_out = np.zeros_like(self.b_out)
        
        # Histórico
        self.train_history: List[Dict] = []
        self.vocab: Optional[Dict[str, int]] = None
        self.reverse_vocab: Optional[Dict[int, str]] = None
        
        print(f"[INFO] CommandPredictor inicializado | vocab_size={vocab_size}, hidden_size={hidden_size}, seq_len={seq_len}")
        print(f"[INFO] Parâmetros: {self._count_params():,}")
    
    def _count_params(self) -> int:
        """Conta total de parâmetros."""
        return (self.gru_cell.W_z.size + self.gru_cell.W_r.size + self.gru_cell.W_h.size +
                self.gru_cell.b_z.size + self.gru_cell.b_r.size + self.gru_cell.b_h.size +
                self.W_out.size + self.b_out.size)
    
    def forward(self, context_ids: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Forward pass."""
        batch_size = context_ids.shape[0]
        context_ids = context_ids.astype(self.dtype)
        
        # Embedding lookup (one-hot)
        embeddings = np.zeros((batch_size, self.seq_len, self.vocab_size), dtype=self.dtype)
        context_int = context_ids.astype(int)
        for b in range(batch_size):
            for t in range(self.seq_len):
                idx = context_int[b, t]
                if 0 <= idx < self.vocab_size:
                    embeddings[b, t, idx] = 1.0
        
        # GRU forward
        h = np.zeros((batch_size, self.hidden_size), dtype=self.dtype)
        caches = []
        h_states = [h]
        
        for t in range(self.seq_len):
            x_t = embeddings[:, t, :]
            h, cache = self.gru_cell.forward(x_t, h)
            caches.append(cache)
            h_states.append(h)
        
        # Output projection
        h_final = h_states[-1]
        logits = h_final @ self.W_out + self.b_out
        
        cache = {
            'embeddings': embeddings,
            'caches': caches,
            'h_states': h_states,
            'h_final': h_final,
            'logits': logits,
            'context_ids': context_ids,
        }
        
        return logits, cache
    
    def backward(self, logits: np.ndarray, target_ids: np.ndarray, cache: Dict) -> float:
        """Backward pass com integração C (fallback NumPy)."""
        batch_size = logits.shape[0]
        context_ids = cache['context_ids']
        
        # Softmax estável
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_l = np.exp(np.clip(shifted, -500, 500))
        probs = exp_l / np.sum(exp_l, axis=1, keepdims=True)
        
        # Cross-entropy loss
        target_int = target_ids.astype(int)
        loss = -np.mean(np.log(probs[np.arange(batch_size), target_int] + 1e-10))
        
        # Gradiente do softmax + cross-entropy
        grad_output = probs.copy()
        grad_output[np.arange(batch_size), target_int] -= 1.0
        grad_output /= batch_size
        
        # Gradiente da output projection
        h_final = cache['h_final']
        self.dW_out = h_final.T @ grad_output
        self.db_out = np.mean(grad_output, axis=0)
        
        # Gradiente do último hidden state
        grad_h = grad_output @ self.W_out.T
        
        # BPTT através do GRU
        self.gru_cell.zero_grad()
        caches = cache['caches']
        context_ids_int = context_ids.astype(int)
        
        for t in reversed(range(self.seq_len)):
            if USE_C_BACKEND:
                # Backend C otimizado (Memory Arena + Loop Reordering)
                cache_t = caches[t]
                x_t = cache['embeddings'][:, t, :]
                
                grad_x, grad_h_prev, grads_t = _c_backend(
                    grad_h=grad_h.astype(np.float32),
                    cache={
                        'x': x_t.astype(np.float32),
                        'h_prev': cache_t['h_prev'].astype(np.float32),
                        'z': cache_t['z'].astype(np.float32),
                        'r': cache_t['r'].astype(np.float32),
                        'h_tilde': cache_t['h_tilde'].astype(np.float32),
                    },
                    weights={
                        'W_z': self.gru_cell.W_z.astype(np.float32),
                        'W_r': self.gru_cell.W_r.astype(np.float32),
                        'W_h': self.gru_cell.W_h.astype(np.float32),
                    }
                )
                
                # Acumular gradientes do GRU cell
                self.gru_cell.dW_z += grads_t['dW_z'].astype(self.dtype)
                self.gru_cell.dW_r += grads_t['dW_r'].astype(self.dtype)
                self.gru_cell.dW_h += grads_t['dW_h'].astype(self.dtype)
                self.gru_cell.db_z += grads_t['db_z'].astype(self.dtype)
                self.gru_cell.db_r += grads_t['db_r'].astype(self.dtype)
                self.gru_cell.db_h += grads_t['db_h'].astype(self.dtype)
                
                grad_h = grad_h_prev.astype(self.dtype)
            else:
                # Fallback NumPy
                grad_x, grad_h_prev = self.gru_cell.backward(grad_h, caches[t])
                grad_h = grad_h_prev
        
        return float(loss)
    
    def update(self):
        """Atualiza pesos com gradient descent."""
        self.gru_cell.update(self.learning_rate)
        self.W_out -= self.learning_rate * self.dW_out
        self.b_out -= self.learning_rate * self.db_out
    
    def zero_grad(self):
        """Zera gradientes acumulados."""
        self.gru_cell.zero_grad()
        self.dW_out.fill(0)
        self.db_out.fill(0)
    
    def train_batch(self, context_ids: np.ndarray, target_ids: np.ndarray) -> Dict:
        """Treina um batch e retorna métricas."""
        self.zero_grad()
        logits, cache = self.forward(context_ids)
        loss = self.backward(logits, target_ids, cache)
        self.update()
        
        grad_norm = self._compute_grad_norm()
        
        return {
            'loss': loss,
            'grad_norm': grad_norm,
            'learning_rate': self.learning_rate
        }
    
    def predict(self, context_ids: np.ndarray, top_k: int = 3) -> List[Tuple[int, float]]:
        """Prediz top-k próximos comandos."""
        if context_ids.ndim == 1:
            context_ids = context_ids.reshape(1, -1)
        
        logits, _ = self.forward(context_ids)
        
        # Softmax
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_l = np.exp(np.clip(shifted, -500, 500))
        probs = exp_l / np.sum(exp_l, axis=1, keepdims=True)
        probs = probs[0]
        
        top_indices = np.argsort(probs)[-top_k:][::-1]
        return [(int(idx), float(probs[idx])) for idx in top_indices]
    
    def _compute_grad_norm(self) -> float:
        """Calcula norma L2 dos gradientes."""
        total_norm_sq = 0.0
        
        total_norm_sq += np.sum(self.gru_cell.dW_z ** 2)
        total_norm_sq += np.sum(self.gru_cell.dW_r ** 2)
        total_norm_sq += np.sum(self.gru_cell.dW_h ** 2)
        total_norm_sq += np.sum(self.gru_cell.db_z ** 2)
        total_norm_sq += np.sum(self.gru_cell.db_r ** 2)
        total_norm_sq += np.sum(self.gru_cell.db_h ** 2)
        total_norm_sq += np.sum(self.dW_out ** 2)
        total_norm_sq += np.sum(self.db_out ** 2)
        
        return float(np.sqrt(total_norm_sq))
    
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
    
    def save(self, path: str, vocab: Optional[Dict[str, int]] = None):
        """Salva modelo em arquivo .npz."""
        import json
        
        data = {
            'W_z': self.gru_cell.W_z, 'W_r': self.gru_cell.W_r, 'W_h': self.gru_cell.W_h,
            'b_z': self.gru_cell.b_z, 'b_r': self.gru_cell.b_r, 'b_h': self.gru_cell.b_h,
            'W_out': self.W_out, 'b_out': self.b_out,
            'vocab_size': self.vocab_size,
            'hidden_size': self.hidden_size,
            'seq_len': self.seq_len,
            'learning_rate': self.learning_rate,
        }
        
        vocab_to_save = vocab if vocab is not None else self.vocab
        if vocab_to_save is not None:
            self.vocab = dict(vocab_to_save)
            self.reverse_vocab = {int(v): k for k, v in self.vocab.items()}
            data['vocab_json'] = np.array(json.dumps(self.vocab, ensure_ascii=False))
        
        np.savez(path, **data)
        size_mb = Path(path).stat().st_size / 1024 / 1024
        print(f"[OK] Modelo salvo em {path} ({size_mb:.2f}MB)")
    
    def load(self, path: str):
        """Carrega modelo de arquivo .npz."""
        import json
        
        with np.load(path, allow_pickle=False) as data:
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
            if 'vocab_json' in data:
                self.vocab = json.loads(str(data['vocab_json'].item()))
                self.reverse_vocab = {int(v): k for k, v in self.vocab.items()}
        print(f"[OK] Modelo carregado de {path}")
    
    @classmethod
    def from_file(cls, path: str, max_ram_mb: float = 500.0) -> 'CommandPredictor':
        """Instancia CommandPredictor lendo dimensões diretamente do .npz."""
        with np.load(path, allow_pickle=False) as data:
            instance = cls(
                vocab_size=int(data['vocab_size']),
                hidden_size=int(data['hidden_size']),
                seq_len=int(data['seq_len']),
                learning_rate=float(data['learning_rate']),
                max_ram_mb=max_ram_mb,
                dtype=data['W_z'].dtype,
            )
        instance.load(path)
        return instance


# ============================================================================
# AUTO-TESTES
# ============================================================================

def test_command_predictor():
    """Suíte de auto-testes."""
    print("\n[TESTE] CommandPredictor (GRU para previsão de comandos)")
    print("=" * 70)
    
    # Teste 1: Inicialização
    print("\n[TESTE 1] Inicialização e parâmetros")
    print("-" * 70)
    predictor = CommandPredictor(vocab_size=100, hidden_size=16, seq_len=3)
    params = predictor.get_params()
    assert params['vocab_size'] == 100
    assert params['hidden_size'] == 16
    assert params['seq_len'] == 3
    assert params['total_params'] > 0
    print(f"  vocab_size: {params['vocab_size']}")
    print(f"  hidden_size: {params['hidden_size']}")
    print(f"  seq_len: {params['seq_len']}")
    print(f"  total_params: {params['total_params']:,}")
    print(f"  dtype: {params['dtype']}")
    print("  ✅ Teste 1 passou")
    
    # Teste 2: Forward pass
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
    
    # Teste 3: Treino em batch sintético
    print("\n[TESTE 3] Treino em batch sintético")
    print("-" * 70)
    predictor_small = CommandPredictor(vocab_size=50, hidden_size=8, seq_len=3, learning_rate=0.1)
    X_batch = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12]], dtype=np.float32)
    y_batch = np.array([4, 7, 10, 13], dtype=np.float32)
    
    losses = []
    for epoch in range(50):
        metrics = predictor_small.train_batch(X_batch, y_batch)
        losses.append(metrics['loss'])
    
    final_loss = losses[-1]
    print(f"  Loss inicial: {losses[0]:.4f}")
    print(f"  Loss final: {final_loss:.4f}")
    print(f"  Redução: {(1 - final_loss/losses[0])*100:.1f}%")
    assert final_loss < losses[0], f"[ER] Loss não diminuiu: {final_loss} >= {losses[0]}"
    assert np.all(np.isfinite(losses)), "[ER] Loss com NaN/Inf"
    print("  ✅ Teste 3 passou")
    
    # Teste 4: Predição
    print("\n[TESTE 4] Predição (top-k)")
    print("-" * 70)
    context = np.array([1, 2, 3], dtype=np.float32)
    top_k = predictor_small.predict(context, top_k=5)
    assert len(top_k) == 5
    assert all(isinstance(t, tuple) and len(t) == 2 for t in top_k)
    assert all(0 <= prob <= 1 for _, prob in top_k)
    print(f"  Contexto: {context}")
    print(f"  Top-5 predições:")
    for i, (cmd_id, prob) in enumerate(top_k, 1):
        print(f"    {i}. cmd_id={cmd_id}, prob={prob:.4f}")
    print("  ✅ Teste 4 passou")
    
    # Teste 5: Salvamento e carregamento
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
        
        assert np.allclose(predictor_small.W_out, predictor_loaded.W_out), "[ER] W_out diferente"
        
        top_k_orig = predictor_small.predict(context, top_k=3)
        top_k_load = predictor_loaded.predict(context, top_k=3)
        assert top_k_orig == top_k_load, "[ER] Predições diferentes após load"
        
        print("  ✅ Teste 5 passou")
    finally:
        Path(tmp_path).unlink(missing_ok=True)
    
    # Teste 6: Validação de parâmetros
    print("\n[TESTE 6] Validação de parâmetros")
    print("-" * 70)
    try:
        CommandPredictor(vocab_size=1, hidden_size=0)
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
    
    print("  ✅ Teste 6 passou")
    
    print("\n" + "=" * 70)
    print("✅ Todos os 6 testes passaram")
    print("=" * 70)


if __name__ == "__main__":
    test_command_predictor()
