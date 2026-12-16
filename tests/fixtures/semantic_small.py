# tests/fixtures/semantic_small.py
# -*- coding: utf-8 -*-
"""
Fixture de controle para VariableOptimizer (modo semantic=True).
Cada variável cobre exatamente UM comportamento esperado.
NÃO EXECUTE este arquivo — é apenas source para o parser.
"""

def single_token_drop():
    # Deve virar 'usr' (drop de 'data')
    user_data = 1
    # Deve virar 'cfg' (drop de 'dict')
    config_dict = 2
    return user_data, config_dict


def multi_token_compose():
    # DEVE virar 'err_msg'  ← o crash está AQUI
    error_message = 1
    # DEVE virar 'usr_cfg'
    user_config = 2
    # DEVE virar 'tot_cnt'
    total_count = 3
    # DEVE virar 'cur_idx'
    current_index = 4
    return error_message, user_config, total_count, current_index


def fallback_cases():
    # DEVE cair no clássico (None ou v0/s0):
    # 'handling' sem abreviação → não compõe
    error_handling = 1
    # 'x' já é curto, não compensa renomear
    x_data = 2
    # Palavra única sem match
    zzz = 3
    return error_handling, x_data, zzz


def no_op_filter():
    # Já é curto, filtro no-op deve rejeitar
    idx = 1
    # Abreviação é do mesmo tamanho → no-op
    num = 2
    return idx, num


def long_name():
    # DEVE virar 'usr_cfg_cur' (todos os tokens mapeados)
    user_config_current = 1
    return user_config_current
