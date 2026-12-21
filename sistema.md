# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-20T18:37:49.297846+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 23
- **Files in Report:** 23
- **Avg Complexity:** 25.57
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
            if not stripped or stripped.startswith('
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
            if not stripped or stripped.startswith('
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

### ⚡ [Zeus] `doxoade/cli.py`
- **Complexity:** 56 | **Status:** stable
- **Functions:** cli, process_result, main, __init__, resolve_command, parse_args, _load_cache, _sanitize, _rebuild_cache, list_commands, format_commands, get_command, _print_fatal_import, patch_param, patched_get_help_record, patched_format_commands, ganesha_parse_args
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import sys
import os
import time
import click
import json
import inspect
import traceback
from pathlib import Path
from importlib import import_module
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.doxcolors import init as init_colors
from doxoade.tools.command_metadata import COMMAND_META, format_help
from doxoade.tools.ganesha_systems import install_ganesha_hook
install_ganesha_hook()
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception as e:
        try:
            from doxoade.tools.error_info import format_traceback
            format_traceback(e, "Encoding Reconfiguration")
        except Exception:
            traceback.print_exception(e)
class DoxoadeLazyGroup(click.Group):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cache_path = Path(".doxoade/help_cache.json")
        self._help_cache = self._load_cache()
        self._lazy_map = {
            'android': 'doxoade.commands.android:android_group',
            'apicheck': 'doxoade.commands.apicheck:apicheck',
            'asm': 'doxoade.commands.asm_cmd:asm_group',
            'audit': 'doxoade.commands.audit_cmd:audit',
            'auto': 'doxoade.commands.auto:auto',
            'backup': 'doxoade.commands.backup_systems.backup_cmd:backup',
            'blacklist': 'doxoade.commands.hermes_blacklist_cmd:blacklist_group',
            'branch': 'doxoade.commands.git_systems.git_branch:branch',
            'canonize': 'doxoade.commands.canonize:canonize',
            'check': 'doxoade.commands.check:check',
            'clean': 'doxoade.commands.clean:clean',
            'compress': 'doxoade.commands.compress_systems.compress_cmd:compress_file_cmd',
            'config': 'doxoade.commands.config:config_group',
            'consult': 'doxoade.commands.consult_systems.cmd_consult:consult_group',
            'create-pipeline': 'doxoade.commands.utils:create_pipeline',
            'db': 'doxoade.commands.db_cmd:db_group',
            'db-query': 'doxoade.commands.db_query:db_query',
            'debug': 'doxoade.commands.debug:debug',
            'deepcheck': 'doxoade.commands.deepcheck:deepcheck',
            'dia': 'doxoade.commands.diagnose:diagnose',
            'diff': 'doxoade.commands.diff:diff',
            'doctor': 'doxoade.commands.vulcan_cmd.vulcan_command:doctor',
            'doxcolors': 'doxoade.commands.doxcolors_systems.colors_command:doxcolors_cmd',
            'doxly': 'doxoade.commands.lite_xl_systems.cmd_lite_xl:lite_xl_group',
            'encoding': 'doxoade.commands.encoding:encoding',
            'engine': 'doxoade.commands.engine_cmd:engine_group',
            'fix': 'doxoade.commands.fix:fix',
            'flow': 'doxoade.commands.run:flow_command',
            'git': 'doxoade.commands.git_systems.git_cmd:git_group',
            'git-clean': 'doxoade.commands.git_systems.git_clean:git_clean',
            'git-new': 'doxoade.commands.git_systems.git_new:git_new',
            'git-search': 'doxoade.commands.git_systems.git_search:git_search',
            'global-health': 'doxoade.commands.global_health:global_health',
            'gui': 'doxoade.commands.gui_cmd:gui_group',
            'guicheck': 'doxoade.commands.guicheck:guicheck',
            'hack': 'doxoade.commands.hacking:hack',
            'health': 'doxoade.commands.health:health',
            'hermes':'doxoade.commands.cmd_hermes:hermes_group',
            'history': 'doxoade.commands.history:history',
            'horus': 'doxoade.commands.horus_cmd:horus_group',
            'ide': 'doxoade.commands.mobile_ide:ide',
            'impact-analysis': 'doxoade.commands.impact_analysis:impact_analysis',
            'init': 'doxoade.commands.init_systems.init_cmd:init',
            'install': 'doxoade.commands.install:install',
            'intelligence': 'doxoade.commands.intelligence_systems.intelligence:intelligence',
            'izanami': 'doxoade.commands.izanami_cmd:izanami_group',
            'janus': 'doxoade.commands.janus_cmd:janus_group',
            'kvcheck': 'doxoade.commands.kvcheck:kvcheck',
            'lan-git': 'doxoade.commands.lan_git.cli_lan_git:lan_git_cli',
            'linux': 'doxoade.commands.linux_systems.linux_cmd:linux_group',
            'lite-xl': 'doxoade.commands.lite_xl_systems.cmd_lite_xl:cmd_open',
            'log': 'doxoade.commands.utils:log',
            'lua': 'doxoade.commands.lua_cmd.lua_commands:lua_group',
            'macrothon': 'doxoade.commands.macrothon_systems.macrothon_builder:macrothon_group',
            'maestro': 'doxoade.commands.maestro:maestro',
            'merge': 'doxoade.commands.git_systems.git_merge:merge',
            'metal': 'doxoade.commands.janus_cmd.metalcraft:metal_group',
            'mirror': 'doxoade.commands.mirror:mirror',
            'mk': 'doxoade.commands.utils:mk',
            'moduloid': 'doxoade.commands.moduloid_systems.moduloid_acervo:moduloid_group',
            'mody': 'doxoade.commands.moddify:moddify',
            'note': 'doxoade.commands.note_systems.note_cmd:note',
            'os-cmd': 'doxoade.commands.os_cmd:os_group',
            'panel': 'doxoade.commands.panel_command:panel_command',
            'pedia': 'doxoade.commands.pedia:pedia',
            'pr': 'doxoade.commands.git_systems.git_pr:pr',
            'profile': 'doxoade.commands.telemetry_systems.cmd_profile:cmd_profile',
            'project': 'doxoade.commands.terminal_sys.project_cmd:project_group',
            'purge-history': 'doxoade.commands.purge_history:purge_history',
            'python': 'doxoade.commands.python:python',
            'rebuild': 'doxoade.commands.rebuild:rebuild',
            'refactor': 'doxoade.commands.refactor_systems.refactor_command:refactor_group',
            'regret': 'doxoade.commands.regret_systems.cmd_regret:regret_group',
            'release': 'doxoade.commands.git_systems.git_workflow:release',
            'rescue': 'doxoade.commands.rescue_cmd:rescue',
            'retro-forward': 'doxoade.commands.retro_forward_cmd:retro_forward_group',
            'reveng': 'doxoade.commands.reveng_sys.reveng_cmd:reveng_cmd',
            'rewind': 'doxoade.commands.backup_systems.rewind:rewind',
            'risk': 'doxoade.commands.risk:risk',
            'run': 'doxoade.commands.run:run',
            'save': 'doxoade.commands.git_systems.save:save',
            'search': 'doxoade.commands.search:search',
            'security': 'doxoade.commands.security_systems.security_cmd:security',
            'self-test': 'doxoade.commands.self_test:self_test',
            'setup-health': 'doxoade.commands.utils:setup_health_cmd',
            'show-trace': 'doxoade.commands.utils:show_trace',
            'style': 'doxoade.commands.style:style',
            'sync': 'doxoade.commands.git_systems.git_workflow:sync',
            'sysutils-gui': 'doxoade.commands.sysutils_gui_cmd:cmd_sysutils_gui',
            'telemetry': 'doxoade.commands.telemetry_systems.telemetry:telemetry',
            'terminal': 'doxoade.commands.terminal_sys.shell_cmd:terminal',
            'termux-config': 'doxoade.commands.termux_command:termux_config',
            'test': 'doxoade.commands.test:test',
            'timeline': 'doxoade.commands.timeline_systems.timeline_cli:timeline',
            'typhon': 'doxoade.commands.typhon_systems.typhon_cmd:typhon',
            'vault': 'doxoade.commands.vault_cmd:vault_group',
            'venv': 'doxoade.commands.terminal_sys.venv_cmd:venv_cmd',
            'venvkeeper': 'doxoade.commands.venvkeeper_systems.venvkeeper:venvkeeper',
            'vulcan': 'doxoade.commands.vulcan_cmd.vulcan_command:vulcan_group',
            'webcheck': 'doxoade.commands.webcheck:webcheck',
            'websys': 'doxoade.commands.web_systems.cmd_web:web_cmd',
            'wsl': 'doxoade.commands.linux_systems.linux_cmd:linux_group',
        }
    def resolve_command(
        self, ctx: click.Context, args: list
    ):
        cmd_name = click.utils.make_str(args[0]) if args else None
        cmd = self.get_command(ctx, cmd_name)
        if cmd is not None:
            return cmd_name, cmd, args[1:]
        from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
        GaneshaAdvisor.show_command_suggestion(ctx, self, cmd_name)
        ctx.exit(1)
    def parse_args(self, ctx: click.Context, args: list) -> list:
        if not args or args[0].startswith('-'):
            try:
                return super().parse_args(ctx, args)
            except click.exceptions.UsageError as e:
                error_msg = str(e)
                if "No such option:" in error_msg:
                    wrong_option = error_msg.split("No such option:")[-1].strip()
                    from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                    GaneshaAdvisor.show_option_suggestion(ctx, ctx.command, wrong_option)
                    GaneshaAdvisor.show_usage_suggestion(ctx.command, args)
                    ctx.exit(1)
                elif "Missing argument" in error_msg or "Got unexpected extra argument" in error_msg:
                    from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                    GaneshaAdvisor.show_usage_suggestion(ctx.command, args)
                    ctx.exit(1)
                raise
        return super().parse_args(ctx, args)
    def _load_cache(self):
        if self._cache_path.exists():
            return json.loads(self._cache_path.read_text())
        return {}
    def _sanitize(self, text: str) -> str:
        import re
        text = re.sub(r'\s*\([^)]*\)', '', text)
        return text.strip()
    def _rebuild_cache(self, force=False):
        import ast
        if '--refresh-help' in sys.argv or force:
            self._help_cache = {}
        base_dir = Path(__file__).resolve().parent.parent
        for name, path in self._lazy_map.items():
            mod_path, attr = path.split(':')
            file_path = base_dir / (mod_path.replace('.', os.sep) + '.py')
            if not file_path.exists():
                self._help_cache[name] = "Comando embutido ou indisponível."
                continue
            try:
                content = file_path.read_text(encoding='utf-8', errors='ignore')
                tree = ast.parse(content)
                doc = None
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        if node.name == attr:
                            doc = ast.get_docstring(node)
                            break
                if doc:
                    raw_doc = doc.strip().split('\n')[0]
                    self._help_cache[name] = self._sanitize(raw_doc)
                else:
                    self._help_cache[name] = ""
            except Exception:
                self._help_cache[name] = ""
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._cache_path.write_text(json.dumps(self._help_cache, indent=2), encoding='utf-8')
        except Exception:
            pass
    def list_commands(self, ctx):
        return sorted(self._lazy_map.keys())
    def format_commands(self, ctx, formatter):
        if '--refresh-help' in sys.argv:
            self._rebuild_cache(force=True)
        elif not self._help_cache:
            self._rebuild_cache()
        import textwrap
        with formatter.section("Comandos Disponíveis"):
            for name in sorted(self._lazy_map.keys()):
                desc = self._help_cache.get(name, "")
                color = Fore.CYAN
                if any(x in name for x in ['hack', 'security', 'audit']): color = Fore.RED
                elif any(x in name for x in ['db', 'config', 'venv']): color = Fore.YELLOW
                colored_name = f"  {color}{name:<20}{Style.RESET_ALL}"
                wrapped_desc = textwrap.wrap(desc, width=75)
                if not wrapped_desc:
                    formatter.write(f"{colored_name}\n")
                else:
                    formatter.write(f"{colored_name}{wrapped_desc[0]}\n")
                    for line in wrapped_desc[1:]:
                        formatter.write(f"  {' ':<20}{line}\n")
    def get_command(self, ctx, name):
        if name not in self._lazy_map:
            return None
        module_path, attr_name = self._lazy_map[name].split(':')
        import importlib.util
        try:
            spec = importlib.util.find_spec(module_path)
            if spec and spec.origin:
                with open(spec.origin, 'r', encoding='utf-8') as f:
                    compile(f.read(), spec.origin, 'exec')
        except SyntaxError:
            from doxoade.rescue import activate_protocol
            activate_protocol(traceback.format_exc())
            return None
        except Exception:
            pass
        try:
            mod = import_module(module_path)
            cmd = getattr(mod, attr_name)
            import re
            base_help = getattr(cmd, 'help', None) or self._help_cache.get(name, "")
            if base_help:
                clean_help = re.sub(r'\x1b\[[0-9;]*m', '', base_help)
                clean_help = self._sanitize(clean_help)
                cmd.help = f"{Fore.CYAN}{Style.BRIGHT}{clean_help}{Style.RESET_ALL}"
            def patch_param(p):
                orig_fn = p.get_help_record
                def patched_get_help_record(ctx_inner):
                    record = orig_fn(ctx_inner)
                    if record:
                        opts, help_txt = record
                        colored_opts = f"{Fore.YELLOW}{opts}{Style.RESET_ALL}"
                        colored_help = f"{Fore.WHITE}{Style.DIM}{help_txt}{Style.RESET_ALL}"
                        return (colored_opts, colored_help)
                    return record
                p.get_help_record = patched_get_help_record
                p._dox_patched = True
            for param in cmd.params:
                if not getattr(param, '_dox_patched', False):
                    patch_param(param)
            if isinstance(cmd, click.Group) and not getattr(cmd, '_dox_group_patched', False):
                orig_format_commands = cmd.format_commands
                def patched_format_commands(ctx_inner, formatter):
                    commands = []
                    for sub_name in cmd.list_commands(ctx_inner):
                        sub_cmd = cmd.get_command(ctx_inner, sub_name)
                        if sub_cmd is None:
                            continue
                        help_str = sub_cmd.get_short_help_str(limit=80)
                        if not help_str or help_str == "No help available.":
                            cb = getattr(sub_cmd, 'callback', None)
                            if cb:
                                while hasattr(cb, '__wrapped__'):
                                    cb = cb.__wrapped__
                                if cb:
                                    help_str = inspect.getdoc(cb)
                                if not help_str and cb and hasattr(cb, '__module__'):
                                    try:
                                        import ast
                                        mod_inner = sys.modules.get(cb.__module__)
                                        if mod_inner and hasattr(mod_inner, '__file__'):
                                            fpath = mod_inner.__file__
                                            if fpath.endswith(('.pyd', '.so', '.pyc')):
                                                fpath = os.path.splitext(fpath)[0] + '.py'
                                            if os.path.exists(fpath):
                                                source = open(fpath, 'r', encoding='utf-8', errors='ignore').read()
                                                tree = ast.parse(source)
                                                for node in ast.walk(tree):
                                                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                                                        if (hasattr(cb, '__name__') and node.name == cb.__name__) or \
                                                           (hasattr(sub_cmd, 'name') and node.name == sub_cmd.name):
                                                            help_str = ast.get_docstring(node)
                                                            break
                                    except Exception:
                                        pass
                        if not help_str:
                            help_str = "Sem descrição."
                        else:
                            lines = [line for line in str(help_str).strip().split('\n') if line.strip()]
                            help_str = self._sanitize(lines[0]) if lines else "Sem descrição."
                        colored_sub_name = f"{Fore.CYAN}{sub_name}{Style.RESET_ALL}"
                        colored_sub_desc = f"{Style.DIM}{help_str}{Style.RESET_ALL}"
                        commands.append((colored_sub_name, colored_sub_desc))
                    if commands:
                        with formatter.section("Commands"):
                            formatter.write_dl(commands)
                cmd.format_commands = patched_format_commands
                cmd._dox_group_patched = True
            if not getattr(cmd, '_ganesha_hooked', False):
                original_parse_args = cmd.parse_args
                def ganesha_parse_args(ctx_inner, args_inner):
                    try:
                        return original_parse_args(ctx_inner, args_inner)
                    except click.exceptions.UsageError as e:
                        error_msg = str(e)
                        if "No such option:" in error_msg:
                            wrong_option = error_msg.split("No such option:")[-1].strip()
                            from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                            GaneshaAdvisor.show_option_suggestion(ctx_inner, cmd, wrong_option)
                            GaneshaAdvisor.show_usage_suggestion(cmd, args_inner)
                            ctx_inner.exit(1)
                        elif "Missing argument" in error_msg or "Got unexpected extra argument" in error_msg:
                            from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                            GaneshaAdvisor.show_usage_suggestion(cmd, args_inner)
                            ctx_inner.exit(1)
                        raise
                cmd.parse_args = ganesha_parse_args
                cmd._ganesha_hooked = True
            return cmd
        except Exception as e:
            if not ctx.resilient_parsing:
                from doxoade.rescue import activate_protocol
                activate_protocol(traceback.format_exc(), exit_code=1)
            self._print_fatal_import(name, e)
            return None
    def _print_fatal_import(self, cmd_name, e):
        _, _, exc_tb = sys.exc_info()
        traceback.print_tb(exc_tb)
        print(f"\033[1;31m\n[ FATAL ] Erro na Matriz de Comando: '{cmd_name}'\033[0m")
        print("\033[1;34m ■ SUBSISTEMA :\033[0m Intelligence Router")
        print(f"\033[1;34m ■ CAUSA      :\033[0m {e}")
@click.group(cls=DoxoadeLazyGroup, invoke_without_command=True)
@click.option('--guard', is_flag=True, help='Verificação de integridade Aegis.')
@click.option('--refresh-help', is_flag=True, help='Força a atualização do cache de descrições.')
@click.option('--pure', is_flag=True, help='Inicia sem Shadow Runtime nem MetaFinder (modo mínimo).')
@click.pass_context
def cli(ctx, guard, refresh_help, pure):
    if not ctx.invoked_subcommand:
        click.echo(ctx.get_help())
        return
    from doxoade.tools.log_filter import CLILogFilter
    CLILogFilter.suppress_db_traces()
    from doxoade.tools.system_utils import auto_vaccinate_env
    auto_vaccinate_env()
    init_colors(autoreset=True)
    ctx.ensure_object(dict)
    from doxoade.tools.db_utils import start_persistence_worker
    start_persistence_worker()
    from doxoade.core_database import init_db
    try:
        init_db()
    except Exception as e:
        click.secho(f'Falha na integridade da base: {e}', fg='red')
        try:
            from doxoade.tools.error_info import format_traceback
            format_traceback(e, "init_db")
        except Exception:
            traceback.print_exception(e)
        sys.exit(1)
    if ctx.invoked_subcommand:
        from doxoade.chronos import chronos_recorder
        ctx.obj['start_time'] = time.perf_counter()
        chronos_recorder.start_command(ctx)
    else:
        click.echo(ctx.get_help())
@cli.result_callback()
def process_result(result, **kwargs):
    ctx = click.get_current_context()
    if ctx.obj and 'start_time' in ctx.obj:
        duration_ms = (time.perf_counter() - ctx.obj['start_time']) * 1000
        exit_code = 0 if sys.exc_info()[0] is None else 1
        from doxoade.chronos import chronos_recorder
        try:
            chronos_recorder.end_command(exit_code, duration_ms)
        except Exception as e:
            try:
                from doxoade.tools.error_info import format_traceback
                format_traceback(e, "process_result - chronos")
            except Exception:
                traceback.print_exception(e)
def main():
    os.environ['DOXOADE_AUTHORIZED_RUN'] = '1'
    from doxoade.tools.ganesha_systems import install_ganesha_hook
    install_ganesha_hook()
    if sys.stdout.encoding != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception as e:
            try:
                from doxoade.tools.error_info import format_traceback
                format_traceback(e, "Encoding Reconfiguration")
            except Exception:
                traceback.print_exception(e)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    venv_candidates = [
        os.path.join(project_root, 'venv', 'Lib', 'site-packages'),
        os.path.join(project_root, 'venv', 'lib', 'site-packages'),
    ]
    for venv_path in venv_candidates:
        if os.path.exists(venv_path) and venv_path not in sys.path:
            sys.path.insert(0, venv_path)
            break
    vulcan_bin = os.path.join(os.getcwd(), '.doxoade', 'vulcan', 'bin')
    if os.path.exists(vulcan_bin) and vulcan_bin not in sys.path:
        sys.path.insert(0, vulcan_bin)
    _exit_code = 0
    try:
        cli(obj={})
    except KeyboardInterrupt:
        click.secho('\n[!] Operação cancelada pelo usuário.', fg='yellow')
        _exit_code = 130
    except SystemExit as se:
        _exit_code = se.code if isinstance(se.code, int) else (1 if se.code else 0)
        if _exit_code not in (0, 130):
            from doxoade.rescue import activate_protocol
            error_data = traceback.format_exc()
            if "NoneType" in error_data or not error_data.strip():
                error_data = f"SystemExit: O comando encerrou prematuramente com código {_exit_code}"
            activate_protocol(error_data, exit_code=_exit_code)
        sys.exit(_exit_code)
    except Exception:
        from doxoade.rescue import activate_protocol
        activate_protocol(traceback.format_exc())
        sys.exit(1)
    finally:
        from doxoade.tools.db_utils import stop_persistence_worker
        stop_persistence_worker()
if __name__ == '__main__':
    main()
```

### ⚡ [Zeus] `doxoade/rescue.py`
- **Complexity:** 113 | **Status:** stable
- **Functions:** _collect_fixes_for_crime, _fix_workflow, _extract_contract, _recover_syntax_source, _direct_report, _correct_crime_scene, _read_trace, _mine_traceback, _get_snippet, _open_npp, _view_align, _find_production_source, get_code_context, _find_remedy_in_lexicon, analyze_crash, _interactive_inspection, _render_io_analysis, _render_tactical_dossier, activate_protocol, _walk, show_keys, __getattr__
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import os
import subprocess
import click
import re
import sys
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
try:
    from doxoade.tools.doxcolors import Fore, Style, Back
except Exception:
    class _NoColor:
        def __getattr__(self, _): return ''
    Fore = _NoColor(); Style = _NoColor()
from doxoade.tools.aegis.aegis_utils import restricted_safe_exec
C, M, Y, R, W, G, RST = (Fore.CYAN+Style.BRIGHT, Fore.MAGENTA+Style.BRIGHT, 
                         Fore.YELLOW+Style.BRIGHT, Fore.RED+Style.BRIGHT, 
                         Fore.WHITE+Style.BRIGHT, Fore.GREEN+Style.BRIGHT, Style.RESET_ALL)
WIN_SIGNALS = {
  3221225477: ("AccessViolation (0xc0000005)", "Tentativa ilegal de violar a RAM física."),
  3221225481: ("DivideByZero", "Erro aritmético de hardware."),
  3221225621: ("StackOverflow", "A pilha de recursão explodiu."),
  3221226505: ("StackBufferOverrun (0xc0000409)", "A integridade da pilha foi destruída (Stack Smashing).")
}
_CONTRACT_ERRORS = {'KeyError', 'AttributeError', 'IndexError'}
_LAUDOS = {
  'ModuleNotFoundError':('Falha de Suprimentos', 'Módulo inexistente no ambiente.'),
  'FileNotFoundError':  ('Recurso Ausente',      'Arquivo/diretório não localizado.'),
  'IndentationError':   ('Violação de Gramática','Recuo de blocos inconsistente.'),
  'PermissionError':    ('Bloqueio de Aegis',    'Permissão negada pelo sistema.'),
  'AttributeError': ('Falha de Contrato',    'Atributo inexistente no objeto.'),
  'SyntaxError':    ('Violação de Gramática','Código possui erro de sintaxe'),
  'ImportError':    ('Falha de Suprimentos', 'Módulo/símbolo não pôde ser importado.'),
  'IndexError':     ('Falha de Contrato',    'Índice fora dos limites garantidos.'),
  'KeyError':       ('Falha de Contrato',    'Chave inexistente em estrutura de dados.'),
}
def _collect_fixes_for_crime(info):
    try:
        import contextlib, io as _io
        from doxoade.commands.check_systems.check_io import CheckIO
        from doxoade.commands.check_systems.check_state import CheckState
        from doxoade.commands.check_systems.check_engine import run_audit_engine
        io_ = CheckIO(info['file'])
        state = CheckState(root=io_.project_root, target_path=io_.target_abs, is_full_power=True)
        buf = _io.StringIO()
        with contextlib.redirect_stdout(buf):  
            run_audit_engine(state, io_, full_power=True)
        return [f for f in state.findings
                if f.get('line') == info.get('line') and f.get('suggestion_action')]
    except Exception:
        return []
def _fix_workflow(info):
    fixes = _collect_fixes_for_crime(info)
    with open(info['file'], 'r', encoding='utf-8', errors='replace') as fh:
        lines = fh.readlines()
    ct = info.get('contract') or {}
    if ct.get('hint') and info.get('line'):
        idx = info['line'] - 1
        if idx < len(lines):
            fixes = list(fixes) + [{
                'line': info['line'],
                'suggestion_action': 'FIX_CONTRACT_KEY',
                'suggestion_content': lines[idx].strip().replace(ct['assumed'], ct['hint']),
            }]
    if not fixes:
        print(f"  {Y}⚠ Nenhuma correção automática mapeada para a linha do crime.{RST}")
        return
    for f in fixes:  
        idx = f['line'] - 1
        orig = lines[idx].rstrip('\n') if idx < len(lines) else ''
        indent = orig[:len(orig) - len(orig.lstrip())]          
        print(f"\n  {C}■ DRY-RUN [{f['suggestion_action']}] {os.path.basename(info['file'])}:{f['line']}{RST}")
        print(f"    {R}- {orig}{RST}")
        print(f"    {G}+ {indent}{f['suggestion_content'].strip()}{RST}")   
    if input(f"\n  {W}Aplicar correções? [y/N]: {RST}").strip().lower() != 'y':
        print(f"  {Y}✔ Dry-run encerrado sem alterações.{RST}")
        return
    for f in fixes:  
        idx = f['line'] - 1
        if idx >= len(lines):
            continue
        indent = lines[idx][:len(lines[idx]) - len(lines[idx].lstrip())]
        lines[idx] = indent + f['suggestion_content'].strip() + '\n'
    new_src = ''.join(lines)
    try:
        compile(new_src, info['file'], 'exec')  
    except SyntaxError as e:
        print(f"  {R}✘ Correção abortada: geraria SyntaxError ({e}).{RST}")
        return
    with open(info['file'], 'w', encoding='utf-8') as fh:
        fh.write(new_src)
    print(f"  {G}✔ Correção aplicada em {os.path.basename(info['file'])}. Ma'at restaurada.{RST}")
def _extract_contract(crime):
    if not crime:
        return None
    m = re.search(r"([\w\.]+)\[['\"](.+?)['\"]\]", crime.get('code', ''))
    if not m:
        return None
    target, assumed = m.group(1), m.group(2)
    contract = {'target': target, 'assumed': assumed, 'keys': [], 'hint': None}
    try:
        import ast, difflib
        with open(crime['file'], 'r', encoding='utf-8', errors='ignore') as f:
            tree = ast.parse(f.read())
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) \
               and node.lineno <= crime['line'] <= (node.end_lineno or node.lineno):
                if target.endswith('params'):  
                    contract['keys'] = [a.arg for a in node.args.args if a.arg not in ('self', 'cls', 'ctx')]
                else:                          
                    var_name = target.split('.')[-1]
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Assign) and isinstance(sub.value, ast.Dict):
                            if any(isinstance(t, ast.Name) and t.id == var_name for t in sub.targets):
                                contract['keys'] = [str(k.value) for k in sub.value.keys if isinstance(k, ast.Constant)]
                break
    except Exception:
        pass
    if contract['keys']:
        close = difflib.get_close_matches(assumed, contract['keys'], n=1, cutoff=0.4)
        contract['hint'] = close[0] if close else None
    return contract
def _recover_syntax_source(frames: list, crime: Optional[dict]) -> Optional[str]:
    if not crime:
        return None
    if crime.get('file') not in ('<unknown>', '<string>', '<stdin>', '<frozen>'):
        return None
    PATTERNS = (
        r"open\(\s*['\"]([^'\"]+\.py)['\"]",
        r"Path\(\s*['\"]([^'\"]+\.py)['\"]\s*\)\.read",
        r"compile\([^,]+,\s*['\"]([^'\"]+\.py)['\"]",
        r"py_compile\.compile\(\s*['\"]([^'\"]+\.py)['\"]",
    )
    for frame in reversed(frames):
        if frame.get('file') == crime.get('file'):
            continue
        code = frame.get('code', '')
        for pat in PATTERNS:
            m = re.search(pat, code)
            if m:
                return m.group(1)
    return None
def _direct_report(trace, mined):
    mined = mined or {}
    crime = mined.get('crime')
    sep = '_' * 110
    evento = hashlib.md5(trace.encode('utf-8', 'ignore')).hexdigest()[:8].upper()
    laudo, _desc = _LAUDOS.get(mined.get('error_type', ''), ('Falha Desconhecida', ''))
    out = sys.stderr
    out.write(f"\n{C}{sep}{RST}\n")
    out.write(f"  {W}🆔 ID EVENTO : {RST}{Y}{evento:<12}{RST} {W}🚪 EXIT CODE : {RST}{Y}1{RST}\n")
    out.write(f"  {C}■ CAUSA RAIZ : {RST}{R}{laudo}{RST} {W}({mined.get('error_type', '?')}: {mined.get('error_msg', '')}){RST}\n")
    if crime:
        out.write(f"  {C}■ CENA DO CRIME : {RST}{Y}{os.path.basename(crime['file'])}{RST} | {Y}COORDENADA: {crime['file']}:{crime['line']}{RST}\n")
        snip = _get_snippet(crime['file'], crime['line'], ctx=1)  
        if snip:
            out.write(snip + '\n')
    ct = _extract_contract(crime)
    if ct and ct.get('hint'):
        sys.stderr.write(f"{G}   ✔ contrato real oferece '{ct['hint']}' (não '{ct['assumed']}'){RST}\n")
    out.write(f"{sep}\n")
    out.write(f"{R}--- [LOG BRUTO] ---{RST}\n{trace}\n{R}-------------------{RST}\n")
    sys.exit(1)
def _correct_crime_scene(info: dict, trace: str) -> dict:
    mined = _mine_traceback(trace)
    crime = (mined or {}).get('crime')
    if not crime:
        return info
    info['file'] = crime['file']
    info['line'] = crime['line']
    info['chain'] = [(fr['ctx'], f"{fr['file']}:{fr['line']}") for fr in mined.get('frames', [])]
    if mined.get('error_type') in _CONTRACT_ERRORS:
        info['technical_error'] = 'FALHA_DE_CONTRATO'
        info['explanation'] = (
            f"{mined['error_type']}: o código assumiu uma garantia que o contrato não oferece "
            f"(chave/atributo/índice inexistente). {mined['error_msg']}"
        )
        info['contract'] = _extract_contract(crime)
    return info
def _read_trace(trace):
    if trace and os.path.exists(str(trace)):
        with open(trace, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()
    return trace or ''
def _mine_traceback(trace):
    if not trace:
        return None
    frames = [{
        'file': m.group('file'), 'line': int(m.group('line')),
        'ctx': (m.group('ctx') or '<compile>').strip(),
        'code': m.group('code').strip(),
    } for m in re.finditer(
        r'File "(?P<file>.+?)", line (?P<line>\d+)(?:, in (?P<ctx>.+?))?\s*\n\s*(?P<code>.+)',
        trace)]
    err = re.search(r'\n([A-Za-z_]+(?:Error|Exception)): (.+)', trace)
    if not err:
        err = re.search(r'\n([A-Za-z_]+): (.+)', trace)
    if not err:
        return None
    FRAMEWORK_IGN = ('tools/aegis', 'tools\\aegis', 'aegis_utils.py', 'aegis_core.py', 
                     'commands/run.py', 'commands\\run.py', 'rescue.py', '<frozen')
    user_frames = [
        f for f in frames 
        if not any(ign in f['file'].replace('\\', '/') for ign in FRAMEWORK_IGN)
    ]
    crime = user_frames[-1] if user_frames else (frames[-1] if frames else None)
    if crime and crime.get('file') in ('<unknown>', '<string>', '<stdin>', '<frozen>'):
        recovered = _recover_syntax_source(frames, crime)
        if recovered:
            p = Path(recovered)
            if not p.is_absolute():
                candidate = Path.cwd() / recovered
                if candidate.exists():
                    recovered = str(candidate)
            crime = {**crime, 'file': recovered}
            try:
                with open(recovered, 'r', encoding='utf-8', errors='replace') as fh:
                    lines = fh.readlines()
                if 0 < crime['line'] <= len(lines):
                    crime['code'] = lines[crime['line'] - 1].strip()
            except Exception:
                pass
    out = {
        'frames': frames,
        'crime': crime,
        'error_type': err.group(1),
        'error_msg': err.group(2).strip(),
        'message': err.group(2).strip(),
    }
    if crime:
        out.update({'file': crime['file'], 'line': crime['line'],
                    'context': crime['ctx'], 'code': crime['code']})
    else:
        out.update({'file': None, 'line': None, 'context': None, 'code': None})
    return out
def _get_snippet(file_path, line, ctx=2):
    try:
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        out = []
        for i in range(max(0, line - ctx - 1), min(len(lines), line + ctx)):
            marker = '>>' if i == line - 1 else '  '
            out.append(f'     {marker} {i + 1:>4} | {lines[i].rstrip()}')
        return '\n'.join(out)
    except Exception:
        return '     (snippet indisponível)'
def _open_npp(file_path, line):
    try:
        from doxoade.tools.editor_dispatch import EditorDispatcher
        EditorDispatcher.open_at_line(file_path, line=line)
    except Exception:
        pass
    try:
        os.startfile(file_path)
        return True
    except Exception:
        return False
def _view_align(text, width):
    import re
    ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
    clean_text = ansi_escape.sub('', text)
    padding = width - len(clean_text)
    return text + (" " * max(0, padding))
_FIND_SOURCE_CACHE: dict[str, Optional[Path]] = {}
def _find_production_source(filename: str) -> Optional[Path]:
    if not filename or len(filename) < 3 or filename in ["N/A", "NATIVO"]:
        return None
    if filename in _FIND_SOURCE_CACHE:
        return _FIND_SOURCE_CACHE[filename]
    p = Path(filename)
    if p.exists():
        _FIND_SOURCE_CACHE[filename] = p
        return p
    skip_dirs = {
        ".doxoade", "venv", ".venv", "build", "dist",
        "__pycache__", "shadow", "node_modules", ".git",
        "thirdparty", "site-packages", ".pytest_cache",
    }
    base = Path.cwd()
    def _walk(base: Path, depth: int = 0, max_depth: int = 4):
        if depth > max_depth:
            return
        try:
            for entry in base.iterdir():
                if entry.is_dir():
                    if entry.name.lower() in skip_dirs:
                        continue
                    yield from _walk(entry, depth + 1, max_depth)
                elif entry.name == p.name:
                    yield entry
        except (PermissionError, OSError, KeyboardInterrupt):
            return
    try:
        candidates = list(_walk(base))
    except KeyboardInterrupt:
        _FIND_SOURCE_CACHE[filename] = None
        return None
    result = candidates[0] if candidates else None
    _FIND_SOURCE_CACHE[filename] = result
    return result
def get_code_context(filepath: str, linenum: int, context_lines: int = 2) -> Optional[str]:
    path = _find_production_source(filepath)
    if not path or linenum <= 0: return None
    try:
        lines = path.read_text(encoding='utf-8', errors='ignore').splitlines()
        start = max(0, linenum - context_lines - 1)
        end = min(len(lines), linenum + context_lines)
        ctx = ""
        for i in range(start, end):
            is_target = (i == linenum - 1)
            marker = " >> " if is_target else "    "
            color = R if is_target else Style.DIM
            ctx += f"    {color}{marker}{i+1:4} | {lines[i].strip()}{RST}\n"
        return ctx.rstrip()
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_obj, exc_tb = _dox_sys.exc_info()
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: get_code_context\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
def _find_remedy_in_lexicon(error_msg):
    try:
        from doxoade.core_database import get_db_connection
        conn = get_db_connection()
        query = "SELECT snippet_fixed FROM knowledge_lexicon WHERE ? LIKE '%' || message || '%'"
        res = conn.execute(query, (error_msg,)).fetchone()
        conn.close()
        return res[0] if res else None
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_type, exc_obj, exc_tb = _dox_sys.exc_info()
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _find_remedy_in_lexicon\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
def analyze_crash(traceback_text: str, exit_code: int = None) -> Dict[str, Any]:
    from .tools.vulcan.diagnostic.soteria.analyze_crash import CrashProcessor
    if "Errno 2" in traceback_text and " " in os.getcwd():
        info['explanation'] += (
            "\n\n\x1b[43;1m ⚠ ALERTA DE ROOT PLAGUE \x1b[0m\n"
            "Detectado espaço no caminho do projeto e falha de localização de arquivo.\n"
            "Sugestão: Use aspas duplas ou verifique o mapeamento de volumes no Warden." )
    processor = CrashProcessor(project_root=".")
    return processor.process(traceback_text, exit_code)
def _interactive_inspection(d: dict):
    from doxoade.tools.doxcolors import Fore, Style
    print("\n\x1b[42;1m 💻 CONSOLE INTERATIVO LAZARUS v2.0 \x1b[0m")
    print(f"{Style.DIM}Snapshot 'info' ativo. Dica: Use ':' no final para blocos multilinhas.")
    print(f"Use 'exit' para voltar.{Style.RESET_ALL}")
    context = {
        'info': d, 'vars': d.get('variables', {}), 'chain': d.get('chain', []),
        'io': d.get('io_history', []), 'print': print, 'hex': hex, 'len': len
    }
    def show_keys():
        print(f"Chaves em 'info': {list(d.keys())}")
    context['keys'] = show_keys
    while True:
        try:
            line = input(f"{Fore.GREEN}inspect>{Style.RESET_ALL} ").strip()
            if line.lower() in ['exit', 'quit', '0']: break
            if not line: continue
            if line.endswith(':'):
                lines = [line]
                while True:
                    next_line = input(f"{Fore.BLUE}...{Style.RESET_ALL} ")
                    if not next_line: break 
                    lines.append(next_line)
                user_code = "\n".join(lines)
            else:
                user_code = line
            restricted_safe_exec(user_code, context, allow_imports=True)
        except Exception as e:
            print(f"{Fore.RED}Erro no comando: {e}{Style.RESET_ALL}")
def _render_io_analysis(d: dict):
    C, M, Y, R, W, G, RST = (Fore.CYAN+Style.BRIGHT, Fore.MAGENTA+Style.BRIGHT,
                             Fore.YELLOW+Style.BRIGHT, Fore.RED+Style.BRIGHT,
                             Fore.WHITE+Style.BRIGHT, Fore.GREEN+Style.BRIGHT, Style.RESET_ALL)
    print('\n' + Fore.MAGENTA + Style.BRIGHT + '_' * 110 + RST)
    print(f"{M}■ ANÁLISE DE ESTADO E I/O (Soteria-Link):{RST}")
    if d.get('variables'):
        print(f"\n    {C}Variable Table (Snapshot Python):{RST}")
        for k, v in d['variables'].items():
            val_str = str(v)
            if len(val_str) > 60: val_str = val_str[:57] + "..."
            print(f"      {Fore.BLUE}{k:<18} {W}│ {Style.DIM}{val_str}")
    if d.get('io_history'):
        print(f"\n    {Y}Native IO Trace (Fluxo de Dados):{RST}")
        for ev in d['io_history']:
            print(f"      {W}➔ {ev}")
    if d.get('inventory'):
        print(f"\n    {G}Memory Inventory (Alocações Ativas):{RST}")
        for obj, size in d['inventory']:
            print(f"      {W}● {obj:<25} {M}{size:>8} bytes")
    if not any([d.get('variables'), d.get('io_history'), d.get('inventory')]):
        print(f"\n    {Style.DIM}(Nenhum dado de estado ou I/O capturado para este incidente){RST}")
def _render_tactical_dossier(d: dict):
    w = 110
    C, M, Y, R, W, G, RST = (Fore.CYAN+Style.BRIGHT, Fore.MAGENTA+Style.BRIGHT, 
                             Fore.YELLOW+Style.BRIGHT, Fore.RED+Style.BRIGHT, 
                             Fore.WHITE+Style.BRIGHT, Fore.GREEN+Style.BRIGHT, Style.RESET_ALL)
    DIM = Style.DIM
    exit_raw = d.get('exit_code')
    is_nt_error = exit_raw is not None and (exit_raw > 255 or exit_raw < -1)
    if is_nt_error:
        exit_display = f"{Fore.RED}0x{exit_raw & 0xFFFFFFFF:08X}{RST}"
    else:
        exit_display = f"{Fore.YELLOW}{exit_raw}{RST}"
    print('\n' + Fore.CYAN + Style.BRIGHT + '_' * 110 + RST)
    print(Fore.CYAN + Style.BRIGHT + '[RELATÓRIO SOB ERRO]'.center(110) + RST + '\n')
    print(f"  {W}🆔 ID EVENTO   : {RST}{Fore.YELLOW}{d.get('id', 'N/A'):<20} {W}📅 HORÁRIO : {RST}{Fore.YELLOW}{d.get('timestamp', 'N/A')}")
    print(f"  {W}🚀 INVOCAÇÃO   : {RST}{Fore.YELLOW}{d.get('invocation', 'doxoade'):<20} {W}🚪 EXIT CODE : {RST}{Fore.YELLOW}{exit_display}{RST}")
    print(f"\n  {C}■ CAUSA RAIZ (Necropsia de Sistema):{RST}")
    print(f"    {W}STATUS : {R}{d.get('technical_error', 'SYSTEM_FAULT')}{RST}")
    print(f"    {W}LAUDO  : {W}{d.get('explanation', 'Sem detalhes técnicos disponíveis.')}{RST}")
    sot = d.get('soteria', {})
    if sot.get('REG_RAX'):
        print(f"\n  {M}■ EVIDÊNCIAS DE HARDWARE (CPU Snapshot):{RST}")
        print(f"    RAX: {Y}{sot.get('REG_RAX', 'N/A')}{RST} | RBX: {Y}{sot.get('REG_RBX', 'N/A')}{RST}")
        print(f"    RCX: {Y}{sot.get('REG_RCX', 'N/A')}{RST} | RDX: {Y}{sot.get('REG_RDX', 'N/A')}{RST}")
    if sot.get('RIP'):
        print(f"\n  {M}■ EVIDÊNCIAS DE HARDWARE (CPU Snapshot):{RST}")
        print(f"    RIP: {Y}{sot.get('RIP'):<18}{RST} | RSP: {Y}{sot.get('RSP', 'N/A')}{RST}")
        print(f"    RAX: {Y}{sot.get('RAX', '0x0'):<18}{RST} | RBX: {Y}{sot.get('RBX', '0x0')}{RST}")
        print(f"    RCX: {Y}{sot.get('RCX', '0x0'):<18}{RST} | RDX: {Y}{sot.get('RDX', '0x0')}{RST}")
    if sot.get('REG_RIP'):
        print(f"\n  {M}■ EVIDÊNCIAS DE HARDWARE (CPU Snapshot):{RST}")
        print(f"    {W}RAX (Acumulador) : {Y}{sot.get('REG_REG_RAX', 'N/A')}{RST}")
        print(f"    {W}RIP (Instrução) : {Y}{sot.get('REG_RIP', 'N/A')}{RST} | {W}RAX (Acumulador) : {Y}{sot.get('REG_RAX', 'N/A')}")
        print(f"    {W}RSP (Pilha)       : {Y}{sot.get('REG_RSP', 'N/A')}{RST}")
    if d.get('inventory'):
        print(f"\n  {C}■ INVENTÁRIO DE OBJETOS (Uso da Memória Arena):{RST}")
        from collections import Counter
        counts = Counter([obj[0] for obj in d['inventory']])
        for tipo, qty in counts.items():
            bar_size = min(qty, 20)
            bar = f"{C}{'█' * bar_size}{DIM}{'░' * (20 - bar_size)}"
            print(f"    {W}• {tipo:<20} {bar} {RST}{qty:>3} instâncias")
    if d.get('inventory_raw'):
        print(f"\n  {C}■ INVENTÁRIO DE ARENA (Objetos na RAM):{RST}")
        for item in d['inventory_raw']:
            print(f"    {W}• {item}{RST}")
    from .rescue_ml import find_remedy_ml, get_diagnosis_legacy
    from doxoade.core_database import get_db_connection
    error_msg = d.get('message') or d.get('explanation') or ''
    error_type = d.get('technical_error') or 'UNKNOWN'
    ml_remedy = find_remedy_ml(error_msg, error_type, threshold=0.35)
    conn = get_db_connection()
    snippet_row = conn.execute("""
        SELECT snippet_fixed FROM knowledge_lexicon 
        WHERE category = ? AND snippet_fixed IS NOT NULL 
        LIMIT 1
    """, (ml_remedy.get("category") or error_type,)).fetchone()
    conn.close()
    if ml_remedy["found"]:
        laudo = ml_remedy["category"]
        diagnostico = ml_remedy["diagnosis"]
        sugestao = snippet_row['snippet_fixed'] if snippet_row else ml_remedy["suggestion"]
    else:
        laudo, diagnostico = get_diagnosis_legacy(error_type)
        sugestao = snippet_row['snippet_fixed'] if snippet_row else None
    if sugestao:
        print(f"  {G}■ SUGESTÃO   : {RST}{Y}{sugestao}{RST}\n")
    print(f"\n  {C}■ CENA DO CRIME (Triangulação de Código):{RST}")
    file_path = d.get('file', 'NATIVO')
    line_num = d.get('line', 0)
    print(f"    {W}ALVO FONTE  : {RST}{Fore.YELLOW}{os.path.basename(file_path)}{RST} | {W}COORDENADA: {RST}{Fore.YELLOW}{file_path}:{line_num}{RST}")
    context = get_code_context(file_path, line_num)
    if context: 
        print(context)
    else:
        print(f"    {DIM}(O código-fonte original não pôde ser resgatado para este frame){RST}")
    ct = d.get('contract')
    if ct:
        print(f"\n  {M}■ CONTRATO DA FRONTEIRA (o que a interface realmente oferece):{RST}")
        print(f"    {W}ALVO            : {RST}{Y}{ct['target']}{RST}")
        if ct['keys']:
            print(f"    {W}CHAVES VÁLIDAS ({len(ct['keys']):>2}) : {RST}{G}{', '.join(ct['keys'])}{RST}")
        print(f"    {R}✘ ASSUMIDO       : '{ct['assumed']}'{RST}")
        if ct.get('hint'):
            print(f"    {G}✔ VOCÊ QUIS DIZER : '{ct['hint']}'{RST}")
    if d.get('chain'):
        print(f"\n  {C}■ CADEIA DE ENVOLVIMENTO (Anatomia da Queda):{RST}")
        for idx, (func_name, loc) in enumerate(d['chain']):
            f_p, l_n = loc.rsplit(':', 1)
            is_py = ".py" in f_p.lower()
            label = "[PY]" if is_py else "[C]"
            color_f = Fore.YELLOW if is_py else G
            print(f"    {DIM}[{idx}]{RST} {M}{label}{RST} ↳ {color_f}{func_name:<25}{RST} ({os.path.basename(f_p)}:{l_n})")
            snip = get_code_context(f_p, int(l_n), context_lines=2)
            if snip:
                print(f"{snip}")
    if d.get('io_history'):
        print(f"\n  {C}■ RASTRO DE OPERAÇÕES (Enriquecido com IO_Content):{RST}")
        for ev in d['io_history'][-10:]:
            print(f"    {W}➔ {ev}{RST}")
    error_raw = d.get('explanation', '')
    remedy = _find_remedy_in_lexicon(error_raw)
    if remedy:
        print(f"\n  {G}💡 [ACERVO] SOLUÇÃO SUGERIDA:{RST}")
        print(f"    {W}Baseado em correções anteriores, tente:{RST}")
        print(f"    {Y}{remedy}{RST}")
        print(f"    {Style.DIM}" + "─" * 40 + RST)
def activate_protocol(error_text: str, exit_code: int = None, trace=None, **kwargs):
    from .tools.telemetry_tools.logger import chief_heartbeat
    import sys as _sys, os as _os, re
    context_vars = kwargs.get('context', {})
    trace_text = _read_trace(trace) or error_text or ''
    if not error_text:
        return
    if "KeyboardInterrupt" in str(error_text):
        print(f"\n\x1b[33m[!] Interrompido pelo usuário.\x1b[0m")
        return
    if exit_code is not None:
        if _os.name == 'nt':
            is_crash_exit = exit_code < 0 or exit_code >= 0xC0000000
        else:
            is_crash_exit = exit_code < 0 or exit_code >= 128
        strong_crash_evidence = any(
            marker in str(error_text)
            for marker in [
                "AccessViolation",
                "Heap Corruption",
                "Stack Smashing",
                "SIGSEGV",
                "TAG_MOTIVO: 0xC",
                "TAG_MOTIVO: 0xc",
                "TAG_MOTIVO: SIG",
                "DOUBLE_FREE",
                "USE_AFTER_FREE",
                "MEMORY_CORRUPTION",
            ]
        )
        has_leak_report_only = (
            "MEMORY_LEAK_REPORT" in str(error_text)
            and "TAG_LEAK_ENTRY" not in str(error_text)
        )
        if has_leak_report_only and not is_crash_exit:
            print(f"\n\x1b[33m[!] Recursos órfãos reportados no exit "
                  f"(código {exit_code}). Não é crash.\x1b[0m")
            return
        if not is_crash_exit and not strong_crash_evidence:
            print(f"\n\x1b[33m[EXIT {exit_code}] Programa encerrou com código "
                  f"{exit_code}. Não é um crash.\x1b[0m")
            return
    if _os.environ.get('DOXOADE_RESCUE') == '0':
        if exit_code and exit_code != 0:
            _sys.exit(exit_code)
        return
    context_vars = kwargs.get('context', {})
    trace_text = _read_trace(trace) or error_text or ''
    if not error_text: 
        return
    if _os.environ.get('DOXOADE_MODE') == 'direct' or not _sys.stdin.isatty():
        _direct_report(trace_text, _mine_traceback(trace_text))  
    if exit_code is None:
        match = re.search(r"TAG_MOTIVO:\s*(0x[0-9a-fA-F]+|\d+)", error_text)
        if match:
            val = match.group(1)
            exit_code = int(val, 16) if val.startswith('0x') else int(val)
        else:
            exit_code = 1 
    from .tools.vulcan.diagnostic.soteria.analyze_crash import CrashProcessor
    processor = CrashProcessor(project_root=".")
    info = processor.process(error_text, exit_code)
    if info.get('technical_error') == "NORMAL_EXIT": 
        return
    info = _correct_crime_scene(info, trace_text)
    chief_heartbeat("CHIEF", "RESCUE_ACTIVATED", {
        "verdict": info.get('technical_error', 'Process Crash'),
        "target": _os.path.basename(info.get('file', 'NATIVO')),
        "file": info.get('file', 'NATIVO'),        
        "f": "activate_protocol",                  
        "motivo": info.get('technical_error', 'Process Crash'),
        "exit_code": exit_code
    })
    print('\n' + Back.RED + '[SYSTEM CRASH DETECTED]'.center(110) + Style.RESET_ALL)
    _render_tactical_dossier(info)
    try:
        while True:
            print('\n' + Fore.CYAN + Style.BRIGHT + '_' * 110 + RST)
            print(Fore.CYAN + Style.BRIGHT + '[OPÇÕES DE INTERVENÇÃO]'.center(110) + RST + '\n\n')
            file_label   = _os.path.basename(info["file"])
            opt1                            = f"{Back.RED}1.{RST} {Fore.GREEN} [GIT]  Diff {Y}{file_label}{RST}"
            if file_label == "NATIVO": opt1 = f"{Style.DIM}[1] [GIT]  (Indisponível p/ falha nativa){RST}"
            opt2 = f"{Back.RED}2.{RST} {Fore.CYAN} [EDIT] Abrir no Doxly (Lite XL) Linha {Y}{info['line']}{RST}"
            opt3 = f"{Back.RED}3.{RST} {Fore.RED} [INFO] Ver logs brutos{RST}"
            opt4 = f"{Back.RED}4.{RST} {RST}{Fore.YELLOW} [DEBUG] Diagnóstico Pipeline{RST}"
            opt5 = f"{Back.RED}5.{RST} {Fore.MAGENTA} [IO]    Analisar Dados e Memória{RST}"
            opt6 = f"{Back.RED}6.{RST} {Fore.GREEN} [CODE]  Console Interativo{RST}"
            opt7 = f"{Back.RED}7.{RST} {Fore.CYAN} [HORUS] Ver Timeline NSR (Shadow){RST}" 
            opt8 = f"{Back.RED}8.{RST} {Fore.YELLOW} [FIX]  Dry-Run da Correção (Anúbis){RST}"
            opt0 = f"{Back.RED}0.{RST} {Fore.LIGHTMAGENTA_EX} [EXIT] Encerrar sessão{RST}"
            print(f"  {_view_align(opt1, 55)} {opt2}")
            print(f"  {_view_align(opt3, 55)} {opt4}")
            print(f"  {_view_align(opt5, 55)} {opt6}")
            print(f"  {_view_align(opt7, 55)} {opt0}")
            print(f"  {opt8}")
            raw = input("\n  Sua decisão (ex: 34): ").strip()
            choices = [c for c in raw if c in '0123456789fF']
            if not choices:
                continue  
            if '0' in choices: break
            try:
                for choice in choices:
                    if len(choices) > 1:
                        print(f"\n  {Style.DIM}▶ executando ação [{choice}]...{RST}")
                    elif choice == '2':
                        print(f'  {C}[*] Invocando Doxly (Lite XL) na linha {info["line"]}...{RST}')
                        from doxoade.tools.editor_dispatch import EditorDispatcher
                        ok = EditorDispatcher.open_at_line(info['file'], line=info['line'])
                        if not ok:
                            print(f'  {Fore.YELLOW}⚠ Falha ao disparar Doxly. Tentando fallback...{RST}')
                        print(f'  {G}✔ Editor aberto em {file_label} L{info["line"]}.{RST}')
                    elif choice == '3':
                        print('\n' + Fore.RED+Style.BRIGHT + '_' * 110 + RST)
                        print(f"\n  {Fore.RED+Style.BRIGHT}■ [BRUTE LOG] Soteria Engine:{RST}\n")
                        clean_log = error_text.replace("@SOTERIA_BEGIN@", "").replace("@SOTERIA_END@", "")
                        print(f'\n{R}--- [ INÍCIO DO LOG BRUTO ] ---{RST}')
                        print(f"{Style.DIM}{clean_log}{RST}")
                        print(f'{R}--- [ FIM DO LOG ] ---{RST}')
                    elif choice == '4':
                        print('\n' + Fore.RED+Style.BRIGHT + '_' * 110 + RST)
                        print(f"\n  {Fore.RED+Style.BRIGHT}■ [PIPELINE PROBE] Hades Engine:{RST}\n")
                        try:
                            from doxoade.core_database import get_db_connection
                            import json
                            conn = get_db_connection()
                            rows = conn.execute('SELECT timestamp, subsystem, action, data FROM operational_logs ORDER BY id DESC LIMIT 12').fetchall()
                            for r in reversed(rows):
                                ts = r['timestamp'][11:19] 
                                sys_label = f"{r['subsystem']:<10}"
                                act_label = f"{r['action']:<22}"
                                try:
                                    d_obj = json.loads(r['data'])
                                    d_str = ", ".join([f'"{k}": {v}' for k, v in d_obj.items()])
                                except Exception as e:
                                    import sys as _dox_sys, os as _dox_os
                                    from traceback import print_tb as exc_trace
                                    exc_obj, exc_tb = _dox_sys.exc_info()
                                    f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                                    line_n = exc_tb.tb_lineno
                                    exc_trace(exc_tb)
                                    print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: activate_protocol\033[0m")
                                    print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
                                    d_str = r['data']
                                print(f"  {Style.DIM}[{ts}]{RST} {Fore.YELLOW}{sys_label}{RST} │ {C}{act_label}{RST} >> {W}{d_str}{RST}")
                            conn.close()
                        except Exception as e:
                            print(f"  {R}✘ Falha ao consultar Hades: {e}{RST}")
                    elif choice == '5':                      
                        _render_io_analysis(info)
                    elif choice == '6':                      
                        _interactive_inspection(info)
                    elif choice == '7':                      
                        print('\n' + Fore.CYAN + Style.BRIGHT + '─' * 110 + RST)
                        print(f"\n  {Fore.CYAN + Style.BRIGHT}👁️  INQUÉRITO HÓRUS: Rastro Próximo ao Incidente{RST}\n")
                        try:
                            from .commands.horus_cmd import run_horus_view_logic
                            f_name = _os.path.basename(info.get('file', ''))
                            if f_name == "<string>": f_name = None
                            run_horus_view_logic(limit=50, full=True, focus=f_name)
                        except Exception as e:
                            print(f"  {Fore.RED}✘ Falha ao recuperar rastro tático: {e}{RST}")
                    elif choice in ('8', 'f', 'F'):          
                        _fix_workflow(info)
                break
            except Exception as e:
                from doxoade.tools.error_info import handle_error
                handle_error(e, context="activate_protocol", debug=True)
    except Exception as e:
        print("\n\x1b[41m[ CRITICAL ] O Motor de Diagnóstico Sotéria falhou!\x1b[0m")
        print(f"\x1b[33mCausa: {e}\x1b[0m")
        info = {
            'technical_error': "DIAGNOSTIC_ENGINE_FAILURE",
            'explanation': "Ocorreu um erro interno no Doxoade ao analisar esta falha.",
            'file': "DESCONHECIDO", 'line': 0, 'exit_code': exit_code, 'chain': []
        }
    print('\n' + Fore.CYAN + Style.BRIGHT + '_' * 110 + RST)
    _sys.exit(exit_code if exit_code is not None else 1)
if __name__ == '__main__':
    activate_protocol(sys.argv[1] if len(sys.argv) > 1 else None)
```

### ⚡ [Hades] `doxoade/chronos.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** __init__, _scan_tree, run, stop, get_stats, _check_memory_safety, __init__, run, stop, get_hot_lines, __init__, start_command, _atexit_flush, end_command, check_vulcan_efficiency
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import uuid
import time
import threading
import sys
import pstats
import platform
import os
import json
import io
import cProfile
import collections
import atexit
from datetime import datetime, timezone
from doxoade.tools.doxcolors import Fore
from doxoade.core_database import get_db_connection
from doxoade.tools.alexandria.engine import alexandria_write
from doxoade.commands.git_systems.git_workflow import release
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
class ResourceMonitor(threading.Thread):
    def __init__(self, pid):
        super().__init__()
        self.pid = pid
        self.running = True
        self.daemon = True
        self.peaks = {'cpu_percent': 0.0, 'memory_mb': 0.0, 'io_read_start': 0, 'io_write_start': 0, 'io_read_max': 0, 'io_write_max': 0}
    def _scan_tree(self, parent_proc):
        cpu_total = 0.0
        mem_total = 0.0
        r_total = 0
        w_total = 0
        try:
            children = parent_proc.children(recursive=False)
            procs = [parent_proc] + children if children else [parent_proc]
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            procs = [parent_proc]
        for p in procs:
            try:
                cpu_total += p.cpu_percent(interval=None)
                mem_total += p.memory_info().rss
                io_c = p.io_counters()
                r_total += io_c.read_bytes
                w_total += io_c.write_bytes
            except (psutil.NoSuchProcess, psutil.AccessDenied, AttributeError):
                continue
        return (cpu_total, mem_total / (1024 * 1024), r_total, w_total)
    def run(self):
        if not HAS_PSUTIL:
            return
        try:
            parent = psutil.Process(self.pid)
            parent.cpu_percent(interval=None)
            try:
                io_init = parent.io_counters()
                self.peaks['io_read_start'] = io_init.read_bytes
                self.peaks['io_write_start'] = io_init.write_bytes
            except Exception:
                pass
            while self.running:
                cpu, mem, r_tree, w_tree = self._scan_tree(parent)
                if cpu > self.peaks['cpu_percent']:
                    self.peaks['cpu_percent'] = cpu
                if mem > self.peaks['memory_mb']:
                    self.peaks['memory_mb'] = mem
                if r_tree > self.peaks['io_read_max']:
                    self.peaks['io_read_max'] = r_tree
                if w_tree > self.peaks['io_write_max']:
                    self.peaks['io_write_max'] = w_tree
                time.sleep(0.25)
            _, _, r_end, w_end = self._scan_tree(parent)
            self.peaks['io_read_end'] = r_end
            self.peaks['io_write_end'] = w_end
        except (psutil.NoSuchProcess, Exception):
            pass
    def stop(self):
        self.running = False
    def get_stats(self):
        read_bytes = max(0, self.peaks['io_read_max'] - self.peaks['io_read_start'])
        write_bytes = max(0, self.peaks['io_write_max'] - self.peaks['io_write_start'])
        return {'cpu': round(self.peaks['cpu_percent'], 1), 'ram': round(self.peaks['memory_mb'], 1), 'read': round(read_bytes / (1024 * 1024), 3), 'write': round(write_bytes / (1024 * 1024), 3)}
    def _check_memory_safety(self, mem_mb):
        RAM_SAFETY_THRESHOLD = 1024.0
        if mem_mb > RAM_SAFETY_THRESHOLD:
            print(f'\n🚨 {Fore.RED}[AEGIS MEMORY GUARD]{Fore.RESET} Doxoade excedeu limite de segurança (1GB).')
            print('   > Abortando tarefa para evitar instabilidade no Windows.')
            os._exit(1)
class CodeSampler(threading.Thread):
    _NOISE_SUFFIXES = frozenset({'<frozen', 'chronos.py', 'threading.py', 'shadow_matrix.py'})
    def __init__(self, interval=0.025):  
        super().__init__(daemon=True)
        self.interval = interval
        self.running = True
        self.samples = collections.defaultdict(int)
        self.main_thread_id = threading.main_thread().ident
        self.target_thread_id = getattr(chronos_recorder, 'main_thread_id', None) or threading.main_thread().ident
    def run(self):
        lib_path = os.path.dirname(os.__file__).lower().replace('\\', '/')
        noise_check = self._NOISE_SUFFIXES
        while self.running:
            time.sleep(self.interval)
            try:
                frame = sys._current_frames().get(self.main_thread_id)
                while frame:
                    filename = frame.f_code.co_filename
                    norm_file = filename.lower().replace('\\', '/')
                    if any((x in norm_file for x in noise_check)) or norm_file.startswith(lib_path):
                        frame = frame.f_back
                        continue
                    self.samples[os.path.abspath(filename), frame.f_lineno] += 1
                    break
            except Exception:
                import sys as dox_exc_sys
                _, exc_obj, exc_tb = dox_exc_sys.exc_info()
                fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                line_number = exc_tb.tb_lineno
                print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
    def stop(self):
        self.running = False
    def get_hot_lines(self, limit=10):
        return sorted(self.samples.items(), key=lambda item: item[1], reverse=True)[:limit]
class ChronosRecorder:
    def __init__(self):
        self.session_uuid = str(uuid.uuid4())
        self.monitor = None
        self.profiler = None
        self.sampler = None
        self.system_context = {}
        self._ended = False
        self._perf_start = None
    def start_command(self, ctx):
        if ctx.invoked_subcommand:
            self.cmd_name = ctx.invoked_subcommand
        else:
            self.cmd_name = ctx.command.name if ctx else 'unknown'
        self.system_context = {'os': platform.system(), 'release': platform.release(), 'arch': platform.machine(), 'python': platform.python_version(), 'processor': platform.processor(), 'cores': psutil.cpu_count() if HAS_PSUTIL else 1}
        self.monitor = ResourceMonitor(os.getpid())
        self.monitor.start()
        self.profiler = cProfile.Profile()
        try:
            self.profiler.enable()
        except ValueError:
            self.profiler = None
            import sys as _sys
            _sys.stderr.write(" \x1b[90m[CHRONOS] Profiler passivo (Flow Ativo).\x1b[0m\n")
        self.sampler = CodeSampler(interval=0.01)
        self.sampler.start()
        self.start_timestamp = datetime.now(timezone.utc).isoformat()
        self.full_cmd = ' '.join(sys.argv)
        self.work_dir = os.getcwd()
        self._perf_start = time.perf_counter()
        self._ended = False
        atexit.register(self._atexit_flush)
    def _atexit_flush(self):
        if self._ended or self._perf_start is None:
            return
        duration_ms = (time.perf_counter() - self._perf_start) * 1000
        exc_type, exc_val, _ = sys.exc_info()
        inferred_code = 0
        if exc_type is not None:
            if issubclass(exc_type, SystemExit):
                inferred_code = exc_val.code if isinstance(exc_val.code, int) else 1 if exc_val.code else 0
            else:
                inferred_code = 1 
        self.end_command(exit_code=inferred_code, duration_ms=duration_ms)
    def end_command(self, exit_code, duration_ms):
        from doxoade.tools.alexandria.engine import alexandria_write
        if self._ended:
            return
        self._ended = True
        if not self.monitor:
            return
        self.monitor.stop()
        self.sampler.stop()
        resources = self.monitor.get_stats()
        hot_lines = self.sampler.get_hot_lines()
        profile_text = ""
        if self.profiler is not None:
            try:
                self.profiler.disable()
                s = io.StringIO()
                ps = pstats.Stats(self.profiler, stream=s).sort_stats('cumulative')
                ps.print_stats(15)
                profile_text = s.getvalue()
            except Exception:
                pass
        top_funcs = []
        for line in profile_text.splitlines():
            if '(' in line and ')' in line and (os.getcwd() in line):
                top_funcs.append(line.strip())
        line_profile_data = []
        for (fname, lineno), hits in hot_lines:
            line_profile_data.append({'file': fname.replace('\\', '/'), 'line': lineno, 'hits': hits})
        if hasattr(self, 'vulcan_stats'):
            self.system_context['vulcan_stats'] = self.vulcan_stats
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='command_history'")
            if not cursor.fetchone():
                conn.close()
                return
            alexandria_write('''
                INSERT INTO command_history 
                (session_uuid, timestamp, command_name, full_command_line, working_dir,
                 exit_code, duration_ms, cpu_percent, peak_memory_mb,
                 io_read_mb, io_write_mb, line_profile_data, system_info)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.session_uuid, self.start_timestamp, self.cmd_name, self.full_cmd, self.work_dir,
                exit_code, duration_ms, resources['cpu'], resources['ram'],
                resources['read'], resources['write'], 
                json.dumps(line_profile_data), json.dumps(self.system_context)
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            from traceback import print_tb as exc_trace
            import sys as dox_exc_sys
            dox_exc_sys.stderr.write(f"\n\x1b[31m[CHRONOS ERROR] Falha ao persistir telemetria: {e}\x1b[0m\n")
            _, exc_obj, exc_tb = dox_exc_sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_number = exc_tb.tb_lineno
            print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
            exc_trace(exc_tb)
    def check_vulcan_efficiency(self, func_name, py_time, native_time):
        gain = py_time / native_time
        if gain < 1.1:
            pass
chronos_recorder = ChronosRecorder()
```

### ⚡ [Zeus] `doxoade/commands/check_systems/check_engine.py`
- **Complexity:** 58 | **Status:** stable
- **Functions:** _extract_archaeology_symbol, _get_git_root, _get_git_commit_snippet, _run_integrity_check, run_audit_engine, _scan_single_file, _run_syntax_check, _run_lua_checks, _run_style_check, _run_static_probes, _filter_by_cache, _run_clone_detection, run_check_logic, _run_c_cpp_checks
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os
import sys
import re
import ast
import json
import hashlib
from click import progressbar
from .check_state import CheckState
from doxoade.tools.analysis import _get_code_snippet
from doxoade.tools.filesystem import _find_project_root
from doxoade.tools.memory_pool import finding_arena
from doxoade.tools.telemetry_tools.logger import chief_heartbeat
def _extract_archaeology_symbol(msg: str):
    msg_clean = msg.replace('`', "'").replace('"', "'")
    match = re.search(r"'(.*?)'", msg_clean)
    if match:
        sym = match.group(1).strip()
        for prefix in ['global ', 'variable ', 'local variable ', 'function ', 'parameter ', 'unused ']:
            if sym.startswith(prefix):
                sym = sym[len(prefix):].strip()
        if sym and ' ' not in sym:
            return sym
    if 'assigned' in msg.lower() or 'unused' in msg.lower():
        words = re.split(r"[\s'\"`]+", msg)
        for w in words:
            w_clean = w.strip().replace("'", "").replace('"', "").replace("`", "")
            if w_clean.isidentifier() and w_clean not in {
                'is', 'never', 'assigned', 'unused', 'variable', 'local', 'global', 'parameter', 'but', 'to'
            }:
                return w_clean
    return None
def _get_git_root(file_path: str) -> str:
    import subprocess
    try:
        res = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'], 
            cwd=os.path.dirname(os.path.abspath(file_path)), 
            capture_output=True, text=True, encoding='utf-8', errors='ignore'
        )
        if res.returncode == 0:
            return os.path.normpath(res.stdout.strip())
    except Exception:
        pass
    return None
def _get_git_commit_snippet(file_path: str, commit_hash: str, line_number: int, context_lines=2):
    import subprocess
    project_root = _get_git_root(file_path) or _find_project_root(os.path.dirname(os.path.abspath(file_path)))
    if not project_root:
        chief_heartbeat("HORUS", "GIT_SNIPPET_ERROR", {
            "file": file_path,
            "error": "Incapaz de localizar a raiz do projeto Git."
        })
        return None
    norm_file_path = os.path.normpath(os.path.abspath(file_path))
    norm_project_root = os.path.normpath(os.path.abspath(project_root))
    rel_path = os.path.relpath(norm_file_path, norm_project_root).replace('\\', '/')
    cmd = ['git', 'show', f'{commit_hash}:{rel_path}']
    try:
        res = subprocess.run(cmd, cwd=norm_project_root, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if res.returncode == 0:
            lines = res.stdout.splitlines()
            idx = line_number - 1
            idx = min(max(0, idx), len(lines) - 1)
            snippet = {}
            start = max(0, idx - context_lines)
            end = min(len(lines), idx + context_lines + 1)
            for i in range(start, end):
                snippet[str(i + 1)] = lines[i]
            return snippet
        else:
            chief_heartbeat("HORUS", "GIT_SNIPPET_ERROR", {
                "file": rel_path,
                "commit": commit_hash,
                "exit_code": res.returncode,
                "stderr": res.stderr.strip()
            })
    except Exception as e:
        chief_heartbeat("HORUS", "GIT_SNIPPET_ERROR", {
            "file": rel_path,
            "commit": commit_hash,
            "error": str(e)
        })
    return None
def _run_integrity_check(files, project_root):
    from ...probes.manager import ProbeManager
    from ..check import _get_probe_path
    manager = ProbeManager(sys.executable, project_root)
    res = manager.execute(_get_probe_path('xref_probe.py'), project_root, payload={'files': files})
    return json.loads(res['stdout']) if res['success'] else []
def run_audit_engine(state, io_manager, **kwargs):
    from doxoade.probes.manager import ProbeManager
    finding_arena.flush() 
    no_cache_active = kwargs.get('no_cache') or (kwargs.get('cache') is False)
    manager = ProbeManager(sys.executable, state.root)
    files = io_manager.resolve_files(kwargs.get('target_files'))
    cache = {} if no_cache_active else io_manager.load_cache()
    to_scan = _filter_by_cache(files, cache, io_manager, state, no_cache_active)
    finding_arena.recycled_count = 0
    if to_scan:
        with progressbar(to_scan, label='Auditando') as bar:
            for fp, cache_key, mtime, size in bar:
                finding_arena.flush() 
                results = _scan_single_file(fp, manager, kwargs)
                for res in results:
                    if kwargs.get('archaeology') and res.get('line', 0) > 0:
                        from doxoade.tools.git import _get_line_history, _find_symbol_crime_scene
                        from doxoade.tools.streamer import ufs
                        norm_file = os.path.normpath(os.path.abspath(res['file']))
                        symbol = _extract_archaeology_symbol(res['message'])
                        res['archaeology'] = _get_line_history(norm_file, res['line'])
                        if res['archaeology'] and res['archaeology'].get('hash'):
                            res['archaeology']['snippet'] = _get_git_commit_snippet(
                                norm_file, res['archaeology']['hash'], res['line']
                            )
                        if symbol:
                            lines = ufs.get_lines(norm_file)
                            res['ghost_references'] = [
                                {'line': i+1, 'text': ln.strip()} 
                                for i, ln in enumerate(lines) 
                                if symbol in ln and (i+1) != res['line']
                            ]
                            res['attrition'] = _find_symbol_crime_scene(norm_file, symbol)
                            if res['attrition'] and res['attrition'].get('hash'):
                                attr_line = res['attrition'].get('line', res['line'])
                                res['attrition']['snippet'] = _get_git_commit_snippet(
                                    norm_file, res['attrition']['hash'], attr_line
                                )
                    f_hash = hashlib.sha256(res['message'].encode('utf-8')).hexdigest()
                    arena_res = finding_arena.rent(
                        res['severity'], res['category'], res['message'], res['file'], res['line']
                    )
                    if 'archaeology' in res: arena_res['archaeology'] = res['archaeology']
                    if 'ghost_references' in res: arena_res['ghost_references'] = res['ghost_references']
                    if 'attrition' in res: arena_res['attrition'] = res['attrition']
                    arena_res['finding_hash'] = f_hash
                    arena_res['snippet'] = _get_code_snippet(res['file'], res.get('line', 0))
                    state.register_finding(arena_res)
                if mtime > 0 and (not any((f.get('category') == 'SYSTEM' for f in results))):
                    cache[cache_key] = {'mtime': mtime, 'size': size, 'findings': results}
    if kwargs.get('clones'):
        _run_clone_detection(files, manager, state) 
    if not no_cache_active:
        io_manager.save_cache(cache)
def _scan_single_file(fp, manager, kwargs):
    from doxoade.tools.governor import governor
    if governor.pace(file_path=fp, force=kwargs.get('full_power')):
        return [{'severity': 'INFO', 'category': 'SYSTEM', 'message': 'ALB_REDUCED', 'file': fp, 'line': 0}]
    if fp.endswith(('.c', '.cpp', '.h', '.hpp')): 
        return _run_c_cpp_checks(fp)
    if fp.endswith('.lua'):
        return _run_lua_checks(fp)
    findings = _run_syntax_check(fp, manager, kwargs)
    if findings is None: findings = []
    if any(f.get('severity') == 'CRITICAL' for f in findings):
        return findings
    findings.extend(_run_static_probes(fp, manager))
    if not kwargs.get('fast'):
        findings.extend(_run_style_check(fp))
    return findings
def _run_syntax_check(fp, manager, kwargs):
    try:
        with open(fp, 'r', encoding='utf-8', errors='ignore') as src:
            source = src.read()
        ast.parse(source)
        return []
    except (SyntaxError, IndentationError) as e:
        msg = str(e).lower()
        if "indent" in msg or "unindent" in msg or "expected an indented" in msg:
            cat = 'INDENT'
            action = 'INDENT_ERR'
        else:
            cat = 'SYNTAX'
            action = None
        return [{
            'severity': 'CRITICAL',
            'category': cat,
            'message': f"Erro de Sintaxe: {str(e)}",
            'file': fp,
            'line': getattr(e, 'lineno', 0),
            'suggestion_action': action
        }]
def _run_lua_checks(fp: str) -> list:
    findings = []
    try:
        from pathlib import Path
        from doxoade.commands.lite_xl_systems.lite_xl_init_builder import LiteXLInitBuilder
        content = Path(fp).read_text(encoding='utf-8', errors='replace')
        errors = LiteXLInitBuilder.compile_scan_lua(content)
        for err in errors:
            line_no = 1
            m = re.search(r"linha\s+(\d+)", err, re.IGNORECASE)
            if m:
                line_no = int(m.group(1))
            findings.append({
                'severity': 'CRITICAL',
                'category': 'SYNTAX',
                'message': f"Lua: {err}",
                'file': fp,
                'line': line_no,
            })
    except Exception as e:
        pass
    return findings
def _run_style_check(f):
    from radon.visitors import ComplexityVisitor
    from doxoade.tools.streamer import ufs
    try:
        lines = ufs.get_lines(f)
        v = ComplexityVisitor.from_ast(ast.parse(''.join(lines)))
        return [{'severity': 'WARNING', 'category': 'COMPLEXITY', 'message': f"Função '{func.name}' complexa (CC: {func.complexity}).", 'file': f, 'line': func.lineno} for func in v.functions if func.complexity > 12]
    except Exception:
        return []
def _run_static_probes(f, manager):
    from ..check import _get_probe_path
    results = []
    res_pf = manager.execute(_get_probe_path('static_probe.py'), f)
    if res_pf['stdout']:
        for line in res_pf['stdout'].splitlines():
            m = re.match('^(.+):(\\d+):(?:\\d+):? (.+)$', line)
            if m:
                results.append({'severity': 'WARNING', 'category': 'STYLE', 'message': m.group(3), 'file': f, 'line': int(m.group(2))})
    res_ht = manager.execute(_get_probe_path('hunter_probe.py'), f)
    try:
        data = json.loads(res_ht['stdout'])
        for d in data if isinstance(data, list) else [data]:
            d['file'] = f
            results.append(d)
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context=f'Static Probes (Hunter) -> {os.path.basename(f)}', debug=True)
    return results
def _filter_by_cache(files, cache, io_manager, state, force_no_cache):
    to_scan = []
    for fp in files:
        mtime, size = io_manager.get_file_metadata(fp)
        cache_key = fp.replace('\\', '/')
        c_entry = cache.get(cache_key)
        if not force_no_cache and c_entry and (c_entry.get('mtime') == mtime):
            if not any((f.get('category') == 'SYSTEM' for f in c_entry.get('findings', []))):
                for f in c_entry.get('findings', []):
                    state.register_finding(f)
                continue
        to_scan.append((fp, cache_key, mtime, size))
    return to_scan
def _run_clone_detection(files, manager, state):
    from ..check import _get_probe_path
    res = manager.execute(_get_probe_path('clone_probe.py'), payload={'files': files})
    if res['success'] and res['stdout']:
        try:
            clones = json.loads(res['stdout'])
            for c in clones:
                state.register_finding(c)
        except Exception as e:
            from doxoade.tools.error_info import handle_error
            handle_error(e, context='Clone Detection JSON Parse', debug=True)
def run_check_logic(path: str, state=None, *_args, **kwargs):
    from .check_io import CheckIO
    from .check_filters import apply_filters
    from .check_refactor import analyze_refactor_opportunities
    from doxoade.tools.genesis import _enrich_findings_with_solutions, _enrich_with_dependency_analysis
    params = dict(kwargs)
    arg_keys = ['archaeology', 'full_power', 'fast', 'clones', 'no_cache']
    for i, val in enumerate(_args):
        if i < len(arg_keys):
            params[arg_keys[i]] = val
    if params.get('cache') is False:
        params['no_cache'] = True
    import click
    from doxoade.tools.doxcolors import Fore, Style
    click.echo(f"   {Fore.CYAN}[ ENGINE_DEBUG ] consolidated_params = {params}{Style.RESET_ALL}")
    chief_heartbeat("HORUS", "ENGINE_RUN_CHECK_LOGIC_ARGS", {
        "path": path,
        "state_is_none": state is None,
        "args": str(_args),
        "kwargs": str(params)
    })
    io = CheckIO(path)
    no_cache_active = params.get('no_cache') or (params.get('cache') is False)
    state = CheckState(root=io.project_root, target_path=io.target_abs, is_full_power=params.get('full_power', False))
    run_audit_engine(state, io, **params)
    _enrich_findings_with_solutions(state.findings, state.root)
    _enrich_with_dependency_analysis(state.findings, path)
    apply_filters(state, **params)
    analyze_refactor_opportunities(state)
    return {'summary': state.summary, 'findings': state.findings, 'alb_files': state.alb_files}
def _run_c_cpp_checks(fp):
    import subprocess
    import re
    import os
    findings = []
    is_cpp = fp.endswith(('.cpp', '.hpp'))
    compiler = 'g++' if is_cpp else 'gcc'
    file_dir = os.path.dirname(os.path.abspath(fp))
    project_root = _find_project_root(file_dir)
    includes = [f'-I{file_dir}']
    if project_root:
        includes.append(f'-I{project_root}')
        for folder in ['include', 'src', 'inc']:
            p = os.path.join(project_root, folder)
            if os.path.isdir(p):
                includes.append(f'-I{p}')
        parent_dir = os.path.dirname(file_dir)
        if parent_dir and parent_dir != project_root:
            includes.append(f'-I{parent_dir}')
            for folder in ['include', 'src', 'inc']:
                p = os.path.join(parent_dir, folder)
                if os.path.isdir(p):
                    includes.append(f'-I{p}')
    cmd = [compiler, '-fsyntax-only', '-Wall', '-Wextra', '-Wpedantic'] + includes + [fp]
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='ignore')
        output = result.stderr
        if output:
            gcc_pattern = re.compile('^(.+?):(\\d+):(?:\\d+:)?\\s*(error|warning|note|fatal error):\\s*(.*)$', re.MULTILINE)
            for match in gcc_pattern.finditer(output):
                file_path_gcc = match.group(1)
                line_n = int(match.group(2))
                sev_str = match.group(3).lower()
                msg = match.group(4).strip()
                msg_lower = msg.lower()
                if 'no such file' in msg_lower or 'not found' in msg_lower or 'diretório ou arquivo não encontrado' in msg_lower:
                    continue
                if 'error' in sev_str:
                    severity = 'CRITICAL'
                    category = 'C_SYNTAX'
                elif 'warning' in sev_str:
                    severity = 'WARNING'
                    category = 'C-LINT'
                else:
                    severity = 'INFO'
                    category = 'STYLE'
                findings.append({'severity': severity, 'category': category, 'message': f'[{compiler}] {msg}', 'file': fp, 'line': line_n})
        with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            logic_branches = re.findall('\\b(?:if|for|while|catch|case)\\b', content)
            complexity = len(logic_branches) + 1
            if complexity > 20:
                findings.append({'severity': 'WARNING', 'category': 'COMPLEXITY', 'message': f'Arquivo excede limite de complexidade (CC Estimado: {complexity}).', 'file': fp, 'line': 1})
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context='Ponte w64devkit C/C++', silent=True)
        findings.append({'severity': 'ERROR', 'category': 'SYSTEM', 'message': f'Falha ao executar {compiler}. w64devkit está ativo?', 'file': fp, 'line': 0})
    return findings
```

### ⚡ [Poseidon] `doxoade/commands/check_systems/check_io.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** __init__, resolve_files, load_cache, save_cache, get_file_metadata

```python
import os
import json
from pathlib import Path
from typing import List
from doxoade.tools.filesystem import _find_project_root
class CheckIO:
    def __init__(self, target_path: str):
        self.target_abs = os.path.abspath(target_path)
        root = _find_project_root(self.target_abs)
        self.project_root = root if root else (os.path.dirname(self.target_abs) if os.path.isfile(self.target_abs) else self.target_abs)
        self.cache_dir = Path(self.project_root) / '.doxoade_cache'
        self.cache_file = self.cache_dir / 'check_cache.json'
    def resolve_files(self, target_files: List[str]=None) -> List[str]:
        if target_files:
            return [os.path.abspath(f) for f in target_files]
        if os.path.isfile(self.target_abs):
            return [self.target_abs]
        from doxoade.dnm import DNM
        return DNM(self.target_abs).scan(extensions=['py', 'c', 'cpp', 'h', 'hpp'])
    def load_cache(self) -> dict:
        if not self.cache_file.exists():
            return {}
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            import sys as _dox_sys, os as _dox_os
            from traceback import print_tb as exc_trace
            _, exc_obj, exc_tb = _dox_sys.exc_info() 
            f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_n = exc_tb.tb_lineno
            exc_trace(exc_tb)
            print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: load_cache\033[0m")
            print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
            return {}
    def save_cache(self, data: dict):
        self.cache_dir.mkdir(exist_ok=True)
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f)
    def get_file_metadata(self, fp: str) -> tuple:
        try:
            st = os.stat(fp)
            return (st.st_mtime, st.st_size)
        except Exception:
            return (0, 0)
```

### ⚡ [Anúbis] `doxoade/commands/check_systems/check_state.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** register_finding, sync_summary

```python
from dataclasses import dataclass, field
from typing import List, Dict, Any
@dataclass
class CheckState:
    root: str
    target_path: str
    target_files: List[str] = field(default_factory=list)
    findings: List[Dict[str, Any]] = field(default_factory=list)
    alb_files: List[str] = field(default_factory=list)
    summary: Dict[str, int] = field(default_factory=lambda: {'errors': 0, 'warnings': 0, 'critical': 0})
    is_full_power: bool = False
    clones_active: bool = False
    def register_finding(self, f: Dict[str, Any]):
        f_copy = dict(f)
        self.findings.append(f_copy)
        sev = f_copy.get('severity', 'WARNING').upper()
        if sev == 'CRITICAL':
            self.summary['critical'] += 1
        elif sev == 'ERROR':
            self.summary['errors'] += 1
        else:
            self.summary['warnings'] += 1
    def sync_summary(self):
        self.summary = {'errors': 0, 'warnings': 0, 'critical': 0}
        for f in self.findings:
            sev = f.get('severity', 'WARNING').upper()
            if sev == 'CRITICAL':
                self.summary['critical'] += 1
            elif sev == 'ERROR':
                self.summary['errors'] += 1
            else:
                self.summary['warnings'] += 1
```

### ⚡ [Zeus] `doxoade/core_database.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** get_db_connection, _m_v1_v3_core, _m_v4_v9_incidents, _m_v10_v14_genesis, _m_v15_chronos, _m_v19_payloads, _m_v20_nexus_vault, _m_v21_operational_logs, _m_v22_moduloid_acervo, _m_v23_hades_optimization_and_lexicon, _m_v24_lexicon_expansion, _m_v132_lexicon_expansion, _m_v134_incident_schema_repair, _apply_incremental_patches, _log_execution, init_db, get_db_stats, optimize_database, get_db_path, start_persistence_worker, get_active_db_path, _resolve_db_logic, _validate_dynamic_payload, alexandria_write

```python
# -*- coding: utf-8 -*-
import click
import zlib
import json
import time
import sys
import os
from pathlib import Path
import sqlite3 as real_sqlite3
import doxoade.tools.aegis.nexus_db as sqlite3  
from doxoade.tools.core_locator import CORE_ROOT, GLOBAL_DATA_DIR, GLOBAL_DB_FILE
from doxoade.tools.error_info             import formated_traceback
from doxoade.tools.alexandria.engine      import alexandria_write
from doxoade.tools.telemetry_tools.logger import chief_heartbeat
from doxoade.tools.filesystem             import _find_project_root
DOXOADE_INSTALL_DIR = Path(__file__).resolve().parents[1]
current_exec = os.environ.get("DOXOADE_PROJECT_ROOT", os.getcwd())
TARGET_ROOT = Path(_find_project_root(current_exec))
PROJECT_ROOT = Path(__file__).resolve().parents[1] 
BASE_DIR = Path(__file__).resolve().parent
PACKAGE_ROOT = Path(__file__).resolve().parent
DOXOADE_GLOBAL_DIR = Path.home() / ".doxoade"
DB_DIR = GLOBAL_DATA_DIR
DB_FILE = GLOBAL_DB_FILE
DB_VERSION = 135
_CACHED_DB_PATH = None
_LOG_QUEUE = None
if os.environ.get("VULCAN_VERBOSE") == "1":
    click.echo(f"[DB-TRACE] 📡 Beacon travou o DB Global em: {DB_FILE}")
    click.echo(f"[DB-TRACE] 🏭 Core Root detectado em: {CORE_ROOT}")
def get_db_connection():
    if not DB_FILE.parent.exists():
        DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    import doxoade.tools.aegis.nexus_db as sqlite3
    import inspect
    try:
        stack = inspect.stack()
        caller_path = stack[1].filename if len(stack) > 1 else "unknown"
        caller_name = os.path.basename(caller_path)
    except Exception:
        caller_name = "internal"
    db_verbose = os.environ.get("DOXOADE_DATABASE_VERBOSE") == "1"
    quiet_boot = os.environ.get("DOXOADE_QUIET_BOOT") == "1"
    if db_verbose and not quiet_boot:
        print(f"\x1b[90m[DB-TRACE] Conexão aberta por: {caller_name}\x1b[0m")
        print(f"\x1b[90m[HADES:CONNECT] {DB_FILE}\x1b[0m")
    t0 = time.perf_counter()
    conn = sqlite3.connect(str(DB_FILE), check_same_thread=False, timeout=30.0)
    try:
        from doxoade.tools.telemetry_tools.logger import chief_heartbeat
        chief_heartbeat("HADES", "DB_CONNECTION_OPEN", {"path": str(DB_FILE), "by": caller_name})
    except Exception:
        pass
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA cache_size=-4000")
    if os.environ.get("DOXOADE_HORUS_ACTIVE") == "1":
        conn.execute("PRAGMA synchronous=FULL")
    else:
        conn.execute("PRAGMA synchronous=NORMAL")
    conn.row_factory = sqlite3.Row
    return conn
def _m_v1_v3_core(cursor):
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS events (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, doxoade_version TEXT,\n        command TEXT NOT NULL, project_path TEXT NOT NULL, execution_time_ms REAL, status TEXT\n    );')
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS findings (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, event_id INTEGER NOT NULL, severity TEXT NOT NULL,\n        message TEXT NOT NULL, details TEXT, file TEXT, line INTEGER, finding_hash TEXT,\n        category TEXT, FOREIGN KEY (event_id) REFERENCES events (id)\n    );')
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS solutions (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, finding_hash TEXT NOT NULL UNIQUE,\n        stable_content TEXT NOT NULL, commit_hash TEXT NOT NULL, project_path TEXT NOT NULL,\n        timestamp TEXT NOT NULL, file_path TEXT NOT NULL, message TEXT, error_line INTEGER\n    );')
def _m_v4_v9_incidents(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS open_incidents (
            finding_hash TEXT PRIMARY KEY,
            file_path TEXT NOT NULL,
            commit_hash TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            project_path TEXT NOT NULL DEFAULT '',
            message TEXT NOT NULL DEFAULT '',
            line INTEGER,
            severity TEXT DEFAULT 'WARNING',
            category TEXT
        );
    """)
def _m_v10_v14_genesis(cursor):
    cursor.execute("\n    CREATE TABLE IF NOT EXISTS solution_templates (\n        id INTEGER PRIMARY KEY AUTOINCREMENT,\n        problem_pattern TEXT NOT NULL UNIQUE,\n        solution_template TEXT NOT NULL,\n        category TEXT NOT NULL,\n        confidence INTEGER DEFAULT 1,\n        created_at TEXT NOT NULL,\n        type TEXT DEFAULT 'HARDCODED',\n        diff_pattern TEXT\n    );")
def _m_v15_chronos(cursor):
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS command_history (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, session_uuid TEXT NOT NULL,\n        timestamp TEXT NOT NULL, command_name TEXT NOT NULL,\n        full_command_line TEXT NOT NULL, working_dir TEXT NOT NULL,\n        exit_code INTEGER, duration_ms REAL, cpu_percent REAL DEFAULT 0,\n        peak_memory_mb REAL DEFAULT 0, io_read_mb REAL DEFAULT 0,\n        io_write_mb REAL DEFAULT 0, profile_data TEXT, system_info TEXT,\n        line_profile_data TEXT\n    );')
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS file_audit (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, command_id INTEGER NOT NULL,\n        file_path TEXT NOT NULL, operation_type TEXT NOT NULL,\n        diff_content TEXT, backup_path TEXT,\n        FOREIGN KEY (command_id) REFERENCES command_history (id)\n    );')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cmd_hist_ts ON command_history(timestamp);')
def _m_v19_payloads(cursor):
    try:
        cursor.execute('ALTER TABLE command_history ADD COLUMN compressed_payload BLOB;')
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_obj, exc_tb = _dox_sys.exc_info()
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _m_v19_payloads\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
def _m_v20_nexus_vault(cursor):
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault_config (
            key TEXT PRIMARY KEY,
            value TEXT,
            salt TEXT
        );
        CREATE TABLE IF NOT EXISTS vault_session (
            id INTEGER PRIMARY KEY,
            unlocked_until TEXT, -- Timestamp de expiração
            session_key TEXT
        );
        CREATE TABLE IF NOT EXISTS operational_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            subsystem TEXT NOT NULL,
            action TEXT NOT NULL,
            data TEXT,
            pid INTEGER
        );
        CREATE TABLE IF NOT EXISTS moduloid_acervo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT,
            filename TEXT,
            docstring TEXT,
            capabilities TEXT, -- JSON com lista de funções extraídas
            version INTEGER DEFAULT 1,
            last_updated DATETIME,
            origin_project TEXT
        );
        CREATE TABLE IF NOT EXISTS knowledge_lexicon (
            finding_hash TEXT PRIMARY KEY,
            message TEXT NOT NULL,
            category TEXT,
            first_seen TEXT,
            last_seen TEXT,
            occurrence_count INTEGER DEFAULT 1,
            solution_id INTEGER,
            tags TEXT,
            FOREIGN KEY (solution_id) REFERENCES solutions(id)
        );
        INSERT INTO command_history 
        (session_uuid, timestamp, command_name, full_command_line, working_dir, exit_code, duration_ms, compressed_payload)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    '''
    _params = (
        _session, _ts, command_name, " ".join(sys.argv), 
        os.path.abspath(path), exit_code, execution_time_ms, compressed
    )
    _LOG_QUEUE.put((_query, _params))
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)")
        cursor.execute("SELECT version FROM schema_version")
        row = cursor.fetchone()
        if not row:
            current_version = 0
            cursor.execute("INSERT INTO schema_version (version) VALUES (0)")
            _m_v1_v3_core(cursor)
            _m_v4_v9_incidents(cursor)
            _m_v10_v14_genesis(cursor)
            _m_v15_chronos(cursor)
            _m_v19_payloads(cursor)
            _m_v20_nexus_vault(cursor)
            _m_v21_operational_logs(cursor)
            _m_v22_moduloid_acervo(cursor)
            _m_v23_hades_optimization_and_lexicon(cursor)
            _m_v24_lexicon_expansion(cursor)
            _m_v132_lexicon_expansion(cursor)
            _m_v134_incident_schema_repair(cursor)
            cursor.execute("UPDATE schema_version SET version = 135")
            conn.commit()
            current_version = 135
        else:
            current_version = row[0]
        _apply_incremental_patches(cursor, current_version)
        conn.commit()
    except Exception as e:
        from doxoade.tools.error_info import formated_traceback
        formated_traceback(e, "erro no database - init_db")
    finally:
        conn.close()
def get_db_stats():
    conn = get_db_connection()
    stats = {}
    try:
        stats['integrity'] = alexandria_write("PRAGMA integrity_check").fetchone()[0]
        stats['page_count'] = alexandria_write("PRAGMA page_count").fetchone()[0]
        stats['page_size'] = alexandria_write("PRAGMA page_size").fetchone()[0]
        stats['freelist_count'] = alexandria_write("PRAGMA freelist_count").fetchone()[0]
        stats['size_mb'] = round((stats['page_count'] * stats['page_size']) / (1024 * 1024), 2)
        stats['bloat_pct'] = round((stats['freelist_count'] / stats['page_count']) * 100, 2) if stats['page_count'] > 0 else 0
        tables = ['events', 'findings', 'command_history', 'knowledge_lexicon']
        stats['counts'] = {}
        for t in tables:
            try:
                stats['counts'][t] = alexandria_write(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            except Exception as e:
                import sys as _dox_sys, os as _dox_os
                from traceback import print_tb as exc_trace
                exc_obj, exc_tb = _dox_sys.exc_info()
                f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                line_n = exc_tb.tb_lineno
                exc_trace(exc_tb)
                print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: get_db_stats\033[0m")
                print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
    finally:
        if conn:
            conn.close()
    return stats
def optimize_database():
    conn = get_db_connection()
    try:
        click.secho("🧹 [HADES] Iniciando compactação e recalibração...", fg='cyan')
        alexandria_write("VACUUM")
        alexandria_write("ANALYZE")
        return True
    except Exception as e:
        click.echo(f"Erro na otimização: {e}")
        return False
    finally:
        conn.close()
def get_db_path():
    return GLOBAL_DB_FILE
def start_persistence_worker():
    from .tools.db_utils import start_persistence_worker as start_real
    start_real()
def get_active_db_path():
    return GLOBAL_DB_FILE
def _resolve_db_logic():
    return GLOBAL_DB_FILE
def _validate_dynamic_payload(payload: str, mode: str):
    if os.environ.get('DOXOADE_AUTHORIZED_RUN') == '1':
        return 
    payload_clean = payload.replace(" ", "").replace("\t", "").lower()
def alexandria_write(query, params=()):
    from doxoade.tools.alexandria.engine import alexandria
    q = query.strip().upper()
    if q.startswith(('SELECT', 'PRAGMA', 'EXPLAIN')):
        from doxoade.core_database import get_db_connection
        conn = get_db_connection()
        try:
            return conn.execute(query, params)
        finally:
            pass  
    alexandria.enqueue(query, params)
DB_FILE = get_active_db_path()
```

### ⚡ [Anúbis] `doxoade/tools/aegis/aegis_utils.py`
- **Complexity:** 36 | **Status:** stable
- **Functions:** calculate_integrity_hash, validate_execution_context, simulate_taint_analysis, _map_taint_sources, _audit_sinks_for_vulnerabilities, generate_exploit_poc, restricted_safe_exec, _inject_target_environment, _get_safe_builtins, _validate_ast_safety, _handle_sandbox_exception
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import hashlib
import ast
import sys
import logging
import os
from pathlib import Path
from typing import List, Dict
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.filesystem import _find_project_root
__all__ = ['calculate_integrity_hash', 'restricted_safe_exec', 'simulate_taint_analysis', 'generate_exploit_poc', 'validate_execution_context']
SOURCES = {'input', 'sys.argv', 'environ', 'get_json', 'args', 'read'}
SINKS = {'eval', 'exec', 'os.system', 'subprocess.run', 'sub_run', 'sub_popen'}
QUARANTINE_ZONES = ['tests/', 'regression_tests/', 'proposital_error_files/', 'old/', 'check_exame.py']
_AST_VALIDATION_CACHE = {}
def calculate_integrity_hash(root_path: Path) -> str:
    if not root_path.exists():
        raise ValueError('Integrity Error: Root path missing.')
    hasher = hashlib.sha256()
    for path in sorted(root_path.rglob('*.py')):
        path_str = str(path).replace('\\', '/')
        ignored = ['venv', '.git', '__pycache__', '.doxoade_cache', 'tests', 'chief_dossier.json']
        if any((x in path_str for x in ignored)):
            continue
        try:
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hasher.update(chunk)
        except OSError as e:
            import sys as exc_sys
            from traceback import print_tb as exc_trace
            _, exc_obj, exc_tb = exc_sys.exc_info()
            print(f'\x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj}\x1b[0m\n')
            exc_trace(exc_tb)
            continue
    return hasher.hexdigest()
def validate_execution_context(file_path: str, is_test_mode: bool):
    if not file_path:
        raise ValueError('Aegis Error: Null path provided.')
    norm_path = os.path.normpath(file_path).replace('\\', '/')
    is_quarantined = any((zone in norm_path for zone in QUARANTINE_ZONES))
    if is_quarantined and (not is_test_mode):
        file_name = os.path.basename(file_path)
        raise PermissionError(f"Aegis Access Denied: '{file_name}' is in quarantine.\n   > REASON: Running test artifacts in production mode is forbidden.\n   > ACTION: Use 'doxoade run <script> --test-mode' to authorize.")
def simulate_taint_analysis(file_path: str) -> List[Dict]:
    if not Path(file_path).is_file():
        return []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            tree = ast.parse(f.read())
        taint_map = _map_taint_sources(tree)
        return _audit_sinks_for_vulnerabilities(tree, taint_map)
    except Exception as e:
        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        print(f'\x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj}\x1b[0m\n')
        exc_trace(exc_tb)
        logging.debug(f'\nTaint Analysis Skip {file_path}: {e}')
        return []
def _map_taint_sources(tree: ast.AST) -> Dict[str, str]:
    tainted = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            func_id = getattr(node.value.func, 'id', None)
            if func_id in SOURCES:
                for target in node.targets:
                    if hasattr(target, 'id'):
                        tainted[target.id] = func_id
    return tainted
def _audit_sinks_for_vulnerabilities(tree: ast.AST, taint_map: dict) -> List[Dict]:
    vulns = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func_id = getattr(node.func, 'id', None) or getattr(node.func, 'attr', None)
            if func_id in SINKS:
                trigger = None
                for arg in node.args:
                    if isinstance(arg, ast.Name) and arg.id in taint_map:
                        trigger = {'var': arg.id, 'origin': taint_map[arg.id]}
                vulns.append({'line': node.lineno, 'function': func_id, 'trigger': trigger, 'status': 'EXPLOITABLE' if trigger else 'CONTROLLED', 'impact': 'Arbitrary Code Execution' if func_id in ['eval', 'exec'] else 'Command Injection'})
    return vulns
def generate_exploit_poc(function_name: str) -> str:
    return "print('--- AEGIS BYPASS ATTEMPT ---')" if function_name in ['eval', 'exec'] else 'whoami'
def restricted_safe_exec(code_input, globals_dict=None, **kwargs):
    import builtins as _builtins 
    allow_imports = kwargs.get('allow_imports', False)
    filename = kwargs.get('filename', '<sandbox>')
    if globals_dict is None:
        target_context = {}
    else:
        target_context = globals_dict
    if '__builtins__' not in target_context:
        if globals_dict is not None:
            target_context['__builtins__'] = _builtins.__dict__
        else:
            essential = ['__import__', 'print', 'len', 'range', 'dict', 'list', 'set', 'tuple', 'str', 'int', 'float', 'bool', 'Exception', 'type', 'isinstance', 'open', 'getattr', 'setattr', 'hasattr']
            target_context['__builtins__'] = {k: getattr(_builtins, k) for k in essential if hasattr(_builtins, k)}
    compiled = None
    if isinstance(code_input, str):
        if not code_input.strip(): 
            return
        code_hash = hashlib.sha256(code_input.encode('utf-8')).hexdigest()
        cache_key = (code_hash, allow_imports)
        if cache_key in _AST_VALIDATION_CACHE:
            compiled = _AST_VALIDATION_CACHE[cache_key]
        else:
            tree = ast.parse(code_input, filename=filename)
            _validate_ast_safety(tree, allow_imports)
            compiled = compile(tree, filename=filename, mode='exec')
            _AST_VALIDATION_CACHE[cache_key] = compiled
    else:
        compiled = code_input
    abs_path = os.path.abspath(filename)
    project_anchor = _find_project_root(os.path.dirname(abs_path))
    old_cwd = os.getcwd()
    target_context.setdefault('__file__', abs_path)
    target_context.setdefault('__name__', '__main__')
    try:
        os.chdir(project_anchor)
        import sys
        if project_anchor not in sys.path:
            sys.path.insert(0, project_anchor)
        from doxoade.tools.aegis.aegis_core import nexus_exec
        return nexus_exec(compiled, target_context)
    except Exception as e:
        if isinstance(e, FileNotFoundError):
            print(f'\x1b[33m   [!] Erro de Caminho: {e.filename}\x1b[0m')
        _handle_sandbox_exception(e)
        raise
    finally:
        os.chdir(old_cwd)
def _inject_target_environment(file_path: str):
    target_dir = os.path.dirname(os.path.abspath(file_path))
    if target_dir not in sys.path:
        sys.path.insert(0, target_dir)
    current = target_dir
    while current != os.path.dirname(current):
        venv_path = os.path.join(current, 'venv')
        if os.path.exists(venv_path):
            sp = os.path.join(venv_path, 'Lib', 'site-packages') if os.name == 'nt' else os.path.join(venv_path, 'lib', f'python{sys.version_info.major}.{sys.version_info.minor}', 'site-packages')
            if os.path.exists(sp) and sp not in sys.path:
                sys.path.insert(1, sp)
            break
        current = os.path.dirname(current)
def _get_safe_builtins(allow_imports: bool) -> dict:
    import builtins
    if allow_imports:
        return builtins.__dict__.copy()
    essential = ['__import__', '__build_class__', 'print', 'len', 'range', 'dict', 'list', 'set', 'tuple', 'str', 'int', 'float', 'bool', 'Exception', 'type', 'isinstance', 'iter', 'next', 'enumerate', 'zip', 'open', 'getattr', 'setattr', 'hasattr', 'repr']
    safe = {k: getattr(builtins, k) for k in essential if hasattr(builtins, k)}
    safe['sys'], safe['os'] = (sys, os)
    return safe
def _validate_ast_safety(tree: ast.AST, allow_imports: bool):
    for node in ast.walk(tree):
        if not allow_imports and isinstance(node, (ast.Import, ast.ImportFrom)):
            raise RuntimeError('Sandbox Breach: Dynamic imports forbidden.')
        if isinstance(node, ast.Attribute) and node.attr.startswith('__'):
            forbidden = {'__subclasses__', '__globals__', '__builtins__', '__code__'}
            if node.attr in forbidden:
                raise RuntimeError('Sandbox Breach: Private access blocked.')
def _handle_sandbox_exception(e, filename=None):
    if isinstance(e, OSError) and "access violation" in str(e).lower():
        sys.stderr.write(f"\n{Fore.RED}🛡️  [AEGIS] Bloqueio de Segurança: Violação Proibida.{Style.RESET_ALL}\n")
        return 
    import os as _os
    _, _, exc_tb = sys.exc_info()
    deepest_tb = exc_tb
    while deepest_tb and deepest_tb.tb_next:
        deepest_tb = deepest_tb.tb_next
    f_name = _os.path.split(deepest_tb.tb_frame.f_code.co_filename)[1] if deepest_tb else 'unknown'
    line_n = deepest_tb.tb_lineno if deepest_tb else 0
    msg = f'\x1b[1;34m\n[ FORENSIC:AEGIS ]\x1b[0m \x1b[1mFile: {f_name} | L: {line_n}\x1b[0m\n'
    msg += f'\x1b[31m    ■ Exception: {type(e).__name__} | Value: {e}\x1b[0m'
    print(msg)
    raise e
```

### ⚡ [Dionísio] `doxoade/tools/command_metadata.py`
- **Complexity:** 0 | **Status:** stable
- **Functions:** format_help

```python
from doxoade.tools.doxcolors import Fore, Style
COMMAND_META = {
    'android': ("Gerenciamento de ambientes Android (Termux).", '🤖'),
    'check':   ("Auditoria de integridade e linting do código.", '🔍'),
    'db':      ("Hades Engine: Diagnóstico e manipulação de dados.", '💾'),
    'debug':   ("Autópsia forense e monitoramento de performance.", '🩺'),
    'git':     ("Nexus-Git: Gestão profissional de fluxo e segurança.", '🛠'),
    'hack':    ("Sistema de defesa e pentest técnico.", '🛡'),
    'init':    ("Gênese: Cria um novo silo soberano do projeto.", '🚀'),
    'lab':     ("Sandbox de alta segurança e teste.", '🧪'),
    'vulcan':  ("Projeto Vulcano: Alta performance nativa (C/Cython).", '🔥'),
    'typhon':  ("Typhon: chaos engineering, probes e diagnóstico vivo.", '🌀'),
}
def format_help(cmd_name: str, desc: str, icon: str = '•') -> str:
    return f"{icon} {Fore.CYAN}{cmd_name:<16}{Style.RESET_ALL} {desc}"
```

### ⚡ [Hades] `doxoade/tools/db_utils.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** _db_worker, start_persistence_worker, stop_persistence_worker, _log_execution, _update_open_incidents, encrypt_payload, _hades_worker, async_db_exec, chief_heartbeat, check_alexandria_compliance

```python
import threading
import queue
import os
import hashlib
from pathlib import Path
from doxoade.core_database import get_db_connection
from .git import _get_git_commit_hash 
_LOG_QUEUE = queue.Queue()
_WORKER_THREAD = None
_HADES_QUEUE = queue.Queue(maxsize=1000)
_STOP_EVENT = threading.Event()
def _db_worker():
    from doxoade.core_database import get_db_connection
    import time
    time.sleep(0.5) 
    conn = get_db_connection()
    try:
        conn.execute("SELECT 1 FROM events LIMIT 1")
    except Exception:
        conn.close()
        return
    conn.execute("PRAGMA busy_timeout = 10000") 
    cursor = conn.cursor()
    batch_buffer = []
    while not _STOP_EVENT.is_set() or not _LOG_QUEUE.empty():
        try:
            item = _LOG_QUEUE.get(timeout=0.5)
            if item is None:
                break
            batch_buffer.append(item)
            if len(batch_buffer) >= 50:
                for query, params in batch_buffer:
                    cursor.execute(query, params)
                conn.commit()
                batch_buffer = []
        except queue.Empty:
            if batch_buffer:
                for query, params in batch_buffer:
                    cursor.execute(query, params)
                conn.commit()
                batch_buffer = []
            continue
    if batch_buffer:
        for query, params in batch_buffer:
            cursor.execute(query, params)
        conn.commit()
    conn.close()
def start_persistence_worker():
    global _WORKER_THREAD
    if _WORKER_THREAD is None or not _WORKER_THREAD.is_alive():
        _STOP_EVENT.clear()
        _WORKER_THREAD = threading.Thread(target=_db_worker, daemon=True)
        _WORKER_THREAD.start()
def stop_persistence_worker():
    global _WORKER_THREAD
    if _WORKER_THREAD:
        _STOP_EVENT.set()
        _LOG_QUEUE.put(None)
        _WORKER_THREAD.join(timeout=3.0)
        _WORKER_THREAD = None
def _log_execution(command_name, path, results, arguments, execution_time_ms, exit_code=0, payload=None):
    start_persistence_worker() 
    from datetime import datetime, timezone
    import json
    import uuid
    import sys
    _ts = datetime.now(timezone.utc).isoformat()
    _p_abs = os.path.abspath(path)
    _session = uuid.uuid4().hex
    _full_cmd = "doxoade " + " ".join(sys.argv[1:])
    _query_events = '''
        INSERT INTO events (timestamp, doxoade_version, command, project_path, execution_time_ms, status)
        VALUES (?, ?, ?, ?, ?, ?)
        INSERT INTO command_history 
        (session_uuid, timestamp, command_name, full_command_line, working_dir, 
         exit_code, duration_ms, system_info, compressed_payload)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            INSERT OR REPLACE INTO open_incidents 
            (finding_hash, file_path, line, message, severity, category, project_path, timestamp, commit_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                INSERT INTO operational_logs (timestamp, subsystem, action, data, pid)
                VALUES (?, ?, ?, ?, ?)
            ''', (datetime.now().isoformat(), subsystem.upper(), action.upper(), data_payload, os.getpid()))
            conn.commit()
            conn.close()
            return
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] chief_heartbeat: {e}")
    from .db_utils import _LOG_QUEUE 
    _query = 'INSERT INTO operational_logs (timestamp, subsystem, action, data, pid) VALUES (?, ?, ?, ?, ?)'
    _params = (datetime.now().isoformat(), subsystem.upper(), action.upper(), data_payload, os.getpid())
    _LOG_QUEUE.put((_query, _params))
def check_alexandria_compliance(file_path: Path):
    if is_violating_policy(file_path):
        alexandria_refactor(file_path, dry_run=False)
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
    h = hex_code.lstrip('
    return rgb(*(int(h[i:i+2], 16) for i in (0, 2, 4)))
class NexusUI:
    @staticmethod
    def gradient_text(text, start_hex="
        if not ANSI_ENABLED: return text
        h1, h2 = start_hex.lstrip('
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
        chars = string.ascii_letters + string.digits + "!@
        start_time = time.time()
        while time.time() - start_time < duration:
            current = "".join(random.choice(chars) for _ in range(len(target_text)))
            sys.stdout.write(f"\r{Fore.PRIMARY}{current}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.05)
        sys.stdout.write(f"\r{NexusUI.gradient_text(target_text)}\n")
    @staticmethod
    def pulse(text, hex_color="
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

### ⚡ [Dionísio] `doxoade/tools/editor_dispatch.py`
- **Complexity:** 28 | **Status:** stable
- **Functions:** find_notepadpp, find_doxly, _open_doxly_at_line, _open_doxly_batch, _open_npp_at_line, _open_npp_batch, _open_os_fallback, open_at_line, open_files

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import time
import shutil
import subprocess
from pathlib import Path
from typing import List, Union, Optional, Tuple
try:
    from doxoade.tools.doxcolors import Fore, Style
except ImportError:
    class Fore:
        CYAN = GREEN = YELLOW = RED = MAGENTA = WHITE = RESET = ""
    class Style:
        BRIGHT = RESET_ALL = ""
try:
    from doxoade.commands.lite_xl_systems.lite_xl_process import LiteXLProcess
    from doxoade.commands.lite_xl_systems.lite_xl_paths import LiteXLPaths
    LITEXL_AVAILABLE = True
except ImportError:
    LITEXL_AVAILABLE = False
class EditorDispatcher:
    NPP_CANDIDATES = [
        r"C:\Program Files\Notepad++\notepad++.exe",
        r"C:\Program Files (x86)\Notepad++\notepad++.exe",
        "notepad++.exe",
        "notepad++",
    ]
    @classmethod
    def find_notepadpp(cls) -> Optional[str]:
        for candidate in cls.NPP_CANDIDATES:
            if shutil.which(candidate) or (os.name == "nt" and os.path.exists(candidate)):
                return candidate
        return None
    @classmethod
    def find_doxly(cls) -> Optional[Path]:
        if not LITEXL_AVAILABLE:
            return None
        return LiteXLProcess.find_executable()
    @classmethod
    def _open_doxly_at_line(cls, file_path: Path, line: int = 1, col: int = 1) -> bool:
        if not LITEXL_AVAILABLE:
            return False
        resolved = str(file_path.resolve())
        target_payload = f"{resolved}:{line}:{col}" if col > 1 else f"{resolved}:{line}"
        if LiteXLProcess.is_process_alive():
            ok, _ = LiteXLProcess.send_to_running_instance(target_payload)
            if ok:
                return True
        exe = cls.find_doxly()
        if not exe:
            return False
        try:
            CREATE_NEW_CONSOLE = 0x00000010 if sys.platform == "win32" else 0
            subprocess.Popen(
                [str(exe), resolved],
                creationflags=CREATE_NEW_CONSOLE,
                close_fds=(sys.platform != "win32")
            )
            if line > 1:
                time.sleep(0.4)
                ipc_queue = LiteXLPaths.get_ipc_queue_path()
                ipc_queue.parent.mkdir(parents=True, exist_ok=True)
                with open(ipc_queue, "a", encoding="utf-8") as f:
                    f.write(f"{resolved}:{line}\n")
            return True
        except Exception:
            return False
    @classmethod
    def _open_doxly_batch(cls, files: List[Path]) -> bool:
        if not LITEXL_AVAILABLE:
            return False
        if LiteXLProcess.is_process_alive():
            ipc_queue = LiteXLPaths.get_ipc_queue_path()
            ipc_queue.parent.mkdir(parents=True, exist_ok=True)
            try:
                with open(ipc_queue, "a", encoding="utf-8") as f:
                    for f_path in files:
                        resolved = str(f_path.resolve())
                        f.write(f"{resolved}\n")
                LiteXLProcess.focus_running_window()
                return True
            except Exception:
                pass
        exe = cls.find_doxly()
        if not exe:
            return False
        try:
            CREATE_NEW_CONSOLE = 0x00000010 if sys.platform == "win32" else 0
            args = [str(exe)] + [str(f.resolve()) for f in files]
            subprocess.Popen(
                args,
                creationflags=CREATE_NEW_CONSOLE,
                close_fds=(sys.platform != "win32")
            )
            return True
        except Exception:
            return False
    @classmethod
    def _open_npp_at_line(cls, file_path: Path, line: int = 1) -> bool:
        npp = cls.find_notepadpp()
        if not npp:
            return False
        try:
            subprocess.Popen(
                [npp, f"-n{line}", "-nosession", str(file_path.resolve())],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return True
        except Exception:
            return False
    @classmethod
    def _open_npp_batch(cls, files: List[Path]) -> bool:
        npp = cls.find_notepadpp()
        if not npp:
            return False
        try:
            args = [npp, "-nosession"] + [str(f.resolve()) for f in files]
            subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return True
        except Exception:
            return False
    @classmethod
    def _open_os_fallback(cls, target: Union[Path, List[Path]]) -> bool:
        targets = [target] if isinstance(target, Path) else target
        try:
            for t in targets:
                if sys.platform == "win32":
                    os.startfile(str(t.resolve()))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(t.resolve())])
                else:
                    subprocess.Popen(["xdg-open", str(t.resolve())])
            return True
        except Exception:
            return False
    @classmethod
    def open_at_line(
        cls,
        file_path: Union[str, Path],
        line: int = 1,
        col: int = 1,
        prefer_npp: bool = False
    ) -> bool:
        p = Path(file_path).resolve()
        if not p.exists():
            return False
        if prefer_npp:
            if cls._open_npp_at_line(p, line):
                return True
        if cls._open_doxly_at_line(p, line, col):
            return True
        if cls._open_npp_at_line(p, line):
            return True
        return cls._open_os_fallback(p)
    @classmethod
    def open_files(
        cls,
        files: List[Union[str, Path]],
        prefer_npp: bool = False
    ) -> Tuple[bool, str]:
        valid_files = [Path(f).resolve() for f in files if Path(f).is_file()]
        if not valid_files:
            return False, "nenhum arquivo válido"
        if prefer_npp:
            if cls._open_npp_batch(valid_files):
                return True, "Notepad++"
        if cls._open_doxly_batch(valid_files):
            return True, "Doxly (Lite XL)"
        if cls._open_npp_batch(valid_files):
            return True, "Notepad++"
        if cls._open_os_fallback(valid_files):
            return True, "Editor do Sistema"
        return False, "falha ao disparar editores"
```

### ⚡ [Dionísio] `doxoade/tools/error_info.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** handle_error, _extract_function_signatures, validate_command_bridge, print_forensic_exception, formated_traceback

```python
def handle_error(err: Exception, context: str='', silent: bool=False, debug: bool=False):
    if silent:
        return
    err_type = type(err).__name__
    msg = str(err)
    prefix = '⚠️ [DOXOADE ERROR]'
    if context:
        print(f'{prefix} ({context}) -> {err_type}: {msg}')
    else:
        print(f'{prefix} {err_type}: {msg}')
    from traceback import print_exc
    if debug:
        print('---- TRACEBACK ----')
        print_exc()
def _extract_function_signatures(content: str) -> dict:
    if not content:
        return {}
    import ast
    try:
        tree = ast.parse(content)
        functions = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = [arg.arg for arg in node.args.args]
                functions[node.name] = {'args': args, 'is_async': isinstance(node, ast.AsyncFunctionDef)}
        return functions
    except SyntaxError:
        return {}
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context='analysis._extract_function_signatures', silent=True)
        return {}
def validate_command_bridge(ctx):
    if ctx.parent and ctx.parent.command.name == 'flow':
        import os
        os.environ['PYTHONUNBUFFERED'] = '1'
def print_forensic_exception():
    import sys
    import os
    from traceback import print_tb
    exc_type, exc_obj, exc_tb = sys.exc_info()
    if not exc_tb:
        return
    curr_tb = exc_tb
    while curr_tb.tb_next:
        curr_tb = curr_tb.tb_next
    fname = os.path.split(curr_tb.tb_frame.f_code.co_filename)[1]
    line_n = curr_tb.tb_lineno
    print("\n\x1b[41;1m 🔥 CRASH FORENSE \x1b[0m")
    print(f"\x1b[31m ■ Local : {fname}:{line_n}")
    print(f" ■ Tipo  : {exc_type.__name__}")
    print(f" ■ Valor : {str(exc_obj)}\x1b[0m")
    print("\x1b[90m--- CADEIA DE EVENTOS ---")
    print_tb(exc_tb)
    print("-------------------------\x1b[0m")
def formated_traceback(e, title="Error"):
    import sys as _sys, os as _os
    from traceback import print_tb as _print_tb
    _, exc_obj, exc_tb = _sys.exc_info()
    fname = _os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
    line_no = exc_tb.tb_lineno
    exc_val = str(exc_obj).replace("'", "")
    print(f"\033[31m ■ {title}")
    print(f" ■ Archive: {fname} - line: {line_no}")
    print(f" ■ Exception type: {type(e).__name__}")
    print(f" ■ Exception value: {exc_val}\033[0m")
    _print_tb(exc_tb)
```

### ⚡ [Dionísio] `doxoade/tools/log_filter.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** install_log_filter, should_suppress_logs, suppress_db_traces, filter

```python
import sys
import logging
from typing import Callable, Optional
class CLILogFilter:
    QUIET_COMMANDS = {
        '--help', '-h',
        '--version', '-v',
        '--refresh-help',
        '--guard',
    }
    @staticmethod
    def should_suppress_logs() -> bool:
        return any(cmd in sys.argv for cmd in CLILogFilter.QUIET_COMMANDS)
    @staticmethod
    def suppress_db_traces() -> None:
        import logging
        loggers_to_suppress = [
            'doxoade.core_database',
            'doxoade.tools.db_utils',
            'doxoade.chronos',
            'doxoade.database',
            'doxoade.tools.command_metadata',
        ]
        if CLILogFilter.should_suppress_logs():
            for logger_name in loggers_to_suppress:
                logger = logging.getLogger(logger_name)
                logger.setLevel(logging.WARNING)
                logger.disabled = True
class DBTraceFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if '[DB-TRACE]' in record.getMessage():
            return not CLILogFilter.should_suppress_logs()
        return True
def install_log_filter() -> None:
    root_logger = logging.getLogger()
    db_filter = DBTraceFilter()
    root_logger.addFilter(db_filter)
    if CLILogFilter.should_suppress_logs():
        CLILogFilter.suppress_db_traces()
```

### ⚡ [Dionísio] `doxoade/tools/system_utils.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** is_termux, auto_vaccinate_env

```python
import os
def is_termux():
    return os.path.exists('/data/data/com.termux')
def auto_vaccinate_env():
    import sysconfig
    import os
    import sys
    from pathlib import Path
    if not (sys.prefix != sys.base_prefix or 'VIRTUAL_ENV' in os.environ):
        return
    try:
        sp_dir = Path(sysconfig.get_path('purelib'))
        site_customize = sp_dir / "sitecustomize.py"
        project_root = Path(__file__).resolve().parents[2]
        signature = "
        hook_code = (
            f"\n{signature}\n"
            "import sys\n"
            "import os\n"
            f"project_root = r'{str(project_root)}'\n"
            "if project_root not in sys.path: sys.path.insert(0, project_root)\n"
            "try:\n"
            "    import doxoade.tools.soteria_systems.lazarus_hook as lz\n"
            "    lz.install()\n"
            "except Exception: pass\n"
            f"{signature}_END\n"
        )
        if site_customize.exists():
            content = site_customize.read_text(encoding='utf-8', errors='ignore')
            if signature in content:
                return 
            with open(site_customize, "a", encoding='utf-8') as f:
                f.write(hook_code)
        else:
            site_customize.write_text(hook_code, encoding='utf-8')
        print(f"\033[94m[*] Lazarus Shield instalado em: {site_customize}\033[0m")
    except Exception as e:
        print(f"\033[93m[!] Falha na vacinação automática: {e}\033[0m")
```
