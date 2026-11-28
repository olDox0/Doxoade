# doxoade/tools/git/pre_commit_guard.py
"""
🐺 [ANÚBIS] Sensor de Pré-Commit — Guardião contra marcadores de merge não resolvidos.

Escaneia a working tree em busca de marcadores de conflito Git (<<<<<<<, =======, >>>>>>>)
e bloqueia o commit com relatório forense detalhado, impedindo que código quebrado
seja sepultado no histórico.

Arquitetura:
  - Zero dependências externas (stdlib + pathlib)
  - Escaneamento incremental por extensão (Python, Lua, Markdown, TOML, C/H)
  - Bypass via flag --force para casos excepcionais
  - Integração nativa com save.py via scan_merge_markers()
"""
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO CANÔNICA
# ═══════════════════════════════════════════════════════════════════════════════
MERGE_MARKERS = (
    "<<<<<<< ",  # HEAD marker (com espaço para evitar falsos positivos)
    "=======",   # Separator
    ">>>>>>> ",  # REMOTE marker (com espaço)
)

# Extensões monitoradas (prioridade por linguagem do Doxoade)
WATCHED_EXTENSIONS = (
    ".py", ".lua", ".md", ".toml", ".c", ".h", ".cpp", ".hpp",
    ".json", ".yaml", ".yml", ".txt", ".rst", ".cfg", ".ini",
)

# Diretórios ignorados (zero ruído)
IGNORED_DIRS = {
    ".git", "venv", ".venv", "env", "__pycache__", "node_modules",
    "dist", "build", ".doxoade_cache", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", "w64devkit", ".doxoade",
}

# ═══════════════════════════════════════════════════════════════════════════════
# SENSOR PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════
def scan_merge_markers(
    root: Path,
    max_files: int = 5000,
    max_file_size_kb: int = 5120,
) -> List[Dict]:
    """
    Escaneia a working tree em busca de marcadores de merge não resolvidos.
    
    Args:
        root: Diretório raiz do projeto (Path absoluto)
        max_files: Limite de segurança para não travar em monorepos gigantes
        max_file_size_kb: Limite de tamanho por arquivo (5MB default)
    
    Returns:
        Lista de dicionários com:
          - file: caminho relativo ao root
          - lines: lista de números de linha com marcadores
          - markers: lista de tuplas (linha, tipo) onde tipo é HEAD/SEPARATOR/REMOTE
    
    Exemplo:
        >>> markers = scan_merge_markers(Path("."))
        >>> if markers:
        ...     print(f"⚖ {len(markers)} arquivo(s) com conflitos!")
    """
    if not root.exists():
        return []
    
    if not root.is_dir():
        return []
    
    findings: List[Dict] = []
    files_scanned = 0
    
    # Escaneamento iterativo (não recursivo para evitar stack overflow em árvores profundas)
    stack: List[Path] = [root]
    
    while stack and files_scanned < max_files:
        current = stack.pop()
        
        # Pula diretórios ignorados
        if current.name in IGNORED_DIRS:
            continue
        
        try:
            for item in current.iterdir():
                if item.is_dir():
                    stack.append(item)
                elif item.is_file():
                    # Filtra por extensão
                    if item.suffix.lower() not in WATCHED_EXTENSIONS:
                        continue
                    
                    # Filtra por tamanho
                    try:
                        size_kb = item.stat().st_size / 1024
                        if size_kb > max_file_size_kb:
                            continue
                    except OSError:
                        continue
                    
                    # Escaneia o arquivo
                    result = _scan_file(item, root)
                    if result:
                        findings.append(result)
                    
                    files_scanned += 1
                    if files_scanned >= max_files:
                        break
        except PermissionError:
            continue
        except OSError:
            continue
    
    return findings


def _scan_file(file_path: Path, root: Path) -> Optional[Dict]:
    """
    Escaneia um único arquivo em busca de marcadores de merge.
    
    Returns:
        Dict com informações do conflito ou None se limpo.
    """
    markers: List[Tuple[int, str]] = []
    
    try:
        # Tenta UTF-8 primeiro, fallback para latin-1
        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            content = file_path.read_text(encoding="latin-1", errors="ignore")
        
        lines = content.splitlines()
        
        for line_no, line in enumerate(lines, start=1):
            # Detecta marcadores (comparação rápida por prefixo)
            stripped = line.lstrip()
            
            if stripped.startswith("<<<<<<< "):
                markers.append((line_no, "HEAD"))
            elif stripped.startswith("=======") and len(stripped) == 7:
                markers.append((line_no, "SEPARATOR"))
            elif stripped.startswith(">>>>>>> "):
                markers.append((line_no, "REMOTE"))
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # 🔧 FIX: Só retorna se for um conflito REAL (HEAD + SEPARATOR + REMOTE)
        # ═══════════════════════════════════════════════════════════════════════════════
        if not markers:
            return None
        
        # Verifica se é um conflito real (todos os 3 marcadores presentes)
        has_real_conflict = _has_real_conflict(markers)
        
        if not has_real_conflict:
            # Arquivo tem marcadores isolados (ex: markdown com =======), não é conflito
            return None
        
        # Monta relatório
        rel_path = str(file_path.relative_to(root)).replace("\\", "/")
        return {
            "file": rel_path,
            "lines": [m[0] for m in markers],
            "markers": markers,
            "has_conflict": True,  # Sempre True aqui, pois já filtramos
        }
    
    except Exception:
        return None


