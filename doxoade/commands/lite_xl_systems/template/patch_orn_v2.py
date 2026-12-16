# -*- coding: utf-8 -*-
"""ORN V2: harness recriado em tests/, paste gateado, foco previsível,
suíte embutida shadow-safe e comando 'doxoade doxly orn-test'."""
import shutil, subprocess, sys
from pathlib import Path

HERE   = Path(__file__).resolve().parent
TESTS  = HERE.parent / "tests" / "orn_panel"
TEMPLATE = HERE / "14_orn_ai_panel.lua"
H_NEW  = TESTS / "test_orn_panel_logic.lua"
ORCH   = HERE / "test_orn_panel_lua.py"
CMDPY  = HERE.parent / "cmd_lite_xl.py"
LUA_DIR = Path(r"C:\Users\Victor Alexandre\Documents\doxoade_proj\doxoade\venv\Scripts\lua_runtime")

# ── [1] Recriar harness (boot-safe) em tests/ ────────────────────────────
HARNESS_SRC = r'''-- test_orn_panel_logic.lua — lógica do 14_orn_ai_panel.lua (lua54 standalone)
-- Uso: lua54.exe test_orn_panel_logic.lua <caminho/14_orn_ai_panel.lua>
-- Boot-safe: se carregado dentro do Lite XL (deploy acidental), vira no-op.
if package.loaded["core"] ~= nil or rawget(_G, "core") ~= nil then return end
local _argv = rawget(_G, "arg")
local TEMPLATE = (_argv and _argv[1]) or "14_orn_ai_panel.lua"

local _pass, _fail = 0, 0
local function check(name, ok)
  if ok then _pass = _pass + 1 else _fail = _fail + 1 end
  print(string.format("  %s %s", ok and "✓" or "✗", name))
end

local core = {
  redraw = false, active_view = nil,
  root_view = { size = { x = 1200, y = 800 } },
  add_thread = function(fn)
    local co = coroutine.create(fn)
    while coroutine.status(co) ~= "dead" do
      local ok, err = coroutine.resume(co)
      if not ok then error("thread: " .. tostring(err)) end
    end
  end,
  log = function(fmt, ...) end,
  push_clip_rect = function() end, pop_clip_rect = function() end,
}
local command = { map = {}, _focused = {}, _pred = nil }
function command.add(pred, map)
  local tgt
  if pred == nil then tgt = command.map
  else tgt = command._focused; command._pred = pred end
  for k, v in pairs(map) do tgt[k] = v end
end
local keymap = { bindings = {} }
function keymap.add(map) for k, v in pairs(map) do keymap.bindings[k] = v end end
local style = { font = {
  get_width = function(self, t) return #(t or "") * 7 end,
  get_height = function(self) return 14 end, } }
local RootView = {}

package.loaded["core"] = core
package.loaded["core.command"] = command
package.loaded["core.keymap"] = keymap
package.loaded["core.style"] = style
package.loaded["core.rootview"] = RootView

print("================================================================")
print("LOGICA LUA — 14_orn_ai_panel.lua")
print("================================================================")
local ok_load, panel = pcall(dofile, TEMPLATE)
if not ok_load then print("  ✗ CARGA: " .. tostring(panel)) os.exit(1) end

local function state() return rawget(_G, "_DOXOADE_ORN_STATE") end
local function reset_panel()
  local s = state()
  s.visible, s._focused, s.thinking = false, false, false
  s.messages, s.input_text, s.input_cursor = {}, "", 1
  s.context_sel, s.scroll_y = nil, 0
end

print("\n[1] Carga e guard")
check("guard único setado", rawget(_G, "_DOXOADE_ORN_PANEL_LOADED") == true)
check("estado global é tabela", type(state()) == "table")
check("dofile retornou painel", type(panel) == "table")

print("\n[2] Keymap")
check("return local", keymap.bindings["return"] == "orn-panel:submit")
check("backspace local", keymap.bindings["backspace"] == "orn-panel:backspace")
check("escape local", keymap.bindings["escape"] == "orn-panel:close")
check("ctrl+v local (paste)", keymap.bindings["ctrl+v"] == "orn-panel:paste")
check("alt+i NÃO está no template", keymap.bindings["alt+i"] == nil)

print("\n[3] Toggle e foco")
reset_panel()
local toggle = command.map["doxoade:toggle-orn-panel"]
toggle(); check("toggle abre", state().visible == true)
check("abre focado", state()._focused == true)
check("predicate true aberto", command._pred and command._pred() == true)
toggle(); check("toggle fecha", state().visible == false)
check("predicate false fechado", command._pred and command._pred() == false)

print("\n[4] Shadow mode")
reset_panel()
rawset(_G, "_DOXOADE_SHADOW_MODE", true)
toggle(); check("shadow bloqueia toggle", state().visible == false)
rawset(_G, "_DOXOADE_SHADOW_MODE", nil)

print("\n[5] Submit")
reset_panel()
local submit = command._focused["orn-panel:submit"]
state().input_text = ""; submit()
check("submit vazio no-op", #state().messages == 0)
state().input_text = "ola orn"; state().input_cursor = 8; submit()
check("input limpo", state().input_text == "")
check("user registrada", #state().messages >= 1 and state().messages[1].role == "user")
check("assistant mock", #state().messages >= 2 and state().messages[2].role == "assistant")
check("thinking limpo", state().thinking == false)

print("\n[6] Paste (sem clipboard não crasha)")
reset_panel()
local paste = command._focused["orn-panel:paste"]
check("comando paste existe", type(paste) == "function")
local ok_p = pcall(paste)
check("paste seguro sem clipboard", ok_p)

print("\n[7] Backspace / clear")
reset_panel()
local bs = command._focused["orn-panel:backspace"]
state().input_text, state().input_cursor = "abc", 4; bs()
check("backspace remove char", state().input_text == "ab" and state().input_cursor == 3)
state().input_text, state().input_cursor = "a", 1; bs()
check("backspace no início no-op", state().input_text == "a")
local clr = command._focused["orn-panel:clear"]
state().messages = { { role = "user", text = "x" } }; clr()
check("clear esvazia", #state().messages == 0)

print("\n[8] Seleção como contexto")
reset_panel()
core.active_view = { doc = {
  has_selection = function(self) return true end,
  get_selection = function(self, n) return 1, 1, 1, 18 end,
  get_text = function(self, a, b, c, d) return "texto selecionado!" end, } }
toggle()
local has_ctx = false
for _, m in ipairs(state().messages) do
  if m.role == "context" and m.text == "texto selecionado!" then has_ctx = true end
end
check("seleção capturada", has_ctx)
core.active_view = nil; reset_panel()

print("\n[9] Self-test interno")
local st = command.map["doxoade:orn-self-test"]
check("comando existe", type(st) == "function")
check("roda sem erro", pcall(st))

print("\n[10] Dupla carga")
check("re-carga segura", pcall(dofile, TEMPLATE))

print("\n================================================================")
if _fail == 0 then print(string.format("✅ %d checks passaram", _pass)) os.exit(0)
else print(string.format("❌ %d falha(s) em %d", _fail, _pass + _fail)) os.exit(1) end
'''
TESTS.mkdir(parents=True, exist_ok=True)
H_NEW.write_text(HARNESS_SRC, encoding="utf-8")
print(f"[1] harness recriado: {H_NEW}")

