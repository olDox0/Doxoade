-- ============================================================================
-- 🩹 DOXLY MODY PATCH BRIDGE — MOTOR CIRÚRGICO COMPLETO (V5 SOBERANO)
-- ============================================================================
local core = require "core"
local command = require "core.command"
local keymap = require "core.keymap"
local DocView = require "core.docview"

local sep = PATHSEP or "/"

local rencache = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)
local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)

local function draw_rect_safe(x, y, w, h, color)
  if not color or type(color) ~= "table" then color = { 128, 128, 128, 255 } end
  if rencache and rencache.draw_rect then
    rencache.draw_rect(x, y, w, h, color)
  elseif native_renderer and native_renderer.draw_rect then
    native_renderer.draw_rect(x, y, w, h, color)
  end
end

-- ============================================================================
-- 1. TABELA DE ESTADO GLOBAL UNIFICADO
-- ============================================================================
local ModyState = {
  patch_file     = nil,
  project_root   = nil,
  target_files   = {},
  status         = "IDLE",    -- IDLE | DETECTED | SIMULATING | APPLICABLE | CONFLICT | APPLIED | ROLLBACK
  shadow_dir     = nil,
  file_markers   = {},        -- [caminho_normalizado] = { [linha] = true }
  first_lines    = {},        -- [caminho_normalizado] = primeira_linha
  hunks_summary  = {
    total = 0,
    applied = 0,
    idempotent = 0,
    failed = 0,
  },
  last_output    = "",
  is_running     = false,
}
rawset(_G, "_DOXOADE_MODY_STATE", ModyState)

-- ============================================================================
-- 2. RESOLUÇÃO DE RAIZ E AMBIENTE PYTHON
-- ============================================================================
local function resolve_project_root()
  local user_dir = USERDIR or "."
  local py_anchor = user_dir .. sep .. ".doxoade" .. sep .. "python_path.txt"
  local finfo = system.get_file_info(py_anchor)
  if finfo and finfo.type == "file" then
    local f = io.open(py_anchor, "r")
    if f then
      local py_exe = (f:read("*l") or ""):gsub("[\r\n]", "")
      f:close()
      if py_exe ~= "" and system.get_file_info(py_exe) then
        local pdir = py_exe:match("^(.*)[/\\]Scripts[/\\]") or py_exe:match("^(.*)[/\\]bin[/\\]") or py_exe:match("^(.*)[/\\]")
        if pdir and system.get_file_info(pdir) then
          local root = pdir:match("^(.*)[/\\]%.?venv$") or pdir:match("^(.*)[/\\]env$")
          if root then pdir = root end
          local norm = (system.absolute_path(pdir) or pdir):gsub("\\", "/")
          if not norm:find("test_deploy") and not norm:find("sandbox") then
            return norm, py_exe:gsub("/", "\\")
          end
        end
      end
    end
  end

  if core.project_directories and #core.project_directories > 0 then
    for _, p in ipairs(core.project_directories) do
      local p_str = tostring(type(p) == "table" and (p.path or p.name) or p)
      local norm = (system.absolute_path(p_str) or p_str):gsub("\\", "/")
      if not norm:find("test_deploy") and not norm:find("sandbox") then
        return norm, "python"
      end
    end
  end

  local cwd = (system.absolute_path(".") or "."):gsub("\\", "/")
  return cwd, "python"
end

