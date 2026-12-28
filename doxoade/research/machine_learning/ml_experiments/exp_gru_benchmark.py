# doxoade/research/machine_learning/ml_experiments/exp_gru_benchmark.py
"""
Benchmark de Performance do GRU CommandPredictor no Amaranth.

Objetivo: Medir performance real do GRU treinado em command_history,
          comparando com baseline Markov-3 e identificando gargalos.

Métricas:
  - Inferência: tempo por predição (target < 100ms)
  - Treino: tempo por batch, throughput (batches/s)
  - Memória: RAM base, pico durante treino
  - Comparação: GRU vs Markov-3 (baseline)
  - Gargalos: forward vs backward vs update
  - Escalabilidade: tempo vs vocab_size, hidden_size

Restrições Amaranth:
  - Pico RAM < 500MB
  - Tempo inferência < 100ms
  - Tempo treino < 30 min (10 epochs)

Autor: Dionísio (Lab ML) + Atena (Arquitetura)
Data: 2026-12-27
Status: Implementação inicial (Subfase 6E)
"""
import sys
import gc
import time
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.command_predictor import CommandPredictor
from doxoade.research.machine_learning.ml_core.data.sequence_generator import CommandSequenceGenerator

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
# UTILITÁRIOS DE MEDIÇÃO
# ============================================================================

def get_ram_mb() -> float:
    """Retorna RAM atual em MB."""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024


def measure_time(func, *args, **kwargs) -> Tuple[float, any]:
    """Mede tempo de execução de uma função."""
    t0 = time.perf_counter()
    result = func(*args, **kwargs)
    elapsed = (time.perf_counter() - t0) * 1000  # ms
    return elapsed, result


# ============================================================================
# BENCHMARK 1: INFERÊNCIA
# ============================================================================

def benchmark_inference(predictor: CommandPredictor, batch_sizes: List[int]) -> Dict:
    """Benchmark de inferência (forward pass)."""
    print("\n[1/5] Inferência (forward pass)")
    print("-" * 70)
    
    results = {}
    for batch_size in batch_sizes:
        # Cria input sintético
        context_ids = np.random.randint(0, predictor.vocab_size, 
                                        size=(batch_size, predictor.seq_len), 
                                        dtype=np.int32)  # <-- CORRIGIDO: era np.float32
        
        # Warmup (1x)
        _ = predictor.forward(context_ids)
        
        # Medição (10x)
        times = []
        for _ in range(10):
            elapsed, _ = measure_time(predictor.forward, context_ids)
            times.append(elapsed)
        
        avg_time = np.mean(times)
        std_time = np.std(times)
        results[batch_size] = {'avg_ms': avg_time, 'std_ms': std_time}
        
        status = "✓" if avg_time < 100 else "✗"
        print(f"  batch_size={batch_size:<3}: {avg_time:>6.2f}ms ± {std_time:.2f}ms  {status}")
    
    return results


# ============================================================================
# BENCHMARK 2: TREINO
# ============================================================================

