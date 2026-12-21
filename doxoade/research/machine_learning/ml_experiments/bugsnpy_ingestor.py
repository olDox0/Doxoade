# doxoade/research/machine_learning/ml_experiments/bugsnpy_ingestor.py
"""
BugsInPy Ingestor (Fase 5B)
Extrai padrões de erro e snippets de correção do dataset BugsInPy para o Lázaro Bug Assistant.

Objetivo:
- Varre `ml_clones/BugsInPy/projects/`
- Extrai: projeto, bug_id, descrição do erro, patch de correção.
- Salva em `bugsnpy_knowledge.jsonl` para consulta rápida pelo Classificador Híbrido.
"""

import sys
import json
import re
from pathlib import Path

# Resolve paths robustamente a partir da localização deste arquivo
CURRENT_FILE = Path(__file__).resolve()
ML_DIR = CURRENT_FILE.parents[1]  # .../research/machine_learning
BUGSNPY_DIR = ML_DIR / "ml_clones" / "BugsInPy" / "projects"
OUTPUT_FILE = ML_DIR / "ml_experiments" / "bugsnpy_knowledge.jsonl"

# Mapeamento de tipos de erro comuns para categorização
ERROR_PATTERNS = [
    (r"(KeyError|AttributeError|IndexError|TypeError|ValueError|NameError|ImportError|ModuleNotFoundError|SyntaxError|FileNotFoundError|RuntimeError)\s*[:\s]+(.+)", "CONTRACT/RUNTIME"),
    (r"Traceback \(most recent call last\):.*?(KeyError|AttributeError|IndexError|TypeError|ValueError|NameError|ImportError|ModuleNotFoundError|SyntaxError|FileNotFoundError|RuntimeError): (.+)", "CONTRACT/RUNTIME"),
    (r"assert\s+(.+)", "ASSERTION"),
    (r"FAILED\s+(.+)", "TEST_FAILURE"),
]

def extract_error_type(text: str) -> str:
    """Tenta identificar o tipo de erro no texto (bug.info ou patch)."""
    for pattern, category in ERROR_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()
    return "UNKNOWN"

def parse_bug_info(bug_info_path: Path) -> dict:
    """Parseia o arquivo bug.info para extrair descrição e possível erro."""
    if not bug_info_path.exists():
        return {"description": "", "error_type": "UNKNOWN"}
    
    content = bug_info_path.read_text(encoding="utf-8", errors="ignore")
    error_type = extract_error_type(content)
    
    # Limpeza básica: pega as primeiras 3 linhas como descrição
    lines = [line.strip() for line in content.split("\n") if line.strip()]
    description = " ".join(lines[:3])
    
    return {
        "description": description[:300],  # Limita tamanho
        "error_type": error_type
    }

def parse_bug_patch(patch_path: Path) -> str:
    """Extrai o snippet de correção do bug_patch.txt (linhas adicionadas)."""
    if not patch_path.exists():
        return ""
    
    content = patch_path.read_text(encoding="utf-8", errors="ignore")
    added_lines = []
    
    for line in content.split("\n"):
        # Pega apenas as linhas adicionadas no diff (começam com '+', mas não '+++')
        if line.startswith("+") and not line.startswith("+++"):
            added_lines.append(line[1:])  # Remove o '+'
            
    if not added_lines:
        return ""
        
    # Retorna um snippet consolidado (máx 10 linhas para não poluir o DB)
    snippet = "\n".join(added_lines[:10])
    if len(added_lines) > 10:
        snippet += "\n# ... (patch truncado)"
        
    return snippet

def ingest_bugsnpy(limit_projects: int = None, limit_bugs_per_project: int = None) -> int:
    """
    Ingesta os dados do BugsInPy para o arquivo JSONL.
    
    Args:
        limit_projects: Limita o número de projetos processados (para testes rápidos).
        limit_bugs_per_project: Limita o número de bugs por projeto.
        
    Returns:
        int: Número total de bugs ingeridos com sucesso.
    """
    if not BUGSNPY_DIR.exists():
        print(f"[ER] Diretório BugsInPy não encontrado em: {BUGSNPY_DIR}")
        print(f"[INFO] Certifique-se de ter clonado o repositório em: {ML_DIR / 'ml_clones' / 'BugsInPy'}")
        return 0

    print(f"[INFO] Iniciando ingestão do BugsInPy...")
    print(f"[INFO] Origem: {BUGSNPY_DIR}")
    print(f"[INFO] Destino: {OUTPUT_FILE}")
    
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    total_ingested = 0
    projects_processed = 0
    
    # Abre o arquivo em modo append para permitir execuções incrementais
    with open(OUTPUT_FILE, "a", encoding="utf-8") as f_out:
        for project_dir in sorted(BUGSNPY_DIR.iterdir()):
            if not project_dir.is_dir():
                continue
                
            projects_processed += 1
            if limit_projects and projects_processed > limit_projects:
                print(f"[INFO] Limite de projetos ({limit_projects}) atingido.")
                break
                
            project_name = project_dir.name
            bugs_dir = project_dir / "bugs"
            
            if not bugs_dir.exists():
                continue
                
            bugs_processed = 0
            for bug_dir in sorted(bugs_dir.iterdir()):
                if not bug_dir.is_dir():
                    continue
                    
                bugs_processed += 1
                if limit_bugs_per_project and bugs_processed > limit_bugs_per_project:
                    break
                    
                bug_id = bug_dir.name
                bug_info_path = bug_dir / "bug.info"
                patch_path = bug_dir / "bug_patch.txt"
                
                # Parseia os arquivos
                info = parse_bug_info(bug_info_path)
                snippet = parse_bug_patch(patch_path)
                
                if not snippet:
                    continue  # Pula bugs sem patch legível
                    
                # Monta o registro
                record = {
                    "project": project_name,
                    "bug_id": bug_id,
                    "error_type": info["error_type"],
                    "description": info["description"],
                    "fix_snippet": snippet,
                    "source": "bugsnpy"
                }
                
                f_out.write(json.dumps(record, ensure_ascii=False) + "\n")
                total_ingested += 1
                
            print(f"  [+] {project_name}: {bugs_processed} bugs processados")
            
    print(f"\n[OK] Ingestão concluída!")
    print(f"  Total de registros adicionados: {total_ingested}")
    print(f"  Arquivo de saída: {OUTPUT_FILE}")
    
    return total_ingested

if __name__ == "__main__":
    # Modo de teste rápido: 3 projetos, 5 bugs cada
    if "--test" in sys.argv:
        print("[MODO TESTE] Limitando a 3 projetos e 5 bugs por projeto...")
        count = ingest_bugsnpy(limit_projects=3, limit_bugs_per_project=5)
    else:
        # Modo completo (pode demorar alguns minutos)
        print("[MODO COMPLETO] Processando todos os projetos...")
        count = ingest_bugsnpy()
        
    if count > 0:
        print("\n[INFO] Para validar, execute:")
        print(f"  head -n 5 {OUTPUT_FILE}  (ou type no Windows)")