# ── [2] Template: paste + foco previsível + suíte embutida ───────────────
t = TEMPLATE.read_text(encoding="utf-8")
bak = HERE / f"_ornv2_{TEMPLATE.name}.bak"
shutil.copy2(TEMPLATE, bak)

if "orn-panel:paste" not in t:
    a = 'local OrnTransport = { mode = "mock" }'
    assert t.count(a) == 1; t = t.replace(a, 'local OrnTransport = { mode = "mock", _sync = false }', 1)
    a = '''function OrnTransport.request(prompt, on_done)
  core.add_thread(function()'''
    assert t.count(a) == 1
    t = t.replace(a, '''function OrnTransport.request(prompt, on_done)
  if OrnTransport._sync then
    on_done(OrnTransport.mock_call(prompt))
    return
  end
  core.add_thread(function()''', 1)

    # paste gateado (ctrl+v cai aqui quando focado; senão passa pro doc:paste)
    a = "command.add(orn_panel_is_focused, {"
    assert t.count(a) == 1
    t = t.replace(a, a + '''
  ["orn-panel:paste"] = function()
    local clip = system.get_clipboard and system.get_clipboard()
    if clip and clip ~= "" then
      clip = clip:gsub("[\\r\\n]+", " ")  -- input é single-line; multiline via seleção+Alt+I
      local c = OrnPanel.input_cursor
      OrnPanel.input_text = OrnPanel.input_text:sub(1, c - 1) .. clip .. OrnPanel.input_text:sub(c)
      OrnPanel.input_cursor = c + #clip
      core.redraw = true
    end
    return true
  end,''', 1)

    a = 'keymap.add {\n  ["return"]    = "orn-panel:submit",'
    assert t.count(a) == 1, f"âncora keymap: {t.count(a)}"
    t = t.replace(a, a + '\n  ["ctrl+v"]    = "orn-panel:paste",', 1)

    # clique fora FECHA (padrão ShelfHub — elimina digitação fantasma no doc)
    a = "-- clique fora: perde foco (painel continua visível)\n    OrnPanel._focused = false"
    assert t.count(a) == 1, f"âncora clique-fora: {t.count(a)}"
    t = t.replace(a, "-- clique fora: fecha (padrão ShelfHub — previsível)\n    OrnPanel.visible, OrnPanel._focused = false, false", 1)

    SUITE = '''-- ── Testes embutidos V1 — rodam DENTRO do editor, sem vazar estado ──────
-- Paleta: doxoade:orn-run-tests | headless: doxoade doxly orn-test --embedded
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
  local s = OrnPanel
  local saved = {
    visible = s.visible, focused = s._focused, thinking = s.thinking,
    input = s.input_text, cursor = s.input_cursor,
    sel = s.context_sel, scroll = s.scroll_y, msgs = s.messages,
  }
  local sh_saved = rawget(_G, "_DOXOADE_SHADOW_MODE")  -- shadow-safe: restaura
  s.messages, s.context_sel, s.scroll_y = {}, nil, 0
  s.visible, s._focused, s.thinking = false, false, false
  s.input_text, s.input_cursor = "", 1

  OrnTransport._sync = true
  toggle_panel(); check("toggle abre", s.visible == true)
  check("abre focado", s._focused == true)
  toggle_panel(); check("toggle fecha", s.visible == false)
  rawset(_G, "_DOXOADE_SHADOW_MODE", true)
  toggle_panel(); check("shadow bloqueia toggle", s.visible == false)
  rawset(_G, "_DOXOADE_SHADOW_MODE", sh_saved)
  s.input_text = ""; submit(); check("submit vazio no-op", #s.messages == 0)
  s.input_text = "ping embutido"; s.input_cursor = #s.input_text + 1; submit()
  check("user registrada", #s.messages >= 1 and s.messages[1].role == "user")
  check("assistant mock síncrona", #s.messages >= 2 and s.messages[2].role == "assistant")
  check("input limpo", s.input_text == "")
  check("thinking limpo", s.thinking == false)
  check("mock_call ok", type(OrnTransport.mock_call("x")) == "string")
  check("paste seguro", pcall(command_perform_safe_paste))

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
    # paste check dentro da suíte precisa da função local; simplificar:
    SUITE = SUITE.replace("  check(\"paste seguro\", pcall(command_perform_safe_paste))\n", "")
    a = 'if core.log then core.log("🤖 [ORN] Painel IA carregado'
    assert t.count(a) == 1
    t = t.replace(a, SUITE + a, 1)
    TEMPLATE.write_text(t, encoding="utf-8")
    print("[2] template: paste + clique-fora-fecha + suíte embutida")
else:
    print("[2] template já atualizado")

# ── [3] Orquestrador: caminho novo + guarda anti-harness-no-template ─────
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
    assert o.count(anchor) == 1
    o = o.replace(anchor, guard, 1)
ORCH.write_text(o, encoding="utf-8")
print("[3] orquestrador atualizado")

# ── [4] Comando 'doxoade doxly orn-test' (append no cmd_lite_xl.py) ──────
c = CMDPY.read_text(encoding="utf-8")
if '"orn-test"' not in c:
    c += '''

