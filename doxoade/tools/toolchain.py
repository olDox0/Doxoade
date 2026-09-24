# -*- coding: utf-8 -*-
# doxoade/tools/toolchain.py
"""
Nexus Toolchain Engine v2.1 — Multi-Toolchain Discovery & Selector.
Suporta:
  - GCC / MinGW-w64 (WinLibs, MSYS2 UCRT64/MINGW64, w64devkit legado)
  - LLVM / Clang (Windows / Linux / Termux Android)
  - Descoberta de múltiplos compiladores com menu interativo e persistência
"""
from __future__ import annotations

import os
import json
import platform
import shutil
import subprocess
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class ToolchainFamily(str, Enum):
    GCC = "gcc"
    LLVM = "llvm"
    MSVC = "msvc"
    UNKNOWN = "unknown"


class AssemblerFamily(str, Enum):
    GNU_AS = "gnu_as"
    NASM = "nasm"
    LLVM_AS = "llvm_as"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ToolchainInfo:
    """Representação formal de uma cadeia de ferramentas detectada."""
    family: ToolchainFamily
    root_dir: Optional[Path]
    cc: Optional[Path]
    cxx: Optional[Path]
    assembler: Optional[Path]
    assembler_family: AssemblerFamily
    linker: Optional[Path]
    archiver: Optional[Path]
    objcopy: Optional[Path]
    windres: Optional[Path] = None
    version: str = "unknown"
    target_triple: str = "unknown"
    is_legacy_w64devkit: bool = False
    source_label: str = "auto"
    metadata: Dict[str, str] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        return self.cc is not None and self.cc.is_file()

    @property
    def has_cxx(self) -> bool:
        return self.cxx is not None and self.cxx.is_file()

    @property
    def has_assembler(self) -> bool:
        return self.assembler is not None and self.assembler.is_file()

    @property
    def output_ext(self) -> str:
        return ".pyd" if os.name == "nt" else ".so"

    def get_bin_dir(self) -> Optional[Path]:
        if self.cc:
            return self.cc.parent
        return self.root_dir


def _get_config_path() -> Path:
    """Retorna o caminho do arquivo de configuração de toolchain local."""
    core_root = Path(__file__).resolve().parents[2]
    config_dir = core_root / ".doxoade"
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir / "toolchain_config.json"


def save_preferred_toolchain(bin_dir: Path) -> None:
    """Salva a toolchain escolhida pelo desenvolvedor."""
    config_file = _get_config_path()
    try:
        data = {"preferred_bin_dir": str(bin_dir.resolve())}
        config_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def load_preferred_toolchain() -> Optional[Path]:
    """Carrega a toolchain previamente selecionada."""
    config_file = _get_config_path()
    if config_file.exists():
        try:
            data = json.loads(config_file.read_text(encoding="utf-8"))
            p = Path(data.get("preferred_bin_dir", "")).resolve()
            if p.is_dir() and ((p / "gcc.exe").exists() or (p / "clang.exe").exists() or (p / "gcc").exists()):
                return p
        except Exception:
            pass
    return None


def _normalize_dir(path_str: Optional[str]) -> Optional[Path]:
    if not path_str:
        return None
    p = Path(path_str).resolve()
    if p.is_file():
        return p.parent
    if p.is_dir():
        if (p / "bin").is_dir():
            return p / "bin"
        return p
    return None


def _probe_executable_version(exe_path: Path) -> Tuple[str, str]:
    try:
        res = subprocess.run(
            [str(exe_path), "-v"],
            capture_output=True,
            text=True,
            timeout=3,
            encoding="utf-8",
            errors="ignore",
        )
        combined = (res.stderr or "") + (res.stdout or "")
        version = "unknown"
        target = "unknown"
        for line in combined.splitlines():
            line_str = line.strip()
            if "version " in line_str.lower() and version == "unknown":
                version = line_str
            if line_str.lower().startswith("target:"):
                target = line_str.split(":", 1)[1].strip()
        if version == "unknown" and combined:
            version = combined.splitlines()[0]
        return version, target
    except Exception:
        return "unknown", "unknown"


