# -*- coding: utf-8 -*-
"""Alt+I no master V2: idempotente + colisão excluindo o próprio master."""
import re, shutil, subprocess, sys, time
from pathlib import Path

HERE   = Path(__file__).resolve().parent
MASTER = HERE / "100_keymap_manager.lua"
STRUCT = HERE / "test_orn_panel_structure.py"
LUA_DIR = Path(r"C:\Users\Victor Alexandre\Documents\doxoade_proj\doxoade\venv\Scripts\lua_runtime")
TARGET = "doxoade:toggle-orn-panel"

# [1] colisão: outros templates (master excluído — é lá que ele deve viver)
hits = [f.name for f in sorted(HERE.glob("*.lua"))
        if f.name != MASTER.name
        and ('"alt+i"' in f.read_text(encoding="utf-8", errors="replace")
             or "'alt+i'" in f.read_text(encoding="utf-8", errors="replace"))]
if hits:
    print(f"[1] ❌ alt+i usado fora do master em: {hits}")
    sys.exit(1)
print("[1] nenhum outro template usa alt+i")

src = MASTER.read_text(encoding="utf-8")
m = re.search(r'\[\s*"alt\+i"\s*\]\s*=\s*"([^"]+)"', src)
if m:
    if m.group(1).strip() == TARGET:
        print(f"[2] alt+i já registrado → {TARGET} (idempotente)")
    else:
        print(f"[2] ❌ alt+i aponta para outro comando: {m.group(1)} — resolver manual")
        sys.exit(1)
else:
    lines = src.splitlines(keepends=True)
    idx = next((i for i, ln in enumerate(lines)
                if "doxoade:toggle-open-editors-dock" in ln and ln.lstrip().startswith("[")), None)
    if idx is None:
        print("[2] ❌ âncora não encontrada")
        sys.exit(1)
    indent = lines[idx][: len(lines[idx]) - len(lines[idx].lstrip())]
    lines.insert(idx + 1, f'{indent}["alt+i"]              = "{TARGET}",\n')
    bak = HERE / f"_altI_{time.strftime('%Y%m%d_%H%M%S')}_100.bak"
    shutil.copy2(MASTER, bak)
    MASTER.write_text("".join(lines), encoding="utf-8")
    print(f"[2] alt+i inserido | backup: {bak.name}")

r1 = subprocess.run([str(LUA_DIR / "luac54.exe"), "-p", str(MASTER)],
                    capture_output=True, text=True)
print(f"[3] sintaxe master: {'OK' if r1.returncode == 0 else r1.stderr}")

s = STRUCT.read_text(encoding="utf-8")
if "alt+i registrado no master" not in s:
    i = s.find('check("teclas locais gateadas por predicate"')
    if i > 0:
        eol = s.find("\n", i)
        add = ('\n    _master = Path(__file__).resolve().parent / "100_keymap_manager.lua"\n'
               '    _msrc = _master.read_text(encoding="utf-8") if _master.exists() else ""\n'
               '    check("alt+i registrado no master",\n'
               '          \'["alt+i"]\' in _msrc and "doxoade:toggle-orn-panel" in _msrc)')
        STRUCT.write_text(s[:eol] + add + s[eol:], encoding="utf-8")
        print("[4] teste estrutural atualizado (22 checks)")
    else:
        print("[4] ⚠ âncora do teste não encontrada — pulei")
else:
    print("[4] teste estrutural já cobre alt+i")

print("✅ PRONTO" if r1.returncode == 0 else "❌ falha de sintaxe")
sys.exit(0 if r1.returncode == 0 else 1)