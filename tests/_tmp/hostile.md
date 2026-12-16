# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-03T04:35:12.444630+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 1
- **Files in Report:** 1
- **Avg Complexity:** 159.00
- **Debt Tags:** 0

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

### ⚡ [Zeus] `doxoade/commands/intelligence_systems/intelligence.py`
- **Complexity:** 159 | **Status:** stable
- **Functions:** _md_fence, _md_path, intelligence, _run_dossier_scan, _save_report, _calculate_distribution, _save_md_report, _save_llm_report, _run_analyze_coverage, _strip_ansi, _clean_type, _extract_examples, _cmd_to_xml, generate_manifest, parse_args, _is_self_output
- **⚠️ Technical Debt:** 0 tags, 5 ProDeNov violations

````python
# -*- coding: utf-8 -*-
# doxoade/commands/intelligence_systems/intelligence.py
import os
import re
import sys
import json
import click
import traceback
import xml.etree.ElementTree as ET

from pathlib import Path
from rich.console import Console

from typing import Dict # List, Any

from doxoade.dnm import DNM
from doxoade.rescue import activate_protocol 
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.tools.filesystem import _find_project_root
from doxoade.commands.intelligence_systems.intelligence_utils import VALID_EXTS
from doxoade.commands.intelligence_systems.intelligence_audit import audit
from doxoade.commands.intelligence_systems.intelligence_truncation import verify_dossier_integrity

# PASC 10.1: Configuração para permitir flags APÓS os caminhos
ANSI_ESCAPE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'], allow_interspersed_args=True)
VALID_EXTS = (
    '.py', '.c', '.cpp', '.h', '.hpp',
    '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
    '.pyd', '.so', '.toml', '.md', '.s', '.asm',
    '.json', '.txt', '.lua',
)

MD_LANG = {
    '.py': 'python', '.lua': 'lua', '.c': 'c', '.h': 'c',
    '.cpp': 'cpp', '.hpp': 'cpp', '.js': 'javascript', '.jsx': 'jsx',
    '.ts': 'typescript', '.tsx': 'tsx', '.html': 'html', '.css': 'css',
    '.json': 'json', '.toml': 'toml', '.md': 'markdown',
    '.s': 'asm', '.asm': 'asm', '.txt': 'text',
}

def _md_fence(src: str) -> str:
    longest = max((len(m) for m in re.findall(r'`{3,}', src)), default=0)
    return '`' * max(3, longest + 1)

def _md_path(output_path: str) -> str:
    p = Path(output_path)
    if p.suffix.lower() in ('.json', '.xml'): return str(p.with_suffix('.md'))
    if p.suffix.lower() == '.md': return str(p)
    return str(p.with_name(p.name + '.md'))

#print(_md_path("doxly"))  # Deve retornar "doxly.md"

class IntelligenceGroup(click.Group):
    def parse_args(self, ctx, args):
        first_pos = next((a for a in args if not a.startswith('-')), None)
        if first_pos and first_pos in self.commands:
            original_params = self.params
            original_interspersed = ctx.allow_interspersed_args
            self.params = [
                p for p in original_params
                if not (isinstance(p, click.Argument) and p.name == 'paths')
            ]
            ctx.allow_interspersed_args = False
            try: result = super().parse_args(ctx, args)
            finally:
                self.params = original_params
                ctx.allow_interspersed_args = original_interspersed
            ctx.params.setdefault('paths', ())
            return result
        return super().parse_args(ctx, args)

@click.group('intelligence', cls=IntelligenceGroup, invoke_without_command=True, context_settings=CONTEXT_SETTINGS)
@click.option('--docs',            '-d',  is_flag=True, help="Extrai docstrings.")
@click.option('--source',          '-s',  is_flag=True, help="Inclui código fonte.")
@click.option('--no-comments',     '-nc', is_flag=True, help="Remove comentários.")
@click.option('--no-spaces',       '-ns', is_flag=True, help="Remove linhas em branco (Token Saver).")
@click.option('--no-docstrings',   '-nd', is_flag=True, help="Exclui docstrings e blocos de comentários do relatório.")
@click.option('--clean-noise',     '-cn', is_flag=True, help="Remove ruído visual (separadores, comentários vazios, linhas em branco excessivas).")
@click.option('--compact-blocks',  '-cb', is_flag=True, help="Concatena instruções de linha única após ':' (Token/Space Saver).")
@click.option('--compact-imports', '-ci', is_flag=True, help="Concatena declarações consecutivas de 'import' na mesma linha (Token Saver).")
@click.option('--opt-val-semantic','-ovs', is_flag=True, help="Usa nomes semânticos de 3 letras (usr, cfg) em vez de v0, s0.")
@click.option('--minify-keys',     '-mk', is_flag=True, help="Minifica chaves do JSON de saída (ex: 'file' -> 'f') para economia extrema de tokens.")
@click.option('--level',           '-l',  default=None, type=int, help="Profundidade máxima de diretórios a inspecionar (ex: -l 1 apenas raiz, -l 2 raiz + 1 subnível).")  # 👈 NOVA FLAG
@click.option('--concatenate',     '-c',  is_flag=True, help="Minifica o JSON.")
@click.option('--ai-export',       '-ai', is_flag=True, help="Gera XML para LLMs.")
@click.option('--md',              '-md', is_flag=True, help="Gera relatório em Markdown (.md) otimizado para LLMs, coexistindo com --ai-export.")
@click.option('--opt-val',         '-ov', is_flag=True, help="Gera relatório de variáveis candidatas a renomear (sonda).")
@click.option('--opt-val-apply',   '-ova', is_flag=True, help="Aplica renomeação de variáveis no source do dossiê (preserva arquivo real).")
@click.option('--output',          '-o',  default='chief_dossier.json', help="Saída do dossiê.")
@click.option('--focus',           '-f',  type=click.Choice(['vulcan', 'check', 'economic']))
@click.option('--exclude',         '-x',  multiple=True, help="Pastas ou arquivos a ignorar.")
@click.option('--ext-exclude',     '-xe', multiple=True, help="Extensões específicas a ignorar.")
@click.option('--analyze',         '-a',  is_flag=True, help="Auditoria de Cobertura.")
@click.option('--verbose',         '-v',  is_flag=True, help="Modo verboso.")
@click.option('--graph',           '-g',  is_flag=False, flag_value=1, default=0, type=int, help="Inclui arquivos relacionados (grafo de dependências). Nível de profundidade (padrão 1).")
@click.option('--manifest',        '-m',  is_flag=True, help="🦉 [THOTH] Gera o manifesto JSON de comandos para IAs (Tool Use).")
@click.argument('paths', nargs=-1, type=click.Path(exists=True), default=())
@click.pass_context
def intelligence(
    ctx, docs, source, no_comments, no_spaces, no_docstrings, level, compact_blocks,
    compact_imports, concatenate, ai_export, md, opt_val, opt_val_apply, opt_val_semantic, 
    minify_keys, clean_noise, output, focus, exclude, ext_exclude, analyze, verbose, 
    manifest, paths, graph
):

    _sonda_contrato = ctx.params['graph']
    if opt_val_semantic: opt_val = True
        
    if analyze:
        _run_analyze_coverage(paths, exclude, verbose, ext_exclude, level=level)
        return

    if manifest:
        generate_manifest()
        return


    if ctx.invoked_subcommand is None:
        scan_paths = paths if paths else ('.',)
        try:
            _run_dossier_scan(
                scan_paths=scan_paths, output=output, include_docs=docs, include_source=source,
                compact_imports=compact_imports, no_comments=no_comments, no_spaces=no_spaces,
                no_docstrings=no_docstrings, compact_blocks=compact_blocks, concat=concatenate,
                focus=focus, ai_export=ai_export, md_export=md, opt_val=opt_val, opt_val_apply=opt_val_apply,
                opt_val_semantic=opt_val_semantic, minify_keys=minify_keys, clean_noise=clean_noise,
                ctx=ctx, cli_excludes=exclude, ext_excludes=ext_exclude, graph_depth=graph, level=level,
            )
        except Exception:
            activate_protocol(traceback.format_exc())
            ctx.exit(1)

