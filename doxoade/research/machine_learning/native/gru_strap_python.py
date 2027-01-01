# doxoade/research/machine_learning/native/gru_strap_python.py
"""
GRU STRAP Python - Producer/Consumer com Buffer Pool
Versão otimizada: reutiliza buffers de output (elimina 800 alocações)
"""
import ctypes
import threading
import queue
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, Optional
from dataclasses import dataclass


# ============================================================================
# ESTRUTURA DE TASK (sem buffers de output - usa buffer pool)
# ============================================================================

@dataclass
class GRUTask:
    """Task para o consumer processar."""
    grad_h: np.ndarray
    x: np.ndarray
    h_prev: np.ndarray
    z: np.ndarray
    r: np.ndarray
    h_tilde: np.ndarray
    W_z: np.ndarray
    W_r: np.ndarray
    W_h: np.ndarray
    # Sem buffers de output - usa buffer pool


# ============================================================================
# BUFFER POOL (reutilização de buffers)
# ============================================================================

class BufferPool:
    """Pool de buffers reutilizáveis por dimensões."""
    
    def __init__(self):
        self._pools: Dict[Tuple[int, int, int], Dict[str, np.ndarray]] = {}
        self._lock = threading.Lock()
    
    def get_buffers(self, batch_size: int, input_size: int, hidden_size: int) -> Dict[str, np.ndarray]:
        """Retorna buffers reutilizáveis para as dimensões dadas."""
        key = (batch_size, input_size, hidden_size)
        
        with self._lock:
            if key not in self._pools:
                concat_dim = input_size + hidden_size
                
                # Criar buffers uma vez (reutilizar em todas as tasks)
                self._pools[key] = {
                    'dW_z': np.zeros((concat_dim, hidden_size), dtype=np.float32),
                    'dW_r': np.zeros((concat_dim, hidden_size), dtype=np.float32),
                    'dW_h': np.zeros((concat_dim, hidden_size), dtype=np.float32),
                    'db_z': np.zeros(hidden_size, dtype=np.float32),
                    'db_r': np.zeros(hidden_size, dtype=np.float32),
                    'db_h': np.zeros(hidden_size, dtype=np.float32),
                    'grad_x': np.zeros((batch_size, input_size), dtype=np.float32),
                    'grad_h_prev': np.zeros((batch_size, hidden_size), dtype=np.float32),
                }
            
            return self._pools[key]


# ============================================================================
# CARREGAMENTO DA DLL OTIMIZADA
# ============================================================================

_DLL_PATH = Path(__file__).parent / "gru_backward_optimized.dll"
_C_LIB: Optional[ctypes.CDLL] = None
_C_AVAILABLE = False


class GRUDims(ctypes.Structure):
    _fields_ = [
        ("batch_size", ctypes.c_int),
        ("input_size", ctypes.c_int),
        ("hidden_size", ctypes.c_int),
    ]


class GRUWorkspace(ctypes.Structure):
    _fields_ = [
        ("grad_z", ctypes.POINTER(ctypes.c_float)),
        ("grad_h_tilde", ctypes.POINTER(ctypes.c_float)),
        ("grad_r", ctypes.POINTER(ctypes.c_float)),
        ("grad_concat", ctypes.POINTER(ctypes.c_float)),
        ("grad_concat_h", ctypes.POINTER(ctypes.c_float)),
        ("concat_h", ctypes.POINTER(ctypes.c_float)),
        ("concat", ctypes.POINTER(ctypes.c_float)),
        ("is_initialized", ctypes.c_int),
        ("max_b", ctypes.c_size_t),
        ("max_h", ctypes.c_size_t),
        ("max_concat", ctypes.c_size_t),
    ]


def _load_c_library():
    """Carrega a DLL otimizada."""
    global _C_LIB, _C_AVAILABLE
    
    if not _DLL_PATH.exists():
        print(f"[WARN] DLL otimizada não encontrada: {_DLL_PATH}")
        _C_AVAILABLE = False
        return
    
    try:
        _C_LIB = ctypes.CDLL(str(_DLL_PATH))
        
        _C_LIB.gru_init_workspace.argtypes = [
            ctypes.POINTER(GRUWorkspace),
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
        ]
        _C_LIB.gru_init_workspace.restype = None
        
        _C_LIB.gru_free_workspace.argtypes = [ctypes.POINTER(GRUWorkspace)]
        _C_LIB.gru_free_workspace.restype = None
        
        _C_LIB.gru_cell_backward_optimized.argtypes = [
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), GRUDims, ctypes.POINTER(GRUWorkspace),
        ]
        _C_LIB.gru_cell_backward_optimized.restype = None
        
        _C_AVAILABLE = True
        print(f"[OK] Backend C OTIMIZADO carregado: {_DLL_PATH.name}")
        print(f"     (STRAP Python: threading + queue + ctypes + Buffer Pool)")
    except Exception as e:
        print(f"[ER] Falha ao carregar DLL: {e}")
        _C_AVAILABLE = False


