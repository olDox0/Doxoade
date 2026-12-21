# doxoade/research/machine_learning/ml_clones/install_bugsnpy.py
"""
Script de instalação do BugsinPy - Dataset de bugs reais de Python.

Repositório: https://github.com/soarsmu/BugsInPy
Objetivo: Fornecer bugs reais de projetos Python públicos para treinamento
          do Lázaro Bug Assistant (Fase 5B).

Uso:
    python install_bugsnpy.py
"""

import subprocess
import sys
from pathlib import Path

# Diretório onde os clones serão armazenados
CLONES_DIR = Path(__file__).parent
BUGSNPY_DIR = CLONES_DIR / "BugsInPy"

# URL do repositório
BUGSNPY_URL = "https://github.com/soarsmu/BugsInPy.git"


def check_git():
    """Verifica se o Git está instalado."""
    try:
        result = subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            check=True
        )
        print(f"[OK] Git encontrado: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("[ER] Git não encontrado. Instale o Git e tente novamente.")
        return False


def clone_bugsnpy():
    """Clona o repositório BugsInPy."""
    if BUGSNPY_DIR.exists():
        print(f"[INFO] BugsInPy já existe em: {BUGSNPY_DIR}")
        print("[INFO] Para reinstalar, remova o diretório manualmente:")
        print(f"       rmdir /s {BUGSNPY_DIR}")
        return True
    
    print(f"[INFO] Clonando BugsInPy de {BUGSNPY_URL}...")
    print(f"[INFO] Destino: {BUGSNPY_DIR}")
    print("[INFO] Isso pode levar alguns minutos (repositório ~500MB)...")
    
    try:
        result = subprocess.run(
            ["git", "clone", BUGSNPY_URL, str(BUGSNPY_DIR)],
            capture_output=True,
            text=True,
            check=True
        )
        print(f"[OK] Clone concluído com sucesso!")
        print(f"[OK] Repositório disponível em: {BUGSNPY_DIR}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ER] Falha ao clonar: {e}")
        print(f"[ER] stderr: {e.stderr}")
        return False


def verify_structure():
    """Verifica a estrutura do repositório clonado."""
    if not BUGSNPY_DIR.exists():
        print("[ER] Diretório BugsInPy não encontrado!")
        return False
    
    expected_dirs = ["subjects", "scripts", "docs"]
    found = []
    
    for d in expected_dirs:
        if (BUGSNPY_DIR / d).exists():
            found.append(d)
    
    if found:
        print(f"[OK] Estrutura verificada: {', '.join(found)}")
        return True
    else:
        print("[WARN] Estrutura inesperada. Verifique manualmente.")
        return False


def show_next_steps():
    """Mostra os próximos passos após instalação."""
    print("\n" + "=" * 70)
    print("[INFO] PRÓXIMOS PASSOS")
    print("=" * 70)
    print("\n1. Explorar o dataset:")
    print(f"   cd {BUGSNPY_DIR}")
    print(f"   ls subjects/  # Lista projetos Python com bugs")
    print("\n2. Documentação oficial:")
    print(f"   {BUGSNPY_DIR / 'README.md'}")
    print(f"   {BUGSNPY_DIR / 'docs' / 'bugsnpy.md'}")
    print("\n3. Estrutura típica:")
    print("   subjects/<projeto>/<bug_id>/")
    print("   ├── buggy/      # Código com bug")
    print("   ├── fixed/      # Código corrigido")
    print("   └── tests/      # Testes do bug")
    print("\n4. Próxima fase (Fase 5B):")
    print("   - Criar bugsnpy_ingestor.py para parsear dados")
    print("   - Ingestão inicial (100 bugs críticos)")
    print("   - Matcher por padrão de exceção + stack trace")
    print("   - Extração de snippets de correção")
    print("\n" + "=" * 70)


def main():
    print("=" * 70)
    print("[INFO] Instalação do BugsInPy - Dataset de Bugs Reais de Python")
    print("=" * 70)
    print()
    
    # Verifica Git
    if not check_git():
        sys.exit(1)
    
    # Clona repositório
    if not clone_bugsnpy():
        sys.exit(1)
    
    # Verifica estrutura
    verify_structure()
    
    # Mostra próximos passos
    show_next_steps()
    
    print("\n[OK] Instalação concluída com sucesso!")
    print("[INFO] Você pode começar a explorar o dataset agora.")


if __name__ == "__main__":
    main()
