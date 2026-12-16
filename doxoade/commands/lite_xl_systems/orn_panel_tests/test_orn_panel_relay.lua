-- doxoade/commands/lite_xl_systems/orn_panel_tests/test_orn_panel_relay.lua
-- Harness do modo RELAY do 14_orn_ai_panel.lua (mocks mínimos do Lite XL).
-- Uso: lua test_orn_panel_relay.lua <caminho/14_orn_ai_panel.lua>   (HOME isolado pelo runner)
local TEMPLATE = rawget(_G, "ORN_TEMPLATE_PATH") or (arg and arg[1])
assert(TEMPLATE, "caminho do template ausente")
local HOME = os.getenv("HOME") or os.getenv("USERPROFILE")
assert(HOME and HOME ~= "", "HOME isolado ausente")

local pass, fail = 0, 0
local function check(name, ok)
  if ok then pass = pass + 1; print("[OK] " .. name)
  else fail = fail + 1; print("[ER] " .. name) end
end
local function has(s, sub) return type(s) == "string" and s:find(sub, 1, true) ~= nil end

local fake_clock = 0
os.clock = function() return fake_clock end

local function write_contract(json)
  local f = assert(io.open(HOME .. "/.doxoade/orn_panel.json", "w"))
  f:write(json); f:close()
end

local function file_exists(p) local f = io.open(p, "r"); if f then f:close(); return true end return false end