-- ============================================================================
-- 3. DETECTOR DE ARQUIVO .PATCH
-- ============================================================================
local function detect_active_patch_source()
  local root, _ = resolve_project_root()
  ModyState.project_root = root

  local av = core.active_view
  local doc = av and av.doc
  if doc and doc.filename then
    local fn = doc.filename:lower():gsub("\\", "/")
    if fn:find("%.patch$") or fn:find("%.diff$") or fn:find("patch_diff%.txt$") then
      return (system.absolute_path(doc.filename) or doc.filename):gsub("\\", "/"), doc, "Aba Ativa (" .. (doc.filename:match("[^/\\]+$") or doc.filename) .. ")"
    end
  end

  local candidates = {
    { path = root .. "/patch_diff.patch", label = "patch_diff.patch (Raiz)" },
    { path = root .. "/patch_diff.diff",  label = "patch_diff.diff (Raiz)" },
    { path = root .. "/patch_diff.txt",   label = "patch_diff.txt (Raiz)" },
    { path = (USERDIR or ".") .. "/.doxoade/dumppot.txt", label = "dumppot.txt (Pot Global)" },
  }

  for _, cand in ipairs(candidates) do
    local info = system.get_file_info(cand.path)
    if info and info.type == "file" and (info.size or 0) > 10 then
      return cand.path:gsub("\\", "/"), nil, cand.label
    end
  end

  return nil, nil, nil
end

-- ============================================================================
-- 4. PARSER DE HUNKS: EXTRAI ARQUIVOS E LINHAS EXATAS A ALTERAR
-- ============================================================================
local function extract_hunk_lines_from_diff(diff_content, root_dir)
  local targets = {}
  local seen = {}
  local markers = {}
  local first_lines = {}
  root_dir = (root_dir or ModyState.project_root or "."):gsub("\\", "/")

  local current_full_path = nil

  for line in diff_content:gmatch("[^\r\n]+") do
    local b_path = line:match("^%+%+%+%s+[ab]/([^\t\r\n]+)") or line:match("^%+%+%+%s+([^\t\r\n]+)")
    if not b_path then
      b_path = line:match("^diff%s+%-%-git%s+%S+%s+[b]/([^\t\r\n]+)")
    end

    if b_path and b_path ~= "/dev/null" then
      local clean_rel = b_path:gsub('^["\']', ''):gsub('["\']$', ''):gsub("^b/", ""):gsub("\\", "/")
      current_full_path = (root_dir .. "/" .. clean_rel):gsub("\\", "/"):lower()

      if not seen[current_full_path] then
        seen[current_full_path] = true
        markers[current_full_path] = {}
        local finfo = system.get_file_info(root_dir .. "/" .. clean_rel)
        table.insert(targets, {
          relative_path = clean_rel,
          full_path     = (root_dir .. "/" .. clean_rel):gsub("\\", "/"),
          exists        = (finfo ~= nil and finfo.type == "file"),
          size          = finfo and finfo.size or 0,
        })
      end
    end

    if current_full_path then
      local old_start, old_count = line:match("^@@%s+%-(%d+),?(%d*)")
      if old_start then
        local st = tonumber(old_start) or 1
        local cnt = tonumber(old_count) or 1
        if cnt == 0 then cnt = 1 end

        if not first_lines[current_full_path] then
          first_lines[current_full_path] = st
        end

        for l = st, st + cnt - 1 do
          markers[current_full_path][l] = true
        end
      end
    end
  end

  return targets, markers, first_lines
end

