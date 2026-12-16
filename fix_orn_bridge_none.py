# -*- coding: utf-8 -*-
"""Bridge: query=None / chaves inesperadas / vazio => ERROR explícito (nunca 'None')."""
import subprocess, sys
from pathlib import Path

B = Path(r"C:\Users\Victor Alexandre\Documents\ORN_proj\scripts\orn_panel_bridge.py")
src = B.read_text(encoding="utf-8")

OLD = '''        res = server_client.query(prompt, **kw)
        text = res.get("text") if isinstance(res, dict) else str(res)
        Path(a.resp).write_text(text or "", encoding="utf-8")'''

NEW = '''        res = server_client.query(prompt, **kw)
        if res is None:
            Path(a.resp).write_text(
                "ERROR: query=None (servidor offline ou timeout)", encoding="utf-8")
            return 0
        if isinstance(res, dict):
            text = res.get("text")
            if text is None:
                text = ("ERROR: chaves inesperadas: "
                        + ",".join(sorted(res.keys()))[:200])
        else:
            text = str(res)
        if not text:
            text = "ERROR: resposta vazia do servidor"
        Path(a.resp).write_text(text, encoding="utf-8")'''

if "query=None" in src:
    print("[1] bridge já corrigida")
else:
    assert src.count(OLD) == 1, f"âncora: {src.count(OLD)}"
    B.write_text(src.replace(OLD, NEW, 1), encoding="utf-8")
    print("[1] bridge corrigida")

r = subprocess.run([sys.executable, "-m", "py_compile", str(B)])
print(f"[2] py_compile: {'OK' if r.returncode == 0 else 'FAIL'}")
sys.exit(r.returncode)