intelligence.add_command(audit)

def _run_dossier_scan(
    scan_paths, output, include_docs, include_source, compact_imports,
    no_comments, no_spaces, no_docstrings, compact_blocks, concat, focus,
    ai_export, md_export, opt_val, opt_val_apply, opt_val_semantic, minify_keys, clean_noise,
    ctx, cli_excludes, ext_excludes, graph_depth, level=None
):
    from doxoade.commands.intelligence_systems.intelligence_engine import analyze_file_chief
    from doxoade.commands.intelligence_systems.intelligence_utils import minify_code, get_ignore_spec 
    
    root = _find_project_root(os.getcwd())
    console = Console()

    extra_patterns = list(cli_excludes)
    if ext_excludes:
        for ext in ext_excludes:
            if not ext.startswith('.'): ext = '.' + ext
            extra_patterns.append(f"*{ext}")
            
    ignore_spec = get_ignore_spec(root, extra_patterns=extra_patterns)
    
    with ExecutionLogger('intelligence', root, ctx.params):
        console.print("[bold gold3]🔍 Doxoade Chief Insight v95.6 (Qwen Ready)[/bold gold3]")
        if level and level > 0: console.print(f"[bold cyan]📁 Filtro de Nível (--level): {level} nível(is) a partir do alvo[/bold cyan]")
        
        valid_exts = (
            '.py', '.c', '.cpp', '.h', '.hpp', '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
            '.pyd', '.so', '.toml', '.md', '.s', '.json', '.txt', '.lua' 
        )
        
        all_files_raw = []
        for p in scan_paths:
            p_abs = os.path.abspath(p)
            if os.path.isfile(p_abs): all_files_raw.append(p_abs)
            else:
                nav = DNM(p_abs)
                scanned = nav.scan(extensions=list(valid_exts))
                
                # ⚡ FILTRO DE PROFUNDIDADE CIRÚRGICO (--level / -l)
                if level and level > 0:
                    scanned = [
                        f for f in scanned
                        if len(Path(os.path.relpath(f, p_abs)).parts) <= level
                    ]
                all_files_raw.extend(scanned)
                
        unique_files = []
        for f in dict.fromkeys(all_files_raw):
            rel_path = os.path.relpath(f, root).replace('\\', '/')
            explicitly_requested = any(os.path.abspath(f) == os.path.abspath(p) for p in scan_paths if os.path.isfile(p))
            if explicitly_requested or not ignore_spec.match_file(rel_path): unique_files.append(f)
                
        neighbors_map = {}
        if graph_depth > 0:
            from doxoade.commands.intelligence_systems.graph_builder import get_graph_neighbors
            console.print(
                f"[bold cyan]🕸️  Construindo Grafo de Dependências "
                f"(Profundidade: {graph_depth})...[/bold cyan]"
            )
            try:
                neighbors_map, new_files = get_graph_neighbors(
                    unique_files, root, ignore_spec, graph_depth
                )
                if new_files:
                    console.print(
                        f"[bold green]   ↳ {len(new_files)} arquivo(s) "
                        f"relacionado(s) descoberto(s)[/bold green]"
                    )
                unique_files.extend(new_files)
                unique_files = list(dict.fromkeys(unique_files))

                # 🛡️ Filtro anti-auto-referência (ProDeNov §3.1.7)
                output_abs = os.path.abspath(output)
                output_stem = Path(output).stem.lower()
                _OUTPUT_PATTERNS = (
                   '_llm.xml', '_llm.md', 'chief_dossier',
                   'doxoade_manifest', '.doxoade',
                )
                def _is_self_output(f_abs: str) -> bool:
                   f_abs_l = f_abs.lower()
                   if os.path.abspath(f_abs) == output_abs: return True
                   if any(f_abs_l.endswith(p) for p in _OUTPUT_PATTERNS): return True
                   if output_stem and Path(f_abs).stem.lower() == output_stem: return True
                   return False

                before = len(unique_files)
                unique_files = [f for f in unique_files if not _is_self_output(f)]
                excluded = before - len(unique_files)
                if excluded: console.print(f"[dim]   🛡 {excluded} arquivo(s) de saída auto-excluído(s) do grafo[/dim]")
            except Exception as e:
                console.print(f"[bold red]   ⚠ Grafo falhou: {e}[/bold red]")
                neighbors_map = {}

        dossier_files = []
        with click.progressbar(unique_files, label='[VULCAN:INTEL]') as bar:
            for f in bar:
                try:
                    # 👈 Passa no_docstrings
                    res = analyze_file_chief(f, root, docs=include_docs, source=include_source, no_docstrings=no_docstrings)
                    if res and isinstance(res, dict) and 'size' in res:
                        # v6.3 — GUARD 1: fail-safe se analyze não populou source
                        if include_source and not res.get('source_minified') and not res.get('error'):
                            try:
                                with open(f, 'r', encoding='utf-8', errors='ignore') as _fb: _raw = _fb.read()
                                if _raw: res['source_minified'] = _raw
                            except Exception: pass

                        src = res.get('source_minified')
                        if src and (no_comments or no_spaces or no_docstrings or compact_blocks):
                            _minified = minify_code(
                                src, f, no_comments, no_spaces, 
                                no_docstrings=no_docstrings, 
                                compact_blocks=compact_blocks,
                                compact_imports=compact_imports,
                                clean_noise=clean_noise 
                            )
                            # v6.3 — GUARD 2: se minify zerou, preserva original
                            if _minified and _minified.strip(): res['source_minified'] = _minified

                        if graph_depth > 0 and f in neighbors_map:
                            res['graph_neighbors'] = [
                                os.path.relpath(x, root).replace('\\', '/') 
                                for x in neighbors_map[f]
                            ]
                        dossier_files.append(res)
                except Exception: continue

        # ── Sonda Opt-Val (v98 Cap 2) ────────────────────────────
        optval_mapping = {}
        if opt_val or opt_val_apply:
            from doxoade.commands.intelligence_systems.intelligence_utils import VariableOptimizer

            toml_preserves = []
            intel_path = os.path.join(root, "intelligence.toml")
            if os.path.exists(intel_path):
                try:
                    import toml
                    toml_preserves = toml.load(intel_path).get("optval_preserve", [])
                except Exception as e: console.print(f"[yellow]⚠ intelligence.toml inválido: {e}[/yellow]")

            optval_report = []
            for f in unique_files:
                if not f.endswith('.py'): continue
                try:
                    with open(f, 'r', encoding='utf-8', errors='ignore') as fh: _src = fh.read()
                    rep = VariableOptimizer(
                        _src, os.path.relpath(f, root).replace('\\', '/'), toml_preserves,
                        semantic=opt_val_semantic  # 🆕 EIXO B
                    ).get_report()
                except Exception as e:
                    console.print(f"[dim]   opt-val skip {os.path.basename(f)}: {e}[/dim]")
                    continue
                if rep['total']:
                    optval_report.append(rep)
                    for c in rep['candidates']: optval_mapping.setdefault(c['original'], c['suggested'])

            if opt_val:
                optval_output = (output[:-5] if output.endswith('.json') else output) + '.optval.json'
                with open(optval_output, 'w', encoding='utf-8', newline='\n') as fh: json.dump(optval_report, fh, indent=2, ensure_ascii=False)
                console.print(f"\n[bold cyan]🔍 Relatório Opt-Val: {optval_output}[/bold cyan]")
                console.print(f"   📊 {sum(r['total'] for r in optval_report)} candidatos em {len(optval_report)} arquivo(s)")

    # ── Aplicação da Renomeação no Dossiê (Cap 2 - Pipeline Corrigido) ────────────
    if opt_val_semantic: opt_val = True
    if opt_val_apply and optval_mapping and include_source:
        import py_compile
        import tempfile
        from doxoade.commands.intelligence_systems.intelligence_utils import apply_variable_renaming

        # ── perf guard: mapeamento global pode ser gigante em projeto grande.
        # 6191 variáveis × 696 arquivos = ~4.3M substituições regex + 696 py_compile.
        # Filtramos por arquivo: só aplica o que o arquivo contém.
        # Cai para ~20-40 padrões/arquivo → ~150x mais rápido.
        MAX_APPLY_VARS = int(os.environ.get("DOXOADE_MAX_APPLY_VARS", "50000"))
        if len(optval_mapping) > MAX_APPLY_VARS:
            console.print(
                f"[bold red]⚠ optval_mapping tem {len(optval_mapping)} variáveis "
                f"(> DOXOADE_MAX_APPLY_VARS={MAX_APPLY_VARS}). "
                f"Apply desativado; relatório mantido.[/bold red]"
            )
            opt_val_apply = False

        renamed_count = 0
        fallback_count = 0
        skipped_count = 0

        if opt_val_apply:
            console.print(
                f"\n[bold yellow]⚡ Aplicando renomeação em "
                f"{len(optval_mapping)} variáveis ({len(dossier_files)} arquivo(s))...[/bold yellow]"
            )
            mapping_items = list(optval_mapping.items())

            _total_files = len(dossier_files)
            for _idx, dossier_file in enumerate(dossier_files, 1):
                if _total_files > 20 and _idx % 100 == 0: console.print(f"[dim]   [RENAME] {_idx}/{_total_files}...[/dim]")
                if not dossier_file.get('path', '').endswith('.py'):
                    skipped_count += 1
                    continue

                src = dossier_file.get('source_minified')
                if not src:
                    skipped_count += 1
                    continue

                # ── perf: só aplica variáveis que REALMENTE aparecem neste arquivo.
                # Evita rodar 6191 regex em cada um dos 696 arquivos.
                local_mapping = {k: v for k, v in mapping_items if k in src}
                if not local_mapping:
                    skipped_count += 1
                    continue

                try: renamed_src = apply_variable_renaming(src, local_mapping)
                except Exception as exc:
                    console.print(
                        f"[dim yellow]   ⚠ apply falhou em {dossier_file.get('path')}: {exc}[/dim yellow]"
                    )
                    fallback_count += 1
                    continue

                tmp_path = None
                try:
                    with tempfile.NamedTemporaryFile(
                        mode='w', suffix='.py', delete=False, encoding='utf-8'
                    ) as tmp:
                        tmp.write(renamed_src)
                        tmp_path = tmp.name
                    py_compile.compile(tmp_path, doraise=True)
                    dossier_file['source_minified'] = renamed_src
                    dossier_file['opt_val_applied'] = True
                    renamed_count += 1
                except py_compile.PyCompileError: fallback_count += 1
                except MemoryError:
                    console.print(
                        f"[bold red]   ✘ Memória esgotada em "
                        f"{dossier_file.get('path')} — abortando apply[/bold red]"
                    )
                    break
                finally:
                    if tmp_path:
                        try: os.unlink(tmp_path)
                        except OSError: pass

            console.print(f"[bold green]✔ Renomeação aplicada: {renamed_count} arquivo(s)[/bold green]")
            if fallback_count: console.print(f"[yellow]   ⚠ {fallback_count} arquivo(s) com fallback (minificação preservada)[/yellow]")
            if skipped_count: console.print(f"[dim]   ○ {skipped_count} arquivo(s) ignorado(s) (sem candidatos locais)[/dim]")

    if opt_val:
        optval_output = (output[:-5] if output.endswith('.json') else output) + '.optval.json'
        with open(optval_output, 'w', encoding='utf-8', newline='\n') as fh: json.dump(optval_report, fh, indent=2, ensure_ascii=False)
        console.print(f"\n[bold cyan]🔍 Relatório Opt-Val: {optval_output}[/bold cyan]")
        console.print(f"   📊 {sum(r['total'] for r in optval_report)} candidatos em {len(optval_report)} arquivo(s)")

    _save_report(
        dossier_files, output, root, concat, focus, ai_export, md_export,
        console, graph_depth, include_source, no_docstrings,
        optval_mapping=optval_mapping, minify_keys=minify_keys,
        suppress_mapping=opt_val_semantic,   # ← 🆕 D16.a
    )