def is_strap_available() -> bool:
    """Verifica se o STRAP Python está disponível."""
    return _C_AVAILABLE


# ============================================================================
# STRAP PYTHON (Producer/Consumer com Buffer Pool)
# ============================================================================

class GRUSTRAP:
    """
    STRAP em Python: Producer/Consumer com threading + queue + ctypes + Buffer Pool.
    
    Otimizações:
      - Buffer Pool: reutiliza buffers de output (elimina 800 alocações)
      - Workspace cache: reutiliza workspaces por dimensões
      - Queue thread-safe: backpressure automático
    """
    
    def __init__(self, max_queue_size: int = 16):
        if not _C_AVAILABLE:
            raise RuntimeError("Backend C não disponível")
        
        self.max_queue_size = max_queue_size
        self.task_queue: queue.Queue[GRUTask] = queue.Queue(maxsize=max_queue_size)
        self.consumer_thread: Optional[threading.Thread] = None
        self.running = False
        self.tasks_submitted = 0
        self.tasks_processed = 0
        self.lock = threading.Lock()
        
        # Buffer Pool (reutilização de buffers)
        self.buffer_pool = BufferPool()
        
        # Workspace cache (por dimensões)
        self._workspaces: Dict[Tuple[int, int, int], GRUWorkspace] = {}
        
        print(f"[OK] GRU STRAP Python inicializado (queue_size={max_queue_size}, Buffer Pool ativo)")
    
    def _get_workspace(self, batch_size: int, hidden_size: int, concat_dim: int) -> GRUWorkspace:
        """Retorna workspace cacheado ou cria novo."""
        key = (batch_size, hidden_size, concat_dim)
        if key not in self._workspaces:
            ws = GRUWorkspace()
            _C_LIB.gru_init_workspace(ctypes.byref(ws), batch_size, hidden_size, concat_dim)
            self._workspaces[key] = ws
        return self._workspaces[key]
    
    def _consumer_loop(self):
        """Loop do consumer thread."""
        print("[STRAP] Consumer thread iniciado")
        
        while self.running:
            try:
                # Retirar task da queue (timeout para verificar self.running)
                task = self.task_queue.get(timeout=0.1)
                
                # Processar task
                self._process_task(task)
                
                # Marcar como processada
                self.task_queue.task_done()
                
                with self.lock:
                    self.tasks_processed += 1
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[ER] Consumer error: {e}")
                import traceback
                traceback.print_exc()
        
        print("[STRAP] Consumer thread finalizado")
    
    def _process_task(self, task: GRUTask):
        """Processa uma task chamando o backward via ctypes."""
        batch_size, hidden_size = task.grad_h.shape
        input_size = task.x.shape[1]
        concat_dim = input_size + hidden_size
        
        # Obter buffers reutilizáveis do pool
        buffers = self.buffer_pool.get_buffers(batch_size, input_size, hidden_size)
        
        # Obter workspace
        ws = self._get_workspace(batch_size, hidden_size, concat_dim)
        
        # Dimensões
        dims = GRUDims(batch_size, input_size, hidden_size)
        
        # Zerar buffers antes de usar (importante!)
        for key in buffers:
            buffers[key].fill(0)
        
        # Chamar backward via ctypes
        _C_LIB.gru_cell_backward_optimized(
            task.grad_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.h_prev.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.h_tilde.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.W_z.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.W_r.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            task.W_h.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['dW_z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['dW_r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['dW_h'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['db_z'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['db_r'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['db_h'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['grad_x'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            buffers['grad_h_prev'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            dims,
            ctypes.byref(ws)
        )
    
    def start(self):
        """Inicia o consumer thread."""
        if self.running:
            return
        
        self.running = True
        self.consumer_thread = threading.Thread(target=self._consumer_loop, daemon=True)
        self.consumer_thread.start()
    
    def shutdown(self):
        """Para o consumer thread."""
        if not self.running:
            return
        
        self.running = False
        if self.consumer_thread:
            self.consumer_thread.join(timeout=5.0)
        
        # Liberar workspaces
        for ws in self._workspaces.values():
            if ws.is_initialized:
                _C_LIB.gru_free_workspace(ctypes.byref(ws))
        self._workspaces.clear()
        
        print(f"[OK] GRU STRAP Python finalizado ({self.tasks_processed} tarefas processadas)")
    
    def create_task(
        self,
        grad_h: np.ndarray,
        cache: Dict,
        weights: Dict
    ) -> GRUTask:
        """Cria uma task (sem buffers de output - usa buffer pool)."""
        return GRUTask(
            grad_h=grad_h,
            x=cache['x'],
            h_prev=cache['h_prev'],
            z=cache['z'],
            r=cache['r'],
            h_tilde=cache['h_tilde'],
            W_z=weights['W_z'],
            W_r=weights['W_r'],
            W_h=weights['W_h'],
        )
    
    def submit(self, task: GRUTask):
        """Submete uma task para o consumer processar."""
        if not self.running:
            raise RuntimeError("STRAP não está rodando")
        
        self.task_queue.put(task)
        with self.lock:
            self.tasks_submitted += 1
    
    def wait_all(self):
        """Espera todas as tasks submetidas serem processadas."""
        self.task_queue.join()
    
    def get_last_buffers(self, batch_size: int, input_size: int, hidden_size: int) -> Dict[str, np.ndarray]:
        """Retorna os últimos buffers processados (para validação)."""
        return self.buffer_pool.get_buffers(batch_size, input_size, hidden_size)
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas do STRAP."""
        with self.lock:
            return {
                'tasks_submitted': self.tasks_submitted,
                'tasks_processed': self.tasks_processed,
                'queue_size': self.task_queue.qsize(),
                'max_queue_size': self.max_queue_size,
                'buffer_pools': len(self.buffer_pool._pools),
            }


# Carregar DLL no import
_load_c_library()


# ============================================================================
# AUTO-TESTE
# ============================================================================

def test_strap_python():
    """Testa o STRAP Python com Buffer Pool."""
    print("\n[TESTE] GRU STRAP Python (Buffer Pool)")
    print("=" * 70)
    
    if not _C_AVAILABLE:
        print("[SKIP] Backend C não disponível")
        return
    
    # Criar STRAP
    strap = GRUSTRAP(max_queue_size=16)
    strap.start()
    
    # Dimensões de teste
    batch_size, input_size, hidden_size = 8, 32, 64
    concat_dim = input_size + hidden_size
    
    # Dados de teste
    np.random.seed(42)
    grad_h = np.full((batch_size, hidden_size), 0.1, dtype=np.float32)
    x = np.full((batch_size, input_size), 0.4, dtype=np.float32)
    h_prev = np.full((batch_size, hidden_size), 0.2, dtype=np.float32)
    z = np.full((batch_size, hidden_size), 0.5, dtype=np.float32)
    r = np.full((batch_size, hidden_size), 0.5, dtype=np.float32)
    h_tilde = np.full((batch_size, hidden_size), 0.3, dtype=np.float32)
    W_z = np.full((concat_dim, hidden_size), 0.01, dtype=np.float32)
    W_r = np.full((concat_dim, hidden_size), 0.01, dtype=np.float32)
    W_h = np.full((concat_dim, hidden_size), 0.01, dtype=np.float32)
    
    cache = {'x': x, 'h_prev': h_prev, 'z': z, 'r': r, 'h_tilde': h_tilde}
    weights = {'W_z': W_z, 'W_r': W_r, 'W_h': W_h}
    
    # Submeter 10 tasks
    print("[INFO] Submetendo 10 tasks...")
    for i in range(10):
        task = strap.create_task(grad_h, cache, weights)
        strap.submit(task)
    
    # Esperar processamento
    print("[INFO] Aguardando processamento...")
    strap.wait_all()
    
    # Verificar resultados
    print(f"\n[RESULTADO] Stats: {strap.get_stats()}")
    
    # Obter buffers (reutilizados)
    buffers = strap.get_last_buffers(batch_size, input_size, hidden_size)
    
    print(f"\n[RESULTADO] Gradientes (buffers reutilizados):")
    print(f"  dW_z[0,0] = {buffers['dW_z'][0,0]:.6f} (esperado: 0.000500)")
    print(f"  dW_r[0,0] = {buffers['dW_r'][0,0]:.6f} (esperado: 0.000291)")
    print(f"  dW_h[0,0] = {buffers['dW_h'][0,0]:.6f} (esperado: 0.004550)")
    
    # Verificar finitude
    ok = True
    for key in buffers:
        if not np.all(np.isfinite(buffers[key])):
            print(f"[ER] Buffer {key} com valores não finitos")
            ok = False
            break
    
    # Verificar valores esperados
    if abs(buffers['dW_z'][0,0] - 0.000500) > 1e-6:
        print(f"[ER] dW_z divergente: {buffers['dW_z'][0,0]:.6f} != 0.000500")
        ok = False
    if abs(buffers['dW_r'][0,0] - 0.000291) > 1e-6:
        print(f"[ER] dW_r divergente: {buffers['dW_r'][0,0]:.6f} != 0.000291")
        ok = False
    if abs(buffers['dW_h'][0,0] - 0.004550) > 1e-6:
        print(f"[ER] dW_h divergente: {buffers['dW_h'][0,0]:.6f} != 0.004550")
        ok = False
    
    # Shutdown
    strap.shutdown()
    
    print("=" * 70)
    print(ok and strap.tasks_processed == 10 and "✅ Teste passou" or "❌ Teste falhou")
    print("=" * 70)


if __name__ == "__main__":
    test_strap_python()
