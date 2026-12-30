# doxoade/research/machine_learning/ml_experiments/exp_gc_stress_test.py
"""
Benchmark de Estresse: GC Buffer Pool vs NumPy em Condições Reais de Treino

Objetivo: Medir desempenho em cenários realistas de ML training:
  - Alta frequência de alocações (10k+ iterações)
  - Múltiplos buffers ativos simultaneamente
  - Buffers de tamanhos variados (pequenos a grandes)
  - Longa duração (simulando epochs completos)

Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
Data: 2026-12-28
"""
import sys
import time
import numpy as np
from pathlib import Path
import gc as python_gc

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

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


def get_ram_mb() -> float:
    """Retorna RAM atual em MB."""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024


def benchmark_stress_numpy(n_epochs: int = 10, batches_per_epoch: int = 1000):
    """
    Simula treino de ML com NumPy.
    Cada batch aloca buffers temporários (gradientes, ativações).
    """
    print(f"\n[TESTE 1] NumPy - Estresse ({n_epochs} epochs × {batches_per_epoch} batches)")
    print("-" * 70)
    
    # Dimensões típicas de GRU
    batch_size = 32
    hidden_size = 128
    input_size = 500
    seq_len = 10
    
    # Buffers temporários por batch
    buffer_specs = [
        ('grad_z', (batch_size, seq_len, hidden_size)),
        ('grad_h_tilde', (batch_size, seq_len, hidden_size)),
        ('grad_r', (batch_size, seq_len, hidden_size)),
        ('grad_concat', (batch_size, seq_len, input_size + hidden_size)),
        ('grad_concat_h', (batch_size, seq_len, input_size + hidden_size)),
        ('concat_h', (batch_size, seq_len, input_size + hidden_size)),
        ('concat', (batch_size, seq_len, input_size + hidden_size)),
        ('activations', (batch_size, seq_len, hidden_size)),
    ]
    
    ram_before = get_ram_mb()
    python_gc.collect()
    
    t0 = time.perf_counter()
    total_allocs = 0
    
    for epoch in range(n_epochs):
        for batch in range(batches_per_epoch):
            # Simula forward + backward
            buffers = {name: np.zeros(shape, dtype=np.float32) for name, shape in buffer_specs}
            total_allocs += len(buffer_specs)
            
            # Simula processamento
            _ = buffers['grad_z'] + buffers['grad_h_tilde']
            
            # Libera buffers (simula fim do batch)
            del buffers
            
            # Força GC a cada 100 batches (simula comportamento real)
            if batch % 100 == 0:
                python_gc.collect()
    
    t1 = time.perf_counter()
    
    ram_after = get_ram_mb()
    python_gc.collect()
    ram_final = get_ram_mb()
    
    elapsed_s = t1 - t0
    throughput = total_allocs / elapsed_s
    
    print(f"  Tempo total: {elapsed_s:.2f}s")
    print(f"  Total de alocações: {total_allocs:,}")
    print(f"  Throughput: {throughput:.0f} allocs/s")
    print(f"  Tempo médio por batch: {elapsed_s/(n_epochs*batches_per_epoch)*1000:.2f}ms")
    print(f"  RAM antes: {ram_before:.1f}MB")
    print(f"  RAM pico: {ram_after:.1f}MB")
    print(f"  RAM final (após GC): {ram_final:.1f}MB")
    print(f"  Fragmentação: {ram_final - ram_before:.2f}MB")
    
    return {
        'time_s': elapsed_s,
        'total_allocs': total_allocs,
        'throughput': throughput,
        'ram_fragmentation_mb': ram_final - ram_before,
    }


