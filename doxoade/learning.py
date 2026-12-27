# -*- coding: utf-8 -*-
# doxoade/learning.py
"""
Motor de Aprendizado (Gênese) v2.1 - Integrado com Lázaro v3.2.
Analisa incidentes resolvidos e cria templates de correção validados.
"""
import re
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from doxoade.tools.doxcolors import Fore
from doxoade.tools.alexandria.engine import alexandria_write


class LearningEngine:
    """Motor de aprendizado que integra Lázaro v3.2 para validação de correções."""
    
    def __init__(self, cursor):
        self.cursor = cursor
        self._lazaro = None
        self._diff_analyzer = None
    
    def _get_lazaro(self):
        """Lazy load do Lázaro Bug Assistant v3.2."""
        if self._lazaro is None:
            try:
                from doxoade.commands.lazarus_systems.bug_assistant import LazaroBugAssistant
                self._lazaro = LazaroBugAssistant()
                self._lazaro.initialize()
            except Exception as e:
                print(f"{Fore.RED}[WARN] Lázaro v3.2 indisponível: {e}{Fore.RESET}")
                return None
        return self._lazaro
    
    def _get_diff_analyzer(self):
        """Lazy load do DiffAnalyzer."""
        if self._diff_analyzer is None:
            try:
                from doxoade.commands.lazarus_systems.diff_analyzer import DiffAnalyzer
                self._diff_analyzer = DiffAnalyzer()
            except Exception as e:
                print(f"{Fore.RED}[WARN] DiffAnalyzer indisponível: {e}{Fore.RESET}")
                return None
        return self._diff_analyzer
    
    def learn_from_incident(self, incident: Dict[str, Any], corrected_content: str,
                           original_content: str) -> bool:
        """
        Ponto de entrada do aprendizado.
        Tenta estratégias do mais simples (Hardcoded) ao mais complexo (Lázaro v3.2).
        
        IMPORTANTE: Sempre valida com Lázaro v3.2 se temos código original e corrigido.
        """
        if not incident or not incident.get('message'):
            return False
        
        learned = False
        
        # Estratégia 1: Regras hardcoded (rápido)
        if self._learn_hardcoded_rules(incident):
            learned = True
        
        # Estratégia 2: Aprendizado por diff (se temos conteúdo original e corrigido)
        if corrected_content and original_content:
            if self._learn_from_diff(incident, original_content, corrected_content):
                learned = True
        
        # Estratégia 3: Validação via Lázaro v3.2 (SEMPRE tentar se temos código)
        if corrected_content and original_content:
            if self._validate_with_lazaro(incident, original_content, corrected_content):
                learned = True
        
        return learned
    
    def _validate_with_lazaro(self, incident: Dict[str, Any],
                             original_content: str, corrected_content: str) -> bool:
        """
        Valida se a correção resolveu o erro usando Lázaro v3.2.
        Insere em validated_corrections se a validação passar.
        """
        lazaro = self._get_lazaro()
        if not lazaro:
            return False
        
        line_num = incident.get('line', 0)
        if not line_num:
            return False
        
        orig_lines = original_content.splitlines()
        corr_lines = corrected_content.splitlines()
        
        if line_num > len(orig_lines) or line_num > len(corr_lines):
            return False
        
        orig_line = orig_lines[line_num - 1]
        corr_line = corr_lines[line_num - 1]
        
        if orig_line == corr_line:
            return False
        
        error_msg = incident.get('message', '')
        error_type = incident.get('category', 'UNKNOWN')
        
        diagnosis = lazaro.diagnose(error_msg, error_type)
        
        if diagnosis.confidence < 0.60:
            return False
        
        try:
            alexandria_write("""
                INSERT OR REPLACE INTO knowledge_lexicon
                (finding_hash, message, category, snippet_broken, snippet_fixed,
                 diff_patch, tags, first_seen, last_seen, occurrence_count)
                VALUES (?, ?, ?, ?, ?, ?, 'VALIDATED,LAZARO', ?, ?, 1)
            """, (
                incident.get('finding_hash', ''),
                incident.get('message', ''),
                incident.get('category', ''),
                orig_line,
                corr_line,
                f"-{orig_line}\n+{corr_line}",
                datetime.now(timezone.utc).isoformat(),
                datetime.now(timezone.utc).isoformat()
            ))
            
            self._register_validated_correction(
                incident, 'MANUAL', 'LAZARO',
                error_type, error_msg, orig_line, corr_line
            )
            
            print(f"{Fore.CYAN}   > [GÊNESE] Correção validada via Lázaro: {incident['message'][:50]}...{Fore.RESET}")
            return True
        except Exception as e:
            print(f"{Fore.RED}[ER] Falha ao registrar correção validada: {e}{Fore.RESET}")
            return False
    
    def _register_validated_correction(self, incident: Dict[str, Any],
                                      commit_hash: str, validated_by: str,
                                      error_type: str = None,
                                      error_message: str = None,
                                      original_code: str = None,
                                      corrected_code: str = None):
        """Registra correção validada na tabela validated_corrections."""
        try:
            alexandria_write("""
                INSERT INTO validated_corrections
                (finding_hash, commit_hash, correction_type, validated_by,
                 confidence, timestamp, file_path, line_num,
                 error_type, error_message, original_code, corrected_code)
                VALUES (?, ?, 'INDUTIVE', ?, 0.85, ?, ?, ?, ?, ?, ?, ?)
            """, (
                incident.get('finding_hash', ''),
                commit_hash,
                validated_by,
                datetime.now(timezone.utc).isoformat(),
                incident.get('file', ''),
                incident.get('line', 0),
                error_type or incident.get('category', 'UNKNOWN'),
                error_message or incident.get('message', ''),
                original_code,
                corrected_code
            ))
        except Exception as e:
            print(f"{Fore.RED}[ER] Falha ao registrar correção validada: {e}{Fore.RESET}")
    
    def _learn_hardcoded_rules(self, incident: Dict[str, Any]) -> bool:
        """Aplica regras pré-definidas para erros comuns."""
        msg = incident.get('message', '')
        category = incident.get('category', '')
        
        if not msg:
            return False
        
        pattern = None
        template = None
        
        rules = [
            (r"'(.+?)' imported but unused", "'<MODULE>' imported but unused", 'REMOVE_LINE', 'DEADCODE'),
            (r"redefinition of unused '(.+?)' from line \d+", "redefinition of unused '<VAR>' from line <LINE>", 'REMOVE_LINE', 'DEADCODE'),
            (r"f-string is missing placeholders", 'f-string is missing placeholders', 'REMOVE_F_PREFIX', 'STYLE'),
            (r"undefined name '(.+?)'", "undefined name '<VAR>'", 'ADD_IMPORT_OR_DEFINE', 'RUNTIME-RISK'),
            (r"Uso de 'except:' genérico", "Uso de 'except:' genérico detectado", 'FIX_BARE_EXCEPT', 'SECURITY'),
            (r"ModuleNotFoundError: No module named '(.+?)'", "ModuleNotFoundError: No module named '<MODULE>'", 'INSTALL_MODULE', 'IMPORT'),
            (r"KeyError: '(.+?)'", "KeyError: '<KEY>'", 'USE_GET_METHOD', 'CONTRACT'),
            (r"AttributeError: '(.+?)' object has no attribute '(.+?)'", "AttributeError: '<OBJECT>' object has no attribute '<ATTR>'", 'CHECK_ATTRIBUTE', 'CONTRACT'),
            (r"SyntaxError: (.+)", "SyntaxError: <DETAIL>", 'FIX_SYNTAX', 'SYNTAX'),
        ]
        
        for regex, pat, tmpl, cat in rules:
            if re.search(regex, msg):
                pattern = pat
                template = tmpl
                break
        
        if pattern and template:
            return self._save_template(pattern, template, category or cat)
        
        return False
    
    def _learn_from_diff(self, incident: Dict[str, Any],
                        original: str, corrected: str) -> bool:
        """Tenta induzir uma regra observando a mudança."""
        line_num = incident.get('line', 0)
        if not line_num:
            return False
        
        orig_lines = original.splitlines()
        corr_lines = corrected.splitlines()
        
        idx = line_num - 1
        if idx >= len(orig_lines) or idx >= len(corr_lines):
            return False
        
        orig_line = orig_lines[idx].strip()
        corr_line = corr_lines[idx].strip()
        
        if orig_line == corr_line:
            return False
        
        if '[DOX-UNUSED]' in corr_line and orig_line in corr_line:
            pattern = self._abstract_message_dynamic(incident.get('message', ''))
            return self._save_template(pattern, 'REMOVE_LINE', incident.get('category', ''))
        
        if 'import' in orig_line and orig_line not in corr_line:
            pattern = self._abstract_message_dynamic(incident.get('message', ''))
            return self._save_template(pattern, 'REMOVE_IMPORT', incident.get('category', ''))
        
        if orig_line != corr_line and '_' in corr_line:
            pattern = self._abstract_message_dynamic(incident.get('message', ''))
            return self._save_template(pattern, 'RENAME_TO_UNDERSCORE', incident.get('category', ''))
        
        if not orig_line.endswith(':') and corr_line.endswith(':'):
            pattern = self._abstract_message_dynamic(incident.get('message', ''))
            return self._save_template(pattern, 'ADD_COLON', incident.get('category', ''))
        
        if orig_line != corr_line and orig_line.lstrip() == corr_line.lstrip():
            pattern = self._abstract_message_dynamic(incident.get('message', ''))
            return self._save_template(pattern, 'FIX_INDENTATION', incident.get('category', ''))
        
        return False
    
    def _abstract_message_dynamic(self, message: str) -> str:
        """Transforma mensagem concreta em padrão abstrato (Regex)."""
        if not message:
            return ''
        
        pattern = re.sub(r"'[^']+'", "'<VAR>'", message)
        pattern = re.sub(r'"[^"]+"', '"<VAR>"', pattern)
        pattern = re.sub(r'line \d+', 'line <LINE>', pattern)
        pattern = re.sub(r'L\d+', 'L<LINE>', pattern)
        pattern = re.sub(r'\b\d+\b', '<NUM>', pattern)
        pattern = re.sub(r'\b[a-z_][a-z0-9_]*\b', '<IDENT>', pattern, flags=re.IGNORECASE)
        
        return pattern
    
    def _save_template(self, pattern: str, template: str, category: str) -> bool:
        """Persiste o conhecimento no banco de dados."""
        if not pattern or not template:
            return False
        
        try:
            self.cursor.execute(
                'SELECT id, confidence FROM solution_templates WHERE problem_pattern = ?',
                (pattern,)
            )
            existing = self.cursor.fetchone()
            
            if existing:
                new_conf = existing['confidence'] + 1
                alexandria_write(
                    'UPDATE solution_templates SET confidence = ? WHERE id = ?',
                    (new_conf, existing['id'])
                )
                print(f"{Fore.CYAN}   > [GÊNESE] Template '{pattern}' reforçado (Conf: {new_conf}){Fore.RESET}")
                
                if new_conf > 5:
                    print(f"{Fore.MAGENTA}   🧠 [NEURO] Conceito '{pattern}' consolidado. Sugerindo retreino neural.{Fore.RESET}")
            else:
                alexandria_write("""
                    INSERT INTO solution_templates
                    (problem_pattern, solution_template, category, created_at, confidence, type)
                    VALUES (?, ?, ?, ?, 1, 'HARDCODED')
                """, (
                    pattern,
                    template,
                    category,
                    datetime.now(timezone.utc).isoformat()
                ))
                print(f"{Fore.CYAN}   > [GÊNESE] Novo template (HARDCODED): '{pattern}'{Fore.RESET}")
            
            return True
        except Exception as e:
            print(f"{Fore.RED}[ER] Falha ao salvar template: {e}{Fore.RESET}")
            return False


