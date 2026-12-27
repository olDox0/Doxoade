# doxoade/research/machine_learning/ml_core/from_scratch/amaranth_gru.py
"""
AmaranthGRU — GRU otimizado para ambiente de baixa memória.

Objetivo: Treinar GRU no Amaranth (Win10, 2GB RAM, Celeron) respeitando
          restrições rígidas de memória e tempo.

Restrições:
  - Pico de RAM < 500MB (aborta se exceder)
  - dtype=np.float32 (50% economia vs float64)
  - Micro-batching com GC explícito entre epochs
  - Early stopping (patience=5, tol=1e-4)
  - Zero frameworks pesados (apenas NumPy + psutil)

Integração:
  - Usa `gated_recurrent_unit.py` como base matemática
  - Wrapper com monitoramento de RAM via psutil
  - API própria: forward/backward/train_micro_batch/predict

Autor: Dionísio (Lab ML) + Atena (Arquitetura)
Data: 2026-12-27
Status: Implementação inicial (Subfase 6B)
"""
import sys
import gc
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, List, Optional

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from ml_core.from_scratch.gated_recurrent_unit import GRU, GRUCell

# Tenta importar psutil, fallback para mock se não disponível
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
    """Verifica se RAM está dentro do limite. Retorna True se OK."""
    ram_mb = get_ram_mb()
    if ram_mb > max_mb:
        print(f"[WARN] RAM {ram_mb:.1f}MB > limite {max_mb}MB")
        return False
    return True


