# doxoade/research/machine_learning/ml_experiments/exp_gc_stress_real.py
"""
Benchmark de Estresse REAL: Treino completo com dados do SQLite.

Objetivo: Medir impacto do GC Buffer Pool em cenário real de treino,
com diferentes tamanhos de batch e hidden_size.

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

try:
    import psutil
    def get_ram_mb():
        return psutil.Process().memory_info().rss / 1024 / 1024
except ImportError:
    def get_ram_mb():
        return 0.0

from doxoade.research.machine_learning.ml_core.from_scratch.command_predictor import CommandPredictor
from doxoade.research.machine_learning.ml_core.data.sequence_generator import CommandSequenceGenerator


def benchmark_training_stress(
    batch_size: int,
    hidden_size: int,
    epochs: int = 2,
    max_batches: int = None,
):
    """Treino de estresse com dados reais."""
    print(f"\n[TESTE] batch_size={batch_size}, hidden_size={hidden_size}")
    print("-" * 70)
    
    # Inicializar gerador
    gen = CommandSequenceGenerator(seq_len=3, batch_size=batch_size, min_freq=2)
    gen.build_vocab()
    vocab_size = gen.vocab_size
    
    # Inicializar modelo
    predictor = CommandPredictor(
        vocab_size=vocab_size,
        hidden_size=hidden_size,
        seq_len=3,
        learning_rate=0.01
    )
    
    # Treinar
    ram_before = get_ram_mb()
    t0 = time.perf_counter()
    
    total_batches = 0
    total_loss = 0.0
    
    for epoch in range(epochs):
        for X_batch, y_batch in gen.stream_batches():
            # y_batch tem shape (batch, seq_len) - pegar último como target
            target_ids = y_batch[:, -1]
            
            metrics = predictor.train_batch(X_batch, target_ids)
            total_loss += metrics['loss']
            total_batches += 1
            
            if max_batches and total_batches >= max_batches:
                break
        
        if max_batches and total_batches >= max_batches:
            break
    
    elapsed = time.perf_counter() - t0
    ram_after = get_ram_mb()
    
    avg_loss = total_loss / max(total_batches, 1)
    ms_per_batch = (elapsed * 1000) / max(total_batches, 1)
    
    print(f"  Batches: {total_batches}")
    print(f"  Tempo total: {elapsed:.2f}s")
    print(f"  Tempo/batch: {ms_per_batch:.2f}ms")
    print(f"  Loss médio: {avg_loss:.4f}")
    print(f"  RAM delta: {ram_after - ram_before:.2f}MB")
    
    return {
        'batches': total_batches,
        'time_s': elapsed,
        'ms_per_batch': ms_per_batch,
        'avg_loss': avg_loss,
        'ram_delta_mb': ram_after - ram_before,
    }


def main():
    print("\n" + "=" * 70)
    print("🔥 BENCHMARK DE ESTRESSE REAL: GC Buffer Pool vs NumPy")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    # Matriz de testes: (batch_size, hidden_size, max_batches)
    test_configs = [
        # Pequeno (deve usar NumPy direto)
        (8, 16, 200),
        # Médio (threshold)
        (16, 32, 200),
        # Grande (deve usar GC)
        (32, 64, 200),
        # Muito grande (estresse máximo)
        (64, 128, 100),
    ]
    
    results = []
    
    for batch_size, hidden_size, max_batches in test_configs:
        result = benchmark_training_stress(
            batch_size=batch_size,
            hidden_size=hidden_size,
            epochs=1,
            max_batches=max_batches
        )
        result['config'] = (batch_size, hidden_size)
        results.append(result)
    
    # Resumo
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    print(f"{'Config':<20} {'Batches':<10} {'ms/batch':<12} {'Loss':<10} {'RAM Δ':<10}")
    print("-" * 70)
    
    for r in results:
        config = f"{r['config'][0]}x{r['config'][1]}"
        print(f"{config:<20} {r['batches']:<10} {r['ms_per_batch']:<12.2f} "
              f"{r['avg_loss']:<10.4f} {r['ram_delta_mb']:<10.2f}MB")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
