# fix_softclub_true_glass.py — uso: python fix_softclub_true_glass.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
KIT, APP, BGI, REN = SC/'kit.py', SC/'notes_app.py', SC/'bg_image.py', SC/'renderer.py'
rep = []

# ── kit: flag borders-only + panel_gradient com solid ──
kit = KIT.read_text(encoding='utf-8')
if 'GLASS_BORDERS_ONLY' not in kit:
    kit = re.sub(r'^GLASS_PAL = None.*$',
                 'GLASS_PAL = None\nGLASS_BORDERS_ONLY = False  # corpo transparente: só bordas',
                 kit, count=1, flags=re.M)
    rep.append('✔ kit: GLASS_BORDERS_ONLY')
NEW_PG = '''def panel_gradient(r, x, y, w, h, th, steps=8, edge=None, solid=False):
    """Painel c/ degradê | vidro fosco c/ GLASS_PAL | só bordas c/ GLASS_BORDERS_ONLY
    (solid=True força preenchimento — overlay de ajuda)."""
    if not FX_ENABLED:
        panel(r, x, y, w, h, th.panel, th.panel_edge)
        return
    if not (GLASS_BORDERS_ONLY and not solid):
        if GLASS_PAL:
            avg = tuple(GLASS_PAL.get('avg', (128, 128, 128)))
            dom = GLASS_PAL.get('dominant') or [avg]
            lig = tuple(dom[0])
            c1 = lerp_color(avg, th.panel, 0.42)
            c2 = lerp_color(avg, th.panel, 0.80)
            vgradient(r, x, y, w, h, c1, c2, steps=steps)
            spec = lerp_color(lig, (236, 240, 246), 0.55)
            fill_rect(r, x, y, w, 1, spec)
            fill_rect(r, x, y + 1, w, 1, lerp_color(spec, c1, 0.5))
        else:
            c1 = lerp_color(th.panel, th.ink_muted, 0.14)
            c2 = lerp_color(th.panel, th.bottom, 0.38)
            vgradient(r, x, y, w, h, c1, c2, steps=steps)
    if edge:
        _border(r, x, y, w, h, edge)
        double_bevel(r, x + 1, y + 1, w - 2, h - 2, th, t=1)
    else:
        double_bevel(r, x, y, w, h, th, t=2)
'''
kit, n = re.subn(r'def panel_gradient\(r, x, y, w, h, th, steps=8, edge=None, solid=False\):.*?double_bevel\(r, x, y, w, h, th, t=2\)\n',
                 NEW_PG, kit, count=1, flags=re.S)
if not n:
    kit, n = re.subn(r'def panel_gradient\(r, x, y, w, h, th, steps=8, edge=None\):.*?double_bevel\(r, x, y, w, h, th, t=2\)\n',
                     NEW_PG, kit, count=1, flags=re.S)
rep.append('✔ kit: panel_gradient (solid/borders-only)' if n else '⚠ kit: panel_gradient não casou')
KIT.write_text(kit, encoding='utf-8')

# ── bg_image: render_glass (tint 1x em half-res) + stamp + cache clear ──
bgi = BGI.read_text(encoding='utf-8')
if 'def render_glass' not in bgi:
    GLASS = '''
_GLASS_CACHE = {}

def _bg_stamp():
    p = wanted_bg_path()
    if not p:
        return None
    try:
        st = Path(p).stat()
        return (p, st.st_mtime_ns, st.st_size)
    except OSError:
        return None

def render_glass(W, H, variant, rects, panel_rgb):
    """Fundo + tint translúcido dos painéis, composto 1x em half-res.
    Retorna (bgra, bw, bh) ou None."""
    base = render_full(W, H, variant)
    if not base:
        return None
    bgra, bw, bh = base
    key = (_bg_stamp(), bw, bh, variant, tuple(rects), tuple(panel_rgb))
    hit = _GLASS_CACHE.get(key)
    if hit:
        return hit
    buf = bytearray(bgra)
    sx, sy = bw / float(W), bh / float(H)
    pr, pg, pb = panel_rgb
    for (rx, ry, rw, rh) in rects:
        x0 = max(0, int(rx * sx)); y0 = max(0, int(ry * sy))
        x1 = min(bw, int((rx + rw) * sx) + 1); y1 = min(bh, int((ry + rh) * sy) + 1)
        hgt = max(1, y1 - y0)
        for yy in range(y0, y1):
            a = 0.16 + 0.18 * ((yy - y0) / hgt)   # alpha em degradê (topo mais limpo)
            row = yy * bw * 4
            for xx in range(x0, x1):
                j = row + xx * 4
                buf[j]     += int((pb - buf[j])     * a)
                buf[j + 1] += int((pg - buf[j + 1]) * a)
                buf[j + 2] += int((pr - buf[j + 2]) * a)
    out = bytes(buf)
    _GLASS_CACHE[key] = (out, bw, bh)
    while len(_GLASS_CACHE) > 3:
        _GLASS_CACHE.pop(next(iter(_GLASS_CACHE)))
    return (out, bw, bh)

'''
    bgi = bgi.replace('def process_async', GLASS + 'def process_async', 1)
    bgi = bgi.replace('_FULL_CACHE.clear()', '_FULL_CACHE.clear()\n    _GLASS_CACHE.clear()', 1)
    bgi = bgi.replace("sem decoder p/ este formato (fallback procedural)",
                      "sem decoder p/ este formato — p/ WebP instale 'Extensões de imagem WebP' (MS Store); fallback procedural")
    BGI.write_text(bgi, encoding='utf-8')
    rep.append('✔ bg_image: render_glass (vidro 1x)')
