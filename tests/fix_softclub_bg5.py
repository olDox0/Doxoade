# fix_softclub_bg5.py — uso: python fix_softclub_bg5.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
BGI, APP = SC / 'bg_image.py', SC / 'notes_app.py'

V5 = r'''# -*- coding: utf-8 -*-
# doxoade/tools/benzaiten_gui/softclub/bg_image.py
"""
SOFTCLUB BG_IMAGE v5 — lazy, 1x, variantes por tema, drop assíncrono, NÃO-bloqueante.

Doutrina Ma'at deste módulo:
- a thread de UI NUNCA decodifica nem faz upscale: só apresenta buffers prontos;
- variante não pronta -> render_full retorna None (caller usa fallback procedural);
- worker prepara o small 1x e os fulls por demanda, em HALF-RES (4x mais barato);
- o C estica o half-res com HALFTONE — o blur já esconde a diferença;
- fx/fy clampados a [0,1] (IndexError-proof).
"""
import json
import os
import struct
import subprocess
import sys
import threading
import zlib
from pathlib import Path

_PROC = None
_FULL_CACHE = {}
_OVERRIDE = None
_PENDING = set()
_LOCK = threading.Lock()
_PROC_LOCK = threading.Lock()
_PS_LOCK = threading.Lock()
_REPAINT = None
_OK_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.gif'}


def _log(msg):
    if os.environ.get('SOFTCLUB_DEBUG') == '1':
        sys.stderr.write(f"[BG_IMAGE] {msg}\n")
        sys.stderr.flush()


def wanted_bg_path():
    if _OVERRIDE:
        return _OVERRIDE
    v = (os.environ.get('SOFTCLUB_BG', '') or '').strip()
    return v.strip('"').strip("'").strip() or None


def custom_active():
    return wanted_bg_path() is not None


def set_repaint_fn(fn):
    global _REPAINT
    _REPAINT = fn


def set_bg_path(path):
    """Override runtime (drag&drop). Reseta artefatos; worker reprocessa."""
    global _OVERRIDE, _PROC
    p = Path(str(path)).expanduser()
    if p.suffix.lower() not in _OK_EXT or not p.exists():
        return False
    _OVERRIDE = str(p)
    _PROC = None
    _FULL_CACHE.clear()
    with _LOCK:
        _PENDING.clear()
    _log(f'bg override: {p.name}')
    return True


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
                   capture_output=True, timeout=30, check=True)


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


def _lut_for(variant):
    """day: identidade | night: contraste +10% e brilho ~45% (legibilidade)."""
    lut = bytearray(range(256))
    if variant == 'night':
        for c in range(256):
            v = ((c - 128) * 110) // 100 + 128
            v = (v * 46) // 100
            lut[c] = 0 if v < 0 else (255 if v > 255 else v)
    return bytes(lut)


def _bilinear_bgra(tw, th, small, W, H, lut):
    """Upscale bilinear com fx/fy clampados (IndexError-proof)."""
    tw = max(2, tw); th = max(2, th)
    out = bytearray(W * H * 4)
    for y in range(H):
        gy = (y + 0.5) * th / H - 0.5
        y0 = int(gy)
        if y0 < 0:
            y0, fy = 0, 0.0
        elif y0 > th - 2:
            y0, fy = th - 2, 1.0
        else:
            fy = gy - y0
        r0, r1 = y0 * tw * 3, (y0 + 1) * tw * 3
        o = y * W * 4
        for x in range(W):
            gx = (x + 0.5) * tw / W - 0.5
            x0 = int(gx)
            if x0 < 0:
                x0, fx = 0, 0.0
            elif x0 > tw - 2:
                x0, fx = tw - 2, 1.0
            else:
                fx = gx - x0
            i00 = r0 + x0 * 3
            i01 = r1 + x0 * 3
            for k in range(3):
                a = small[i00 + k]; b = small[i00 + 3 + k]
                c = small[i01 + k]; d = small[i01 + 3 + k]
                top = a + (b - a) * fx
                bot = c + (d - c) * fx
                v = int(top + (bot - top) * fy)
                out[o + (2 - k)] = lut[v if 0 <= v <= 255 else (0 if v < 0 else 255)]
            out[o + 3] = 255
            o += 4
    return bytes(out)


def _cache_dir():
    from doxoade.tools.filesystem import _find_project_root
    return Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten' / 'softclub'


def _base_name(p, st):
    return f"img_{p.stem}_{st.st_mtime_ns}_{st.st_size}"


def get_processed():
    """Lazy singleton (tw, th, small_rgb, palette). Rodar só em worker."""
    global _PROC
    if _PROC:
        return _PROC
    with _PROC_LOCK:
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
            tw, th = 96, 72
            data = None
            tmp = cdir / (base + '_tmp.png')
            for tentativa in (1, 2):
                try:
                    with _PS_LOCK:
                        _thumb_via_powershell(str(p), str(tmp), tw, th)
                    data = _decode_png(tmp.read_bytes())
                    break
                except Exception as e:
                    _log(f'powershell tentativa {tentativa} falhou: {e}')
            if data is None and p.suffix.lower() == '.png':
                data = _decode_png(p.read_bytes())
                if data[0] != tw or data[1] != th:
                    small0 = _area_downscale(data[0], data[1], data[2], data[3], tw, th)
                    data = (tw, th, 3, small0)
            if data is None:
                _log('sem decoder p/ este formato (fallback procedural)')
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
    return _PROC[3] if _PROC else None


def _half_dims(W, H):
    return max(320, W // 2), max(240, H // 2)


def render_full(W, H, variant='day'):
    """NÃO-bloqueante: (bgra_half, bw, bh) pronto | None (worker agendado)."""
    bw, bh = _half_dims(W, H)
    key = (bw, bh, variant)
    hit = _FULL_CACHE.get(key)
    if hit:
        return hit
    try:
        p = Path(wanted_bg_path()).expanduser()
        base = _base_name(p, p.stat())
        full_f = _cache_dir() / (base + f'_{bw}x{bh}_{variant}.raw')
        if full_f.exists() and full_f.stat().st_size == bw * bh * 4:
            buf = full_f.read_bytes()
            _FULL_CACHE[key] = (buf, bw, bh)
            return _FULL_CACHE[key]
    except OSError:
        pass
    _kick(key, bw, bh, variant)
    return None


def _kick(key, bw, bh, variant):
    with _LOCK:
        if key in _PENDING:
            return
        _PENDING.add(key)

    def job():
        try:
            proc = get_processed()
            if not proc:
                return
            tw, th, small, _pal = proc
            p = Path(wanted_bg_path()).expanduser()
            base = _base_name(p, p.stat())
            full_f = _cache_dir() / (base + f'_{bw}x{bh}_{variant}.raw')
            _log(f'render_full {bw}x{bh} variant={variant} (half-res)')
            out = _bilinear_bgra(tw, th, small, bw, bh, _lut_for(variant))
            with _LOCK:
                while len(_FULL_CACHE) >= 4:
                    _FULL_CACHE.pop(next(iter(_FULL_CACHE)))
                _FULL_CACHE[key] = (out, bw, bh)
            try:
                full_f.write_bytes(out)
            except OSError:
                pass
            _log(f'async: render_full {bw}x{bh} {variant} = True')
        except Exception as e:
            _log(f'async erro: {e}')
        finally:
            with _LOCK:
                _PENDING.discard(key)
            if _REPAINT:
                try:
                    _REPAINT()
                except Exception:
                    pass

    threading.Thread(target=job, daemon=True).start()


def process_async(W, H, variant='day', repaint_fn=None):
    """Drop: agenda o processamento; UI nunca trava."""
    if repaint_fn:
        set_repaint_fn(repaint_fn)
    bw, bh = _half_dims(W, H)
    _kick((bw, bh, variant), bw, bh, variant)
    return True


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

BGI.write_text(V5, encoding='utf-8')
print('✔ bg_image.py v5 (não-bloqueante + half-res + clamp)')

app = APP.read_text(encoding='utf-8')
n0 = len(app)

old_paint = ("            bgra = bg_image.render_full(w, h, variant)\n"
             "            if bgra is None:\n"
             "                bgra = _load_or_render(state['theme'], w, h, state['seed'])\n"
             "            r.present(bgra, w, h)\n")
new_paint = ("            res = bg_image.render_full(w, h, variant)\n"
             "            if res is None:\n"
             "                bgra = _load_or_render(state['theme'], w, h, state['seed'])\n"
             "                r.present(bgra, w, h)\n"
             "            else:\n"
             "                bgra, bw, bh = res\n"
             "                r.present(bgra, bw, bh)\n")
if old_paint in app:
    app = app.replace(old_paint, new_paint, 1)
    print('✔ paint: fallback procedural imediato + present half-res')
else:
    print('⚠ paint: anchor não encontrado')

anchor_r = '_dbg(f"renderer created: {r}")\n'
if 'set_repaint_fn' not in app and anchor_r in app:
    app = app.replace(anchor_r, anchor_r + '    bg_image.set_repaint_fn(r.request_repaint)\n', 1)
    print('✔ repaint_fn registrado (foto chega sozinha após o worker)')

if len(app) != n0:
    APP.write_text(app, encoding='utf-8')

for f in (BGI, APP):
    ast.parse(f.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {f.name}')