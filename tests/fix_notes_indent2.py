# fix_notes_indent2.py — uso: python fix_notes_indent2.py
import re, ast
from pathlib import Path

p = Path('doxoade/tools/benzaiten_gui/softclub/notes_app.py')
src = p.read_text(encoding='utf-8')

# nível verdadeiro do corpo do try externo (a linha "state = {" é válida p/ o parser)
mS = re.search(r"(?P<S>[ \t]*)state = \{\n", src)
if not mS:
    raise SystemExit('❌ anchor "state = {" não encontrado')
S = mS.group('S'); b = S + '    '; c = S + '        '

# ── região 1: bus + flags + def load_notes ──
r1 = re.compile(r"[ \t]*bus = EventBus\(\)\n[ \t]*state\['_paint_requested'\] = False\n[ \t]*state\['_paint_reason'\] = 'init'\n\s*[ \t]*def load_notes\(\):\n")
src, n1 = r1.subn(S + "bus = EventBus()\n"
                  + S + "state['_paint_requested'] = False\n"
                  + S + "state['_paint_reason'] = 'init'\n\n"
                  + S + "def load_notes():\n", src, count=1)

# ── região 2: request_paint / flush_paint ──
r2 = re.compile(r"[ \t]*def request_paint\(reason=\"ui\"\):\n[ \t]*state\['_paint_requested'\] = True\n[ \t]*state\['_paint_reason'\] = reason\n\s*[ \t]*def flush_paint\(\):\n[ \t]*if state\.pop\('_paint_requested', False\):\n[ \t]*paint\(\)\n[ \t]*bus\.emit\(\"paint:frame\", state\.get\('_paint_reason', 'ui'\)\)\n")
src, n2 = r2.subn(S + "def request_paint(reason=\"ui\"):\n"
                  + b + "state['_paint_requested'] = True\n"
                  + b + "state['_paint_reason'] = reason\n\n"
                  + S + "def flush_paint():\n"
                  + b + "if state.pop('_paint_requested', False):\n"
                  + c + "paint()\n"
                  + c + "bus.emit(\"paint:frame\", state.get('_paint_reason', 'ui'))\n", src, count=1)

# ── região 3: wrapper on_key ──
r3 = re.compile(r"[ \t]*_raw_on_key = make_on_key\(state, r, root, request_paint, load_notes\)\n\s*[ \t]*def on_key\(vk, text\):\n[ \t]*bus\.emit\(\"input:key\", \{\"vk\": vk, \"text\": text\}\)\n[ \t]*state\['_paint_requested'\] = False\n[ \t]*try:\n[ \t]*_raw_on_key\(vk, text\)\n[ \t]*finally:\n[ \t]*flush_paint\(\)\n")
src, n3 = r3.subn(S + "_raw_on_key = make_on_key(state, r, root, request_paint, load_notes)\n\n"
                  + S + "def on_key(vk, text):\n"
                  + b + "bus.emit(\"input:key\", {\"vk\": vk, \"text\": text})\n"
                  + b + "state['_paint_requested'] = False\n"
                  + b + "try:\n"
                  + c + "_raw_on_key(vk, text)\n"
                  + b + "finally:\n"
                  + c + "flush_paint()\n", src, count=1)

print(f'região 1 (bus/flags/load_notes): {n1}')
print(f'região 2 (request/flush_paint) : {n2}')
print(f'região 3 (wrapper on_key)      : {n3}')

p.write_text(src, encoding='utf-8')
try:
    ast.parse(src)
    print('✔ sintaxe OK (ast.parse)')
except SyntaxError as e:
    print(f'❌ SyntaxError linha {e.lineno}: {e.msg} — dump da região:')
    lines = src.splitlines()
    for i in range(max(0, e.lineno - 9), min(len(lines), e.lineno + 4)):
        print(f'{i + 1:4d} {lines[i]!r}')