-- ============================================================================
-- 5. MECANISMO DE BUSCA E RECARGA DE ARQUIVOS (SEM DUPLICAÇÃO DE ABAS)
-- ============================================================================
local function find_existing_doc(file_path)
  if not file_path or not core.docs then return nil end
  local target_norm = (system.absolute_path(file_path) or file_path):gsub("\\", "/"):lower()
  local target_tail = target_norm:match("[^/]+$")

  for _, d in ipairs(core.docs) do
    if d.filename then
      local d_norm = (system.absolute_path(d.filename) or d.filename):gsub("\\", "/"):lower()
      if d_norm == target_norm or d_norm:sub(-#target_norm) == target_norm or target_norm:sub(-#d_norm) == d_norm then
        return d
      end
      if target_tail and d_norm:match("[^/]+$") == target_tail then
        return d
      end
    end
  end
  return nil
end

local function reload_doc_from_disk(doc)
  if not doc or not doc.filename then return false end
  local clean = (system.absolute_path(doc.filename) or doc.filename):gsub("\\", "/")
  local f = io.open(clean, "r")
  if not f then return false end
  local content = f:read("*a")
  f:close()

  if content then
    local l1, c1, l2, c2 = 1, 1, 1, 1
    if doc.get_selection then l1, c1, l2, c2 = doc:get_selection(true) end
    doc:remove(1, 1, #doc.lines, #doc.lines[#doc.lines] + 1)
    doc:insert(1, 1, content)
    if doc.clean then doc:clean() end
    if doc.set_selection then pcall(doc.set_selection, doc, l1, c1, l2, c2) end
    core.redraw = true
    return true
  end
  return false
end

local function open_file_in_editor(file_path, line_no)
  if not file_path then return nil end
  local clean = (system.absolute_path(file_path) or file_path):gsub("\\", "/")
  local finfo = system.get_file_info(clean)
  if not finfo or finfo.type ~= "file" then return nil end

  local doc = find_existing_doc(clean)
  if not doc then
    local ok_doc, new_doc = pcall(core.open_doc, clean)
    if ok_doc and new_doc then doc = new_doc end
  end
  if not doc then return nil end

  local finder = rawget(_G, "DOXOADE_FIND_VIEW_FOR_DOC")
  local existing_view, existing_leaf = finder and finder(doc)
  local target_view = existing_view

  if existing_view and existing_leaf then
    existing_leaf.active_view = existing_view
    if core.root_view and core.root_view.set_active_node then
      pcall(core.root_view.set_active_node, core.root_view, existing_leaf)
    end
    if core.set_active_view then
      pcall(core.set_active_view, existing_view)
    end
  else
    local opener = rawget(_G, "DOXOADE_OPEN_IN_NEW_TAB")
    if type(opener) == "function" then
      pcall(opener, doc)
    elseif core.root_view and core.root_view.open_doc then
      pcall(core.root_view.open_doc, core.root_view, doc)
    end
    local v, _ = finder and finder(doc)
    target_view = v
  end

  if line_no and tonumber(line_no) and doc.set_selection then
    local ln = tonumber(line_no)
    pcall(doc.set_selection, doc, ln, 1, ln, 1)
    if target_view and target_view.scroll_to_line then
      pcall(target_view.scroll_to_line, target_view, ln, true)
    end
  end

  core.redraw = true
  return target_view, doc
end

-- Tolerância inteligente a caminhos para recuperar as marcações de linha
local function get_markers_for_doc(doc)
  if not doc or not doc.filename or not ModyState.file_markers then return nil end
  local clean = (system.absolute_path(doc.filename) or doc.filename):gsub("\\", "/"):lower()
  local fn_tail = clean:match("[^/]+$")

  for path_key, markers in pairs(ModyState.file_markers) do
    if clean == path_key or clean:sub(-#path_key) == path_key or path_key:sub(-#clean) == clean then
      return markers
    end
    if fn_tail and path_key:match("[^/]+$") == fn_tail then
      return markers
    end
  end
  return nil
end

-- ============================================================================
-- 6. IDENTIFICAÇÃO E CARGA DO PATCH
-- ============================================================================
local function identify_and_load_patch(silent)
  local patch_path, active_doc, patch_label = detect_active_patch_source()
  if not patch_path then
    ModyState.status = "IDLE"
    ModyState.patch_file = nil
    ModyState.target_files = {}
    if not silent and core.log then
      core.log("⚠️ [MODY] Nenhum arquivo patch_diff.patch ou diff ativo localizado.")
    end
    return false
  end

  local content = ""
  if active_doc and active_doc.lines then
    content = table.concat(active_doc.lines)
  else
    local f = io.open(patch_path, "r")
    if f then
      content = f:read("*a") or ""
      f:close()
    end
  end

  if content == "" or not (content:find("%+") or content:find("%-")) then
    ModyState.status = "IDLE"
    if not silent and core.log then
      core.log(string.format("⚠️ [MODY] Patch '%s' está vazio ou sem marcas (+/-).", tostring(patch_label or patch_path)))
    end
    return false
  end

  local targets, markers, first_lines = extract_hunk_lines_from_diff(content, ModyState.project_root)
  ModyState.patch_file   = patch_path
  ModyState.target_files = targets
  ModyState.file_markers = markers
  ModyState.first_lines  = first_lines
  ModyState.status       = "DETECTED"

  if not silent and core.log then
    core.log(string.format("🩹 [MODY] Origem: %s | %d arquivo(s) alvo", tostring(patch_label or patch_path), #targets))
    for i, t in ipairs(targets) do
      local st_icon = t.exists and "📄" or "✨ [NOVO]"
      core.log(string.format("   ↳ %d. %s %s", i, st_icon, t.relative_path))
    end
  end

  core.redraw = true
  return true
end

-- ============================================================================
-- 7. MOTOR DE SIMULAÇÃO (DRY-RUN SHADOW) COM TIMEOUT DE 2 MINUTOS
-- ============================================================================
local function run_mody_simulation()
  if ModyState.is_running then
    core.log("⏳ [MODY] Simulação já em andamento, aguarde...")
    return
  end

  local patch_path, _, patch_label = detect_active_patch_source()
  if not identify_and_load_patch(true) then
    core.log("⚠️ [MODY] Impossível simular: nenhum patch com alterações válidas foi encontrado.")
    return
  end

  local root, py_exe = resolve_project_root()
  local patch_file = ModyState.patch_file
  local shadow_dir = (root .. "/.doxoade/mody_patch"):gsub("\\", "/")
  ModyState.shadow_dir = shadow_dir

  local diag_dir = (USERDIR or ".") .. sep .. ".doxoade" .. sep .. "diagnostics"
  pcall(function() system.mkdir(diag_dir) end)
  
  local out_log   = (diag_dir .. sep .. "mody_exec_output.txt"):gsub("\\", "/")
  local runner_py = (diag_dir .. sep .. "run_mody_shadow.py"):gsub("\\", "/")
  pcall(os.remove, out_log)
  pcall(os.remove, runner_py)

  local script_content = string.format([=[# -*- coding: utf-8 -*-
import sys, subprocess
from pathlib import Path

py_exe = sys.executable
root_dir = Path(%q)
patch_file = Path(%q)
shadow_dir = Path(%q)
out_log = Path(%q)

cmd = [
    py_exe, "-m", "doxoade", "mody", "patch",
    str(patch_file),
    "--shadow",
    "--shadow-dir", str(shadow_dir),
]

try:
    res = subprocess.run(
        cmd,
        cwd=str(root_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )
    full_output = (res.stdout or "")
    if res.stderr:
        full_output += "\n--- STDERR ---\n" + res.stderr
    out_log.write_text(full_output, encoding="utf-8")
except Exception as e:
    out_log.write_text(f"ERRO FATAL NO RUNNER: {e}", encoding="utf-8")
]=], root, patch_file, shadow_dir, out_log)

  local f_run = io.open(runner_py, "w")
  if not f_run then
    core.log("❌ [MODY] Falha ao criar despachante em: " .. runner_py)
    return
  end
  f_run:write(script_content)
  f_run:close()

  ModyState.status = "SIMULATING"
  ModyState.is_running = true
  core.redraw = true

  core.log(string.format("🔬 [MODY SHADOW] Simulação iniciada via: %s", tostring(patch_label or patch_file)))

  local direct_cmd = string.format('"%s" "%s"', py_exe:gsub("/", "\\"), runner_py:gsub("/", "\\"))

  core.add_thread(function()
    local t0 = (system.get_time and system.get_time()) or os.clock()
    pcall(system.exec, direct_cmd)

    local finished = false
    local content = ""

    -- ⏱️ TIMEOUT DE 2 MINUTOS (2400 iterações x 0.05s)
    for _ = 1, 2400 do
      coroutine.yield(0.05)
      local finfo = system.get_file_info(out_log)
      if finfo and (finfo.size or 0) > 10 then
        local f = io.open(out_log, "r")
        if f then
          content = f:read("*a") or ""
          f:close()
          if content:find("Resumo:") or content:find("SUMMARY") or 
             content:find("aprovada") or content:find("Cirurgia cancelada") or 
             content:find("ERRO") or content:find("Traceback") then
            finished = true
            break
          end
        end
      end
    end

    ModyState.is_running = false
    ModyState.last_output = content
    local t_end = (system.get_time and system.get_time()) or os.clock()
    local elapsed_ms = math.floor(((t_end - t0) or 0) * 1000)

    if finished then
      local applied = tonumber(content:match("Resumo:%s*(%d+)%s+hunk") or content:match("(%d+)%s+aplicados")) or 0
      local failed  = tonumber(content:match("(%d+)%s+falhas") or content:match("(%d+)%s+rejeitados")) or 0
      local idem    = tonumber(content:match("(%d+)%s+idempotentes")) or 0
      local is_approved = content:find("aprovada") ~= nil

      ModyState.hunks_summary.applied = applied
      ModyState.hunks_summary.failed = failed
      ModyState.hunks_summary.idempotent = idem
      ModyState.hunks_summary.total = applied + failed + idem

      if (failed == 0 and (applied > 0 or idem > 0)) or is_approved then
        ModyState.status = "APPLICABLE"
        core.log(string.format("✔ [MODY SHADOW] Cirurgia 100 por cento Aprovada em %dms! (%d válidos, %d falhas)", 
          tonumber(elapsed_ms) or 0, tonumber(applied) or 0, tonumber(failed) or 0))
        core.log("   📁 Sandbox pronto em: .doxoade/mody_patch/")

        -- Abre o arquivo na aba principal e foca na linha alterada
        if #ModyState.target_files > 0 then
          for _, target in ipairs(ModyState.target_files) do
            if target.exists and target.full_path then
              local first_ln = ModyState.first_lines and ModyState.first_lines[target.full_path:lower()] or 1
              local view, doc = open_file_in_editor(target.full_path, first_ln)
              if view and doc then
                core.log(string.format("📂 [MODY PREVIEW] Aberto na aba principal: %s (Hunk em L%d)", target.relative_path, first_ln))
              end
            end
          end
        end
      else
        ModyState.status = "CONFLICT"
        core.log(string.format("❌ [MODY SHADOW] Cirurgia com conflito (%d falhas) em %dms", 
          tonumber(failed) or 0, tonumber(elapsed_ms) or 0))
        local printed = 0
        for line in content:gmatch("[^\r\n]+") do
          local s = line:gsub("^%s+", "")
          if s:find("Contexto insuficiente") or s:find("REJEITADO") or s:find("ERRO") or s:find("Error") then
            if printed < 6 then
              core.log("   ↳ " .. tostring(s))
              printed = printed + 1
            end
          end
        end
      end
    else
      ModyState.status = "CONFLICT"
      core.log(string.format("⚠️ [MODY SHADOW] Timeout de resposta (%dms).", tonumber(elapsed_ms) or 0))
    end

    core.redraw = true
  end)
end

-- ============================================================================
-- 8. EXECUÇÃO REAL COM --APPLY E ROLLBACK (COM POLLING E RECARGA NA RAM)
-- ============================================================================
local function apply_mody_patch()
  if ModyState.status ~= "APPLICABLE" then
    core.log("⚠️ [MODY APPLY] Execute primeiro a simulação (dry-run) para validar a cirurgia.")
    return
  end

  local root, py_exe = resolve_project_root()
  local patch_file = ModyState.patch_file
  if not patch_file then return end

  core.log("⚡ [MODY APPLY] Aplicando cirurgia em disco...")

  local diag_dir = (USERDIR or ".") .. sep .. ".doxoade" .. sep .. "diagnostics"
  local apply_log = (diag_dir .. sep .. "mody_apply_output.txt"):gsub("\\", "/")
  local runner_py = (diag_dir .. sep .. "run_mody_apply.py"):gsub("\\", "/")
  pcall(os.remove, apply_log)
  pcall(os.remove, runner_py)

  local script_content = string.format([=[# -*- coding: utf-8 -*-
import sys, subprocess
from pathlib import Path

py_exe = sys.executable
root_dir = Path(%q)
patch_file = Path(%q)
apply_log = Path(%q)

try:
    res = subprocess.run(
        [py_exe, "-m", "doxoade", "mody", "patch", str(patch_file), "--apply"],
        cwd=str(root_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )
    full_output = (res.stdout or "")
    if res.stderr:
        full_output += "\n--- STDERR ---\n" + res.stderr
    apply_log.write_text(full_output, encoding="utf-8")
except Exception as e:
    apply_log.write_text(f"ERRO FATAL APPLY: {e}", encoding="utf-8")
]=], root, patch_file, apply_log)

  local f = io.open(runner_py, "w")
  if not f then
    core.log("❌ [MODY APPLY] Falha ao criar despachante em: " .. runner_py)
    return
  end
  f:write(script_content)
  f:close()

  core.add_thread(function()
    pcall(system.exec, string.format('"%s" "%s"', py_exe:gsub("/", "\\"), runner_py:gsub("/", "\\")))

    -- ⏱️ Polling real aguardando o término da escrita em disco
    local finished = false
    local content = ""
    for _ = 1, 2400 do
      coroutine.yield(0.05)
      local finfo = system.get_file_info(apply_log)
      if finfo and (finfo.size or 0) > 10 then
        local fl = io.open(apply_log, "r")
        if fl then
          content = fl:read("*a") or ""
          fl:close()
          if content:find("aplicadas com sucesso") or content:find("Cirurgia consolidada") or
             content:find("Cirurgia cancelada") or content:find("ERRO") or content:find("Traceback") then
            finished = true
            break
          end
        end
      end
    end

    if finished and (content:find("aplicadas com sucesso") or content:find("Cirurgia consolidada")) then
      -- 🎯 RECARGA REAL DOS BUFFERS NA MEMÓRIA DO LITE XL
      local reloaded_count = 0
      for _, target in ipairs(ModyState.target_files) do
        if target.full_path then
          local doc = find_existing_doc(target.full_path)
          if doc then
            reload_doc_from_disk(doc)
            reloaded_count = reloaded_count + 1
          else
            open_file_in_editor(target.full_path)
          end
        end
      end

      ModyState.status = "APPLIED"
      ModyState.file_markers = {} -- Limpa as marcas âmbar de simulação pois já foi aplicado
      core.log(string.format("✅ [MODY APPLY] Cirurgia consolidada com sucesso e %d arquivo(s) recarregado(s) em tela! (Backup .bak preservado)", reloaded_count))
    else
      core.log("❌ [MODY APPLY] Falha na efetivação do patch em disco:")
      for line in content:gmatch("[^\r\n]+") do
        if line:find("ERRO") or line:find("rejeitados") or line:find("STDERR") then
          core.log("   ↳ " .. line:gsub("^%s+", ""))
        end
      end
    end
    core.redraw = true
  end)
end

local function rollback_mody_patch()
  local restored = 0
  for _, target in ipairs(ModyState.target_files) do
    local bak_file = target.full_path .. ".bak"
    local finfo = system.get_file_info(bak_file)
    if finfo and finfo.type == "file" then
      local f_bak = io.open(bak_file, "r")
      if f_bak then
        local content = f_bak:read("*a")
        f_bak:close()
        local f_orig = io.open(target.full_path, "w")
        if f_orig then
          f_orig:write(content)
          f_orig:close()
          restored = restored + 1

          -- 🎯 Recarrega imediatamente o buffer em memória
          local doc = find_existing_doc(target.full_path)
          if doc then
            reload_doc_from_disk(doc)
          else
            open_file_in_editor(target.full_path)
          end
        end
      end
    end
  end

  if restored > 0 then
    ModyState.status = "ROLLBACK"
    ModyState.file_markers = {}
    core.log(string.format("💾 [MODY ROLLBACK] %d arquivo(s) restaurados com sucesso do backup .bak e atualizados em tela!", restored))
  else
    core.log("⚠️ [MODY ROLLBACK] Nenhum arquivo de backup .bak encontrado para restaurar.")
  end
  core.redraw = true
end

local function clear_mody_markers()
  ModyState.status = "IDLE"
  ModyState.file_markers = {}
  ModyState.first_lines = {}
  core.log("🧹 [MODY] Realces cirúrgicos limpos.")
  core.redraw = true
end

-- ============================================================================
-- 9. RENDERIZADOR DE DESTAQUE CIRÚRGICO NO ARQUIVO ALVO (GUTTER & BODY)
-- ============================================================================
local orig_draw_line_body = DocView.draw_line_body
function DocView:draw_line_body(line_idx, x, y)
  local doc = self.doc
  if doc and doc.filename and ModyState.status == "APPLICABLE" then
    local markers = get_markers_for_doc(doc)
    if markers and markers[line_idx] then
      local line_h = self:get_line_height()
      local w = self.size.x
      -- Realce Âmbar Sutil: Fundo translúcido + Barra Lateral Sólida de 3px
      draw_rect_safe(x, y, w, line_h, { 234, 179, 8, 28 })
      draw_rect_safe(x, y, 3, line_h, { 234, 179, 8, 240 })
    end
  end
  return orig_draw_line_body(self, line_idx, x, y)
end

local orig_draw_line_gutter = DocView.draw_line_gutter
function DocView:draw_line_gutter(line_idx, x, y, width)
  local res = orig_draw_line_gutter and orig_draw_line_gutter(self, line_idx, x, y, width) or 0
  local doc = self.doc
  if doc and doc.filename and ModyState.status == "APPLICABLE" then
    local markers = get_markers_for_doc(doc)
    if markers and markers[line_idx] then
      local line_h = self.get_line_height and self:get_line_height() or 16
      local gw = (self.get_gutter_width and self:get_gutter_width()) or width or 40
      draw_rect_safe(x + gw - 3, y, 3, line_h, { 234, 179, 8, 255 })
    end
  end
  return res
end

-- ============================================================================
-- 10. COMANDOS REGISTRADOS
-- ============================================================================
command.add(nil, {
  ["doxoade:mody-detect-patch"] = function()
    identify_and_load_patch(false)
  end,

  ["doxoade:mody-open-patch-file"] = function()
    local root, _ = resolve_project_root()
    local patch_path = root .. "/patch_diff.patch"
    if not system.get_file_info(patch_path) then
      local f = io.open(patch_path, "w")
      if f then
        f:write("# 🩹 Cole seu diff unificado aqui para o Mody Patch\n")
        f:close()
      end
    end
    open_file_in_editor(patch_path)
    core.log("📄 [MODY] patch_diff.patch aberto.")
  end,

  ["doxoade:mody-simulate-dryrun"] = function()
    run_mody_simulation()
  end,

  ["doxoade:mody-apply-patch"] = function()
    apply_mody_patch()
  end,

  ["doxoade:mody-rollback-patch"] = function()
    rollback_mody_patch()
  end,

  ["doxoade:mody-clear-markers"] = function()
    clear_mody_markers()
  end,
})

keymap.add({
  ["ctrl+alt+m"]       = "doxoade:mody-simulate-dryrun",
  ["ctrl+alt+shift+a"] = "doxoade:mody-apply-patch",
  ["ctrl+alt+shift+z"] = "doxoade:mody-rollback-patch",
})

if core.log then
  core.log("🩹 [MODY BRIDGE V5] Motor com Recarga Dinâmica em Memória + Destaque Robusto ativo.")
end
