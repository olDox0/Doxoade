# doxoade/tests/A.py
from doxoade.tools.filesystem import some_tool  # Import "sujo" (deve virar doxoade.tools)

def feat_alpha(x: int) -> int:
    """Função a ser movida para B.py"""
    return x + 42

def remain_here():
    return "Fiquei no A"