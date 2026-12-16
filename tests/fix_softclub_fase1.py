# fix_softclub_fase1.py — uso: python fix_softclub_fase1.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
PREFS, BGI, APP = SC / 'prefs.py', SC / 'bg_image.py', SC / 'notes_app.py'

# ── 1) prefs.py real (write-through, fail-graceful, mesmo silo das notas) ──
PREFS_SRC = r'''# -*- coding: utf-8 -*-
# doxoade/tools/benzaiten_gui/softclub/prefs.py
"""SOFTCLUB PREFS — memória persistente da GUI (FASE 1).
Storage: <projeto>/.doxoade/note/gui_prefs.json (mesmo silo das notas).
Doutrina: fail-graceful absoluto; write-through nas mudanças.
Prioridade do fundo (Q1): drop (sessão) > env SOFTCLUB_BG > prefs.
"""
from __future__ import annotations
import json
from pathlib import Path

_DEFAULTS = {'theme': 'night', 'seed': 7, 'bg_path': None}

def _prefs_path(root) -> Path:
    return Path(root) / '.doxoade' / 'note' / 'gui_prefs.json'

def load_prefs(root) -> dict:
    data = dict(_DEFAULTS)
    try:
        p = _prefs_path(root)
        if p.exists():
            data.update(json.loads(p.read_text(encoding='utf-8')))
    except Exception:
        pass
    return data

def save_prefs(root, prefs: dict) -> bool:
    """Merge + write-atômico (tmp→replace). Nunca levanta."""
    try:
        p = _prefs_path(root)
        p.parent.mkdir(parents=True, exist_ok=True)
        merged = dict(_DEFAULTS)
        try:
            if p.exists():
                merged.update(json.loads(p.read_text(encoding='utf-8')))
        except Exception:
            pass
        merged.update(prefs)
        tmp = p.with_suffix('.tmp')
        tmp.write_text(json.dumps(merged, ensure_ascii=False, indent=2),
                       encoding='utf-8')
        tmp.replace(p)
        return True
    except Exception:
        return False
'''
PREFS.write_text(PREFS_SRC, encoding='utf-8')
print('✔ prefs.py reescrito (FASE 1)')

# ── 2) bg_image: tier prefs (drop > env > prefs) + Q2 ──
src = BGI.read_text(encoding='utf-8')
if 'def set_prefs_bg' in src:
    print('✔ bg_image: set_prefs_bg já existe')
else:
    old = re.compile(
        r"def wanted_bg_path\(\):\n"
        r"    if _OVERRIDE:\n"
        r"        return _OVERRIDE\n"
        r"    v = \(os\.environ\.get\('SOFTCLUB_BG', ''\) or ''\)\.strip\(\)\n"
        r"    return v\.strip\('\"'\)\.strip\(\"'\"\)\.strip\(\) or None\n",
        re.S)
    new = (
        "_PREFS_BG = None\n\n"
        "def set_prefs_bg(path):\n"
        "    \"\"\"Tier 3 (prefs): fundo persistido; só aceita se existir no disco (Q2).\"\"\"\n"
        "    global _PREFS_BG\n"
        "    if not path:\n"
        "        _PREFS_BG = None\n"
        "        return False\n"
        "    p = Path(str(path)).expanduser()\n"
        "    if p.suffix.lower() in _OK_EXT and p.exists():\n"
        "        _PREFS_BG = str(p)\n"
        "        return True\n"
        "    _PREFS_BG = None  # bg sumiu: cai no procedural, prefs intacto\n"
        "    return False\n\n"
        "def wanted_bg_path():\n"
        "    if _OVERRIDE:\n"
        "        return _OVERRIDE\n"
        "    v = (os.environ.get('SOFTCLUB_BG', '') or '').strip()\n"
        "    v = v.strip('\"').strip(\"'\").strip()\n"
        "    if v:\n"
        "        return v\n"
        "    return _PREFS_BG\n")
    src, n = old.subn(new, src, count=1)
    BGI.write_text(src, encoding='utf-8')
    print('✔ bg_image: prioridade drop > env > prefs' if n
          else '⚠ bg_image: anchor wanted_bg_path não casou — confira manual')

# ── 3) notes_app: boot prefs + FASE 3 (●/↻, confirm y/N) ──
app = APP.read_text(encoding='utf-8')

# 3a. import save_note
app = re.sub(
    r'^from \.editor_input import (.*)$',
    lambda m: m.group(0) if 'save_note' in m.group(1)
    else 'from .editor_input import %s, save_note' % m.group(1).strip(),
    app, count=1, flags=re.M)

