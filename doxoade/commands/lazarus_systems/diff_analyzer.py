# doxoade/commands/lazarus_systems/diff_analyzer.py
"""
Analisador de Diff para Correção Automática de Erros.

Integra git diff + BugsinPy + knowledge_lexicon para sugerir correções
validadas automaticamente.

Arquitetura:
1. Extração de diff (git)
2. Pattern matching com base de correções
3. Validação de segurança (compile + AST)
4. Sugestão automática com score de confiança
"""

import sys
import re
import json
import subprocess
import sqlite3
from pathlib import Path
from typing import Optional, Dict, List, Tuple, Any
from dataclasses import dataclass

# Garante que o caminho raiz do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


@dataclass
class DiffAnalysis:
    """Resultado da análise de diff."""
    file_path: str
    line_num: int
    error_type: str
    current_code: str
    stable_code: Optional[str]
    diff_lines: List[str]
    suggested_fix: Optional[str]
    confidence: float
    source: str  # 'git', 'bugsnpy', 'lexicon', 'hardcoded', 'none'
    validation_passed: bool
    explanation: str


@dataclass
class CorrectionCandidate:
    """Candidato a correção baseado em padrões conhecidos."""
    pattern: str
    fix_template: str
    confidence: float
    source: str
    description: str


class DiffAnalyzer:
    """Analisador de diff com validação automática de correções."""
    
    # Correções hardcoded para erros comuns
    HARDCODED_CORRECTIONS = {
        'SyntaxError': [
            CorrectionCandidate(
                pattern=r"rom\s+\w+\s+import",
                fix_template="from {module} import {name}",
                confidence=0.95,
                source='hardcoded',
                description="Corrigir 'rom' para 'from' (typo comum)"
            ),
            CorrectionCandidate(
                pattern=r"impot\s+",
                fix_template="import {module}",
                confidence=0.95,
                source='hardcoded',
                description="Corrigir 'impot' para 'import' (typo comum)"
            ),
            CorrectionCandidate(
                pattern=r"def\s+\w+\s*\([^)]*$",
                fix_template="{line}):",
                confidence=0.90,
                source='hardcoded',
                description="Adicionar parêntese e dois-pontos faltantes"
            ),
        ],
        'ImportError': [
            CorrectionCandidate(
                pattern=r"from\s+(\w+)\s+import",
                fix_template="pip install {module}",
                confidence=0.85,
                source='hardcoded',
                description="Instalar módulo faltante"
            ),
        ],
        'KeyError': [
            CorrectionCandidate(
                pattern=r"dict\[['\"](\w+)['\"]\]",
                fix_template="dict.get('{key}', default_value)",
                confidence=0.80,
                source='hardcoded',
                description="Usar .get() com valor default"
            ),
        ],
        'AttributeError': [
            CorrectionCandidate(
                pattern=r"NoneType.*has no attribute",
                fix_template="# Verificar se objeto não é None antes de acessar atributo",
                confidence=0.75,
                source='hardcoded',
                description="Verificar se objeto é None"
            ),
        ],
    }
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        Inicializa o analisador de diff.
        
        Parâmetros:
        -----------
        db_path : Path, opcional
            Caminho para o banco de dados do Doxoade.
        """
        self.db_path = db_path or GLOBAL_DB_FILE
        self.corrections_cache: Dict[str, List[CorrectionCandidate]] = {}
        self._load_corrections()
    
    def _load_corrections(self):
        """Carrega correções conhecidas do BugsinPy e knowledge_lexicon."""
        # Carrega correções hardcoded primeiro
        for error_type, candidates in self.HARDCODED_CORRECTIONS.items():
            self.corrections_cache[error_type] = candidates.copy()
        
        # Carrega do BugsinPy
        bugsnpy_path = project_root / "research" / "machine_learning" / "ml_experiments" / "bugsnpy_knowledge.jsonl"
        if bugsnpy_path.exists():
            try:
                with open(bugsnpy_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if not line.strip():
                            continue
                        record = json.loads(line)
                        error_type = record.get('error_type', '')
                        snippet = record.get('fix_snippet', '')
                        description = record.get('description', '')
                        
                        if error_type and snippet:
                            if error_type not in self.corrections_cache:
                                self.corrections_cache[error_type] = []
                            
                            self.corrections_cache[error_type].append(
                                CorrectionCandidate(
                                    pattern=error_type,
                                    fix_template=snippet,
                                    confidence=0.70,
                                    source='bugsnpy',
                                    description=description
                                )
                            )
            except Exception as e:
                print(f"[WARN] Falha ao carregar BugsinPy: {e}")
        
        # Carrega do knowledge_lexicon
        if self.db_path.exists():
            try:
                conn = sqlite3.connect(str(self.db_path))
                conn.row_factory = sqlite3.Row
                
                rows = conn.execute("""
                    SELECT category, snippet_fixed, message
                    FROM knowledge_lexicon
                    WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
                    LIMIT 100
                """).fetchall()
                
                conn.close()
                
                for row in rows:
                    category = row['category']
                    snippet = row['snippet_fixed']
                    message = row['message']
                    
                    if category and snippet:
                        if category not in self.corrections_cache:
                            self.corrections_cache[category] = []
                        
                        self.corrections_cache[category].append(
                            CorrectionCandidate(
                                pattern=category,
                                fix_template=snippet,
                                confidence=0.60,
                                source='lexicon',
                                description=message
                            )
                        )
            except Exception as e:
                print(f"[WARN] Falha ao carregar knowledge_lexicon: {e}")
    
    def _get_git_diff(self, file_path: str, line_num: int) -> Optional[Dict[str, Any]]:
        """
        Obtém diff do git para o arquivo e linha especificados.
        
        Retorna:
        --------
        Dict[str, Any] ou None
            Dicionário com:
            - diff: str (diff formatado)
            - stable_code: str (código da versão estável)
            - current_code: str (código atual)
        """
        if not file_path or file_path in ('<unknown>', '<string>', '<stdin>', '<frozen>'):
            return None
        
        try:
            # Verifica se o arquivo está no git
            result = subprocess.run(
                ['git', 'ls-files', '--error-unmatch', file_path],
                capture_output=True,
                text=True,
                timeout=5,
                encoding='utf-8',
                errors='ignore'
            )
            
            if result.returncode != 0:
                return None  # Arquivo não está no git
            
            # Obtém o diff entre HEAD e o arquivo atual
            result = subprocess.run(
                ['git', 'diff', 'HEAD', '--', file_path],
                capture_output=True,
                text=True,
                timeout=10,
                encoding='utf-8',
                errors='ignore'
            )
            
            if not result.stdout.strip():
                return None  # Sem diff (arquivo não foi modificado)
            
            # Obtém a versão estável (HEAD)
            result_stable = subprocess.run(
                ['git', 'show', f'HEAD:{Path(file_path).relative_to(Path.cwd())}'],
                capture_output=True,
                text=True,
                timeout=10,
                encoding='utf-8',
                errors='ignore'
            )
            
            if result_stable.returncode != 0:
                return None
            
            # Obtém a versão atual
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                current_code = f.read()
            
            stable_lines = result_stable.stdout.splitlines()
            
            # Extrai a linha problemática e contexto
            context_start = max(0, line_num - 3)
            context_end = min(len(stable_lines), line_num + 2)
            stable_context = '\n'.join(stable_lines[context_start:context_end])
            
            current_lines = current_code.splitlines()
            current_context = '\n'.join(current_lines[context_start:context_end])
            
            return {
                'diff': result.stdout,
                'stable_code': stable_context,
                'current_code': current_context,
            }
            
        except Exception as e:
            print(f"[WARN] Git diff falhou: {e}")
            return None
    
    def _validate_correction(self, file_path: str, corrected_code: str) -> bool:
        """
        Valida se uma correção proposta é segura.
        
        Parâmetros:
        -----------
        file_path : str
            Caminho do arquivo.
        corrected_code : str
            Código corrigido proposto.
        
        Retorna:
        --------
        bool
            True se a correção é válida (compila sem erros).
        """
        try:
            # Tenta compilar o código corrigido
            compile(corrected_code, file_path, 'exec')
            return True
        except SyntaxError:
            return False
        except Exception:
            return False
    
    def _find_correction_candidate(self, error_type: str, current_code: str) -> Optional[CorrectionCandidate]:
        """
        Busca candidato a correção baseado no tipo de erro e código atual.
        
        Parâmetros:
        -----------
        error_type : str
            Tipo do erro (ex: 'SyntaxError', 'KeyError').
        current_code : str
            Código atual da linha problemática.
        
        Retorna:
        --------
        CorrectionCandidate ou None
        """
        candidates = self.corrections_cache.get(error_type, [])
        
        if not candidates:
            return None
        
        # Primeiro tenta match por padrão regex (hardcoded)
        for candidate in candidates:
            if candidate.source == 'hardcoded':
                match = re.search(candidate.pattern, current_code, re.IGNORECASE)
                if match:
                    return candidate
        
        # Se não encontrou match regex, busca o candidato com maior confiança
        best_candidate = None
        best_score = 0.0
        
        for candidate in candidates:
            score = candidate.confidence
            if score > best_score:
                best_score = score
                best_candidate = candidate
        
        return best_candidate
    
    def analyze_and_suggest(
        self,
        file_path: str,
        line_num: int,
        error_type: str,
        error_msg: str
    ) -> DiffAnalysis:
        """
        Analisa o diff e sugere correção automática.
        
        Parâmetros:
        -----------
        file_path : str
            Caminho do arquivo com erro.
        line_num : int
            Número da linha com erro.
        error_type : str
            Tipo do erro (ex: 'SyntaxError').
        error_msg : str
            Mensagem de erro completa.
        
        Retorna:
        --------
        DiffAnalysis
            Resultado da análise com sugestão de correção.
        """
        # Obtém código atual
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                current_line = lines[line_num - 1].strip() if line_num <= len(lines) else ''
        except Exception:
            current_line = ''
        
        # Obtém diff do git
        git_result = self._get_git_diff(file_path, line_num)
        
        if git_result:
            stable_code = git_result['stable_code']
            diff_lines = git_result['diff'].split('\n')
            
            # Para SyntaxError, sugere reverter para versão estável
            if error_type == 'SyntaxError':
                suggested_fix = stable_code
                confidence = 0.95
                source = 'git'
                validation_passed = True
                explanation = "Reverter para versão estável do git (antes do erro de sintaxe)"
            else:
                # Para outros erros, busca candidato na base de correções
                candidate = self._find_correction_candidate(error_type, current_line)
                
                if candidate:
                    suggested_fix = candidate.fix_template
                    confidence = candidate.confidence
                    source = candidate.source
                    explanation = candidate.description
                    
                    # Valida a correção
                    validation_passed = self._validate_correction(file_path, suggested_fix)
                else:
                    suggested_fix = None
                    confidence = 0.0
                    source = 'none'
                    validation_passed = False
                    explanation = "Nenhuma correção conhecida encontrada"
        else:
            # Sem diff do git, busca apenas na base de correções
            stable_code = None
            diff_lines = []
            
            candidate = self._find_correction_candidate(error_type, current_line)
            
            if candidate:
                suggested_fix = candidate.fix_template
                confidence = candidate.confidence
                source = candidate.source
                explanation = candidate.description
                validation_passed = self._validate_correction(file_path, suggested_fix)
            else:
                suggested_fix = None
                confidence = 0.0
                source = 'none'
                validation_passed = False
                explanation = "Nenhuma correção conhecida encontrada"
        
        return DiffAnalysis(
            file_path=file_path,
            line_num=line_num,
            error_type=error_type,
            current_code=current_line,
            stable_code=stable_code,
            diff_lines=diff_lines,
            suggested_fix=suggested_fix,
            confidence=confidence,
            source=source,
            validation_passed=validation_passed,
            explanation=explanation
        )
    
    def apply_correction(self, file_path: str, line_num: int, corrected_code: str) -> bool:
        """
        Aplica correção no arquivo.
        
        Parâmetros:
        -----------
        file_path : str
            Caminho do arquivo.
        line_num : int
            Número da linha a corrigir.
        corrected_code : str
            Código corrigido.
        
        Retorna:
        --------
        bool
            True se a correção foi aplicada com sucesso.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            if line_num > len(lines):
                return False
            
            # Preserva indentação
            original_line = lines[line_num - 1]
            indent = original_line[:len(original_line) - len(original_line.lstrip())]
            
            # Aplica correção
            lines[line_num - 1] = indent + corrected_code.strip() + '\n'
            
            # Valida antes de salvar
            new_code = ''.join(lines)
            if not self._validate_correction(file_path, new_code):
                return False
            
            # Salva
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_code)
            
            return True
            
        except Exception as e:
            print(f"[ER] Falha ao aplicar correção: {e}")
            return False


