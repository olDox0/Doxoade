# fix_softclub_fase1d.py — uso: python fix_softclub_fase1d.py
import ast, re, textwrap
from pathlib import Path

APP = Path('doxoade/tools/benzaiten_gui/softclub/notes_app.py')
src = APP.read_text(encoding='utf-8')
rep = []

# ── 1) helpers FASE 1/3 (define _save_prefs_now, mata o NameError) ──
HELPERS = '''def _save_prefs_now():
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
m = re.search(r"(?P<I>[ \t]*)_raw_on_key = make_on_key\(state, r, root, request_paint, load_notes\)", src)
if 'def _save_prefs_now' in src:
    rep.append('helpers já presentes')
elif m:
    src = src[:m.start()] + textwrap.indent(HELPERS, m.group('I')) + src[m.start():]
    rep.append('helpers FASE 1/3 inseridos')
else:
    rep.append('⚠ anchor _raw_on_key não achado')

# ── 2) wrapper on_key com confirm (Q3) + _post_key ───────────────────
NEW_WRAP = '''def on_key(vk, text):
    bus.emit("input:key", {"vk": vk, "text": text})
    state['_paint_requested'] = False
    try:
        if state.get('mode') == 'confirm':
            _confirm_key(vk, text)
            return
        if (state.get('mode') == 'edit' and state.get('dirty')
                and vk == 0x1B):
            state['confirm_action'] = 'exit_edit'
            state['mode'] = 'confirm'
            return
        _raw_on_key(vk, text)
    finally:
        _post_key()
        flush_paint()
'''
old_wrap = re.compile(
    r"(?P<I>[ \t]*)def on_key\(vk, text\):\n"
    r"[ \t]*bus\.emit\(\"input:key\", \{\"vk\": vk, \"text\": text\}\)\n"
    r"[ \t]*state\['_paint_requested'\] = False\n"
    r"[ \t]*try:\n"
    r"[ \t]*_raw_on_key\(vk, text\)\n"
    r"[ \t]*finally:\n"
    r"[ \t]*flush_paint\(\)\n")
if '_post_key()' in src:
    rep.append('wrapper já ok')
else:
    src, n = old_wrap.subn(lambda mm: textwrap.indent(NEW_WRAP, mm.group('I')), src, count=1)
    rep.append('wrapper on_key com confirm/_post_key' if n else '⚠ wrapper não casou')

# ── 3) semáforo ●/↻ na topbar (Q4) ───────────────────────────────────
SEM = '''_fx = W - 210
if state.get('external'):
    kit.draw_text(r, _fx, 9, '↻', (90, 160, 255), 13, 1)
    _fx += kit.measure_text(r, '↻', 13, 1) + 6
if state.get('dirty'):
    kit.draw_text(r, _fx, 9, '●', (232, 170, 0), 13, 1)
'''
tb = re.compile(r"(?P<full>(?P<I>[ \t]*)kit\.draw_text\(r, W - 110, 9, state\['theme'\][^\n]*\n)")
if '_fx = W - 210' in src:
    rep.append('semáforo já ok')
else:
    src, n = tb.subn(lambda mm: mm.group('full') + textwrap.indent(SEM, mm.group('I')), src, count=1)
    rep.append('semáforo ●/↻ na topbar' if n else '⚠ anchor topbar não achado')

# ── 4) ajuda coerente com o novo ESC ─────────────────────────────────
src = src.replace('ESC salva e sai', 'ESC sair (pergunta se sujo)', 1)

APP.write_text(src, encoding='utf-8')
for r_ in rep:
    print(('✔ ' + r_) if not r_.startswith('⚠') else r_)
try:
    ast.parse(src)
    print('✔ sintaxe OK (ast.parse)')
except SyntaxError as e:
    print(f'❌ SyntaxError linha {e.lineno}: {e.msg}')
    lines = src.splitlines()
    for i in range(max(0, e.lineno - 8), min(len(lines), e.lineno + 3)):
        print(f'{i + 1:4d} {lines[i]!r}')