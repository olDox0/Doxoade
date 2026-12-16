# fix_softclub_v12.py — uso: python fix_softclub_v12.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
BGI, PAL = SC / 'bg_image.py', SC / 'palette.py'
rep = []

bgi = BGI.read_text(encoding='utf-8')

# ── 1. day: mais profundidade/contraste (menos "lavado") ──
old = "        lo, hi = (122, 142, 172), (226, 234, 245)\n        sat = 0.50"
new = "        lo, hi = (88, 108, 142), (206, 220, 238)\n        sat = 0.50"
if old in bgi:
    bgi = bgi.replace(old, new, 1); rep.append('✔ day: rampa c/ + contraste')
else:
    rep.append('⚠ day rampa não casou')

# ── 2. Estágio 2 cacheado em disco + strap (frame pedido primeiro) ──
OLD_BLK = '''def render_full(W, H, variant='day'):
    proc = get_processed()
    if not proc:
        return None
    n = len(proc[2])
    seq = _pp_sequence(n)
    fi = seq[_frame_idx % len(seq)]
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
            lut3, sat = _ramp_for(variant)
            for i in range(len(smalls)):
                k2 = (bw, bh, variant, i)
                if k2 not in _FULL_CACHE:
                    _FULL_CACHE[k2] = _bilinear_bgra(
                        tw, th, smalls[i], bw, bh, lut3, sat)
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
'''
NEW_BLK = '''def _full_disk(base, bw, bh, variant, i):
    return _cache_dir() / f'{base}_f12_{bw}x{bh}_{variant}_{i}.raw'


def _frame_bytes(proc, i, bw, bh, variant):
    """RAM -> disco -> render (estágio 2). Grava disco p/ próximos runs."""
    key = (bw, bh, variant, i)
    hit = _FULL_CACHE.get(key)
    if hit:
        return hit
    tw, th, smalls, _pal, _del = proc
    p = Path(wanted_bg_path()).expanduser()
    base = _base_name(p, p.stat())
    df = _full_disk(base, bw, bh, variant, i)
    need = bw * bh * 4
    if df.exists() and df.stat().st_size == need:
        b = df.read_bytes()
        with _LOCK:
            _FULL_CACHE[key] = b
        return b
    lut3, sat = _ramp_for(variant)
    b = _bilinear_bgra(tw, th, smalls[i], bw, bh, lut3, sat)
    try:
        df.write_bytes(b)
    except OSError:
        pass
    with _LOCK:
        _FULL_CACHE[key] = b
        while len(_FULL_CACHE) > 24:
            _FULL_CACHE.pop(next(iter(_FULL_CACHE)))
    return b


def render_full(W, H, variant='day'):
    proc = get_processed()
    if not proc:
        return None
    n = len(proc[2])
    seq = _pp_sequence(n)
    fi = seq[_frame_idx % len(seq)]
    bw, bh = _half_dims(W, H)
    rkey = ((bw, bh, variant, fi), str(wanted_bg_path()))
    if rkey in _FAILED_RENDER:
        return None
    _kick((bw, bh, variant, fi), bw, bh, variant, fi)
    hit = _FULL_CACHE.get((bw, bh, variant, fi))
    if hit:
        return (hit, bw, bh)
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
            n = len(proc[2])
            # 1) frame pedido primeiro (latência mínima)
            _frame_bytes(proc, fi, bw, bh, variant)
            # 2) strap: restante em background, sem travar a UI
            for i in range(n):
                if i == fi:
                    continue
                if (bw, bh, variant, i) not in _FULL_CACHE:
                    _frame_bytes(proc, i, bw, bh, variant)
            _log(f'async: render_full {bw}x{bh} {variant} frames={n} ok')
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
'''
if OLD_BLK in bgi:
    bgi = bgi.replace(OLD_BLK, NEW_BLK, 1); rep.append('✔ estágio 2 c/ disco + strap')
else:
    rep.append('⚠ bloco render_full/_kick não casou')

BGI.write_text(bgi, encoding='utf-8')

# ── 3. tinta do day mais escura ──
pal = PAL.read_text(encoding='utf-8')
old = "    ink       = (30, 42, 58)                   # neutro frio escuro (corpo)\n    ink_muted = (70, 86, 104)"
new = "    ink       = (16, 24, 38)                   # neutro frio bem escuro (corpo)\n    ink_muted = (44, 58, 78)"
if old in pal:
    pal = pal.replace(old, new, 1); rep.append('✔ day: tinta + escura')
else:
    rep.append('⚠ day tinta não casou')
PAL.write_text(pal, encoding='utf-8')

for f in (BGI, PAL):
    ast.parse(f.read_text(encoding='utf-8'))
    rep.append(f'✔ sintaxe OK: {f.name}')
print('\n'.join(rep))