def _detect_assembler(bin_dir: Optional[Path]) -> Tuple[Optional[Path], AssemblerFamily]:
    candidates = []
    if bin_dir:
        candidates.extend([
            (bin_dir / ("as.exe" if os.name == "nt" else "as"), AssemblerFamily.GNU_AS),
            (bin_dir / ("nasm.exe" if os.name == "nt" else "nasm"), AssemblerFamily.NASM),
            (bin_dir / ("llvm-as.exe" if os.name == "nt" else "llvm-as"), AssemblerFamily.LLVM_AS),
        ])

    for cmd, family in [("as", AssemblerFamily.GNU_AS), ("nasm", AssemblerFamily.NASM)]:
        found = shutil.which(cmd)
        if found:
            candidates.append((Path(found).resolve(), family))

    for path, family in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return path, family

    return None, AssemblerFamily.UNKNOWN


def _find_binary(name: str, preferred_dir: Optional[Path]) -> Optional[Path]:
    exts = [".exe", ""] if os.name == "nt" else [""]
    if preferred_dir and preferred_dir.is_dir():
        for ext in exts:
            target = preferred_dir / f"{name}{ext}"
            if target.is_file():
                return target

    found = shutil.which(name)
    if found:
        return Path(found).resolve()
    return None


def _build_toolchain_info(bin_dir: Path, source_label: str) -> ToolchainInfo:
    """Constrói ToolchainInfo a partir de um diretório bin confirmado."""
    bin_dir = bin_dir.resolve()
    core_root = Path(__file__).resolve().parents[2]
    legacy_dir = (core_root / "thirdparty" / "w64devkit" / "bin").resolve()
    
    # Se está dentro de thirdparty/w64devkit, é sempre marcado como legado
    is_legacy = (bin_dir == legacy_dir) or ("w64devkit" in str(bin_dir).lower() and "thirdparty" in str(bin_dir).lower())

    gcc_exe = _find_binary("gcc", bin_dir)
    clang_exe = _find_binary("clang", bin_dir)

    cc: Optional[Path] = None
    cxx: Optional[Path] = None
    family = ToolchainFamily.UNKNOWN

    if gcc_exe and gcc_exe.is_file():
        cc = gcc_exe
        cxx = _find_binary("g++", bin_dir)
        family = ToolchainFamily.GCC
    elif clang_exe and clang_exe.is_file():
        cc = clang_exe
        cxx = _find_binary("clang++", bin_dir)
        family = ToolchainFamily.LLVM

    as_exe, as_fam = _detect_assembler(bin_dir)
    ld_exe = _find_binary("ld", bin_dir) or _find_binary("lld", bin_dir)
    ar_exe = _find_binary("ar", bin_dir) or _find_binary("llvm-ar", bin_dir)
    objcopy_exe = _find_binary("objcopy", bin_dir) or _find_binary("llvm-objcopy", bin_dir)
    windres_exe = _find_binary("windres", bin_dir) if os.name == "nt" else None

    version_str, target_triple = "unknown", "unknown"
    if cc:
        version_str, target_triple = _probe_executable_version(cc)

    return ToolchainInfo(
        family=family,
        root_dir=bin_dir.parent,
        cc=cc,
        cxx=cxx,
        assembler=as_exe,
        assembler_family=as_fam,
        linker=ld_exe,
        archiver=ar_exe,
        objcopy=objcopy_exe,
        windres=windres_exe,
        version=version_str,
        target_triple=target_triple,
        is_legacy_w64devkit=is_legacy,
        source_label=source_label,
    )


