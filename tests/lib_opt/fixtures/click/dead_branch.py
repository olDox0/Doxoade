# doxoade/tests/lib_opt/fixtures/click/dead_branch.py
def choose(x):
    if False:
        return 0
    else:
        return x * 2