-- doxoade/commands/lite_xl_systems/template/19b1_pty_client.lua
--[[
  ⚡ DOXOADE PTY FILE-STREAM CLIENT (V33.0 Fast-Throughput Engine)
  - Latência zero: sem yields artificiais durante o parsing de buffers.
  - Leitura em bloco atômico via f:read com I/O instantâneo.
]]
local core = require "core"

local AnsiParser = rawget(_G, "AnsiParser") or rawget(_G, "_DOXOADE_ANSI_PARSER")
if not AnsiParser then
  AnsiParser = {
    new = function()
      return {
        parse = function(self, data)
          return { { text = tostring(data or ""), style = { fg = { 229, 229, 229, 255 }, bg = nil } } }
        end,
        reset_style = function(self) end
      }
    end
  }
end

local PTYClient = {}
PTYClient.__index = PTYClient
local MAX_SCROLLBACK = 5000

function PTYClient.new(config)
  local cfg = config or {}
  local self = setmetatable({}, PTYClient)

  self.id = cfg.id or "default"
  self.shell = cfg.shell or "cmd"
  self.cols = cfg.cols or 120
  self.rows = cfg.rows or 30
  self.cwd = cfg.cwd or nil
  self.debug = cfg.debug or false

  self.is_connected = false
  self._handshake_done = false
  self.server_pid = 0

  self.lines = {}
  self.current_line = {}
  self.scroll_y = 0
  self.parser = AnsiParser.new()

  -- 🎯 CANAL IPC EXCLUSIVO POR SESSÃO (Zero colisão entre abas)
  local user_dir = USERDIR or "."
  local sep = PATHSEP or "/"
  self.ipc_dir = user_dir .. sep .. ".doxoade" .. sep .. "terminal_pty_ipc_" .. tostring(self.id)
  pcall(function() system.mkdir(self.ipc_dir) end)

  self.file_in = self.ipc_dir .. sep .. "pty_in.bin"
  self.file_out = self.ipc_dir .. sep .. "pty_out.bin"
  self.file_cmd = self.ipc_dir .. sep .. "pty_cmd.json"
  self.file_status = self.ipc_dir .. sep .. "pty_status.json"

  self._last_out_offset = 0

  self.on_output = nil
  self.on_exit = nil
  self.on_ready = nil

  return self
end

function PTYClient:_find_python()
  local sep = PATHSEP or "/"
  local user_dir = USERDIR or "."
  local home_dir = os.getenv("USERPROFILE") or os.getenv("HOME") or "."

  -- 1. Prioridade ABSOLUTA: âncora do Doxoade
  local anchors = {
    home_dir .. sep .. ".doxoade" .. sep .. "python_path.txt",
    user_dir .. sep .. ".doxoade" .. sep .. "python_path.txt",
  }
  for _, ap in ipairs(anchors) do
    local f = io.open(ap, "r")
    if f then
      local py = (f:read("*l") or ""):gsub("[\r\n]", ""):gsub("^%s*", ""):gsub("%s*$", "")
      f:close()
      if py ~= "" and system.get_file_info and system.get_file_info(py) then
        return py:gsub("/", "\\")
      end
    end
  end

  -- 2. Busca o projeto 'doxoade' entre os projetos abertos
  if core.project_directories then
    for _, d in ipairs(core.project_directories) do
      local p_str = tostring(type(d) == "table" and (d.path or d.name) or d)
      if p_str:lower():find("doxoade") then
        local v1 = (p_str .. sep .. "venv" .. sep .. "Scripts" .. sep .. "python.exe"):gsub("/", "\\")
        if system and system.get_file_info and system.get_file_info(v1) then return v1 end
        local v2 = (p_str .. sep .. ".venv" .. sep .. "Scripts" .. sep .. "python.exe"):gsub("/", "\\")
        if system and system.get_file_info and system.get_file_info(v2) then return v2 end
      end
    end
  end

  -- 3. VIRTUAL_ENV ativa
  local venv_env = os.getenv("VIRTUAL_ENV")
  if venv_env and venv_env ~= "" then
    local py = (venv_env .. sep .. "Scripts" .. sep .. "python.exe"):gsub("/", "\\")
    if system and system.get_file_info and system.get_file_info(py) then return py end
  end

  -- 4. Instalações padrão do Python no Windows
  local local_app = os.getenv("LOCALAPPDATA")
  if local_app then
    for _, ver in ipairs({ "Python312", "Python311", "Python310" }) do
      local py_std = (local_app .. [[\Programs\Python\]] .. ver .. [[\python.exe]])
      if system and system.get_file_info and system.get_file_info(py_std) then
        return py_std
      end
    end
  end

  -- 5. Fallback: venv local relativo ao cwd
  local cwd = system and system.absolute_path and system.absolute_path(".") or "."
  local is_win = PLATFORM == "Windows" or package.config:sub(1, 1) == "\\"
  local venv_py = cwd .. sep .. "venv" .. sep .. (is_win and "Scripts\\python.exe" or "bin/python")
  if system and system.get_file_info and system.get_file_info(venv_py) then
    return venv_py:gsub("/", "\\")
  end

  return "python"