def discover_all_toolchains() -> List[ToolchainInfo]:
    """
    Varre o sistema e retorna TODAS as toolchains encontradas,
    sem duplicatas (WinLibs, MSYS2, PATH, w64devkit, Termux).
    """
    discovered_dirs: Dict[str, str] = {}  # canonical_path -> label

    # 1. Configuração salva anteriormente
    saved = load_preferred_toolchain()
    if saved:
        discovered_dirs[str(saved.resolve())] = "Preferência Salva (.doxoade)"

    # 2. PATH do sistema
    for cmd in ["gcc", "clang"]:
        p = shutil.which(cmd)
        if p:
            b_dir = Path(p).resolve().parent
            canonical = str(b_dir)
            if canonical not in discovered_dirs:
                discovered_dirs[canonical] = "PATH do Sistema"

    # 3. Locais padrão no Windows
    if os.name == "nt":
        system_drives = [os.environ.get("SystemDrive", "C:"), "C:", "D:"]
        known_patterns = [
            (r"msys64\ucrt64\bin", "MSYS2 UCRT64 (Recomendado PC-A)"),
            (r"msys64\mingw64\bin", "MSYS2 MINGW64"),
            (r"msys64\clang64\bin", "MSYS2 CLANG64"),
            (r"winlibs\bin", "WinLibs (PC-B Bluebaby)"),
            (r"winlibs\mingw64\bin", "WinLibs (PC-B Bluebaby)"),
            (r"mingw64\bin", "MinGW64 Standalone"),
            (r"MinGW\bin", "MinGW Tradicional"),
        ]
        for drive in system_drives:
            for rel, label in known_patterns:
                cand = Path(f"{drive}\\{rel}").resolve()
                if (cand / "gcc.exe").exists() or (cand / "clang.exe").exists():
                    canonical = str(cand)
                    if canonical not in discovered_dirs:
                        discovered_dirs[canonical] = label

            # Varredura inteligente de pastas versionadas (ex: C:\winlibs-x86_64...)
            root_drive = Path(f"{drive}\\")
            if root_drive.exists():
                try:
                    for folder in root_drive.glob("winlibs*"):
                        for sub in [folder / "mingw64" / "bin", folder / "bin"]:
                            if (sub / "gcc.exe").exists():
                                canonical = str(sub.resolve())
                                if canonical not in discovered_dirs:
                                    discovered_dirs[canonical] = f"WinLibs ({folder.name})"
                except Exception:
                    pass

    # 4. Unix / Termux
    if os.name != "nt":
        for cand_str in ["/usr/bin", "/usr/local/bin", "/opt/homebrew/bin"]:
            cand = Path(cand_str)
            if (cand / "gcc").exists() or (cand / "clang").exists():
                discovered_dirs[str(cand.resolve())] = "Unix System Toolchain"
        termux = os.environ.get("PREFIX")
        if termux:
            t_bin = Path(termux) / "bin"
            if (t_bin / "clang").exists():
                discovered_dirs[str(t_bin.resolve())] = "Termux Clang (Android)"

    # 5. Fallback legado em thirdparty/
    core_root = Path(__file__).resolve().parents[2]
    legacy_candidate = (core_root / "thirdparty" / "w64devkit" / "bin").resolve()
    if (legacy_candidate / "gcc.exe").exists():
        canonical = str(legacy_candidate)
        if canonical not in discovered_dirs:
            discovered_dirs[canonical] = "w64devkit Legado (thirdparty)"

    # Monta objetos ToolchainInfo
    toolchains = []
    for d_str, label in discovered_dirs.items():
        tc = _build_toolchain_info(Path(d_str), source_label=label)
        if tc.is_valid:
            toolchains.append(tc)

    return toolchains


def detect_toolchain(force_dir: Optional[str] = None, allow_legacy: bool = True) -> ToolchainInfo:
    """
    Retorna a toolchain ativa.
    Se houver DOXOADE_TOOLCHAIN_PATH ou force_dir, prioridade absoluta.
    """
    # 1. Override Forçado
    env_override = force_dir or os.environ.get("DOXOADE_TOOLCHAIN_PATH")
    if env_override:
        norm = _normalize_dir(env_override)
        if norm and norm.is_dir() and ((norm / "gcc.exe").exists() or (norm / "gcc").exists() or (norm / "clang.exe").exists() or (norm / "clang").exists()):
            return _build_toolchain_info(norm, source_label="Override Manual (DOXOADE_TOOLCHAIN_PATH)")
        else:
            # Caminho explícito é inválido
            return ToolchainInfo(
                family=ToolchainFamily.UNKNOWN,
                root_dir=None,
                cc=None,
                cxx=None,
                assembler=None,
                assembler_family=AssemblerFamily.UNKNOWN,
                linker=None,
                archiver=None,
                objcopy=None,
                version="invalid_override_path",
                metadata={"error": f"Caminho forçado não é uma toolchain válida: {env_override}"}
            )

    # 2. Descoberta de todas as opções
    all_tc = discover_all_toolchains()
    if not all_tc:
        return ToolchainInfo(
            family=ToolchainFamily.UNKNOWN,
            root_dir=None,
            cc=None,
            cxx=None,
            assembler=None,
            assembler_family=AssemblerFamily.UNKNOWN,
            linker=None,
            archiver=None,
            objcopy=None,
            version="not_found",
        )

    # 3. Preferência Salva ou Primeira Disponível
    saved = load_preferred_toolchain()
    if saved:
        for tc in all_tc:
            if tc.get_bin_dir() and tc.get_bin_dir().resolve() == saved:
                return tc

    # 4. Prioriza toolchain moderna em vez de legado
    modern = [t for t in all_tc if not t.is_legacy_w64devkit]
    if modern:
        return modern[0]

    return all_tc[0]


