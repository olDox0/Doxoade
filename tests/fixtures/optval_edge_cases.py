# -*- coding: utf-8 -*-
# tests/fixtures/optval_edge_cases.py
"""
Fixture para testar casos de borda do --opt-val-apply.
Cobre: global, nonlocal, f-strings, decorators, walrus, comprehensions, etc.
"""

# Caso 1: Variável global (não deve ser renomeada)
GLOBAL_VAR = "global"

def test_global():
    global GLOBAL_VAR
    local_var = "local"
    return local_var

# Caso 2: nonlocal (não deve ser renomeada)
def outer():
    outer_var = "outer"
    def inner():
        nonlocal outer_var
        inner_var = "inner"
        return inner_var
    return inner()

# Caso 3: f-string com = (debug)
def test_fstring_debug():
    value = 42
    return f"{value=}"  # Não deve quebrar

# Caso 4: Decorator (nome do decorator é contrato)
def my_decorator(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@my_decorator
def decorated_function():
    temp_var = "temp"
    return temp_var

# Caso 5: Walrus operator (escopo vaza)
def test_walrus():
    if (n := 10) > 5:
        result = n * 2
    return result

# Caso 6: Comprehension (escopo isolado)
def test_comprehension():
    data_list = [1, 2, 3, 4, 5]
    squared = [x ** 2 for x in data_list]
    return squared

# Caso 7: Type alias (nome é contrato)
MyType = list[int]

def test_type_alias():
    my_list: MyType = [1, 2, 3]
    return my_list

# Caso 8: __all__ (string literal)
__all__ = ["test_global", "test_fstring_debug"]

# Caso 9: with ... as (contrato do bloco)
def test_with_as():
    with open("test.txt", "r") as f:
        content = f.read()
    return content

# Caso 10: except ... as (contrato do except)
def test_except_as():
    try:
        risky_operation = 1 / 0
    except ZeroDivisionError as e:
        error_msg = str(e)
        return error_msg
