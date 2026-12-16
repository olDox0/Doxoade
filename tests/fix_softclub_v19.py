# fix_softclub_v19.py — uso: python fix_softclub_v19.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
REN, APP, BGI = SC / 'renderer.py', SC / 'notes_app.py', SC / 'bg_image.py'

# ── 1) renderer: repaint thread-safe (InvalidateRect, sem GDI de thread) ──
ren = REN.read_text(encoding='utf-8')
SAFE = '''    def request_repaint(self):
        try:
            self.lib.dxgui_request_repaint()
        except AttributeError:
            pass

    def request_repaint_safe(self):
        """Thread-safe p/ workers/animator: só invalida a janela.
        Quem pinta é o loop principal (WM_PAINT) — zero GDI de thread
        estranha, zero UpdateWindow => sem access violation/deadlock."""
        try:
            u = ctypes.windll.user32
            u.InvalidateRect.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
            u.InvalidateRect.restype = ctypes.c_int
            u.InvalidateRect(self._hwnd, None, 0)
        except Exception:
            pass
'''
OLD = '''    def request_repaint(self):
        try:
            self.lib.dxgui_request_repaint()
        except AttributeError:
            pass
'''
if 'request_repaint_safe' not in ren and OLD in ren:
    ren = ren.replace(OLD, SAFE, 1)
    print('✔ renderer: request_repaint_safe (InvalidateRect thread-safe)')
REN.write_text(ren, encoding='utf-8')

# ── 2) notes_app: registra o repaint seguro p/ bg_image ──────────
app = APP.read_text(encoding='utf-8')
n1 = app.count('r.request_repaint)')
app = app.replace('bg_image.set_repaint_fn(r.request_repaint)',
                  'bg_image.set_repaint_fn(getattr(r, "request_repaint_safe", r.request_repaint))', 1)
app = app.replace('repaint_fn=r.request_repaint)',
                  'repaint_fn=getattr(r, "request_repaint_safe", r.request_repaint))', 1)
APP.write_text(app, encoding='utf-8')
print(f'✔ notes_app: repaint seguro registrado ({n1} pontos)')

# ── 3) bg_image: animator blindado + saturação domada ────────────
src = BGI.read_text(encoding='utf-8')

NEW_ANIM = '''def _ensure_animator():
    """Thread daemon: avança _frame_idx (ping-pong); repaint só via fn
    thread-safe (InvalidateRect). Throttle 20fps; loop à prova de morte."""
    global _ANIM
    with _LOCK:
        if _ANIM is not None:
            return
        _ANIM = 'boot'
    def loop():
        global _frame_idx
        last = 0.0
        while True:
            try:
                proc = _PROC
                n = len(proc[2]) if proc else 0
                if n < 2:
                    time.sleep(0.30)
                    continue
                seq = _pp_sequence(n)
                _frame_idx = (_frame_idx + 1) % len(seq)
                fi = seq[_frame_idx % len(seq)]
                now = time.time()
                if _REPAINT and (now - last) >= 0.05:
                    last = now
                    try:
                        _REPAINT()
                    except Exception:
                        pass
                try:
                    d = max(0.04, min(0.5, proc[4][fi % len(proc[4])] / 1000.0))
                except Exception:
                    d = 0.10
                time.sleep(d)
            except Exception:
                time.sleep(0.25)
    t = threading.Thread(target=loop, daemon=True)
    t.start()
    _ANIM = t

'''
i = src.find('def _ensure_animator')
j = src.find('_SAT_BOOST')
if i != -1 and j != -1 and j > i:
    src = src[:i] + NEW_ANIM + src[j:]
    print('✔ bg_image: animator com throttle + try/except total')

# saturação domada (mata os platôs vermelhos de clipping)
if "_SAT_BOOST = {'day': 0.45, 'night': 0.12}" in src:
    src = src.replace("_SAT_BOOST = {'day': 0.45, 'night': 0.12}",
                      "_SAT_BOOST = {'day': 0.22, 'night': 0.08}", 1)
    print('✔ bg_image: _SAT_BOOST day 0.45→0.22')
if "_CHROMA_MIX = {'day': 0.50, 'night': 0.22}" in src:
    src = src.replace("_CHROMA_MIX = {'day': 0.50, 'night': 0.22}",
                      "_CHROMA_MIX = {'day': 0.30, 'night': 0.15}", 1)
    print('✔ bg_image: _CHROMA_MIX day 0.50→0.30')

# cap na razão de luminância (pixel escuro não vira explosão de hue)
if '                f = Lt / L' in src:
    src = src.replace('                f = Lt / L',
                      '                f = min(1.75, Lt / L)', 1)
    print('✔ bg_image: f capado em 1.75 (sem platô de clipping)')
BGI.write_text(src, encoding='utf-8')

for p in (REN, APP, BGI):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')