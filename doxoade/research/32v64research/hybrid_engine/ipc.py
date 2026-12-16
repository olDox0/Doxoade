# ipc.py
import mmap
import struct
import ctypes
from pathlib import Path

OFFSET_CMD = 0
SIZE_CMD = 32       # 6*4 + 8 = 32 bytes
OFFSET_RESP = 32
SIZE_RESP = 20      # 8 + 8 + 4
OFFSET_DATA = 52    # 32 + 20

EVENT_WORKER = "Global\\HybridWorkerEvent"
EVENT_DONE = "Global\\HybridDoneEvent"
kernel32 = ctypes.windll.kernel32

class SharedMemory:
    def __init__(self, filepath: Path, size: int):
        self.filepath = filepath
        self.size = size
        self._create()

    def _create(self):
        if not self.filepath.exists():
            with open(self.filepath, "wb") as f:
                f.write(b'\x00' * self.size)
        self.file = open(self.filepath, "r+b")
        self.mm = mmap.mmap(self.file.fileno(), self.size)

    def write_command(self, func_id, param1, param2, param3=0, param4=0, checksum=0):
        cmd = struct.pack("<iiiii i Q", func_id, param1, param2, param3, param4, 0, checksum)
        self.mm[OFFSET_CMD:OFFSET_CMD+len(cmd)] = cmd

    def read_response(self):
        data = self.mm[OFFSET_RESP:OFFSET_RESP+SIZE_RESP]
        checksum, tempo, status = struct.unpack("<Qqi", data)
        return {"checksum": checksum, "tempo_interno": tempo, "status": status}

    def close(self):
        self.mm.close()
        self.file.close()


class EventManager:
    def __init__(self):
        self._create_events()

    def _create_events(self):
        # Cria eventos nomeados (manual reset = False, initial state = False)
        self.h_worker = kernel32.CreateEventW(None, False, False, EVENT_WORKER)
        self.h_done = kernel32.CreateEventW(None, False, False, EVENT_DONE)
        if not self.h_worker or not self.h_done:
            raise RuntimeError("Falha ao criar eventos do Windows")

    def signal_worker(self):
        kernel32.SetEvent(self.h_worker)

    def wait_done(self, timeout_ms: int = 120000) -> bool:
        # Espera o worker sinalizar conclusão
        res = kernel32.WaitForSingleObject(self.h_done, timeout_ms)
        return res == 0  # WAIT_OBJECT_0

    def close(self):
        kernel32.CloseHandle(self.h_worker)
        kernel32.CloseHandle(self.h_done)
