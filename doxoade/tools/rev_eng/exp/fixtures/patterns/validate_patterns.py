#!/usr/bin/env python3
"""
Valida os fixtures de padrão contra o Defaultier.
"""
import subprocess
import sys
from pathlib import Path

DOXREVENG = Path("doxoade/tools/rev_eng/bin/doxreveng.exe")
FIXTURES_DIR = Path("doxoade/tools/rev_eng/exp/fixtures/patterns")

PATTERNS = {
    "if": {
        "targets": ["pattern_if_O0.exe", "pattern_if_O2.exe", "pattern_if_O2_s.exe"],
        "functions": ["classify", "classify_verbose", "classify_nested"],
    },
    "while": {
        "targets": ["pattern_while_O0.exe", "pattern_while_O2.exe", "pattern_while_O2_s.exe"],
        "functions": ["loop_simple", "loop_with_break", "loop_do_while"],
    },
    "for": {
        "targets": ["pattern_for_O0.exe", "pattern_for_O2.exe", "pattern_for_O2_s.exe"],
        "functions": ["for_canonical", "for_step", "for_nested"],
    },
    "switch": {
        "targets": ["pattern_switch_O0.exe", "pattern_switch_O2.exe", "pattern_switch_O2_s.exe"],
        "functions": ["switch_dense", "switch_sparse", "switch_fallthrough"],
    },
}

def run_command(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "TIMEOUT"
    except Exception as e:
        return -2, "", str(e)

def validate_doctor(exe_path):
    rc, out, err = run_command([str(DOXREVENG), "doctor", str(exe_path)])
    if rc != 0 or "FALHAS DETECTADAS" in out:
        return False, f"doctor falhou: {err}"
    return True, "OK"

def validate_defaultier(exe_path, func_name, is_stripped):
    cmd = [str(DOXREVENG), "defaultier", str(exe_path)]
    # Só usa --func se o binário NÃO for stripped
    if not is_stripped:
        cmd.extend(["--func", func_name])
    
    rc, out, err = run_command(cmd)
    if rc != 0:
        return False, f"defaultier falhou: {err}"
    
    if is_stripped:
        # Em binários stripped, verificamos se gerou pseudo-C válido (sub_XXXX ou main)
        if "int32_t sub_" not in out and "int32_t main" not in out:
            return False, "Nenhuma função decompilada encontrada (stripped)"
        return True, out
    else:
        if f"/* {func_name} @" not in out:
            return False, f"função {func_name} não encontrada no output"
        return True, out

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Valida fixtures de padrão")
    parser.add_argument("--pattern", choices=["if", "while", "for", "switch"])
    parser.add_argument("--opt", choices=["O0", "O2", "O2_s"])
    args = parser.parse_args()

    patterns_to_test = [args.pattern] if args.pattern else PATTERNS.keys()
    total_tests = 0
    passed_tests = 0
    failed_tests = []

    for pattern_name in patterns_to_test:
        pattern = PATTERNS[pattern_name]
        print(f"\n{'='*60}\n📋 Padrão: {pattern_name}\n{'='*60}")

        targets = pattern["targets"]
        if args.opt:
            targets = [t for t in targets if args.opt in t]

        for target in targets:
            exe_path = FIXTURES_DIR / target
            if not exe_path.exists():
                print(f"  ⚠️  {target}: não existe (compile primeiro)")
                continue

            print(f"\n  🔍 {target}")
            ok, msg = validate_doctor(exe_path)
            if ok:
                print(f"    ✅ doctor: {msg}")
            else:
                print(f"    ❌ doctor: {msg}")
                continue

            is_stripped = target.endswith("_s.exe")
            for func_name in pattern["functions"]:
                total_tests += 1
                ok, msg = validate_defaultier(exe_path, func_name, is_stripped)
                if ok:
                    lines = len(msg.splitlines()) if msg else 0
                    suffix = " (stripped, todas as funções)" if is_stripped else ""
                    print(f"    ✅ {func_name}: decompilou ({lines} linhas){suffix}")
                    passed_tests += 1
                else:
                    print(f"    ❌ {func_name}: {msg}")
                    failed_tests.append((target, func_name, msg))

    print(f"\n{'='*60}\n📊 Resultado: {passed_tests}/{total_tests} testes passaram\n{'='*60}")
    if failed_tests:
        print(f"\n❌ {len(failed_tests)} falhas:")
        for target, test, msg in failed_tests:
            print(f"  - {target} / {test}: {msg}")
        return 1
    print("\n✅ Todos os testes passaram!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
