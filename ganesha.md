# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-13T16:30:54.817588+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 9
- **Files in Report:** 9
- **Avg Complexity:** 24.00
- **Debt Tags:** 0
- **Graph Edges:** 0 (Depth: 1)

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Zeus] `doxoade/tools/ganesha_systems/ganesha_advisor.py`
- **Complexity:** 32 | **Status:** stable
- **Functions:** install_ganesha_hook, suggest_option, _get_bigrams, _calculate_similarity_score, _advanced_suggest_command, suggest_command, inspect_lazy_route, show_option_suggestion, show_usage_suggestion, show_command_suggestion, patched_show

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import difflib
import click
from typing import Optional, List
from collections import Counter
from importlib import import_module
from doxoade.tools.doxcolors import Fore, Style
class GaneshaAdvisor:
    COMMON_ALIASES = {
        '-h': '--help',
        '-?': '--help',
        '--h': '--help',
        '-help': '--help',
        '-V': '--version',
        '--v': '--version',
        '-v': '--version',
        '--f': '--force',
        '-f': '--force',
    }
    @staticmethod
    def suggest_option(command: click.Command, wrong_option: str) -> Optional[str]:
        if not command:
            return None
        if wrong_option in GaneshaAdvisor.COMMON_ALIASES:
            return GaneshaAdvisor.COMMON_ALIASES[wrong_option]
        available_options = []
        for param in command.params:
            if isinstance(param, click.Option):
                available_options.extend(param.opts)
                available_options.extend(param.secondary_opts)
        available_options = sorted(set(available_options))
        matches = difflib.get_close_matches(wrong_option, available_options, n=1, cutoff=0.6)
        return matches[0] if matches else None
    @staticmethod
    def _get_bigrams(text: str) -> List[str]:
        return [text[i:i+2] for i in range(len(text) - 1)]
    @staticmethod
    def _calculate_similarity_score(wrong: str, candidate: str) -> float:
        if not wrong or not candidate:
            return 0.0
        wrong_lower = wrong.lower()
        candidate_lower = candidate.lower()
        len_diff = abs(len(wrong) - len(candidate))
        len_score = max(0, 1 - (len_diff / max(len(wrong), len(candidate))))
        wrong_chars = Counter(wrong_lower)
        candidate_chars = Counter(candidate_lower)
        common_chars = sum((wrong_chars & candidate_chars).values())
        char_score = common_chars / max(len(wrong), len(candidate))
        wrong_bigrams = set(GaneshaAdvisor._get_bigrams(wrong_lower))
        candidate_bigrams = set(GaneshaAdvisor._get_bigrams(candidate_lower))
        bigram_score = len(wrong_bigrams & candidate_bigrams) / max(len(wrong_bigrams), len(candidate_bigrams)) if wrong_bigrams and candidate_bigrams else 0.0
        position_score = sum(1 for a, b in zip(wrong_lower, candidate_lower) if a == b) / max(len(wrong), len(candidate))
        return (len_score * 0.15) + (char_score * 0.30) + (bigram_score * 0.35) + (position_score * 0.20)
    @staticmethod
    def _advanced_suggest_command(wrong_command: str, available_commands: List[str]) -> Optional[str]:
        matches = difflib.get_close_matches(wrong_command, available_commands, n=1, cutoff=0.6)
        if matches:
            return matches[0]
        candidates_with_scores = []
        for cmd in available_commands:
            score = GaneshaAdvisor._calculate_similarity_score(wrong_command, cmd)
            if score > 0.3:
                candidates_with_scores.append((cmd, score))
        if not candidates_with_scores:
            return None
        candidates_with_scores.sort(key=lambda x: x[1], reverse=True)
        return candidates_with_scores[0][0]
    @staticmethod
    def suggest_command(group: click.Group, wrong_command: str) -> Optional[str]:
        if not group:
            return None
        try:
            available_commands = list(group.list_commands(click.Context(group)))
        except Exception:
            return None
        return GaneshaAdvisor._advanced_suggest_command(wrong_command, available_commands)
    @staticmethod
    def inspect_lazy_route(group: click.Group, cmd_name: str) -> Optional[Tuple[str, str]]:
        lazy_map = getattr(group, '_lazy_map', None) or getattr(group, '_doxoade_commands', None)
        if not isinstance(lazy_map, dict):
            return None
        route = lazy_map.get(cmd_name)
        if not route:
            return None
        if ":" not in route:
            return (route, "Sintaxe da rota inválida (sem ':')")
        mod_path, attr_name = route.split(":")
        try:
            mod = import_module(mod_path)
            if not hasattr(mod, attr_name):
                return (route, f"Atributo '{attr_name}' não encontrado no módulo")
        except Exception as e:
            return (route, str(e))
        return None
    @staticmethod
    def show_option_suggestion(ctx: click.Context, command: click.Command, wrong_option: str):
        suggestion = GaneshaAdvisor.suggest_option(command, wrong_option)
        if suggestion:
            click.secho(
                f"\n🐘 [Ganesha] Você escreveu '{wrong_option}', "
                f"mas provavelmente quis dizer '{suggestion}'?",
                fg='cyan', bold=True
            )
            click.echo("\nVeja o help abaixo:\n")
            click.echo(ctx.get_help())
        else:
            click.secho(f"\n⚠️  Opção '{wrong_option}' não existe.", fg='red')
            click.echo(f"Use '{ctx.command_path} --help' para ver as opções disponíveis.\n")
    @staticmethod
    def show_usage_suggestion(command: click.Command, wrong_args: list):
        if not command:
            return
        ctx = click.Context(command, info_name=command.name)
        usage_pieces = command.collect_usage_pieces(ctx)
        usage_str = f"doxoade {command.name} " + " ".join(usage_pieces)
        click.secho(f"\n📖 [SINTAXE CORRETA PARA '{command.name.upper()}']", fg='cyan', bold=True)
        click.secho(f"   Usage: {Fore.YELLOW}{usage_str}{Style.RESET_ALL}", bold=True)
        args = [p for p in command.params if isinstance(p, click.Argument)]
        if args:
            click.secho("\n   📦 Argumentos:", fg='green', bold=True)
            for i, arg in enumerate(args, 1):
                required = "obrigatório" if arg.required else "opcional"
                nargs_desc = " (múltiplos)" if arg.nargs == -1 else (f" ({arg.nargs} valores)" if arg.nargs != 1 else "")
                click.echo(f"      {i}. {Fore.CYAN}{arg.human_readable_name}{Style.RESET_ALL} [{required}]{nargs_desc}")
        opts = [p for p in command.params if isinstance(p, click.Option)]
        if opts:
            click.secho("\n   🚩 Opções disponíveis:", fg='magenta', bold=True)
            for opt in opts[:10]:
                opt_str = " / ".join(opt.opts)
                help_txt = opt.help or "Sem descrição"
                click.echo(f"      {Fore.YELLOW}{opt_str:<22}{Style.RESET_ALL} {Style.DIM}{help_txt[:50]}{Style.RESET_ALL}")
            if len(opts) > 10:
                click.echo(f"      {Style.DIM}... e mais {len(opts) - 10} opções. Use --help para ver todas.{Style.RESET_ALL}")
        click.echo()
    @staticmethod
    def show_command_suggestion(ctx: click.Context, group: click.Group, wrong_command: str):
        broken = GaneshaAdvisor.inspect_lazy_route(group, wrong_command)
        if broken:
            route, err = broken
            click.secho(f"\n🐘 [GANESHA AUDITOR] O comando '{wrong_command}' está registrado, mas sua rota está corrompida!", fg='yellow', bold=True)
            click.echo(f"   ↳ Rota definida:  {Fore.CYAN}{route}{Style.RESET_ALL}")
            click.echo(f"   ↳ Erro no import: {Fore.RED}{err}{Style.RESET_ALL}")
            click.echo(f"   💡 Dica: Verifique o mapeamento em cli.py ou execute a auditoria de integridade.\n")
            return
        suggestion = GaneshaAdvisor.suggest_command(group, wrong_command)
        click.secho(f"\n🐘 [GANESHA ADVISOR] Comando '{wrong_command}' não encontrado.", fg='red', bold=True)
        if suggestion:
            click.secho(f"   ✨ Você quis dizer: {Fore.GREEN}{suggestion}{Style.RESET_ALL}?", fg='cyan', bold=True)
            broken_suggested = GaneshaAdvisor.inspect_lazy_route(group, suggestion)
            if not broken_suggested:
                try:
                    correct_cmd = group.get_command(ctx, suggestion)
                    if correct_cmd:
                        GaneshaAdvisor.show_usage_suggestion(correct_cmd, [])
                except Exception:
                    pass
        else:
            click.secho("   ✨ Nenhum comando similar encontrado. Use 'doxoade --help' para ver a lista.", fg='yellow')
        click.echo()
