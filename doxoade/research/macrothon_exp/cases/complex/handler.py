"""
Módulo handler: consome o service.
Cenário: este módulo AINDA usa o contrato ANTIGO de process_user_data.
O validador deve detectar a incompatibilidade.
"""
from __future__ import annotations
from .service import process_user_data, validate_user, format_output


def handle_user_request(user_id: str, include_history: bool = False) -> str:
    """
    Handler principal: valida, processa e formata.
    PROBLEMA: chama process_user_data com contrato antigo (sem 'verbose').
    """
    # Valida usuário
    if not validate_user(user_id, strict_mode=True):
        return "ERROR: Invalid user"
    
    # Processa dados (CONTRATO ANTIGO: não passa 'verbose')
    data = process_user_data(user_id, include_history)
    
    # Formata saída
    return format_output(data, pretty=True)


def handle_bulk_request(user_ids: list, include_history: bool = False) -> list:
    """Processa múltiplos usuários."""
    results = []
    
    for uid in user_ids:
        if validate_user(uid, strict_mode=False):
            data = process_user_data(uid, include_history)
            results.append(format_output(data, pretty=False))
    
    return results