else:
    rep.append('✔ bg_image: render_glass já presente')

# ── renderer: style_titlebar (DWM, sem link novo) ──
ren = REN.read_text(encoding='utf-8')
if 'style_titlebar' not in ren:
    ren = ren.replace('    def request_repaint(self):',
'''    def style_titlebar(self, dark, border_rgb, caption_rgb):
        try:
            fn = self.lib.dxgui_set_titlebar_style
            fn.argtypes = [ctypes.c_int, ctypes.c_uint, ctypes.c_uint]
            fn.restype = None
            cref = lambda c: (c[2] << 16) | (c[1] << 8) | c[0]
            fn(1 if dark else 0, cref(border_rgb), cref(caption_rgb))
        except AttributeError:
            pass

    def request_repaint(self):''', 1)
    REN.write_text(ren, encoding='utf-8')
    rep.append('✔ renderer: style_titlebar')

# ── notes_app: wiring do vidro + titlebar + overlay solid ──
app = APP.read_text(encoding='utf-8')
app, n1 = re.subn(
    r"([ \t]*)th = THEMES\[state\['theme'\]\]\n"
    r"[ \t]*photo = False\n"
    r"([ \t]*)if bg_image\.custom_active\(\):\n"
    r"[ \t]*pal = bg_image\.get_image_palette\(\)\n"
    r"[ \t]*if pal:\n"
    r"[ \t]*th = photo_theme_for\(state\['theme'\], pal\)\n"
    r"[ \t]*photo = True\n"
    r"[ \t]*W, H = state\['size'\]\n",
    lambda m: (f"{m.group(1)}th = THEMES[state['theme']]\n"
               f"{m.group(1)}photo = False\n"
               f"{m.group(1)}pal = None\n"
               f"{m.group(1)}if bg_image.custom_active():\n"
               f"{m.group(1)}    pal = bg_image.get_image_palette()\n"
               f"{m.group(1)}    if pal:\n"
               f"{m.group(1)}        th = photo_theme_for(state['theme'], pal)\n"
               f"{m.group(1)}        photo = True\n"
               f"{m.group(1)}W, H = state['size']\n"
               f"{m.group(1)}kit.GLASS_PAL = pal if photo else None\n"
               f"{m.group(1)}kit.GLASS_BORDERS_ONLY = photo\n"),
    app, count=1)
rep.append('✔ notes_app: flags de vidro' if n1 else '⚠ notes_app: bloco photo não casou')

if 'def _glass_rects' not in app:
    app = app.replace('def run_notes_gui(',
'''def _glass_rects(W, H):
    return [
        (0, 0, W, TOPBAR_H),
        (0, TOPBAR_H, SIDE_W, H - TOPBAR_H - STATUS_H),
        (W - POTE_W, TOPBAR_H, POTE_W, H - TOPBAR_H - STATUS_H),
        (0, H - STATUS_H, W, STATUS_H),
    ]


def run_notes_gui(''', 1)
    rep.append('✔ notes_app: _glass_rects')

app, n2 = re.subn(
    r"([ \t]*)if bg_image\.custom_active\(\):\n"
    r"[ \t]*variant = 'night' if state\['theme'\] == 'night' else 'day'\n"
    r"[ \t]*res = bg_image\.render_full\(w, h, variant\)\n",
    lambda m: (f"{m.group(1)}if bg_image.custom_active():\n"
               f"{m.group(1)}    variant = 'night' if state['theme'] == 'night' else 'day'\n"
               f"{m.group(1)}    res = bg_image.render_glass(w, h, variant, _glass_rects(w, h), th.panel)\n"
               f"{m.group(1)}    if res is None:\n"
               f"{m.group(1)}        res = bg_image.render_full(w, h, variant)\n"),
    app, count=1)
rep.append('✔ notes_app: paint usa render_glass' if n2 else '⚠ notes_app: paint não casou')

app, n3 = re.subn(r"([ \t]*)night = state\['theme'\] == 'night'\n",
    lambda m: (m.group(0) +
               f"{m.group(1)}tb_key = (state['theme'], bool(photo), tuple(th.panel), tuple(th.panel_edge))\n"
               f"{m.group(1)}if state.get('_tb_key') != tb_key:\n"
               f"{m.group(1)}    state['_tb_key'] = tb_key\n"
               f"{m.group(1)}    r.style_titlebar(night, th.panel_edge, th.panel)\n"),
    app, count=1)
rep.append('✔ notes_app: titlebar estilizada por tema' if n3 else '⚠ notes_app: night-anchor não casou')

app, n4 = re.subn(r"kit\.panel_gradient\(r, hx, hy, hw, hh, th, steps=8, edge=th\.accent\)",
                  "kit.panel_gradient(r, hx, hy, hw, hh, th, steps=8, edge=th.accent, solid=True)", app, count=1)
rep.append('✔ notes_app: overlay de ajuda sólido' if n4 else '⚠ overlay não casou')
APP.write_text(app, encoding='utf-8')

for f in (KIT, APP, BGI, REN):
    ast.parse(f.read_text(encoding='utf-8'))
    rep.append(f'✔ sintaxe OK: {f.name}')
print('\n'.join(rep))