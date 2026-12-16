#!/usr/bin/env python3
"""Self-test estrutural do 14_orn_ai_panel.lua — Camada 1."""
import re
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path("14_orn_ai_panel.lua")
results = []

def check(name: str, ok: bool):
    results.append((name, ok))
    print(f"  {'✓' if ok else '✗'} {name}")

def _self_test() -> int:
    r = subprocess.run([sys.executable, "-m", "engine", "think", "oi", "--tokens", "4"],
                       capture_output=True, text=True, timeout=300)
    out = r.stdout + r.stderr
    ok = r.returncode == 0 and len(out.strip()) > 20
    print(f"{'✓' if ok else '✗'} entry -m engine responde ({len(out.strip())} chars)")
    if not ok:
        print(out)  # integral, sem corte
    return 0 if ok else 1

def main() -> int:
    print("=" * 64)
    print("SELF-TEST ESTRUTURAL — 14_orn_ai_panel.lua")
    print("=" * 64)

    if not TEMPLATE.exists():
        print(f"✗ template ausente: {TEMPLATE}")
        return 1
    src = TEMPLATE.read_text(encoding="utf-8")

    print("\n[1] Guards e estado")
    check("guard único presente", "_DOXOADE_ORN_PANEL_LOADED" in src)
    check("early-return no guard", re.search(r'if rawget\(_G, "_DOXOADE_ORN_PANEL_LOADED"\) then return', src) is not None)
    check("estado global via rawset", 'rawset(_G, "_DOXOADE_ORN_STATE"' in src)
    check("shadow guard presente", "_DOXOADE_SHADOW_MODE" in src)

    print("\n[2] Autoridade de keymap (desvio documentado)")
    check("alt+i NÃO está no template", '"alt+i"' not in src)
    check("teclas locais gateadas por predicate", 'command.add(orn_panel_is_focused' in src)

    print("\n[3] Comandos obrigatórios")
    for cmd in ["doxoade:toggle-orn-panel", "doxoade:orn-self-test",
                "orn-panel:submit", "orn-panel:close", "orn-panel:backspace"]:
        check(f"comando {cmd}", f'["{cmd}"]' in src)

    print("\n[4] Transporte isolado (Camada 1 = mock)")
    check("mock_call síncrono p/ self-test", "function OrnTransport.mock_call" in src)
    check("request assíncrono (core.add_thread)", "core.add_thread" in src)
    check("sem os.execute bloqueante", "os.execute" not in src)

    print("\n[5] Hooks encadeados (nunca sobrescrever)")
    hook_patterns = {
        "RootView.draw":           r"local\s+\w+\s*=\s*RootView\.draw",
        "RootView.on_mouse_moved": r"local\s+\w+\s*=\s*RootView\.on_mouse_moved",
        "RootView.on_mouse_pressed": r"local\s+\w+\s*=\s*RootView\.on_mouse_pressed",
        "RootView.on_mouse_wheel": r"local\s+\w+\s*=\s*RootView\.on_mouse_wheel",
        "RootView.on_text_input":  r"local\s+\w+\s*=\s*RootView\.on_text_input",
    }
    for hook, pattern in hook_patterns.items():
        check(f"hook {hook} encadeado", re.search(pattern, src) is not None)

    print("\n[6] Captura de seleção")
    check("capture_selection presente", "capture_selection" in src)
    check("has_selection verificado", "has_selection" in src)

    print("\n" + "=" * 64)
    failed = [n for n, ok in results if not ok]
    if failed:
        print("❌ FALHAS:")
        for n in failed:
            print(f"   - {n}")
        return 1
    print(f"✅ {len(results)} checks passaram")
    return 0

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(_self_test())
    raise SystemExit(main())
