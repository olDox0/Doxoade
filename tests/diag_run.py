# diag_run.py — uso: python diag_run.py
import os, traceback
from pathlib import Path

os.environ.setdefault('SOFTCLUB_DEBUG', '1')
from doxoade.tools.filesystem import _find_project_root
root = Path(_find_project_root(os.getcwd()))

try:
    from doxoade.tools.benzaiten_gui.softclub.notes_app import run_notes_gui
    run_notes_gui(root)
    print('[DIAG] run_notes_gui retornou normalmente.')
except BaseException as e:   # pega até SystemExit/KeyboardInterrupt
    print(f'[DIAG] CAUSA REAL: {type(e).__name__}: {e!r}')
    traceback.print_exc()