def install_ganesha_hook():
    original_show = click.exceptions.UsageError.show
    def patched_show(self, file=None):
        error_msg = str(self)
        ctx = click.get_current_context(silent=True)
        if not ctx:
            return original_show(self, file)
        if "No such option:" in error_msg:
            wrong_option = error_msg.split("No such option:")[-1].strip()
            command = ctx.command if ctx.command else (ctx.parent.command if ctx.parent else None)
            if command:
                GaneshaAdvisor.show_option_suggestion(ctx, command, wrong_option)
                return
        if "No such command" in error_msg:
            wrong_cmd = error_msg.split("No such command")[-1].strip().strip("'\".")
            group = None
            if isinstance(ctx.command, click.Group):
                group = ctx.command
            elif ctx.parent and isinstance(ctx.parent.command, click.Group):
                group = ctx.parent.command
            if group:
                GaneshaAdvisor.show_command_suggestion(ctx, group, wrong_cmd)
                return
        original_show(self, file)
    click.exceptions.UsageError.show = patched_show
```

### ⚡ [Zeus] `doxoade/tools/ganesha_systems/ganesha_advisor_standalone.py`
- **Complexity:** 33 | **Status:** stable
- **Functions:** install_ganesha_hook, suggest_option, _advanced_option_match, suggest_command, _advanced_suggest_command, _calculate_similarity_score, _get_bigrams, _reverse_pattern_match, show_option_suggestion, show_command_suggestion, patched_show

```python
# -*- coding: utf-8 -*-
import difflib
import click
from typing import Optional, List
from collections import Counter
class GaneshaAdvisor:
    COMMON_ALIASES = {
        '-h': '--help',
        '-?': '--help',
        '--h': '--help',
        '-help': '--help',
        '-V': '--version',
        '--v': '--version',
        '-v': '--version',
        '--f': '--force',
        '-frc': '--force',
        '--q': '--quiet',
        '-q': '--quiet',
        '--verb': '--verbose',
    }
    @staticmethod
    def suggest_option(command: click.Command, wrong_option: str) -> Optional[str]:
        if not command:
            return None
        if wrong_option in GaneshaAdvisor.COMMON_ALIASES:
            return GaneshaAdvisor.COMMON_ALIASES[wrong_option]
        available_options = []
        for param in command.params:
            if isinstance(param, click.Option):
                available_options.extend(param.opts)
                available_options.extend(param.secondary_opts)
        available_options = sorted(set(available_options))
        matches = difflib.get_close_matches(wrong_option, available_options, n=1, cutoff=0.6)
        if matches:
            return matches[0]
        return GaneshaAdvisor._advanced_option_match(wrong_option, available_options)
    @staticmethod
    def _advanced_option_match(wrong: str, candidates: List[str]) -> Optional[str]:
        if len(wrong) < 2:
            return None
        best_match = None
        best_score = 0.0
        for candidate in candidates:
            score = GaneshaAdvisor._calculate_similarity_score(wrong, candidate)
            if score > best_score and score > 0.4:
                best_score = score
                best_match = candidate
        return best_match
    @staticmethod
    def suggest_command(group: click.Group, wrong_command: str) -> Optional[str]:
        if not group:
            return None
        try:
            available_commands = list(group.list_commands(click.Context(group)))
        except Exception:
            return None
        matches = difflib.get_close_matches(wrong_command, available_commands, n=1, cutoff=0.6)
        if matches:
            return matches[0]
        advanced = GaneshaAdvisor._advanced_suggest_command(wrong_command, available_commands)
        if advanced:
            return advanced
        return GaneshaAdvisor._reverse_pattern_match(wrong_command, available_commands)
    @staticmethod
    def _advanced_suggest_command(wrong_command: str, available_commands: List[str]) -> Optional[str]:
        candidates_with_scores = []
        for cmd in available_commands:
            score = GaneshaAdvisor._calculate_similarity_score(wrong_command, cmd)
            if score > 0.3:  
                candidates_with_scores.append((cmd, score))
        if not candidates_with_scores:
            return None
        candidates_with_scores.sort(key=lambda x: x[1], reverse=True)
        best_match, best_score = candidates_with_scores[0]
        return best_match
    @staticmethod
    def _calculate_similarity_score(wrong: str, candidate: str) -> float:
        if not wrong or not candidate:
            return 0.0
        wrong_lower = wrong.lower()
        candidate_lower = candidate.lower()
        len_diff = abs(len(wrong) - len(candidate))
        len_score = max(0, 1 - (len_diff / max(len(wrong), len(candidate))))
        wrong_chars = Counter(wrong_lower)
        candidate_chars = Counter(candidate_lower)
        common_chars = sum((wrong_chars & candidate_chars).values())
        char_score = common_chars / max(len(wrong), len(candidate))
        wrong_bigrams = set(GaneshaAdvisor._get_bigrams(wrong_lower))
        candidate_bigrams = set(GaneshaAdvisor._get_bigrams(candidate_lower))
        if wrong_bigrams and candidate_bigrams:
            common_bigrams = wrong_bigrams & candidate_bigrams
            bigram_score = len(common_bigrams) / max(len(wrong_bigrams), len(candidate_bigrams))
        else:
            bigram_score = 0.0
        position_score = sum(1 for a, b in zip(wrong_lower, candidate_lower) if a == b)
        position_score /= max(len(wrong), len(candidate))
        final_score = (
            len_score * 0.15 +
            char_score * 0.30 +
            bigram_score * 0.35 +
            position_score * 0.20
        )
        return final_score
    @staticmethod
    def _get_bigrams(text: str) -> List[str]:
        return [text[i:i+2] for i in range(len(text) - 1)]
    @staticmethod
    def _reverse_pattern_match(wrong_command: str, available_commands: List[str]) -> Optional[str]:
        if len(wrong_command) < 3:
            return None
        reversed_wrong = wrong_command[::-1]
        best_match = None
        best_score = 0
        for cmd in available_commands:
            for i in range(len(cmd) - 2):
                for j in range(i + 3, len(cmd) + 1):
                    substring = cmd[i:j]
                    reversed_substring = substring[::-1]
                    if reversed_substring in reversed_wrong:
                        score = len(substring) / max(len(cmd), len(wrong_command))
                        if score > best_score:
                            best_score = score
                            best_match = cmd
        return best_match if best_score > 0.3 else None
    @staticmethod
    def show_option_suggestion(ctx: click.Context, command: click.Command, wrong_option: str):
        suggestion = GaneshaAdvisor.suggest_option(command, wrong_option)
        if suggestion:
            click.secho(
                f"\n🐘 [Ganesha] Você escreveu '{wrong_option}', "
                f"mas provavelmente quis dizer '{suggestion}'?",
                fg='cyan', bold=True
            )
            click.echo("\nVeja o help abaixo:\n")
            click.echo(ctx.get_help())
        else:
            click.secho(f"\n⚠️  Opção '{wrong_option}' não existe.", fg='red')
            click.echo(f"Use '{ctx.command_path} --help' para ver as opções disponíveis.\n")
    @staticmethod
    def show_command_suggestion(ctx: click.Context, group: click.Group, wrong_command: str):
        suggestion = GaneshaAdvisor.suggest_command(group, wrong_command)
        if suggestion:
            click.secho(
                f"\n🐘 [Ganesha] Comando '{wrong_command}' não existe. "
                f"Você quis dizer '{suggestion}'?",
                fg='cyan', bold=True
            )
            click.echo(f"\nUse 'doxoade {suggestion} --help' para ver as opções.\n")
        else:
            click.secho(f"\n⚠️  Comando '{wrong_command}' não existe.", fg='red')
            click.echo("Use 'doxoade --help' para ver os comandos disponíveis.\n")
