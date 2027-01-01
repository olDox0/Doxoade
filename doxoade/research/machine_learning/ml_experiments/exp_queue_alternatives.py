"""
Comparação de Estruturas de Fila: queue.Queue vs Ring Buffer SPSC vs collections.deque
Objetivo: Identificar a estrutura de fila mais rápida para STRAP Python.
"""
import sys
import time
import queue
import threading
import ctypes
import numpy as np
from pathlib import Path
from collections import deque

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

print("=" * 70)
print("🔬 COMPARAÇÃO DE ESTRUTURAS DE FILA")
print("=" * 70)

# Dados de teste
n_iterations = 1000
batch_size = 8
input_size = 32
hidden_size = 64

grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
x = np.random.randn(batch_size, input_size).astype(np.float32)

# =========================================================================
# TESTE 1: queue.Queue (atual)
# =========================================================================
print("\n[TESTE 1] queue.Queue (atual)")
print("-" * 70)

q = queue.Queue(maxsize=16)

# Producer
def producer_queue():
    for i in range(n_iterations):
        q.put((grad_h, x))

# Consumer
def consumer_queue():
    for _ in range(n_iterations):
        item = q.get()
        q.task_done()

t0 = time.perf_counter()
producer_thread = threading.Thread(target=producer_queue)
consumer_thread = threading.Thread(target=consumer_queue)

producer_thread.start()
consumer_thread.start()

producer_thread.join()
consumer_thread.join()
t1 = time.perf_counter()

queue_time = (t1 - t0) * 1000
print(f"  Tempo total: {queue_time:.2f}ms")
print(f"  Tempo/operação: {queue_time/n_iterations:.4f}ms")
print(f"  Throughput: {n_iterations/(queue_time/1000):.2f} ops/s")

# =========================================================================
# TESTE 2: collections.deque (sem locks)
# =========================================================================
print("\n[TESTE 2] collections.deque (sem locks)")
print("-" * 70)

d = deque(maxlen=16)
d_lock = threading.Lock()

# Producer
def producer_deque():
    for i in range(n_iterations):
        with d_lock:
            d.append((grad_h, x))

# Consumer
def consumer_deque():
    processed = 0
    while processed < n_iterations:
        with d_lock:
            if d:
                item = d.popleft()
                processed += 1
            else:
                time.sleep(0.0001)  # 0.1ms

t0 = time.perf_counter()
producer_thread = threading.Thread(target=producer_deque)
consumer_thread = threading.Thread(target=consumer_deque)

producer_thread.start()
consumer_thread.start()

producer_thread.join()
consumer_thread.join()
t1 = time.perf_counter()

deque_time = (t1 - t0) * 1000
print(f"  Tempo total: {deque_time:.2f}ms")
print(f"  Tempo/operação: {deque_time/n_iterations:.4f}ms")
print(f"  Throughput: {n_iterations/(deque_time/1000):.2f} ops/s")
print(f"  Speedup vs queue.Queue: {queue_time/deque_time:.2f}x")

# =========================================================================
# TESTE 3: Ring Buffer SPSC (sem locks, lock-free)
# =========================================================================
print("\n[TESTE 3] Ring Buffer SPSC (lock-free)")
print("-" * 70)

class RingBufferSPSC:
    def __init__(self, capacity):
        self.capacity = capacity
        self.buffer = [None] * capacity
        self.head = 0
        self.tail = 0
        self.lock = threading.Lock()  # Fallback para Python (não é lock-free real)
    
    def push(self, item):
        with self.lock:
            if (self.head + 1) % self.capacity == self.tail:
                return False  # Full
            self.buffer[self.head] = item
            self.head = (self.head + 1) % self.capacity
            return True
    
    def pop(self):
        with self.lock:
            if self.head == self.tail:
                return None  # Empty
            item = self.buffer[self.tail]
            self.tail = (self.tail + 1) % self.capacity
            return item

ring = RingBufferSPSC(16)

# Producer
def producer_ring():
    for i in range(n_iterations):
        while not ring.push((grad_h, x)):
            time.sleep(0.01)

# Consumer
def consumer_ring():
    for _ in range(n_iterations):
        while ring.pop() is None:
            time.sleep(0.01)

t0 = time.perf_counter()
producer_thread = threading.Thread(target=producer_ring)
consumer_thread = threading.Thread(target=consumer_ring)

producer_thread.start()
consumer_thread.start()

producer_thread.join()
consumer_thread.join()
t1 = time.perf_counter()

ring_time = (t1 - t0) * 1000
print(f"  Tempo total: {ring_time:.2f}ms")
print(f"  Tempo/operação: {ring_time/n_iterations:.4f}ms")
print(f"  Throughput: {n_iterations/(ring_time/1000):.2f} ops/s")
print(f"  Speedup vs queue.Queue: {queue_time/ring_time:.2f}x")

# =========================================================================
# TESTE 4: Sem fila (chamada direta)
# =========================================================================
print("\n[TESTE 4] Sem fila (chamada direta)")
print("-" * 70)

from doxoade.research.machine_learning.native.gru_c_optimized import gru_cell_backward_optimized

concat_dim = input_size + hidden_size
h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01

cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}

t0 = time.perf_counter()
for _ in range(n_iterations):
    grad_x, grad_h_prev, grads = gru_cell_backward_optimized(grad_h, cache, weights)
t1 = time.perf_counter()

direct_time = (t1 - t0) * 1000
print(f"  Tempo total: {direct_time:.2f}ms")
print(f"  Tempo/operação: {direct_time/n_iterations:.4f}ms")
print(f"  Throughput: {n_iterations/(direct_time/1000):.2f} ops/s")

# =========================================================================
# RESUMO
# =========================================================================
print("\n" + "=" * 70)
print("[RESUMO]")
print("=" * 70)

print(f"\n  {'Estrutura':<25} {'Tempo/op':<15} {'Throughput':<15} {'Speedup':<10}")
print(f"  {'-'*65}")
print(f"  {'queue.Queue':<25} {queue_time/n_iterations:<15.4f} {n_iterations/(queue_time/1000):<15.2f} {'1.00x':<10}")
print(f"  {'collections.deque':<25} {deque_time/n_iterations:<15.4f} {n_iterations/(deque_time/1000):<15.2f} {queue_time/deque_time:<10.2f}x")
print(f"  {'Ring Buffer SPSC':<25} {ring_time/n_iterations:<15.4f} {n_iterations/(ring_time/1000):<15.2f} {queue_time/ring_time:<10.2f}x")
print(f"  {'Sem fila (direto)':<25} {direct_time/n_iterations:<15.4f} {n_iterations/(direct_time/1000):<15.2f} {queue_time/direct_time:<10.2f}x")

print("\n" + "=" * 70)

# Recomendação
if deque_time < queue_time and deque_time < ring_time:
    print("\n✅ RECOMENDAÇÃO: Usar collections.deque (mais rápido)")
elif ring_time < queue_time:
    print("\n✅ RECOMENDAÇÃO: Usar Ring Buffer SPSC (mais rápido)")
else:
    print("\n✅ RECOMENDAÇÃO: Manter queue.Queue (já é o mais rápido)")
