# setup_toolchain.py (ajuste)
from doxoade.commands.dependency_mod.installer import (
    verificar_instalacao, instalar, injetar_path_no_processo,
)

def resolver_toolchain() -> dict:
    st = verificar_instalacao()
    if not st["gcc32_ok"]:
        print("GCC 32 bits ausente; instalando via dependency_mod...")
        if not instalar():
            return {"gcc32": None, "gcc64": None, "erro": "instalacao falhou"}

    injetar_path_no_processo()
    return {
        "gcc32": st["gcc32"],
        "gcc64": None,  # 64 bits continua usando o w64devkit antigo
    }