def _save_report(files, output, root, concat, focus, ai_export, md_export, console,
                 graph_depth=0, include_source=False, no_docstrings=False,
                 optval_mapping=None, minify_keys=False, suppress_mapping=False):
    from datetime import datetime, timezone
    
    report_files = []
    economic_summary = {}
    report_type = "nexus_intelligence_report"
    
    if focus:
        report_type = f"{focus}_intelligence_report"
        console.print(f"[bold yellow]⚡ Gerando Relatório Focado: {focus.upper()}[/bold yellow]")
        
        total_complexity = 0
        total_debt_tags = 0
        total_mpot_violations = 0
        
        for f in files:
            include_file = True
            if focus == 'vulcan':
                god_assignment = f.get("god_assignment", "Unknown")
                complexity = f.get("complexity", 0)
                include_file = god_assignment in ["Anúbis", "Zeus", "Atena"] or complexity > 10
            elif focus == 'check':
                mpot_violations = f.get("mpot_4_violations", 0)
                debt_tags = f.get("debt_tags", [])
                complexity = f.get("complexity", 0)
                include_file = mpot_violations > 0 or len(debt_tags) > 0 or complexity > 15
            elif focus == 'economic': include_file = True
            
            if include_file:
                report_files.append(f)
                total_complexity += f.get("complexity", 0)
                total_debt_tags += len(f.get("debt_tags", []))
                total_mpot_violations += f.get("mpot_4_violations", 0)
        
        economic_summary = {
            "total_files_scanned": len(files),
            "total_files_in_report": len(report_files),
            "god_distribution_in_report": _calculate_distribution(report_files),
            "average_complexity_in_report": (total_complexity / len(report_files)) if report_files else 0,
            "total_debt_tags_in_report": total_debt_tags,
            "total_mpot_violations_in_report": total_mpot_violations
        }
        
        if focus == 'economic':
            summarized_report_files = []
            for f in report_files:
                summarized_report_files.append({
                    "path": f.get("path"),
                    "god_assignment": f.get("god_assignment"),
                    "status": f.get("status"),
                    "complexity": f.get("complexity", 0),
                    "functions_count": len(f.get("functions", [])),
                    "classes_count": len(f.get("classes", [])),
                    "docstring_intent": "N/A" if no_docstrings else f.get("docstring_intent", "N/A"),
                    "debt_tags_count": len(f.get("debt_tags", [])),
                    "mpot_violations_count": f.get("mpot_4_violations", 0)
                })
            report_files = summarized_report_files
    else:
        report_files = files
        total_complexity = sum(f.get("complexity", 0) for f in files)
        total_debt_tags = sum(len(f.get("debt_tags", [])) for f in files)
        total_mpot_violations = sum(f.get("mpot_4_violations", 0) for f in files)
        economic_summary = {
            "total_files_scanned": len(files),
            "total_files_in_report": len(files),
            "god_distribution_in_report": _calculate_distribution(files),
            "average_complexity_in_report": (total_complexity / len(files)) if files else 0,
            "total_debt_tags_in_report": total_debt_tags,
            "total_mpot_violations_in_report": total_mpot_violations
        }
    
    if graph_depth > 0:
        total_graph_edges = sum(len(f.get('graph_neighbors', [])) for f in files)
        economic_summary["total_graph_edges"] = total_graph_edges
        economic_summary["graph_depth"] = graph_depth

    from doxoade.commands.intelligence_systems.intelligence_utils import get_god_glossary
    
    report = {
        report_type: {
            "version": "2026.Chief.v2",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "target_project": os.path.basename(root),
            "token_optimization": "ENABLED" if concat else "DISABLED",
            "focus_applied": focus if focus else "NONE",
            "no_docstrings": no_docstrings
        },
        "god_glossary": get_god_glossary(),
        "economic_summary": economic_summary,
        "codebase_map": report_files
    }
    
    if optval_mapping and not suppress_mapping: report["optval_mapping"] = dict(sorted(optval_mapping.items()))
    
    if ai_export:
        ai_output = (output[:-5] if output.endswith('.json') else output) + "_llm.xml"
        _save_llm_report(report, ai_output, console, include_source=include_source, no_docstrings=no_docstrings)
    
    if md_export: _save_md_report(report, output, console, include_source=include_source, no_docstrings=no_docstrings)
    
    if not ai_export and not md_export:
        from doxoade.commands.intelligence_systems.intelligence_utils import minify_dict_keys, VariableOptimizer
        payload = minify_dict_keys(report, VariableOptimizer.KEY_MINIFY_MAP, active=minify_keys)
        with open(output, 'w', encoding='utf-8', newline='\n') as f: json.dump(payload, f, indent=None if concat else 2, ensure_ascii=False)
        console.print(f"\n[bold green]✅ Dossiê NEXUS Gerado: {output}[/bold green]")


