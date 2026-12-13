# -*- coding: utf-8 -*-
"""Registra Alt+I no 100_keymap_manager.lua (única autoridade de atalhos)."""
import re, shutil, subprocess, sys, time
from pathlib import Path

HERE   = Path(__file__).resolve().parent
MASTER = HERE / "100_keymap_manager.lua"
STRUCT = HERE / "test_orn_panel_structure.py"
LUA_DIR = Path(r"C:\Users\Victor Alexandre\Documents\doxoade_proj\doxoade\venv\Scripts\lua_runtime")

# ── [1] varredura de colisão em TODOS os templates ───────────────────────
hits = []
for f in sorted(HERE.glob("*.lua")):
    txt = f.read_text(encoding="utf-8", errors="replace")
    if '"alt+i"' in txt or "'alt+i'" in txt:
        hits.append(f.name)
if hits:
    print(f"[1] ❌ alt+i já usado em: {hits} — abortando")
    sys.exit(1)
print("[1] alt+i livre em todos os templates")

src = MASTER.read_text(encoding="utf-8")

# ── [2] idempotência ─────────────────────────────────────────────────────
if re.search(r'\[\s*"alt\+i"\s*\]', src):
    print("[2] alt+i já registrado no master — nada a fazer")
else:
    # ── [3] inserção cirúrgica na seção Ferramentas & Docks ──────────────
    lines = src.splitlines(keepends=True)
    idx = None
    for i, ln in enumerate(lines):
        if "doxoade:toggle-open-editors-dock" in ln and ln.lstrip().startswith("["):
            idx = i
            break
    if idx is None:
        print("[3] ❌ âncora 'toggle-open-editors-dock' não encontrada")
        sys.exit(1)
    indent = lines[idx][: len(lines[idx]) - len(lines[idx].lstrip())]
    lines.insert(idx + 1, f'{indent}["alt+i"]              = "doxoade:toggle-orn-panel",\n')
    bak = HERE / f"_altI_{time.strftime('%Y%m%d_%H%M%S')}_100.bak"
    shutil.copy2(MASTER, bak)
    MASTER.write_text("".join(lines), encoding="utf-8")
    print(f"[3] alt+i inserido após linha {idx + 1} | backup: {bak.name}")

# ── [4] sintaxe do master ────────────────────────────────────────────────
r1 = subprocess.run([str(LUA_DIR / "luac54.exe"), "-p", str(MASTER)],
                    capture_output=True, text=True)
print(f"[4] sintaxe master: {'OK' if r1.returncode == 0 else r1.stderr}")

# ── [5] teste estrutural passa a exigir alt+i no master ──────────────────
s = STRUCT.read_text(encoding="utf-8")
anchor = 'check("teclas locais gateadas por predicate"'
if "alt+i registrado no master" not in s:
    i = s.find(anchor)
    assert i > 0, "âncora do teste estrutural não encontrada"
    eol = s.find("\n", i)
    add = (
        '\n    _master = Path(__file__).resolve().parent / "100_keymap_manager.lua"\n'
        '    _msrc = _master.read_text(encoding="utf-8") if _master.exists() else ""\n'
        '    check("alt+i registrado no master",\n'
        '          \'["alt+i"]\' in _msrc and "doxoade:toggle-orn-panel" in _msrc)'
    )
    STRUCT.write_text(s[:eol] + add + s[eol:], encoding="utf-8")
    print("[5] teste estrutural atualizado (exige alt+i no master)")
else:
    print("[5] teste estrutural já cobre alt+i")

ok = r1.returncode == 0
print("✅ PRONTO" if ok else "❌ falha")
sys.exit(0 if ok else 1)