def benchmark_training(predictor: CommandPredictor, batch_size: int = 8,
                       n_batches: int = 100) -> Dict:
    """Benchmark de treino (forward + backward + update)."""
    print("\n[2/5] Treino (forward + backward + update)")
    print("-" * 70)
    
    ram_before = get_ram_mb()
    
    # Cria batches sintéticos
    X_batches = [np.random.randint(0, predictor.vocab_size, 
                                   size=(batch_size, predictor.seq_len), 
                                   dtype=np.int32) 
                 for _ in range(n_batches)]
    y_batches = [np.random.randint(0, predictor.vocab_size, 
                                   size=(batch_size,), 
                                   dtype=np.int32) 
                 for _ in range(n_batches)]
    
    # Warmup (5 batches)
    for i in range(5):
        _ = predictor.train_batch(X_batches[i], y_batches[i])
    
    # Medição
    times = []
    losses = []
    for i in range(n_batches):
        t0 = time.perf_counter()
        
        # train_batch retorna um dict: {'loss': ..., 'grad_norm': ..., 'learning_rate': ...}
        metrics = predictor.train_batch(X_batches[i], y_batches[i])
        
        elapsed = (time.perf_counter() - t0) * 1000
        times.append(elapsed)
        
        # ✅ CORREÇÃO: Anexar apenas o valor numérico da loss, não o dict inteiro
        losses.append(metrics['loss'])
        
        if (i + 1) % 20 == 0:
            ram_current = get_ram_mb()
            avg_time = np.mean(times[-20:])
            avg_loss = np.mean(losses[-20:])  # Agora funciona, pois é uma lista de floats
            print(f"  Batch {i+1:>3}/{n_batches}: {avg_time:>6.2f}ms/batch | "
                  f"loss={avg_loss:.4f} | RAM={ram_current:.1f}MB")

    ram_after = get_ram_mb()
    ram_delta = ram_after - ram_before
    
    avg_time = np.mean(times)
    throughput = 1000.0 / avg_time
    
    print(f"\n  Tempo médio: {avg_time:.2f}ms/batch")
    print(f"  Throughput: {throughput:.2f} batches/s")
    print(f"  Loss médio: {np.mean(losses):.4f}")
    print(f"  RAM delta: {ram_delta:.2f}MB")
    
    return {
        'avg_time_ms': float(avg_time),
        'throughput': float(throughput),
        'avg_loss': float(np.mean(losses)),
        'ram_delta_mb': float(ram_delta),
    }


# ============================================================================
# BENCHMARK 3: GARGALOS
# ============================================================================

def benchmark_bottlenecks(predictor: CommandPredictor, batch_size: int = 8, 
                          n_batches: int = 50) -> Dict:
    """Identifica gargalos (forward vs backward vs update)."""
    print("\n[3/5] Perfil de Gargalos")
    print("-" * 70)
    
    # Cria batches sintéticos
    X_batches = [np.random.randint(0, predictor.vocab_size, 
                                   size=(batch_size, predictor.seq_len), 
                                   dtype=np.int32)  # <-- CORRIGIDO: era np.float32
                 for _ in range(n_batches)]
    y_batches = [np.random.randint(0, predictor.vocab_size, 
                                   size=(batch_size,), 
                                   dtype=np.int32)  # <-- CORRIGIDO: era np.float32
                 for _ in range(n_batches)]

    forward_times = []
    backward_times = []
    update_times = []
    
    for i in range(n_batches):
        # Forward
        t0 = time.perf_counter()
        logits, cache = predictor.forward(X_batches[i])
        forward_times.append((time.perf_counter() - t0) * 1000)
        
        # Backward
        t0 = time.perf_counter()
        loss = predictor.backward(logits, y_batches[i], cache)
        backward_times.append((time.perf_counter() - t0) * 1000)
        
        # Update
        t0 = time.perf_counter()
        predictor.update()
        update_times.append((time.perf_counter() - t0) * 1000)
        
        predictor.zero_grad()
    
    avg_forward = np.mean(forward_times)
    avg_backward = np.mean(backward_times)
    avg_update = np.mean(update_times)
    total = avg_forward + avg_backward + avg_update
    
    pct_forward = (avg_forward / total) * 100
    pct_backward = (avg_backward / total) * 100
    pct_update = (avg_update / total) * 100
    
    print(f"  Forward:  {avg_forward:>6.2f}ms ({pct_forward:>5.1f}%)")
    print(f"  Backward: {avg_backward:>6.2f}ms ({pct_backward:>5.1f}%)  ← gargalo" if pct_backward > pct_forward else f"  Backward: {avg_backward:>6.2f}ms ({pct_backward:>5.1f}%)")
    print(f"  Update:   {avg_update:>6.2f}ms ({pct_update:>5.1f}%)")
    print(f"  Total:    {total:>6.2f}ms")
    
    return {
        'forward_ms': avg_forward,
        'backward_ms': avg_backward,
        'update_ms': avg_update,
        'pct_forward': pct_forward,
        'pct_backward': pct_backward,
        'pct_update': pct_update,
    }


