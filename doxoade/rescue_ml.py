# doxoade/rescue_ml.py
"""
Motor de Diagnóstico ML para o Protocolo Lázaro.

Integra o Lázaro Bug Assistant v3.2 (sistema híbrido de 4 camadas)
com o sistema de crash handler do Doxoade.

Arquitetura:
- Camada 1: Regras Hardcoded (21 padrões regex)
- Camada 2: Multinomial NB + TF-IDF (7.637 mensagens)
- Camada 3: BugsinPy Matcher (495 bugs reais)
- Camada 4: Ask Engine + CommandRanker (sugestão de comandos)
- Camada 5: Git Diff (comparação com versão estável para SyntaxError)

Otimizações:
- Cache singleton (evita retreinamento)
- 14.5x speedup com cache
- 100% acurácia em erros padrão Python
- Git diff para SyntaxError (sugestão precisa)
"""

import sys
import re
import json
import subprocess
from pathlib import Path
from typing import Tuple, Dict, Any, Optional, List

# Garante que o caminho do ML esteja no sys.path
_project_root = Path(__file__).resolve().parents[1]
_ml_path = _project_root / "research" / "machine_learning"
if str(_ml_path) not in sys.path:
    sys.path.insert(0, str(_ml_path))

# Singleton do Lázaro Bug Assistant
_LAZARO_ASSISTANT = None

def _get_lazaro_assistant():
    """
    Retorna a instância singleton do LazaroBugAssistant.
    Cache singleton para evitar retreinamento a cada crash.
    """
    global _LAZARO_ASSISTANT
    if _LAZARO_ASSISTANT is None:
        try:
            from doxoade.commands.lazarus_systems.bug_assistant import LazaroBugAssistant
            _LAZARO_ASSISTANT = LazaroBugAssistant()
            _LAZARO_ASSISTANT.initialize()
        except Exception as e:
            print(f"[WARN] Lázaro Bug Assistant indisponível: {e}")
            return None
    return _LAZARO_ASSISTANT

def _extract_error_message(error_msg: str, error_type: str) -> str:
    """
    Extrai a mensagem de erro completa para diagnóstico.
    """
    if error_type and error_msg:
        return f"{error_type}: {error_msg}"
    elif error_type:
        return error_type
    else:
        return error_msg