def benchmark_stress_gc(n_epochs: int = 10, batches_per_epoch: int = 1000):
    """
    Simula treino de ML com GC Buffer Pool.
    """
    print(f"\n[TESTE 2] GC Buffer Pool - Estresse ({n_epochs} epochs × {batches_per_epoch} batches)")
    print("-" * 70)
    
    try:
        from doxoade.research.machine_learning.native.gc_buffer_pool import (
            is_gc_available, GCBufferPool
        )
        
        if not is_gc_available():
            print("  [SKIP] GC Buffer Pool não disponível")
            return None
        
        # Dimensões típicas de GRU
        batch_size = 32
        hidden_size = 128
        input_size = 500
        seq_len = 10
        
        # Buffers temporários por batch
        buffer_specs = [
            ('grad_z', (batch_size, seq_len, hidden_size)),
            ('grad_h_tilde', (batch_size, seq_len, hidden_size)),
            ('grad_r', (batch_size, seq_len, hidden_size)),
            ('grad_concat', (batch_size, seq_len, input_size + hidden_size)),
            ('grad_concat_h', (batch_size, seq_len, input_size + hidden_size)),
            ('concat_h', (batch_size, seq_len, input_size + hidden_size)),
            ('concat', (batch_size, seq_len, input_size + hidden_size)),
            ('activations', (batch_size, seq_len, hidden_size)),
        ]
        
        # Calcula tamanho total necessário
        total_buffer_size = sum(np.prod(shape) * 4 for _, shape in buffer_specs)
        pool_size = total_buffer_size * 2  # 2x margem de segurança
        
        print(f"  Criando pool de {pool_size / 1024 / 1024:.1f}MB...")
        pool = GCBufferPool(pool_size=int(pool_size), max_buffers=10000)
        
        ram_before = get_ram_mb()
        python_gc.collect()
        
        t0 = time.perf_counter()
        total_allocs = 0
        
        for epoch in range(n_epochs):
            for batch in range(batches_per_epoch):
                # Simula forward + backward
                buffers = {}
                for name, shape in buffer_specs:
                    size = int(np.prod(shape) * 4)  # float32 = 4 bytes
                    ptr = pool.alloc(size)
                    buffers[name] = ptr
                    total_allocs += 1
                
                # Simula processamento (não faz nada com os buffers)
                
                # Libera buffers (simula fim do batch)
                for ptr in buffers.values():
                    pool.free(ptr)
                
                # Coleta buffers órfãos a cada 100 batches
                if batch % 100 == 0:
                    pool.collect()
        
        t1 = time.perf_counter()
        
        ram_after = get_ram_mb()
        python_gc.collect()
        ram_final = get_ram_mb()
        
        elapsed_s = t1 - t0
        throughput = total_allocs / elapsed_s
        
        # Estatísticas do pool
        stats = pool.get_stats()
        
        print(f"  Tempo total: {elapsed_s:.2f}s")
        print(f"  Total de alocações: {total_allocs:,}")
        print(f"  Throughput: {throughput:.0f} allocs/s")
        print(f"  Tempo médio por batch: {elapsed_s/(n_epochs*batches_per_epoch)*1000:.2f}ms")
        print(f"  RAM antes: {ram_before:.1f}MB")
        print(f"  RAM pico: {ram_after:.1f}MB")
        print(f"  RAM final (após GC): {ram_final:.1f}MB")
        print(f"  Fragmentação: {ram_final - ram_before:.2f}MB")
        print(f"  Estatísticas do pool: {stats}")
        
        return {
            'time_s': elapsed_s,
            'total_allocs': total_allocs,
            'throughput': throughput,
            'ram_fragmentation_mb': ram_final - ram_before,
        }
        
    except Exception as e:
        print(f"  [ER] Falha no benchmark GC: {e}")
        import traceback
        traceback.print_exc()
        return None


