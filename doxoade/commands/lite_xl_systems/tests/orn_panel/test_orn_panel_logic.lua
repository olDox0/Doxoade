-- test_orn_panel_logic.lua — lógica do 14_orn_ai_panel.lua (lua54 standalone)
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
rawset(_G, "_ORN_TEST_MODE", true)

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
local _T = rawget(_G, "_ORN_TRANSPORT"); if _T then _T._sync = true end; if _T then _T.status = "online" end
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
