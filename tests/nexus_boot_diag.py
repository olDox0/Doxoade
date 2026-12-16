# nexus_boot_diag.py
import os
import sys
import hashlib
from pathlib import Path

def get_py_hash(path):
    try:
        content = Path(path).read_text(encoding='utf-8', errors='ignore')
        # Normalização crucial: Vulcan usa LF internamente para o hash
        content = content.replace('\r\n', '\n')
        return hashlib.sha256(content.encode('utf-8')).hexdigest()[:6]
    except Exception as e: return f"ERR:{e}"

def find_root_standalone():
    """Lógica de detecção de root sem dependências."""
    current = Path.cwd().resolve()
    for node in [current, *current.parents]:
        if (node / ".doxoade" / "vulcan" / "bin").exists() or (node / "pyproject.toml").exists():
            return node
    return current

def run_diag():
    print("\n" + "="*60)
    print("🔬 [DIAGNÓSTICO INDEPENDENTE DE BOOT NEXUS]")
    print("="*60)
    
    # 1. Localização
    root = find_root_standalone()
    print(f"📂 Projeto Root : {root}")
    
    # 2. Estado do Vulcan
    bin_dir = root / ".doxoade" / "vulcan" / "bin"
    print(f"📁 Pasta Bin     : {bin_dir}")
    print(f"   Status        : {'✅ LOCALIZADA' if bin_dir.exists() else '❌ NÃO ENCONTRADA'}")
    
    # 3. Análise do Módulo 'check'
    check_py = root / "doxoade" / "commands" / "check.py"
    if check_py.exists():
        c_hash = get_py_hash(check_py)
        expected_name = f"v_check_{c_hash}.pyd"
        print(f"\n📝 Módulo Alvo   : doxoade/commands/check.py")
        print(f"   Hash Atual    : {c_hash}")
        print(f"   Esperado      : {expected_name}")
        
        reais = list(bin_dir.glob("v_check_*.pyd"))
        if reais:
            print(f"   Encontrados no disco:")
            for r in reais:
                status = "✨ [MATCH PERFEITO]" if r.name == expected_name else "⚠️ [ASSINATURA ANTIGA]"
                print(f"     • {r.name} -> {status}")
        else:
            print(f"   ❌ Nenhum binário 'v_check_*.pyd' na pasta bin.")
    else:
        print(f"\n❌ Arquivo fonte não encontrado: {check_py}")

    # 4. Estado do Python
    print(f"\n🐍 Ambiente Python:")
    print(f"   Executável    : {sys.executable}")
    print(f"   VENV Ativo    : {os.environ.get('VIRTUAL_ENV', 'NÃO')}")
    
    # 5. MetaPath
    print(f"\n🔍 Interceptadores Ativos (sys.meta_path):")
    for i, f in enumerate(sys.meta_path):
        print(f"   {i}. {type(f).__name__}")

    print("="*60 + "\n")

if __name__ == "__main__":
    run_diag()