def _calculate_distribution(files):
    dist = {}
    for f in files:
        g = f.get("god_assignment", "Unknown")
        dist[g] = dist.get(g, 0) + 1
    return dist

import tempfile
import shutil

def _save_md_report(report_data, output_path, console, include_source=False, no_docstrings=False):
    import sys
    lines = []
    meta = None
    for key in report_data.keys():
        if key.endswith("intelligence_report"):
            meta = report_data[key]
            break
            
    lines.append("# 🧠 Doxoade Intelligence Report\n")
    if meta:
        lines.append(f"**Target:** `{meta.get('target_project')}`")
        lines.append(f"**Generated:** {meta.get('generated_at')}")
        lines.append(f"**Focus:** {meta.get('focus_applied') or 'NONE'}\n")
    
    # D10 — Seção de Mapeamento Global
    mapping = report_data.get("optval_mapping", {})
    if mapping:
        lines.append("## 🔤 Variable Mapping (Opt-Val)\n")
        lines.append("| Original | Suggested |")
        lines.append("|:---|:---|")
        for orig, sug in mapping.items(): lines.append(f"| `{orig}` | `{sug}` |")
        lines.append("")
    
    eco = report_data.get("economic_summary", {})
    lines.append("## 📊 Project Summary\n")
    lines.append(f"- **Files Scanned:** {eco.get('total_files_scanned', 0)}")
    lines.append(f"- **Files in Report:** {eco.get('total_files_in_report', 0)}")
    lines.append(f"- **Avg Complexity:** {eco.get('average_complexity_in_report', 0):.2f}")
    lines.append(f"- **Debt Tags:** {eco.get('total_debt_tags_in_report', 0)}")
    if "total_graph_edges" in eco: lines.append(f"- **Graph Edges:** {eco.get('total_graph_edges', 0)} (Depth: {eco.get('graph_depth', 0)})")
    lines.append("")
    
    glossary = report_data.get("god_glossary", {})
    if glossary:
        lines.append("## 🏛️ God Glossary\n")
        for god, desc in glossary.items(): lines.append(f"- **{god}**: {desc}")
        lines.append("")
        
    lines.append("## 🗺️ Codebase Map\n")
    for f in report_data.get("codebase_map", []):
        path = f.get('path', 'unknown')
        god = f.get('god_assignment', 'Unknown')
        comp = f.get('complexity', 0)
        status = f.get('status', 'unknown')
        
        lines.append(f"### ⚡ [{god}] `{path}`")
        lines.append(f"- **Complexity:** {comp} | **Status:** {status}")
        
        funcs = f.get('functions', [])
        if funcs:
            funcs_str = []
            for fn in funcs:
                if isinstance(fn, str): funcs_str.append(fn)
                elif isinstance(fn, dict): funcs_str.append(str(fn.get('name', 'unknown')))
                else: funcs_str.append(str(getattr(fn, 'name', fn)))
            lines.append(f"- **Functions:** {', '.join(funcs_str)}")
            
        debt = f.get('debt_tags_count', len(f.get('debt_tags', [])))
        mpot = f.get('mpot_violations_count', f.get('mpot_4_violations', 0))
        if debt > 0 or mpot > 0: lines.append(f"- **⚠️ Technical Debt:** {debt} tags, {mpot} ProDeNov violations")
            
        graph_n = f.get('graph_neighbors', [])
        if graph_n:
            lines.append("- **Graph Neighbors:**")
            for neighbor in graph_n: lines.append(f"  - `{neighbor}`")
                
        src = f.get('source_minified')
        if src and include_source:
            lang = MD_LANG.get(Path(path).suffix.lower(), '')
            fence = _md_fence(src)
            lines.append(f"\n{fence}{lang}")
            lines.append(src)
            lines.append(f"{fence}\n")
        else: lines.append("")
            
    md_output = _md_path(output_path)
    content = "\n".join(lines)
    
    try:
        with open(md_output, 'w', encoding='utf-8', newline='\n') as f: f.write(content)
    except Exception as e:
        console.print(f"[red]✘ Falha ao gerar MD: {e}[/red]")
        return
    
    console.print(f"\n[bold magenta]🤖 Dossiê Markdown Gerado: {md_output}[/bold magenta]")

