# tests/probe_semantic.py
# -*- coding: utf-8 -*-
"""
Probe isolado para diagnosticar o bug:
    AssertionError: error_message → err, esperado 'err_msg'
Uso:  python tests/probe_semantic.py
"""
from doxoade.commands.intelligence_systems.intelligence_utils import (
    VariableOptimizer,
    SEMANTIC_ABBREVIATIONS,   # assumindo que existe com esse nome
)

CASES = [
    # (nome, esperado_se_semantic, motivo)
    ("user_data",     "usr",     "single-token após drop de 'data'?"),
    ("config_dict",   "cfg",     "single-token após drop de 'dict'?"),
    ("error_message", "err_msg", "composição multi-token (o bug)"),
    ("user_config",   "usr_cfg", "composição multi-token OK"),
    ("error_handling","err_hdl", "composição multi-token"),
    ("x_data",        None,      "drop-only → cai no clássico"),
    ("zzz",           None,      "no-match → cai no clássico"),
]

def probe():
    print("=" * 70)
    print("PROBE — SEMANTIC_ABBREVIATIONS (chaves relevantes)")
    print("=" * 70)
    for k in ("error", "message", "msg", "err", "user", "usr",
              "config", "cfg", "data", "dict", "handling", "hdl"):
        v = SEMANTIC_ABBREVIATIONS.get(k)
        mark = "✔" if v else "✘ (AUSENTE)"
        print(f"  {k:>10} → {str(v):<6} {mark}")

    print("\n" + "=" * 70)
    print("PROBE — VariableOptimizer(semantic=True)")
    print("=" * 70)
    for name, expected, reason in CASES:
        src = f"{name} = 1\n"
        try:
            rep = VariableOptimizer(src, "t.py", [], semantic=True).get_report()
            cands = rep.get("candidates", [])
            got = cands[0]["suggested"] if cands else None
        except Exception as e:
            got = f"<EXC {type(e).__name__}: {e}>"
        status = "OK " if got == expected else "FAIL"
        print(f"  [{status}] {name:>16}  got={str(got):<12} expected={str(expected):<12}  ({reason})")

    print("\n" + "=" * 70)
    print("PROBE — classificação de tokens (drop vs rename)")
    print("=" * 70)
    # Se existir, inspeciona listas separadas
    for attr in ("NOISE_SUFFIXES", "DROP_TOKENS", "SUFFIX_NOISE"):
        obj = getattr(
            __import__("doxoade.commands.intelligence_systems.intelligence_utils",
                       fromlist=[attr]), attr, None)
        if obj is not None:
            print(f"  {attr} = {sorted(obj)}")

if __name__ == "__main__":
    probe()
