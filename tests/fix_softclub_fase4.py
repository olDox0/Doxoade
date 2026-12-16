# fix_softclub_fase4.py — uso: python fix_softclub_fase4.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
API = Path('doxoade/commands/note_systems/note_api.py')
EDI, APP = SC / 'editor_input.py', SC / 'notes_app.py'
rep = []

# ── 1) note_api: contrato Hera do ciclo de vida (append puro) ────────
api = API.read_text(encoding='utf-8')
if 'def api_new_note' not in api:
    api += '''

# ── FASE 4: ciclo de vida (lixeira recuperável · purga só manual) ────
import json as _json
import shutil as _shutil

def _trash_dir(root: Path) -> Path:
    t = Path(root) / '.doxoade' / 'note' / '.trash'
    t.mkdir(parents=True, exist_ok=True)
    return t

def api_new_note(root, name: str) -> dict:
    d = _note_dir(Path(root))
    slug = _slug((name or '').strip() or 'nota')
    target = d / f'{slug}.md'
    n = 1
    while target.exists():
        n += 1
        target = d / f'{slug}_{n}.md'
    _save(target, [f'# {target.stem}', ''])
    return {'ok': True, 'name': target.stem}

def api_delete_note(root, name: str) -> dict:
    d = _note_dir(Path(root))
    src = d / f'{_slug(name)}.md'
    if not src.exists():
        return {'ok': False, 'error': 'nota não encontrada'}
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    dst = _trash_dir(Path(root)) / f'{ts}_{src.name}'
    _shutil.move(str(src), str(dst))
    dst.with_suffix('.meta.json').write_text(
        _json.dumps({'name': src.stem, 'when': ts}, ensure_ascii=False),
        encoding='utf-8')
    return {'ok': True, 'trashed': dst.name}

def api_list_trash(root) -> list:
    t = _trash_dir(Path(root))
    out = []
    for p in sorted(t.glob('*.md'), reverse=True):
        meta = {}
        mj = p.with_suffix('.meta.json')
        if mj.exists():
            try:
                meta = _json.loads(mj.read_text(encoding='utf-8'))
            except Exception:
                meta = {}
        out.append({'ref': p.stem, 'name': meta.get('name', p.stem),
                    'when': meta.get('when', ''), 'lines': len(_load(p))})
    return out

def api_restore_note(root, ref: str) -> dict:
    t = _trash_dir(Path(root))
    src = t / (ref if ref.endswith('.md') else ref + '.md')
    if not src.exists():
        return {'ok': False, 'error': f'não encontrado na lixeira: {ref}'}
    name = None
    mj = src.with_suffix('.meta.json')
    if mj.exists():
        try:
            name = _json.loads(mj.read_text(encoding='utf-8')).get('name')
        except Exception:
            name = None
    if not name:
        parts = src.name.split('_')
        name = '_'.join(parts[2:]) if len(parts) >= 3 else src.name
    d = _note_dir(Path(root))
    dst = d / f'{_slug(name)}.md'
    n = 1
    while dst.exists():
        n += 1
        dst = d / f'{_slug(name)}_{n}.md'
    _shutil.move(str(src), str(dst))
    mj.unlink(missing_ok=True)
    return {'ok': True, 'name': dst.stem}

def api_purge_trash(root, ref: str) -> dict:
    """Purga MANUAL (doutrina de preservação: nunca automática)."""
    t = _trash_dir(Path(root))
    src = t / (ref if ref.endswith('.md') else ref + '.md')
    if not src.exists():
        return {'ok': False, 'error': f'não encontrado: {ref}'}
    src.unlink(missing_ok=True)
    src.with_suffix('.meta.json').unlink(missing_ok=True)
    return {'ok': True}
'''
    API.write_text(api, encoding='utf-8')
    rep.append('note_api: ciclo de vida (new/delete/trash/restore/purge)')

# ── 2) editor_input: teclas de ciclo de vida + foco lixeira ──────────
edi_src = EDI.read_text(encoding='utf-8')
if 'is_ctrl_n' not in edi_src:
    edi_src = edi_src.replace(
        "is_ctrl_w = (text == '\\x17')",
        "is_ctrl_w = (text == '\\x17')\n"
        "        is_ctrl_n = (text == '\\x0e'); is_ctrl_r = (text == '\\x12')", 1)
    rep.append('editor_input: is_ctrl_n / is_ctrl_r')

