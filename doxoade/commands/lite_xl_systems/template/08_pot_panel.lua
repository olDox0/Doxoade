-- doxoade/commands/lite_xl_systems/template/08_pot_panel.lua
--[[
  📝 DOXOADE DUMPPOT & SCRATCHPAD ENGINE (V2.1 Estável)
  - Scratchpad persistente integrado (.doxoade/dumppot.txt e cheat_sheet.txt).
  - Destacador de sintaxe Markdown multi-linguagem.
  - Abertura rápida no painel direito.
]]
local core    = require "core"
local common  = require "core.common"
local DocView = require "core.docview"
local command = require "core.command"

local user_dir = USERDIR or "."
local sep = PATHSEP or "/"
local doxoade_cfg_dir = user_dir .. sep .. ".doxoade"
pcall(function() system.mkdir(doxoade_cfg_dir) end)

local dumppot_file = doxoade_cfg_dir .. sep .. "dumppot.txt"
local cheat_sheet_file = doxoade_cfg_dir .. sep .. "cheat_sheet.txt"

-- Garante sintaxe Dumppot Markdown
pcall(function()
  local syntax = require "core.syntax"
  syntax.add {
    name = "Dumppot Markdown",
    files = { "dumppot%.txt$", "cheat_sheet%.txt$", "%.doxpot$", "%.pot$" },
    comment = "#",
    patterns = {
      { pattern = { "```%s*lua", "```" },        type = "string",   syntax = ".lua" },
      { pattern = { "```%s*python", "```" },     type = "string",   syntax = ".py" },
      { pattern = { "```%s*c", "```" },          type = "string",   syntax = ".c" },
      { pattern = { "```%s*json", "```" },       type = "string",   syntax = ".json" },
      { pattern = { "```", "```" },              type = "string" },
      { pattern = "^#+%s.*",                     type = "keyword" },
      { pattern = "`.-`",                        type = "keyword2" },
      { pattern = "%*%*.-%*%*",                  type = "keyword" },
      { pattern = "https?://%S+",                type = "operator" },
      { pattern = "^===+.*===+",                 type = "keyword" },
      { pattern = "^%-%-%-+.*",                  type = "comment" },
    },
    symbols = {}
  }
end)

local function get_doc_leaves(n, list)
  list = list or {}
  if not n then return list end
  if n.type == "leaf" and not n.locked then
    table.insert(list, n)
  elseif n.type ~= "leaf" then
    get_doc_leaves(n.a, list)
    get_doc_leaves(n.b, list)
  end
  return list
end

local function get_or_create_right_panel()
  local leaves = get_doc_leaves(core.root_view.root_node)
  if #leaves >= 2 then
    return leaves[#leaves]
  elseif #leaves == 1 then
    return leaves[1]:split("right")
  end
  return core.root_view.root_node:get_primary_node()
end

local function open_in_right_panel(file_path, log_msg)
  local right_node = get_or_create_right_panel()
  local doc = type(file_path) == "string" and core.open_doc(file_path) or file_path
  if not doc then return nil end

  for _, v in ipairs(right_node.views or {}) do
    if v and v.doc == doc then
      right_node.active_view = v
      core.set_active_view(v)
      core.redraw = true
      return v
    end
  end

  local ok_v, view = pcall(DocView, doc)
  if ok_v and view and view.position then
    if right_node.add_view then
      right_node:add_view(view)
    end
    core.set_active_view(view)
    if log_msg then core.log(log_msg) end
    core.redraw = true
    return view
  end
  return nil
end

-- Comandos dedicados ao Dumppot e Cheat Sheet
command.add(nil, {
  ["doxoade:open-dumppot"] = function()
    local doc = core.open_doc(dumppot_file)
    if doc then
      core.root_view:open_doc(doc)
      core.log("📋 Dumppot aberto.")
    end
  end,

  ["doxoade:open-dumppot-right"] = function()
    open_in_right_panel(dumppot_file, "📋 Dumppot aberto no painel direito.")
  end,

  ["doxoade:open-cheat-sheet"] = function()
    local doc = core.open_doc(cheat_sheet_file)
    if doc then
      core.root_view:open_doc(doc)
      core.log("📖 Cheat Sheet aberto.")
    end
  end,
})