def _save_llm_report(report_data, output_path, console, include_source=False, no_docstrings=False):
    lines = []
    meta = None
    for key in report_data.keys():
        if key.endswith("intelligence_report"):
            meta = report_data[key]
            break
    
    if meta:
        lines.append('<?xml version="1.0" encoding="UTF-8"?>')
        lines.append('<doxoade_nexus_report>')
        lines.append(f'  <target_project>{meta.get("target_project")}</target_project>')
        lines.append(f'  <generated_at>{meta.get("generated_at")}</generated_at>')
        lines.append(f'  <focus_applied>{meta.get("focus_applied")}</focus_applied>')
        
        eco = report_data.get("economic_summary", {})
        lines.append('  <project_summary>')
        lines.append(f'    <total_files_scanned>{eco.get("total_files_scanned", 0)}</total_files_scanned>')
        lines.append(f'    <total_files_in_report>{eco.get("total_files_in_report", 0)}</total_files_in_report>')
        lines.append(f'    <average_complexity>{eco.get("average_complexity_in_report", 0):.2f}</average_complexity>')
        lines.append(f'    <total_debt_tags>{eco.get("total_debt_tags_in_report", 0)}</total_debt_tags>')
        
        if "total_graph_edges" in eco:
            lines.append(f'    <total_graph_edges>{eco.get("total_graph_edges", 0)}</total_graph_edges>')
            lines.append(f'    <graph_depth>{eco.get("graph_depth", 0)}</graph_depth>')
        
        lines.append('    <god_distribution>')
        for god, count in eco.get("god_distribution_in_report", {}).items():
            safe_god = god.lower().replace('ú','u').replace('ã','a').replace('é','e').replace('í','i').replace('ó','o')
            lines.append(f'      <{safe_god}>{count}</{safe_god}>')
        lines.append('    </god_distribution>')
        lines.append('  </project_summary>')
        
        glossary = report_data.get("god_glossary", {})
        if glossary:
            lines.append('  <god_glossary>')
            for god, desc in glossary.items():
                safe_god = god.lower().replace('ú','u').replace('ã','a').replace('é','e').replace('í','i').replace('ó','o').replace(' ','_')
                import re as _re
                safe_god = _re.sub(r'[^a-z0-9_\-.]', '_', safe_god)
                import html
                desc_escaped = html.escape(desc)
                lines.append(f'    <{safe_god}>{desc_escaped}</{safe_god}>')
            lines.append('  </god_glossary>')

        lines.append('  <codebase_map>')
        for f in report_data.get("codebase_map", []):
            path = f.get('path', 'unknown')
            god = f.get('god_assignment', 'Unknown')
            comp = f.get('complexity', 0)
            status = f.get('status', 'unknown')
            lines.append(f'    <file path="{path}" role="{god}" complexity="{comp}" status="{status}">')
            
            classes = f.get('classes', [])
            if classes: lines.append(f'      <classes>{", ".join(str(c) for c in classes)}</classes>')
            
            funcs = f.get('functions', [])
            if funcs:
                # 🛡️ Se -s (source) ou -nd (no-docstrings) está ativo, formata lista compacta
                if include_source or no_docstrings:
                    funcs_str = []
                    for fn in funcs:
                        if isinstance(fn, str):  funcs_str.append(fn)
                        elif isinstance(fn, dict):  funcs_str.append(str(fn.get('name', 'unknown')))
                        else:  funcs_str.append(str(getattr(fn, 'name', fn)))
                    lines.append(f'      <functions>{", ".join(funcs_str)}</functions>')
                else:
                    has_docs = any(isinstance(fn, dict) and fn.get('docstring') for fn in funcs)
                    if has_docs:
                        lines.append('      <functions>')
                        for fn in funcs:
                            if isinstance(fn, dict):
                                name = fn.get('name', 'unknown')
                                doc = fn.get('docstring', '')
                                import html
                                doc_escaped = html.escape(doc) if doc else ''
                                lines.append(f'        <function name="{name}">{doc_escaped}</function>')
                            else: lines.append(f'        <function name="{fn}"></function>')
                        lines.append('      </functions>')
                    else:
                        funcs_str = []
                        for fn in funcs:
                            if isinstance(fn, str): funcs_str.append(fn)
                            elif isinstance(fn, dict): funcs_str.append(str(fn.get('name', 'unknown')))
                            else: funcs_str.append(str(getattr(fn, 'name', fn)))
                        lines.append(f'      <functions>{", ".join(funcs_str)}</functions>')
            
            debt = f.get('debt_tags_count', len(f.get('debt_tags', [])))
            mpot = f.get('mpot_violations_count', f.get('mpot_4_violations', 0))
            if debt > 0 or mpot > 0: lines.append(f'      <technical_debt tags="{debt}" mpot_violations="{mpot}" />')
            
            graph_n = f.get('graph_neighbors', [])
            if graph_n:
                lines.append('      <graph_neighbors>')
                for neighbor in graph_n: lines.append(f'        <neighbor>{neighbor}</neighbor>')
                lines.append('      </graph_neighbors>')
            
            src = f.get('source_minified')
            trunc = f.get('source_truncated_at')
            if src:
                safe_src = src.replace(']]>', ']]]]><![CDATA[>')
                attr = f' truncated_at="{trunc}"' if trunc else ''
                lines.append(f'      <source_code{attr}><![CDATA[')
                for code_line in safe_src.splitlines(): lines.append(code_line)
                lines.append('      ]]></source_code>')
            
            lines.append('    </file>')
        
        lines.append('  </codebase_map>')
        lines.append('</doxoade_nexus_report>')

        with open(output_path, 'w', encoding='utf-8') as f: f.write("\n".join(lines))
            
        console.print(f"\n[bold magenta]🤖 Dossiê LLM-Ready Gerado: {output_path}[/bold magenta]")

        from doxoade.commands.intelligence_systems.intelligence_truncation import verify_dossier_integrity
        is_intact, msg = verify_dossier_integrity(output_path)
        if not is_intact: console.print(f"[bold red]⚠️ [ANÚBIS] {msg}[/bold red]")
        else:
            console.print(f"[bold green]✔ [MA'AT] Dossiê gravado com integridade validada. {msg}[/bold green]")

