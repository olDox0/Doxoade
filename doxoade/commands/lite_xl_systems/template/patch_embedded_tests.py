# -*- coding: utf-8 -*-
"""Testes embutidos ORN V1: harness fora do template + suíte no editor."""
import shutil, subprocess, sys
from pathlib import Path

HERE     = Path(__file__).resolve().parent
TESTS    = HERE.parent / "tests" / "orn_panel"
TEMPLATE = HERE / "14_orn_ai_panel.lua"
H_OLD    = HERE / "test_orn_panel_logic.lua"
H_NEW    = TESTS / "test_orn_panel_logic.lua"
ORCH     = HERE / "test_orn_panel_lua.py"
LUA_DIR  = Path(r"C:\Users\Victor Alexandre\Documents\doxoade_proj\doxoade\venv\Scripts\lua_runtime")

# ── [1] Mover harness para fora de template/ ────────────────────────────
if H_OLD.exists():
    TESTS.mkdir(parents=True, exist_ok=True)
    shutil.move(str(H_OLD), str(H_NEW))
    print(f"[1] harness movido → {H_NEW}")
elif H_NEW.exists():
    print("[1] harness já fora do template")
else:
    print("[1] ❌ harness não encontrado")
    sys.exit(1)

# ── [2] Blindar harness (boot-safe + arg seguro) ─────────────────────────
src = H_NEW.read_text(encoding="utf-8")
if 'package.loaded["core"]' not in src:
    old = 'local TEMPLATE = arg and arg[1] or "14_orn_ai_panel.lua"'
    new = ('-- Boot-safe: se carregado dentro do Lite XL (deploy acidental), no-op.\n'
           'if package.loaded["core"] ~= nil or rawget(_G, "core") ~= nil then return end\n'
           'local _argv = rawget(_G, "arg")\n'
           'local TEMPLATE = (_argv and _argv[1]) or "14_orn_ai_panel.lua"')
    assert src.count(old) == 1, f"âncora arg: {src.count(old)}"
    H_NEW.write_text(src.replace(old, new, 1), encoding="utf-8")
    print("[2] harness blindado")
else:
    print("[2] harness já blindado")

# ── [3] Injetar suíte embutida no template ───────────────────────────────
t = TEMPLATE.read_text(encoding="utf-8")
if "orn_run_embedded_tests" not in t:
    a1 = 'local OrnTransport = { mode = "mock" }'
    assert t.count(a1) == 1, f"âncora OrnTransport: {t.count(a1)}"
    t = t.replace(a1, 'local OrnTransport = { mode = "mock", _sync = false }', 1)

    a2 = '''function OrnTransport.request(prompt, on_done)
  core.add_thread(function()'''
    assert t.count(a2) == 1, f"âncora request: {t.count(a2)}"
    t = t.replace(a2, '''function OrnTransport.request(prompt, on_done)
  if OrnTransport._sync then
    on_done(OrnTransport.mock_call(prompt))
    return
  end
  core.add_thread(function()''', 1)

    SUITE = '''-- ── Testes embutidos V1 — rodam DENTRO do editor, sem vazar estado ──────
-- Paleta: doxoade:orn-run-tests
-- Contrato: ~/.doxoade/diagnostics/orn_selftest.json
local function _orn_write_test_contract(results)
  if _shadow_guard() then return false end
  return pcall(function()
    local home = os.getenv("USERPROFILE") or os.getenv("HOME") or "."
    local sep = PATHSEP or "/"
    local path = home .. sep .. ".doxoade" .. sep .. "diagnostics" .. sep .. "orn_selftest.json"
    local items = {}
    for _, it in ipairs(results.items) do
      table.insert(items, string.format('{"name":"%s","ok":%s}',
        it.name:gsub('"', "'"), it.ok and "true" or "false"))
    end
    local f = io.open(path, "w")
    if f then
      f:write(string.format('{"ts":%d,"pass":%d,"fail":%d,"items":[%s]}',
        os.time(), results.pass, results.fail, table.concat(items, ",")))
      f:close()
    end
  end)
end

local function orn_run_embedded_tests()
  local results = { pass = 0, fail = 0, items = {} }
  local function check(name, ok)
    ok = (ok == true)
    if ok then results.pass = results.pass + 1 else results.fail = results.fail + 1 end
    table.insert(results.items, { name = name, ok = ok })
    if not ok then core.log("[ORN-TEST] ✗ FAIL: " .. name) end
  end

  -- snapshot: testes não podem vazar estado para o usuário
  local s = OrnPanel
  local saved = {
    visible = s.visible, focused = s._focused, thinking = s.thinking,
    input = s.input_text, cursor = s.input_cursor,
    sel = s.context_sel, scroll = s.scroll_y, msgs = s.messages,
  }
  s.messages, s.context_sel, s.scroll_y = {}, nil, 0
  s.visible, s._focused, s.thinking = false, false, false
  s.input_text, s.input_cursor = "", 1

  OrnTransport._sync = true   -- determinístico: sem thread/yield

  toggle_panel()
  check("toggle abre", s.visible == true)
  check("abre focado", s._focused == true)
  toggle_panel()
  check("toggle fecha", s.visible == false)

  rawset(_G, "_DOXOADE_SHADOW_MODE", true)
  toggle_panel()
  check("shadow bloqueia toggle", s.visible == false)
  rawset(_G, "_DOXOADE_SHADOW_MODE", nil)

  s.input_text = ""
  submit()
  check("submit vazio no-op", #s.messages == 0)
  s.input_text = "ping embutido"
  s.input_cursor = #s.input_text + 1
  submit()
  check("user registrada", #s.messages >= 1 and s.messages[1].role == "user")
  check("assistant mock síncrona", #s.messages >= 2 and s.messages[2].role == "assistant")
  check("input limpo pós-submit", s.input_text == "")
  check("thinking limpo", s.thinking == false)
  check("mock_call ok", type(OrnTransport.mock_call("x")) == "string")

  OrnTransport._sync = false
  s.visible, s._focused, s.thinking = saved.visible, saved.focused, saved.thinking
  s.input_text, s.input_cursor = saved.input, saved.cursor
  s.context_sel, s.scroll_y, s.messages = saved.sel, saved.scroll, saved.msgs

  _orn_write_test_contract(results)
  return results
end

command.add(nil, {
  ["doxoade:orn-run-tests"] = function()
    local r = orn_run_embedded_tests()
    core.log(string.format("🤖 [ORN-TEST] Suíte embutida: %d PASS / %d FAIL", r.pass, r.fail))
  end,
})

'''
    a3 = 'if core.log then core.log("🤖 [ORN] Painel IA carregado'
    assert t.count(a3) == 1, f"âncora log final: {t.count(a3)}"
    t = t.replace(a3, SUITE + a3, 1)
    TEMPLATE.write_text(t, encoding="utf-8")
    print("[3] suíte embutida injetada (doxoade:orn-run-tests)")
