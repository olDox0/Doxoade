# fix_softclub_v22.py — uso: python fix_softclub_v22.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
REN, APP = SC / 'renderer.py', SC / 'notes_app.py'

# ── 1) renderer: request_repaint DELEGA p/ o caminho safe (PostMessage) ──
ren = REN.read_text(encoding='utf-8')
OLD = ("    def request_repaint(self):\n"
       "        try:\n"
       "            self.lib.dxgui_request_repaint()\n"
       "        except AttributeError:\n"
       "            pass\n")
NEW = ("    def request_repaint(self):\n"
       "        # v22: SEMPRE via PostMessage (thread-safe). Worker/animator\n"
       "        # nunca chamam a DLL => sem race, sem no-op de thread estranha.\n"
       "        self.request_repaint_safe()\n")
if OLD in ren:
    ren = ren.replace(OLD, NEW, 1)
    print('✔ renderer: request_repaint → request_repaint_safe (delegação)')
else:
    print('⚠ anchor request_repaint não encontrado no renderer')
REN.write_text(ren, encoding='utf-8')

# ── 2) notes_app: call sites explícitos no fn safe (cinturão duplo) ──
app = APP.read_text(encoding='utf-8')
app, n1 = re.subn(r"set_repaint_fn\(r\.request_repaint\)",
                  "set_repaint_fn(r.request_repaint_safe)", app, count=1)
app, n2 = re.subn(r"repaint_fn=r\.request_repaint\)",
                  "repaint_fn=r.request_repaint_safe)", app, count=1)
APP.write_text(app, encoding='utf-8')
print(f'✔ notes_app: set_repaint_fn={n1} | process_async={n2} (safe)')

for p in (REN, APP):
    ast.parse(p.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {p.name}')