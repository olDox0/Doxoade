# fix_softclub_v20.py — uso: python fix_softclub_v20.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
REN, APP, BGI = SC / 'renderer.py', SC / 'notes_app.py', SC / 'bg_image.py'

# ── 1) renderer: hook de repaint via subclass de WndProc ─────────
ren = REN.read_text(encoding='utf-8')
if '_WM_APP_REPAINT' not in ren:
    ren = ren.replace('RESIZE_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int)',
                      'RESIZE_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int)\n'
                      '_WM_APP_REPAINT = 0x0400 + 92', 1)
    print('✔ renderer: _WM_APP_REPAINT')

i = ren.find('    def request_repaint_safe')
j = ren.find('    def run(')
if i != -1 and j != -1 and j > i:
    ren = ren[:i] + '''    def request_repaint_safe(self):
        """Thread-safe: PostMessage → WndProc subclassado → paint Python
        no loop principal. Zero GDI de thread estranha, zero race."""
        try:
            u = ctypes.windll.user32
            if not getattr(self, '_pm_bound', False):
                u.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                           ctypes.c_uint64, ctypes.c_int64]
                u.PostMessageW.restype = ctypes.c_int
                self._pm_bound = True
            u.PostMessageW(self._hwnd, _WM_APP_REPAINT, 0, 0)
        except Exception:
            pass

    def on_repaint(self, fn):
        """Registra o pump Python e subclassa a janela (1x)."""
        self._repaint_py = fn
        self._install_subclass()

    def _install_subclass(self):
        if getattr(self, '_subclassed', False):
            return
        try:
            u = ctypes.windll.user32
            GWLP_WNDPROC = -4
            WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_int64, ctypes.c_void_p,
                                         ctypes.c_uint, ctypes.c_uint64, ctypes.c_int64)
            u.CallWindowProcW.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                                          ctypes.c_uint, ctypes.c_uint64, ctypes.c_int64]
            u.CallWindowProcW.restype = ctypes.c_int64
            u.SetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
            u.SetWindowLongPtrW.restype = ctypes.c_void_p

            def _proc(hwnd, msg, wp, lp):
                if msg == _WM_APP_REPAINT:
                    fn = getattr(self, '_repaint_py', None)
                    if fn:
                        try:
                            fn()
                        except Exception:
                            pass
                    return 0
                return u.CallWindowProcW(self._old_proc, hwnd, msg, wp, lp)

            self._wndproc_ref = WNDPROC(_proc)
            self._old_proc = u.SetWindowLongPtrW(self._hwnd, GWLP_WNDPROC,
                                                 self._wndproc_ref)
            self._subclassed = True
            import sys
            sys.stderr.write('[SOFTCLUB-DEBUG] repaint hook instalado (WndProc subclass)\\n')
            sys.stderr.flush()
        except Exception as e:
            import sys
            sys.stderr.write(f'[SOFTCLUB-DEBUG] ⚠ subclass falhou: {e}\\n')
            sys.stderr.flush()

''' + ren[j:]
    print('✔ renderer: request_repaint_safe=PostMessage + on_repaint/subclass')
REN.write_text(ren, encoding='utf-8')

# ── 2) notes_app: liga o pump + drop imediato + mata call duplo ──
app = APP.read_text(encoding='utf-8')
old = '''    def flush_paint():
        if state.pop('_paint_requested', False):
            paint()
            bus.emit("paint:frame", state.get('_paint_reason', 'ui'))
'''
new = old + '''
    def _bg_pump():
        request_paint('bg')
        flush_paint()
    r.on_repaint(_bg_pump)
'''
if old in app and '_bg_pump' not in app:
    app = app.replace(old, new, 1)
    print('✔ notes_app: r.on_repaint(_bg_pump) registrado')

old = "        request_paint('drop')"
new = "        request_paint('drop')\n        r.request_repaint_safe()"
if old in app:
    app = app.replace(old, new, 1)
    print('✔ notes_app: drop pede repaint imediato')

old = '''            res = bg_image.render_full(w, h, variant)
            if res is None:
                res = bg_image.render_full(w, h, variant)
'''
new = '''            res = bg_image.render_full(w, h, variant)
'''
if old in app:
    app = app.replace(old, new, 1)
    print('✔ notes_app: render_full duplo removido')
APP.write_text(app, encoding='utf-8')

# ── 3) bg_image: _recolor_v18 com fast-path numpy (≈5x mais rápido)
src = BGI.read_text(encoding='utf-8')
i = src.find('def _recolor_v18')
j = src.find('def _render_one')
if i != -1 and j != -1 and j > i:
    src = src[:i] + '''def _recolor_v18(small, tw, th, variant):
    """Recolor legível + croma de volta (day vivo, night sóbrio).
    Fast-path numpy: boost de saturação + hue original capado (f<=1.75)."""
    boost = _SAT_BOOST.get(variant, 0.0)
    mix = _CHROMA_MIX.get(variant, 0.0)
    base = _recolor_rgb(small, tw, th, variant)
    if boost <= 0.0 and mix <= 0.0:
        return base
    if HAS_NUMPY:
        b = _np.frombuffer(base, dtype=_np.uint8).reshape(-1, 3).astype(_np.int32)
        if boost > 0.0:
            m = b.mean(axis=1, keepdims=True)
            b = m + (b - m) * (1.0 + boost)
        if mix > 0.0:
            s = _np.frombuffer(small, dtype=_np.uint8).reshape(-1, 3).astype(_np.int32)
            W_ = _np.array([299, 587, 114])
            L = (s @ W_) // 1000
            Lt = (_np.clip(b, 0, 255) @ W_) // 1000
            f = _np.where(L > 4, _np.minimum(1.75, Lt / _np.maximum(L, 1)), 0.0)
            hue = _np.where((L > 4)[:, None], _np.minimum(255, s * f[:, None]), Lt[:, None])
            b = b + (hue - b) * mix
        return _np.clip(b, 0, 255).astype(_np.uint8).tobytes()
    out = bytearray(len(base))
    for i in range(0, len(base), 3):
        r, g, b2 = base[i], base[i + 1], base[i + 2]
        if boost > 0.0:
            m = (r + g + b2) / 3.0
            r += (r - m) * boost; g += (g - m) * boost; b2 += (b2 - m) * boost
        if mix > 0.0:
            o_r, o_g, o_b = small[i], small[i + 1], small[i + 2]
            L = (o_r * 299 + o_g * 587 + o_b * 114) // 1000
            Lt = (max(0, min(255, r)) * 299 + max(0, min(255, g)) * 587 + max(0, min(255, b2)) * 114) // 1000
            if L > 4:
                f = min(1.75, Lt / L)
                hr, hg, hb = min(255, o_r * f), min(255, o_g * f), min(255, o_b * f)
            else:
                hr = hg = hb = Lt
            r += (hr - r) * mix; g += (hg - g) * mix; b2 += (hb - b2) * mix
        out[i] = _cl255(r); out[i + 1] = _cl255(g); out[i + 2] = _cl255(b2)
    return bytes(out)

''' + src[j:]
    print('✔ bg_image: _recolor_v18 numpy (recolor ≈5x mais rápido)')
BGI.write_text(src, encoding='utf-8')

for p in (REN, APP, BGI):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')