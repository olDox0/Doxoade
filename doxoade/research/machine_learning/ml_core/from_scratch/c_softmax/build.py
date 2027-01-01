# build.py
# Script para compilar a biblioteca C do softmax
import os
import sys
import subprocess
from pathlib import Path

def build_softmax_lib():
    """Compila a biblioteca C do softmax."""
    
    # Diretório atual
    current_dir = Path(__file__).parent
    
    # Arquivos
    c_file = current_dir / "softmax.c"
    
    # Detectar sistema operacional
    if sys.platform == "win32":
        # Windows
        lib_file = current_dir / "softmax.dll"
        
        # Tentar diferentes compiladores
        compilers = [
            ["gcc", "-shared", "-O3", "-o", str(lib_file), str(c_file), "-lm"],
            ["cl", "/O2", "/LD", f"/Fe{lib_file}", str(c_file)],
        ]
    else:
        # Linux/Mac
        lib_file = current_dir / "libsoftmax.so"
        compilers = [
            ["gcc", "-shared", "-fPIC", "-O3", "-o", str(lib_file), str(c_file), "-lm"],
            ["clang", "-shared", "-fPIC", "-O3", "-o", str(lib_file), str(c_file), "-lm"],
        ]
    
    # Tentar compilar
    for compiler_cmd in compilers:
        try:
            print(f"Tentando compilar com: {' '.join(compiler_cmd)}")
            result = subprocess.run(
                compiler_cmd,
                check=True,
                capture_output=True,
                text=True
            )
            print(f"[OK] Biblioteca compilada com sucesso: {lib_file}")
            return str(lib_file)
        except subprocess.CalledProcessError as e:
            print(f"[!] Falha com {compiler_cmd[0]}: {e.stderr}")
            continue
        except FileNotFoundError:
            print(f"[!] Compilador não encontrado: {compiler_cmd[0]}")
            continue
    
    print("[ERRO] Nenhum compilador funcionou")
    print("Instale GCC ou MSVC para compilar a biblioteca C")
    return None


if __name__ == "__main__":
    build_softmax_lib()
