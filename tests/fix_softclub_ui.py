# fix_softclub_ui.py — uso: python fix_softclub_ui.py
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SC = ROOT / 'doxoade' / 'tools' / 'benzaiten_gui' / 'softclub'
KIT, APP, BG, EV = SC / 'kit.py', SC / 'notes_app.py', SC / 'bg_gen.py', SC / 'events.py'
rep = []

def rd(p): return p.read_text(encoding='utf-8')
def wr(p, s): p.write_text(s, encoding='utf-8')
def srep(src, old, new, label):
    if old in src:
        rep.append('✔ ' + label); return src.replace(old, new, 1)
    rep.append('⚠ não encontrado: ' + label); return src

# ───────────────────────── 1. events.py (garante existência) ─────────────────────────
if not EV.exists() or 'class EventBus' not in rd(EV):
    wr(EV, '''# -*- coding: utf-8 -*-
from collections import defaultdict

class EventBus:
    def __init__(self):
        self._handlers = defaultdict(list)

    def on(self, event, handler):
        self._handlers[event].append(handler)
        return handler

    def off(self, event, handler=None):
        if handler is None:
            self._handlers.pop(event, None)
        elif event in self._handlers and handler in self._handlers[event]:
            self._handlers[event].remove(handler)

    def emit(self, event, *args, **kwargs):
        for fn in list(self._handlers.get(event, [])):
            try:
                fn(*args, **kwargs)
            except Exception:
                pass
''')
    rep.append('✔ events.py (re)criado')
else:
    rep.append('✔ events.py já ok')

# ───────────────────────── 2. kit.py: degradês com kill-switch ─────────────────────────
kit = rd(KIT)
if 'def panel_gradient' not in kit:
    kit += '''
# ── SOFTCLUB FX — degradês opcionais (SOFTCLUB_FX=0 desliga) ──
import os as _os
FX_ENABLED = _os.environ.get("SOFTCLUB_FX", "1") != "0"

def _border(r, x, y, w, h, edge):
    if not edge:
        return
    fill_rect(r, x, y, w, 1, edge)
    fill_rect(r, x, y + h - 1, w, 1, edge)
    fill_rect(r, x, y, 1, h, edge)
    fill_rect(r, x + w - 1, y, 1, h, edge)

def vgradient(r, x, y, w, h, c1, c2, steps=8):
    if w <= 0 or h <= 0:
        return
    steps = max(2, min(steps, h))
    band = max(1, h // steps)
    for i in range(steps):
        yy = y + i * band
        hh = band if i < steps - 1 else (y + h - yy)
        if hh <= 0:
            continue
        t = i / max(1, steps - 1)
        fill_rect(r, x, yy, w, hh, lerp_color(c1, c2, t))

def panel_gradient(r, x, y, w, h, th, steps=8, edge=None):
    if not FX_ENABLED:
        panel(r, x, y, w, h, th.panel, th.panel_edge)
        return
    c1 = lerp_color(th.panel, th.panel_edge, 0.05)
    c2 = lerp_color(th.panel, th.panel_edge, 0.30)
    vgradient(r, x, y, w, h, c1, c2, steps=steps)
    _border(r, x, y, w, h, edge or th.panel_edge)

def line_gradient(r, x, y, w, h, th, mode="normal"):
    if w <= 0 or h <= 0:
        return
    if not FX_ENABLED:
        if mode == "active":
            fill_rect(r, x, y, w, h, lerp_color(th.panel, th.accent, 0.20))
        elif mode == "selected":
            fill_rect(r, x, y, w, h, lerp_color(th.panel, th.accent2, 0.12))
        else:
            fill_rect(r, x, y, w, h, th.panel)
        return
    if mode == "active":
        c1 = lerp_color(th.panel, th.accent, 0.22)
        c2 = lerp_color(th.panel, th.accent2, 0.14)
    elif mode == "selected":
        c1 = lerp_color(th.panel, th.accent2, 0.14)
        c2 = lerp_color(th.panel, th.accent, 0.07)
    else:
        c1 = lerp_color(th.panel, th.panel_edge, 0.08)
        c2 = lerp_color(th.panel, th.panel_edge, 0.16)
    steps = 6
    sw = max(1, w // steps)
    for i in range(steps):
        t = i / max(1, steps - 1)
        xx = x + i * sw
        ww = (x + w - xx) if i == steps - 1 else sw + 1
        if ww <= 0:
            continue
        fill_rect(r, xx, y, ww, h, lerp_color(c1, c2, t))
'''
    wr(KIT, kit)
    rep.append('✔ kit.py: panel_gradient/vgradient/line_gradient adicionados')
else:
    rep.append('✔ kit.py já tem gradientes')

# ───────────────────────── 3. notes_app.py ─────────────────────────
app = rd(APP)

