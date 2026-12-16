# doxoade/tools/ganesha_systems/ganesha_preflight.py
"""Ganesha Preflight - Valida cli.py antes do Click carregar."""
from __future__ import annotations
import ast
import sys
from pathlib import Path
from typing import Optional
from doxoade.tools.doxcolors import Fore, Style


def _render_syntax_error(cli_file: Path, exc: SyntaxError) -> None:
    from .ganesha_render import CodeRenderer
    from .ganesha_diff import SyntaxPatchSuggester

    line_no = exc.lineno or 1
    print(f"\n{Fore.RED}{Style.BRIGHT}🐘 [GANESHA PREFLIGHT] cli.py não pode ser importado!{Style.RESET_ALL}\n")
    print(f"   {Fore.YELLOW}{cli_file}:{line_no}{Style.RESET_ALL}")
    print(CodeRenderer.render_snippet(cli_file, line_no, context=2))
    print(f"\n   {Fore.RED}{Style.BRIGHT}SyntaxError:{Style.RESET_ALL} {exc.msg}")

    patch = SyntaxPatchSuggester.suggest(cli_file, exc)
    if patch:
        print(f"\n   {Fore.CYAN}💡 Patch sugerido:{Style.RESET_ALL}")
        print(patch)
    else:
        print(f"\n   {Fore.YELLOW}💡 Nenhum patch automático disponível. Revise a linha {line_no}.{Style.RESET_ALL}")
    print()


def preflight_check(cli_file: Optional[Path] = None, exit_on_error: bool = True) -> bool:
    """
    Valida sintaxe do cli.py. Retorna True se OK, False se inválido.
    Se exit_on_error=True, chama sys.exit(1) com relatório.
    """
    if cli_file is None:
        cli_file = Path(__file__).parent.parent.parent / 'cli.py'

    if not cli_file.exists():
        return True  # nada a validar

    try:
        ast.parse(cli_file.read_text(encoding='utf-8', errors='ignore'))
        return True
    except SyntaxError as e:
        _render_syntax_error(cli_file, e)
        if exit_on_error:
            sys.exit(1)
        return False


# ═══════════════════════════════════════════════════════════
#  SELF-TEST
# ═══════════════════════════════════════════════════════════
if __name__ == '__main__':
    import tempfile
    print("🧪 [SELF-TEST] ganesha_preflight.py\n")

    with tempfile.TemporaryDirectory() as td:
        # Teste 1: arquivo OK
        ok = Path(td) / 'ok.py'
        ok.write_text("a = 1\nb = 2\n", encoding='utf-8')
        print("─── Teste 1: arquivo válido ───")
        result = preflight_check(ok, exit_on_error=False)
        print(f"   → retorno: {result} (esperado: True)\n")
        assert result is True

        # Teste 2: vírgula faltando (o caso real do cli.py:112)
        bad = Path(td) / 'bad.py'
        bad.write_text(
            "DICT = {\n"
            "    'a': 'x:y',\n"
            "    'b': 'x:y'\n"        # ← falta vírgula aqui (linha 3)
            "    'c': 'x:y',\n"        # ← SyntaxError na linha 4
            "}\n",
            encoding='utf-8'
        )
        print("─── Teste 2: vírgula faltando (não deve estourar, só reportar) ───")
        result = preflight_check(bad, exit_on_error=False)
        print(f"   → retorno: {result} (esperado: False)\n")
        assert result is False

    print("✅ Self-test concluído.")
