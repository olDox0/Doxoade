# doxoade/tools/ganesha_systems/ganesha_render.py
"""Ganesha Render - Snippets e diffs com highlight ANSI."""
from __future__ import annotations
import difflib
from pathlib import Path
from typing import Optional, List, Tuple
from doxoade.tools.doxcolors import Fore, Style


class CodeRenderer:

    @staticmethod
    def render_snippet(file_path: Path, line_no: int, context: int = 3,
                       highlight_token: Optional[str] = None) -> str:
        """Renderiza snippet com números de linha e highlight opcional."""
        if not file_path.exists():
            return f"{Fore.RED}[ARQUIVO NÃO ENCONTRADO] {file_path}{Style.RESET_ALL}"

        lines = file_path.read_text(encoding='utf-8', errors='ignore').splitlines()
        if not lines:
            return f"{Fore.YELLOW}[ARQUIVO VAZIO]{Style.RESET_ALL}"

        line_no = max(1, min(line_no, len(lines)))
        start = max(0, line_no - 1 - context)
        end = min(len(lines), line_no + context)
        width = len(str(end))

        out = []
        for i in range(start, end):
            num = i + 1
            marker = '→' if num == line_no else ' '
            line = lines[i]
            underline = None

            if highlight_token and num == line_no:
                idx = line.find(highlight_token)
                if idx >= 0:
                    pre = line[:idx]
                    mid = line[idx:idx + len(highlight_token)]
                    post = line[idx + len(highlight_token):]
                    line = f"{pre}{Fore.RED}{Style.BRIGHT}{mid}{Style.RESET_ALL}{post}"
                    underline = ' ' * (width + 3 + idx) + '^' * len(highlight_token)

            color = Fore.YELLOW if num == line_no else Style.DIM
            out.append(f"  {color}{num:>{width}}{Style.RESET_ALL} {marker} {line}")
            if underline:
                out.append(f"  {' ' * width}   {Fore.RED}{underline}{Style.RESET_ALL}")

        return '\n'.join(out)

    @staticmethod
    def render_diff(old: str, new: str, filename: str = 'cli.py') -> str:
        """Renderiza diff unificado colorido."""
        diff = difflib.unified_diff(
            old.splitlines(), new.splitlines(),
            fromfile=f'{filename} (original)',
            tofile=f'{filename} (sugerido)',
            lineterm=''
        )
        out = []
        for line in diff:
            if line.startswith('+++') or line.startswith('---'):
                out.append(f"{Style.BRIGHT}{line}{Style.RESET_ALL}")
            elif line.startswith('+'):
                out.append(f"{Fore.GREEN}{line}{Style.RESET_ALL}")
            elif line.startswith('-'):
                out.append(f"{Fore.RED}{line}{Style.RESET_ALL}")
            elif line.startswith('@@'):
                out.append(f"{Fore.CYAN}{line}{Style.RESET_ALL}")
            else:
                out.append(line)
        return '\n'.join(out)


# ═══════════════════════════════════════════════════════════
#  SELF-TEST
# ═══════════════════════════════════════════════════════════
if __name__ == '__main__':
    import tempfile
    print("🧪 [SELF-TEST] ganesha_render.py\n")

    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'sample.py'
        f.write_text(
            "line1\n"
            "line2\n"
            "    'mody': 'doxoade.commands.moddify:moddify',\n"
            "    'mlearn': 'doxoade.research.machine_learning...'\n"
            "line5\n",
            encoding='utf-8'
        )

        # Teste 1: snippet simples
        print("─── Teste 1: snippet com highlight 'machine_learning' ───")
        print(CodeRenderer.render_snippet(f, 4, context=1, highlight_token='machine_learning'))
        print()

        # Teste 2: diff
        print("─── Teste 2: diff (falta de vírgula) ───")
        old = "a = 1\nb = 2\nc = 3\n"
        new = "a = 1\nb = 2,\nc = 3\n"
        print(CodeRenderer.render_diff(old, new, 'sample.py'))
        print()

        # Teste 3: arquivo inexistente (não deve estourar)
        print("─── Teste 3: arquivo inexistente ───")
        print(CodeRenderer.render_snippet(Path('/nao/existe.py'), 1))
        print()

    print("✅ Self-test concluído.")
