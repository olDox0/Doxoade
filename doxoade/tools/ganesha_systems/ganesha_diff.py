# doxoade/tools/ganesha_systems/ganesha_diff.py
"""Ganesha Diff - Propõe patches para SyntaxError no cli.py."""
from __future__ import annotations
from pathlib import Path
from typing import Optional
from doxoade.tools.doxcolors import Fore, Style


class SyntaxPatchSuggester:
    """Sugere correções automáticas para SyntaxError comuns."""

    @staticmethod
    def suggest(file_path: Path, exc: SyntaxError, debug: bool = False) -> Optional[str]:
        from .ganesha_render import CodeRenderer

        lines = file_path.read_text(encoding='utf-8', errors='ignore').splitlines()
        line_no = exc.lineno or 1
        if debug:
            print(f"   [DEBUG] SyntaxError em linha {line_no}, offset {exc.offset}, msg='{exc.msg}'")
            print(f"   [DEBUG] Total de linhas: {len(lines)}")

        def _patch_at(idx: int, suffix: str) -> Optional[str]:
            if idx < 0 or idx >= len(lines):
                return None
            original = lines[idx]
            if not original.strip():
                return None
            fixed_lines = lines.copy()
            fixed_lines[idx] = original.rstrip() + suffix
            lo = max(0, idx - 1)
            hi = min(len(lines), idx + 2)
            return CodeRenderer.render_diff(
                '\n'.join(lines[lo:hi]),
                '\n'.join(fixed_lines[lo:hi]),
                str(file_path.name)
            )

        # ══════════════════════════════════════════════════════
        #  CASO 1 (PRIORIDADE MÁXIMA): dois-pontos faltando em bloco
        #  Detectado PRIMEIRO, porque a linha "culpada" está nela mesma
        # ══════════════════════════════════════════════════════
        for idx in (line_no - 1, line_no):
            if idx < 0 or idx >= len(lines):
                continue
            curr = lines[idx]
            stripped = curr.strip()
            if not stripped or stripped.startswith('#'):
                continue
            for kw in ('if ', 'for ', 'while ', 'def ', 'class ',
                    'elif ', 'else', 'try', 'except', 'finally', 'with '):
                if stripped.startswith(kw) and not stripped.rstrip().endswith(':'):
                    if debug:
                        print(f"   [DEBUG] Tentando ':' na linha {idx + 1}: {stripped!r}")
                    return _patch_at(idx, ':')

        # ══════════════════════════════════════════════════════
        #  CASO 2: falta vírgula em item de coleção
        #  Só tenta se a linha anterior NÃO é bloco nem atribuição
        # ══════════════════════════════════════════════════════
        for idx in (line_no - 2, line_no - 1):
            if idx < 0 or idx >= len(lines):
                continue
            prev = lines[idx]
            stripped = prev.strip()
            if not stripped or stripped.startswith('#'):
                continue
            # Fim de estrutura inteira — não é item de coleção
            if stripped.endswith(('{', '[', '(')) or stripped in ('{', '[', '('):
                continue
            # Já termina em separador/dois-pontos — não falta vírgula
            if stripped.endswith((':', ',', '\\')):
                continue
            # É linha de bloco — Caso 1 já tentou (ou não aplicável)
            if stripped.startswith(('if ', 'for ', 'while ', 'def ', 'class ',
                                    'elif ', 'else', 'try', 'except', 'finally',
                                    'with ', 'return ', 'raise ', 'yield ')):
                continue
            # Atribuição simples (x = ...) — adicionar vírgula é errado
            if '=' in stripped and ':' not in stripped and '==' not in stripped:
                continue
            if debug:
                print(f"   [DEBUG] Tentando vírgula na linha {idx + 1}: {stripped!r}")
            result = _patch_at(idx, ',')
            if result:
                return result

        # ══════════════════════════════════════════════════════
        #  CASO 3: fechamento de parêntese/colchete/chave desbalanceado
        # ══════════════════════════════════════════════════════
        if 1 <= line_no <= len(lines):
            curr = lines[line_no - 1]
            for open_c, close_c in [('(', ')'), ('[', ']'), ('{', '}')]:
                if curr.count(open_c) > curr.count(close_c):
                    if debug:
                        print(f"   [DEBUG] Tentando '{close_c}' na linha {line_no}")
                    return _patch_at(line_no - 1, close_c)

        return None


# ═══════════════════════════════════════════════════════════
#  SELF-TEST
# ═══════════════════════════════════════════════════════════
if __name__ == '__main__':
    import ast
    import tempfile
    print("🧪 [SELF-TEST] ganesha_diff.py\n")

    with tempfile.TemporaryDirectory() as td:
        # Teste 1: falta de vírgula no dict (caso real)
        print("─── Teste 1: vírgula faltando em dict ───")
        f = Path(td) / 'cli.py'
        f.write_text(
            "DICT = {\n"
            "    'a': 'x:y',\n"
            "    'b': 'x:y'\n"
            "    'c': 'x:y',\n"
            "}\n",
            encoding='utf-8'
        )
        try:
            ast.parse(f.read_text())
            print("   ❌ ERRO: ast.parse NÃO levantou exceção (teste inválido)")
        except SyntaxError as e:
            patch = SyntaxPatchSuggester.suggest(f, e, debug=True)
            assert patch is not None, "❌ Patch não gerado!"
            assert '+    \'b\': \'x:y\',' in patch, "❌ Patch incorreto!"
            print("   ✅ Patch gerado corretamente\n")

        # Teste 2: dois-pontos faltando em if
        print("─── Teste 2: dois-pontos faltando ───")
        f2 = Path(td) / 'bad2.py'
        f2.write_text("x = 1\nif x == 1\n    pass\n", encoding='utf-8')
        try:
            ast.parse(f2.read_text())
        except SyntaxError as e:
            patch = SyntaxPatchSuggester.suggest(f2, e, debug=True)
            assert patch is not None, "❌ Patch não gerado!"
            assert '+if x == 1:' in patch, f"❌ Patch incorreto! Recebido:\n{patch}"
            print("   ✅ Patch gerado corretamente\n")

        # Teste 3: parêntese desbalanceado
        print("─── Teste 3: parêntese desbalanceado ───")
        f3 = Path(td) / 'bad3.py'
        f3.write_text("x = (1 + 2\ny = 3\n", encoding='utf-8')
        try:
            ast.parse(f3.read_text())
        except SyntaxError as e:
            patch = SyntaxPatchSuggester.suggest(f3, e, debug=True)
            # Pode ou não gerar patch; só garantimos que não estoura
            print(f"   → patch: {'gerado' if patch else 'None'}\n")

        # Teste 4: erro sem patch aplicável
        print("─── Teste 4: erro sem patch ───")
        f4 = Path(td) / 'bad4.py'
        f4.write_text("x = @@@\n", encoding='utf-8')
        try:
            ast.parse(f4.read_text())
        except SyntaxError as e:
            patch = SyntaxPatchSuggester.suggest(f4, e, debug=True)
            print(f"   → patch: {patch} (esperado: None)\n")
            assert patch is None, "❌ Deveria retornar None!"

    print("✅ Self-test concluído.")
