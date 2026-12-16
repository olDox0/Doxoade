# fix_softclub_v23b.py — uso: python fix_softclub_v23b.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
REN, APP, BGI = SC / 'renderer.py', SC / 'notes_app.py', SC / 'bg_image.py'

# ── 1) renderer: coalescing (fila nunca cresce) ──────────────────
ren = REN.read_text(encoding='utf-8')
if 'self._repaint_pending = False' not in ren:
    ren = ren.replace('self._repaint_py = None',
                      'self._repaint_py = None\n        self._repaint_pending = False', 1)
    print('✔ renderer: flag _repaint_pending')

old = '            u.PostMessageW(self._hwnd, _WM_APP_REPAINT, 0, 0)'
new = ("            if getattr(self, '_repaint_pending', False):\n"
       "                return\n"
       "            self._repaint_pending = True\n"
       "            u.PostMessageW(self._hwnd, _WM_APP_REPAINT, 0, 0)")
if old in ren and '_repaint_pending = True' not in ren:
    ren = ren.replace(old, new, 1)
    print('✔ renderer: request_repaint_safe com coalescing')

old = ("                if msg == _WM_APP_REPAINT:\n"
       "                    fn = getattr(self, '_repaint_py', None)")
new = ("                if msg == _WM_APP_REPAINT:\n"
       "                    self._repaint_pending = False\n"
       "                    fn = getattr(self, '_repaint_py', None)")
if old in ren:
    ren = ren.replace(old, new, 1)
    print('✔ renderer: _proc limpa pending antes do paint')
REN.write_text(ren, encoding='utf-8')

# ── 2) notes_app: TTL 2s p/ disco (paint não lê arquivo por frame) ──
app = APP.read_text(encoding='utf-8')
if 'import time\n' not in app:
    app = app.replace('import traceback\n', 'import traceback\nimport time\n', 1)
    print('✔ notes_app: import time')

HELPERS = '''_DETAIL_CACHE = {}
_AGENDA_CACHE = {}

def _note_detail(root_s, name):
    """api_get_note com TTL 2s — hot-path do paint sem disco."""
    now = time.time()
    key = (root_s, name)
    hit = _DETAIL_CACHE.get(key)
    if hit is not None and now - hit[0] < 2.0:
        return hit[1]
    from doxoade.commands.note_systems.note_api import api_get_note
    val = api_get_note(root_s, name)
    _DETAIL_CACHE[key] = (now, val)
    return val

def _agenda_cached(root_s):
    """api_agenda com TTL 2s — scan de tarefas fora do paint."""
    now = time.time()
    hit = _AGENDA_CACHE.get(root_s)
    if hit is not None and now - hit[0] < 2.0:
        return hit[1]
    from doxoade.commands.note_systems.note_api import api_agenda
    val = api_agenda(root_s)
    _AGENDA_CACHE[root_s] = (now, val)
    return val

'''
if '_note_detail' not in app:
    app = app.replace('def run_notes_gui(', HELPERS + 'def run_notes_gui(', 1)
    print('✔ notes_app: helpers TTL inseridos')

# CORREÇÃO: parênteses escapados corretamente
app, n1 = re.subn(r'api_get_note\(str\(root\), note_name\)',
                  '_note_detail(str(root), note_name)', app)
app, n2 = re.subn(r'api_agenda\(str\(root\)\)', '_agenda_cached(str(root))', app)
if n1 or n2:
    print(f'✔ notes_app: draw_ui com cache TTL (detail={n1}, agenda={n2})')
APP.write_text(app, encoding='utf-8')

# ── 3) bg_image: animator ~15fps ─────────────────────────────────
src = BGI.read_text(encoding='utf-8')
if '(now - last) >= 0.05' in src:
    src = src.replace('(now - last) >= 0.05', '(now - last) >= 0.066', 1)
    print('✔ bg_image: animator ~15fps')
BGI.write_text(src, encoding='utf-8')

for p in (REN, APP, BGI):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')