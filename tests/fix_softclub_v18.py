# fix_softclub_v18.py — uso: python fix_softclub_v18.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
BGI, KIT, PAL, APP = SC / 'bg_image.py', SC / 'kit.py', SC / 'palette.py', SC / 'notes_app.py'

# ── 1) bg_image: animator + recolor saturado ─────────────────────
src = BGI.read_text(encoding='utf-8')

NEW_ANIM = '''def _ensure_animator():
    """Thread daemon: avança _frame_idx (ping-pong) e pede repaint no delay real."""
    global _ANIM
    with _LOCK:
        if _ANIM is not None:
            return
        _ANIM = 'boot'
    def loop():
        global _frame_idx
        while True:
            proc = _PROC
            n = len(proc[2]) if proc else 0
            if n < 2:
                time.sleep(0.30)
                continue
            seq = _pp_sequence(n)
            _frame_idx = (_frame_idx + 1) % len(seq)
            fi = seq[_frame_idx % len(seq)]
            if _REPAINT:
                try:
                    _REPAINT()
                except Exception:
                    pass
            try:
                d = max(0.03, min(0.5, proc[4][fi % len(proc[4])] / 1000.0))
            except Exception:
                d = 0.10
            time.sleep(d)
    t = threading.Thread(target=loop, daemon=True)
    t.start()
    _ANIM = t

'''

NEW_RECOLOR = '''_SAT_BOOST = {'day': 0.45, 'night': 0.12}
_CHROMA_MIX = {'day': 0.50, 'night': 0.22}

def _cl255(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))

def _recolor_v18(small, tw, th, variant):
    """Recolor legível + croma de volta: day vivo/saturado, night sóbrio.
    - boost: saturação em torno da média (cor mais viva);
    - mix  : hue original re-escalado p/ a luminância alvo (sem estourar)."""
    base = _recolor_rgb(small, tw, th, variant)
    boost = _SAT_BOOST.get(variant, 0.0)
    mix = _CHROMA_MIX.get(variant, 0.0)
    out = bytearray(len(base))
    for i in range(0, len(base), 3):
        r, g, b = base[i], base[i + 1], base[i + 2]
        if boost > 0.0:
            m = (r + g + b) / 3.0
            r += (r - m) * boost; g += (g - m) * boost; b += (b - m) * boost
        if mix > 0.0:
            o_r, o_g, o_b = small[i], small[i + 1], small[i + 2]
            L = (o_r * 299 + o_g * 587 + o_b * 114) // 1000
            Lt = (max(0, min(255, r)) * 299 + max(0, min(255, g)) * 587 + max(0, min(255, b)) * 114) // 1000
            if L > 4:
                f = Lt / L
                hr, hg, hb = min(255, o_r * f), min(255, o_g * f), min(255, o_b * f)
            else:
                hr = hg = hb = Lt
            r += (hr - r) * mix; g += (hg - g) * mix; b += (hb - b) * mix
        out[i] = _cl255(r); out[i + 1] = _cl255(g); out[i + 2] = _cl255(b)
    return bytes(out)

'''

i = src.find('def _ensure_animator')
j = src.find('def _render_one')
if i != -1 and j != -1 and j > i:
    src = src[:i] + NEW_ANIM + NEW_RECOLOR + src[j:]
    print('✔ bg_image: _ensure_animator reinstalado + _recolor_v18 (saturação)')
else:
    print('⚠ anchors _ensure_animator/_render_one não encontrados')

# liga o animator no render_full (n > 1)
old = "    sig = _SRC_SIG\n    n = len(proc[2])\n"
new = "    sig = _SRC_SIG\n    n = len(proc[2])\n    if n > 1:\n        _ensure_animator()\n"
if old in src:
    src = src.replace(old, new, 1)
    print('✔ bg_image: render_full agora sobe o animator (GIF/webp animam)')
else:
    print('⚠ anchor render_full (sig/n) não encontrado')

# _render_one usa o recolor v18
old = "        rec = _recolor_rgb(smalls[i], tw, th, variant)"
new = "        rec = _recolor_v18(smalls[i], tw, th, variant)"
if old in src:
    src = src.replace(old, new, 1)
    print('✔ bg_image: _render_one → _recolor_v18')
else:
    print('⚠ anchor _recolor_rgb em _render_one não encontrado')
BGI.write_text(src, encoding='utf-8')

# ── 2) kit: borda pela cor dominante (EDGE_TINT) ─────────────────
kit = KIT.read_text(encoding='utf-8')
if 'EDGE_TINT' not in kit:
    kit = kit.replace('GLASS_BORDERS_ONLY = False',
                      'GLASS_BORDERS_ONLY = False\nEDGE_TINT = None', 1)
    print('✔ kit: EDGE_TINT declarado')