end

function PTYClient:spawn()
--  local python_exe = self:_find_python()
  local python_exe = nil
  if type(self._find_python) == "function" then
      local ok, result = pcall(self._find_python, self)
      if ok then python_exe = result end
  end
  if not python_exe then
      python_exe = "python"  -- fallback
  end

  if core.log then
      core.log(string.format("🐍 [PTY] Spawn usando python: %s", tostring(python_exe)))
  end

  pcall(os.remove, self.file_in)
  pcall(os.remove, self.file_out)
  pcall(os.remove, self.file_cmd)
  pcall(os.remove, self.file_status)
  self._last_out_offset = 0
  self.lines = {}
  self.current_line = {}

  local target_cwd = self.cwd and (system.absolute_path(self.cwd) or self.cwd):gsub("/", "\\") or ""

  -- 🎯 Resolve a raiz onde o pacote DoxOADE reside para injetar no PYTHONPATH
  local home_dir = os.getenv("USERPROFILE") or os.getenv("HOME") or "."
  local dox_engine_root = nil

  local anchors = {
    home_dir .. (PATHSEP or "/") .. ".doxoade" .. (PATHSEP or "/") .. "python_path.txt",
    (USERDIR or ".") .. (PATHSEP or "/") .. ".doxoade" .. (PATHSEP or "/") .. "python_path.txt",
  }
  for _, ap in ipairs(anchors) do
    local f = io.open(ap, "r")
    if f then
      local py_line = f:read("*l") or ""
      f:close()
      dox_engine_root = py_line:match("^(.*)[/\\]venv[/\\]") or py_line:match("^(.*)[/\\]%.?venv[/\\]")
      if dox_engine_root then
        dox_engine_root = dox_engine_root:gsub("/", "\\")
        break
      end
    end
  end

  if not dox_engine_root and core.project_directories then
    for _, d in ipairs(core.project_directories) do
      local p = type(d) == "table" and (d.path or d.name) or d
      local p_str = tostring(p):gsub("/", "\\")
      if p_str:lower():find("doxoade") then
        dox_engine_root = p_str
        break
      end
    end
  end

  dox_engine_root = dox_engine_root or (core.project_dir and (system.absolute_path(core.project_dir) or core.project_dir):gsub("/", "\\")) or "."

  -- 🎯 Invocação blindada: Executa o daemon via Python do DoxOADE, operando no CWD do projeto
  local cmd
  if PLATFORM == "Windows" or os.getenv("OS") == "Windows_NT" then
    -- Usa cmd /s /c com sintaxe de aspas protegidas contra caminhos com espaços
    local daemon_args = string.format(
      '--ipc-dir "%s" --shell %s --cols %d --rows %d',
      self.ipc_dir, self.shell, self.cols, self.rows
    )
    if target_cwd ~= "" then
      daemon_args = daemon_args .. string.format(' --cwd "%s"', target_cwd)
    end
    cmd = string.format(
      'start /b "" cmd /s /c "set "PYTHONPATH=%s;%%PYTHONPATH%%" && "%s" -m doxoade.tools.terminal_pty.pty_file_daemon %s"',
      dox_engine_root, python_exe, daemon_args
    )
  else
    cmd = string.format(
      'PYTHONPATH="%s:$PYTHONPATH" "%s" -m doxoade.tools.terminal_pty.pty_file_daemon --ipc-dir "%s" --shell %s --cols %d --rows %d',
      dox_engine_root, python_exe, self.ipc_dir, self.shell, self.cols, self.rows
    )
    if target_cwd ~= "" then
      cmd = cmd .. string.format(' --cwd "%s"', target_cwd)
    end
    cmd = cmd .. ' &'
  end

  local ok = pcall(system.exec, cmd)
  if not ok then
    if core.log then core.log("❌ [PTY] Falha ao invocar pty_file_daemon.") end
    return false
  end

  self.is_connected = true
  self._handshake_done = false
  return true
end