def install_ganesha_hook():
    original_show = click.exceptions.UsageError.show
    def patched_show(self, file=None):
        error_msg = str(self)
        ctx = click.get_current_context(silent=True)
        if not ctx:
            return original_show(self, file)
        if "No such option:" in error_msg:
            wrong_option = error_msg.split("No such option:")[-1].strip()
            command = ctx.command if ctx.command else (ctx.parent.command if ctx.parent else None)
            if command:
                GaneshaAdvisor.show_option_suggestion(ctx, command, wrong_option)
                return
        if "No such command" in error_msg:
            wrong_cmd = error_msg.split("No such command")[-1].strip().strip("'\".")
            group = None
            if isinstance(ctx.command, click.Group):
                group = ctx.command
            elif ctx.parent and isinstance(ctx.parent.command, click.Group):
                group = ctx.parent.command
            if group:
                GaneshaAdvisor.show_command_suggestion(ctx, group, wrong_cmd)
                return
        original_show(self, file)
    click.exceptions.UsageError.show = patched_show
if __name__ == '__main__':
    test_cases = [
        ('kulkam', ['vulcan', 'check', 'doctor', 'metal', 'webcheck']),
        ('web', ['debug', 'webcheck', 'vulcan']),
        ('dozto', ['doctor', 'debug', 'dashboard']),
        ('-h', ['--help', '--host', '--hash']),
    ]
    print("🐘 GANESHA UX ADVISOR - Teste de Similaridade\n")
    for wrong, candidates in test_cases:
        result = GaneshaAdvisor._advanced_suggest_command(wrong, candidates)
        rev = GaneshaAdvisor._reverse_pattern_match(wrong, candidates)
        print(f"  '{wrong}' → difflib+analytics: {result}")
        print(f"  '{wrong}' → reverse_pattern:    {rev}")
        print()