# 3.1 debug condicional (performance + terminal limpo)
app = srep(app,
'''def _dbg(msg):
    sys.stderr.write(f"[SOFTCLUB-DEBUG] {msg}\\n")
    sys.stderr.flush()''',
'''SOFTCLUB_DEBUG = os.environ.get("SOFTCLUB_DEBUG") == "1"


def _dbg(msg):
    if SOFTCLUB_DEBUG:
        sys.stderr.write(f"[SOFTCLUB-DEBUG] {msg}\\n")
        sys.stderr.flush()''', '_dbg condicional')

# 3.2 cache em RAM (evita ler o .raw do disco a cada paint)
if '_MEM_CACHE' not in app:
    app = srep(app, 'TOPBAR_H, STATUS_H = 30, 24',
'''_MEM_CACHE = {}


def _mem_put(name, data):
    _MEM_CACHE[name] = data
    while len(_MEM_CACHE) > 3:
        _MEM_CACHE.pop(next(iter(_MEM_CACHE)))


TOPBAR_H, STATUS_H = 30, 24''', 'cache RAM (declaração)')
    app = srep(app,
'''    if p.exists() and p.stat().st_size == need:
        _dbg(f"cache hit: {p.name}")
        return p.read_bytes()''',
'''    hit = _MEM_CACHE.get(p.name)
    if hit is not None and len(hit) == need:
        return hit
    if p.exists() and p.stat().st_size == need:
        _dbg(f"cache hit: {p.name}")
        _mem_put(p.name, p.read_bytes())
        return _MEM_CACHE[p.name]''', 'cache RAM (leitura)')
    app = srep(app,
'''    try:
        p.write_bytes(bgra)''',
'''    _mem_put(p.name, bgra)
    try:
        p.write_bytes(bgra)''', 'cache RAM (gravação)')

# 3.3 import do EventBus + base de eventos
app = srep(app, 'from .editor_input import make_on_key, sel_range',
'from .editor_input import make_on_key, sel_range\nfrom .events import EventBus',
'import EventBus')

if 'def request_paint' not in app:
    app = srep(app, '    def load_notes():',
'''    bus = EventBus()
    state['_paint_requested'] = False
    state['_paint_reason'] = 'init'

    def load_notes():''', 'bus + flags')
    app = srep(app, '    def draw_ui():',
'''    def request_paint(reason="ui"):
        state['_paint_requested'] = True
        state['_paint_reason'] = reason

    def flush_paint():
        if state.pop('_paint_requested', False):
            paint()
            bus.emit("paint:frame", state.get('_paint_reason', 'ui'))

    def draw_ui():''', 'request_paint/flush_paint')

# 3.4 painéis com degradê
app = srep(app, 'kit.panel(r, 0, 0, W, TOPBAR_H, th.panel, th.panel_edge)',
'kit.panel_gradient(r, 0, 0, W, TOPBAR_H, th, steps=5)', 'topbar grad')
app = srep(app, 'kit.panel(r, 0, TOPBAR_H, SIDE_W, H - TOPBAR_H - STATUS_H, th.panel, th.panel_edge)',
'kit.panel_gradient(r, 0, TOPBAR_H, SIDE_W, H - TOPBAR_H - STATUS_H, th, steps=8)', 'sidebar grad')
app = srep(app, 'kit.panel(r, 0, H - STATUS_H, W, STATUS_H, th.panel, th.panel_edge)',
'kit.panel_gradient(r, 0, H - STATUS_H, W, STATUS_H, th, steps=4)', 'status grad')
app = srep(app, 'kit.panel(r, hx, hy, hw, hh, th.panel, th.accent)',
'kit.panel_gradient(r, hx, hy, hw, hh, th, steps=8, edge=th.accent)', 'help grad')
app = re.sub(r"kit\.panel\(r, pote_x, TOPBAR_H, pote_w, H - TOPBAR_H - STATUS_H,\s*\n\s*th\.panel_edge, th\.accent\)",
'kit.panel_gradient(r, pote_x, TOPBAR_H, pote_w, H - TOPBAR_H - STATUS_H,\n                       th, steps=8, edge=th.accent)', app, count=1)
app = re.sub(r"kit\.panel\(r, pote_x, TOPBAR_H, pote_w, H - TOPBAR_H - STATUS_H,\s*\n\s*th\.panel, th\.panel_edge\)",
'kit.panel_gradient(r, pote_x, TOPBAR_H, pote_w, H - TOPBAR_H - STATUS_H,\n                       th, steps=8)', app, count=1)
rep.append('✔ pote grad (regex)')

# 3.5 cores (sem branco puro; caret na cor de acento)
app = srep(app, "pivot_fg   = (255, 255, 255) if night else (40, 50, 65)",
"pivot_fg   = (235, 238, 246) if night else (34, 42, 54)", 'pivot_fg sem branco puro')
app = re.sub(r"cursor_rgb = .*\n", "cursor_rgb = th.accent2 if night else th.accent\n", app, count=1)
rep.append('✔ cursor_rgb = acento')