def benchmark_fragmentation_test(n_iterations: int = 100000):
    """
    Testa fragmentação de memória após muitas alocações/liberações.
    """
    print(f"\n[TESTE 3] Fragmentação ({n_iterations:,} alocações/liberações)")
    print("-" * 70)
    
    # NumPy
    print("\n  [NumPy]")
    ram_before = get_ram_mb()
    python_gc.collect()
    
    for i in range(n_iterations):
        # Aloca buffers de tamanhos variados
        size = (i % 10 + 1) * 1024  # 1KB a 10KB
        buf = np.zeros(size, dtype=np.float32)
        del buf
        
        if i % 10000 == 0:
            python_gc.collect()
    
    ram_after = get_ram_mb()
    python_gc.collect()
    ram_final = get_ram_mb()
    
    print(f"    RAM antes: {ram_before:.1f}MB")
    print(f"    RAM final: {ram_final:.1f}MB")
    print(f"    Fragmentação: {ram_final - ram_before:.2f}MB")
    
    numpy_frag = ram_final - ram_before
    
    # GC Buffer Pool
    try:
        from doxoade.research.machine_learning.native.gc_buffer_pool import (
            is_gc_available, GCBufferPool
        )
        
        if not is_gc_available():
            print("\n  [SKIP] GC Buffer Pool não disponível")
            return {'numpy': numpy_frag, 'gc': None}
        
        print("\n  [GC Buffer Pool]")
        pool = GCBufferPool(pool_size=100 * 1024 * 1024, max_buffers=10000)  # 100MB
        
        ram_before = get_ram_mb()
        python_gc.collect()
        
        for i in range(n_iterations):
            # Aloca buffers de tamanhos variados
            size = (i % 10 + 1) * 1024  # 1KB a 10KB
            ptr = pool.alloc(size)
            pool.free(ptr)
            
            if i % 10000 == 0:
                pool.collect()
        
        ram_after = get_ram_mb()
        python_gc.collect()
        ram_final = get_ram_mb()
        
        print(f"    RAM antes: {ram_before:.1f}MB")
        print(f"    RAM final: {ram_final:.1f}MB")
        print(f"    Fragmentação: {ram_final - ram_before:.2f}MB")
        
        gc_frag = ram_final - ram_before
        
        return {'numpy': numpy_frag, 'gc': gc_frag}
        
    except Exception as e:
        print(f"\n  [ER] Falha no teste de fragmentação GC: {e}")
        return {'numpy': numpy_frag, 'gc': None}


def main():
    """Executa benchmarks de estresse."""
    print("\n" + "=" * 70)
    print("🔥 BENCHMARK DE ESTRESSE: GC Buffer Pool vs NumPy")
    print("=" * 70)
    print(f"  RAM inicial: {get_ram_mb():.1f}MB")
    
    results = {}
    
    # Teste 1: Estresse com epochs
    results['stress_numpy'] = benchmark_stress_numpy(n_epochs=10, batches_per_epoch=1000)
    results['stress_gc'] = benchmark_stress_gc(n_epochs=10, batches_per_epoch=1000)
    
    # Teste 2: Fragmentação
    results['fragmentation'] = benchmark_fragmentation_test(n_iterations=100000)
    
    # Resumo
    print("\n" + "=" * 70)
    print("[RESUMO]")
    print("=" * 70)
    
    if results['stress_gc']:
        speedup = results['stress_numpy']['time_s'] / results['stress_gc']['time_s']
        print(f"\n  Estresse (10 epochs × 1000 batches):")
        print(f"    NumPy: {results['stress_numpy']['time_s']:.2f}s ({results['stress_numpy']['throughput']:.0f} allocs/s)")
        print(f"    GC: {results['stress_gc']['time_s']:.2f}s ({results['stress_gc']['throughput']:.0f} allocs/s)")
        print(f"    Speedup: {speedup:.2f}x")
        
        if speedup > 1.5:
            print("    ✅ GC é mais rápido em estresse")
        elif speedup > 1.0:
            print("    ⚠ GC é ligeiramente mais rápido")
        else:
            print("    ✗ NumPy ainda é mais rápido")
    
    if results['fragmentation']['gc'] is not None:
        print(f"\n  Fragmentação (100k alocações):")
        print(f"    NumPy: {results['fragmentation']['numpy']:.2f}MB")
        print(f"    GC: {results['fragmentation']['gc']:.2f}MB")
        
        if results['fragmentation']['gc'] < results['fragmentation']['numpy']:
            print("    ✅ GC tem menos fragmentação")
        else:
            print("    ⚠ GC tem mais fragmentação")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