function PTYClient:poll()
  if not self.is_connected then return false end

  -- Handshake
  if not self._handshake_done then
    local f_st = io.open(self.file_status, "r")
    if f_st then
      local content = f_st:read("*a") or ""
      f_st:close()
      if content:find('"alive":%s*true') then
        self._handshake_done = true
        self.server_pid = tonumber(content:match('"pid":%s*(%d+)')) or 0
        if self.on_ready then pcall(self.on_ready, self) end
        core.redraw = true
        return true
      elseif content:find('"alive":%s*false') then
        local err_msg = content:match('"error"%s*:%s*"([^"]*)"') or "sem detalhes no status"
        local daemon_pid = content:match('"pid"%s*:%s*(%d+)') or "?"

        -- 🔧 FIX: proteção contra self sem _find_python
        local python_exe = content:match('"python"%s*:%s*"([^"]*)"')
        if not python_exe and type(self._find_python) == "function" then
            local ok, result = pcall(self._find_python, self)
            if ok then python_exe = result end
        end
        if not python_exe then python_exe = "?" end

        local ipc_dir = self.ipc_dir or "?"

        if core.log then
            core.log(string.format("❌ [PTY] Daemon morreu no spawn (pid=%s, python=%s, ipc=%s)",
                daemon_pid, python_exe, ipc_dir))
            core.log(string.format("   ↳ Erro do daemon: %s", err_msg))
        end

        local capture = rawget(_G, "phanto_capture")
        if capture then
          capture("pty_handshake", function()
            error("PTY alive:false → " .. err_msg, 2)
          end)
        end

        if core.log then
            if err_msg:find("pywinpty") or err_msg:find("winpty") then
                core.log("💡 Dica: instale 'pywinpty' com: pip install pywinpty")
            elseif err_msg:find("no module") or err_msg:find("not found") then
                core.log("💡 Dica: o daemon python do Doxoade pode não estar instalado. Tente: doxoade doxly pty-install")
            end
        end

        self:close()
        return
      end
    end
  end

  local finfo = system.get_file_info(self.file_out)
  local cur_size = finfo and (finfo.size or 0) or 0

  if cur_size > self._last_out_offset then
    local f = io.open(self.file_out, "rb")
    if f then
      f:seek("set", self._last_out_offset)
      local new_data = f:read(cur_size - self._last_out_offset)
      self._last_out_offset = cur_size
      f:close()
      if new_data and new_data ~= "" then
        self:_handle_output(new_data)
        return true
      end
    end
  end
  return false
end

function PTYClient:_handle_output(payload)
  local parsed_segments = self.parser:parse(payload)

  for idx = 1, #parsed_segments do
    local seg = parsed_segments[idx]

    if seg.control == "clear" then
      self.lines = {}
      self.current_line = {}
      self.scroll_y = 0
    elseif seg.control == "cr" or seg.control == "erase_line" then
      -- 🎯 BARRAS DE PROGRESSO / SPINNERS: Limpa a linha ativa para sobrescrita in-place
      self.current_line = {}
    elseif seg.control == "lf" or seg.text == "\n" then
      -- Promove a linha para o histórico permanente apenas no LF real
      table.insert(self.lines, { segments = self.current_line })
      self.current_line = {}
      if #self.lines > MAX_SCROLLBACK then
        table.remove(self.lines, 1)
      end
    else
      table.insert(self.current_line, seg)
    end
  end

  if self.on_output then
    pcall(self.on_output, self)
  end
  core.redraw = true
end

function PTYClient:send_input(text)
  if not text or text == "" then return end
  local f = io.open(self.file_in, "ab")
  if f then
    f:write(text)
    f:flush()
    f:close()
  end
end

function PTYClient:send_resize(cols, rows)
  self.cols = cols or 120
  self.rows = rows or 30
  local f = io.open(self.file_cmd, "w")
  if f then
    f:write(string.format('{"action": "resize", "cols": %d, "rows": %d}\n', self.cols, self.rows))
    f:flush()
    f:close()
  end
end

function PTYClient:send_interrupt()
  -- 1. Sinal estruturado no pty_cmd.json
  local f = io.open(self.file_cmd, "w")
  if f then
    f:write('{"action": "interrupt"}\n')
    f:flush()
    f:close()
  end
  -- 2. Injeção direta de byte \x03 (ETX / Ctrl+C) no stdin
  self:send_input("\x03\r\n")
end

function PTYClient:clear_screen()
  self.lines = {}
  self.current_line = {}
  self.scroll_y = 0
  if self.parser and self.parser.reset_style then
    self.parser:reset_style()
  end
  core.redraw = true
end

function PTYClient:poll_handshake()
  return self:poll()
end

function PTYClient:close()
  if self.is_connected then
    local f = io.open(self.file_cmd, "w")
    if f then
      f:write('{"action": "shutdown"}\n')
      f:flush()
      f:close()
    end
  end
  self.is_connected = false
  self._handshake_done = false
  if self.on_exit then pcall(self.on_exit, 0) end
  core.redraw = true
end

rawset(_G, "PTYClient", PTYClient)
rawset(_G, "_DOXOADE_PTY_CLIENT", PTYClient)
return PTYClient
