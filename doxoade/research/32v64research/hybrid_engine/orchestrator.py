# orchestrator.py — imports
import subprocess
import time
from pathlib import Path

# Imports absolutos (sem prefixo, pois sys.path já inclui hybrid_engine/)
from ipc import SharedMemory, EventManager
from functions import FUNC_PTR_HEAVY, FUNC_MEM_BOUND, FUNC_STREAMING

class HybridEngine:
    def __init__(self, worker_bin: Path, shm_path: Path, shm_size: int = 200 * 1024 * 1024):
        self.worker_bin = worker_bin
        self.shm_path = shm_path
        self.shm_size = shm_size
        self.shm = SharedMemory(shm_path, shm_size)
        self.events = EventManager()
        self.worker_proc = None

    def start(self):
        self.worker_proc = subprocess.Popen([str(self.worker_bin), str(self.shm_path)])
        time.sleep(0.5)  # Ideal: esperar evento "pronto"

    def stop(self):
        if self.worker_proc:
            self.shm.write_command(0, 0, 0)
            self.events.signal_worker()
            try:
                self.worker_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.worker_proc.kill()
                self.worker_proc.wait()
            self.worker_proc = None
        self.shm.close()
        self.events.close()

    def execute(self, func_id, param1, param2, param3=0, param4=0, checksum=0, timeout_ms=120000):
        self.shm.write_command(func_id, param1, param2, param3, param4, checksum)
        self.events.signal_worker()
        if not self.events.wait_done(timeout_ms):
            raise TimeoutError(f"worker nao respondeu em {timeout_ms}ms")
        return self.shm.read_response()