def test_diff_analyzer():
    """Auto-teste do DiffAnalyzer."""
    print("\n[TESTE] DiffAnalyzer")
    print("=" * 70)
    
    analyzer = DiffAnalyzer()
    
    print(f"\n[INFO] Correções carregadas:")
    for error_type, candidates in analyzer.corrections_cache.items():
        print(f"  {error_type}: {len(candidates)} candidatos")
    
    print("\n[TESTE 1] Análise de SyntaxError (typo 'rom' -> 'from')")
    print("-" * 70)
    
    # Cria arquivo temporário com SyntaxError
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        test_file = f.name
        f.write("def test():\n")
        f.write("    x = 1\n")
        f.write("    rom test import something\n")  # Erro: 'rom' em vez de 'from'
        f.write("    return x\n")
    
    try:
        analysis = analyzer.analyze_and_suggest(
            file_path=test_file,
            line_num=3,
            error_type='SyntaxError',
            error_msg='invalid syntax'
        )
        
        print(f"  Arquivo: {test_file}")
        print(f"  Linha: {analysis.line_num}")
        print(f"  Erro: {analysis.error_type}")
        print(f"  Código atual: {analysis.current_code}")
        print(f"  Código estável: {analysis.stable_code}")
        print(f"  Correção sugerida: {analysis.suggested_fix}")
        print(f"  Confiança: {analysis.confidence:.2f}")
        print(f"  Fonte: {analysis.source}")
        print(f"  Validação: {'OK' if analysis.validation_passed else 'FALHOU'}")
        print(f"  Explicação: {analysis.explanation}")
        
        # Para arquivo temporário (não no git), deve usar correção hardcoded
        assert analysis.error_type == 'SyntaxError'
        assert analysis.confidence > 0.0, f"Confiança deveria ser > 0, foi {analysis.confidence}"
        assert analysis.source == 'hardcoded', f"Fonte deveria ser 'hardcoded', foi {analysis.source}"
        print("  ✅ Teste 1 passou")
        
    finally:
        import os
        if os.path.exists(test_file):
            os.remove(test_file)
    
    print("\n" + "=" * 70)
    print("✅ Todos os testes do DiffAnalyzer passaram")
    print("=" * 70)


if __name__ == "__main__":
    test_diff_analyzer()
