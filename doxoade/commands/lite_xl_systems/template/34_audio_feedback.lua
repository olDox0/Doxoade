-- doxoade/commands/lite_xl_systems/template/34_audio_feedback.lua
--[[
🔊 AUDIO FEEDBACK (V1.0 — fila global + daemon procedural stdlib)
Eventos intra-IDE: save_ok, error. CLI emite deploy_ok/fail na mesma fila.
Kill-switch: config.doxoade_audio == false → zero hooks, zero I/O.
Silêncio absoluto em shadow/sandbox/chaos (_DOXOADE_SHADOW_MODE).
Compliance: ProDeNov 1.2.1 | PASC-6.1 | Limite < 50KB.
]]
local core = require "core"
local config = require "core.config"
local command = require "core.command"
local keymap = require "core.keymap"
local Doc = require "core.doc"

if config.doxoade_audio == false then return end

local AUDIO = { last = {}, hb_check = 0, backoff = 0 }
rawset(_G, "_DOXOADE_AUDIO", AUDIO)

local function dox_home()
  local home = os.getenv("USERPROFILE") or os.getenv("HOME") or "."
  return home .. (PATHSEP or "/") .. ".doxoade" .. (PATHSEP or "/")
end

local function read_python_anchor()
  local f = io.open(dox_home() .. "python_path.txt", "r")
  if not f then return nil end
  local py = (f:read("*l") or ""):gsub("[\r\n]", "")
  f:close()
  if py ~= "" and system.get_file_info(py) then return py end
  return nil
end

local function spawn_daemon()
  local py = read_python_anchor()
  if not py then return false end
  local flat = py:gsub("\\", "/")
  local root = flat:match("^(.*)/venv/") or flat:match("^(.*)/%.venv/")
    or flat:match("^(.*)/Scripts/") or flat:match("^(.*)/bin/") or "."
  if PLATFORM == "Windows" or os.getenv("OS") == "Windows_NT" then
    local pyw = py:gsub("python%.exe$", "pythonw.exe")
    if not system.get_file_info(pyw) then pyw = py end
    local cmd = string.format(
      'start /b "" cmd /c "set PYTHONPATH=%s;%%PYTHONPATH%% && "%s" -m doxoade.tools.audio_systems.audio_daemon"',
      root:gsub("/", "\\"), pyw)
    return pcall(system.exec, cmd)
  else
    local cmd = string.format(
      'PYTHONPATH="%s:$PYTHONPATH" nohup "%s" -m doxoade.tools.audio_systems.audio_daemon >/dev/null 2>&1 &',
      root, py)
    return pcall(system.exec, cmd)
  end
end

local function daemon_alive()
  local f = io.open(dox_home() .. "audio_heartbeat.json", "r")
  if not f then return false end
  local raw = f:read("*a") or ""
  f:close()
  local ts = tonumber(raw:match('"ts"%s*:%s*([%d%.]+)')) or 0
  return (os.time() - ts) <= 3
end

local function ensure_daemon()
  local now = os.clock()
  if now < AUDIO.hb_check + 5.0 then return end
  AUDIO.hb_check = now
  if daemon_alive() then return end
  if now < AUDIO.backoff then return end
  if not spawn_daemon() then AUDIO.backoff = now + 30.0 end
end

local function emit(event)
  if rawget(_G, "_DOXOADE_SHADOW_MODE") then return end
  local now = os.clock()
  if (AUDIO.last[event] or 0) + 0.3 > now then return end
  AUDIO.last[event] = now
  pcall(function()
    local f = io.open(dox_home() .. "audio_queue.txt", "a")
    if f then f:write("event:" .. event .. "\n"); f:flush(); f:close() end
  end)
  ensure_daemon()
end
rawset(_G, "DOXOADE_AUDIO_EMIT", emit)

-- ── Emissores intra-IDE ──
local orig_save = Doc.save
Doc.save = function(self, ...)
  local r = orig_save(self, ...)
  emit("save_ok")
  return r
end
local orig_error = core.error
core.error = function(...)
  emit("error")
  return orig_error(...)
end

-- ── Comandos & controle ──
local VOLUMES = { 20, 40, 60, 80 }
local function read_cfg()
  local out = { muted = false, volume = 40 }
  local f = io.open(dox_home() .. "audio_config.json", "r")
  if f then
    local raw = f:read("*a") or ""
    f:close()
    out.muted = raw:find('"muted"%s*:%s*true') ~= nil
    out.volume = tonumber(raw:match('"volume"%s*:%s*(%d+)')) or 40
  end
  return out
end
local function queue_line(line)
  pcall(function()
    local q = io.open(dox_home() .. "audio_queue.txt", "a")
    if q then q:write(line .. "\n"); q:flush(); q:close() end
  end)
  AUDIO.hb_check = 0  -- força checagem imediata do daemon
  ensure_daemon()
end

command.add(nil, {
  ["doxoade:audio-test"] = function()
    emit("test")
    core.log("🔊 [AUDIO] Som de teste enviado à fila.")
  end,
  ["doxoade:audio-toggle-mute"] = function()
    local cfg = read_cfg()
    queue_line(cfg.muted and "cfg:mute:0" or "cfg:mute:1")
    core.log(cfg.muted and "🔊 [AUDIO] Som reativado." or "🔇 [AUDIO] Silenciado.")
  end,
  ["doxoade:audio-volume-cycle"] = function()
    local cfg = read_cfg()
    local next_vol = VOLUMES[1]
    for _, v in ipairs(VOLUMES) do
      if cfg.volume < v then next_vol = v break end
    end
    queue_line("cfg:volume:" .. next_vol)
    core.log(string.format("🔊 [AUDIO] Volume: %d%%.", next_vol))
  end,
})
keymap.add({ ["alt+shift+m"] = "doxoade:audio-toggle-mute" }, true)

if core.log then
  core.log("🔊 [AUDIO] Feedback sonoro V1.0 ativo (fila global, daemon procedural).")
end