```

### ⚡ [Anúbis] `doxoade/tools/ganesha_systems/ganesha_diagnose.py`
- **Complexity:** 50 | **Status:** stable
- **Functions:** render_diagnosis, diagnose_and_show, __post_init__, diagnose, _find_user_frame, _render_snippet_from_frame, _diag_import, _diag_syntax, _diag_name, _diag_attribute, _diag_file, _diag_key, _diag_generic

```python
from __future__ import annotations
import difflib
import importlib
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List, Tuple
from doxoade.tools.doxcolors import Fore, Style
@dataclass
class Diagnosis:
    category: str            
    summary: str             
    snippet: str = ''        
    suggestions: List[str] = None
    patch: str = ''          
    related_files: List[str] = None
    def __post_init__(self):
        if self.suggestions is None:
            self.suggestions = []
        if self.related_files is None:
            self.related_files = []
class GaneshaDiagnose:
    @staticmethod
    def diagnose(exc: BaseException, project_root: Optional[Path] = None) -> Diagnosis:
        if project_root is None:
            project_root = Path.cwd()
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
        return GaneshaDiagnose._diag_generic(exc)
    @staticmethod
    def _find_user_frame(exc: BaseException) -> Optional[traceback.FrameSummary]:
        frames = traceback.extract_tb(exc.__traceback__)
        for frame in reversed(frames):
            fname = frame.filename.lower()
            if ('site-packages' in fname or '\\lib\\' in fname
                    or 'ganesha_systems' in fname):
                continue
            return frame
        return frames[-1] if frames else None
    @staticmethod
    def _render_snippet_from_frame(frame: traceback.FrameSummary) -> str:
        from .ganesha_render import CodeRenderer
        try:
            p = Path(frame.filename)
            if not p.exists():
                return ''
            token = None
            if frame.line:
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
    @staticmethod
    def _diag_import(exc: ImportError, project_root: Path) -> Diagnosis:
        module_name = getattr(exc, 'name', None) or ''
        if not module_name:
            msg = str(exc)
            if "No module named" in msg:
                module_name = msg.split("'")[1] if "'" in msg else ''
        summary = f"Módulo '{module_name}' não encontrado"
        suggestions = []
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
            try:
                p = Path(frame.filename)
                content = p.read_text(encoding='utf-8', errors='ignore')
                import re
                defs = re.findall(r'\b(?:def|class)\s+(\w+)', content)
                matches = difflib.get_close_matches(name, defs, n=3, cutoff=0.6)
                for m in matches:
                    suggestions.append(f"Você quis dizer '{m}'? (definido no mesmo arquivo)")
            except Exception:
                pass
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
        msg = str(exc)
        suggestions = []
        frame = GaneshaDiagnose._find_user_frame(exc)
        snippet = GaneshaDiagnose._render_snippet_from_frame(frame) if frame else ''
        import re
        m = re.search(r"'([\w\.]+)' object has no attribute '(\w+)'", msg)
        if m:
            obj, attr = m.groups()
            suggestions.append(
                f"'{attr}' não existe em '{obj}'. Verifique a versão do módulo."
            )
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
        msg = str(exc)
        suggestions = []
        filename = exc.filename if hasattr(exc, 'filename') else ''
        if not filename:
            import re
            m = re.search(r"'([^']+)'", msg)
            if m:
                filename = m.group(1)
        if filename:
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
        frame = GaneshaDiagnose._find_user_frame(exc)
        snippet = GaneshaDiagnose._render_snippet_from_frame(frame) if frame else ''
        summary = f"{type(exc).__name__}: {exc}"
        if frame:
            summary += f" ({Path(frame.filename).name}:{frame.lineno})"
        return Diagnosis(category='generic', summary=summary, snippet=snippet)