def _run_analyze_coverage(scan_paths, cli_excludes, verbose, ext_excludes, level):
    from doxoade.commands.intelligence_systems.intelligence_engine import analyze_file_chief
    from doxoade.commands.intelligence_systems.intelligence_utils import get_ignore_spec
    from rich.table import Table
    
    scan_paths = scan_paths if scan_paths else ('.',)
    root = _find_project_root(os.getcwd())
    
    # 🆕 Fusão de Blacklists (TOML + CLI Paths + CLI Extensions)
    extra_patterns = list(cli_excludes)
    if ext_excludes:
        for ext in ext_excludes:
            if not ext.startswith('.'): ext = '.' + ext
            extra_patterns.append(f"*{ext}")
            
    ignore_spec = get_ignore_spec(root, extra_patterns=extra_patterns)
    
    # Extensões suportadas pelo Motor Nexus

    stats = {
        "raw": 0, "ignored": 0, "unsupported": 0, "target": 0,
        "success": 0, "failed": 0, "corrupt": 0,
        "with_source": 0,  # NOVO
    }
    failures = []
    ignored_files = []
    unsupported_exts = {}  # 🆕 NOVO: Mapear extensões não suportadas
    
    console = Console()
    console.print("\n[bold cyan]🔍 Iniciando Auditoria de Cobertura Nexus (PASC Compliance)...[/bold cyan]\n")
    
    # 1. Coleta Bruta
    all_files_raw = []
    for p in scan_paths:
        p_abs = os.path.abspath(p)
        if os.path.isfile(p_abs): all_files_raw.append(p_abs)
        else:
            nav = DNM(p_abs)
            scanned = nav.scan()
            if level and level > 0:
                scanned = [
                    f for f in scanned
                    if len(Path(os.path.relpath(f, p_abs)).parts) <= level
                ]
            all_files_raw.extend(scanned)
            
    # 2. Processamento e Auditoria em 3 Camadas
    with click.progressbar(all_files_raw, label='[AUDIT] Analisando codebase') as bar:
        for f_abs in bar:
            stats["raw"] += 1
            rel_path = os.path.relpath(f_abs, root).replace('\\', '/')
            
            # CAMADA 1: Blacklist
            if ignore_spec.match_file(rel_path):
                stats["ignored"] += 1
                if verbose: ignored_files.append(rel_path)
                continue
                
            # CAMADA 2: Extensões Suportadas
            if not f_abs.endswith(VALID_EXTS):
                stats["unsupported"] += 1
                # 🆕 Captura a extensão para o relatório
                ext = os.path.splitext(f_abs)[1].lower()
                if ext: unsupported_exts[ext] = unsupported_exts.get(ext, 0) + 1
                continue
                
            stats["target"] += 1
            
            # CAMADA 3: Integridade de Parsing
            try:
                res = analyze_file_chief(f_abs, root, source=True)  # ← força source
                if res.get("source_minified"): stats["with_source"] += 1
                if res.get("error"):
                    stats["failed"] += 1
                    failures.append({"file": rel_path, "reason": res["error"]})
                elif res.get("status") == "corrupt":
                    stats["corrupt"] += 1
                    failures.append({"file": rel_path, "reason": "Syntax/Parse Error (AST failed)"})
                else: stats["success"] += 1
            except Exception as e:
                stats["failed"] += 1
                failures.append({"file": rel_path, "reason": str(e)})

    # 3. Renderização do Relatório
    console.print("\n[bold green]✅ Auditoria Concluída.[/bold green]")
    
    table = Table(title="📊 Resumo de Cobertura e Integridade")
    table.add_column("Métrica", style="cyan")
    table.add_column("Total", justify="right", style="magenta")
    
    table.add_row("[cyan]Com Source (-s)[/cyan]", str(stats["with_source"]))
    table.add_row("Arquivos Brutos (DNM)", str(stats["raw"]))
    table.add_row("Ignorados (Blacklist)", str(stats["ignored"]))
    table.add_row("Extensão Não Suportada", str(stats["unsupported"]))
    table.add_row("Alvos Válidos", str(stats["target"]))
    table.add_row("[green]Parseados com Sucesso[/green]", str(stats["success"]))
    table.add_row("[red]Falha de Leitura/IO[/red]", str(stats["failed"]))
    table.add_row("[yellow]Código Corrompido (AST)[/yellow]", str(stats["corrupt"]))
    
    console.print(table)
    
    # 🆕 NOVO: Tabela de Extensões Não Suportadas
    if unsupported_exts:
        console.print("\n[bold yellow]📦 Extensões Encontradas mas Não Suportadas pelo Motor Nexus:[/bold yellow]")
        ext_table = Table(show_header=True, header_style="bold yellow")
        ext_table.add_column("Extensão", style="cyan")
        ext_table.add_column("Quantidade", justify="right", style="magenta")
        
        # Ordena por quantidade (maior para menor)
        sorted_exts = sorted(unsupported_exts.items(), key=lambda x: x[1], reverse=True)
        for ext, count in sorted_exts: ext_table.add_row(ext if ext else "[dim](sem extensão)[/dim]", str(count))
            
        console.print(ext_table)
        console.print("[dim]💡 Dica: Para adicionar suporte nativo, crie um analisador (ex: intelligence_java.py) e adicione a extensão em `VALID_EXTS` no `intelligence_engine.py` e aqui na auditoria.[/dim]")

    # Validação Final
    total_processed = stats["success"] + stats["failed"] + stats["corrupt"]
    if total_processed == stats["target"]: console.print("\n[bold green]🎯 VEREDICTO: 100% dos arquivos alvo foram processados pelo motor.[/bold green]")
    else: console.print("\n[bold red]⚠️ VEREDICTO: Houve perda de arquivos no pipeline de parsing![/bold red]")

    # Detalhes (Verbose)
    if verbose:
        if ignored_files:
            console.print(f"\n[bold yellow]📂 Arquivos Ignorados pela Blacklist ({len(ignored_files)}):[/bold yellow]")
            for f in ignored_files[:10]:  console.print(f"  [dim]- {f}[/dim]")
            if len(ignored_files) > 10: console.print(f"  [dim]... e mais {len(ignored_files) - 10} arquivos.[/dim]")
                
        if failures:
            console.print(f"\n[bold red]🐞 Arquivos com Falha de Parsing ({len(failures)}):[/bold red]")
            fail_table = Table(show_header=True, header_style="bold red")
            fail_table.add_column("Arquivo")
            fail_table.add_column("Motivo")
            for f in failures: fail_table.add_row(f["file"], f["reason"])
            console.print(fail_table)

