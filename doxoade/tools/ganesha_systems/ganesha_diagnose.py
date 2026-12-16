# doxoade/tools/ganesha_systems/ganesha_diagnose.py
"""
Ganesha Diagnose - Diagnóstico automático em runtime.

Acionado quando um comando do CLI falha. Classifica o erro,
mostra o snippet do ponto exato e sugere correções.
"""
from __future__ import annotations
import difflib
import importlib
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List, Tuple
from doxoade.tools.doxcolors import Fore, Style


# ═══════════════════════════════════════════════════════════
#  MODELO
# ═══════════════════════════════════════════════════════════
@dataclass
class Diagnosis:
    """Resultado de um diagnóstico."""
    category: str            # 'import', 'name', 'syntax', 'attribute', ...
    summary: str             # "Módulo 'X' não encontrado"
    snippet: str = ''        # snippet do código com highlight
    suggestions: List[str] = None
    patch: str = ''          # diff sugerido, se aplicável
    related_files: List[str] = None

    def __post_init__(self):
        if self.suggestions is None:
            self.suggestions = []
        if self.related_files is None:
            self.related_files = []


# ═══════════════════════════════════════════════════════════
#  DIAGNOSTICADOR
# ═══════════════════════════════════════════════════════════
class GaneshaDiagnose:
    """Classifica exceções e produz Diagnosis com contexto."""

    # ─── API pública ──────────────────────────────────────
    @staticmethod
    def diagnose(exc: BaseException, project_root: Optional[Path] = None) -> Diagnosis:
        """Classifica a exceção e retorna um Diagnosis estruturado."""
        if project_root is None:
            project_root = Path.cwd()

        # Delega por tipo
        if isinstance(exc, ImportError):
            return GaneshaDiagnose._diag_import(exc, project_root)
        if isinstance(exc, SyntaxError):
            return GaneshaDiagnose._diag_syntax(exc)
        if isinstance(exc, NameError):
            return GaneshaDiagnose._diag_name(exc)
        if isinstance(exc, AttributeError):
            return GaneshaDiagnose._diag_attribute(exc)
        if isinstance(exc, FileNotFoundError):
            return GaneshaDiagnose._diag_file(exc, project_root)
        if isinstance(exc, KeyError):
            return GaneshaDiagnose._diag_key(exc)

        # Fallback genérico
        return GaneshaDiagnose._diag_generic(exc)

    # ─── Helpers ──────────────────────────────────────────
    @staticmethod
    def _find_user_frame(exc: BaseException) -> Optional[traceback.FrameSummary]:
        """
        Retorna o frame mais profundo que NÃO pertence ao Python/libs
        nem ao próprio Ganesha. Ideal: o frame do código do usuário.
        """
        frames = traceback.extract_tb(exc.__traceback__)
        # Prioridade: frames fora de site-packages, venv e ganesha_systems
        for frame in reversed(frames):
            fname = frame.filename.lower()
            if ('site-packages' in fname or '\\lib\\' in fname
                    or 'ganesha_systems' in fname):
                continue
            return frame
        return frames[-1] if frames else None

    @staticmethod
    def _render_snippet_from_frame(frame: traceback.FrameSummary) -> str:
        """Renderiza snippet a partir de um frame de traceback."""
        from .ganesha_render import CodeRenderer
        try:
            p = Path(frame.filename)
            if not p.exists():
                return ''
            # Tenta destacar o token exato da linha
            token = None
            if frame.line:
                # heurística: primeiro identificador entre aspas ou após '='
                line = frame.line
                for quote in ('"', "'"):
                    if quote in line:
                        i = line.find(quote)
                        j = line.find(quote, i + 1)
                        if j > i:
                            token = line[i + 1:j]
                            break
            return CodeRenderer.render_snippet(
                p, frame.lineno, context=2, highlight_token=token
            )
        except Exception:
            return ''

    # ─── Diagnósticos específicos ─────────────────────────
    @staticmethod
    def _diag_import(exc: ImportError, project_root: Path) -> Diagnosis:
        """Diagnóstico para ImportError / ModuleNotFoundError."""
        module_name = getattr(exc, 'name', None) or ''
        if not module_name:
            # Fallback: extrai do str(exc)
            msg = str(exc)
            if "No module named" in msg:
                module_name = msg.split("'")[1] if "'" in msg else ''

        summary = f"Módulo '{module_name}' não encontrado"
        suggestions = []

        # Sugestão de typo (ex: machine_leaning → machine_learning)
        if module_name:
            parts = module_name.split('.')
            for i in range(len(parts), 0, -1):
                parent = '.'.join(parts[:i - 1])
                leaf = parts[i - 1]
                try:
                    parent_mod = importlib.import_module(parent) if parent else None
                    if parent_mod and hasattr(parent_mod, '__path__'):
                        import pkgutil
                        available = [m.name for m in pkgutil.iter_modules(parent_mod.__path__)]
                        matches = difflib.get_close_matches(leaf, available, n=3, cutoff=0.6)
                        for m in matches:
                            suggestions.append(
                                f"Você quis dizer '{parent}.{m}'? "
                                f"(em vez de '{parent}.{leaf}')"
                            )
                except Exception:
                    continue

        # Busca o caminho real no projeto
        related = []
        if module_name:
            leaf = module_name.split('.')[-1]
            for path in project_root.rglob(f'{leaf}.py'):
                related.append(str(path.relative_to(project_root)))

        return Diagnosis(
            category='import',
            summary=summary,
            suggestions=suggestions,
            related_files=related[:5],
        )

    @staticmethod
    def _diag_syntax(exc: SyntaxError) -> Diagnosis:
        """Delega para o ganesha_diff, que já tem a lógica de patch."""
        from .ganesha_diff import SyntaxPatchSuggester
        from .ganesha_render import CodeRenderer

        snippet = ''
        patch = ''
        suggestions = []

        if exc.filename:
            p = Path(exc.filename)
            if p.exists():
                snippet = CodeRenderer.render_snippet(p, exc.lineno or 1, context=2)
                try:
                    patch = SyntaxPatchSuggester.suggest(p, exc) or ''
                except Exception:
                    patch = ''
                if not patch:
                    suggestions.append(f"Revise a linha {exc.lineno}: {exc.msg}")

        return Diagnosis(
            category='syntax',
            summary=f"SyntaxError: {exc.msg} (linha {exc.lineno})",
            snippet=snippet,
            patch=patch,
            suggestions=suggestions,
        )

    @staticmethod
    def _diag_name(exc: NameError) -> Diagnosis:
        """NameError: name 'X' is not defined."""
        msg = str(exc)
        name = ''
        if "'" in msg:
            parts = msg.split("'")
            if len(parts) >= 2:
                name = parts[1]

        frame = GaneshaDiagnose._find_user_frame(exc)
        snippet = GaneshaDiagnose._render_snippet_from_frame(frame) if frame else ''

        suggestions = []
        if name and frame:
            # Tenta achar definições similares no mesmo arquivo
            try:
                p = Path(frame.filename)
                content = p.read_text(encoding='utf-8', errors='ignore')
                # Procura por def/class com nome similar
                import re
                defs = re.findall(r'\b(?:def|class)\s+(\w+)', content)
                matches = difflib.get_close_matches(name, defs, n=3, cutoff=0.6)
                for m in matches:
                    suggestions.append(f"Você quis dizer '{m}'? (definido no mesmo arquivo)")
            except Exception:
                pass

        # Heurística especial: '_file_exists' dentro de classe = código colado
        if name.startswith('_') and frame and 'class ' in (frame.line or ''):
            suggestions.append(
                "⚠️  Isso parece código de função colado dentro de classe. "
                "Verifique se o bloco pertence a outra função."
            )

        return Diagnosis(
            category='name',
            summary=f"NameError: '{name}' não está definido",
            snippet=snippet,
            suggestions=suggestions,
        )

    @staticmethod
    def _diag_attribute(exc: AttributeError) -> Diagnosis:
        """AttributeError: 'X' object has no attribute 'Y'."""
        msg = str(exc)
        suggestions = []
        frame = GaneshaDiagnose._find_user_frame(exc)
        snippet = GaneshaDiagnose._render_snippet_from_frame(frame) if frame else ''

        # Tenta extrair objeto e atributo
        # Formato: "'module' object has no attribute 'foo'"
        import re
        m = re.search(r"'([\w\.]+)' object has no attribute '(\w+)'", msg)
        if m:
            obj, attr = m.groups()
            suggestions.append(
                f"'{attr}' não existe em '{obj}'. Verifique a versão do módulo."
            )
            # Se for módulo do projeto, sugere atributos similares
            try:
                mod = importlib.import_module(obj)
                available = [n for n in dir(mod) if not n.startswith('_')]
                matches = difflib.get_close_matches(attr, available, n=3, cutoff=0.6)
                for m2 in matches:
                    suggestions.append(f"Você quis dizer '{obj}.{m2}'?")
            except Exception:
                pass

        return Diagnosis(
            category='attribute',
            summary=f"AttributeError: {msg}",
            snippet=snippet,
            suggestions=suggestions,
        )

    @staticmethod
    def _diag_file(exc: FileNotFoundError, project_root: Path) -> Diagnosis:
        """FileNotFoundError: [Errno 2] ... 'path'."""
        msg = str(exc)
        suggestions = []
        # Extrai o path do erro
        filename = exc.filename if hasattr(exc, 'filename') else ''
        if not filename:
            import re
            m = re.search(r"'([^']+)'", msg)
            if m:
                filename = m.group(1)

        if filename:
            # Sugere paths similares no projeto
            leaf = Path(filename).name
            for p in project_root.rglob(leaf):
                suggestions.append(f"Arquivo similar encontrado: {p.relative_to(project_root)}")

        return Diagnosis(
            category='file',
            summary=f"FileNotFoundError: '{filename}' não existe",
            suggestions=suggestions[:5],
        )

    @staticmethod
    def _diag_key(exc: KeyError) -> Diagnosis:
        """KeyError: 'X'."""
        key = str(exc).strip("'\"")
        frame = GaneshaDiagnose._find_user_frame(exc)
        snippet = GaneshaDiagnose._render_snippet_from_frame(frame) if frame else ''

        return Diagnosis(
            category='key',
            summary=f"KeyError: chave '{key}' ausente",
            snippet=snippet,
            suggestions=[f"Verifique se '{key}' está no dicionário antes de acessar."],
        )

    @staticmethod
    def _diag_generic(exc: BaseException) -> Diagnosis:
        """Fallback: snippet do frame + resumo."""
        frame = GaneshaDiagnose._find_user_frame(exc)
        snippet = GaneshaDiagnose._render_snippet_from_frame(frame) if frame else ''
        summary = f"{type(exc).__name__}: {exc}"
        if frame:
            summary += f" ({Path(frame.filename).name}:{frame.lineno})"
        return Diagnosis(category='generic', summary=summary, snippet=snippet)


