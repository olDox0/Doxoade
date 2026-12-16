# fix_softclub_lazy.py — uso: python fix_softclub_lazy.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
APP, BGI = SC / 'notes_app.py', SC / 'bg_image.py'

V3 = r'''# -*- coding: utf-8 -*-
# doxoade/tools/benzaiten_gui/softclub/bg_image.py
"""
SOFTCLUB BG_IMAGE v3 — lazy, processa 1x, usa como processado.

Ciclo de vida:
- get_processed() : lazy singleton — thumbnail + 2x box blur + PALETA;
                    grava <base>_small.raw (RGB) + <base>_meta.json (1x só);
- render_full(W,H): upscale bilinear 1x por tamanho (cache RAM+disco);
- depois disso    : o app NÃO reapresenta; o stretch de resize é nativo (C).

Paleta (terreno p/ temas derivados de foto):
  {'avg': [r,g,b], 'dominant': [[r,g,b]...6], 'vibrant': [r,g,b]}
CLI: python -m doxoade.tools.benzaiten_gui.softclub.bg_image <imagem>
"""
import json
import os
import struct
import subprocess
import sys
import zlib
from pathlib import Path

_PROC = None
_FULL_CACHE = {}


def _log(msg):
    if os.environ.get('SOFTCLUB_DEBUG') == '1':
        sys.stderr.write(f"[BG_IMAGE] {msg}\n")
        sys.stderr.flush()


def wanted_bg_path():
    v = (os.environ.get('SOFTCLUB_BG', '') or '').strip()
    return v.strip('"').strip("'").strip() or None


def custom_active():
    return wanted_bg_path() is not None


# ── PNG mínimo (fallback sem deps) ──
def _decode_png(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('não é PNG')
    pos, w, h, color, idat = 8, 0, 0, 0, bytearray()
    while pos + 8 <= len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        if ctype == b'IHDR':
            w, h, depth, color, _, _, inter = struct.unpack('>IIBBBBB', chunk)
            if depth != 8 or inter != 0 or color not in (2, 6):
                raise ValueError('PNG não suportado')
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


def _thumb_via_powershell(src, out_png, tw, th):
    ps = ("Add-Type -AssemblyName System.Drawing;"
          f"$s = [System.Drawing.Image]::FromFile('{src}');"
          f"$b = New-Object System.Drawing.Bitmap($s, {tw}, {th});"
          f"$b.Save('{out_png}', [System.Drawing.Imaging.ImageFormat]::Png);"
          "$b.Dispose(); $s.Dispose()")
    subprocess.run(['powershell', '-NoProfile', '-command', ps],
                   capture_output=True, timeout=20, check=True)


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


def _extract_palette(small):
    """Terreno p/ temas da foto: média + dominantes (buckets 3-bit) + vibrante."""
    buckets = {}
    rs = gs = bs = 0
    n = len(small) // 3
    for i in range(0, len(small), 3):
        r = small[i]; g = small[i + 1]; b = small[i + 2]
        rs += r; gs += g; bs += b
        e = buckets.setdefault((r >> 5, g >> 5, b >> 5), [0, 0, 0, 0])
        e[0] += 1; e[1] += r; e[2] += g; e[3] += b
    top = sorted(buckets.values(), key=lambda e: -e[0])[:6]
    dom = [[e[1] // e[0], e[2] // e[0], e[3] // e[0]] for e in top]
    vib = max(dom, key=lambda c: max(c) - min(c)) if dom else [0, 0, 0]
    return {'avg': [rs // n, gs // n, bs // n], 'dominant': dom, 'vibrant': vib}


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
                out[o + (2 - k)] = int(top + (bot - top) * fy)
            out[o + 3] = 255
            o += 4
    return bytes(out)


def _cache_dir():
    from doxoade.tools.filesystem import _find_project_root
    return Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten' / 'softclub'


def _base_name(p, st):
    return f"img_{p.stem}_{st.st_mtime_ns}_{st.st_size}"


def get_processed():
    """Lazy singleton: (tw, th, small_rgb, palette) — processa 1x só."""
    global _PROC
    if _PROC:
        return _PROC
    path = wanted_bg_path()
    if not path:
        return None
    p = Path(path).expanduser()
    if not p.exists():
        _log(f'arquivo não existe: {p}')
        return None
    try:
        st = p.stat()
        base = _base_name(p, st)
        cdir = _cache_dir()
        cdir.mkdir(parents=True, exist_ok=True)
        small_f = cdir / (base + '_small.raw')
        meta_f = cdir / (base + '_meta.json')
        if small_f.exists() and meta_f.exists():
            meta = json.loads(meta_f.read_text(encoding='utf-8'))
            small = small_f.read_bytes()
            if len(small) == meta['tw'] * meta['th'] * 3:
                _log(f'lazy: small cache hit ({small_f.name})')
                _PROC = (meta['tw'], meta['th'], small, meta.get('palette'))
                return _PROC
        # ── processa 1x ──
        tw, th = 96, 72
        data = None
        tmp = cdir / (base + '_tmp.png')
        try:
            _thumb_via_powershell(str(p), str(tmp), tw, th)
            data = _decode_png(tmp.read_bytes())
        except Exception as e:
            _log(f'powershell falhou ({e}); decoder puro')
        if data is None and p.suffix.lower() == '.png':
            data = _decode_png(p.read_bytes())
            if data[0] != tw or data[1] != th:
                small = _area_downscale(data[0], data[1], data[2], data[3], tw, th)
                data = (tw, th, 3, small)
        if data is None:
            return None
        w, h, ch, px = data
        small = bytearray(px) if ch == 3 else bytearray(_area_downscale(w, h, ch, px, tw, th))
        _box_blur3(tw, th, small)
        _box_blur3(tw, th, small)
        palette = _extract_palette(small)
        small_f.write_bytes(bytes(small))
        meta_f.write_text(json.dumps({'tw': tw, 'th': th, 'palette': palette},
                                     ensure_ascii=False), encoding='utf-8')
        _log(f'lazy: processado 1x ({base}) palette avg={palette["avg"]}')
        _PROC = (tw, th, bytes(small), palette)
        return _PROC
    except Exception as e:
        _log(f'erro: {e}')
        return None


def get_image_palette():
    proc = get_processed()
    return proc[3] if proc else None


def render_full(W, H):
    """Upscale bilinear 1x por tamanho (RAM+disco). Depois: stretch nativo."""
    proc = get_processed()
    if not proc:
        return None
    tw, th, small, _ = proc
    hit = _FULL_CACHE.get((W, H))
    if hit:
        return hit
    path = wanted_bg_path()
    p = Path(path).expanduser()
    base = _base_name(p, p.stat())
    full_f = _cache_dir() / (base + f'_{W}x{H}.raw')
    if full_f.exists() and full_f.stat().st_size == W * H * 4:
        hit = full_f.read_bytes()
        _FULL_CACHE[(W, H)] = hit
        return hit
    _log(f'render_full {W}x{H} (único p/ este tamanho)')
    out = _bilinear_bgra(tw, th, small, W, H)
    while len(_FULL_CACHE) >= 2:
        _FULL_CACHE.pop(next(iter(_FULL_CACHE)))
    _FULL_CACHE[(W, H)] = out
    try:
        full_f.write_bytes(out)
    except OSError:
        pass
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('uso: python -m doxoade.tools.benzaiten_gui.softclub.bg_image <imagem>')
        raise SystemExit(1)
    os.environ['SOFTCLUB_BG'] = sys.argv[1]
    proc = get_processed()
    if not proc:
        print('falha ao processar imagem')
        raise SystemExit(2)
    print(json.dumps(proc[3], indent=2))
'''

