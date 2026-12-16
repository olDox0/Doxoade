# doxoade/tests/lib_opt/fixtures/click/locals_blocked.py
def dangerous():
    data_value = 10
    names = locals()
    return names['data_value']