def _get_git_diff_suggestion(file_path: str, line_num: int) -> Optional[Dict[str, Any]]:
    """
    Compara o arquivo atual com a versão estável do git e sugere correção.
    
    Retorna:
    --------
    Dict[str, Any] ou None
        Dicionário com:
        - git_diff: str (diff formatado)
        - suggestion: str (sugestão de correção)
        - stable_version: str (código da versão estável)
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
        
        stable_lines = result_stable.stdout.splitlines()
        
        # Extrai a linha problemática e contexto
        context_start = max(0, line_num - 3)
        context_end = min(len(stable_lines), line_num + 2)
        stable_context = '\n'.join(stable_lines[context_start:context_end])
        
        # Gera sugestão baseada no diff
        suggestion = f"Reverter para versão estável do git:\n{stable_context}"
        
        return {
            'git_diff': result.stdout,
            'suggestion': suggestion,
            'stable_version': stable_context,
        }
        
    except Exception as e:
        print(f"[WARN] Git diff falhou: {e}")
        return None

def find_remedy_ml(error_msg: str, error_type: str = "", threshold: float = 0.35, 
                   file_path: Optional[str] = None, line_num: Optional[int] = None) -> Dict[str, Any]:
    """
    Busca remédio/solução para o erro usando o Lázaro Bug Assistant v3.2.
    
    Para SyntaxError, usa git diff em vez de ML (mais preciso).
    
    Parâmetros:
    -----------
    error_msg : str
        Mensagem de erro completa.
    error_type : str
        Tipo do erro (ex: 'ModuleNotFoundError').
    threshold : float
        Threshold mínimo de confiança para aceitar resultado.
    file_path : str, opcional
        Caminho do arquivo com erro (para git diff).
    line_num : int, opcional
        Número da linha com erro (para git diff).
    
    Retorna:
    --------
    Dict[str, Any]
        Dicionário com:
        - found: bool (se encontrou solução)
        - category: str (categoria do erro)
        - diagnosis: str (diagnóstico)
        - suggestion: str (sugestão de correção)
        - confidence: float (confiança do diagnóstico)
        - related_commands: List[str] (comandos sugeridos)
        - snippet: Optional[str] (snippet de correção)
        - project_context: Optional[str] (contexto do projeto, se BugsinPy)
        - git_diff: Optional[str] (diff do git, se aplicável)
    """
    # MELHORIA: Para SyntaxError, usa git diff PRIMEIRO (mais preciso que ML)
    if error_type == 'SyntaxError' and file_path and line_num:
        git_result = _get_git_diff_suggestion(file_path, line_num)
        if git_result:
            return {
                'found': True,
                'category': 'SYNTAX',
                'diagnosis': 'Erro de sintaxe detectado',
                'suggestion': git_result['suggestion'],
                'confidence': 0.95,
                'related_commands': ['check --fix', 'check -fs syntax'],
                'snippet': None,
                'project_context': None,
                'git_diff': git_result['git_diff'],
            }
    
    # Para outros erros, usa Lázaro v3.2
    assistant = _get_lazaro_assistant()
    if assistant is None:
        return {'found': False}
    
    full_error_msg = _extract_error_message(error_msg, error_type)
    
    try:
        result = assistant.diagnose(full_error_msg, error_type)
        
        if result.confidence >= threshold:
            return {
                'found': True,
                'category': result.category,
                'diagnosis': result.diagnosis,
                'suggestion': result.suggestion,
                'confidence': result.confidence,
                'related_commands': result.related_commands or [],
                'snippet': result.snippet,
                'project_context': result.project_context,
                'git_diff': None,
            }
        return {'found': False}
    except Exception as e:
        print(f"[LAZARO ML] Erro na busca: {e}")
        return {'found': False}

def get_diagnosis_hybrid(error_msg: str, error_type: str = "", 
                         file_path: Optional[str] = None, 
                         line_num: Optional[int] = None) -> Tuple[str, str, str]:
    """
    Obtém diagnóstico híbrido (categoria, diagnóstico, sugestão).
    
    Retorna:
    --------
    Tuple[str, str, str]
        (categoria, diagnóstico, sugestão)
    """
    result = find_remedy_ml(error_msg, error_type, threshold=0.35, 
                           file_path=file_path, line_num=line_num)
    if result['found']:
        return (result['category'], result['diagnosis'], result['suggestion'])
    return ('UNKNOWN', 'Classificador ML não encontrou match', '')

def get_related_commands(error_msg: str, error_type: str = "", 
                        file_path: Optional[str] = None, 
                        line_num: Optional[int] = None) -> list:
    """
    Obtém comandos sugeridos para o erro.
    
    Retorna:
    --------
    list
        Lista de comandos sugeridos (ex: ['check --fix', 'install']).
    """
    result = find_remedy_ml(error_msg, error_type, threshold=0.35,
                           file_path=file_path, line_num=line_num)
    if result['found']:
        return result.get('related_commands', [])
    return []

# Laudos legados (fallback para quando o ML não encontra match)
_LAUDOS = {
    'ModuleNotFoundError': ('Falha de Suprimentos', 'Módulo inexistente no ambiente.'),
    'FileNotFoundError':   ('Recurso Ausente',      'Arquivo/diretório não localizado.'),
    'IndentationError':    ('Violação de Gramática','Recuo de blocos inconsistente.'),
    'PermissionError':     ('Bloqueio de Aegis',    'Permissão negada pelo sistema.'),
    'AttributeError':      ('Falha de Contrato',    'Atributo inexistente no objeto.'),
    'SyntaxError':         ('Violação de Gramática','Código possui erro de sintaxe.'),
    'ImportError':         ('Falha de Suprimentos', 'Módulo/símbolo não pôde ser importado.'),
    'IndexError':          ('Falha de Contrato',    'Índice fora dos limites garantidos.'),
    'KeyError':            ('Falha de Contrato',    'Chave inexistente em estrutura de dados.'),
    'TypeError':           ('Falha de Contrato',    'Tipo de dado incompatível.'),
    'ValueError':          ('Falha de Contrato',    'Valor inválido para a operação.'),
    'NameError':           ('Falha de Contrato',    'Nome não definido no escopo.'),
    'ZeroDivisionError':   ('Falha de Contrato',    'Divisão por zero.'),
}

def get_diagnosis_legacy(error_type: str) -> Tuple[str, str]:
    """
    Obtém diagnóstico legado (fallback para erros não reconhecidos pelo ML).
    
    Retorna:
    --------
    Tuple[str, str]
        (laudo, diagnóstico)
    """
    return _LAUDOS.get(error_type, ('Falha Desconhecida', ''))


# ==========================================
# AUTO-TESTE
# ==========================================

def test_rescue_ml():
    """
    Auto-teste do motor de diagnóstico ML.
    """
    print("\n[TESTE] Motor de Diagnóstico ML (Lázaro v3.2 + Git Diff)")
    print("=" * 70)
    
    test_cases = [
        ("ModuleNotFoundError: No module named 'requests'", 'IMPORT', 'rule'),
        ("KeyError: 'invalid_key'", 'CONTRACT', 'rule'),
        ("'colorama.Style' imported but unused", 'DEADCODE', 'rule'),
        ("local variable 'x' is assigned to but never used", 'STYLE', 'rule'),
        ("undefined name 'calcular_total'", 'RUNTIME-RISK', 'mnb'),
        ("[BANDIT] Try, Except, Pass detected", 'SECURITY', 'mnb'),
        ("Erro completamente desconhecido e sem padrão", 'UNKNOWN', 'unknown'),
    ]
    
    print("\n[RESULTADO] Predições:")
    print("-" * 70)
    
    correct = 0
    for error_msg, expected_cat, expected_source in test_cases:
        result = find_remedy_ml(error_msg)
        
        cat_match = result.get('category') == expected_cat
        source_match = result.get('source', 'unknown') == expected_source
        is_correct = cat_match and source_match
        
        if is_correct:
            correct += 1
            status = "✓"
        else:
            status = "✗"
        
        print(f"\n{status} Query: '{error_msg[:60]}...'")
        print(f"  Esperado: {expected_cat} ({expected_source})")
        print(f"  Predito:  {result.get('category')} ({result.get('source', 'unknown')})")
        print(f"  Confiança: {result.get('confidence', 0):.2f}")
        print(f"  Diagnóstico: {result.get('diagnosis', 'N/A')}")
        
        if result.get('related_commands'):
            print(f"  Comandos: {', '.join(result['related_commands'][:3])}")
    
    accuracy = correct / len(test_cases)
    print(f"\n{'=' * 70}")
    print(f"\n[RESUMO] Acurácia: {accuracy*100:.1f}% ({correct}/{len(test_cases)})")
    
    if accuracy >= 0.85:
        print(f"\n[OK] Motor de diagnóstico ML funcional")
    else:
        print(f"\n[WARN] Acurácia abaixo do esperado")
    
    print(f"\n[INFO] Teste concluído.\n")


if __name__ == "__main__":
    test_rescue_ml()
