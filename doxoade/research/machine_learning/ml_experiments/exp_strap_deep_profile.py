"""
Profiling Profundo do STRAP Python
Objetivo: Identificar exatamente onde está o gargalo de performance.
"""
import sys
import time
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.native.gru_strap_python import GRUSTRAP

# Dimensões
batch_size = 8
input_size = 32
hidden_size = 64
concat_dim = input_size + hidden_size

# Dados sintéticos
np.random.seed(42)
grad_h = np.random.randn(batch_size, hidden_size).astype(np.float32)
x = np.random.randn(batch_size, input_size).astype(np.float32)
h_prev = np.random.randn(batch_size, hidden_size).astype(np.float32)
z = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
r = 1.0 / (1.0 + np.exp(-np.random.randn(batch_size, hidden_size).astype(np.float32)))
h_tilde = np.tanh(np.random.randn(batch_size, hidden_size).astype(np.float32))
W_z = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
W_r = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01
W_h = np.random.randn(concat_dim, hidden_size).astype(np.float32) * 0.01

cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}

print("=" * 70)
print("🔬 PROFILING PROFUNDO: STRAP Python")
print("=" * 70)

strap = GRUSTRAP(max_queue_size=8)
strap.start()

# =========================================================================
# TESTE 1: Medir cada etapa individualmente
# =========================================================================
print("\n[TESTE 1] Medição de cada etapa (100 iterações)")
print("-" * 70)

n_iterations = 100

# Etapa 1: create_task
t0 = time.perf_counter()
for _ in range(n_iterations):
    task = strap.create_task(grad_h, cache, weights)
t1 = time.perf_counter()
create_task_time = (t1 - t0) * 1000

print(f"  create_task: {create_task_time:.2f}ms total, {create_task_time/n_iterations:.4f}ms/iter")

# Etapa 2: submit (sem wait)
t0 = time.perf_counter()
for _ in range(n_iterations):
    task = strap.create_task(grad_h, cache, weights)
    strap.submit(task)
t1 = time.perf_counter()
submit_time = (t1 - t0) * 1000 - create_task_time

print(f"  submit: {submit_time:.2f}ms total, {submit_time/n_iterations:.4f}ms/iter")

# Etapa 3: wait_all
t0 = time.perf_counter()
strap.wait_all()
t1 = time.perf_counter()
wait_time = (t1 - t0) * 1000

print(f"  wait_all: {wait_time:.2f}ms total")

# =========================================================================
# TESTE 2: Comparar com execução síncrona (sem threading)
# =========================================================================
print("\n[TESTE 2] Comparação: Síncrono vs Assíncrono")
print("-" * 70)

# Execução síncrona (chamar backward diretamente, sem queue)
from doxoade.research.machine_learning.native.gru_c_optimized import gru_cell_backward_optimized

t0 = time.perf_counter()
for _ in range(n_iterations):
    grad_x, grad_h_prev, grads = gru_cell_backward_optimized(grad_h, cache, weights)
t1 = time.perf_counter()
sync_time = (t1 - t0) * 1000

print(f"  Síncrono (C Otimizado): {sync_time:.2f}ms total, {sync_time/n_iterations:.4f}ms/iter")

# Execução assíncrona (STRAP Python)
strap2 = GRUSTRAP(max_queue_size=16)
strap2.start()

t0 = time.perf_counter()
for _ in range(n_iterations):
    task = strap2.create_task(grad_h, cache, weights)
    strap2.submit(task)
strap2.wait_all()
t1 = time.perf_counter()
async_time = (t1 - t0) * 1000

print(f"  Assíncrono (STRAP Python): {async_time:.2f}ms total, {async_time/n_iterations:.4f}ms/iter")
print(f"  Overhead do threading: {async_time - sync_time:.2f}ms ({(async_time/sync_time - 1)*100:.1f}%)")

strap2.shutdown()

# =========================================================================
# TESTE 3: Medir overhead de ctypes
# =========================================================================
print("\n[TESTE 3] Overhead de ctypes (conversão de arrays)")
print("-" * 70)

import ctypes

# Medir tempo de conversão numpy → ctypes pointer
t0 = time.perf_counter()
for _ in range(1000):
    ptr = grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
t1 = time.perf_counter()
ctypes_conversion_time = (t1 - t0) * 1000

print(f"  ctypes conversion (1000x): {ctypes_conversion_time:.2f}ms")
print(f"  ctypes conversion (1x): {ctypes_conversion_time/1000:.4f}ms")

# =========================================================================
# TESTE 4: Medir overhead de queue.Queue
# =========================================================================
print("\n[TESTE 4] Overhead de queue.Queue")
print("-" * 70)

import queue

q = queue.Queue(maxsize=8)

# Medir tempo de put/get
t0 = time.perf_counter()
for i in range(100):
    q.put(i)
t1 = time.perf_counter()
put_time = (t1 - t0) * 100

t0 = time.perf_counter()
for i in range(100):
    q.get()
t1 = time.perf_counter()
get_time = (t1 - t0) * 100

print(f"  queue.put (100x): {put_time:.2f}ms")
print(f"  queue.get (100x): {get_time:.2f}ms")
print(f"  queue overhead (put+get): {(put_time+get_time)/100:.4f}ms/operação")

# =========================================================================
# TESTE 5: Medir overhead de threading
# =========================================================================
print("\n[TESTE 5] Overhead de threading")
print("-" * 70)

import threading

def dummy_task():
    pass

# Medir tempo de criar/joinar threads
t0 = time.perf_counter()
for _ in range(100):
    t = threading.Thread(target=dummy_task)
    t.start()
    t.join()
t1 = time.perf_counter()
thread_overhead = (t1 - t0) * 1000

print(f"  thread create+join (100x): {thread_overhead:.2f}ms")
print(f"  thread overhead (1x): {thread_overhead/100:.4f}ms")

# =========================================================================
# RESUMO
# =========================================================================
print("\n" + "=" * 70)
print("[RESUMO DO PROFILING]")
print("=" * 70)

print(f"\n  Tempo total STRAP Python: {async_time:.2f}ms")
print(f"  Tempo total C Otimizado: {sync_time:.2f}ms")
print(f"  Overhead total: {async_time - sync_time:.2f}ms ({(async_time/sync_time - 1)*100:.1f}%)")

print(f"\n  Decomposição do overhead:")
print(f"    - create_task: {create_task_time:.2f}ms")
print(f"    - submit (queue.put): {submit_time:.2f}ms")
print(f"    - wait_all (sincronização): {wait_time:.2f}ms")
print(f"    - ctypes conversion: {ctypes_conversion_time/1000:.4f}ms/op")
print(f"    - queue overhead: {(put_time+get_time)/1000:.4f}ms/op")
print(f"    - thread overhead: {thread_overhead/100:.4f}ms/op")

print("\n" + "=" * 70)

strap.shutdown()