# 3b. boot: carrega prefs + tier prefs do bg
anchor = "def run_notes_gui(root, theme_name='night', seed=7, width=800, height=600):"
BOOT = anchor + '''
    # ── FASE 1: prefs persistentes (Q1: drop > env > prefs) ──
    from . import prefs as _sc_prefs
    _pf = _sc_prefs.load_prefs(root)
    theme_name = _pf.get('theme', theme_name)
    seed = _pf.get('seed', seed)
    bg_image.set_prefs_bg(_pf.get('bg_path'))
'''
if '_sc_prefs' not in app:
    app = app.replace(anchor, BOOT, 1)
    print('✔ notes_app: boot com prefs')

# 3c. helpers FASE 3 + wrapper on_key com confirm/prefs/external
OLD_WRAP = """    def on_key(vk, text):
        bus.emit("input:key", {"vk": vk, "text": text})
        state['_paint_requested'] = False
        try:
            _raw_on_key(vk, text)
        finally:
            flush_paint()
"""
NEW_WRAP = """    def _save_prefs_now():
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
        \"\"\"Q4: mtime mudou fora e buffer sujo -> ↻; limpo -> reseta.\"\"\"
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
        \"\"\"Q3: y salva · N descarta · ESC cancela.\"\"\"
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

    def on_key(vk, text):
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
"""
if '_confirm_key' not in app:
    if OLD_WRAP in app:
        app = app.replace(OLD_WRAP, NEW_WRAP, 1)
        print('✔ notes_app: wrapper on_key FASE 3 (confirm/external/prefs)')
    else:
        print('⚠ notes_app: wrapper on_key não casou — aplique manual')

# 3d. drop persiste no prefs (write-through)
OLD_DROP = "r.on_drop(handle_drop)"
NEW_DROP = """    _orig_drop = handle_drop
    def handle_drop(path):
        _orig_drop(path)
        _pf['bg_path'] = bg_image.wanted_bg_path()
        _save_prefs_now()
r.on_drop(handle_drop)"""
if '_orig_drop' not in app and OLD_DROP in app:
    app = app.replace(OLD_DROP, NEW_DROP, 1)
    print('✔ notes_app: drop -> prefs (write-through)')

# 3e. topbar: semáforo ● / ↻ (Q4)
mt = re.search(r'^([ \t]*)kit\.panel\(r, 0, 0, W, TOPBAR_H.*$', app, re.M)
if mt and '●' not in app:
    I = mt.group(1)
    flags = (I + "# ── FASE 3: semáforo de persistência ──\n"
             + I + "_fx = W - 210\n"
             + I + "if state.get('external'):\n"
             + I + "    kit.draw_text(r, _fx, 9, '↻', (90, 160, 255), 13, 1)\n"
             + I + "    _fx += kit.measure_text(r, '↻', 13, 1) + 6\n"
             + I + "if state.get('dirty'):\n"
             + I + "    kit.draw_text(r, _fx, 9, '●', (232, 170, 0), 13, 1)\n")
    app = app[:mt.end()] + "\n" + flags + app[mt.end():]
    print('✔ notes_app: topbar ●/↻')

# 3f. overlay do confirm
mh = re.search(r'^([ \t]*)if state\.get\(\'show_help\'\):', app, re.M)
if mh and 'confirm_action' not in app.split('def draw_ui')[1] if 'def draw_ui' in app else True:
    I = mh.group(1)
    overlay = (I + "if state.get('mode') == 'confirm':\n"
               + I + "    kit.panel_gradient(r, W // 2 - 200, H // 2 - 46, 400, 92, th,\n"
               + I + "                         solid=True, edge=th.panel_edge)\n"
               + I + "    kit.draw_text(r, W // 2 - 180, H // 2 - 28,\n"
               + I + "                    'salvar alterações?  y / N', (232, 170, 0), 15, 1)\n"
               + I + "    kit.draw_text(r, W // 2 - 180, H // 2 + 2,\n"
               + I + "                    'y salva · N descarta · ESC cancela',\n"
               + I + "                    th.ink_muted, 12, 1)\n")
    app = app[:mh.start()] + overlay + app[mh.start():]
    print('✔ notes_app: overlay confirm y/N')

# 3g. HELP: linha do semáforo
old_help = "    ('F1     abre/fecha esta ajuda', ''),\n"
new_help = ("    ('F1     abre/fecha esta ajuda', ''),\n"
            "    ('STATUS ● não salvo · ↻ mudou fora (CTRL+S vence)', ''),\n")
if old_help in app and '● não salvo' not in app:
    app = app.replace(old_help, new_help, 1)
    print('✔ notes_app: help atualizado')

APP.write_text(app, encoding='utf-8')

for p in (PREFS, BGI, APP):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')
print('\n🏁 Onda A aplicada. Teste: python diag_run.py')