BGI.write_text(V3, encoding='utf-8')
print('✔ bg_image.py v3 (lazy + 1x + paleta no meta)')

app = APP.read_text(encoding='utf-8')

# importa o módulo no topo (lazy: nada é processado no import)
if 'from . import bg_image' not in app:
    app = app.replace('from .editor_input import make_on_key, sel_range',
                      'from .editor_input import make_on_key, sel_range\nfrom . import bg_image', 1)
    print('✔ import bg_image no topo')

# remove o hook antigo (processava por paint/tamanho)
old_hook = re.compile(
    r"^[ \t]*from \.bg_image import try_image_background as _tib\n"
    r"[ \t]*_img = _tib\(w, h\)\n"
    r"[ \t]*if _img is not None and len\(_img\) == need:\n"
    r"[ \t]*return _img\n", re.M)
app, n = old_hook.subn('', app, count=1)
if n:
    print('✔ hook antigo removido do _load_or_render')

# paint com ramo lazy: apresenta 1x; resize = stretch nativo + só UI
PAINT = re.compile(
    r"(?P<I>[ \t]*)def paint\(w=None, h=None\):\n"
    r"[ \t]*w = w or state\['size'\]\[0\]\n"
    r"[ \t]*h = h or state\['size'\]\[1\]\n"
    r"[ \t]*state\['size'\] = \(w, h\)\n"
    r"[ \t]*bgra = _load_or_render\(state\['theme'\], w, h, state\['seed'\]\)\n"
    r"[ \t]*r\.present\(bgra, w, h\)\n"
    r"[ \t]*draw_ui\(\)\n")

def paint_repl(m):
    I = m.group('I'); b = I + '    '; c = b + '    '
    return (I + "def paint(w=None, h=None):\n"
            + b + "w = w or state['size'][0]\n"
            + b + "h = h or state['size'][1]\n"
            + b + "state['size'] = (w, h)\n"
            + b + "if bg_image.custom_active():\n"
            + c + "# lazy: processa 1x; depois usa como processado (stretch nativo)\n"
            + c + "if state.get('_img_presented') != (w, h):\n"
            + c + "    bgra = bg_image.render_full(w, h)\n"
            + c + "    if bgra is None:\n"
            + c + "        bgra = _load_or_render(state['theme'], w, h, state['seed'])\n"
            + c + "    r.present(bgra, w, h)\n"
            + c + "    state['_img_presented'] = (w, h)\n"
            + c + "draw_ui()\n"
            + c + "return\n"
            + b + "bgra = _load_or_render(state['theme'], w, h, state['seed'])\n"
            + b + "r.present(bgra, w, h)\n"
            + b + "draw_ui()\n")

app, n = PAINT.subn(paint_repl, app, count=1)
print('✔ paint com ramo lazy' if n else '❌ paint não casou')

APP.write_text(app, encoding='utf-8')
for f in (APP, BGI):
    ast.parse(f.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {f.name}')