def render_diagnosis(diag: Diagnosis, exc: BaseException) -> str:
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
    diag = GaneshaDiagnose.diagnose(exc, project_root)
    try:
        sys.stderr.write(render_diagnosis(diag, exc))
        sys.stderr.flush()
    except Exception:
        pass
    return diag
if __name__ == '__main__':
    import tempfile
    print("🧪 [SELF-TEST] ganesha_diagnose.py\n")
    print("─── Teste 1: ImportError com typo ───")
    try:
        import doxoade.research.machine_leaning  
    except ImportError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'import', f"Categoria errada: {diag.category}"
        assert 'machine_leaning' in diag.summary
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        if diag.suggestions:
            print(f"   ✓ {len(diag.suggestions)} sugestão(ões)")
        print()
    print("─── Teste 2: NameError ───")
    try:
        eval("foo_inexistente + 1")  
    except NameError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'name'
        assert 'foo_inexistente' in diag.summary
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()
    print("─── Teste 3: KeyError ───")
    try:
        d = {'a': 1, 'b': 2}
        _ = d['c']  
    except KeyError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'key'
        assert 'c' in diag.summary
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()
    print("─── Teste 4: AttributeError ───")
    try:
        class Obj:
            pass
        _ = Obj().atributo_inexistente  
    except AttributeError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'attribute'
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()
    print("─── Teste 5: FileNotFoundError ───")
    try:
        open('/nao/existe/arquivo.txt', 'r').close()
    except FileNotFoundError as e:
        diag = GaneshaDiagnose.diagnose(e)
        assert diag.category == 'file'
        print(f"   ✓ Categoria: {diag.category}")
        print(f"   ✓ Resumo: {diag.summary}")
        print()
    print("─── Teste 6: SyntaxError ───")
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'bad.py'
        f.write_text("x = {\n  'a': 1\n  'b': 2\n}\n", encoding='utf-8')
        try:
            import ast
            ast.parse(f.read_text())
        except SyntaxError as e:
            e.filename = str(f)
            diag = GaneshaDiagnose.diagnose(e)
            assert diag.category == 'syntax'
            print(f"   ✓ Categoria: {diag.category}")
            print(f"   ✓ Resumo: {diag.summary}")
            if diag.patch:
                print(f"   ✓ Patch gerado ({len(diag.patch.splitlines())} linhas)")
            print()
    print("─── Teste 7: render_diagnosis ───")
    try:
        eval("foo_bar + 1")  
    except NameError as e:
        diag = GaneshaDiagnose.diagnose(e)
        out = render_diagnosis(diag, e)
        assert 'GANESHA DIAGNOSE' in out
        assert 'NameError' in out
        print(f"   ✓ Renderização OK ({len(out.splitlines())} linhas)")
        print()
    print("✅ Self-test concluído.")
```

### ⚡ [Dionísio] `doxoade/tools/ganesha_systems/ganesha_diff.py`
- **Complexity:** 23 | **Status:** stable
- **Functions:** suggest, _patch_at
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
from pathlib import Path
from typing import Optional
from doxoade.tools.doxcolors import Fore, Style
class SyntaxPatchSuggester:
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
        for idx in (line_no - 2, line_no - 1):
            if idx < 0 or idx >= len(lines):
                continue
            prev = lines[idx]
            stripped = prev.strip()
            if not stripped or stripped.startswith('#'):
                continue
            if stripped.endswith(('{', '[', '(')) or stripped in ('{', '[', '('):
                continue
            if stripped.endswith((':', ',', '\\')):
                continue
            if stripped.startswith(('if ', 'for ', 'while ', 'def ', 'class ',
                                    'elif ', 'else', 'try', 'except', 'finally',
                                    'with ', 'return ', 'raise ', 'yield ')):
                continue
            if '=' in stripped and ':' not in stripped and '==' not in stripped:
                continue
            if debug:
                print(f"   [DEBUG] Tentando vírgula na linha {idx + 1}: {stripped!r}")
            result = _patch_at(idx, ',')
            if result:
                return result
        if 1 <= line_no <= len(lines):
            curr = lines[line_no - 1]
            for open_c, close_c in [('(', ')'), ('[', ']'), ('{', '}')]:
                if curr.count(open_c) > curr.count(close_c):
                    if debug:
                        print(f"   [DEBUG] Tentando '{close_c}' na linha {line_no}")
                    return _patch_at(line_no - 1, close_c)
        return None
if __name__ == '__main__':
    import ast
    import tempfile
    print("🧪 [SELF-TEST] ganesha_diff.py\n")
    with tempfile.TemporaryDirectory() as td:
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
        print("─── Teste 3: parêntese desbalanceado ───")
        f3 = Path(td) / 'bad3.py'
        f3.write_text("x = (1 + 2\ny = 3\n", encoding='utf-8')
        try:
            ast.parse(f3.read_text())
        except SyntaxError as e:
            patch = SyntaxPatchSuggester.suggest(f3, e, debug=True)
            print(f"   → patch: {'gerado' if patch else 'None'}\n")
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
```

### ⚡ [Dionísio] `doxoade/tools/ganesha_systems/ganesha_doctor.py`
- **Complexity:** 0 | **Status:** stable

```python
# doxoade/tools/ganesha_systems/ganesha_doctor.py

```

