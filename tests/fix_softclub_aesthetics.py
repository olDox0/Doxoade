# fix_softclub_aesthetics.py — uso: python fix_softclub_aesthetics.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
KIT, APP, BGI = SC / 'kit.py', SC / 'notes_app.py', SC / 'bg_image.py'
rep = []

# ───────────────────────── 1. kit.py: ring + double_bevel ─────────────────────────
kit = KIT.read_text(encoding='utf-8')

if 'def double_bevel' not in kit:
    kit += '''

def ring(r, x, y, w, h, c_top, c_bottom, c_side=None):
    """Anel 1px com degradê vertical (top/bottom diferentes, lados no meio)."""
    if w <= 0 or h <= 0:
        return
    c_side = c_side or lerp_color(c_top, c_bottom, 0.5)
    fill_rect(r, x, y, w, 1, c_top)
    fill_rect(r, x, y + h - 1, w, 1, c_bottom)
    if h > 2:
        fill_rect(r, x, y + 1, 1, h - 2, c_side)
        fill_rect(r, x + w - 1, y + 1, 1, h - 2, c_side)


def double_bevel(r, x, y, w, h, th, t=2):
    """
    Borda dupla Gen-X (perspectiva elegante):
      anel EXTERNO claro  — luz que vem de fora
      anel INTERNO escuro — sombra interna
    Cada anel com `t` px e degradê vertical sutil.
    """
    light = lerp_color(th.panel, th.ink_muted, 0.32)
    dark  = lerp_color(th.panel_edge, th.bottom, 0.50)

    # ── externo (claro) ──
    ring(r, x, y, w, h,
         lerp_color(light, th.ink_muted, 0.18),
         lerp_color(light, th.panel_edge, 0.30))
    if t >= 2:
        ring(r, x + 1, y + 1, w - 2, h - 2,
             light,
             lerp_color(light, th.panel, 0.40))

    # ── interno (escuro) ──
    ring(r, x + t, y + t, w - 2 * t, h - 2 * t,
         lerp_color(dark, th.panel, 0.25),
         dark)
    if t >= 2:
        ring(r, x + t + 1, y + t + 1, w - 2 * (t + 1), h - 2 * (t + 1),
             dark,
             lerp_color(dark, th.bottom, 0.30))
'''
    rep.append('✔ kit: ring + double_bevel')

# panel_gradient passa a usar double_bevel
old_border = '    _border(r, x, y, w, h, edge or th.panel_edge)\n'
new_border = ('    if edge:\n'
              '        _border(r, x, y, w, h, edge)\n'
              '        double_bevel(r, x + 1, y + 1, w - 2, h - 2, th, t=1)\n'
              '    else:\n'
              '        double_bevel(r, x, y, w, h, th, t=2)\n')
if old_border in kit:
    kit = kit.replace(old_border, new_border, 1)
    rep.append('✔ kit: panel_gradient → double_bevel')

# linha ativa com micro-bevel (fio claro em cima, escuro embaixo)
old_tail = '''        if ww <= 0:
            continue
        fill_rect(r, xx, y, ww, h, lerp_color(c1, c2, t))
'''
new_tail = old_tail + '''
    if mode == "active" and h >= 3:
        fill_rect(r, x, y, w, 1, lerp_color(c1, th.ink_muted, 0.45))
        fill_rect(r, x, y + h - 1, w, 1, lerp_color(c2, th.bottom, 0.45))
'''
if old_tail in kit and 'micro-bevel' not in kit:
    kit = kit.replace(old_tail, new_tail, 1)
    rep.append('✔ kit: line_gradient ativa com micro-bevel')

KIT.write_text(kit, encoding='utf-8')