# 3.6 loop das linhas: degradê só na ativa + caret fino 2px
LOOP = re.compile(
    r"(?P<ind>[ \t]*)for i, \(ali, chunk, start_col\) in enumerate\(visual\[scroll:scroll \+ max_lines\]\):\n.*?\n(?P=ind)    y \+= 17",
    re.S)

def loop_repl(m):
    I = m.group('ind')
    a, b, c = I + '    ', I + '        ', I + '            '
    return '\n'.join([
        f"{I}for i, (ali, chunk, start_col) in enumerate(visual[scroll:scroll + max_lines]):",
        f"{a}vi = scroll + i",
        f"{a}row_y = y",
        f"{a}chunk_end = start_col + len(chunk)",
        f"{a}is_current = (ali == cur and focus != 'pote')",
        f"{a}is_selected = bool(sel and sel[0][0] <= ali <= sel[1][0])",
        f"{a}if is_current:",
        f"{b}kit.line_gradient(r, x0 - 5, row_y - 3, band_w, 17, th, mode='active')",
        f"{a}elif is_selected:",
        f"{b}kit.fill_rect(r, x0 - 5, row_y - 3, band_w, 17, sel_bg)",
        f"{a}if is_current:",
        f"{b}kit.draw_text(r, x0, row_y, chunk, pivot_fg, 13, 1)",
        f"{b}caret_here = (start_col <= cur_col < chunk_end",
        f"{b}              or (cur_col == chunk_end and vi == len(visual) - 1))",
        f"{b}if caret_here:",
        f"{c}prefix = chunk[:max(0, cur_col - start_col)]",
        f"{c}px_ = kit.measure_text(r, prefix, 13, 1)",
        f"{c}kit.fill_rect(r, x0 + max(0, px_) + 1, row_y - 1, 2, 14, cursor_rgb)",
        f"{a}else:",
        f"{b}kit.draw_text(r, x0, row_y, chunk, th.ink, 13, 1)",
        f"{a}y += 17",
    ])

if 'caret_here' not in app:
    app2, n = LOOP.subn(loop_repl, app, count=1)
    if n:
        app = app2
        rep.append('✔ loop de linhas refeito (caret 2px + grad só na ativa)')
    else:
        rep.append('⚠ loop de linhas não bateu — aplicar manualmente')

# 3.7 fiação de eventos (coalesce de repaint)
if '_raw_on_key' not in app:
    app = srep(app, 'on_key = make_on_key(state, r, root, paint, load_notes)',
'''_raw_on_key = make_on_key(state, r, root, request_paint, load_notes)

    def on_key(vk, text):
        bus.emit("input:key", {"vk": vk, "text": text})
        state['_paint_requested'] = False
        try:
            _raw_on_key(vk, text)
        finally:
            flush_paint()''', 'on_key via eventos')
    app = re.sub(
        r"if hasattr\(r, 'on_resize'\):\s*\n\s*r\.on_resize\(lambda w, h:.*?\)",
'''if hasattr(r, 'on_resize'):
        def handle_resize(w, h):
            state['size'] = (w, h)
            request_paint("resize")
            flush_paint()
        r.on_resize(handle_resize)''', app, count=1)
    rep.append('✔ resize via request_paint')
    app = srep(app, '''    _dbg("calling paint()")
    paint()''',
'''    _dbg("calling startup paint")
    request_paint("startup")
    flush_paint()
    bus.emit("app:start", {"theme": state['theme'], "seed": state['seed']})''', 'startup via eventos')

wr(APP, app)

# ───────────────────────── 4. bg_gen: domar os "tubes" ─────────────────────────
bg = rd(BG)
bg0 = bg
bg = srep(bg, 'if dy <= 0.004: tf = max(tf, 0.85)',
              'if dy <= 0.004: tf = max(tf, 0.30)', 'tubes: força 0.85→0.30')
bg = srep(bg, 'for tfy in (0.30, 0.44):',
              'for tfy in (0.86, 0.93):', 'tubes: posição → rodapé')
bg = re.sub(r'elif dy < 0\.03: tf = max\(tf, 0\.1\d?\)',
            'elif dy < 0.02: tf = max(tf, 0.10)', bg, count=1)
if bg != bg0:
    wr(BG, bg)
    # invalida caches de fundo (a chave não cobre mudança no bg_gen)
    cache = ROOT / '.doxoade' / 'benzaiten' / 'softclub'
    if cache.exists():
        for f in cache.glob('*.raw'):
            f.unlink()
        rep.append('✔ caches .raw invalidados (fundo será regerado)')

print('\n'.join(rep))
print('— fim. Rode: doxoade gui softclub --run')