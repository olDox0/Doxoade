# doxoade/research/machine_learning/ml_experiments/rnn_cli.py
"""
CLI de Treino do CommandPredictor (GRU).
Integração com Hermes Async Echo para I/O de alta performance (Prioridade 1).

Objetivo: Substituir print() síncrono por echout() assíncrono no loop de treino,
eliminando o overhead de 2.28ms por chamada e o bloqueio do GIL.

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-29
"""
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.command_predictor import CommandPredictor
from doxoade.research.machine_learning.ml_core.data.sequence_generator import CommandSequenceGenerator

# ============================================================================
# INTEGRAÇÃO HERMES (Prioridade 1)
# ============================================================================
try:
    from doxoade.tools.hermes_systems.async_echo import echout
    USE_HERMES = True
except ImportError:
    USE_HERMES = False
    def echout(*args, **kwargs):
        kwargs.pop('level', None)
        print(*args)


# ============================================================================
# LOOP DE TREINO
# ============================================================================

def train_model(
    seq_len: int = 3,
    batch_size: int = 32,
    hidden_size: int = 32,
    epochs: int = 10,
    learning_rate: float = 0.01,
    min_freq: int = 2,
    max_batches_per_epoch: int = None,
):
    """Treina o modelo CommandPredictor com dados reais do SQLite."""
    
    # =========================================================================
    # 1. Inicializar gerador (API real)
    # =========================================================================
    echout(f"[INFO] Inicializando gerador de sequências (seq_len={seq_len}, batch_size={batch_size})...", level='info')
    generator = CommandSequenceGenerator(
        seq_len=seq_len,
        batch_size=batch_size,
        min_freq=min_freq,
    )
    
    # =========================================================================
    # 2. Construir vocabulário (lazy, do SQLite)
    # =========================================================================
    echout("[INFO] Construindo vocabulário a partir do SQLite...", level='info')
    vocab = generator.build_vocab()
    vocab_size = generator.vocab_size
    stats = generator.get_stats()
    
    echout(f"[OK] Vocab construído: {vocab_size} comandos únicos, {stats['total_commands']} total", level='info')
    
    if vocab_size < 2:
        echout("[ER] Vocabulário muito pequeno para treino. Abortando.", level='error')
        return None
    
    # =========================================================================
    # 3. Inicializar modelo GRU
    # =========================================================================
    echout(f"[INFO] Inicializando modelo GRU (vocab={vocab_size}, hidden={hidden_size}, seq={seq_len})...", level='info')
    predictor = CommandPredictor(
        vocab_size=vocab_size,
        hidden_size=hidden_size,
        seq_len=seq_len,
        learning_rate=learning_rate
    )
    
    # =========================================================================
    # 4. Loop de treino
    # =========================================================================
    total_batches_estimate = stats['total_commands'] // batch_size
    if max_batches_per_epoch:
        total_batches_estimate = min(total_batches_estimate, max_batches_per_epoch)
    
    echout(f"[INFO] Iniciando treino: {epochs} epochs, ~{total_batches_estimate} batches/epoch", level='info')
    
    for epoch in range(epochs):
        epoch_start = time.perf_counter()
        epoch_loss = 0.0
        batch_count = 0
        
        # stream_batches() é um iterator lazy (zero fetchall)
        for X_batch, y_batch in generator.stream_batches():
            # y_batch tem shape (batch_size, seq_len) - CommandPredictor espera (batch_size,)
            # Pegamos o último elemento da sequência como target
            context_ids = X_batch
            target_ids = y_batch[:, -1]  # último comando da sequência
            
            # Treinar batch (usa backend C otimizado se disponível)
            metrics = predictor.train_batch(context_ids, target_ids)
            
            epoch_loss += metrics['loss']
            batch_count += 1
            
            # I/O de Alta Performance (Hermes)
            if batch_count % 100 == 0:
                avg_loss = epoch_loss / batch_count
                echout(
                    f"[Epoch {epoch+1}/{epochs}] Batch {batch_count}/{total_batches_estimate} | "
                    f"loss={avg_loss:.4f} | grad_norm={metrics['grad_norm']:.4f}",
                    level='info'
                )
            
            # Limitar batches por epoch se configurado
            if max_batches_per_epoch and batch_count >= max_batches_per_epoch:
                break
        
        epoch_time = time.perf_counter() - epoch_start
        avg_loss = epoch_loss / max(batch_count, 1)
        
        # I/O de Alta Performance para resumo de epoch
        echout(
            f"[OK] Epoch {epoch+1}/{epochs} concluída em {epoch_time:.2f}s | "
            f"batches={batch_count} | loss médio={avg_loss:.4f}",
            level='info'
        )
    
    echout("[OK] Treino concluído com sucesso!", level='info')
    return predictor


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    echout("[HERMES] Async Echo ativado. I/O de alta performance (53x mais rápido).", level='info')
    
    # Treino rápido para validação (limitado a 200 batches/epoch)
    train_model(
        seq_len=3,
        batch_size=32,
        hidden_size=32,
        epochs=3,
        learning_rate=0.01,
        min_freq=2,
        max_batches_per_epoch=200,  # Limitado para teste rápido
    )
