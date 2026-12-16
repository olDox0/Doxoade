# doxoade/tools/ganesha_systems/ganesha_selftest.py
"""
Ganesha SelfTest - Orquestrador de Self-Tests com mapa visual compacto.

Sintaxe do mapa:
    .  = Main Premier (doxoade/__main__.py)
    ,  = Main Satélite (doxoade/doxoade/__main__.py)
    *  = CLI (doxoade/cli.py)
    -  = teste OK
    x  = teste falhou
"""
from __future__ import annotations
import ast
import sys
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional
from doxoade.tools.doxcolors import Fore, Style

_PKG_ROOT = Path(__file__).resolve().parent.parent.parent
_REPO_ROOT = _PKG_ROOT.parent

# ═══════════════════════════════════════════════════════════
#  MODELO
# ═══════════════════════════════════════════════════════════
@dataclass
class TestResult:
    suite: str        # 'premier' | 'satellite' | 'cli'
    name: str
    ok: bool
    detail: str = ''
    exception: Optional[BaseException] = None


@dataclass
class TestSuite:
    name: str          # 'premier' | 'satellite' | 'cli'
    glyph: str         # '.', ',', '*'
    color: str
    tests: List[Tuple[str, Callable]] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════
#  RUNNER
# ═══════════════════════════════════════════════════════════
class GaneshaSelfTest:

    GLYPHS = {
        'premier':   ('.', Fore.CYAN),
        'satellite': (',', Fore.MAGENTA),
        'cli':       ('*', Fore.YELLOW),
    }

    @staticmethod
    def run_suite(suite: TestSuite, verbose: bool = False) -> List[TestResult]:
        results = []
        for name, fn in suite.tests:
            try:
                fn()
                results.append(TestResult(suite.name, name, True))
                if verbose:
                    print(f"  {Fore.GREEN}✓{Style.RESET_ALL} [{suite.name}] {name}")
            except Exception as e:
                detail = traceback.format_exc()
                results.append(TestResult(suite.name, name, False, detail, e))
                if verbose:
                    print(f"  {Fore.RED}✗{Style.RESET_ALL} [{suite.name}] {name}")
                    print(f"    {Fore.RED}{type(e).__name__}: {e}{Style.RESET_ALL}")
        return results

    @staticmethod
    def render_map(all_results: List[TestResult]) -> str:
        """Renderiza mapa compacto: .--x-,-xxx-*--xxxx"""
        from collections import OrderedDict
        by_suite: 'OrderedDict[str, List[TestResult]]' = OrderedDict()
        for r in all_results:
            by_suite.setdefault(r.suite, []).append(r)

        out = []
        for suite_name, results in by_suite.items():
            glyph, color = GaneshaSelfTest.GLYPHS.get(suite_name, ('?', Fore.WHITE))
            out.append(f"{color}{Style.BRIGHT}{glyph}{Style.RESET_ALL}")
            for r in results:
                if r.ok:
                    out.append(f"{Fore.GREEN}-{Style.RESET_ALL}")
                else:
                    out.append(f"{Fore.RED}{Style.BRIGHT}x{Style.RESET_ALL}")
            out.append(f"{Style.DIM} {Style.RESET_ALL}")
        return ''.join(out)

    @staticmethod
    def report(all_results: List[TestResult], verbose: bool = False):
        total = len(all_results)
        passed = sum(1 for r in all_results if r.ok)
        failed = total - passed

        print(f"\n{Style.BRIGHT}🐘 [GANESHA SELFTEST] Mapa de Saúde{Style.RESET_ALL}\n")
        print(f"  {GaneshaSelfTest.render_map(all_results)}")
        print(f"\n  {Style.DIM}Legenda:{Style.RESET_ALL}  "
              f"{Fore.CYAN}.{Style.RESET_ALL} Premier  "
              f"{Fore.MAGENTA},{Style.RESET_ALL} Satélite  "
              f"{Fore.YELLOW}*{Style.RESET_ALL} CLI  "
              f"{Fore.GREEN}-{Style.RESET_ALL} OK  "
              f"{Fore.RED}x{Style.RESET_ALL} Falha\n")

        if failed:
            print(f"  {Fore.RED}{Style.BRIGHT}❌ {failed}/{total} falhas{Style.RESET_ALL}")
            if not verbose:
                print(f"  {Style.DIM}Use --verbose para ver detalhes.{Style.RESET_ALL}")
        else:
            print(f"  {Fore.GREEN}✅ Todos os {total} testes passaram.{Style.RESET_ALL}")

        if verbose and failed:
            print(f"\n{Style.BRIGHT}Detalhes das falhas:{Style.RESET_ALL}")
            for r in all_results:
                if not r.ok:
                    print(f"\n{Fore.RED}✗ [{r.suite}] {r.name}{Style.RESET_ALL}")
                    for line in r.detail.splitlines():
                        print(f"   {Style.DIM}{line}{Style.RESET_ALL}")

        return failed == 0


# ═══════════════════════════════════════════════════════════
#  SUÍTES PADRÃO
# ═══════════════════════════════════════════════════════════