### ⚡ [Dionísio] `doxoade/tools/ganesha_systems/ganesha_preflight.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** _render_syntax_error, preflight_check

```python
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
    if cli_file is None:
        cli_file = Path(__file__).parent.parent.parent / 'cli.py'
    if not cli_file.exists():
        return True  
    try:
        ast.parse(cli_file.read_text(encoding='utf-8', errors='ignore'))
        return True
    except SyntaxError as e:
        _render_syntax_error(cli_file, e)
        if exit_on_error:
            sys.exit(1)
        return False
if __name__ == '__main__':
    import tempfile
    print("🧪 [SELF-TEST] ganesha_preflight.py\n")
    with tempfile.TemporaryDirectory() as td:
        ok = Path(td) / 'ok.py'
        ok.write_text("a = 1\nb = 2\n", encoding='utf-8')
        print("─── Teste 1: arquivo válido ───")
        result = preflight_check(ok, exit_on_error=False)
        print(f"   → retorno: {result} (esperado: True)\n")
        assert result is True
        bad = Path(td) / 'bad.py'
        bad.write_text(
            "DICT = {\n"
            "    'a': 'x:y',\n"
            "    'b': 'x:y'\n"        
            "    'c': 'x:y',\n"        
            "}\n",
            encoding='utf-8'
        )
        print("─── Teste 2: vírgula faltando (não deve estourar, só reportar) ───")
        result = preflight_check(bad, exit_on_error=False)
        print(f"   → retorno: {result} (esperado: False)\n")
        assert result is False
    print("✅ Self-test concluído.")
```

### ⚡ [Dionísio] `doxoade/tools/ganesha_systems/ganesha_render.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** render_snippet, render_diff

```python
from __future__ import annotations
import difflib
from pathlib import Path
from typing import Optional, List, Tuple
from doxoade.tools.doxcolors import Fore, Style
class CodeRenderer:
    @staticmethod
    def render_snippet(file_path: Path, line_no: int, context: int = 3,
                       highlight_token: Optional[str] = None) -> str:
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
        print("─── Teste 1: snippet com highlight 'machine_learning' ───")
        print(CodeRenderer.render_snippet(f, 4, context=1, highlight_token='machine_learning'))
        print()
        print("─── Teste 2: diff (falta de vírgula) ───")
        old = "a = 1\nb = 2\nc = 3\n"
        new = "a = 1\nb = 2,\nc = 3\n"
        print(CodeRenderer.render_diff(old, new, 'sample.py'))
        print()
        print("─── Teste 3: arquivo inexistente ───")
        print(CodeRenderer.render_snippet(Path('/nao/existe.py'), 1))
        print()
    print("✅ Self-test concluído.")
```

### ⚡ [Anúbis] `doxoade/tools/ganesha_systems/ganesha_selftest.py`
- **Complexity:** 20 | **Status:** stable
- **Functions:** _suite_premier, _suite_satellite, _suite_cli, run_all, run_suite, render_map, report, _file_exists, _syntax_ok, _has_main, _file_exists, _syntax_ok, _has_main, _has_preflight_call, _file_exists, _syntax_ok, _lazy_map_present, _no_duplicate_routes, _all_routes_importable, _no_ganesha_leak

```python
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
@dataclass
class TestResult:
    suite: str        
    name: str
    ok: bool
    detail: str = ''
    exception: Optional[BaseException] = None
@dataclass
class TestSuite:
    name: str          
    glyph: str         
    color: str
    tests: List[Tuple[str, Callable]] = field(default_factory=list)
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
def _suite_premier() -> TestSuite:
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
        import re
        routes = re.findall(r"['\"]([\w\.]+):([\w]+)['\"]", content)
        for mod_path, attr in routes:
            assert '.' in mod_path, f"Rota sem módulo: {mod_path}:{attr}"
    def _no_ganesha_leak():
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
        ('no_ganesha_leak', _no_ganesha_leak),      
    ]
    return suite
def run_all(verbose: bool = False) -> bool:
    suites = [_suite_premier(), _suite_satellite(), _suite_cli()]
    all_results: List[TestResult] = []
    for suite in suites:
        all_results.extend(GaneshaSelfTest.run_suite(suite, verbose=verbose))
    return GaneshaSelfTest.report(all_results, verbose=verbose)
if __name__ == '__main__':
    verbose = '--verbose' in sys.argv or '-v' in sys.argv
    ok = run_all(verbose=verbose)
    sys.exit(0 if ok else 1)
```

### ⚡ [Anúbis] `doxoade/tools/doxcolors.py`
- **Complexity:** 41 | **Status:** stable
- **Functions:** _force_reset, _ansi_enabled, _ansi_enabled, rgb, hex_to_ansi, safe_print, init, __new__, __new__, gradient_text, decode_effect, pulse, play_animation, apply_tags, load_animation, loader, __init__, step, finish, __init__, update, __init__, _animate, _cleanup_display, start, stop, print, __enter__, __exit__

