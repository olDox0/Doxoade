# doxoade/research/machine_leaning/ml_clones/installer.py
"""
Script de Clonagem e Preparação de Repositórios de Referência.
Objetivo: Automatizar a clonagem de repositórios de terceiros (Karpathy, etc.) 
          para o diretório ml_clones/, facilitando a desensamblagem e estudo.
Separação de Concerns: Apenas I/O e orquestração de git. Sem lógica de ML.
"""
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

# Configuração dos repositórios de referência
REPOS = [
    {
        "name": "nanoGPT",
        "url": "https://github.com/karpathy/nanoGPT.git",
        "description": "Implementação minimalista de GPT para treinamento/finetuning"
    },
    {
        "name": "micrograd",
        "url": "https://github.com/karpathy/micrograd.git",
        "description": "Motor de autodiferenciação e redes neurais em Python puro"
    },
    {
        "name": "build-nanogpt",
        "url": "https://github.com/karpathy/build-nanogpt.git",
        "description": "Reprodução from-scratch do nanoGPT (GPT-2 124M)"
    },
    {
        "name": "ML-From-Scratch",
        "url": "https://github.com/eriklindernoren/ML-From-Scratch.git",
        "description": "Implementações bare-bones de ML em NumPy"
    },
    {
        "name": "numpy-ml",
        "url": "https://github.com/ddbourgin/numpy-ml.git",
        "description": "Coleção massiva de algoritmos de ML em NumPy"
    }
]

def clone_repository(repo_info: dict, base_dir: Path) -> Tuple[bool, str]:
    """
    Clona um repositório para o diretório base.
    Fluxo:
    1. Verifica se o diretório já existe (evita re-clonagem)
    2. Executa git clone
    3. Retorna status e mensagem
    """
    repo_name = repo_info["name"]
    repo_url = repo_info["url"]
    target_path = base_dir / repo_name
    
    if target_path.exists():
        return True, f"[SKIP] {repo_name} já existe em {target_path}"
    
    try:
        result = subprocess.run(
            ["git", "clone", repo_url, str(target_path)],
            capture_output=True,
            text=True,
            check=True
        )
        return True, f"[OK] {repo_name} clonado com sucesso"
    except subprocess.CalledProcessError as e:
        return False, f"[ER] Falha ao clonar {repo_name}: {e.stderr}"
    except FileNotFoundError:
        return False, "[ER] Git não encontrado. Instale o Git e tente novamente."

def install_all_repos() -> None:
    """
    Orquestra a clonagem de todos os repositórios configurados.
    Fluxo:
    1. Cria diretório ml_clones se não existir
    2. Itera sobre REPOS e clona cada um
    3. Exibe relatório final
    """
    base_dir = Path(__file__).parent
    print(f"[INFO] Diretório base: {base_dir}\n")
    
    success_count = 0
    fail_count = 0
    
    for repo in REPOS:
        print(f"▶ Processando: {repo['name']}")
        print(f"  Descrição: {repo['description']}")
        success, msg = clone_repository(repo, base_dir)
        print(f"  {msg}\n")
        
        if success:
            success_count += 1
        else:
            fail_count += 1
    
    print("=" * 60)
    print(f"[RESUMO] Sucessos: {success_count} | Falhas: {fail_count}")
    print("=" * 60)

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do installer...")
    
    # Teste 1: Verificar estrutura de REPOS
    print("\n[TESTE 1] Validação da configuração de repositórios")
    try:
        assert len(REPOS) > 0, "[ER] Lista REPOS vazia"
        for repo in REPOS:
            assert "name" in repo, f"[ER] Repositório sem 'name': {repo}"
            assert "url" in repo, f"[ER] Repositório sem 'url': {repo}"
            assert repo["url"].endswith(".git"), f"[ER] URL inválida: {repo['url']}"
        print(f"[OK] Teste 1 passou. {len(REPOS)} repositórios configurados.")
    except AssertionError as e:
        print(f"[FALHA] Teste 1: {e}")
    
    # Teste 2: Verificar se git está disponível
    print("\n[TESTE 2] Verificação do Git")
    try:
        result = subprocess.run(["git", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"[OK] Git disponível: {result.stdout.strip()}")
        else:
            print("[ER] Git não respondeu corretamente")
    except FileNotFoundError:
        print("[ER] Git não encontrado no PATH")
    
    # EXECUÇÃO REAL DA CLONAGEM
    print("\n" + "=" * 60)
    print("[AÇÃO] Iniciando clonagem dos repositórios...")
    print("=" * 60 + "\n")
    install_all_repos()
