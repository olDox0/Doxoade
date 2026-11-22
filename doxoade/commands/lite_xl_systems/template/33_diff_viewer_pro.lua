-- ============================================================================
-- 🎨 DOXLY DIFF VIEWER PRO — VISUALIZAÇÃO ELEGANTE DE DIFFS (PARTE 1)
-- ============================================================================
local core = require "core"
local style = require "core.style"
local syntax = require "core.syntax"
local DocView = require "core.docview"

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
-- 1. CORES EXCLUSIVAS (IMUNES A OVERRIDES DE OUTROS TEMPLATES)
-- ============================================================================
local DIFF_THEME = {
  ADD_BG    = { 34, 197, 94, 32 },    -- Fundo verde translúcido suave
  ADD_STRIP = { 34, 197, 94, 255 },   -- Barra sólida verde esmeralda
  ADD_TEXT  = { 134, 249, 182, 255 }, -- Texto verde menta legível (#86EFAC)

  DEL_BG    = { 239, 68, 68, 32 },    -- Fundo vermelho translúcido suave
  DEL_STRIP = { 239, 68, 68, 255 },   -- Barra sólida vermelho coral
  DEL_TEXT  = { 252, 165, 165, 255 }, -- Texto coral legível (#FCA5A5)

  HUNK_BG   = { 56, 189, 248, 42 },   -- Fundo azul translúcido
  HUNK_STRIP= { 56, 189, 248, 255 },  -- Barra sólida azul ciano
  HUNK_TEXT = { 125, 211, 252, 255 }, -- Texto ciano (#7DD3FC)

  META_TEXT = { 167, 109, 250, 255 }, -- diff --git (lavanda)
  DIM_TEXT  = { 156, 163, 125, 255 }, -- index, ---, +++ (cinza metálico suave)
}

-- Registra tokens com nomes únicos no style.syntax para blindar contra colisões
style.syntax = style.syntax or {}
style.syntax["diff_add"]  = DIFF_THEME.ADD_TEXT
style.syntax["diff_del"]  = DIFF_THEME.DEL_TEXT
style.syntax["diff_hunk"] = DIFF_THEME.HUNK_TEXT
style.syntax["diff_meta"] = DIFF_THEME.META_TEXT
style.syntax["diff_dim"]  = DIFF_THEME.DIM_TEXT

-- ============================================================================
-- 2. GRAMÁTICA DE SINTAXE SOVEREIGN PARA DIFF / PATCH
-- ============================================================================
syntax.add {
  name = "Diff",
  files = { "%.diff$", "%.patch$", "%.diff%.md$" },
  comment = "#",
  patterns = {
    { pattern = "^@@.-@@.*",                 type = "diff_hunk" },
    { pattern = "^diff%s+.*",                type = "diff_meta" },
    { pattern = "^index%s+.*",               type = "diff_dim"  },
    { pattern = "^%+%+%+%s+.*",              type = "diff_dim"  },
    { pattern = "^%-%-%-%s+.*",              type = "diff_dim"  },
    { pattern = "^commit%s+%x+.*",           type = "diff_meta" },
    { pattern = "^Author:%s+.*",             type = "diff_dim"  },
    { pattern = "^Date:%s+.*",               type = "diff_dim"  },
    { pattern = "^%+[^\r\n]*",               type = "diff_add"  }, -- Verde exclusivo
    { pattern = "^%-[^\r\n]*",               type = "diff_del"  }, -- Vermelho exclusivo
    { pattern = "^%s.*",                     type = "normal"    },
  },
  symbols = {}
}

-- ============================================================================
-- 3. DETECTOR DE CONTEXTO DIFF (Suporte a dumppot.txt, .diff, .md)
-- ============================================================================
local function is_diff_context(doc)
  if not doc then return false end
  if doc.syntax and doc.syntax.name == "Diff" then return true end
  if doc.filename then
    local fn = doc.filename:lower()
    if fn:find("%.diff$") or fn:find("%.patch$") or fn:find("%.diff%.md$")
       or fn:find("dumppot%.txt$") or fn:find("%.doxpot$") or fn:find("%.pot$") then
      return true
    end
  end
  if doc.lines and doc.lines[1] and (doc.lines[1]:find("BACKUP DIFF") or doc.lines[1]:find("^```diff")) then
    return true
  end
  return false
end

-- ============================================================================
-- 4. RENDERIZADOR DE FUNDO: TRANSLÚCIDO SUAVE + BARRAS LATERAIS
-- ============================================================================
local orig_draw_line_body = DocView.draw_line_body
function DocView:draw_line_body(line_idx, x, y)
  local doc = self.doc
  if doc and doc.lines and doc.lines[line_idx] and is_diff_context(doc) then
    local line_text = doc.lines[line_idx]
    local b1 = line_text:byte(1)
    local b2 = line_text:byte(2)
    local b3 = line_text:byte(3)
    local line_h = self:get_line_height()
    local w = self.size.x

    if b1 == 43 and b2 ~= 43 then
      -- Linha '+' (Adição): Fundo verde suave + barra lateral esmeralda
      draw_rect_safe(x, y, w, line_h, DIFF_THEME.ADD_BG)
      draw_rect_safe(x, y, 3, line_h, DIFF_THEME.ADD_STRIP)
    elseif b1 == 45 and b2 ~= 45 then
      -- Linha '-' (Remoção): Fundo vermelho suave + barra lateral coral
      draw_rect_safe(x, y, w, line_h, DIFF_THEME.DEL_BG)
      draw_rect_safe(x, y, 3, line_h, DIFF_THEME.DEL_STRIP)
    elseif b1 == 64 and b2 == 64 then
      -- Linha '@@' (Hunk): Fundo azul suave + barra lateral ciano
      draw_rect_safe(x, y, w, line_h, DIFF_THEME.HUNK_BG)
      draw_rect_safe(x, y, 3, line_h, DIFF_THEME.HUNK_STRIP)
    elseif (b1 == 43 and b2 == 43 and b3 == 43) or (b1 == 45 and b2 == 45 and b3 == 45) then
      -- Linhas '+++' e '---' (Metadados neutros)
      draw_rect_safe(x, y, w, line_h, { 45, 45, 55, 30 })
    end
  end

  return orig_draw_line_body(self, line_idx, x, y)
end

-- ============================================================================
-- 5. INDICADORES NA CALHA (GUTTER ACCENTS)
-- ============================================================================
local orig_draw_line_gutter = DocView.draw_line_gutter
function DocView:draw_line_gutter(line_idx, x, y, width)
  local res = orig_draw_line_gutter and orig_draw_line_gutter(self, line_idx, x, y, width) or 0
  local doc = self.doc

  if doc and doc.lines and doc.lines[line_idx] and is_diff_context(doc) then
    local line_text = doc.lines[line_idx]
    local b1 = line_text:byte(1)
    local b2 = line_text:byte(2)
    local line_h = self.get_line_height and self:get_line_height() or 16
    local gw = (self.get_gutter_width and self:get_gutter_width()) or width or 40
    local marker_x = x + gw - 3

    if b1 == 43 and b2 ~= 43 then
      draw_rect_safe(marker_x, y, 3, line_h, DIFF_THEME.ADD_STRIP)
    elseif b1 == 45 and b2 ~= 45 then
      draw_rect_safe(marker_x, y, 3, line_h, DIFF_THEME.DEL_STRIP)
    elseif b1 == 64 and b2 == 64 then
      draw_rect_safe(marker_x, y, 3, line_h, DIFF_THEME.HUNK_STRIP)
    end
  end

  return res
end

if core.log then
  core.log("🎨 [DIFF PRO V2] Sintaxe blindada com tokens exclusivos e suporte a dumppot.")
end
