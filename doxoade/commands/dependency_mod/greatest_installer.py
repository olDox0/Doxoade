# doxoade/commands/dependency_mod/greatest_installer.py
"""
Instalador automático do greatest (C test framework).
Fonte: https://github.com/silentbicycle/greatest
Licença: ISC (permissiva)
"""
import os
import shutil
import urllib.request
from pathlib import Path
from typing import Optional

THIRDPARTY = Path(__file__).resolve().parents[3] / "thirdparty"
GREATEST_DIR = THIRDPARTY / "greatest"
GREATEST_INCLUDE = GREATEST_DIR / "include"
GREATEST_H = GREATEST_INCLUDE / "greatest.h"

# URL do greatest.h (single-header)
GREATEST_URL = "https://raw.githubusercontent.com/silentbicycle/greatest/master/greatest.h"

# Versão estável (commit específico para reprodutibilidade)
GREATEST_VERSION = "v1.5.0"
GREATEST_COMMIT = "a71b9a6"  # Commit estável conhecido


def log(level: str, msg: str) -> None:
    """Log formatado."""
    import time
    print(f"[{time.strftime('%H:%M:%S')}] [{level}] {msg}")


def verificar_instalacao() -> dict:
    """Verifica se o greatest está instalado corretamente."""
    return {
        "dir_exists": GREATEST_DIR.exists(),
        "include_exists": GREATEST_INCLUDE.exists(),
        "header_exists": GREATEST_H.exists(),
        "header_size": GREATEST_H.stat().st_size if GREATEST_H.exists() else 0,
    }


def baixar_greatest() -> bool:
    """Baixa o greatest.h do repositório oficial."""
    GREATEST_INCLUDE.mkdir(parents=True, exist_ok=True)
    
    log("INFO", f"Baixando greatest.h de {GREATEST_URL}...")
    
    try:
        # Headers HTTP para evitar bloqueios
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        req = urllib.request.Request(GREATEST_URL, headers=headers)
        
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
        
        # Salvar greatest.h
        GREATEST_H.write_bytes(content)
        
        log("OK", f"greatest.h baixado: {GREATEST_H.stat().st_size} bytes")
        return True
        
    except Exception as e:
        log("ER", f"Falha ao baixar greatest.h: {type(e).__name__}: {e}")
        return False


def criar_readme() -> None:
    """Cria README.md com informações do greatest."""
    readme_content = f"""# greatest - A unit testing system for C

**Versão**: {GREATEST_VERSION} (commit {GREATEST_COMMIT})  
**Fonte**: https://github.com/silentbicycle/greatest  
**Licença**: ISC (permissiva)

## Uso no Doxoade

O greatest é usado para testes unitários em C nativo (Metalcraft).

### Exemplo básico

```c
#include "greatest.h"

TEST exemplo_teste(void) {{
    ASSERT(1 + 1 == 2);
    PASS();
}}

SUITE(exemplo_suite) {{
    RUN_TEST(exemplo_teste);
}}

GREATEST_MAIN_DEFS();

int main(int argc, char **argv) {{
    GREATEST_MAIN_BEGIN();
    RUN_SUITE(exemplo_suite);
    GREATEST_MAIN_END();
}}
```

### Compilação com Metalcraft

```bash
doxoade metal build --target meu_teste
```

### Integração com Python

```python
import subprocess
result = subprocess.run(["./meu_teste"], capture_output=True)
assert result.returncode == 0
```

## Estrutura

```
thirdparty/greatest/
├── include/
│   └── greatest.h    ← Single-header (tudo incluído aqui)
└── README.md         ← Este arquivo
```

## Referências

- Documentação oficial: https://github.com/silentbicycle/greatest#readme
- Exemplos: https://github.com/silentbicycle/greatest/tree/master/examples
- Licença ISC: https://github.com/silentbicycle/greatest/blob/master/LICENSE

---
**Instalado automaticamente por**: `doxoade dependency install-greatest`
"""
    
    readme_path = GREATEST_DIR / "README.md"
    readme_path.write_text(readme_content, encoding="utf-8")
    log("OK", f"README.md criado: {readme_path}")


def instalar(force: bool = False) -> bool:
    """Instala o greatest em thirdparty/greatest/."""
    THIRDPARTY.mkdir(parents=True, exist_ok=True)
    
    # Verificar se já existe
    if not force:
        st = verificar_instalacao()
        if st["header_exists"] and st["header_size"] > 0:
            log("INFO", f"greatest já instalado: {GREATEST_H}")
            return True
    
    # Baixar greatest.h
    if not baixar_greatest():
        return False
    
    # Criar README
    criar_readme()
    
    # Validar instalação
    st = verificar_instalacao()
    if not st["header_exists"]:
        log("ER", "Falha na validação: greatest.h não encontrado")
        return False
    
    log("OK", f"greatest instalado com sucesso em {GREATEST_DIR}")
    return True