# ═══════════════════════════════════════════════════════════
#  RELATÓRIO (UI)
# ═══════════════════════════════════════════════════════════
def render_diagnosis(diag: Diagnosis, exc: BaseException) -> str:
    """Renderiza o Diagnosis como texto colorido para o terminal."""
    lines = []
    lines.append(f"\n{Fore.RED}{Style.BRIGHT}🐘 [GANESHA DIAGNOSE]{Style.RESET_ALL}")
    lines.append(f"   {Fore.YELLOW}Categoria:{Style.RESET_ALL} {diag.category}")
    lines.append(f"   {Fore.YELLOW}Resumo:{Style.RESET_ALL} {diag.summary}")

    if diag.snippet:
        lines.append(f"\n   {Fore.CYAN}📍 Contexto:{Style.RESET_ALL}")
        for line in diag.snippet.splitlines():
            lines.append(f"   {line}")

    if diag.suggestions:
        lines.append(f"\n   {Fore.GREEN}💡 Sugestões:{Style.RESET_ALL}")
        for s in diag.suggestions:
            lines.append(f"      • {s}")

    if diag.related_files:
        lines.append(f"\n   {Fore.MAGENTA}📁 Arquivos relacionados:{Style.RESET_ALL}")
        for f in diag.related_files:
            lines.append(f"      • {f}")

    if diag.patch:
        lines.append(f"\n   {Fore.CYAN}🔧 Patch sugerido:{Style.RESET_ALL}")
        for line in diag.patch.splitlines():
            lines.append(f"   {line}")

    lines.append('')
    return '\n'.join(lines)