def _strip_ansi(text: str) -> str: return ANSI_ESCAPE.sub('', text) if text else ""

def _clean_type(param_type) -> str:
    t = str(param_type)
    if "Path" in t: return "PATH"
    if "Choice" in t: return "CHOICE"
    if "Int" in t: return "INT"
    if "Float" in t: return "FLOAT"
    if "Bool" in t: return "BOOL"
    return ""  # STRING é o default, omitimos

def _extract_examples(help_text: str) -> list:
    if not help_text: return []
    clean = _strip_ansi(help_text)
    m = re.search(r'Exemplos?:\s*(.*?)(?:\n\n|\Z)', clean, re.DOTALL | re.IGNORECASE)
    if m: return [l.strip().lstrip('- ') for l in m.group(1).split('\n') if l.strip().startswith(('doxoade', '-'))]
    return []

def _cmd_to_xml(cmd, name: str) -> ET.Element:
    elem = ET.Element("cmd", name=name)
    
    desc = _strip_ansi(cmd.help or "").strip()
    if desc: elem.set("desc", desc)
    
    # Exemplos (compactos como texto separado por ' | ')
    examples = _extract_examples(cmd.help)
    if examples:
        ex_elem = ET.SubElement(elem, "examples")
        ex_elem.text = " | ".join(examples)
    
    # Args posicionais
    for param in cmd.params:
        if isinstance(param, click.Argument):
            attrs = {"name": param.name}
            t = _clean_type(param.type)
            if t: attrs["type"] = t
            if getattr(param, "required", False): attrs["req"] = "1"
            ET.SubElement(elem, "arg", **attrs)
    
    # Options (flags)
    for param in cmd.params:
        if isinstance(param, click.Option):
            attrs = {"name": param.name}
            attrs["flags"] = ",".join(param.opts + param.secondary_opts)
            
            t = _clean_type(param.type)
            if t: attrs["type"] = t
            
            help_text = _strip_ansi(getattr(param, "help", None) or "").strip()
            if help_text: attrs["help"] = help_text
            
            if param.is_flag: attrs["flag"] = "1"
            if param.multiple: attrs["multi"] = "1"
            if getattr(param, "required", False): attrs["req"] = "1"
            
            # Default: só inclui se for significativo
            if not param.is_flag and param.default is not None:
                d = str(param.default)
                if d not in ("Sentinel.UNSET", "None", "", "False"): attrs["default"] = d
            
            ET.SubElement(elem, "opt", **attrs)
    
    # Subcomandos (recursão)
    if isinstance(cmd, click.MultiCommand):
        ctx = click.Context(cmd)
        for sub_name in cmd.list_commands(ctx):
            sub_cmd = cmd.get_command(ctx, sub_name)
            if sub_cmd: elem.append(_cmd_to_xml(sub_cmd, sub_name))
    
    return elem