HELPERS = '''
def _restore_trash_sel(state, root, load_notes):
    from doxoade.commands.note_systems.note_api import api_list_trash, api_restore_note
    tr = state.get('trash') or api_list_trash(str(root))
    state['trash'] = tr
    if tr:
        sel = min(state.get('trash_sel', 0), len(tr) - 1)
        api_restore_note(str(root), tr[sel]['ref'])
        state['trash_sel'] = 0
        load_notes()

def _purge_trash_sel(state, root):
    from doxoade.commands.note_systems.note_api import api_purge_trash
    tr = state.get('trash') or []
    if tr:
        sel = min(state.get('trash_sel', 0), len(tr) - 1)
        api_purge_trash(str(root), tr[sel]['ref'])
        state['trash_sel'] = 0

'''
if '_restore_trash_sel' not in edi_src:
    edi_src = edi_src.replace('def make_on_key(', HELPERS + 'def make_on_key(', 1)
    rep.append('editor_input: helpers trash')

NEW_MODE = '''    if state['mode'] == 'new':
        if vk == VK_ESCAPE:
            state['mode'] = 'nav'; paint(); return
        if vk == VK_RETURN:
            from doxoade.commands.note_systems.note_api import api_new_note, api_get_note
            nm = (state.get('new_buffer') or '').strip()
            if nm:
                rec = api_new_note(str(root), nm)
                load_notes()
                names = [n['name'] for n in state['notes']]
                if rec.get('name') in names:
                    state['sel'] = names.index(rec['name'])
                    det = api_get_note(str(root), rec['name'])
                    state['edit_lines'] = det.get('lines') or ['']
                    state['mode'] = 'edit'
                    state['focus'] = 'editor'
                    state['edit_cursor_line'] = 0
                    state['edit_cursor_col'] = 0
            else:
                state['mode'] = 'nav'
            paint(); return
        if vk == VK_BACK:
            state['new_buffer'] = state.get('new_buffer', '')[:-1]
            paint(); return
        if text and len(text) == 1 and text.isprintable():
            state['new_buffer'] = state.get('new_buffer', '') + text
            paint(); return
        return
'''
if "state['mode'] == 'new'" not in edi_src:
    edi_src = edi_src.replace("        if state['mode'] == 'nav':",
                              NEW_MODE + "        if state['mode'] == 'nav':", 1)
    rep.append('editor_input: modo new (CTRL+N)')

NAV_KEYS = '''        if is_ctrl_n:
            state['mode'] = 'new'; state['new_buffer'] = ''
            paint(); return
        if is_ctrl_r:
            _restore_trash_sel(state, root, load_notes)
            paint(); return
        if is_ctrl_w and state['notes']:
            from doxoade.commands.note_systems.note_api import api_delete_note
            api_delete_note(str(root), state['notes'][state['sel']]['name'])
            load_notes(); paint(); return
        if vk == VK_TAB:
            state['focus'] = 'trash' if state.get('focus') != 'trash' else 'editor'
            paint(); return
        if state.get('focus') == 'trash':
            if vk in (VK_UP, VK_DOWN):
                n = len(state.get('trash') or [])
                if n:
                    state['trash_sel'] = ((state.get('trash_sel', 0)
                                           + (1 if vk == VK_DOWN else -1)) % n)
                paint(); return
            if vk == VK_RETURN:
                _restore_trash_sel(state, root, load_notes)
                paint(); return
            if vk == VK_DELETE and _shift_held():
                _purge_trash_sel(state, root)
                load_notes(); paint(); return
'''
if 'if is_ctrl_n:' not in edi_src:
    edi_src = edi_src.replace("        if state['mode'] == 'nav':",
                              "        if state['mode'] == 'nav':\n" + NAV_KEYS, 1)
    rep.append('editor_input: teclas nav (N/W/R/TAB/lixeira)')