NEW_BEVEL = '''def double_bevel(r, x, y, w, h, th, t=2):
    """Borda dupla Gen-X; com EDGE_TINT usa a dominante da foto:
    escura -> degradê branco (sheen) | clara -> claro topo / escuro base."""
    if EDGE_TINT:
        lum = (EDGE_TINT[0] * 299 + EDGE_TINT[1] * 587 + EDGE_TINT[2] * 114) // 1000
        if lum < 96:
            light = lerp_color(EDGE_TINT, (250, 252, 255), 0.78)
            mid   = lerp_color(EDGE_TINT, (250, 252, 255), 0.42)
            dark  = lerp_color(EDGE_TINT, (250, 252, 255), 0.18)
        else:
            light = lerp_color(EDGE_TINT, (255, 255, 255), 0.40)
            mid   = tuple(EDGE_TINT)
            dark  = lerp_color(EDGE_TINT, (18, 20, 26), 0.38)
    else:
        light = lerp_color(th.panel, th.ink_muted, 0.32)
        mid   = light
        dark  = lerp_color(th.panel_edge, th.bottom, 0.50)
    ring(r, x, y, w, h, light, mid)
    if t >= 2:
        ring(r, x + 1, y + 1, w - 2, h - 2,
             mid, lerp_color(mid, th.panel, 0.45))
    ring(r, x + t, y + t, w - 2 * t, h - 2 * t,
         lerp_color(dark, th.panel, 0.25),
         dark)
    if t >= 2:
        ring(r, x + t + 1, y + t + 1, w - 2 * (t + 1), h - 2 * (t + 1),
             dark,
             lerp_color(dark, th.bottom, 0.30))
'''
i = kit.find('def double_bevel')
if i != -1:
    k = kit.find('\ndef ', i + 4)
    kit = kit[:i] + NEW_BEVEL + (kit[k:] if k != -1 else '')
    print('✔ kit: double_bevel com EDGE_TINT (dominante + sheen branco)')
KIT.write_text(kit, encoding='utf-8')

# ── 3) notes_app: publica a dominante p/ o kit ───────────────────
app = APP.read_text(encoding='utf-8')
old = ("                pal = bg_image.get_image_palette()\n"
       "                if pal:\n"
       "                    _ = photo_theme_for(state['theme'], pal)  # aquece cache de temas\n")
new = ("                pal = bg_image.get_image_palette()\n"
       "                if pal:\n"
       "                    _ = photo_theme_for(state['theme'], pal)  # aquece cache de temas\n"
       "                    dom = pal.get('dominant') or [pal.get('avg', (128, 128, 128))]\n"
       "                    kit.EDGE_TINT = tuple(int(c) for c in dom[0])\n"
       "                else:\n"
       "                    kit.EDGE_TINT = None\n")
if old in app:
    app = app.replace(old, new, 1)
    print('✔ notes_app: EDGE_TINT = dominante da foto')
else:
    print('⚠ anchor palette em notes_app não encontrado')
APP.write_text(app, encoding='utf-8')

# ── 4) palette: day com tinta/acentos vivos ──────────────────────
pal = PAL.read_text(encoding='utf-8')
old = ("    panel = (206, 218, 234)\n"
       "    ink       = (16, 24, 38)\n"
       "    ink_muted = (44, 58, 78)\n"
       "    accent    = _sat(_lerp(vib, _DARK, 0.45), 0.45)\n"
       "    accent2   = _sat(_lerp(d2,  _DARK, 0.55), 0.35)\n")
new = ("    panel = _sat(_lerp(avg, (208, 220, 236), 0.55), 0.22)\n"
       "    ink       = (10, 18, 32)\n"
       "    ink_muted = _sat(_lerp(avg, _DARK, 0.60), 0.30)\n"
       "    accent    = _sat(_lerp(vib, _DARK, 0.30), 0.75)\n"
       "    accent2   = _sat(_lerp(d2,  _DARK, 0.40), 0.60)\n")
if old in pal:
    pal = pal.replace(old, new, 1)
    print('✔ palette: day-foto com textos/acentos vivos')
old = "        top=_lighten(dom[0], 0.40),  bottom=_lighten(dom[-1], 0.25),"
new = "        top=_sat(_lighten(dom[0], 0.28), 0.35),  bottom=_sat(_lighten(dom[-1], 0.14), 0.45),"
if old in pal:
    pal = pal.replace(old, new, 1)
    print('✔ palette: day-foto com top/bottom saturados')
PAL.write_text(pal, encoding='utf-8')

for p in (BGI, KIT, PAL, APP):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')