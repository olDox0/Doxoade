# fix_softclub_bg_hook.py — uso: python fix_softclub_bg_hook.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
APP, BGI = SC / 'notes_app.py', SC / 'bg_image.py'

V2 = r'''# -*- coding: utf-8 -*-
# doxoade/tools/benzaiten_gui/softclub/bg_image.py
"""
SOFTCLUB BG_IMAGE v2 — fundo fotográfico pre-processado, leve e embaçado.

- opt-in   : SOFTCLUB_BG=<caminho> (aspas toleradas);
- formatos : qualquer um que o Windows abra (JPG/PNG/BMP/GIF) via System.Drawing;
             fallback sem deps: decoder PNG puro;
- embaçado : thumbnail minúscula + 2x box blur + upscale BILINEAR;
- cache    : .raw BGRA por (mtime, size, WxH) — paint nunca reprocessa.
"""
import os
import struct
import subprocess
import sys
import zlib
from pathlib import Path


def _log(msg):
    if os.environ.get('SOFTCLUB_DEBUG') == '1':
        sys.stderr.write(f"[BG_IMAGE] {msg}\n")
        sys.stderr.flush()


def wanted_bg_path():
    v = (os.environ.get('SOFTCLUB_BG', '') or '').strip()
    return v.strip('"').strip("'").strip() or None


def _decode_png(data):
    """PNG mínimo: 8-bit RGB(2)/RGBA(6), sem interlace."""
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
    """Thumbnail nativa (GDI+) — rápida p/ qualquer formato do Windows."""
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


def try_image_background(W, H):
    """BGRA pronto da foto embaçada, ou None (cai no bg_gen)."""
    path = wanted_bg_path()
    if not path:
        return None
    p = Path(path).expanduser()
    if not p.exists():
        _log(f'arquivo não existe: {p}')
        return None
    try:
        from doxoade.tools.filesystem import _find_project_root
        st = p.stat()
        key = f"{st.st_mtime_ns}_{st.st_size}_{W}x{H}"
        cdir = Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten' / 'softclub'
        cache = cdir / f"img_{p.stem}_{key}.raw"
        if cache.exists() and cache.stat().st_size == W * H * 4:
            return cache.read_bytes()

        tw = 96
        th = max(8, int(96 * H / max(1, W)))
        cdir.mkdir(parents=True, exist_ok=True)

        # 1) thumbnail nativa (qualquer formato); 2) fallback: PNG puro
        data = None
        tmp = cdir / f"_thumb_{p.stem}_{tw}x{th}.png"
        try:
            _thumb_via_powershell(str(p), str(tmp), tw, th)
            data = _decode_png(tmp.read_bytes())
        except Exception as e:
            _log(f'powershell falhou ({e}); tentando decoder puro')
        if data is None and p.suffix.lower() == '.png':
            data = _decode_png(p.read_bytes())
        if data is None:
            _log('sem decoder disponível p/ este formato')
            return None
        w, h, ch, px = data

        small = _area_downscale(w, h, ch, px, tw, th)
        _box_blur3(tw, th, small)
        _box_blur3(tw, th, small)
        out = _bilinear_bgra(tw, th, small, W, H)
        try:
            cache.write_bytes(out)
        except OSError:
            pass
        _log(f'ok: {p.name} -> {cache.name}')
        return out
    except Exception as e:
        _log(f'erro: {e}')
        return None
'''

BGI.write_text(V2, encoding='utf-8')
print('✔ bg_image.py v2 (aspas + qualquer formato + log)')

app = APP.read_text(encoding='utf-8')
if 'try_image_background' not in app:
    m = re.search(r"(?P<L>[ \t]*need = w \*\s*h \* 4\n)", app)
    if not m:
        raise SystemExit('❌ anchor "need =" não encontrado no notes_app.py')
    I = m.group('L')[:len(m.group('L')) - len(m.group('L').lstrip())]
    hook = (I + "from .bg_image import try_image_background as _tib\n"
            + I + "_img = _tib(w, h)\n"
            + I + "if _img is not None and len(_img) == need:\n"
            + I + "    return _img\n")
    app = app[:m.end()] + hook + app[m.end():]
    APP.write_text(app, encoding='utf-8')
    print('✔ hook inserido no _load_or_render')
else:
    print('✔ hook já presente')

for f in (APP, BGI):
    ast.parse(f.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {f.name}')