-- Ambiente fresco por cenário: mocks + recarga do painel
local function fresh_env(on_exec)
  local env = { threads = {}, logs = {}, cmds = {}, commands = {} }
  local RootView = {}
  for _, m in ipairs { "draw", "on_mouse_moved", "on_mouse_pressed", "on_mouse_wheel", "on_text_input" } do
    RootView[m] = function() end
  end
  local core = {
    redraw = false, root_view = { size = { x = 1000, y = 700 } }, on_text_input = function() end,
    log = function(fmt, ...)
      table.insert(env.logs, select("#", ...) > 0 and string.format(fmt, ...) or fmt)
    end,
    add_thread = function(fn) table.insert(env.threads, coroutine.create(fn)) end,
  }
  package.loaded["core"] = core
  package.loaded["core.command"] = { add = function(pred, tbl)
    for k, v in pairs(tbl) do env.commands[k] = { pred = pred, fn = v } end
  end }
  package.loaded["core.keymap"] = { add = function() end, on_key_pressed = function() return false end, modkeys = {} }
  package.loaded["core.style"] = { font = {
    get_width = function(_, t) return #t * 7 end, get_height = function() return 14 end } }
  package.loaded["core.rootview"] = RootView
  rawset(_G, "PATHSEP", "/")
  rawset(_G, "_ORN_TEST_MODE", nil)
  rawset(_G, "_DOXOADE_ORN_PANEL_LOADED", nil)
  rawset(_G, "_DOXOADE_SHADOW_MODE", nil)
  rawset(_G, "_ORN_TRANSPORT", nil)
  rawset(_G, "system", { exec = function(line)
    table.insert(env.cmds, line)
    if on_exec then on_exec(line) end
    return true
  end })
  dofile(TEMPLATE)
  env.T = rawget(_G, "_ORN_TRANSPORT")
  env.S = rawget(_G, "_DOXOADE_ORN_STATE")
  return env
end

local function pump(env, steps, dt)
  for _ = 1, steps do
    fake_clock = fake_clock + (dt or 0.25)
    for i = #env.threads, 1, -1 do
      local co = env.threads[i]
      if coroutine.status(co) == "dead" then table.remove(env.threads, i)
      else
        local ok, err = coroutine.resume(co)
        if not ok then error("thread falhou: " .. tostring(err)) end
      end
    end
  end
end

local function reply_with(text)
  return function(line)
    local resp = line:match('%-%-resp "([^"]+)"')
    if resp then local f = io.open(resp, "w"); f:write(text); f:close() end
  end
end

local function ask(env, text)
  env.S.visible, env.S._focused, env.S.thinking = true, true, false
  env.S.input_text, env.S.input_cursor = text, #text + 1
  env.commands["orn-panel:submit"].fn()
end
local function last_msg(env) return env.S.messages[#env.S.messages] or {} end
local function chip(env) return env.T.chip and env.T.chip() or nil end
local function rstate(env) return (env.T.relay or {}).state end

local RELAY = [[{"mode":"relay","host_codename":"bluebaby","sysutils":"C:\\Tools\\sysutils.cmd","workdir":"C:\\Sysutils"}]]

-- 1) contrato relay: modo, status e chip -----------------------------------
write_contract(RELAY)
local e = fresh_env()
check("relay: mode == 'relay'", e.T.mode == "relay")
check("relay: check_status online (nunca dispara start_server)", e.T.check_status(true) == "online")
check("relay: chip nomeia o host", has(chip(e), "bluebaby"))

-- 2) sucesso -----------------------------------------------------------------
e = fresh_env(reply_with("RESPOSTA DO BLUEBABY"))
ask(e, "oi")
check("sucesso: 1 spawn de orn-ask", #e.cmds == 1 and has(e.cmds[1], 'doxnet orn-ask "bluebaby"'))
check("sucesso: sysutils com barras normalizadas", has(e.cmds[1], 'C:\\Tools\\sysutils.cmd') and not has(e.cmds[1], '\\\\Tools'))
check("sucesso: --tokens 256 e --timeout", has(e.cmds[1], "--tokens 256") and has(e.cmds[1], "--timeout "))
check("sucesso: cd /d no workdir", has(e.cmds[1], 'cd /d "C:\\Sysutils"'))
check("sucesso: sem --host-ip quando ausente", not has(e.cmds[1], "--host-ip"))
local req = (e.cmds[1] or ""):match('%-%-req "([^"]+)"')
check("sucesso: req gravado com o prompt antes do spawn", req ~= nil)
pump(e, 4)
check("sucesso: resposta exibida", last_msg(e).role == "assistant" and last_msg(e).text == "RESPOSTA DO BLUEBABY")
check("sucesso: thinking limpo", e.S.thinking == false)
check("sucesso: estado online e chip sem erro", rstate(e) == "online" and not has(chip(e), "PARADO"))
check("sucesso: arquivo req removido", req ~= nil and not file_exists(req))

-- 3) informa-e-para ---------------------------------------------------------
e = fresh_env(reply_with("ERROR: TIMEOUT: sem conexão com 100.1.2.3:47881 (firewall bloqueando a porta?)"))
ask(e, "primeira"); pump(e, 4)
check("erro: mensagem nomeada com ❌ e código", has(last_msg(e).text, "❌ TIMEOUT:") and has(last_msg(e).text, "firewall"))
check("erro: estado stopped", rstate(e) == "stopped")
check("erro: chip mostra PARADO e o código", has(chip(e), "PARADO") and has(chip(e), "TIMEOUT"))
local n = #e.cmds
ask(e, "segunda"); pump(e, 4)
check("stopped: zero retry (nenhum novo spawn)", #e.cmds == n)
check("stopped: mensagem manda usar doxoade:orn-rearm", has(last_msg(e).text, "doxoade:orn-rearm"))
check("stopped: comando de rearme registrado", e.commands["doxoade:orn-rearm"] ~= nil)
e.commands["doxoade:orn-rearm"].fn()
check("rearme: volta a ready e limpa erro", rstate(e) == "ready" and (e.T.relay or {}).last_error == nil)
ask(e, "terceira")
check("rearme: permite nova consulta", #e.cmds == n + 1)

-- 4) host_ip fixo -----------------------------------------------------------
write_contract([[{"mode":"relay","host_codename":"bluebaby","host_ip":"100.1.2.3","sysutils":"sysutils.cmd"}]])
e = fresh_env()
ask(e, "x")
check("host_ip: repassa --host-ip", has(e.cmds[1], '--host-ip "100.1.2.3"'))
check("sem workdir: sem cd /d", not has(e.cmds[1], "cd /d"))

-- 5) orn-ask nunca responde -> timeout local nomeado --------------------------
write_contract(RELAY)
e = fresh_env()
ask(e, "mudo"); pump(e, 400, 1.0)
check("timeout local: erro nomeado TIMEOUT", has(last_msg(e).text, "TIMEOUT"))
check("timeout local: estado stopped e thinking limpo", rstate(e) == "stopped" and e.S.thinking == false)

-- 6) relay incompleto -> erro nomeado, nada é executado ------------------------
write_contract([[{"mode":"relay","host_codename":"bluebaby"}]])
e = fresh_env()
ask(e, "x"); pump(e, 2)
check("incompleto: nenhum spawn", #e.cmds == 0)
check("incompleto: erro nomeado ao usuário", has(last_msg(e).text, "relay incompleto"))

-- 7) contrato direto (legado) intacto ------------------------------------------
write_contract([[{"python":"py.exe","bridge":"b.py","workdir":"w","direct":true}]])
e = fresh_env(reply_with("TEXTO LOCAL"))
check("direto: mode == 'server'", e.T.mode == "server")
check("direto: sem chip de relay", chip(e) == nil)
ask(e, "oi"); pump(e, 4)
check("direto: spawn do bridge --direct", #e.cmds == 1 and has(e.cmds[1], "b.py") and has(e.cmds[1], "--direct") and not has(e.cmds[1], "orn-ask"))
check("direto: resposta local exibida", last_msg(e).text == "TEXTO LOCAL")

print(string.format("\n[RESUMO] %d ok, %d falha(s)", pass, fail))
if fail ~= 0 then error(string.format("%d falha(s)", fail), 0) end