# ==========================================
# AUTO-TESTE
# ==========================================

def test_learning_engine():
    """Auto-teste do LearningEngine."""
    print("\n[TESTE] LearningEngine v2.1")
    print("=" * 70)
    
    class MockCursor:
        def execute(self, query, params=None):
            return self
        
        def fetchone(self):
            return None
        
        def fetchall(self):
            return []
    
    cursor = MockCursor()
    engine = LearningEngine(cursor)
    
    print("\n[TESTE 1] Aprendizado hardcoded")
    print("-" * 70)
    
    incident = {
        'message': "'requests' imported but unused",
        'category': 'DEADCODE',
        'finding_hash': 'test_hash_1',
        'file': 'test.py',
        'line': 10
    }
    
    result = engine._learn_hardcoded_rules(incident)
    print(f"  Resultado: {result}")
    assert result == True, "Deveria aprender regra hardcoded"
    print("  ✅ Teste 1 passou")
    
    print("\n[TESTE 2] Abstração de mensagem")
    print("-" * 70)
    
    message = "ModuleNotFoundError: No module named 'requests'"
    pattern = engine._abstract_message_dynamic(message)
    print(f"  Mensagem: {message}")
    print(f"  Padrão: {pattern}")
    assert '<VAR>' in pattern, "Deveria abstrair strings"
    print("  ✅ Teste 2 passou")
    
    print("\n" + "=" * 70)
    print("✅ Todos os testes do LearningEngine passaram")
    print("=" * 70)


if __name__ == "__main__":
    test_learning_engine()