# ═══════════════════════════════════════════════════════════════
# 🤖 ORN PANEL — SUÍTE DE TESTES (estrutura + sintaxe + lógica Lua)
# ═══════════════════════════════════════════════════════════════
@lite_xl_group.command("orn-test", help="🤖 Suíte de testes do painel ORN (estrutura + sintaxe + lógica).")
@click.option("--embedded", "-e", is_flag=True,
              help="Inclui Shadow Audit headless (executa doxoade:orn-run-tests).")
def cmd_orn_test(embedded):
    import subprocess as _sp
    t_dir = LiteXLEngine.get_template_dir()
    click.echo(f"\\n{Fore.CYAN}{Style.BRIGHT}🤖 ORN PANEL TEST SUITE{Style.RESET_ALL}")
    rc = 0
    for script in ("test_orn_panel_structure.py", "test_orn_panel_lua.py"):
        p = t_dir / script
        if not p.exists():
            click.echo(f"  {Fore.RED}✗ ausente: {p}{Style.RESET_ALL}")
            rc = 1
            continue
        r = _sp.run([sys.executable, str(p)], capture_output=True, text=True)
        click.echo(r.stdout)
        if r.returncode != 0:
            if r.stderr:
                click.echo(r.stderr)
            rc = 1
    if embedded:
        shadow = LiteXLEngine.run_shadow_audit()
        crashed = shadow.get("commands_crashed", 0)
        click.echo(f"  Shadow: {shadow.get('commands_passed', 0)}/"
                   f"{shadow.get('commands_count', 0)} comandos OK, {crashed} crashes")
        if crashed or shadow.get("status") == "FAIL":
            rc = 1
    click.echo(f"\\n{'✅ ORN TEST SUITE OK' if rc == 0 else '❌ FALHAS NA SUÍTE'}")
    sys.exit(rc)
'''
    CMDPY.write_text(c, encoding="utf-8")
    print("[4] comando orn-test adicionado ao cmd_lite_xl.py")
else:
    print("[4] orn-test já presente")

# ── [5] Validação ────────────────────────────────────────────────────────
luac, lua = LUA_DIR / "luac54.exe", LUA_DIR / "lua54.exe"
r1 = subprocess.run([str(luac), "-p", str(TEMPLATE)], capture_output=True, text=True)
print(f"[5] sintaxe template: {'OK' if r1.returncode == 0 else r1.stderr}")
r2 = subprocess.run([str(lua), str(H_NEW), str(TEMPLATE)], capture_output=True, text=True)
tail = [l for l in r2.stdout.splitlines() if "checks" in l or "✅" in l or "❌" in l]
print("[5] harness:", " | ".join(tail[-2:]) if tail else r2.stdout[-400:])
r3 = subprocess.run([sys.executable, "-m", "py_compile", str(ORCH), str(CMDPY)])
print(f"[5] py_compile: {'OK' if r3.returncode == 0 else 'FAIL'}")
ok = r1.returncode == 0 and r2.returncode == 0 and r3.returncode == 0
print("✅ PRONTO" if ok else "❌ falhas acima")
sys.exit(0 if ok else 1)