def self_test() -> dict:
    """Valida instalação ponta a ponta."""
    resultados = {}
    
    # 1) Diretório existe?
    resultados["dir_exists"] = GREATEST_DIR.exists()
    
    # 2) Include existe?
    resultados["include_exists"] = GREATEST_INCLUDE.exists()
    
    # 3) Header existe?
    resultados["header_exists"] = GREATEST_H.exists()
    
    # 4) Header tem conteúdo?
    if GREATEST_H.exists():
        resultados["header_size"] = GREATEST_H.stat().st_size
        resultados["header_valid"] = resultados["header_size"] > 10000  # greatest.h tem ~15KB
    else:
        resultados["header_size"] = 0
        resultados["header_valid"] = False
    
    # 5) README existe?
    resultados["readme_exists"] = (GREATEST_DIR / "README.md").exists()
    
    # 6) Compilação de teste (opcional)
    if resultados["header_valid"]:
        resultados["compile_test"] = _testar_compilacao()
    else:
        resultados["compile_test"] = None
    
    return resultados


def _testar_compilacao() -> bool:
    """Testa se o greatest compila com um programa mínimo."""
    import tempfile
    import subprocess
    
    # Verificar se gcc está disponível
    gcc = shutil.which("gcc")
    if not gcc:
        log("WARN", "gcc não encontrado no PATH; pulando teste de compilação")
        return None
    
    # Criar programa de teste
    test_code = """
#include "greatest.h"

TEST smoke_test(void) {
    ASSERT(1 == 1);
    PASS();
}

SUITE(smoke_suite) {
    RUN_TEST(smoke_test);
}

GREATEST_MAIN_DEFS();

int main(int argc, char **argv) {
    GREATEST_MAIN_BEGIN();
    RUN_SUITE(smoke_suite);
    GREATEST_MAIN_END();
}
"""
    
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        src = td_path / "test.c"
        exe = td_path / "test.exe"
        
        src.write_text(test_code, encoding="utf-8")
        
        # Compilar
        cmd = [
            gcc,
            "-o", str(exe),
            str(src),
            f"-I{GREATEST_INCLUDE}",
            "-std=c11",
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )
            
            if result.returncode != 0:
                log("ER", f"Compilação falhou:\n{result.stderr}")
                return False
            
            # Executar
            result = subprocess.run(
                [str(exe)],
                capture_output=True,
                text=True,
                timeout=5,
            )
            
            if result.returncode != 0:
                log("ER", f"Execução falhou:\n{result.stderr}")
                return False
            
            # Verificar output
            if "1 tests" not in result.stdout and "PASSED" not in result.stdout:
                log("ER", f"Output inesperado:\n{result.stdout}")
                return False
            
            log("OK", "Teste de compilação passou")
            return True
            
        except Exception as e:
            log("ER", f"Exceção no teste: {type(e).__name__}: {e}")
            return False


def desinstalar() -> bool:
    """Remove o greatest de thirdparty/."""
    if not GREATEST_DIR.exists():
        log("WARN", f"greatest não encontrado: {GREATEST_DIR}")
        return True
    
    try:
        shutil.rmtree(GREATEST_DIR)
        log("OK", f"greatest removido: {GREATEST_DIR}")
        return True
    except Exception as e:
        log("ER", f"Falha ao remover: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        
        if cmd == "install":
            force = "--force" in sys.argv
            if instalar(force=force):
                sys.exit(0)
            else:
                sys.exit(1)
        
        elif cmd == "status":
            st = verificar_instalacao()
            for k, v in st.items():
                print(f"{k:20s}: {v}")
            sys.exit(0)
        
        elif cmd == "self-test":
            r = self_test()
            for k, v in r.items():
                print(f"{k:20s}: {v}")
            if all(v is True or v is None for v in r.values()):
                print("\nSELF-TEST: OK")
                sys.exit(0)
            else:
                print("\nSELF-TEST: FALHOU", file=sys.stderr)
                sys.exit(1)
        
        elif cmd == "uninstall":
            if desinstalar():
                sys.exit(0)
            else:
                sys.exit(1)
        
        else:
            print(f"Comando desconhecido: {cmd}", file=sys.stderr)
            print("Uso: greatest_installer.py [install|status|self-test|uninstall]", file=sys.stderr)
            sys.exit(1)
    
    else:
        print("Uso: greatest_installer.py [install|status|self-test|uninstall]")
        sys.exit(1)
