# doxoade/research/machine_learning/ml_experiments/exp_strap_benchmark_short.py
"""
Benchmark Curto com Telemetria Completa para STRAP v2.

Objetivo: Identificar gargalos com treino curto (50 batches) e telemetria detalhada.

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

try:
    from doxoade.tools.hermes_systems.async_echo import echout
    USE_HERMES = True
except ImportError:
    USE_HERMES = False
    def echout(*args, **kwargs):
        kwargs.pop('level', None)
        print(*args)


def benchmark_short_with_telemetry(max_batches: int = 50):
    """Treino curto com telemetria completa."""
    echout(f"[INFO] Iniciando benchmark curto ({max_batches} batches)", level='info')
    
    # Inicializar gerador
    gen = CommandSequenceGenerator(seq_len=3, batch_size=32, min_freq=2)
    gen.build_vocab()
    vocab_size = gen.vocab_size
    
    # Inicializar modelo
    predictor = CommandPredictor(
        vocab_size=vocab_size,
        hidden_size=32,
        seq_len=3,
        learning_rate=0.01
    )
    
    # Telemetria
    ram_before = get_ram_mb()
    t_start = time.perf_counter()
    
    batch_times = []
    forward_times = []
    backward_times = []
    update_times = []
    losses = []
    
    batch_count = 0
    for X_batch, y_batch in gen.stream_batches():
        if batch_count >= max_batches:
            break
        
        target_ids = y_batch[:, -1]
        
        # Medir forward
        t0 = time.perf_counter()
        logits, cache = predictor.forward(X_batch)
        t1 = time.perf_counter()
        forward_time = (t1 - t0) * 1000
        
        # Medir backward
        loss = predictor.backward(logits, target_ids, cache)
        t2 = time.perf_counter()
        backward_time = (t2 - t1) * 1000
        
        # Medir update
        predictor.update()
        t3 = time.perf_counter()
        update_time = (t3 - t2) * 1000
        
        total_time = (t3 - t0) * 1000
        
        batch_times.append(total_time)
        forward_times.append(forward_time)
        backward_times.append(backward_time)
        update_times.append(update_time)
        losses.append(loss)
        
        batch_count += 1
        
        # Log a cada 10 batches
        if batch_count % 10 == 0:
            avg_loss = np.mean(losses[-10:])
            avg_total = np.mean(batch_times[-10:])
            avg_forward = np.mean(forward_times[-10:])
            avg_backward = np.mean(backward_times[-10:])
            
            echout(
                f"[Batch {batch_count}/{max_batches}] "
                f"loss={avg_loss:.4f} | "
                f"total={avg_total:.2f}ms (fwd={avg_forward:.2f}ms, bwd={avg_backward:.2f}ms)",
                level='info'
            )
    
    elapsed = time.perf_counter() - t_start
    ram_after = get_ram_mb()
    
    # Resumo
    echout("\n[RESUMO]", level='info')
    echout(f"  Batches: {batch_count}", level='info')
    echout(f"  Tempo total: {elapsed:.2f}s", level='info')
    echout(f"  Tempo médio/batch: {np.mean(batch_times):.2f}ms", level='info')
    echout(f"  Forward médio: {np.mean(forward_times):.2f}ms ({np.mean(forward_times)/np.mean(batch_times)*100:.1f}%)", level='info')
    echout(f"  Backward médio: {np.mean(backward_times):.2f}ms ({np.mean(backward_times)/np.mean(batch_times)*100:.1f}%)", level='info')
    echout(f"  Update médio: {np.mean(update_times):.2f}ms ({np.mean(update_times)/np.mean(batch_times)*100:.1f}%)", level='info')
    echout(f"  Loss médio: {np.mean(losses):.4f}", level='info')
    echout(f"  RAM delta: {ram_after - ram_before:.2f}MB", level='info')
    
    # Análise de gargalos
    echout("\n[ANÁLISE DE GARGALOS]", level='info')
    if np.mean(forward_times) > np.mean(backward_times):
        echout("  ⚠ Forward é o gargalo", level='warn')
    else:
        echout("  ⚠ Backward é o gargalo", level='warn')
    
    if np.mean(batch_times) > 50:
        echout("  ⚠ Tempo/batch > 50ms (lento para edge computing)", level='warn')
    else:
        echout("  ✅ Tempo/batch < 50ms (aceitável)", level='info')


if __name__ == "__main__":
    echout("[HERMES] Telemetria assíncrona ativada", level='info')
    benchmark_short_with_telemetry(max_batches=50)