# ───────────────────────── 2. bg_image.py (terreno do fundo novo) ─────────────────────────
if not BGI.exists() or 'def try_image_background' not in BGI.read_text(encoding='utf-8'):
    BGI.write_text('''# -*- coding: utf-8 -*-
# doxoade/tools/benzaiten_gui/softclub/bg_image.py
"""
SOFTCLUB BG_IMAGE — terreno p/ fundo fotográfico pre-processado, leve e embaçado.

Doutrina:
- opt-in : SOFTCLUB_BG=<caminho.png> ativa; sem env, usa bg_gen (procedural);
- leve   : decodifica 1×, reduz p/ thumbnail ~96px de largura;
- embaçado: downscale agressivo + 2× box blur + upscale BILINEAR (blur grátis);
- cache  : .raw BGRA chaveado por (mtime, size, WxH) — zero custo no paint.

Suporte hoje: PNG 8-bit RGB/RGBA não-entrelaçado, sem deps externas.
Futuro: JPEG (Pillow/stb), tint por tema, vinheta, grain, crossfade.
"""
import os
import struct
import zlib
from pathlib import Path


def wanted_bg_path():
    return os.environ.get('SOFTCLUB_BG', '').strip() or None


def _decode_png(data):
    """PNG mínimo: IHDR/IDAT/IEND, 8-bit, RGB(2)/RGBA(6), sem interlace."""
    if data[:8] != b'\\x89PNG\\r\\n\\x1a\\n':
        raise ValueError('não é PNG')
    pos, w, h, color, idat = 8, 0, 0, 0, bytearray()
    while pos + 8 <= len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        if ctype == b'IHDR':
            w, h, depth, color, _, _, inter = struct.unpack('>IIBBBBB', chunk)
            if depth != 8 or inter != 0 or color not in (2, 6):
                raise ValueError('PNG não suportado (use 8-bit RGB/RGBA)')
        elif ctype == b'IDAT':
            idat += chunk
        elif ctype == b'IEND':
            break
        pos += 12 + ln
    ch = 3 if color == 2 else 4
    stride = w * ch
    raw = zlib.decompress(bytes(idat))
    px = bytearray(w * h * ch)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]; p += 1
        line = bytearray(raw[p:p + stride]); p += stride
        if f == 1:
            for i in range(ch, stride):
                line[i] = (line[i] + line[i - ch]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                b = prev[i]
                c = prev[i - ch] if i >= ch else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        px[y * stride:(y + 1) * stride] = line
        prev = line
    return w, h, ch, bytes(px)


def _area_downscale(w, h, ch, px, tw, th):
    out = bytearray(tw * th * 3)
    for ty in range(th):
        y0 = ty * h // th
        y1 = max(y0 + 1, (ty + 1) * h // th)
        for tx in range(tw):
            x0 = tx * w // tw
            x1 = max(x0 + 1, (tx + 1) * w // tw)
            rs = gs = bs = n = 0
            for yy in range(y0, y1):
                base = yy * w * ch
                for xx in range(x0, x1):
                    i = base + xx * ch
                    rs += px[i]; gs += px[i + 1]; bs += px[i + 2]; n += 1
            o = (ty * tw + tx) * 3
            out[o] = rs // n; out[o + 1] = gs // n; out[o + 2] = bs // n
    return out


def _box_blur3(tw, th, buf):
    src = bytes(buf)
    for y in range(1, th - 1):
        for x in range(1, tw - 1):
            o = (y * tw + x) * 3
            for k in range(3):
                s = 0
                for dy in (-1, 0, 1):
                    rb = (y + dy) * tw * 3
                    for dx in (-1, 0, 1):
                        s += src[rb + (x + dx) * 3 + k]
                buf[o + k] = s // 9


def _bilinear_bgra(tw, th, small, W, H):
    out = bytearray(W * H * 4)
    for y in range(H):
        gy = (y + 0.5) * th / H - 0.5
        y0 = min(max(int(gy), 0), th - 2 if th > 1 else 0)
        fy = max(0.0, gy - y0)
        r0, r1 = y0 * tw * 3, (y0 + 1) * tw * 3
        o = y * W * 4
        for x in range(W):
            gx = (x + 0.5) * tw / W - 0.5
            x0 = min(max(int(gx), 0), tw - 2 if tw > 1 else 0)
            fx = max(0.0, gx - x0)
            i00 = r0 + x0 * 3
            i01 = r1 + x0 * 3
            for k in range(3):
                a = small[i00 + k]; b = small[i00 + 3 + k]
                c = small[i01 + k]; d = small[i01 + 3 + k]
                top = a + (b - a) * fx
                bot = c + (d - c) * fx
                v = int(top + (bot - top) * fy)
                out[o + (2 - k)] = v   # RGB → BGRA
            out[o + 3] = 255
            o += 4
    return bytes(out)


def try_image_background(W, H):
    """BGRA pronto da foto pre-processada, ou None (cai no bg_gen)."""
    path = wanted_bg_path()
    if not path:
        return None
    p = Path(path).expanduser()
    if not p.exists():
        return None
    try:
        from doxoade.tools.filesystem import _find_project_root
        st = p.stat()
        key = f"{st.st_mtime_ns}_{st.st_size}_{W}x{H}"
        cache = (Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten'
                 / 'softclub' / f"img_{p.stem}_{key}.raw")
        if cache.exists() and cache.stat().st_size == W * H * 4:
            return cache.read_bytes()
        w, h, ch, px = _decode_png(p.read_bytes())
        tw = 96
        th = max(8, int(96 * H / max(1, W)))
        small = _area_downscale(w, h, ch, px, tw, th)
        _box_blur3(tw, th, small)
        _box_blur3(tw, th, small)
        out = _bilinear_bgra(tw, th, small, W, H)
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(out)
        except OSError:
            pass
        return out
    except Exception:
        return None
''', encoding='utf-8')
    rep.append('✔ bg_image.py criado (terreno do fundo fotográfico)')
else:
    rep.append('✔ bg_image.py já existe')

# ───────────────────────── 3. hook no _load_or_render ─────────────────────────
app = APP.read_text(encoding='utf-8')
anchor = '    need = w * h * 4\n'
hook = ('    from .bg_image import try_image_background\n'
        '    _img = try_image_background(w, h)\n'
        '    if _img is not None and len(_img) == need:\n'
        '        return _img\n')
if 'try_image_background' not in app and anchor in app:
    app = app.replace(anchor, anchor + hook, 1)
    APP.write_text(app, encoding='utf-8')
    rep.append('✔ notes_app: hook do fundo fotográfico')

print('\n'.join(rep))
for f in (KIT, APP, BGI):
    try:
        ast.parse(f.read_text(encoding='utf-8'))
        print(f'✔ sintaxe OK: {f.name}')
    except SyntaxError as e:
        print(f'❌ {f.name} linha {e.lineno}: {e.msg}')