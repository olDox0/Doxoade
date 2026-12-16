# fix_softclub_v14.py — uso: python fix_softclub_v14.py
import ast
from pathlib import Path

BGI = Path('doxoade/tools/benzaiten_gui/softclub/bg_image.py')

V14 = r'''# -*- coding: utf-8 -*-
# doxoade/tools/benzaiten_gui/softclub/bg_image.py
"""
SOFTCLUB BG_IMAGE v14 — FrameStore determinístico + logger assíncrono.

Ma'at v14:
- chunking/aquecimento é por ASSINATURA DA FONTE (sig), não por frame:
  uma fonte => aquece os N frames UMA vez => marca DONE => nunca re-kicka;
- cada frame vira entrada de cache (sig, variant, i) + hash de conteúdo p/ inspeção;
- logger ASSÍNCRONO: _log() só enfileira; thread daemon drena em lote (não bloqueia render);
- recolor no small + upscale em C (Pillow) + interleave numpy.
"""
import json
import os
import struct
import subprocess
import sys
import threading
import time
import zlib
import hashlib
import collections
from pathlib import Path

try:
    from PIL import Image
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False
try:
    import numpy as _np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

_FRAME_W, _FRAME_H = 480, 270
_MAX_FRAMES = 24

_PROC = None
_SRC_SIG = None
_FULL_CACHE = {}          # (sig, variant, i) -> bytes BGRA
_FRAME_HASH = {}          # (sig, variant, i) -> hash8
_DONE_VARIANTS = set()    # (sig, variant) já aquecido por completo
_PENDING = set()          # (sig, variant) em aquecimento
_FAILED = set()
_LOCK = threading.Lock()
_PROC_LOCK = threading.Lock()
_PS_LOCK = threading.Lock()
_REPAINT = None
_ANIM = None
_frame_idx = 0

# ── LOGGER ASSÍNCRONO (não bloqueia o render) ────────────────────
_LOG_Q = collections.deque()
_LOG_ON = os.environ.get('SOFTCLUB_DEBUG') == '1'
_LOG_STARTED = False

def _log_pump():
    while True:
        time.sleep(0.25)
        if _LOG_Q:
            lines = []
            while _LOG_Q:
                try:
                    lines.append(_LOG_Q.popleft())
                except IndexError:
                    break
            if lines:
                sys.stderr.write("\n".join(lines) + "\n")
                sys.stderr.flush()

def _log(msg):
    global _LOG_STARTED
    if not _LOG_ON:
        return
    _LOG_Q.append(f"[BG_IMAGE] {msg}")
    if not _LOG_STARTED:
        _LOG_STARTED = True
        threading.Thread(target=_log_pump, daemon=True).start()


def wanted_bg_path():
    if _OVERRIDE:
        return _OVERRIDE
    v = (os.environ.get('SOFTCLUB_BG', '') or '').strip()
    return v.strip('"').strip("'").strip() or None

_OVERRIDE = None


def custom_active():
    return wanted_bg_path() is not None


def set_repaint_fn(fn):
    global _REPAINT
    _REPAINT = fn


def set_bg_path(path):
    global _OVERRIDE, _PROC, _SRC_SIG, _frame_idx
    p = Path(str(path)).expanduser()
    if p.suffix.lower() not in _OK_EXT or not p.exists():
        return False
    _OVERRIDE = str(p)
    _PROC = None
    _SRC_SIG = None
    _frame_idx = 0
    _FULL_CACHE.clear()
    _FRAME_HASH.clear()
    _DONE_VARIANTS.clear()
    _FAILED.clear()
    with _LOCK:
        _PENDING.clear()
    _log(f'bg override: {p.name}')
    return True

_OK_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'}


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


def _ramp_for(variant):
    if variant == 'night':
        lo, hi = (16, 18, 26), (96, 104, 124)
        sat = 0.60
    else:
        lo, hi = (88, 108, 142), (206, 220, 238)
        sat = 0.50
    lut = bytearray(256 * 3)
    for L in range(256):
        t = L / 255.0
        s = t * t * (3.0 - 2.0 * t)
        t = 0.5 * t + 0.5 * s
        for i in range(3):
            lut[L * 3 + i] = int(lo[i] + (hi[i] - lo[i]) * t)
    return bytes(lut), sat


def _recolor_rgb(rgb, tw, th, variant):
    lut3, sat = _ramp_for(variant)
    out = bytearray(len(rgb))
    for i in range(0, len(rgb), 3):
        cr, cg, cb = rgb[i], rgb[i + 1], rgb[i + 2]
        L = (cr * 299 + cg * 587 + cb * 114) // 1000
        j = L * 3
        br, bg_, bb = lut3[j], lut3[j + 1], lut3[j + 2]
        v = br + sat * (cr - L)
        out[i] = 0 if v < 0 else (255 if v > 255 else int(v))
        v = bg_ + sat * (cg - L)
        out[i + 1] = 0 if v < 0 else (255 if v > 255 else int(v))
        v = bb + sat * (cb - L)
        out[i + 2] = 0 if v < 0 else (255 if v > 255 else int(v))
    return bytes(out)


def _small_to_bgra(rgb_small, tw, th, W, H):
    if HAS_PILLOW:
        im = Image.frombytes('RGB', (tw, th), rgb_small)
        im = im.resize((W, H), Image.Resampling.BILINEAR)
        rgb = im.tobytes()
    else:
        rgb = _nearest_rgb(rgb_small, tw, th, W, H)
    if HAS_NUMPY:
        a = _np.frombuffer(rgb, dtype=_np.uint8).reshape(H, W, 3)
        b = _np.empty((H, W, 4), dtype=_np.uint8)
        b[..., 0] = a[..., 2]; b[..., 1] = a[..., 1]; b[..., 2] = a[..., 0]
        b[..., 3] = 255
        return b.tobytes()
    out = bytearray(W * H * 4)
    o = 0
    for i in range(0, len(rgb), 3):
        out[o] = rgb[i + 2]; out[o + 1] = rgb[i + 1]; out[o + 2] = rgb[i]
        out[o + 3] = 255
        o += 4
    return bytes(out)


def _nearest_rgb(rgb_small, tw, th, W, H):
    out = bytearray(W * H * 3)
    for y in range(H):
        sy = min(th - 1, y * th // H)
        srow = sy * tw * 3
        orow = y * W * 3
        for x in range(W):
            sx = min(tw - 1, x * tw // W)
            si = srow + sx * 3
            out[orow + x * 3] = rgb_small[si]
            out[orow + x * 3 + 1] = rgb_small[si + 1]
            out[orow + x * 3 + 2] = rgb_small[si + 2]
    return bytes(out)


def _cache_dir():
    from doxoade.tools.filesystem import _find_project_root
    return Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten' / 'softclub'


def _base_name(p, st):
    return f"img_{p.stem}_{st.st_mtime_ns}_{st.st_size}"


def get_processed():
    """Lazy singleton (tw, th, [smalls], palette, delays) + _SRC_SIG."""
    global _PROC, _SRC_SIG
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
            _SRC_SIG = hashlib.md5(f"{p}:{st.st_mtime_ns}:{st.st_size}".encode()).hexdigest()[:12]
            base = _base_name(p, st)
            cdir = _cache_dir()
            cdir.mkdir(parents=True, exist_ok=True)
            meta_f = cdir / (base + '_meta13.json')
            smalls, delays = [], []
            if meta_f.exists():
                meta = json.loads(meta_f.read_text(encoding='utf-8'))
                ok = True
                for i in range(meta.get('frames', 1)):
                    sf = cdir / (base + f'_s13_{i}.raw')
                    if sf.exists() and sf.stat().st_size == meta['tw'] * meta['th'] * 3:
                        smalls.append(sf.read_bytes())
                        delays.append(meta.get('delays', [100])[i] if i < len(meta.get('delays', [])) else 100)
                    else:
                        ok = False
                        break
                if not ok:
                    smalls, delays = [], []
            if smalls:
                _log(f'lazy: cache hit ({len(smalls)} frame(s))')
                _PROC = (meta['tw'], meta['th'], smalls, meta.get('palette'), delays)
                return _PROC
            tw, th = 96, 72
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
                    _log('sem decoder; fallback procedural (memorizado)')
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
                (cdir / (base + f'_s13_{i}.raw')).write_bytes(b)
            meta_f.write_text(json.dumps(
                {'tw': tw, 'th': th, 'frames': len(blurred),
                 'delays': delays, 'palette': palette},
                ensure_ascii=False), encoding='utf-8')
            _log(f'lazy: processado 1x ({base}) frames={len(blurred)}')
            _PROC = (tw, th, blurred, palette, delays)
            return _PROC
        except Exception as e:
            _FAILED.add(str(p))
            _log(f'erro: {e} (memorizado)')
            return None


def get_image_palette():
    return _PROC[3] if _PROC else None


def _pp_sequence(n):
    if n <= 2:
        return list(range(n))
    return list(range(n)) + list(range(n - 2, 0, -1))


def _ensure_animator():
    global _ANIM
    with _LOCK:
        if _ANIM and _ANIM.is_alive():
            return
        proc = _PROC
        if not proc or len(proc[2]) < 2:
            return
        seq = _pp_sequence(len(proc[2]))

        def loop():
            global _frame_idx
            while _PROC is proc and len(proc[2]) > 1:
                d = max(0.04, proc[4][_frame_idx % len(proc[2])] / 1000.0)
                time.sleep(d)
                if _PROC is not proc:
                    break
                _frame_idx = (_frame_idx + 1) % len(seq)
                if _REPAINT:
                    try:
                        _REPAINT()
                    except Exception:
                        pass
        _ANIM = threading.Thread(target=loop, daemon=True)
        _ANIM.start()
        _log(f'animator on ({len(proc[2])} frames, ping-pong {len(seq)} passos)')


def _warm_variant(sig, variant):
    """Aquece OS N FRAMES da fonte UMA vez; hash por frame; marca DONE."""
    proc = get_processed()
    if not proc:
        return 0
    tw, th, smalls, _pal, _del = proc
    n = len(smalls)
    for i in range(n):
        key = (sig, variant, i)
        if key not in _FULL_CACHE:
            rec = _recolor_rgb(smalls[i], tw, th, variant)
            _FULL_CACHE[key] = _small_to_bgra(rec, tw, th, _FRAME_W, _FRAME_H)
            _FRAME_HASH[key] = hashlib.md5(rec).hexdigest()[:8]
    _log(f'warm {variant} sig={sig} frames={n} ' +
         ' '.join(f"f{i}:{_FRAME_HASH[(sig, variant, i)]}" for i in range(n)))
    return n


def render_full(W, H, variant='day'):
    """Cache-first por (sig,variant,frame). Só aquece se a variante não está DONE."""
    proc = get_processed()
    if not proc:
        return None
    sig = _SRC_SIG
    n = len(proc[2])
    seq = _pp_sequence(n)
    fi = seq[_frame_idx % len(seq)]
    hit = _FULL_CACHE.get((sig, variant, fi))
    if hit:
        return (hit, _FRAME_W, _FRAME_H)
    vkey = (sig, variant)
    if vkey not in _DONE_VARIANTS and vkey not in _PENDING:
        with _LOCK:
            if vkey not in _PENDING:
                _PENDING.add(vkey)

        def job():
            try:
                _warm_variant(sig, variant)
                with _LOCK:
                    _DONE_VARIANTS.add(vkey)
            except Exception as e:
                _log(f'async erro: {e}')
            finally:
                with _LOCK:
                    _PENDING.discard(vkey)
                _ensure_animator()
                if _REPAINT:
                    try:
                        _REPAINT()
                    except Exception:
                        pass
        threading.Thread(target=job, daemon=True).start()
    return None


def process_async(W, H, variant='day', repaint_fn=None):
    if repaint_fn:
        set_repaint_fn(repaint_fn)
    render_full(W, H, variant)
    return True


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('uso: python -m doxoade.tools.benzaiten_gui.softclub.bg_image <imagem>')
        raise SystemExit(1)
    os.environ['SOFTCLUB_BG'] = sys.argv[1]
    _LOG_ON = True
    proc = get_processed()
    if not proc:
        print('falha ao processar imagem')
        raise SystemExit(2)
    print(json.dumps({'frames': len(proc[2]), 'delays': proc[4],
                      'palette': proc[3]}, indent=2))
'''

BGI.write_text(V14, encoding='utf-8')
ast.parse(V14)
print('✔ bg_image v14: FrameStore por assinatura + hash/frame + logger assíncrono')