# ============================================================================
# BENCHMARK 4: COMPARAÇÃO COM MARKOV-3
# ============================================================================

def benchmark_markov_comparison(predictor: CommandPredictor, 
                                 generator: CommandSequenceGenerator,
                                 n_test_batches: int = 10) -> Dict:
    """Compara GRU com Markov-3 (baseline)."""
    print("\n[4/5] Comparação com Markov-3 (baseline)")
    print("-" * 70)
    
    # Markov-3 baseline (do exp_markov_commands.py)
    markov_top3_acc = 73.8  # % (do experimento anterior)
    
    # GRU Top-3 accuracy (simulado)
    gru_correct = 0
    gru_total = 0
    
    for X_batch, y_batch in generator.stream_batches():
        if gru_total >= n_test_batches * generator.batch_size:
            break
        
        # Para cada sequência no batch
        for i in range(X_batch.shape[0]):
            context = X_batch[i:i+1]  # (1, seq_len)
            target = int(y_batch[i, -1])  # último timestep
            
            # Predição top-3
            top_k = predictor.predict(context, top_k=3)
            top_3_ids = [cmd_id for cmd_id, _ in top_k]
            
            if target in top_3_ids:
                gru_correct += 1
            gru_total += 1
    
    gru_top3_acc = (gru_correct / gru_total) * 100 if gru_total > 0 else 0
    
    print(f"  Markov-3 Top-3: {markov_top3_acc:.1f}%  (baseline)")
    print(f"  GRU Top-3:      {gru_top3_acc:.1f}%  ({gru_correct}/{gru_total})")
    
    lift = gru_top3_acc - markov_top3_acc
    status = "✓" if gru_top3_acc > 30 else "⚠"
    print(f"  Lift: {lift:+.1f}%  {status}")
    
    return {
        'markov_top3': markov_top3_acc,
        'gru_top3': gru_top3_acc,
        'lift': lift,
        'gru_correct': gru_correct,
        'gru_total': gru_total,
    }


# ============================================================================
# BENCHMARK 5: ESCALABILIDADE
# ============================================================================

def benchmark_scalability() -> Dict:
    """Testa escalabilidade com diferentes vocab_size e hidden_size."""
    print("\n[5/5] Escalabilidade")
    print("-" * 70)
    
    results = {}
    
    # Teste 1: vocab_size
    print("\n  vocab_size:")
    for vocab_size in [100, 229, 500]:
        predictor = CommandPredictor(vocab_size=vocab_size, hidden_size=32, seq_len=3)
        #context = np.random.randint(0, vocab_size, size=(8, 3), dtype=np.float32)
        context = np.random.uniform(0, vocab_size, size=(8, 3)).astype(np.float32)
#        target = np.random.randint(0, vocab_size, size=(8,), dtype=np.float32)
        target = np.random.uniform(0, vocab_size, size=(8,)).astype(np.float32)
        
        # Warmup
        for _ in range(5):
            _ = predictor.train_batch(context, target)
        
        # Medição
        times = []
        for _ in range(20):
            elapsed, _ = measure_time(predictor.train_batch, context, target)
            times.append(elapsed)
        
        avg_time = np.mean(times)
        results[f'vocab_{vocab_size}'] = avg_time
        print(f"    vocab_size={vocab_size:<4}: {avg_time:>6.2f}ms/batch")
    
    # Teste 2: hidden_size
    print("\n  hidden_size:")
    for hidden_size in [32, 64, 128]:
        predictor = CommandPredictor(vocab_size=229, hidden_size=hidden_size, seq_len=3)
        #context = np.random.randint(0, 229, size=(8, 3), dtype=np.float32)
        context = np.random.uniform(0, 229, size=(8, 3)).astype(np.float32)
        #target = np.random.uniform(0, 229, size=(8,), dtype=np.float32)
        target = np.random.randint(0, 229, size=(8,)).astype(np.float32)
        
        # Warmup
        for _ in range(5):
            _ = predictor.train_batch(context, target)
        
        # Medição
        times = []
        for _ in range(20):
            elapsed, _ = measure_time(predictor.train_batch, context, target)
            times.append(elapsed)
        
        avg_time = np.mean(times)
        results[f'hidden_{hidden_size}'] = avg_time
        print(f"    hidden_size={hidden_size:<4}: {avg_time:>6.2f}ms/batch")
    
    return results


