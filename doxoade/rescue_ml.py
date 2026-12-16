# doxoade/doxoade/rescue_ml.py
"""
Wrapper ML para o Protocolo Lázaro.
Integra o classificador híbrido (regras + ML) no sistema de diagnóstico.
"""
import sys
import re
from pathlib import Path
from typing import Tuple, Dict, Any, Optional

# Adicionar raiz do projeto ao path
_project_root = Path(__file__).resolve().parents[2]
_ml_path = _project_root / "research" / "machine_learning"
if str(_ml_path) not in sys.path:
    sys.path.insert(0, str(_ml_path))

# Singleton lazy-loaded
_CLASSIFIER = None

def _get_classifier():
    """Carrega o classificador híbrido uma única vez."""
    global _CLASSIFIER
    if _CLASSIFIER is None:
        try:
            from doxoade.research.machine_learning.ml_experiments.exp_hybrid_classifier import HybridClassifier
            _CLASSIFIER = HybridClassifier()
        except Exception as e:
            print(f"[WARN] Classificador ML indisponível: {e}")
            return None
    return _CLASSIFIER

def _extract_error_message(error_msg: str, error_type: str) -> str:
    """
    Extrai a mensagem de erro completa para o classificador.
    
    Exemplo:
        error_msg = "No module named 'doxcolors'"
        error_type = "ModuleNotFoundError"
        → "ModuleNotFoundError: No module named 'doxcolors'"
    """
    if error_type and error_msg:
        return f"{error_type}: {error_msg}"
    elif error_type:
        return error_type
    else:
        return error_msg

def find_remedy_ml(error_msg: str, error_type: str = "", threshold: float = 0.35) -> Dict[str, Any]:
    """
    Busca o diagnóstico mais similar no classificador híbrido.
    
    Args:
        error_msg: A mensagem de erro (ex: "No module named 'doxcolors'")
        error_type: O tipo de erro (ex: "ModuleNotFoundError")
        threshold: Limiar mínimo de confiança (0.0 a 1.0)
        
    Returns:
        Dict com 'found' (bool), 'category', 'diagnosis', 'suggestion' e 'confidence'.
    """
    classifier = _get_classifier()
    
    if classifier is None:
        return {"found": False}
    
    # Reconstruir mensagem completa
    full_error_msg = _extract_error_message(error_msg, error_type)
    
    try:
        pred = classifier.predict(full_error_msg)
        
        if pred.confidence >= threshold:
            return {
                "found": True,
                "category": pred.category,
                "diagnosis": pred.diagnosis,
                "suggestion": pred.suggestion,
                "confidence": pred.confidence,
            }
        
        return {"found": False}
        
    except Exception as e:
        print(f"[LAZARO ML] Erro na busca: {e}")
        return {"found": False}

def get_diagnosis_hybrid(error_msg: str, error_type: str = "") -> Tuple[str, str, str]:
    """
    Obtém diagnóstico usando classificador híbrido.
    
    Returns:
        (laudo, diagnóstico, sugestão)
    """
    result = find_remedy_ml(error_msg, error_type, threshold=0.35)
    
    if result["found"]:
        return (result["category"], result["diagnosis"], result["suggestion"])
    
    return ('UNKNOWN', 'Classificador ML não encontrou match', '')

# _LAUDOS original (mantido para compatibilidade)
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
}

def get_diagnosis_legacy(error_type: str) -> Tuple[str, str]:
    """
    Obtém diagnóstico usando _LAUDOS hardcoded (fallback).
    
    Returns:
        (laudo, descrição)
    """
    return _LAUDOS.get(error_type, ('Falha Desconhecida', ''))
