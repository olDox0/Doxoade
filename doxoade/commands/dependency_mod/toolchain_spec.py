# doxoade/commands/dependency_mod/toolchain_spec.py
"""
Especificações das toolchains WinLibs geridas pelo dependency_mod.
Fonte única de verdade para URL, SHA256, prefixo de archive e caminhos relativos.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path

THIRDPARTY = Path(__file__).resolve().parents[2] / "thirdparty"

@dataclass(frozen=True)
class ToolchainSpec:
    arch: str                  # "i686" | "x86_64"
    prefix: str                # "mingw32" | "mingw64"
    url: str
    sha256: str | None
    gcc_rel: str               # relativo a dest, ex "mingw64/bin/x86_64-w64-mingw32-gcc.exe"
    gpp_rel: str | None
    dest: Path
    allowed_prefixes: tuple[str, ...]

def _prefixes(prefix: str) -> tuple[str, ...]:
    """Conjunto base de prefixos para extração seletiva."""
    return (
        f"{prefix}/bin/{'i686' if prefix=='mingw32' else 'x86_64'}-w64-mingw32-gcc",
        f"{prefix}/bin/{'i686' if prefix=='mingw32' else 'x86_64'}-w64-mingw32-g++",
        f"{prefix}/bin/as.exe",
        f"{prefix}/bin/ld.exe",
        f"{prefix}/bin/dlltool.exe",
        f"{prefix}/bin/libwinpthread",
        f"{prefix}/bin/libgcc_s",
        f"{prefix}/bin/libstdc++",
        f"{prefix}/bin/libiconv-2.dll",
        f"{prefix}/bin/libintl-8.dll",
        f"{prefix}/bin/libzstd.dll",
        f"{prefix}/bin/zlib1.dll",
        f"{prefix}/{'i686' if prefix=='mingw32' else 'x86_64'}-w64-mingw32/lib/",
        f"{prefix}/{'i686' if prefix=='mingw32' else 'x86_64'}-w64-mingw32/include/",
        f"{prefix}/lib/gcc/",
        f"{prefix}/libexec/gcc/",
    )

SPECS: dict[str, ToolchainSpec] = {
    "i686": ToolchainSpec(
        arch="i686",
        prefix="mingw32",
        url=("<WINLIBS_I686_URL>"),
        sha256="<SHA256_I686>",   # [PENDENTE: fixar]
        gcc_rel="mingw32/bin/i686-w64-mingw32-gcc.exe",
        gpp_rel="mingw32/bin/i686-w64-mingw32-g++.exe",
        dest=THIRDPARTY / "mingw32",
        allowed_prefixes=_prefixes("mingw32"),
    ),
    "x86_64": ToolchainSpec(
        arch="x86_64",
        prefix="mingw64",
        url=("<WINLIBS_X64_URL>"),
        sha256="<SHA256_X64>",    # [PENDENTE: fixar]
        gcc_rel="mingw64/bin/x86_64-w64-mingw32-gcc.exe",
        gpp_rel="mingw64/bin/x86_64-w64-mingw32-g++.exe",
        dest=THIRDPARTY / "mingw64",
        allowed_prefixes=_prefixes("mingw64"),
    ),
}

def get_spec(arch: str) -> ToolchainSpec:
    if arch not in SPECS:
        raise ValueError(f"arch desconhecida: {arch!r}. Use {list(SPECS)}")
    return SPECS[arch]
