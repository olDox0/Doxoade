#!/usr/bin/env python3
"""Validação Lua do 14_orn_ai_panel.lua — syntax (luac -p) + lógica (lua54)."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "14_orn_ai_panel.lua"
HARNESS  = HERE.parent / "tests" / "orn_panel" / "test_orn_panel_logic.lua"

# Caminhos candidatos do runtime Lua (doxoade doxly lua)
LUA_DIR_CANDIDATES = [
    Path(r"C:\Users\Victor Alexandre\Documents\doxoade_proj\doxoade\venv\Scripts\lua_runtime"),
    HERE / "lua_runtime",
]


def find_lua():
    for d in LUA_DIR_CANDIDATES:
        lua  = d / "lua54.exe"
        luac = d / "luac54.exe"
        if lua.exists() and luac.exists():
            return lua, luac
    return None, None


def _self_test() -> int:
    lua, luac = find_lua()
    if lua is None:
        print("✗ runtime Lua não encontrado. Rode: doxoade doxly lua --install")
        return 1
    print(f"✓ lua54:  {lua}")
    print(f"✓ luac54: {luac}")
    print(f"✓ template: {TEMPLATE} (existe={TEMPLATE.exists()})")
    print(f"✓ harness:  {HARNESS} (existe={HARNESS.exists()})")
    return 0 if TEMPLATE.exists() and HARNESS.exists() else 1


def main() -> int:
    lua, luac = find_lua()
    if lua is None:
        print("❌ runtime Lua não encontrado. Rode: doxoade doxly lua --install")
        return 1

    print("=" * 64)
    print("VALIDAÇÃO LUA — 14_orn_ai_panel.lua")
    print("=" * 64)

    stray = sorted(TEMPLATE.parent.glob("test_*_logic.lua"))
    if stray:
        print(f"❌ harness dentro de template/ (quebra deploy): {stray}")
        return 1
    if not TEMPLATE.exists():
        print(f"❌ template ausente: {TEMPLATE}")
        return 1
    if not HARNESS.exists():
        print(f"❌ harness ausente: {HARNESS}")
        return 1

    # [1] Syntax check — luac -p (não executa)
    print("\n[1] Syntax check (luac54 -p)")
    r = subprocess.run([str(luac), "-p", str(TEMPLATE)],
                       capture_output=True, text=True)
    if r.returncode == 0:
        print("  ✓ sintaxe OK")
    else:
        print("  ✗ ERRO DE SINTAXE:")
        print(r.stderr or r.stdout)   # integral, sem corte
        return 1

    # [2] Teste de lógica — lua54 + harness com mocks
    print("\n[2] Teste de lógica (lua54 + mocks do Lite XL)")
    r2 = subprocess.run([str(lua), str(HARNESS), str(TEMPLATE)],
                        capture_output=True, text=True)
    print(r2.stdout)
    if r2.stderr:
        print("STDERR:")
        print(r2.stderr)
    if r2.returncode != 0:
        print("❌ testes de lógica falharam")
        return 1

    print("=" * 64)
    print("✅ VALIDAÇÃO LUA COMPLETA (sintaxe + lógica)")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(_self_test())
    raise SystemExit(main())