def diagnose_and_show(exc: BaseException, project_root: Optional[Path] = None) -> Diagnosis:
    """Diagnostica + renderiza. Retorna o Diagnosis para uso programático."""
    diag = GaneshaDiagnose.diagnose(exc, project_root)
    try:
        sys.stderr.write(render_diagnosis(diag, exc))
        sys.stderr.flush()
    except Exception:
        pass
    return diag


# ═══════════════════════════════════════════════════════════
#  SELF-TEST
# ═══════════════════════════════════════════════════════════
if __name__ == '__main__':
    import tempfile
    print("🧪 [SELF-TEST] ganesha_diagnose.py\n")

    # ─── Teste 1: ImportError (typo de módulo) ───
    print("─── Teste 1: ImportError com typo ───")
    try:
        import doxoade.research.machine_leaning  # noqa
    except ImportError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'import', f"Categoria errada: {diag.category}"
        assert 'machine_leaning' in diag.summary
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        if diag.suggestions:
            print(f"   ✓ {len(diag.suggestions)} sugestão(ões)")
        print()

    # ─── Teste 2: NameError ───
    print("─── Teste 2: NameError ───")
    try:
        eval("foo_inexistente + 1")  # noqa
    except NameError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'name'
        assert 'foo_inexistente' in diag.summary
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()

    # ─── Teste 3: KeyError ───
    print("─── Teste 3: KeyError ───")
    try:
        d = {'a': 1, 'b': 2}
        _ = d['c']  # noqa
    except KeyError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'key'
        assert 'c' in diag.summary
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()

    # ─── Teste 4: AttributeError ───
    print("─── Teste 4: AttributeError ───")
    try:
        class Obj:
            pass
        _ = Obj().atributo_inexistente  # noqa
    except AttributeError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'attribute'
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()

    # ─── Teste 5: FileNotFoundError ───
    print("─── Teste 5: FileNotFoundError ───")
    try:
        open('/nao/existe/arquivo.txt', 'r').close()
    except FileNotFoundError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'file'
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()

    # ─── Teste 6: SyntaxError via arquivo temporário ───
    print("─── Teste 6: SyntaxError ───")
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'bad.py'
        f.write_text("x = {\n  'a': 1\n  'b': 2\n}\n", encoding='utf-8')
        try:
            import ast
            ast.parse(f.read_text())
        except SyntaxError as e:
            # Como o arquivo é temporário, precisamos simular o filename
            e.filename = str(f)
            diag = GaneshaDiagnose.diagnose(e)
            assert diag.category == 'syntax'
            print(f"   ✓ Categoria: {diag.category}")
            print(f"   ✓ Resumo: {diag.summary}")
            if diag.patch:
                print(f"   ✓ Patch gerado ({len(diag.patch.splitlines())} linhas)")
            print()

    # ─── Teste 7: render_diagnosis não quebra ───
    print("─── Teste 7: render_diagnosis ───")
    try:
        eval("foo_bar + 1")  # noqa
    except NameError as e:
        diag = GaneshaDiagnose.diagnose(e)
        out = render_diagnosis(diag, e)
        assert 'GANESHA DIAGNOSE' in out
        assert 'NameError' in out
        print(f"   ✓ Renderização OK ({len(out.splitlines())} linhas)")
        print()

    print("✅ Self-test concluído.")
