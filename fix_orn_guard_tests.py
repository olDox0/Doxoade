# -*- coding: utf-8 -*-
"""Fix: guarda offline não pode bloquear testes de UI (harness + suíte embutida)."""
import subprocess, sys
from pathlib import Path

DOX = Path(r"C:\Users\Victor Alexandre\Documents\doxoade_proj")
TPL = DOX / "doxoade" / "doxoade" / "commands" / "lite_xl_systems" / "template" / "14_orn_ai_panel.lua"
H   = TPL.parent.parent / "tests" / "orn_panel" / "test_orn_panel_logic.lua"
LUA = DOX / "doxoade" / "venv" / "Scripts" / "lua_runtime"

# ── harness: pin status online junto com _sync ────────────────────────────
h = H.read_text(encoding="utf-8")
a1 = 'local _T = rawget(_G, "_ORN_TRANSPORT"); if _T then _T._sync = true end'
if a1 in h and "_T.status" not in h:
    h = h.replace(a1, a1.replace("end", "end; if _T then _T.status = \"online\" end"), 1)
    H.write_text(h, encoding="utf-8")
    print("[1] harness: status pinado em online")
else:
    print("[1] harness já ok ou âncora ausente")

# ── suíte embutida: salva/pina status durante os testes ───────────────────
t = TPL.read_text(encoding="utf-8")
a2 = "OrnTransport._sync = true"
a3 = "OrnTransport._sync = false"
if "_st_saved" not in t:
    assert t.count(a2) == 1, f"âncora suite sync: {t.count(a2)}"
    assert t.count(a3) == 1, f"âncora suite restore: {t.count(a3)}"
    t = t.replace(a2, 'local _st_saved = OrnTransport.status\n  OrnTransport.status = "online"\n  ' + a2, 1)
    t = t.replace(a3, a3 + "\n  OrnTransport.status = _st_saved", 1)
    TPL.write_text(t, encoding="utf-8")
    print("[2] suíte embutida: status isolado")
else:
    print("[2] suíte já ok")

r1 = subprocess.run([str(LUA / "luac54.exe"), "-p", str(TPL)], capture_output=True, text=True)
print(f"[3] sintaxe: {'OK' if r1.returncode == 0 else r1.stderr}")
r2 = subprocess.run([str(LUA / "lua54.exe"), str(H), str(TPL)], capture_output=True, text=True)
print(r2.stdout[-1200:])
if r2.stderr:
    print("[3] stderr:", r2.stderr[-400:])
ok = r1.returncode == 0 and r2.returncode == 0
print("✅ 28/28" if ok else "❌ ainda falha — mande o output completo")
sys.exit(0 if ok else 1)