def _suite_premier() -> TestSuite:
    """Testes do Main Premier (doxoade/__main__.py na raiz)."""
    suite = TestSuite('premier', '.', Fore.CYAN)

    def _file_exists():
        p = _REPO_ROOT / '__main__.py'
        assert p.exists(), f"Arquivo não encontrado: {p}"

    def _syntax_ok():
        p = _REPO_ROOT / '__main__.py'
        ast.parse(p.read_text(encoding='utf-8'))

    def _has_main():
        p = _REPO_ROOT / '__main__.py'
        tree = ast.parse(p.read_text(encoding='utf-8'))
        names = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        assert 'main' in names, "Função 'main' não encontrada"

    suite.tests = [
        ('file_exists', _file_exists),
        ('syntax_ok', _syntax_ok),
        ('has_main', _has_main),
    ]
    return suite


def _suite_satellite() -> TestSuite:
    """Testes do Main Satélite (doxoade/doxoade/__main__.py)."""
    suite = TestSuite('satellite', ',', Fore.MAGENTA)

    def _file_exists():
        p = _REPO_ROOT / 'doxoade' / '__main__.py'
        assert p.exists(), f"Arquivo não encontrado: {p}"

    def _syntax_ok():
        p = _REPO_ROOT / 'doxoade' / '__main__.py'
        ast.parse(p.read_text(encoding='utf-8'))

    def _has_main():
        p = _REPO_ROOT / 'doxoade' / '__main__.py'
        tree = ast.parse(p.read_text(encoding='utf-8'))
        names = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        assert 'main' in names, "Função 'main' não encontrada"

    def _has_preflight_call():
        p = _REPO_ROOT / 'doxoade' / '__main__.py'
        content = p.read_text(encoding='utf-8')
        assert 'preflight_check' in content, "preflight_check() não foi integrado ainda"

    suite.tests = [
        ('file_exists', _file_exists),
        ('syntax_ok', _syntax_ok),
        ('has_main', _has_main),
        ('has_preflight_call', _has_preflight_call),
    ]
    return suite


def _suite_cli() -> TestSuite:
    """Testes do CLI (doxoade/cli.py)."""
    suite = TestSuite('cli', '*', Fore.YELLOW)

    def _file_exists():
        p = _REPO_ROOT / 'doxoade' / 'cli.py'
        assert p.exists(), f"Arquivo não encontrado: {p}"

    def _syntax_ok():
        p = _REPO_ROOT / 'doxoade' / 'cli.py'
        ast.parse(p.read_text(encoding='utf-8'))

    def _lazy_map_present():
        p = _REPO_ROOT / 'doxoade' / 'cli.py'
        content = p.read_text(encoding='utf-8')
        assert '_doxoade_commands' in content or '_lazy_map' in content, \
            "Mapa lazy de comandos não encontrado"

    def _no_duplicate_routes():
        p = _REPO_ROOT / 'doxoade' / 'cli.py'
        tree = ast.parse(p.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                keys = [k.value for k in node.keys
                        if isinstance(k, ast.Constant) and isinstance(k.value, str)]
                if len(keys) != len(set(keys)):
                    dupes = [k for k in keys if keys.count(k) > 1]
                    raise AssertionError(f"Chaves duplicadas no dict: {set(dupes)}")

    def _all_routes_importable():
        p = _REPO_ROOT / 'doxoade' / 'cli.py'
        content = p.read_text(encoding='utf-8')
        # Heurística: extrai rotas do tipo 'mod:attr' e valida formato
        import re
        routes = re.findall(r"['\"]([\w\.]+):([\w]+)['\"]", content)
        for mod_path, attr in routes:
            assert '.' in mod_path, f"Rota sem módulo: {mod_path}:{attr}"

    def _no_ganesha_leak():
        """Detecta se código de self-test vazou para o cli.py."""
        p = _REPO_ROOT / 'doxoade' / 'cli.py'
        content = p.read_text(encoding='utf-8')
        forbidden = ['_suite_cli', 'GaneshaSelfTest', 'TestResult',
                     'suite.tests', '_file_exists', '_syntax_ok']
        for token in forbidden:
            assert token not in content, \
                f"Código de self-test vazou para cli.py: '{token}' encontrado"

    suite.tests = [
        ('file_exists', _file_exists),
        ('syntax_ok', _syntax_ok),
        ('lazy_map_present', _lazy_map_present),
        ('no_duplicate_routes', _no_duplicate_routes),
        ('all_routes_importable', _all_routes_importable),
        ('no_ganesha_leak', _no_ganesha_leak),      # ⭐ previne regressão
    ]
    return suite


# ═══════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════
def run_all(verbose: bool = False) -> bool:
    """Roda todas as suítes e retorna True se tudo passou."""
    suites = [_suite_premier(), _suite_satellite(), _suite_cli()]
    all_results: List[TestResult] = []
    for suite in suites:
        all_results.extend(GaneshaSelfTest.run_suite(suite, verbose=verbose))
    return GaneshaSelfTest.report(all_results, verbose=verbose)


if __name__ == '__main__':
    verbose = '--verbose' in sys.argv or '-v' in sys.argv
    ok = run_all(verbose=verbose)
    sys.exit(0 if ok else 1)