EDIT_KEYS = '''    if is_ctrl_w and state['mode'] == 'edit' and state['notes']:
        if state.get('dirty'):
            save_note(root, state)          # Q6: salva antes de lixeirar
        from doxoade.commands.note_systems.note_api import api_delete_note
        api_delete_note(str(root), state['notes'][state['sel']]['name'])
        state['mode'] = 'nav'; state['dirty'] = False
        load_notes(); paint(); return
    if is_ctrl_r:
        _restore_trash_sel(state, root, load_notes)
        paint(); return
    if vk == VK_TAB and state['mode'] == 'edit':
        order = ['editor', 'pote', 'trash']
        cur = state.get('focus', 'editor')
        state['focus'] = (order[(order.index(cur) + 1) % len(order)]
                          if cur in order else 'editor')
        paint(); return
    if state.get('focus') == 'trash':
        if vk in (VK_UP, VK_DOWN):
            n = len(state.get('trash') or [])
            if n:
                state['trash_sel'] = ((state.get('trash_sel', 0)
                                       + (1 if vk == VK_DOWN else -1)) % n)
            paint(); return
        if vk == VK_DELETE and _shift_held():
            _purge_trash_sel(state, root)
            load_notes(); paint(); return
        paint(); return
'''
if 'save_note(root, state)          # Q6' not in edi_src:
    edi_src = edi_src.replace("    pote = (state.get('focus') == 'pote')",
                              EDIT_KEYS + "    pote = (state.get('focus') == 'pote')", 1)
    rep.append('editor_input: teclas edit (W salva-antes / R / TAB / lixeira)')
EDI.write_text(edi_src, encoding='utf-8')

# ── 3) notes_app: load_notes carrega lixeira + sidebar + statusbar ───
app = APP.read_text(encoding='utf-8')
if "state['trash']" not in app:
    app = app.replace(
        "        if state['sel'] >= len(state['notes']) and state['notes']:",
        "        try:\n"
        "            from doxoade.commands.note_systems.note_api import api_list_trash\n"
        "            state['trash'] = api_list_trash(str(root))\n"
        "        except Exception:\n"
        "            state['trash'] = []\n"
        "        if state['sel'] >= len(state['notes']) and state['notes']:", 1)
    rep.append('notes_app: load_notes carrega lixeira')

TRASH_UI = '''         ty_tr = TOPBAR_H + 10 + min(len(notes), 24) * LINE_H + 8
         trash = state.get('trash') or []
         kit.draw_text(r, 10, ty_tr, f'lixeira ({len(trash)})',
                       th.accent2 if state.get('focus') == 'trash' else th.ink_muted, 12, 2)
         ty_tr += 16
         for i, t in enumerate(trash[:8]):
             if state.get('focus') == 'trash' and i == state.get('trash_sel', 0):
                 kit.fill_rect(r, 2, ty_tr - 3, SIDE_W - 4, 15, th.panel_edge)
                 kit.draw_text(r, 10, ty_tr, t['name'], th.ink, 12, 1)
             else:
                 kit.draw_text(r, 10, ty_tr, t['name'], th.ink_muted, 12, 1)
             ty_tr += 15
'''
import re as _re
m = _re.search(r'^([ \t]*)# ── MAIN ─', app, _re.M)
if m and 'lixeira (' not in app:
    app = app[:m.start()] + TRASH_UI + app[m.start():]
    rep.append('notes_app: sidebar com seção lixeira')

HINTS = '''         if state['mode'] == 'new':
             hints = f"nova nota: {state.get('new_buffer', '')}█  (ENTER cria · ESC cancela)"
         elif state.get('focus') == 'trash':
             hints = ('LIXEIRA ↑/↓ · ENTER/Ctrl+R restaura · '
                      'SHIFT+DEL purga · TAB volta')
'''
anchor_hints = "kit.draw_text(r, 10, H - STATUS_H + 6, hints, th.ink_muted, 12, 1)"
if 'ENTER cria · ESC cancela' not in app and anchor_hints in app:
    app = app.replace(anchor_hints, HINTS + '         ' + anchor_hints, 1)
    rep.append('notes_app: statusbar contextual (new/lixeira)')

HELP_NEW = """    ('NOTAS  CTRL+N nova · CTRL+W p/ lixeira (salva antes)', ''),
    ('       CTRL+R restaura · TAB editor→pote→lixeira', ''),
    ('       SHIFT+DEL purga (manual — preservação)', ''),
"""
anchor_help = "    ('STATUS ● não salvo"
if 'CTRL+N nova' not in app and anchor_help in app:
    app = app.replace(anchor_help, HELP_NEW + anchor_help, 1)
    rep.append('notes_app: help com teclas FASE 4')
APP.write_text(app, encoding='utf-8')

for r_ in rep:
    print('✔ ' + r_)
if not rep:
    print('⚠ nada aplicado (já ok?)')
for p in (API, EDI, APP):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')
print('\n🏁 Onda B aplicada. Teste: python diag_run.py')