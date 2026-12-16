# fix_softclub_v15.py — uso: python fix_softclub_v15.py
import ast
from pathlib import Path

BGI = Path('doxoade/tools/benzaiten_gui/softclub/bg_image.py')
src = BGI.read_text(encoding='utf-8')

# ── 1. logger de progresso SEMPRE ativo (não depende de SOFTCLUB_DEBUG) ──
old_log = """def _log(msg):
    if os.environ.get('SOFTCLUB_DEBUG') == '1':
        sys.stderr.write(f"[BG_IMAGE] {msg}\\n")
        sys.stderr.flush()"""
new_log = """def _log(msg):
    if os.environ.get('SOFTCLUB_DEBUG') == '1':
        _LOG_Q.append(f"[BG_IMAGE] {msg}")
        _ensure_pump()

def _logp(msg):
    \"\"\"Progresso de degraus: sempre visível, assíncrono (não bloqueia).\"\"\"
    _LOG_Q.append(f"[BG_IMAGE] {msg}")
    _ensure_pump()"""
if old_log in src:
    src = src.replace(old_log, new_log, 1)

# garante _ensure_pump existe (v14 tinha pump inline); normaliza
if 'def _ensure_pump' not in src:
    src = src.replace("""_LOG_STARTED = False""", """_LOG_STARTED = False

def _ensure_pump():
    global _LOG_STARTED
    if not _LOG_STARTED:
        _LOG_STARTED = True
        threading.Thread(target=_log_pump, daemon=True).start()""", 1)

# ── 2. qualidades + cache por qualidade ──
if 'QUAL =' not in src:
    src = src.replace("""_FRAME_W, _FRAME_H = 480, 270""",
"""_FRAME_W, _FRAME_H = 480, 270
QUAL = {'low': (240, 135), 'full': (480, 270)}""", 1)

# ── 3. substitui _warm_variant/_kick por staircase ──
start = src.find('def _warm_variant')
end = src.find('def process_async')
if start != -1 and end != -1:
    src = src[:start] + '''def _render_one(proc, sig, variant, i, qual):
    """Renderiza 1 frame na qualidade pedida; cacheia; cede GIL."""
    tw, th, smalls, _pal, _del = proc
    key = (sig, variant, qual, i)
    if key in _FULL_CACHE:
        return _FULL_CACHE[key]
    rec = _RECOLOR_CACHE.get((sig, variant, i))
    if rec is None:
        rec = _recolor_rgb(smalls[i], tw, th, variant)
        _RECOLOR_CACHE[(sig, variant, i)] = rec
    W, H = QUAL[qual]
    b = _small_to_bgra(rec, tw, th, W, H)
    with _LOCK:
        _FULL_CACHE[key] = b
        while len(_FULL_CACHE) > 64:
            _FULL_CACHE.pop(next(iter(_FULL_CACHE)))
    return b


def _best_frame(sig, variant, i):
    """Melhor buffer disponível p/ o frame i (full > low > frame0)."""
    for qual in ('full', 'low'):
        hit = _FULL_CACHE.get((sig, variant, qual, i))
        if hit:
            return hit, QUAL[qual]
    for qual in ('full', 'low'):
        hit = _FULL_CACHE.get((sig, variant, qual, 0))
        if hit:
            return hit, QUAL[qual]
    return None


_STAIR = set()

def _ensure_staircase(sig, variant):
    with _LOCK:
        if (sig, variant) in _STAIR or (sig, variant) in _DONE_VARIANTS:
            return
        _STAIR.add((sig, variant))

    def job():
        try:
            proc = get_processed()
            if not proc:
                return
            n = len(proc[2])
            order = list(range(n))
            q = max(1, n // 4); h = max(1, n // 2)
            stages = [
                ('low', [0]), ('low', order[:q]), ('low', order[:h]), ('low', order),
                ('full', [0]), ('full', order[:q]), ('full', order),
            ]
            for qual, idxs in stages:
                _logp(f'degrau {qual}: {len(idxs)}/{n} frames')
                for i in idxs:
                    _render_one(proc, sig, variant, i, qual)
                    time.sleep(0.0)          # yield GIL p/ UI respirar
                if qual == 'full':
                    time.sleep(0.002)
                if _REPAINT:
                    try:
                        _REPAINT()
                    except Exception:
                        pass
            with _LOCK:
                _DONE_VARIANTS.add((sig, variant))
            hashes = ' '.join(
                f"f{i}:{hashlib.md5(_FULL_CACHE[(sig, variant, 'full', i)]).hexdigest()[:8]}"
                for i in order)
            _logp(f'staircase done sig={sig} {hashes}')
        except Exception as e:
            _log(f'staircase erro: {e}')
        finally:
            with _LOCK:
                _STAIR.discard((sig, variant))

    threading.Thread(target=job, daemon=True).start()


''' + src[end:]

# ── 4. render_full usa _best_frame + kick staircase ──
old_rf = src[src.find('def render_full'):src.find('def process_async')]
new_rf = '''def render_full(W, H, variant='day'):
    """Não-bloqueante: melhor frame disponível | None (agenda staircase)."""
    proc = get_processed()
    if not proc:
        return None
    sig = _SRC_SIG
    n = len(proc[2])
    seq = _pp_sequence(n)
    fi = seq[_frame_idx % len(seq)]
    res = _best_frame(sig, variant, fi)
    if res:
        b, (bw, bh) = res
        return (b, bw, bh)
    _ensure_staircase(sig, variant)
    return None


'''
src = src.replace(old_rf, new_rf, 1)

BGI.write_text(src, encoding='utf-8')
ast.parse(src)
print('✔ bg_image v15: staircase progressivo (1→¼→½→todos, low→full) + yield GIL + logs de degrau')