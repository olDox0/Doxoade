# fix_softclub_fase1c.py — uso: python fix_softclub_fase1c.py
import ast
from pathlib import Path

P = Path('doxoade/tools/benzaiten_gui/softclub/notes_app.py')
lines = P.read_text(encoding='utf-8').splitlines()
rep = []

def find(pred, start=0):
    for i in range(start, len(lines)):
        if pred(lines[i].strip()):
            return i
    return -1

# ── 1) reconstrói a região quebrada do drop ─────────────────────────
i1 = find(lambda s: s == "if hasattr(r, 'on_drop'):")
i2 = find(lambda s: s == 'r.on_key(on_key)')
if i1 != -1 and i2 != -1 and i2 > i1 and '_drop_wrapper' not in '\n'.join(lines):
    block = [
        "    if hasattr(r, 'on_drop'):",
        "        _orig_drop = handle_drop",
        "",
        "        def _drop_wrapper(path):",
        "            _orig_drop(path)",
        "            _pf['bg_path'] = bg_image.wanted_bg_path()",
        "            _save_prefs_now()",
        "",
        "        r.on_drop(_drop_wrapper)",
    ]
    lines[i1:i2] = block
    rep.append('drop wrapper reconstruído')

# ── 2) limpa o _load_or_render (try_image_background não existe) ────
kill = {
    'from .bg_image import try_image_background',
    '_img = try_image_background(w, h)',
    'if _img is not None and len(_img) == need:',
    'return _img',
}
before = len(lines)
lines = [l for l in lines if l.strip() not in kill]
if len(lines) != before:
    rep.append(f'_load_or_render limpo ({before - len(lines)} linhas)')

# ── 3) rename cache_path -> _cache_path (se necessário) ─────────────
src = '\n'.join(lines)
if 'def cache_path(' in src and '_cache_path(' in src:
    src = src.replace('def cache_path(', 'def _cache_path(', 1)
    rep.append('cache_path renomeado')
lines = src.splitlines()

# ── 4) helpers FASE 1/3 antes do _raw_on_key ─────────────────────────
HELPERS = '''    def _save_prefs_now():
        try:
            _sc_prefs.save_prefs(root, {
                'theme': state['theme'], 'seed': state['seed'],
                'bg_path': _pf.get('bg_path'),
            })
        except Exception as e:
            _dbg(f'prefs save falhou: {e}')

    def _note_path():
        if not state.get('notes'):
            return None
        try:
            from doxoade.commands.note_systems.note_cmd import _note_dir, _slug
            name = state['notes'][state['sel']]['name']
            return _note_dir(Path(root)) / ('%s.md' % _slug(name))
        except Exception:
            return None

    def _sync_external():
        p = _note_path()
        if p is None:
            state['external'] = False
            return
        try:
            m = p.stat().st_mtime
        except OSError:
            state['external'] = False
            return
        if not state.get('dirty'):
            state['external'] = False
            state['note_mtime'] = m
        else:
            base = state.get('note_mtime')
            state['external'] = bool(base is not None and m != base)

    def _invalidate_detail():
        if state.get('notes'):
            _DETAIL_CACHE.pop((str(root), state['notes'][state['sel']]['name']), None)

    def _close_confirm(apply):
        act = state.get('confirm_action')
        state['confirm_action'] = None
        if act == 'exit_edit':
            state['mode'] = 'nav'
            state['edit_selection_start'] = None
            if not apply and state.get('notes'):
                _invalidate_detail()
                det = _note_detail(str(root), state['notes'][state['sel']]['name'])
                state['edit_lines'] = det.get('lines') or ['']
        else:
            state['mode'] = 'edit'
        _sync_external()

    def _confirm_key(vk, text):
        if text in ('y', 'Y'):
            save_note(root, state)
            _close_confirm(apply=True)
        elif text in ('n', 'N'):
            state['dirty'] = False
            _close_confirm(apply=False)
        elif vk == 0x1B:
            state['confirm_action'] = None
            state['mode'] = 'edit'

    _last_pref = {'theme': state['theme'], 'seed': state['seed']}

    def _post_key():
        if (state['theme'] != _last_pref['theme']
                or state['seed'] != _last_pref['seed']):
            _last_pref['theme'], _last_pref['seed'] = state['theme'], state['seed']
            _save_prefs_now()
        _sync_external()

'''
i = find(lambda s: s.startswith('_raw_on_key = make_on_key('))
if i != -1 and '_confirm_key' not in '\n'.join(lines):
    lines[i:i] = HELPERS.rstrip('\n').splitlines()
    rep.append('helpers FASE 1/3 inseridos')

# ── 5) wrapper on_key com confirm + _post_key ────────────────────────
i = find(lambda s: s == 'def on_key(vk, text):')
if i != -1 and '_post_key()' not in '\n'.join(lines):
    j = find(lambda s: s == 'flush_paint()', i)
    NEW = [
        '    def on_key(vk, text):',
        '        bus.emit("input:key", {"vk": vk, "text": text})',
        "        state['_paint_requested'] = False",
        '        try:',
        "            if state.get('mode') == 'confirm':",
        '                _confirm_key(vk, text)',
        '                return',
        "            if (state.get('mode') == 'edit' and state.get('dirty')",
        '                    and vk == 0x1B):',
        "                state['confirm_action'] = 'exit_edit'",
        "                state['mode'] = 'confirm'",
        '                return',
        '            _raw_on_key(vk, text)',
        '        finally:',
        '            _post_key()',
        '            flush_paint()',
    ]
    lines[i:j + 1] = NEW
    rep.append('wrapper on_key com confirm/_post_key')

# ── 6) semáforo ●/↻ na topbar ────────────────────────────────────────
i = find(lambda s: "·foto' if photo else ''" in s)
if i != -1 and '(232, 170, 0)' not in '\n'.join(lines):
    SEM = [
        '        _fx = W - 210',
        "        if state.get('external'):",
        "            kit.draw_text(r, _fx, 9, '↻', (90, 160, 255), 13, 1)",
        "            _fx += kit.measure_text(r, '↻', 13, 1) + 6",
        "        if state.get('dirty'):",
        "            kit.draw_text(r, _fx, 9, '●', (232, 170, 0), 13, 1)",
    ]
    lines[i + 1:i + 1] = SEM
    rep.append('semáforo ●/↻ na topbar')

out = '\n'.join(lines) + '\n'
P.write_text(out, encoding='utf-8')
for r_ in rep:
    print('✔ ' + r_)
if not rep:
    print('⚠ nada a fazer (já aplicado?)')
try:
    ast.parse(out)
    print('✔ sintaxe OK (ast.parse)')
except SyntaxError as e:
    print(f'❌ SyntaxError linha {e.lineno}: {e.msg}')
    for k in range(max(0, e.lineno - 8), min(len(lines), e.lineno + 3)):
        print(f'{k + 1:4d} {lines[k]!r}')