def _has_real_conflict(markers: List[Tuple[int, str]]) -> bool:
    """
    Verifica se os marcadores formam um conflito real (HEAD + SEPARATOR + REMOTE).
    
    Evita falsos positivos como documentação que menciona '=======' isoladamente.
    """
    has_head = any(m[1] == "HEAD" for m in markers)
    has_sep = any(m[1] == "SEPARATOR" for m in markers)
    has_remote = any(m[1] == "REMOTE" for m in markers)
    
    return has_head and has_sep and has_remote


# ═══════════════════════════════════════════════════════════════════════════════
# REPORTER (UX APOLLO)
# ═══════════════════════════════════════════════════════════════════════════════
def format_report(findings: List[Dict]) -> str:
    """
    Formata relatório forense dos marcadores encontrados.
    
    Returns:
        String formatada com cores ANSI para terminal.
    """
    if not findings:
        return ""
    
    from doxoade.tools.doxcolors import Fore, Style
    
    lines = [
        f"\n{Fore.RED}{Style.BRIGHT}⚖ [ANÚBIS] {len(findings)} arquivo(s) com marcadores de merge!{Style.RESET_ALL}",
        f"{Fore.YELLOW}   O commit foi bloqueado para proteger o histórico.{Style.RESET_ALL}\n",
    ]
    
    for finding in findings:
        file_path = finding["file"]
        conflict_icon = "🔴" if finding["has_conflict"] else "🟡"
        
        lines.append(f"  {conflict_icon} {Fore.WHITE}{file_path}{Style.RESET_ALL}")
        
        # Mostra até 5 linhas com marcadores
        shown_lines = finding["lines"][:5]
        lines_str = ", ".join(f"L{ln}" for ln in shown_lines)
        lines.append(f"     ↳ Linhas: {Fore.CYAN}{lines_str}{Style.RESET_ALL}")
        
        if len(finding["lines"]) > 5:
            lines.append(f"     ↳ ... e mais {len(finding['lines']) - 5} linha(s)")
        
        if finding["has_conflict"]:
            lines.append(f"     ↳ {Fore.RED}Conflito real detectado (HEAD + ======= + REMOTE){Style.RESET_ALL}")
        
        lines.append("")
    
    lines.append(f"{Fore.YELLOW}💡 Resolução:{Style.RESET_ALL}")
    lines.append(f"   1. Abra os arquivos e resolva os blocos <<<<<<< / ======= / >>>>>>>")
    lines.append(f"   2. Ou use: {Fore.CYAN}doxoade merge --doxly{Style.RESET_ALL} (resolvedor visual)")
    lines.append(f"   3. Ou force (não recomendado): {Fore.YELLOW}doxoade save --force{Style.RESET_ALL}\n")
    
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] Sensor de Pré-Commit — Anúbis")
    print("=" * 70)
    
    # Teste 1: Arquivo limpo
    print("\n[TESTE 1] Arquivo sem marcadores")
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        clean_file = Path(tmpdir) / "clean.py"
        clean_file.write_text("def foo():\n    return 42\n")
        
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 0, "[ER] Deveria retornar vazio"
        print("[OK] Arquivo limpo não gera falsos positivos")
    
    # Teste 2: Arquivo com conflito real
    print("\n[TESTE 2] Arquivo com conflito real")
    with tempfile.TemporaryDirectory() as tmpdir:
        conflict_file = Path(tmpdir) / "conflict.py"
        conflict_file.write_text(
            "def foo():\n"
            "<<<<<<< HEAD\n"
            "    return 1\n"
            "=======\n"
            "    return 2\n"
            ">>>>>>> remote\n"
        )
        
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 1, "[ER] Deveria detectar 1 arquivo"
        assert findings[0]["has_conflict"], "[ER] Deveria marcar como conflito real"
        assert findings[0]["file"] == "conflict.py", "[ER] Caminho relativo incorreto"
        print("[OK] Conflito real detectado corretamente")
    
    # Teste 3: Falso positivo (documentação)
    print("\n[TESTE 3] Falso positivo (markdown com '=======')")
    with tempfile.TemporaryDirectory() as tmpdir:
        doc_file = Path(tmpdir) / "doc.md"
        doc_file.write_text("# Título\n\n=======\n\nConteúdo\n")
        
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 0, "[ER] Não deveria detectar como conflito"
        print("[OK] Falso positivo evitado")
    
    # Teste 4: Diretórios ignorados
    print("\n[TESTE 4] Diretórios ignorados (.git, venv)")
    with tempfile.TemporaryDirectory() as tmpdir:
        git_dir = Path(tmpdir) / ".git"
        git_dir.mkdir()
        (git_dir / "conflict.py").write_text("<<<<<<< HEAD\n=======\n>>>>>>> remote\n")
        
        venv_dir = Path(tmpdir) / "venv"
        venv_dir.mkdir()
        (venv_dir / "conflict.py").write_text("<<<<<<< HEAD\n=======\n>>>>>>> remote\n")
        
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 0, "[ER] Deveria ignorar .git e venv"
        print("[OK] Diretórios ignorados corretamente")
    
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