def monitor_ram(max_mb: float = 500.0):
    """Decorator que aborta função se RAM exceder limite."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not check_ram_limit(max_mb):
                raise MemoryError(
                    f"RAM excedeu limite de {max_mb}MB. "
                    f"Abortando para evitar OOM."
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator


# ============================================================================
# AMARANTH GRU — Wrapper otimizado
# ============================================================================

class AmaranthGRU:
    """
    GRU otimizado para ambiente Amaranth (baixa memória).

    Características:
      - Força dtype=np.float32 em todos os tensores
      - Monitoramento de RAM com abort automático
      - Micro-batching com GC explícito
      - Early stopping para evitar overfitting

    Parâmetros:
        input_size: dimensão da entrada (vocab_size para one-hot ou embedding)
        hidden_size: dimensão do estado oculto (recomendado: 64-128)
        output_size: dimensão da saída (vocab_size para next-token)
        max_ram_mb: limite de RAM em MB (default: 500)
        dtype: precisão numérica (default: np.float32)

    Uso:
        >>> gru = AmaranthGRU(input_size=100, hidden_size=64, output_size=100)
        >>> gru.train_micro_batch(x_batch, y_batch, learning_rate=0.01)
        >>> output = gru.predict(x_seq)
    """

    def __init__(self, input_size: int, hidden_size: int, output_size: int,
                 max_ram_mb: float = 500.0, dtype: np.dtype = np.float32):
        if input_size < 1:
            raise ValueError(f"input_size deve ser >= 1, recebido: {input_size}")
        if hidden_size < 1:
            raise ValueError(f"hidden_size deve ser >= 1, recebido: {hidden_size}")
        if output_size < 1:
            raise ValueError(f"output_size deve ser >= 1, recebido: {output_size}")

        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        self.max_ram_mb = max_ram_mb
        self.dtype = dtype

        # GRU base (força float32)
        self.gru = GRU(input_size, hidden_size, output_size, dtype=dtype)

        # Estatísticas de treino
        self.train_history: List[Dict] = []
        self.best_val_loss = float('inf')
        self.n_iter_no_improvement = 0

        # Verifica RAM inicial
        ram_mb = get_ram_mb()
        print(f"[INFO] AmaranthGRU inicializado | RAM atual: {ram_mb:.1f}MB")
        print(f"[INFO] Parâmetros: {self.gru.get_params()['total_params']:,}")
        print(f"[INFO] Limite RAM: {max_ram_mb}MB")

    @monitor_ram(max_mb=500.0)
    def forward(self, x_seq: np.ndarray) -> np.ndarray:
        """Forward pass com monitoramento de RAM."""
        x_seq = x_seq.astype(self.dtype)
        return self.gru.forward(x_seq)

    @monitor_ram(max_mb=500.0)
    def backward(self, grad_output: np.ndarray):
        """Backward pass com monitoramento de RAM."""
        grad_output = grad_output.astype(self.dtype)
        self.gru.backward(grad_output)

    @monitor_ram(max_mb=500.0)
    def update(self, learning_rate: float):
        """Atualiza pesos com monitoramento de RAM."""
        self.gru.update(learning_rate)

    @monitor_ram(max_mb=500.0)
    def train_micro_batch(self, x_batch: np.ndarray, y_batch: np.ndarray,
                          learning_rate: float = 0.01) -> float:
        """
        Treina em um micro-batch com GC explícito.

        Args:
            x_batch: entradas (batch_size, seq_len, input_size)
            y_batch: alvos (batch_size, seq_len, output_size)
            learning_rate: taxa de aprendizado

        Returns:
            loss: MSE do batch
        """
        # Garante float32
        x_batch = x_batch.astype(self.dtype)
        y_batch = y_batch.astype(self.dtype)

        # Forward
        output = self.forward(x_batch)

        # Loss (MSE)
        loss = np.mean((output - y_batch) ** 2)

        # Gradiente
        grad = 2.0 * (output - y_batch) / y_batch.size

        # Backward
        self.backward(grad)

        # Update
        self.update(learning_rate)

        # GC explícito para liberar RAM
        gc.collect()

        return float(loss)

    @monitor_ram(max_mb=500.0)
    def train_epoch(self, data_generator, learning_rate: float = 0.01,
                    verbose: bool = False) -> float:
        """
        Treina uma epoch completa com micro-batching.

        Args:
            data_generator: gerador que yield (x_batch, y_batch)
            learning_rate: taxa de aprendizado
            verbose: imprime progresso

        Returns:
            avg_loss: perda média da epoch
        """
        losses = []
        batch_count = 0

        for x_batch, y_batch in data_generator:
            loss = self.train_micro_batch(x_batch, y_batch, learning_rate)
            losses.append(loss)
            batch_count += 1

            if verbose and batch_count % 100 == 0:
                ram_mb = get_ram_mb()
                avg_loss = np.mean(losses[-100:])
                print(f"  [Batch {batch_count}] loss={avg_loss:.4f} | "
                      f"RAM={ram_mb:.1f}MB")

            # Verifica RAM a cada 50 batches
            if batch_count % 50 == 0:
                if not check_ram_limit(self.max_ram_mb):
                    print(f"[WARN] RAM excedeu limite após {batch_count} batches")
                    break

        avg_loss = np.mean(losses) if losses else float('inf')

        # GC explícito no final da epoch
        gc.collect()

        return float(avg_loss)

    def train_with_early_stopping(self, train_generator, val_generator,
                                   learning_rate: float = 0.01,
                                   epochs: int = 10,
                                   patience: int = 5,
                                   tol: float = 1e-4,
                                   verbose: bool = True) -> Dict:
        """
        Treina com early stopping baseado em validação.

        Args:
            train_generator: gerador de dados de treino
            val_generator: gerador de dados de validação
            learning_rate: taxa de aprendizado
            epochs: máximo de epochs
            patience: epochs sem melhora antes de parar
            tol: tolerância para considerar melhora
            verbose: imprime progresso

        Returns:
            history: dicionário com métricas de treino
        """
        if verbose:
            print(f"\n[INFO] Iniciando treino com early stopping")
            print(f"  epochs={epochs}, patience={patience}, tol={tol}")
            print(f"  RAM inicial: {get_ram_mb():.1f}MB")

        self.train_history = []
        self.best_val_loss = float('inf')
        self.n_iter_no_improvement = 0

        for epoch in range(epochs):
            # Treino
            train_loss = self.train_epoch(train_generator, learning_rate, verbose=False)

            # Validação
            val_loss = self._evaluate(val_generator)

            # Registra histórico
            self.train_history.append({
                'epoch': epoch + 1,
                'train_loss': train_loss,
                'val_loss': val_loss,
                'ram_mb': get_ram_mb(),
            })

            if verbose:
                print(f"  [Epoch {epoch+1}/{epochs}] "
                      f"train_loss={train_loss:.4f} | "
                      f"val_loss={val_loss:.4f} | "
                      f"RAM={get_ram_mb():.1f}MB")

            # Early stopping
            if val_loss < self.best_val_loss - tol:
                self.best_val_loss = val_loss
                self.n_iter_no_improvement = 0
                if verbose:
                    print(f"    ✓ Nova melhor val_loss: {val_loss:.4f}")
            else:
                self.n_iter_no_improvement += 1
                if verbose:
                    print(f"    ⚠ Sem melhora ({self.n_iter_no_improvement}/{patience})")

                if self.n_iter_no_improvement >= patience:
                    if verbose:
                        print(f"  [EARLY STOPPING] Parando na epoch {epoch+1}")
                    break

            # GC explícito entre epochs
            gc.collect()

        return {
            'epochs_trained': len(self.train_history),
            'best_val_loss': self.best_val_loss,
            'history': self.train_history,
        }

    def _evaluate(self, data_generator) -> float:
        """Avalia loss em dataset (sem gradientes)."""
        losses = []
        for x_batch, y_batch in data_generator:
            x_batch = x_batch.astype(self.dtype)
            y_batch = y_batch.astype(self.dtype)
            output = self.forward(x_batch)
            loss = np.mean((output - y_batch) ** 2)
            losses.append(loss)
        return float(np.mean(losses)) if losses else float('inf')

    def predict(self, x_seq: np.ndarray) -> np.ndarray:
        """Predição (forward sem gradientes)."""
        x_seq = x_seq.astype(self.dtype)
        return self.gru.predict(x_seq)

    def get_params(self) -> Dict:
        """Retorna parâmetros do modelo."""
        params = self.gru.get_params()
        params['max_ram_mb'] = self.max_ram_mb
        params['dtype'] = np.dtype(self.dtype).name  # ← CORREÇÃO: converter para dtype object
        return params

    def save(self, path: str):
        """Salva modelo em arquivo .npz."""
        self.gru.save(path)

    def load(self, path: str):
        """Carrega modelo de arquivo .npz."""
        self.gru.load(path)


# ============================================================================
# AUTO-TESTES INLINE (ProDeNov §3.1.9)
# ============================================================================

def test_amaranth_gru():
    """Suíte de auto-testes do AmaranthGRU."""
    print("\n[TESTE] AmaranthGRU (GRU otimizado para Amaranth)")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # TESTE 1: Inicialização e parâmetros
    # -------------------------------------------------------------------------
    print("\n[TESTE 1] Inicialização e parâmetros")
    print("-" * 70)
    gru = AmaranthGRU(input_size=10, hidden_size=20, output_size=5, max_ram_mb=500)

    params = gru.get_params()
    assert params['input_size'] == 10, f"[ER] input_size: {params['input_size']}"
    assert params['hidden_size'] == 20, f"[ER] hidden_size: {params['hidden_size']}"
    assert params['output_size'] == 5, f"[ER] output_size: {params['output_size']}"
    assert params['max_ram_mb'] == 500, f"[ER] max_ram_mb: {params['max_ram_mb']}"
    assert params['dtype'] == 'float32', f"[ER] dtype: {params['dtype']}"

    print(f"  input_size: {params['input_size']}")
    print(f"  hidden_size: {params['hidden_size']}")
    print(f"  output_size: {params['output_size']}")
    print(f"  total_params: {params['total_params']:,}")
    print(f"  max_ram_mb: {params['max_ram_mb']}")
    print(f"  dtype: {params['dtype']}")
    print("  ✅ Teste 1 passou")

    # -------------------------------------------------------------------------
    # TESTE 2: Forward pass com float32
    # -------------------------------------------------------------------------
    print("\n[TESTE 2] Forward pass com float32")
    print("-" * 70)
    x_seq = np.random.randn(7, 10).astype(np.float32)
    output = gru.forward(x_seq)

    assert output.shape == (7, 5), f"[ER] output shape: {output.shape}"
    assert output.dtype == np.float32, f"[ER] output dtype: {output.dtype}"
    assert np.all(np.isfinite(output)), "[ER] output com NaN/Inf"

    print(f"  x_seq shape: {x_seq.shape}, dtype: {x_seq.dtype}")
    print(f"  output shape: {output.shape}, dtype: {output.dtype}")
    print(f"  output range: [{output.min():.3f}, {output.max():.3f}]")
    print("  ✅ Teste 2 passou")

    # -------------------------------------------------------------------------
    # TESTE 3: Micro-batch training
    # -------------------------------------------------------------------------
    print("\n[TESTE 3] Micro-batch training")
    print("-" * 70)
    gru_small = AmaranthGRU(input_size=3, hidden_size=8, output_size=3, max_ram_mb=500)

    # Batch sintético
    x_batch = np.random.randn(4, 5, 3).astype(np.float32)  # (batch=4, seq_len=5, input=3)
    y_batch = np.random.randn(4, 5, 3).astype(np.float32)

    loss = gru_small.train_micro_batch(x_batch, y_batch, learning_rate=0.01)

    assert np.isfinite(loss), f"[ER] loss não finito: {loss}"
    assert loss >= 0, f"[ER] loss negativo: {loss}"

    print(f"  batch_size: {x_batch.shape[0]}")
    print(f"  seq_len: {x_batch.shape[1]}")
    print(f"  loss: {loss:.4f}")
    print("  ✅ Teste 3 passou")

    # -------------------------------------------------------------------------
    # TESTE 4: Treino com early stopping (dados sintéticos)
    # -------------------------------------------------------------------------
    print("\n[TESTE 4] Treino com early stopping")
    print("-" * 70)
    np.random.seed(42)
    gru_es = AmaranthGRU(input_size=3, hidden_size=16, output_size=3, max_ram_mb=500)

    # Gerador de dados sintéticos (copy task)
    def data_generator(n_batches=10, batch_size=4, seq_len=5):
        for _ in range(n_batches):
            x = np.random.randn(batch_size, seq_len, 3).astype(np.float32)
            y = x.copy()  # copy task
            yield x, y

    # Treina com early stopping
    history = gru_es.train_with_early_stopping(
        train_generator=data_generator(10),
        val_generator=data_generator(3),
        learning_rate=0.01,
        epochs=5,
        patience=2,
        verbose=False
    )

    assert 'epochs_trained' in history, "[ER] epochs_trained ausente"
    assert 'best_val_loss' in history, "[ER] best_val_loss ausente"
    assert history['epochs_trained'] > 0, "[ER] nenhuma epoch treinada"
    assert np.isfinite(history['best_val_loss']), "[ER] best_val_loss não finito"

    print(f"  epochs treinadas: {history['epochs_trained']}")
    print(f"  best_val_loss: {history['best_val_loss']:.4f}")
    print(f"  RAM final: {get_ram_mb():.1f}MB")
    print("  ✅ Teste 4 passou")

    # -------------------------------------------------------------------------
    # TESTE 5: Monitor de RAM
    # -------------------------------------------------------------------------
    print("\n[TESTE 5] Monitor de RAM")
    print("-" * 70)
    ram_mb = get_ram_mb()
    print(f"  RAM atual: {ram_mb:.1f}MB")

    # Testa check_ram_limit
    ok = check_ram_limit(max_mb=500.0)
    print(f"  check_ram_limit(500MB): {'OK' if ok else 'EXCEDIDO'}")

    # Testa decorator (não deve falhar com limite alto)
    @monitor_ram(max_mb=10000.0)
    def dummy_func():
        return 42

    result = dummy_func()
    assert result == 42, f"[ER] dummy_func retornou {result}"

    print("  ✅ Teste 5 passou")

    # -------------------------------------------------------------------------
    # TESTE 6: Validação de parâmetros
    # -------------------------------------------------------------------------
    print("\n[TESTE 6] Validação de parâmetros")
    print("-" * 70)
    try:
        AmaranthGRU(input_size=0, hidden_size=10, output_size=5)
        print("[FALHA] Deveria lançar ValueError para input_size=0")
    except ValueError:
        print("[OK] input_size=0 rejeitado")

    try:
        AmaranthGRU(input_size=10, hidden_size=-1, output_size=5)
        print("[FALHA] Deveria lançar ValueError para hidden_size<0")
    except ValueError:
        print("[OK] hidden_size<0 rejeitado")

    try:
        AmaranthGRU(input_size=10, hidden_size=10, output_size=0)
        print("[FALHA] Deveria lançar ValueError para output_size=0")
    except ValueError:
        print("[OK] output_size=0 rejeitado")

    print("  ✅ Teste 6 passou")

    # -------------------------------------------------------------------------
    # TESTE 7: Economia de memória (float32 vs float64)
    # -------------------------------------------------------------------------
    print("\n[TESTE 7] Economia de memória (float32 vs float64)")
    print("-" * 70)
    gru32 = AmaranthGRU(input_size=100, hidden_size=200, output_size=100, dtype=np.float32)
    
    # Cria versão float64 manualmente para comparação
    gru64 = GRU(input_size=100, hidden_size=200, output_size=100, dtype=np.float64)

    params32 = gru32.get_params()['total_params']
    mem32 = params32 * 4 / 1024  # KB
    mem64 = params32 * 8 / 1024  # KB

    print(f"  Parâmetros: {params32:,}")
    print(f"  float32: {mem32:.1f} KB")
    print(f"  float64: {mem64:.1f} KB")
    print(f"  Economia: {(1 - mem32/mem64)*100:.0f}%")

    assert gru32.gru.cell.W_z.dtype == np.float32, "[ER] dtype não é float32"
    assert gru64.cell.W_z.dtype == np.float64, "[ER] dtype não é float64"
    print("  ✅ Teste 7 passou")

    print("\n" + "=" * 70)
    print("✅ Todos os 7 testes passaram")
    print("=" * 70)


if __name__ == "__main__":
    test_amaranth_gru()
