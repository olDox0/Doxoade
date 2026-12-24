"""
Módulo de serviço: processa dados de usuários.
Cenário: CONTRATO ALTERADO - adicionamos parâmetro 'verbose'.
"""
from __future__ import annotations
from typing import Dict, List, Any


def process_user_data(user_id: str, include_history: bool = False, verbose: bool = False) -> Dict[str, Any]:
    """
    Processa dados de um usuário.
    CONTRATO ALTERADO: (user_id: str, include_history: bool, verbose: bool)
    
    Adicionamos 'verbose' para logging detalhado.
    """
    result = {
        'user_id': user_id,
        'status': 'active',
    }
    
    if verbose:
        result['verbose_mode'] = True
    
    if include_history:
        result['history'] = _fetch_history(user_id)
    
    return result


def _fetch_history(user_id: str) -> List[str]:
    """Busca histórico de ações do usuário."""
    return [f"action_{user_id}_1", f"action_{user_id}_2"]


def validate_user(user_id: str, strict_mode: bool = True) -> bool:
    """Valida se usuário existe e está ativo."""
    if not user_id:
        return False
    
    if strict_mode:
        return len(user_id) >= 5
    
    return True


def format_output(data: Dict[str, Any], pretty: bool = False) -> str:
    """Formata dados para exibição."""
    if pretty:
        return f"User: {data.get('user_id')}\nStatus: {data.get('status')}"
    
    return f"{data.get('user_id')}|{data.get('status')}"
