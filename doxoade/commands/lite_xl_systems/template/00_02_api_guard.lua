-- doxoade/commands/lite_xl_systems/template/00_02_api_guard.lua
-- =============================================================================
-- 🛡️ DOXOADE API GUARD — MOTOR DE CONTRATOS E PROTEÇÃO DE PATCHES (V2.5 Fast-Path)
-- =============================================================================
local core = rawget(_G, "core")
local probe = rawget(_G, "_DOXOADE_API_PROBE")
local API = {
  violations = {},
  disabled_features = {},
  patched_symbols = {},
}

local _api_has_cache = {}
function API.has(symbol_path)
    if _api_has_cache[symbol_path] ~= nil then
        return _api_has_cache[symbol_path]
    end
    local result = true
    if probe and probe.results and probe.results[symbol_path] then
        result = probe.results[symbol_path].status == "present"
    end
    _api_has_cache[symbol_path] = result
    return result
end

local _patch_violation_cache = {}
local _attempted_patches = {}
local _recorded_violations = {}

local _caller_traced = false

function API.patch(spec)
  if type(spec) ~= "table" then return false end
  local patch_id = spec.id or (tostring(spec.target) .. ":" .. tostring(spec.method))

  -- 🔍 [PRODENOV SONDA] Descobre quem está chamando API.patch centenas de vezes
  if not _caller_traced and core and core.log then
    _caller_traced = true
    local trace = debug.traceback("", 2) or ""
    core.log("🔍 [API_GUARD CULPRIT] Origem do patch:\n" .. trace:sub(1, 200))
  end

  -- ⚡ Se este patch já foi tentado nesta sessão (sucesso ou falha), retorna o resultado em O(1)
  -- Zero alocações, zero string.format, zero sobrecarga no Garbage Collector!
  if _attempted_patches[patch_id] ~= nil then
    return _attempted_patches[patch_id]
  end

  local target_table = spec.target
  local method_name = spec.method
  local feature_name = spec.feature or spec.id or "unknown"

  -- 1. Alvo Nulo (Target Nil)
  if not target_table or type(target_table) ~= "table" then
    _attempted_patches[patch_id] = false
    -- Só grava a violação UMA ÚNICA VEZ
    if not _recorded_violations[patch_id] then
      _recorded_violations[patch_id] = true
      table.insert(API.violations, {
        type = "TARGET_NIL",
        id = patch_id,
        feature = feature_name,
        message = string.format("Alvo do patch '%s' é nil.", tostring(patch_id))
      })
    end
    if spec.fallback then pcall(spec.fallback) end
    return false
  end

  -- 2. Método Original Nulo
  local original_method = target_table[method_name]
  if original_method == nil and not spec.allow_nil_original then
    _attempted_patches[patch_id] = false
    if not _recorded_violations[patch_id] then
      _recorded_violations[patch_id] = true
      table.insert(API.violations, {
        type = "ORIGINAL_METHOD_NIL",
        id = patch_id,
        feature = feature_name,
        message = string.format("Método original '%s' é nil (API inexistente/deprecada). Patch abortado com segurança.", tostring(patch_id))
      })
    end
    if core and core.log then
      core.log(string.format("[API GUARD] ⚠ Patch ignorado para evitar falha silenciosa: %s", tostring(patch_id)))
    end
    if spec.fallback then pcall(spec.fallback) end
    return false
  end

  -- 3. Aplicação do Patch Seguro
  target_table[method_name] = function(self, ...)
    return spec.wrapper(original_method, self, ...)
  end

  _attempted_patches[patch_id] = true
  table.insert(API.patched_symbols, patch_id)
  return true
end

rawset(_G, "DOXOADE_API", API)
rawset(_G, "_DOXOADE_API_STATE", {
  probe = probe,
  api = API,
})
