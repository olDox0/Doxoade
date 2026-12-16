# trace_softclub.py - salva na raiz e rode
import sys
import traceback
from pathlib import Path

# Hook de criação de janela
_original_create = None

def _trace_create(*args, **kwargs):
    print("\n" + "="*70)
    print("🔍 JANELA SENDO CRIADA")
    print("="*70)
    traceback.print_stack()
    print("="*70 + "\n")
    return _original_create(*args, **kwargs)

# Patch o renderer antes de importar o notes_app
sys.path.insert(0, str(Path.cwd()))

from doxoade.tools.benzaiten_gui.softclub import renderer
_original_create = renderer.SoftRenderer.__init__
renderer.SoftRenderer.__init__ = _trace_create

# Agora importa e roda via CLI
from doxoade.cli import cli
sys.argv = ['doxoade', 'gui', 'softclub', '--run']
cli()