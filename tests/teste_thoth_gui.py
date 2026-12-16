# tests/teste_thoth_gui.py
from doxoade.tools.benzaiten_gui.core import BenzaitenWindow
from pathlib import Path

win = BenzaitenWindow("Thotharchive", 1280, 820, mode="web")
html = Path("doxoade/tools/benzaiten_gui/frontend/thoth_gui.html").read_text(encoding="utf-8")

@win.on_ready
def _pronto():
    win.load_html(html)

win.run()