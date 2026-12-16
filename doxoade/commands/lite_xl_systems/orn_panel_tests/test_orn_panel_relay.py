# -*- coding: utf-8 -*-
# doxoade/commands/lite_xl_systems/orn_panel_tests/test_orn_panel_relay.py
"""Roda o harness Lua do modo RELAY do painel ORN com HOME isolado.

Runtime: lua5.4/lua54/lua no PATH, ou o pacote `lupa` (pip install lupa) como fallback.
Rodar:  python -m pytest test_orn_panel_relay.py -v     (ou: python test_orn_panel_relay.py)
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = HERE / "test_orn_panel_relay.lua"
TEMPLATE = HERE.parent / "template" / "14_orn_ai_panel.lua"


def _isolated_home() -> str:
    home = tempfile.mkdtemp(prefix="orn_panel_home_")
    (Path(home) / ".doxoade" / "orn_panel").mkdir(parents=True)
    return home


def _run_with_cli(lua_exe: str, home: str):
    env = dict(os.environ, HOME=home, USERPROFILE=home)
    r = subprocess.run([lua_exe, str(HARNESS), str(TEMPLATE)], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def _run_with_lupa(home: str):
    import lupa
    os.environ["HOME"] = os.environ["USERPROFILE"] = home
    rt = lupa.LuaRuntime(unpack_returned_tuples=True)
    rt.globals().ORN_TEMPLATE_PATH = str(TEMPLATE)
    # print do Lua -> stdout capturado
    out = []
    rt.globals().print = lambda *a: out.append("\t".join(str(x) for x in a))
    try:
        rt.execute(HARNESS.read_text(encoding="utf-8"))
        return 0, "\n".join(out)
    except lupa.LuaError as e:
        return 1, "\n".join(out) + f"\n{e}"


def run_harness():
    home = _isolated_home()
    try:
        for exe in ("lua5.4", "lua54", "lua"):
            if shutil.which(exe):
                return _run_with_cli(shutil.which(exe), home)
        try:
            import lupa  # noqa: F401
        except ImportError:
            return None, "sem runtime Lua (instale lua5.4 ou: pip install lupa)"
        return _run_with_lupa(home)
    finally:
        shutil.rmtree(home, ignore_errors=True)


def test_orn_panel_relay_harness():
    import pytest
    code, out = run_harness()
    if code is None:
        pytest.skip(out)
    print(out)
    assert code == 0, out
    assert "[ER]" not in out


if __name__ == "__main__":
    c, o = run_harness()
    print(o)
    raise SystemExit(1 if c is None else c)
