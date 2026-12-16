#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tests/probe_toolchain.py
"""
Probe de validação da Toolchain Universal (v2.1).
Exibe todas as toolchains encontradas no sistema e testa a lógica de override.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from doxoade.tools.toolchain import (
    discover_all_toolchains,
    detect_toolchain,
    find_system_library,
    get_toolchain_install_instructions,
)


def run_probe():
    print("=" * 75)
    print("🔬 [PROBE] SCAN MULTI-TOOLCHAIN (UNIVERSAL FORGE)")
    print("=" * 75)

    all_tcs = discover_all_toolchains()
    print(f"📦 Compiladores/Toolchains localizados no sistema: {len(all_tcs)}\n")

    for i, tc in enumerate(all_tcs, 1):
        leg_tag = " [LEGADO w64devkit]" if tc.is_legacy_w64devkit else " [MODERNO]"
        print(f"  [{i}] {tc.source_label}{leg_tag}")
        print(f"      • CC: {tc.cc}")
        print(f"      • AS: {tc.assembler} ({tc.assembler_family.value})")
        print(f"      • Ver: {tc.version}")

    print("\n" + "-" * 75)
    print("🎯 Toolchain ATIVA selecionada pelo Doxoade:")
    active = detect_toolchain()
    print(f"• Família           : {active.family.value}")
    print(f"• Compilador (CC)   : {active.cc}")
    print(f"• Origem            : {active.source_label}")
    print(f"• É w64devkit legado: {active.is_legacy_w64devkit}")

    print("\n" + "-" * 75)
    print("🧪 Teste de Override Estrito (Caminho Inválido):")
    # Salva estado anterior
    old_env = os.environ.get("DOXOADE_TOOLCHAIN_PATH")
    os.environ["DOXOADE_TOOLCHAIN_PATH"] = "C:/caminho_fake_que_nao_existe/bin"
    tc_fake = detect_toolchain()
    
    if not tc_fake.is_valid:
        print("• Sucesso! Caminho inválido foi rejeitado com segurança ✅")
    else:
        print("• Falha! Caminho inválido foi mascarado ❌")

    if old_env:
        os.environ["DOXOADE_TOOLCHAIN_PATH"] = old_env
    else:
        del os.environ["DOXOADE_TOOLCHAIN_PATH"]

    print("=" * 75)
    if active.is_valid:
        print("🎉 DIAGNÓSTICO: Motor pronto para Amaranth e Bluebaby!")
        return 0
    else:
        print("⚠️  Nenhum compilador funcional disponível.")
        print(get_toolchain_install_instructions())
        return 1


if __name__ == "__main__":
    sys.exit(run_probe())
