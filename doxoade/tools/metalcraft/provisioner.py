# -*- coding: utf-8 -*-
# doxoade/tools/metalcraft/provisioner.py
"""
Provisionador do Toolchain (Hefesto)
=====================================
Verifica a presença do GCC/MinGW/Clang no sistema e orienta o usuário.
Delega toda detecção para doxoade/tools/toolchain.py.
"""
import click
from doxoade.tools.toolchain import detect_toolchain, get_toolchain_install_instructions


def setup_system_toolchain() -> bool:
    """
    Verifica a presença da toolchain nativa e orienta caso ausente.
    
    Returns:
        bool: True se pronta para compilação, False caso contrário.
    """
    tc = detect_toolchain()

    if tc.is_valid and tc.cc:
        click.secho(f"\n✅ Toolchain detectada e operacional!", fg="green", bold=True)
        click.echo(f"   Família   : {tc.family.value.upper()}")
        click.echo(f"   Compilador: {tc.cc}")
        if tc.assembler:
            click.echo(f"   Assembler : {tc.assembler} ({tc.assembler_family.value})")
        if tc.version != "unknown":
            click.echo(f"   Versão    : {tc.version}")
        if tc.is_legacy_w64devkit:
            click.secho("   ⚠️  Utilizando fallback w64devkit em thirdparty/", fg="yellow")
        return True
    else:
        click.secho("\n⚠️  Compilador C/C++ não detectado no sistema.", fg="yellow", bold=True)
        click.echo(get_toolchain_install_instructions())
        return False
