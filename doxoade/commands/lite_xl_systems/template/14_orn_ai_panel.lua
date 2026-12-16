-- doxoade/commands/lite_xl_systems/template/14_orn_ai_panel.lua
--[[
🤖 ORN AI PANEL — Camada 1 (Protótipo com transporte MOCK)
Atalho Alt+I registrado no 100_keymap_manager.lua (autoridade única).
Padrões: guard único, estado global rawset, shadow guard, execução
não-bloqueante. Estrutura copiada do 19d_bottom_shelf_hub.lua.
]]
local core      = require "core"
local command   = require "core.command"
local keymap    = require "core.keymap"
local style     = require "core.style"
local RootView  = require "core.rootview"
local rencache  = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)
local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)

if rawget(_G, "_DOXOADE_ORN_PANEL_LOADED") then return end
rawset(_G, "_DOXOADE_ORN_PANEL_LOADED", true)

-- ── Renderizadores seguros (mesmo padrão do HUD/Shelf) ──────────────────────
local function draw_rect_safe(x, y, w, h, c)
  if type(c) ~= "table" or not c[1] then c = { 128, 128, 128, 255 } end
  if not c[4] then c[4] = 255 end
  if rencache and rencache.draw_rect then rencache.draw_rect(x, y, w, h, c)
  elseif native_renderer and native_renderer.draw_rect then native_renderer.draw_rect(x, y, w, h, c) end
end
local function draw_text_safe(font, text, x, y, c)
  if not font or not text or text == "" then return end
  if type(c) ~= "table" or not c[1] then c = { 255, 255, 255, 255 } end
  if not c[4] then c[4] = 255 end
  if rencache and rencache.draw_text then rencache.draw_text(font, text, x, y, c)
  elseif native_renderer and native_renderer.draw_text then native_renderer.draw_text(font, text, x, y, c) end
end

-- ── Estado global ────────────────────────────────────────────────────────────
local OrnPanel = {
  visible       = false,
  _focused      = false,
  thinking      = false,
  messages      = {},      -- { role="user"|"assistant"|"context", text=str }
  input_text    = "",
  input_cursor  = 1,
  context_sel   = nil,     -- seleção capturada no Alt+I
  scroll_y      = 0,
  hovered_close = false,
  card_rect     = nil,
  input_rect    = nil,
  close_rect    = nil,
}
rawset(_G, "_DOXOADE_ORN_STATE", OrnPanel)

-- ── Transporte MOCK (Camada 1). Camada 2 troca apenas este bloco. ───────────
local OrnTransport = { mode = "mock", _sync = false }

-- Síncrona — usada apenas pelo self-test.
function OrnTransport.mock_call(prompt)
  return "[MOCK] ORN recebeu (" .. #prompt .. " chars)"
end

-- Assíncrona — caminho real do painel. Nunca bloqueia o loop gráfico.
function OrnTransport.request(prompt, on_done)
  if OrnTransport._sync then
    on_done(OrnTransport.mock_call(prompt))
    return
  end
  core.add_thread(function()
    coroutine.yield(0.3)  -- simula latência
    on_done(OrnTransport.mock_call(prompt))
  end)
end

-- ── Helpers ──────────────────────────────────────────────────────────────────
local function capture_selection()
  local doc = core.active_view and core.active_view.doc
  if doc and doc.has_selection and doc:has_selection() then
    local l1, c1, l2, c2 = doc:get_selection(true)
    local ok, text = pcall(function() return doc:get_text(l1, c1, l2, c2) end)
    if ok and text and #text > 0 then return text end
  end
  return nil
end

local function orn_panel_is_focused()
  return OrnPanel.visible == true and OrnPanel._focused == true
end

local function _shadow_guard() return rawget(_G, "_DOXOADE_SHADOW_MODE") end