def generate_manifest():
    import shutil
    from doxoade.cli import cli
    
    ctx = click.Context(cli)
    root = ET.Element("doxoade")
    root.set("version", "85.1")
    root.set("mode", "dry-run")
    root.set("exec", "--run")
    
    # Descrição compacta no topo
    desc_elem = ET.SubElement(root, "desc")
    desc_elem.text = _strip_ansi(cli.help or "").strip()
    
    # Comandos
    for cmd_name in cli.list_commands(ctx):
        cmd = cli.get_command(ctx, cmd_name)
        if cmd: root.append(_cmd_to_xml(cmd, cmd_name))
            
    # Formata e salva
    ET.indent(root, space="  ")
    xml_bytes = ET.tostring(root, encoding="unicode", xml_declaration=False)
    xml_str = '<?xml version="1.0" encoding="utf-8"?>\n' + xml_bytes
    
    # 🛡️ MUDANÇA DE NOME: Evita conflitos de cache ou travamento no nome antigo
    out_path = (Path.cwd() / "doxoade_manifest_v2.xml").resolve()
    
    # 🧹 LIMPEZA PREVENTIVA: Remove o alvo se ele existir (seja arquivo ou pasta corrompida)
    if out_path.is_dir():
        click.secho(f"⚠️ [ANÚBIS] '{out_path.name}' é um diretório corrompido. Removendo...", fg="yellow")
        shutil.rmtree(out_path)
    elif out_path.is_file():
        try: out_path.unlink() # Tenta deletar o arquivo travado
        except PermissionError:
            click.secho(f"⚠️ [ANÚBIS] Arquivo travado por outro programa. Feche-o (ex: Notepad++) e tente novamente.", fg="yellow")
            return

    try:
        out_path.write_text(xml_str, encoding="utf-8")
        cmd_count = len(list(root.iter("cmd")))
        line_count = xml_str.count('\n') + 1
        click.secho(f"✅ [THOTH] Manifesto gerado: {out_path}", fg="green", bold=True)
        click.secho(f"   📦 {cmd_count} comandos | {line_count} linhas | {len(xml_str)//1024}KB", fg="cyan")
    except OSError as e: raise RuntimeError(f"🚨 [ANÚBIS] Falha crítica ao gravar em '{out_path}'. Detalhes: {e}")

if __name__ == "__main__":
    # ==========================================
    # AUTO-TESTE / VERIFICAÇÃO DIRETA
    # ==========================================
    print("[TESTE] Iniciando verificação de intelligence...")
    
    # Teste 1: _md_path
    print("\n[TESTE 1] _md_path - derivação de caminho")
    assert _md_path("test.json") == "test.md", "Falha em test.json -> test.md"
    assert _md_path("test.xml") == "test.md", "Falha em test.xml -> test.md"
    assert _md_path("test.md") == "test.md", "Falha em test.md -> test.md"
    assert _md_path("test") == "test.md", "Falha em test -> test.md"
    print("[OK] Teste 1 passou")
    
    # Teste 2: _md_fence
    print("\n[TESTE 2] _md_fence - fence dinâmico")
    test_src1 = "code without backticks"
    fence1 = _md_fence(test_src1)
    assert fence1 == "```", f"Esperado ```, got {fence1}"
    
    test_src2 = "code with ``` inside"
    fence2 = _md_fence(test_src2)
    assert len(fence2) == 4, f"Esperado fence de 4 crases, got {len(fence2)}"
    print("[OK] Teste 2 passou")
    
    print("\n[✔] Todos os testes de intelligence passaram!")
````
