# fix_softclub_v8.py — uso: python fix_softclub_v8.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
BGI, APP = SC / 'bg_image.py', SC / 'notes_app.py'

V8 = r'''# -*- coding: utf-8 -*-
# doxoade/tools/benzaiten_gui/softclub/bg_image.py
"""
SOFTCLUB BG_IMAGE v8 — legibilidade primeiro + GIF animado sem freeze.

- fundo vira ECO PASTEL da foto: dessaturação (mata cast amarelado) +
  banda de luminância cheia (day claro / night escuro) => contraste garantido;
- UI nunca decodifica nem faz loop por pixel: worker pré-aquece frames;
  paint = cache hit + present (memcpy) + GDI;
- glass/transparência adiados (voltarão pré-computados no worker).
"""
import json
import os
import struct
import subprocess
import sys
import threading
import time
import zlib
from pathlib import Path

try:
    from PIL import Image
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

_PROC = None
_FULL_CACHE = {}
_OVERRIDE = None
_PENDING = set()
_FAILED = set()
_FAILED_RENDER = set()
_LOCK = threading.Lock()
_PROC_LOCK = threading.Lock()
_PS_LOCK = threading.Lock()
_REPAINT = None
_ANIM = None
_frame_idx = 0
_OK_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'}
_MAX_FRAMES = 10
_DESAT_FOR = {'day': 0.55, 'night': 0.45}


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
    global _OVERRIDE, _PROC, _frame_idx
    p = Path(str(path)).expanduser()
    if p.suffix.lower() not in _OK_EXT or not p.exists():
        return False
    _OVERRIDE = str(p)
    _PROC = None
    _frame_idx = 0
    _FULL_CACHE.clear()
    _FAILED.clear()
    _FAILED_RENDER.clear()
    with _LOCK:
        _PENDING.clear()
    _log(f'bg override: {p.name}')
    return True


# ── decoders ─────────────────────────────────────────────────────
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


def _thumb_via_pillow_frames(p, tw, th):
    im = Image.open(p)
    n = getattr(im, 'n_frames', 1)
    if n > 1:
        want = min(n, _MAX_FRAMES)
        idxs = sorted(set(int(i * n / want) for i in range(want)))
    else:
        idxs = [0]
    smalls, delays = [], []
    for i in idxs:
        try:
            im.seek(i)
        except EOFError:
            break
        fr = im.convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        smalls.append(bytes(fr.tobytes()))
        d = im.info.get('duration') or 100
        delays.append(max(40, min(500, int(d))))
    return smalls, delays


def _thumb_via_powershell(src, out_png, tw, th):
    ps = ("Add-Type -AssemblyName System.Drawing;"
          f"$s = [System.Drawing.Image]::FromFile('{src}');"
          f"$b = New-Object System.Drawing.Bitmap($s, {tw}, {th});"
          f"$b.Save('{out_png}', [System.Drawing.Imaging.ImageFormat]::Png);"
          "$b.Dispose(); $s.Dispose()")
    subprocess.run(['powershell', '-NoProfile', '-command', ps],
                   capture_output=True, timeout=30, check=True)


def _thumb_via_wic(src, out_png, tw, th):
    ps = ("Add-Type -AssemblyName PresentationCore;"
          "$u = [System.Uri]::new('" + src + "');"
          "$d = [System.Windows.Media.Imaging.BitmapDecoder]::Create($u,"
          "[System.Windows.Media.Imaging.BitmapCreateOptions]::None,"
          "[System.Windows.Media.Imaging.BitmapCacheOption]::OnLoad);"
          "$f = $d.Frames[0];"
          "$sx = %d / $f.PixelWidth; $sy = %d / $f.PixelHeight;"
          "$t = New-Object System.Windows.Media.Imaging.TransformedBitmap($f,"
          "(New-Object System.Windows.Media.ScaleTransform($sx, $sy)));"
          "$e = New-Object System.Windows.Media.Imaging.PngBitmapEncoder;"
          "$e.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($t));"
          "$o = [System.IO.File]::Create('" + out_png + "'); $e.Save($o); $o.Close()") % (tw, th)
    subprocess.run(['powershell', '-NoProfile', '-command', ps],
                   capture_output=True, timeout=30, check=True)


# ── núcleo pixel ─────────────────────────────────────────────────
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
    ba = bytearray(buf)
    for y in range(1, th - 1):
        for x in range(1, tw - 1):
            o = (y * tw + x) * 3
            for k in range(3):
                s = 0
                for dy in (-1, 0, 1):
                    rb = (y + dy) * tw * 3
                    for dx in (-1, 0, 1):
                        s += src[rb + (x + dx) * 3 + k]
                ba[o + k] = s // 9
    return bytes(ba)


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
    """Banda de luminância cheia (smoothstep): day = wash claro p/ tinta
    escura | night = escuro p/ tinta clara. O desat (no bilinear) mata o cast."""
    lo, hi = (16, 108) if variant == 'night' else (148, 246)
    lut = bytearray(256)
    for c in range(256):
        t = c / 255.0
        s = t * t * (3.0 - 2.0 * t)
        lut[c] = int(lo + (hi - lo) * s)
    return bytes(lut)


def _bilinear_bgra(tw, th, small, W, H, lut, desat=0.0):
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
            cr = cg = cb = 0
            for k in range(3):
                a = small[i00 + k]; b = small[i00 + 3 + k]
                c = small[i01 + k]; d = small[i01 + 3 + k]
                top = a + (b - a) * fx
                bot = c + (d - c) * fx
                v = int(top + (bot - top) * fy)
                if k == 0:
                    cr = v
                elif k == 1:
                    cg = v
                else:
                    cb = v
            if desat > 0.0:
                lum = (cr * 299 + cg * 587 + cb * 114) // 1000
                cr = int(cr + (lum - cr) * desat)
                cg = int(cg + (lum - cg) * desat)
                cb = int(cb + (lum - cb) * desat)
            out[o] = lut[cb if 0 <= cb <= 255 else (0 if cb < 0 else 255)]
            out[o + 1] = lut[cg if 0 <= cg <= 255 else (0 if cg < 0 else 255)]
            out[o + 2] = lut[cr if 0 <= cr <= 255 else (0 if cr < 0 else 255)]
            out[o + 3] = 255
            o += 4
    return bytes(out)


def _cache_dir():
    from doxoade.tools.filesystem import _find_project_root
    return Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten' / 'softclub'


def _base_name(p, st):
    return f"img_{p.stem}_{st.st_mtime_ns}_{st.st_size}"


# ── processamento (só worker) ────────────────────────────────────
def get_processed():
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
        if not p.exists() or str(p) in _FAILED:
            return None
        try:
            st = p.stat()
            base = _base_name(p, st)
            cdir = _cache_dir()
            cdir.mkdir(parents=True, exist_ok=True)
            meta_f = cdir / (base + '_meta8.json')
            if meta_f.exists():
                meta = json.loads(meta_f.read_text(encoding='utf-8'))
                smalls, ok = [], True
                for i in range(meta.get('frames', 1)):
                    sf = cdir / (base + f'_s8_{i}.raw')
                    if sf.exists() and sf.stat().st_size == meta['tw'] * meta['th'] * 3:
                        smalls.append(sf.read_bytes())
                    else:
                        ok = False
                        break
                if ok and smalls:
                    _log(f'lazy: cache hit ({meta.get("frames", 1)} frame(s))')
                    _PROC = (meta['tw'], meta['th'], smalls,
                             meta.get('palette'), meta.get('delays', [100]))
                    return _PROC
            tw, th = 96, 72
            smalls, delays = [], []
            if HAS_PILLOW:
                try:
                    smalls, delays = _thumb_via_pillow_frames(p, tw, th)
                    _log(f'decoder pillow ok: {p.name} ({len(smalls)} frame(s))')
                except Exception as e:
                    _log(f'decoder pillow falhou: {e}')
            if not smalls:
                data = None
                tmp = cdir / (base + '_tmp.png')
                for nome, dec in (('wic', _thumb_via_wic), ('gdi', _thumb_via_powershell)):
                    try:
                        with _PS_LOCK:
                            dec(str(p), str(tmp), tw, th)
                        data = _decode_png(tmp.read_bytes())
                        _log(f'decoder {nome} ok: {p.name}')
                        break
                    except Exception as e:
                        _log(f'decoder {nome} falhou: {e}')
                if data is None and p.suffix.lower() == '.png':
                    data = _decode_png(p.read_bytes())
                if data is None:
                    _FAILED.add(str(p))
                    _log('sem decoder p/ este formato; fallback procedural (memorizado)')
                    return None
                w, h, ch, px = data
                one = px if (ch == 3 and w == tw and h == th) else \
                    _area_downscale(w, h, ch, px, tw, th)
                smalls, delays = [bytes(one)], [100]
            blurred = []
            for s in smalls:
                b = _box_blur3(tw, th, s)
                b = _box_blur3(tw, th, b)
                blurred.append(b)
            palette = _extract_palette(blurred[0])
            for i, b in enumerate(blurred):
                (cdir / (base + f'_s8_{i}.raw')).write_bytes(b)
            meta_f.write_text(json.dumps(
                {'tw': tw, 'th': th, 'frames': len(blurred),
                 'delays': delays, 'palette': palette},
                ensure_ascii=False), encoding='utf-8')
            _log(f'lazy: processado 1x ({base}) frames={len(blurred)}')
            _PROC = (tw, th, blurred, palette, delays)
            return _PROC
        except Exception as e:
            _FAILED.add(str(p))
            _log(f'erro: {e} (memorizado — fallback procedural)')
            return None


def get_image_palette():
    return _PROC[3] if _PROC else None


def _half_dims(W, H):
    return max(320, W // 2), max(240, H // 2)


def _frame_count():
    return len(_PROC[2]) if _PROC else 1


def _ensure_animator():
    global _ANIM
    with _LOCK:
        if _ANIM and _ANIM.is_alive():
            return
        proc = _PROC
        if not proc or len(proc[2]) < 2:
            return
        def loop():
            global _frame_idx
            while _PROC is proc and len(proc[2]) > 1:
                d = proc[4][_frame_idx % len(proc[2])] / 1000.0
                time.sleep(d)
                if _PROC is not proc:
                    break
                _frame_idx = (_frame_idx + 1) % len(proc[2])
                if _REPAINT:
                    try:
                        _REPAINT()
                    except Exception:
                        pass
        _ANIM = threading.Thread(target=loop, daemon=True)
        _ANIM.start()
        _log(f'animator on ({len(proc[2])} frames)')


def render_full(W, H, variant='day'):
    """Não-bloqueante: (bgra_half, bw, bh) do frame atual | None."""
    proc = get_processed()
    if not proc:
        return None
    n = len(proc[2])
    fi = _frame_idx % n
    bw, bh = _half_dims(W, H)
    key = (bw, bh, variant, fi)
    hit = _FULL_CACHE.get(key)
    if hit:
        return (hit, bw, bh)
    rkey = (key, str(wanted_bg_path()))
    if rkey in _FAILED_RENDER:
        return None
    _kick(key, bw, bh, variant, fi)
    return None


def _kick(key, bw, bh, variant, fi):
    with _LOCK:
        if key in _PENDING:
            return
        _PENDING.add(key)

    def job():
        try:
            proc = get_processed()
            if not proc:
                return
            tw, th, smalls, _pal, _del = proc
            lut = _lut_for(variant)
            desat = _DESAT_FOR.get(variant, 0.0)
            for i in range(len(smalls)):
                k2 = (bw, bh, variant, i)
                if k2 not in _FULL_CACHE:
                    _FULL_CACHE[k2] = _bilinear_bgra(
                        tw, th, smalls[i], bw, bh, lut, desat)
            while len(_FULL_CACHE) > 24:
                _FULL_CACHE.pop(next(iter(_FULL_CACHE)))
            _log(f'async: render_full {bw}x{bh} {variant} frames={len(smalls)} ok')
        except Exception as e:
            _FAILED_RENDER.add(((bw, bh, variant, fi), str(wanted_bg_path())))
            _log(f'async erro: {e} (memorizado)')
        finally:
            with _LOCK:
                _PENDING.discard(key)
            _ensure_animator()
            if _REPAINT:
                try:
                    _REPAINT()
                except Exception:
                    pass

    threading.Thread(target=job, daemon=True).start()


def process_async(W, H, variant='day', repaint_fn=None):
    if repaint_fn:
        set_repaint_fn(repaint_fn)
    bw, bh = _half_dims(W, H)
    _kick((bw, bh, variant, 0), bw, bh, variant, 0)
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
    print(json.dumps({'frames': len(proc[2]), 'delays': proc[4],
                      'palette': proc[3]}, indent=2))
'''

BGI.write_text(V8, encoding='utf-8')
print('✔ bg_image.py v8 (eco pastel + dessat + sem glass no paint)')

# ── notes_app: paint usa render_full (nunca loop por pixel na UI) ──
app = APP.read_text(encoding='utf-8')
old = 'res = bg_image.render_glass(w, h, variant, _glass_rects(w, h), th.panel)'
new = 'res = bg_image.render_full(w, h, variant)'
if old in app:
    app = app.replace(old, new, 1)
    APP.write_text(app, encoding='utf-8')
    print('✔ notes_app: paint → render_full (UI leve)')
else:
    app2, n = re.subn(r'res = bg_image\.render_glass\(.*\)', new, app, count=1)
    if n:
        APP.write_text(app2, encoding='utf-8')
        print('✔ notes_app: paint → render_full (via regex)')
    else:
        print('⚠ notes_app: render_glass não encontrado no paint')

for f in (BGI, APP):
    ast.parse(f.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {f.name}')