local function wrap_text(font, text, max_w)
  local lines, cur = {}, ""
  for raw_line in (text .. "\n"):gmatch("(.-)\n") do
    cur = ""
    for word in (raw_line .. " "):gmatch("(%S*)%s") do
      local test = cur == "" and word or cur .. " " .. word
      if font:get_width(test) > max_w and cur ~= "" then
        table.insert(lines, cur)
        cur = word
      else
        cur = test
      end
    end
    table.insert(lines, cur)
  end
  return lines
end

-- ── Ações principais ─────────────────────────────────────────────────────────
local function open_panel()
  OrnPanel.visible = true
  OrnPanel._focused = true
  local sel = capture_selection()
  if sel and #sel <= 8000 then
    OrnPanel.context_sel = sel
    table.insert(OrnPanel.messages, { role = "context", text = sel })
    core.log("🤖 [ORN] Seleção capturada como contexto (%d chars).", #sel)
  end
  core.redraw = true
end

local function toggle_panel()
  if _shadow_guard() then return end
  if OrnPanel.visible then
    OrnPanel.visible = false
    OrnPanel._focused = false
  else
    open_panel()
  end
  core.redraw = true
end

local function submit()
  if OrnPanel.thinking then return end
  local text = OrnPanel.input_text
  if text == "" then return end
  OrnPanel.input_text = ""
  OrnPanel.input_cursor = 1
  table.insert(OrnPanel.messages, { role = "user", text = text })
  OrnPanel.thinking = true
  core.redraw = true
  local full = text
  if OrnPanel.context_sel then
    full = "[CONTEXTO]\n" .. OrnPanel.context_sel .. "\n\n[PERGUNTA]\n" .. text
  end
  OrnTransport.request(full, 256, function(response, err)
    if err or not response then
      table.insert(OrnPanel.messages, { role = "assistant", text = "❌ " .. tostring(err or "resposta vazia") })
      OrnPanel.thinking = false
      core.redraw = true
      return
    end
    table.insert(OrnPanel.messages, { role = "assistant", text = response })
    OrnPanel.thinking = false
    OrnPanel.context_sel = nil   -- contexto é de uso único
    core.redraw = true
  end)
end

-- ── Desenho ──────────────────────────────────────────────────────────────────
local ROW_H = 22
local ROLE_COLORS = {
  user      = { 147, 197, 253, 255 },
  assistant = { 110, 231, 183, 255 },
  context   = { 180, 160, 120, 255 },
}
local ROLE_LABELS = { user = "VOCÊ", assistant = "ORN", context = "SELEÇÃO" }

local function draw_panel()
  if not OrnPanel.visible then return end
  local font = style.font
  local sw, sh = core.root_view.size.x, core.root_view.size.y
  local w = math.min(sw - 24, math.max(520, math.floor(sw * 0.55)))
  local h = math.min(sh - 24, math.max(400, math.floor(sh * 0.70)))
  local x = math.floor((sw - w) / 2)
  local y = math.floor((sh - h) / 2)
  OrnPanel.card_rect = { x = x, y = y, w = w, h = h }

  -- moldura
  draw_rect_safe(x - 2, y - 2, w + 4, h + 4, { 35, 35, 35, 255 })
  draw_rect_safe(x, y, w, h, { 12, 12, 14, 255 })
  draw_rect_safe(x, y, w, 2, { 56, 189, 248, 255 })
  draw_rect_safe(x, y + 2, w, 28, { 18, 18, 22, 255 })

  -- header
  draw_text_safe(font, "🤖 ORN AI", x + 10, y + 8, { 56, 189, 248, 255 })
  local status = OrnPanel.thinking and "pensando..." or ((OrnTransport.chip and OrnTransport.chip()) or ("transporte: " .. OrnTransport.mode))
  draw_text_safe(font, status, x + 100, y + 8, { 120, 120, 130, 255 })
  local cx = x + w - 30
  if OrnPanel.hovered_close then draw_rect_safe(cx, y + 4, 24, 22, { 220, 38, 38, 255 }) end
  draw_text_safe(font, "[X]", cx + 3, y + 8, { 200, 200, 200, 255 })
  OrnPanel.close_rect = { x = cx, y = y + 4, w = 24, h = 22 }

  -- área de mensagens (com clip + scroll)
  local msg_y = y + 32
  local msg_h = h - 32 - 34
  local msg_rect = { x = x + 2, y = msg_y, w = w - 4, h = msg_h }
  core.push_clip_rect(msg_rect.x, msg_rect.y, msg_rect.w, msg_rect.h)
  local line_h = (tonumber(font:get_height()) or 14) + 3
  local cy = msg_y + 4 - OrnPanel.scroll_y
  for _, m in ipairs(OrnPanel.messages) do
    local col = ROLE_COLORS[m.role] or { 220, 220, 220, 255 }
    draw_text_safe(font, "[" .. (ROLE_LABELS[m.role] or m.role) .. "]", x + 12, cy, col)
    cy = cy + line_h
    for _, line in ipairs(wrap_text(font, m.text, w - 40)) do
      if cy > msg_y - line_h and cy < msg_y + msg_h then
        draw_text_safe(font, line, x + 22, cy, { 210, 210, 215, 255 })
      end
      cy = cy + line_h
    end
    cy = cy + 4
  end
  if OrnPanel.thinking then
    draw_text_safe(font, "…", x + 12, cy, { 56, 189, 248, 255 })
  end
  OrnPanel._content_h = math.max(msg_h, cy + OrnPanel.scroll_y - msg_y)
  core.pop_clip_rect()

  -- input bar
  local iy = y + h - 32
  OrnPanel.input_rect = { x = x + 1, y = iy, w = w - 2, h = 31 }
  draw_rect_safe(x + 1, iy, w - 2, 31, { 16, 16, 20, 255 })
  draw_rect_safe(x + 1, iy, w - 2, 1, OrnPanel._focused and { 56, 189, 248, 255 } or { 45, 45, 50, 255 })
  draw_text_safe(font, "> " .. OrnPanel.input_text, x + 12, iy + 8, { 255, 255, 255, 255 })
  local before = OrnPanel.input_text:sub(1, OrnPanel.input_cursor - 1)
  local cur_x = x + 12 + font:get_width("> " .. before)
  draw_rect_safe(cur_x, iy + 7, 2, 18, { 56, 189, 248, 255 })
end

-- ── Hooks (padrão ShelfHub: encadear sempre) ─────────────────────────────────
local orig_rootview_draw = RootView.draw
function RootView:draw(...)
  orig_rootview_draw(self, ...)
  pcall(draw_panel)
end

local orig_on_mouse_moved = RootView.on_mouse_moved
function RootView:on_mouse_moved(mx, my, ...)
  if OrnPanel.visible then
    OrnPanel.hovered_close = false
    local r = OrnPanel.close_rect
    if r and mx >= r.x and mx <= r.x + r.w and my >= r.y and my <= r.y + r.h then
      OrnPanel.hovered_close = true
    end
    local c = OrnPanel.card_rect
    if c and mx >= c.x and mx <= c.x + c.w and my >= c.y and my <= c.y + c.h then
      core.redraw = true
      return true  -- mouse dentro do card: não vaza para o editor
    end
  end
  return orig_on_mouse_moved(self, mx, my, ...)
end

local orig_on_mouse_pressed = RootView.on_mouse_pressed
function RootView:on_mouse_pressed(button, mx, my, clicks)
  if OrnPanel.visible then
    local r = OrnPanel.close_rect
    if r and mx >= r.x and mx <= r.x + r.w and my >= r.y and my <= r.y + r.h then
      OrnPanel.visible, OrnPanel._focused = false, false
      core.redraw = true
      return true
    end
    local c = OrnPanel.card_rect
    if c and mx >= c.x and mx <= c.x + c.w and my >= c.y and my <= c.y + c.h then
      OrnPanel._focused = true
      core.redraw = true
      return true
    end
    -- clique fora: fecha (padrão ShelfHub — previsível)
    OrnPanel.visible, OrnPanel._focused = false, false
    core.redraw = true
  end
  return orig_on_mouse_pressed(self, button, mx, my, clicks)
end

local orig_on_mouse_wheel = RootView.on_mouse_wheel
function RootView:on_mouse_wheel(delta, ...)
  if OrnPanel.visible then
    local c = OrnPanel.card_rect
    local my = OrnTransport.mouse and OrnTransport.mouse.y or 0
    local mx = OrnTransport.mouse and OrnTransport.mouse.x or 0
    if c and mx >= c.x and mx <= c.x + c.w and my >= c.y and my <= c.y + c.h then
      local max_scroll = math.max(0, (OrnPanel._content_h or 0) - c.h + 60)
      OrnPanel.scroll_y = math.max(0, math.min(max_scroll, OrnPanel.scroll_y - delta * 30))
      core.redraw = true
      return true
    end
  end
  return orig_on_mouse_wheel(self, delta, ...)
end

-- caracteres vão para o input quando o painel está focado
local orig_on_text_input = RootView.on_text_input
function RootView:on_text_input(text)
  if orn_panel_is_focused() then
    if not text or text == "" or text:find("^[%z\1-\31\127]$") then return true end
    local t = OrnPanel.input_text
    local c = OrnPanel.input_cursor
    OrnPanel.input_text = t:sub(1, c - 1) .. text .. t:sub(c)
    OrnPanel.input_cursor = c + #text
    core.redraw = true
    return true
  end
  return orig_on_text_input(self, text)
end

-- ── Comandos globais ─────────────────────────────────────────────────────────
command.add(nil, {
  ["doxoade:toggle-orn-panel"] = function() toggle_panel() end,
  ["doxoade:orn-self-test"] = function()
    local pass, fail = 0, 0
    local function check(name, ok)
      if ok then pass = pass + 1 else fail = fail + 1 end
      core.log("[ORN-ST] %s %s", ok and "✓" or "✗", name)
    end
    check("guard carregado",     rawget(_G, "_DOXOADE_ORN_PANEL_LOADED") == true)
    check("estado global",       type(rawget(_G, "_DOXOADE_ORN_STATE")) == "table")
    check("mock_call presente",  type(OrnTransport.mock_call) == "function")
    check("request presente",    type(OrnTransport.request) == "function")
    local r = OrnTransport.mock_call("ping")
    check("roundtrip mock",      type(r) == "string" and r:find("MOCK") ~= nil)
    check("captura de seleção",  type(capture_selection) == "function")
    if fail == 0 then
      core.log("✅ [ORN-ST] Self-test passou (%d checks).", pass)
    else
      core.log("❌ [ORN-ST] Self-test: %d falha(s) em %d checks.", fail, pass + fail)
    end
  end,
})

-- ── Comandos gateados por foco (teclas de digitação — desvio documentado) ───
command.add(orn_panel_is_focused, {
  ["orn-panel:paste"] = function()
    local _sys = rawget(_G, "system")
    local clip = (_sys and _sys.get_clipboard) and _sys.get_clipboard() or nil
    if clip and clip ~= "" then
      clip = clip:gsub("[\r\n]+", " ")  -- input é single-line; multiline via seleção+Alt+I
      local c = OrnPanel.input_cursor
      OrnPanel.input_text = OrnPanel.input_text:sub(1, c - 1) .. clip .. OrnPanel.input_text:sub(c)
      OrnPanel.input_cursor = c + #clip
      core.redraw = true
    end
    return true
  end,
  ["orn-panel:submit"]    = function() submit() return true end,
  ["orn-panel:close"]     = function() OrnPanel.visible, OrnPanel._focused = false, false core.redraw = true return true end,
  ["orn-panel:backspace"] = function()
    if OrnPanel.input_cursor > 1 then
      OrnPanel.input_text = OrnPanel.input_text:sub(1, OrnPanel.input_cursor - 2)
                          .. OrnPanel.input_text:sub(OrnPanel.input_cursor)
      OrnPanel.input_cursor = OrnPanel.input_cursor - 1
      core.redraw = true
    end
    return true
  end,
  ["orn-panel:clear"]     = function()
    OrnPanel.messages, OrnPanel.context_sel, OrnPanel.scroll_y = {}, nil, 0
    core.redraw = true
    return true
  end,
})

-- Keymap local APENAS para teclas de controle do painel (gateadas pelo
-- predicate acima). Alt+I global permanece no 100_keymap_manager.lua.
keymap.add {
  ["return"]    = "orn-panel:submit",
  ["ctrl+v"]    = "orn-panel:paste",
  ["backspace"] = "orn-panel:backspace",
  ["escape"]    = "orn-panel:close",
}

-- ── Testes embutidos V1 — rodam DENTRO do editor, sem vazar estado ──────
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

  local _st_saved = OrnTransport.status
  OrnTransport.status = "online"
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

  OrnTransport._sync = false
  OrnTransport.status = _st_saved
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

-- ── Consumo de teclas ANTES da tabela de keymap (V3) ────────────────────
-- Por quê: bindings em lista executam o comando do core (doc:newline etc.)
-- ANTES do comando gateado retornar falso — o doc já foi modificado.
-- Interceptar em keymap.on_key_pressed / core.on_text_input resolve na raiz.
local _orig_kmap_press = keymap.on_key_pressed
if _orig_kmap_press then
  keymap.on_key_pressed = function(k, ...)
    if orn_panel_is_focused() then
      if k == "return" or k == "kp_enter" then
        submit(); return true
      end
      if k == "escape" then
        OrnPanel.visible, OrnPanel._focused = false, false
        core.redraw = true
        return true
      end
      if k == "backspace" then
        if OrnPanel.input_cursor > 1 then
          OrnPanel.input_text = OrnPanel.input_text:sub(1, OrnPanel.input_cursor - 2)
                              .. OrnPanel.input_text:sub(OrnPanel.input_cursor)
          OrnPanel.input_cursor = OrnPanel.input_cursor - 1
          core.redraw = true
        end
        return true
      end
      if k == "v" and keymap.modkeys and (keymap.modkeys["ctrl"] or keymap.modkeys["control"]) then
        local _sys = rawget(_G, "system")
        local clip = (_sys and _sys.get_clipboard) and _sys.get_clipboard() or nil
        if clip and clip ~= "" then
          clip = clip:gsub("[\r\n]+", " ")
          local c = OrnPanel.input_cursor
          OrnPanel.input_text = OrnPanel.input_text:sub(1, c - 1) .. clip .. OrnPanel.input_text:sub(c)
          OrnPanel.input_cursor = c + #clip
          core.redraw = true
        end
        return true
      end
    end
    return _orig_kmap_press(k, ...)
  end
end

local _orig_core_text_input = core.on_text_input
if _orig_core_text_input then
  core.on_text_input = function(text, ...)
    if orn_panel_is_focused() then
      if not text or text == "" or text:find("^[%z\1-\31\127]$") then return true end
      local c = OrnPanel.input_cursor
      OrnPanel.input_text = OrnPanel.input_text:sub(1, c - 1) .. text .. OrnPanel.input_text:sub(c)
      OrnPanel.input_cursor = c + #text
      core.redraw = true
      return true
    end
    return _orig_core_text_input(text, ...)
  end
end

-- ── Camada 2 (V2): transporte real via orn-server (override do mock) ────────
do
  local function _cfg()
    if OrnTransport._cfg ~= nil then return OrnTransport._cfg or nil end
    local home = os.getenv("USERPROFILE") or os.getenv("HOME") or "."
    local f = io.open(home .. (PATHSEP or "/") .. ".doxoade" .. (PATHSEP or "/") .. "orn_panel.json", "r")
    if not f then OrnTransport._cfg = false; return nil end
    local raw = f:read("*a") or ""; f:close()
    local python  = raw:match('"python"%s*:%s*"([^"]+)"')
    local bridge  = raw:match('"bridge"%s*:%s*"([^"]+)"')
    local workdir = raw:match('"workdir"%s*:%s*"([^"]+)"')
    local orn     = raw:match('"orn"%s*:%s*"([^"]+)"')
    -- Modo RELAY (Camada 3): o ORN roda em OUTRO nó; consulta via `sysutils doxnet orn-ask`.
    local mode    = raw:match('"mode"%s*:%s*"([^"]+)"')
    if mode == "relay" then
      local function unesc(v) return v and (v:gsub("\\\\", "\\")) or nil end  -- JSON \\ -> \
      local host    = raw:match('"host_codename"%s*:%s*"([^"]+)"')
      local host_ip = raw:match('"host_ip"%s*:%s*"([^"]+)"')
      local sysutils = unesc(raw:match('"sysutils"%s*:%s*"([^"]+)"'))
      if host and sysutils then
        OrnTransport._cfg = { mode = "relay", host_codename = host, host_ip = host_ip,
                              sysutils = sysutils, workdir = unesc(workdir) }
        return OrnTransport._cfg
      end
      OrnTransport._cfg_err = "contrato relay incompleto: faltam host_codename e/ou sysutils em orn_panel.json"
      OrnTransport._cfg = false
      return nil
    end
    if python and bridge then
      local direct  = raw:find('"direct"%s*:%s*true') ~= nil
      OrnTransport._cfg = { python = python, bridge = bridge, workdir = workdir, orn = orn, direct = direct }
      return OrnTransport._cfg
    end
    OrnTransport._cfg = false
    return nil
  end
  local function _ipc_dir()
    local home = os.getenv("USERPROFILE") or os.getenv("HOME") or "."
    return home .. (PATHSEP or "/") .. ".doxoade" .. (PATHSEP or "/") .. "orn_panel"
  end
  local function _spawn(cmd_line)
    if rawget(_G, "_ORN_TEST_MODE") then return false end
    if system and system.exec then
      return pcall(system.exec, 'start "" /b cmd /c "' .. cmd_line .. '"')
    end
    return false
  end
  local function _prefix(cfg)
    if cfg.workdir and cfg.workdir ~= "" then return 'cd /d "' .. cfg.workdir .. '" && ' end
    return ""
  end
  function OrnTransport.check_status(force)
    local now = os.clock()
    local _c = _cfg()
    if _c and _c.direct then OrnTransport.status = "online"; return OrnTransport.status end
    if not force and (now - (OrnTransport._last_status_t or 0)) < 8 then return OrnTransport.status end
    OrnTransport._last_status_t = now
    local cfg = _cfg()
    if not cfg then OrnTransport.status = "offline"; return OrnTransport.status end
    local resp = _ipc_dir() .. (PATHSEP or "/") .. "status_live.json"
    pcall(os.remove, resp)
    _spawn(_prefix(cfg) .. string.format('"%s" "%s" --status --resp "%s"', cfg.python, cfg.bridge, resp))
    core.add_thread(function()
      coroutine.yield(2.0)
      local f = io.open(resp, "r")
      if f then
        local raw = f:read("*a") or ""; f:close()
        pcall(os.remove, resp)
        OrnTransport.status = (raw:find("true") ~= nil) and "online" or "offline"
      else
        OrnTransport.status = "offline"
      end
      core.redraw = true
    end)
    return OrnTransport.status
  end
  function OrnTransport.start_server()
    local cfg = _cfg()
    if not cfg or not cfg.orn then
      core.log("⚠️ [ORN] contrato sem orn.exe — inicie manualmente: orn server start --bg")
      return
    end
    _spawn(_prefix(cfg) .. '"' .. cfg.orn .. '" server start --bg')
    core.log("🤖 [ORN] orn-server solicitado (--bg). Aguarde ~5s.")
  end
  function OrnTransport.request(prompt, max_tokens, on_done)
    if OrnTransport._sync then
      if on_done then on_done(OrnTransport.mock_call(prompt), nil) end
      return
    end
    if OrnTransport._busy then
      if on_done then on_done(nil, "requisição anterior em andamento") end
      return
    end
    local cfg = _cfg()
    if not cfg then
      if on_done then on_done(nil, "contrato orn_panel.json ausente") end
      return
    end
    local dir, sep = _ipc_dir(), (PATHSEP or "/")
    local tag  = tostring(os.time()) .. "_" .. tostring(math.floor((os.clock() % 1) * 10000))
    local req  = dir .. sep .. "req_"  .. tag .. ".txt"
    local resp = dir .. sep .. "resp_" .. tag .. ".txt"
    local f = io.open(req, "w")
    if not f then
      if on_done then on_done(nil, "IPC: falha ao escrever req") end
      return
    end
    f:write(prompt); f:close()
    OrnTransport._busy = true
    _spawn(_prefix(cfg) .. string.format('"%s" "%s" --req "%s" --resp "%s" --tokens %d',
      cfg.python, cfg.bridge, req, resp, tonumber(max_tokens) or 256) .. (cfg.direct and " --direct" or ""))
    core.add_thread(function()
      local deadline = os.clock() + 180
      while os.clock() < deadline do
        coroutine.yield(0.25)
        local rf = io.open(resp, "r")
        if rf then
          local raw = rf:read("*a") or ""; rf:close()
          if raw ~= "" then
            pcall(os.remove, resp); pcall(os.remove, req)
            OrnTransport._busy = false
            if raw:sub(1, 6) == "ERROR:" then
              if on_done then on_done(nil, (raw:gsub("^ERROR:%s*", ""))) end
            else
              if on_done then on_done(raw, nil) end
            end
            return
          end
        end
      end
      pcall(os.remove, resp); pcall(os.remove, req)
      OrnTransport._busy = false
      if on_done then on_done(nil, "timeout 180s") end
    end)
  end
  -- ── Camada 3: modo RELAY (ORN em outro nó, via doxcom) ───────────────────
  -- Política informa-e-para (blitzplan_orn_relay D5): qualquer erro nomeado -> ❌ na
  -- conversa, estado "stopped", ZERO retry. Rearme só explícito: doxoade:orn-rearm.
  local RELAY_TIMEOUT_S = 120          -- repassado ao orn-ask (--timeout)
  local RELAY_POLL_EXTRA_S = 30        -- folga: spawn + discovery + escrita do resp
  local relay = { state = "ready", last_error = nil, seq = 0 }
  OrnTransport.relay = relay
  local function _relay_cfg()
    local c = _cfg()
    if c and c.mode == "relay" then return c end
    return nil
  end
  local function _relay_stop(code, msg)
    relay.state, relay.last_error = "stopped", { code = code, msg = msg }
  end
  local _base_request, _base_check, _base_start = OrnTransport.request, OrnTransport.check_status, OrnTransport.start_server

  function OrnTransport.check_status(force)
    if _relay_cfg() then OrnTransport.status = "online"; return OrnTransport.status end  -- nunca "offline": evita start_server
    return _base_check(force)
  end
  function OrnTransport.start_server()
    local rc = _relay_cfg()
    if rc then
      core.log("🤖 [ORN] modo relay: o ORN roda no host '" .. rc.host_codename .. "'; nada a iniciar aqui.")
      return
    end
    if OrnTransport._cfg_err then core.log("⚠️ [ORN] " .. OrnTransport._cfg_err); return end
    return _base_start()
  end
  function OrnTransport.rearm()
    relay.state, relay.last_error = "ready", nil
    core.log("🤖 [ORN] relay rearmado.")
    core.redraw = true
  end
  function OrnTransport.chip()
    local rc = _relay_cfg()
    if not rc then return nil end
    if relay.state == "stopped" then
      return "relay→" .. rc.host_codename .. " PARADO (" .. tostring((relay.last_error or {}).code or "?") .. ")"
    end
    return "relay→" .. rc.host_codename .. (relay.state == "online" and " ON" or "")
  end
  function OrnTransport.request(prompt, max_tokens, on_done)
    local cfg = _relay_cfg()
    if OrnTransport._sync or (not cfg and not OrnTransport._cfg_err) then
      return _base_request(prompt, max_tokens, on_done)
    end
    local function fail(code, msg)
      OrnTransport._busy = false
      _relay_stop(code, msg)
      if on_done then on_done(nil, code .. ": " .. msg) end
    end
    if not cfg then                                   -- contrato relay incompleto
      if on_done then on_done(nil, OrnTransport._cfg_err) end
      return
    end
    if relay.state == "stopped" then                  -- informa-e-para: sem retry
      local e = relay.last_error or {}
      if on_done then
        on_done(nil, string.format("relay parado (%s: %s) — rearme com doxoade:orn-rearm",
          tostring(e.code or "?"), tostring(e.msg or "")))
      end
      return
    end
    if OrnTransport._busy then
      if on_done then on_done(nil, "requisição anterior em andamento") end
      return
    end
    local dir, sep = _ipc_dir(), (PATHSEP or "/")
    relay.seq = relay.seq + 1
    local tag  = tostring(os.time()) .. "_" .. tostring(relay.seq)
    local req  = dir .. sep .. "relay_req_"  .. tag .. ".txt"
    local resp = dir .. sep .. "relay_resp_" .. tag .. ".txt"
    local f = io.open(req, "w")
    if not f then return fail("IPC_FAIL", "não foi possível escrever " .. req .. " (rode: sysutils doxnet provision)") end
    f:write(prompt); f:close()
    OrnTransport._busy = true
    local cmd = _prefix(cfg) .. string.format(
      '"%s" doxnet orn-ask "%s" --req "%s" --resp "%s" --tokens %d --timeout %d',
      cfg.sysutils, cfg.host_codename, req, resp, tonumber(max_tokens) or 256, RELAY_TIMEOUT_S)
    if cfg.host_ip and cfg.host_ip ~= "" then cmd = cmd .. string.format(' --host-ip "%s"', cfg.host_ip) end
    _spawn(cmd)
    core.add_thread(function()
      local deadline = os.clock() + RELAY_TIMEOUT_S + RELAY_POLL_EXTRA_S
      while os.clock() < deadline do
        coroutine.yield(0.25)
        local rf = io.open(resp, "r")
        if rf then
          local raw = rf:read("*a") or ""; rf:close()
          if raw ~= "" then            -- orn-ask grava de forma atômica: não vem pela metade
            pcall(os.remove, resp); pcall(os.remove, req)
            OrnTransport._busy = false
            if raw:sub(1, 6) == "ERROR:" then
              local code, msg = raw:match("^ERROR:%s*([%u_]+):%s*(.*)$")
              if not code then code, msg = "UNKNOWN", (raw:gsub("^ERROR:%s*", "")) end
              _relay_stop(code, msg)
              if on_done then on_done(nil, code .. ": " .. msg) end
            else
              relay.state, relay.last_error = "online", nil
              if on_done then on_done(raw, nil) end
            end
            return
          end
        end
      end
      pcall(os.remove, resp); pcall(os.remove, req)
      fail("TIMEOUT", "orn-ask não respondeu em " .. (RELAY_TIMEOUT_S + RELAY_POLL_EXTRA_S) .. "s")
    end)
  end
  command.add(nil, {
    ["doxoade:orn-rearm"] = function() OrnTransport.rearm() end,
  })

  OrnTransport.mode = (_relay_cfg() and "relay") or "server"
  local _orig_open = open_panel
  open_panel = function() _orig_open(); OrnTransport.check_status(true) end
  local _orig_submit = submit
  submit = function()
    if OrnTransport.status == "offline" then
      core.log("⚠️ [ORN] servidor offline — solicitando start --bg...")
      OrnTransport.start_server()
      return
    end
    _orig_submit()
  end
  rawset(_G, "_ORN_TRANSPORT", OrnTransport)
end

if core.log then core.log("🤖 [ORN] Painel IA carregado (Camada 1 — transporte mock).") end
return OrnPanel