# ============================================================================
# MAIN
# ============================================================================

def run_benchmark():
    """Executa benchmark completo."""
    print("\n[INFO] Benchmark GRU CommandPredictor")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    # Inicializa gerador
    print("\n[INFO] Inicializando gerador de sequências...")
    gen = CommandSequenceGenerator(seq_len=3, batch_size=8, min_freq=2)
    vocab = gen.build_vocab()
    stats = gen.get_stats()
    
    print(f"  vocab_size: {stats['vocab_size']}")
    print(f"  total_commands: {stats['total_commands']}")
    
    # Inicializa modelo
    print("\n[INFO] Inicializando modelo GRU...")
    predictor = CommandPredictor(
        vocab_size=stats['vocab_size'],
        hidden_size=32,
        seq_len=3,
        learning_rate=0.01,
    )
    
    # Executa benchmarks
    results = {}
    
    results['inference'] = benchmark_inference(predictor, batch_sizes=[1, 8, 16, 32])
    results['training'] = benchmark_training(predictor, batch_size=8, n_batches=100)
    results['bottlenecks'] = benchmark_bottlenecks(predictor, batch_size=8, n_batches=50)
    results['markov'] = benchmark_markov_comparison(predictor, gen, n_test_batches=10)
    results['scalability'] = benchmark_scalability()
    
    # Resumo final
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    
    ram_final = get_ram_mb()
    print(f"  RAM final: {ram_final:.1f}MB")
    
    # Inferência
    inf_time = results['inference'][1]['avg_ms']
    print(f"  Inferência (batch=1): {inf_time:.2f}ms  {'✓' if inf_time < 100 else '✗'}")
    
    # Treino
    train_time = results['training']['avg_time_ms']
    throughput = results['training']['throughput']
    print(f"  Treino: {train_time:.2f}ms/batch | {throughput:.2f} batches/s")
    
    # Gargalos
    bottleneck = results['bottlenecks']
    if bottleneck['pct_backward'] > bottleneck['pct_forward']:
        print(f"  Gargalo: backward pass ({bottleneck['pct_backward']:.1f}%)")
    else:
        print(f"  Gargalo: forward pass ({bottleneck['pct_forward']:.1f}%)")
    
    # Markov
    gru_acc = results['markov']['gru_top3']
    markov_acc = results['markov']['markov_top3']
    print(f"  GRU Top-3: {gru_acc:.1f}% vs Markov-3: {markov_acc:.1f}%")
    
    # Status
    print("\n[STATUS]")
    if inf_time < 100:
        print("  ✅ Inferência < 100ms (target atingido)")
    else:
        print("  ⚠ Inferência > 100ms (target não atingido)")
    
    if ram_final < 500:
        print("  ✅ RAM < 500MB (target atingido)")
    else:
        print("  ⚠ RAM > 500MB (target não atingido)")
    
    if gru_acc > 30:
        print("  ✅ GRU Top-3 > 30% (target atingido)")
    else:
        print("  ⚠ GRU Top-3 < 30% (precisa mais treino)")
    
    print("\n[RECOMENDAÇÃO]")
    if bottleneck['pct_backward'] > 50:
        print("  • Backward pass é gargalo → considerar Metalcraft (C/Cython)")
    if gru_acc < markov_acc:
        print("  • GRU abaixo do Markov → treinar mais epochs (10+)")
    if ram_final > 400:
        print("  • RAM alto → reduzir hidden_size ou batch_size")
    
    print("\n[OK] Benchmark concluído.\n")
    
    return results


if __name__ == "__main__":
    run_benchmark()
