# -*- coding: utf-8 -*-
"""Probe minimo: mostra o que VariableOptimizer propoe para a fixture."""
import sys
from pathlib import Path

# Importa só a classe (SEMANTIC_ABBREVIATIONS é atributo de classe)
from doxoade.commands.intelligence_systems.intelligence_utils import VariableOptimizer

FIXTURE = Path(__file__).parent / "fixtures" / "semantic_small.py"
if not FIXTURE.exists():
    print(f"[ERRO] Fixture ausente: {FIXTURE}")
    sys.exit(1)

src = FIXTURE.read_text(encoding="utf-8")
DICT = VariableOptimizer.SEMANTIC_ABBREVIATIONS  # ← acesso correto

# 1) Tokens da fixture que têm abreviação?
tokens = set()
for line in src.splitlines():
    s = line.strip()
    if "=" in s and not s.startswith("#"):
        name = s.split("=")[0].strip()
        if name.isidentifier():
            tokens.update(name.split("_"))

print("=" * 62)
print("DICIONARIO — tokens usados pela fixture")
print("=" * 62)
for t in sorted(tokens):
    v = DICT.get(t)
    print(f"  {'OK ' if v else 'FALTA'}  {t:<15} -> {v}")

# 2) Rodar os dois modos
def run(semantic: bool):
    rep = VariableOptimizer(src, "fixture.py", [], semantic=semantic).get_report()
    return {c["original"]: c["suggested"] for c in rep.get("candidates", [])}

ov, ovs = run(False), run(True)

# 3) Tabela comparativa
print("\n" + "=" * 62)
print(f"  {'variavel':<26} {'-ov':<14} {'-ovs':<14} esperado")
print("=" * 62)
EXPECTED = {
    "user_data": "usr", "config_dict": "cfg",
    "error_message": "err_msg", "user_config": "usr_cfg",
    "total_count": "tot_cnt", "current_index": "cur_idx",
    "user_config_current": "usr_cfg_cur",
    "error_handling": "(nao renomeia)", "x_data": "(nao renomeia)",
    "idx": "(nao renomeia)", "num": "(nao renomeia)", "zzz": "(nao renomeia)",
}
fail = []
for k in sorted(set(ov) | set(ovs) | set(EXPECTED)):
    got = ovs.get(k)
    exp = EXPECTED.get(k)
    if exp is None:
        continue
    ok = (got == exp) if exp != "(nao renomeia)" else (got is None)
    status = "OK" if ok else "FAIL"
    if not ok:
        fail.append((k, exp, got))
    print(f"  {k:<24} {str(ov.get(k)):<14} {str(got):<14} {exp:<15} [{status}]")

# 4) Veredito
print("\n" + "=" * 62)
if fail:
    print(f"❌ {len(fail)} caso(s) falharam:")
    for k, e, g in fail:
        print(f"   - {k}: esperado {e!r}, veio {g!r}")
    sys.exit(1)
print(f"✅ Todos os {len(EXPECTED)} casos passaram.")
