# fix_softclub_v21.py — uso: python fix_softclub_v21.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
REN, APP = SC / 'renderer.py', SC / 'notes_app.py'

# ── 1) renderer: subclass instalado no __init__ (não depende do notes_app) ──
ren = REN.read_text(encoding='utf-8')
m = re.search(r"(?P<I>[ \t]*)self\._buf = None", ren)
if m and 'self._repaint_py = None' not in ren:
    I = m.group('I')
    ren = ren.replace(m.group(0),
                      m.group(0) + f"\n{I}self._repaint_py = None"
                                   + f"\n{I}if hasattr(self, '_install_subclass'):"
                                   + f"\n{I}    self._install_subclass()", 1)
    print('✔ renderer: subclass instalado no __init__')
REN.write_text(ren, encoding='utf-8')

# ── 2) notes_app: correções agnósticas a indentação ──
app = APP.read_text(encoding='utf-8')

# 2a) re-indenta o r.request_repaint_safe() inserido pelo v20 (se vier errado)
app2 = re.sub(r"(?P<I>[ \t]*)request_paint\('drop'\)\n[ \t]*r\.request_repaint_safe\(\)",
              lambda m: (m.group('I') + "request_paint('drop')\n"
                         + m.group('I') + "r.request_repaint_safe()"), app, count=1)
if app2 != app:
    print('✔ notes_app: indent do repaint do drop normalizado')
app = app2

# 2b) mata o render_full duplicado (qualquer indentação)
app2 = re.sub(r"(?P<I>[ \t]*)res = bg_image\.render_full\(w, h, variant\)\n"
              r"[ \t]*if res is None:\n[ \t]*res = bg_image\.render_full\(w, h, variant\)",
              lambda m: m.group('I') + "res = bg_image.render_full(w, h, variant)",
              app, count=1)
if app2 != app:
    print('✔ notes_app: render_full duplo removido')
app = app2

# 2c) pump registrado logo após flush_paint (linha-a-linha, sem anchor fixo)
if '_bg_pump' not in app:
    lines = app.splitlines(keepends=True)
    idx = next((i for i, l in enumerate(lines) if l.strip() == 'def flush_paint():'), None)
    if idx is not None:
        I = lines[idx][:len(lines[idx]) - len(lines[idx].lstrip())]
        j = idx + 1
        while j < len(lines):
            l = lines[j]
            if l.strip() == '':
                j += 1
                continue
            ind = l[:len(l) - len(l.lstrip())]
            if len(ind) > len(I):
                j += 1
                continue
            break
        while j > idx + 1 and lines[j - 1].strip() == '':
            j -= 1
        pump = (f"{I}def _bg_pump():\n"
                f"{I}    request_paint('bg')\n"
                f"{I}    flush_paint()\n"
                f"{I}r.on_repaint(_bg_pump)\n")
        lines.insert(j, pump)
        app = ''.join(lines)
        print('✔ notes_app: _bg_pump + r.on_repaint registrados (pós-flush_paint)')
    else:
        print('⚠ def flush_paint não encontrado')
APP.write_text(app, encoding='utf-8')

for p in (REN, APP):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')