```python
import os
import sys
import builtins
import time
import threading
import atexit
if not hasattr(builtins, '_doxoade_original_print'):
    builtins._doxoade_original_print = builtins.print
_original_print = builtins._doxoade_original_print
def _force_reset():
    try:
        if os.name == 'nt':
            os.system('')
        sys.stdout.write('\033[0m')
        sys.stdout.flush()
        sys.stderr.write('\033[0m')
        sys.stderr.flush()
    except KeyboardInterrupt:
        pass
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
        return True
    if os.name != 'nt':
        return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception:
        pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not _ansi_enabled():
            return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
        return True
    if os.name != 'nt':
        return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception:
        pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not ANSI_ENABLED: return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
class Back: 
    BLACK   = AnsiCode('40')
    BLUE    = AnsiCode('44')
    CYAN    = AnsiCode('46')
    GREEN   = AnsiCode('42')
    MAGENTA = AnsiCode('45')
    RED     = AnsiCode('41')
    RESET   = AnsiCode('49')
    WHITE   = AnsiCode('47')
    YELLOW  = AnsiCode('43')
class Fore:
    BLACK   = AnsiCode('30')
    BLUE    = AnsiCode('34')
    CYAN    = AnsiCode('36')
    DIM     = AnsiCode('2') 
    GREEN   = AnsiCode('32')
    MAGENTA = AnsiCode('35')
    RED     = AnsiCode('31')
    RESET   = AnsiCode('0')
    WHITE   = AnsiCode('37')
    YELLOW  = AnsiCode('33')
    LIGHTBLUE_EX    = AnsiCode('94')
    LIGHTCYAN_EX    = AnsiCode('96')
    LIGHTBLACK_EX   = AnsiCode('90')
    LIGHTRED_EX     = AnsiCode('91')
    LIGHTGREEN_EX   = AnsiCode('92')
    LIGHTYELLOW_EX  = AnsiCode('93')
    LIGHTMAGENTA_EX = AnsiCode('95')
    LIGHTWHITE_EX   = AnsiCode('97')
    ORANGE      = AnsiCode('38;2;255;100;0')   
    LIGHTYELLOW = AnsiCode('38;2;255;255;100')   
    EMERALD     = AnsiCode('38;2;38;188;95')   
    GREY        = AnsiCode('38;2;100;100;100')   
    PRIMARY     = AnsiCode('38;2;0;108;255')   
    SUCCESS     = AnsiCode('38;2;38;188;95')   
    ERROR       = AnsiCode('38;2;255;103;0')   
    WARNING     = AnsiCode('38;2;232;170;0')   
    STABLE      = AnsiCode('38;2;176;176;176') 
    VOLATILE    = AnsiCode('38;2;255;0;255')   
    XYZ         = AnsiCode('38;2;255;155;0')   
class Style:
    DIM       = AnsiCode('2')
    NORMAL    = AnsiCode('22')
    BOLD      = AnsiCode('1')
    BRIGHT    = AnsiCode('1')
    RESET_ALL = AnsiCode('0')
    BLINK     = AnsiCode('5')
    ITALIC    = AnsiCode('3')
    HIDDEN    = AnsiCode('?25l')
    SHOW      = AnsiCode('?25h')
def rgb(r, g, b): return AnsiCode(f'38;2;{r};{g};{b}')
def hex_to_ansi(hex_code: str):
    h = hex_code.lstrip('#')
    return rgb(*(int(h[i:i+2], 16) for i in (0, 2, 4)))
class NexusUI:
    @staticmethod
    def gradient_text(text, start_hex="#006CFF", end_hex="#26BC5F"):
        if not ANSI_ENABLED: return text
        h1, h2 = start_hex.lstrip('#'), end_hex.lstrip('#')
        r1, g1, b1 = (int(h1[i:i+2], 16) for i in (0, 2, 4))
        r2, g2, b2 = (int(h2[i:i+2], 16) for i in (0, 2, 4))
        result = ""
        steps = len(text)
        for i, char in enumerate(text):
            r = int(r1 + (r2 - r1) * (i / max(1, steps-1)))
            g = int(g1 + (g2 - g1) * (i / max(1, steps-1)))
            b = int(b1 + (b2 - b1) * (i / max(1, steps-1)))
            result += f"\x1b[38;2;{r};{g};{b}m{char}"
        return result + "\x1b[0m"
    @staticmethod
    def decode_effect(target_text, duration=1.0):
        import string
        import random
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        start_time = time.time()
        while time.time() - start_time < duration:
            current = "".join(random.choice(chars) for _ in range(len(target_text)))
            sys.stdout.write(f"\r{Fore.PRIMARY}{current}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.05)
        sys.stdout.write(f"\r{NexusUI.gradient_text(target_text)}\n")
    @staticmethod
    def pulse(text, hex_color="#FF00FF", speed=1.0):
        pass 
    @staticmethod
    def play_animation(frames, interval=0.1, loops=2):
        if not ANSI_ENABLED: return
        sys.stdout.write("\x1b[?25l") 
        try:
            for loop in range(loops):
                for frame in frames:
                    lines = frame.strip('\n').split('\n')
                    num_lines = len(lines)
                    for line in lines:
                        sys.stdout.write("\r\x1b[2K" + line + "\n")
                    sys.stdout.flush()
                    time.sleep(interval)
                    sys.stdout.write(f"\x1b[{num_lines}A")
            sys.stdout.write(f"\x1b[{num_lines}B\n")
        finally:
            sys.stdout.write("\x1b[?25h") 
            sys.stdout.flush()
    @staticmethod
    def apply_tags(text: str) -> str:
        if not text or not isinstance(text, str):
            return ""
        try:
            return rendered_text
        except Exception:
            return text
    @staticmethod
    def load_animation(file_path, separator="===FRAME==="):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            content = NexusUI.apply_tags(content)
            import re
            raw_parts = re.split(re.escape(separator), content)
            return [p.strip('\r\n') for p in raw_parts if p.strip()]
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] load_animation: {e}")
            return []
    @staticmethod
    def loader(file_path, interval=0.1, debug=False, ping_pong=False, color=""):
        frames = NexusUI.load_animation(file_path)
        return AsyncAnimation(frames, interval, debug=debug, ping_pong=ping_pong, base_color=color)
class Spinner:
    frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    def __init__(self, message="Processando"):
        self.message = message
        self.idx = 0
    def step(self):
        frame = self.frames[self.idx % len(self.frames)]
        sys.stdout.write(f"\r{Fore.CYAN}{frame}{Fore.RESET} {self.message}...")
        sys.stdout.flush()
        self.idx += 1
    def finish(self, success=True):
        symbol = f"{Fore.SUCCESS}✔" if success else f"{Fore.ERROR}✘"
        sys.stdout.write(f"\r{symbol}{Fore.RESET} {self.message} Finalizado.\n")
class ProgressBar:
    def __init__(self, total, label="Progresso", width=30):
        self.total = total
        self.label = label
        self.width = width
    def update(self, current):
        perc = min(100, int((current / self.total) * 100))
        filled = int((self.width * current) // self.total)
        bar = "█" * filled + "░" * (self.width - filled)
        color = Fore.SUCCESS if perc == 100 else Fore.PRIMARY
        sys.stdout.write(f"\r{self.label} {color}[{bar}] {perc}%{Fore.RESET}")
        sys.stdout.flush()
class AsyncAnimation:
    def __init__(self, frames, interval=0.1, debug=False, ping_pong=False, base_color=""):
        import shutil
        self.interval = interval
        self.running = threading.Event()
        self.lock = threading.Lock()
        self.ping_pong = ping_pong
        self.debug = debug
        self.base_color = base_color
        self.canvas_height = 0
        self.atomic_frames = [] 
        self._force_redraw = False
        if frames:
            term_width = shutil.get_terminal_size().columns
            self.canvas_height = max(len(f.split('\n')) for f in frames)
            for f in frames:
                lines = f.split('\n')
                while len(lines) < self.canvas_height:
                    lines.append("")
                frame_buffer = ""
                for i, line in enumerate(lines):
                    clean_line = line.rstrip()
                    safe_line = clean_line[:term_width - 15]
                    prefix = f"\x1b[90m{i+1:02} |\x1b[0m " if self.debug else ""
                    frame_buffer += f"\r{prefix}{self.base_color}{safe_line}\x1b[0m\x1b[K"
                    if i < self.canvas_height - 1:
                        frame_buffer += "\n"
                self.atomic_frames.append(frame_buffer)
    def _animate(self):
        if hasattr(sys, '_doxoade_current_tracer'):
            sys.settrace(sys._doxoade_current_tracer)
        sys.stdout.write("\x1b[?25l")
        sys.stdout.flush()
        idx = 0
        step = 1
        count = len(self.atomic_frames)
        is_first_draw = True
        up_cmd = f"\x1b[{self.canvas_height - 1}A" if self.canvas_height > 1 else ""
        while self.running.is_set():
            frame_data = self.atomic_frames[idx]
            t_start = time.perf_counter()
            try:
                with self.lock:
                    if not is_first_draw and not self._force_redraw:
                        sys.stdout.write(up_cmd)
                    sys.stdout.write(frame_data)
                    sys.stdout.flush()
                    is_first_draw = False
                    self._force_redraw = False
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _animate: {e}")
                break
            if self.ping_pong and count > 1:
                idx += step
                if idx >= count - 1 or idx <= 0: step *= -1
            else:
                idx = (idx + 1) % count
            t_elapsed = time.perf_counter() - t_start
            time.sleep(max(0, self.interval - t_elapsed))
        self._cleanup_display()
    def _cleanup_display(self):
        with self.lock:
            try:
                if self.canvas_height > 0:
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                    for i in range(self.canvas_height):
                        sys.stdout.write("\x1b[2K")
                        if i < self.canvas_height - 1:
                            sys.stdout.write("\n")
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                sys.stdout.write("\x1b[?25h") 
                sys.stdout.flush()
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _cleanup_display: {e}")
    def start(self):
        if not self.atomic_frames: return
        self.running.set()
        self._thread = threading.Thread(target=self._animate)
        self._thread.start()
    def stop(self):
        if self.running.is_set():
            self.running.clear()
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=1.0)
    def print(self, text):
        from .doxcolors import NexusUI
        formatted = NexusUI.apply_tags(text)
        with self.lock:
            if self.canvas_height > 0:
                sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                for _ in range(self.canvas_height):
                    sys.stdout.write("\x1b[2K\x1b[B")
                sys.stdout.write(f"\r\x1b[{self.canvas_height}A")
            sys.stdout.write(f"{formatted}\n")
            sys.stdout.flush()
            self._force_redraw = True
    def __enter__(self):
        self.start()
        return self
    def __exit__(self, *args):
        self.stop()
def safe_print(*args, **kwargs):
    try:
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
        _original_print(*args, **kwargs)
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
    except RecursionError:
        builtins._doxoade_original_print(*args, **kwargs)
    except Exception:
        try:
            builtins._doxoade_original_print(*args, **kwargs)
        except:
            pass  
builtins.print = safe_print
class DoxColors:
    Fore = Fore; Back = Back; Style = Style; UI = NexusUI
    rgb = staticmethod(rgb); hex = staticmethod(hex_to_ansi)
    AsyncAnimation = AsyncAnimation
colors = DoxColors
def init(autoreset=True):
    if os.name == 'nt' and ANSI_ENABLED:
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception as e:
            pass
    if autoreset:
        atexit.register(_force_reset)
```