def detect_gcc() -> Optional[str]:
    tc = detect_toolchain()
    return str(tc.cc) if tc.is_valid else None


def find_system_library(lib_name: str, toolchain: Optional[ToolchainInfo] = None) -> Optional[Path]:
    tc = toolchain or detect_toolchain()
    search_dirs: List[Path] = []

    if tc.root_dir:
        search_dirs.extend([
            tc.root_dir / "lib",
            tc.root_dir / "x86_64-w64-mingw32" / "lib",
            tc.root_dir / "lib64",
        ])

    env_lib = os.environ.get("DOXOADE_LIB_PATH")
    if env_lib:
        search_dirs.insert(0, Path(env_lib).resolve())

    if os.name == "nt":
        search_dirs.extend([
            Path(r"C:\msys64\ucrt64\lib"),
            Path(r"C:\msys64\mingw64\lib"),
            Path(r"C:\mingw64\lib"),
        ])
    else:
        search_dirs.extend([
            Path("/usr/lib"),
            Path("/usr/local/lib"),
            Path("/opt/homebrew/lib"),
            Path("/usr/lib/x86_64-linux-gnu"),
        ])
        termux_prefix = os.environ.get("PREFIX")
        if termux_prefix:
            search_dirs.insert(0, Path(termux_prefix) / "lib")

    lib_extensions = [".dll.a", ".a", ".lib", ".so", ".dylib"]
    for d in search_dirs:
        if not d.is_dir():
            continue
        for ext in lib_extensions:
            direct_matches = [
                d / f"lib{lib_name}{ext}",
                d / f"{lib_name}{ext}",
            ]
            for candidate in direct_matches:
                if candidate.is_file():
                    return candidate
        try:
            for match in d.glob(f"*{lib_name}*"):
                if match.suffix in lib_extensions and match.is_file():
                    return match
        except Exception:
            pass

    return None


def get_toolchain_install_instructions() -> str:
    system = platform.system()
    if system == "Windows":
        return (
            "🔧 Compilador C/C++ não detectado no Windows.\n"
            "   [Opção 1 - MSYS2 UCRT64 (Recomendada para PC-A/Amaranth)]:\n"
            "      Baixe em https://www.msys2.org/ e execute no terminal MSYS2:\n"
            "      pacman -S mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-binutils\n"
            "   [Opção 2 - WinLibs Standalone (Usado no PC-B/Bluebaby)]:\n"
            "      Baixe o zip UCRT em https://winlibs.com/ e extraia em C:\\winlibs\n"
            "   💡 Override Direto: Se estiver em pasta customizada, defina:\n"
            "      set DOXOADE_TOOLCHAIN_PATH=C:\\seu_compilador\\bin"
        )
    elif system == "Linux":
        if "com.termux" in os.environ.get("PREFIX", ""):
            return (
                "🔧 Compilador não encontrado no Termux.\n"
                "   Execute: pkg install clang binutils make"
            )
        return (
            "🔧 Compilador C/C++ não encontrado no Linux.\n"
            "   Debian/Ubuntu: sudo apt update && sudo apt install build-essential\n"
            "   Fedora/RHEL  : sudo dnf groupinstall 'Development Tools'\n"
            "   Arch Linux   : sudo pacman -S base-devel"
        )
    elif system == "Darwin":
        return (
            "🔧 Compilador não encontrado no macOS.\n"
            "   Execute: xcode-select --install"
        )
    return "🔧 Instale GCC ou Clang através do gerenciador de pacotes do sistema."
