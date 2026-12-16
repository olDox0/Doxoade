# fix_notes_indent.py — uso: python fix_notes_indent.py
import re, ast
from pathlib import Path

p = Path('doxoade/tools/benzaiten_gui/softclub/notes_app.py')
src = p.read_text(encoding='utf-8')
rep = []

# 1) alinha as flags _paint_* com a linha do bus
pat1 = re.compile(r"(?P<I>[ \t]*)bus = EventBus\(\)\n[ \t]*state\['_paint_requested'\] = False\n[ \t]*state\['_paint_reason'\] = 'init'\n")
src, n = pat1.subn(lambda m: (m.group('I') + "bus = EventBus()\n"
                              + m.group('I') + "state['_paint_requested'] = False\n"
                              + m.group('I') + "state['_paint_reason'] = 'init'\n"), src, count=1)
rep.append(('flags _paint alinhadas', n))

# 2) reindenta bloco request_paint/flush_paint
pat2 = re.compile(r"(?P<I>[ \t]*)def request_paint\(reason=\"ui\"\):\n"
                  r"[ \t]*state\['_paint_requested'\] = True\n"
                  r"[ \t]*state\['_paint_reason'\] = reason\n"
                  r"\n[ \t]*\n"
                  r"[ \t]*def flush_paint\(\):\n"
                  r"[ \t]*if state\.pop\('_paint_requested', False\):\n"
                  r"[ \t]*paint\(\)\n"
                  r"[ \t]*bus\.emit\(\"paint:frame\", state\.get\('_paint_reason', 'ui'\)\)\n")
def f2(m):
    I = m.group('I'); b = I + '    '; c = I + '        '
    return (I + 'def request_paint(reason="ui"):\n'
            + b + "state['_paint_requested'] = True\n"
            + b + "state['_paint_reason'] = reason\n"
            + '\n'
            + I + 'def flush_paint():\n'
            + b + "if state.pop('_paint_requested', False):\n"
            + c + 'paint()\n'
            + c + 'bus.emit("paint:frame", state.get(\'_paint_reason\', \'ui\'))\n')
src, n = pat2.subn(f2, src, count=1)
rep.append(('request_paint/flush_paint', n))

# 3) reindenta wrapper on_key pelo indent da linha _raw_on_key
pat3 = re.compile(r"(?P<I>[ \t]*)_raw_on_key = make_on_key\(state, r, root, request_paint, load_notes\)\n"
                  r"\n[ \t]*\n"
                  r"[ \t]*def on_key\(vk, text\):\n"
                  r"[ \t]*bus\.emit\(\"input:key\", \{\"vk\": vk, \"text\": text\}\)\n"
                  r"[ \t]*state\['_paint_requested'\] = False\n"
                  r"[ \t]*try:\n"
                  r"[ \t]*_raw_on_key\(vk, text\)\n"
                  r"[ \t]*finally:\n"
                  r"[ \t]*flush_paint\(\)\n")
def f3(m):
    I = m.group('I'); b = I + '    '; c = I + '        '
    return (I + '_raw_on_key = make_on_key(state, r, root, request_paint, load_notes)\n'
            + '\n'
            + I + 'def on_key(vk, text):\n'
            + b + 'bus.emit("input:key", {"vk": vk, "text": text})\n'
            + b + "state['_paint_requested'] = False\n"
            + b + 'try:\n'
            + c + '_raw_on_key(vk, text)\n'
            + b + 'finally:\n'
            + c + 'flush_paint()\n')
src, n = pat3.subn(f3, src, count=1)
rep.append(('wrapper on_key', n))

# 4) reconstrói região resize→on_key (engole lixo do regex anterior)
pat4 = re.compile(r"(?P<I>[ \t]*)if hasattr\(r, 'on_resize'\):.*?[ \t]*r\.on_key\(on_key\)\n", re.S)
def f4(m):
    I = m.group('I'); b = I + '    '; c = I + '        '
    return (I + "if hasattr(r, 'on_resize'):\n"
            + b + 'def handle_resize(w, h):\n'
            + c + "state['size'] = (w, h)\n"
            + c + 'request_paint("resize")\n'
            + c + 'flush_paint()\n'
            + b + 'r.on_resize(handle_resize)\n'
            + I + 'r.on_key(on_key)\n')
src, n = pat4.subn(f4, src, count=1)
rep.append(('resize + r.on_key limpos', n))

# 5) startup via eventos (não tinha casado antes por indent)
pat5 = re.compile(r"(?P<I>[ \t]*)_dbg\(\"calling paint\(\)\"\)\n[ \t]*paint\(\)\n")
def f5(m):
    I = m.group('I')
    return (I + '_dbg("calling startup paint")\n'
            + I + 'request_paint("startup")\n'
            + I + 'flush_paint()\n'
            + I + 'bus.emit("app:start", {"theme": state["theme"], "seed": state["seed"]})\n')
src, n = pat5.subn(f5, src, count=1)
rep.append(('startup via eventos', n))

p.write_text(src, encoding='utf-8')
for label, n in rep:
    print(('✔ ' if n else '⚠ já ok/não achou: ') + label)

try:
    ast.parse(src)
    print('✔ sintaxe OK (ast.parse)')
except SyntaxError as e:
    print(f'❌ ainda com SyntaxError na linha {e.lineno}: {e.msg}')