else:
    print("[3] suíte já presente")

# ── [4] Orquestrador: novo caminho + guarda de regressão ─────────────────
o = ORCH.read_text(encoding="utf-8")
old_h = 'HARNESS  = HERE / "test_orn_panel_logic.lua"'
new_h = 'HARNESS  = HERE.parent / "tests" / "orn_panel" / "test_orn_panel_logic.lua"'
if old_h in o:
    o = o.replace(old_h, new_h, 1)
anchor = "    if not TEMPLATE.exists():"
guard = ('    stray = sorted(TEMPLATE.parent.glob("test_*_logic.lua"))\n'
         '    if stray:\n'
         '        print(f"❌ harness dentro de template/ (quebra deploy): {stray}")\n'
         '        return 1\n'
         '    if not TEMPLATE.exists():')
if "stray" not in o:
    assert o.count(anchor) == 1, f"âncora orchestrator: {o.count(anchor)}"
    o = o.replace(anchor, guard, 1)
    ORCH.write_text(o, encoding="utf-8")
    print("[4] orquestrador atualizado + guarda anti-harness-no-template")
else:
    print("[4] orquestrador já atualizado")

# ── [5] Validação ────────────────────────────────────────────────────────
luac, lua = LUA_DIR / "luac54.exe", LUA_DIR / "lua54.exe"
r1 = subprocess.run([str(luac), "-p", str(TEMPLATE)], capture_output=True, text=True)
print(f"[5] sintaxe template: {'OK' if r1.returncode == 0 else r1.stderr}")
r2 = subprocess.run([str(lua), str(H_NEW), str(TEMPLATE)], capture_output=True, text=True)
tail = [l for l in r2.stdout.splitlines() if "checks" in l or "✅" in l or "❌" in l]
print("[5] harness standalone:", " | ".join(tail[-2:]) if tail else r2.stdout[-300:])
r3 = subprocess.run([sys.executable, "-m", "py_compile", str(ORCH)])
print(f"[5] py_compile orquestrador: {'OK' if r3.returncode == 0 else 'FAIL'}")
ok = r1.returncode == 0 and r2.returncode == 0 and r3.returncode == 0
print("✅ PRONTO" if ok else "❌ falhas acima")
sys.exit(0 if ok else 1)