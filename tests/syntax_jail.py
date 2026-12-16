# tests/syntax_jail.py
"""Arquivo para testar a automação de reparo 3.11."""

def test_backslash():
    file = "C:\\path\\to\\file"
    # Python 3.11 CRASH: backslash in f-string
    return f"Path: {file.replace('\\', '/')}"

def test_nested_complex():
    exc_obj = Exception("Erro 'grave' aqui")
    # Python 3.11 CRASH: nested quotes and joins
    return f"Erro: {'\n  >>>   '.join(str(exc_obj).split(\"'\"))}"

def test_mixed():
    e = "Fail"
    # Padrão artifact_manager
    print(f"\x1b[31m ■ Exception: {e} - {' '.join(['a','b'].split(' '))}")