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

from typing import Dict, List, Any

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
    """Fence maior que qualquer run de crases do source (evita quebra em .md)."""
    longest = max((len(m) for m in re.findall(r'`{3,}', src)), default=0)
    return '`' * max(3, longest + 1)

def _md_path(output_path: str) -> str:
    p = Path(output_path)
    if p.suffix.lower() in ('.json', '.xml'): return str(p.with_suffix('.md'))
    if p.suffix.lower() == '.md': return str(p)
    return str(p.with_name(p.name + '.md'))

def _split_output_path(base_path: str, part_idx: int, total_parts: int) -> str:
    """Gera <stem>_<idx><ext> quando total_parts > 1."""
    if total_parts <= 1:
        return base_path
    p = Path(base_path)
    ext = p.suffix
    stem = p.stem if ext else p.name
    return str(p.with_name(f"{stem}_{part_idx}{ext}"))


def _estimate_entry_weight(entry: Dict[str, Any], include_source: bool = False) -> int:
    """Estima o peso de um arquivo no relatório sem nunca parti-lo."""
    if include_source:
        src = entry.get("source_minified")
        if isinstance(src, str):
            return len(src) + 256
    funcs = entry.get("functions")
    func_w = len(funcs) * 32 if isinstance(funcs, list) else 0
    neighbors = entry.get("graph_neighbors") or []
    return 256 + func_w + len(neighbors) * 40


def _split_report_files(
    entries: List[Dict[str, Any]],
    parts: int,
    include_source: bool = False,
) -> List[List[Dict[str, Any]]]:
    """Divide `entries` em até `parts` grupos preservando cada arquivo inteiro."""
    if not entries:
        return [[]]
    if parts <= 1 or len(entries) <= 1:
        return [list(entries)]

    actual_parts = min(parts, len(entries))
    buckets: List[List[Dict[str, Any]]] = [[] for _ in range(actual_parts)]
    loads = [0] * actual_parts

    for item in sorted(entries, key=lambda e: _estimate_entry_weight(e, include_source), reverse=True):
        target_idx = min(range(actual_parts), key=loads.__getitem__)
        buckets[target_idx].append(item)
        loads[target_idx] += _estimate_entry_weight(item, include_source)

    for bucket in buckets:
        bucket.sort(key=lambda x: x.get("path", ""))

    return buckets

#print(_md_path("doxly"))  # Deve retornar "doxly.md"

class IntelligenceGroup(click.Group):
    """Grupo Click que resolve o conflito entre `paths` catch-all e subcomandos."""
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
            try:
                result = super().parse_args(ctx, args)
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
@click.option('--files',           '-F',  'split_files', default=1, show_default=True, type=click.IntRange(1), help="Divide o relatório em N arquivos sem quebrar arquivos individuais.")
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
    manifest, paths, graph, split_files
):

    """Módulo de Inteligência Topológica (v95.6 - Qwen Ready)."""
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
                split_files=split_files,
            )
        except Exception:
            activate_protocol(traceback.format_exc())
            ctx.exit(1)

intelligence.add_command(audit)

def _run_dossier_scan(
    scan_paths, output, include_docs, include_source, compact_imports,
    no_comments, no_spaces, no_docstrings, compact_blocks, concat, focus,
    ai_export, md_export, opt_val, opt_val_apply, opt_val_semantic, minify_keys, clean_noise,
    ctx, cli_excludes, ext_excludes, graph_depth, level=None, split_files=1
):
    from doxoade.commands.intelligence_systems.intelligence_engine import analyze_file_chief
    from doxoade.commands.intelligence_systems.intelligence_utils import minify_code, get_ignore_spec 
    
    root = _find_project_root(os.getcwd())
    console = Console()

    # 🆕 Normaliza patterns de exclude para gitwildmatch (exige /)
    extra_patterns = []
    for excl in cli_excludes:
        normalized = excl.replace('\\', '/')
        excl_abs = os.path.abspath(excl)
        if os.path.exists(excl_abs):
            normalized = os.path.relpath(excl_abs, root).replace('\\', '/')
        if normalized and not normalized.endswith('/'):
            normalized += '/'
        extra_patterns.append(normalized)

    if ext_excludes:
        for ext in ext_excludes:
            if not ext.startswith('.'): ext = '.' + ext
            extra_patterns.append(f"*{ext}")

    ignore_spec = get_ignore_spec(root, extra_patterns=extra_patterns)
    
    with ExecutionLogger('intelligence', root, ctx.params):
        console.print("[bold gold3]🔍 Doxoade Chief Insight v95.6 (Qwen Ready)[/bold gold3]")
        if level and level > 0:
            console.print(f"[bold cyan]📁 Filtro de Nível (--level): {level} nível(is) a partir do alvo[/bold cyan]")
        
        valid_exts = (
            '.py', '.c', '.cpp', '.h', '.hpp', '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
            '.pyd', '.so', '.toml', '.md', '.s', '.json', '.txt', '.lua' 
        )
        
        all_files_raw = []
        for p in scan_paths:
            p_abs = os.path.abspath(p)
            if os.path.isfile(p_abs):
                all_files_raw.append(p_abs)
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
            if explicitly_requested or not ignore_spec.match_file(rel_path):
                unique_files.append(f)
                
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
                   f_stem = Path(f_abs).stem.lower()
                   if os.path.abspath(f_abs) == output_abs: return True
                   if any(f_abs_l.endswith(p) for p in _OUTPUT_PATTERNS): return True
                   if output_stem and (
                       f_stem == output_stem
                       or re.match(rf"^{re.escape(output_stem)}(?:_llm)?_\d+$", f_stem)
                   ):
                       return True
                   return False

                before = len(unique_files)
                unique_files = [f for f in unique_files if not _is_self_output(f)]
                excluded = before - len(unique_files)
                if excluded:
                   console.print(f"[dim]   🛡 {excluded} arquivo(s) de saída auto-excluído(s) do grafo[/dim]")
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
                                with open(f, 'r', encoding='utf-8', errors='ignore') as _fb:
                                    _raw = _fb.read()
                                if _raw:
                                    res['source_minified'] = _raw
                            except Exception:
                                pass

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
                            if _minified and _minified.strip():
                                res['source_minified'] = _minified

                        if graph_depth > 0 and f in neighbors_map:
                            res['graph_neighbors'] = [
                                os.path.relpath(x, root).replace('\\', '/') 
                                for x in neighbors_map[f]
                            ]
                        dossier_files.append(res)
                except Exception:
                    continue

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
                except Exception as e:
                    console.print(f"[yellow]⚠ intelligence.toml inválido: {e}[/yellow]")

            optval_report = []
            for f in unique_files:
                if not f.endswith('.py'):
                    continue
                try:
                    with open(f, 'r', encoding='utf-8', errors='ignore') as fh:
                        _src = fh.read()
                    rep = VariableOptimizer(
                        _src, os.path.relpath(f, root).replace('\\', '/'), toml_preserves,
                        semantic=opt_val_semantic  # 🆕 EIXO B
                    ).get_report()
                except Exception as e:
                    console.print(f"[dim]   opt-val skip {os.path.basename(f)}: {e}[/dim]")
                    continue
                if rep['total']:
                    optval_report.append(rep)
                    for c in rep['candidates']:
                        optval_mapping.setdefault(c['original'], c['suggested'])

            if opt_val:
                optval_output = (output[:-5] if output.endswith('.json') else output) + '.optval.json'
                with open(optval_output, 'w', encoding='utf-8', newline='\n') as fh:
                    json.dump(optval_report, fh, indent=2, ensure_ascii=False)
                console.print(f"\n[bold cyan]🔍 Relatório Opt-Val: {optval_output}[/bold cyan]")
                console.print(f"   📊 {sum(r['total'] for r in optval_report)} candidatos em {len(optval_report)} arquivo(s)")

    # ── Aplicação da Renomeação no Dossiê (Cap 2 - Pipeline Corrigido) ────────────
    if opt_val_semantic:
        opt_val = True
    if opt_val_apply and optval_mapping and include_source:
        import py_compile
        import tempfile
        from doxoade.commands.intelligence_systems.intelligence_utils import apply_variable_renaming
        
        console.print(f"\n[bold yellow]⚡ Aplicando renomeação em {len(optval_mapping)} variáveis...[/bold yellow]")
        renamed_count = 0
        fallback_count = 0
        
        for dossier_file in dossier_files:
            if not dossier_file.get('path', '').endswith('.py'):
                continue
            
            # Pega o source JÁ MINIFICADO
            src = dossier_file.get('source_minified')
            if not src:
                continue
            
            # Aplica a renomeação preservando a minificação
            renamed_src = apply_variable_renaming(src, optval_mapping)
            
            # 🛡️ Validação com py_compile
            try:
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as tmp:
                    tmp.write(renamed_src)
                    tmp_path = tmp.name
                
                py_compile.compile(tmp_path, doraise=True)
                
                # Se passou, usa o renomeado
                dossier_file['source_minified'] = renamed_src
                dossier_file['opt_val_applied'] = True
                renamed_count += 1
                
            except py_compile.PyCompileError:
                # Plano B: fallback para o source MINIFICADO (não o original!)
                fallback_count += 1
            finally:
                try:
                    os.unlink(tmp_path)
                except Exception:
                    pass
                    
        console.print(f"[bold green]✔ Renomeação aplicada: {renamed_count} arquivo(s)[/bold green]")
        if fallback_count > 0:
            console.print(f"[yellow]   ⚠ {fallback_count} arquivo(s) com fallback (minificação preservada)[/yellow]")
            
        if opt_val:
            optval_output = (output[:-5] if output.endswith('.json') else output) + '.optval.json'
            with open(optval_output, 'w', encoding='utf-8', newline='\n') as fh:
                json.dump(optval_report, fh, indent=2, ensure_ascii=False)
            console.print(f"\n[bold cyan]🔍 Relatório Opt-Val: {optval_output}[/bold cyan]")
            console.print(f"   📊 {sum(r['total'] for r in optval_report)} candidatos em {len(optval_report)} arquivo(s)")

    _save_report(
        dossier_files, output, root, concat, focus, ai_export, md_export,
        console, graph_depth, include_source, no_docstrings,
        optval_mapping=optval_mapping, minify_keys=minify_keys,
        suppress_mapping=opt_val_semantic,
        split_files=split_files,
    )

def _save_report(files, output, root, concat, focus, ai_export, md_export, console,
                 graph_depth=0, include_source=False, no_docstrings=False,
                 optval_mapping=None, minify_keys=False, suppress_mapping=False,
                 split_files=1):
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
            elif focus == 'economic':
                include_file = True
            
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

    chunks = _split_report_files(report_files, split_files, include_source=include_source)
    total_parts = len(chunks)
    if split_files > total_parts:
        console.print(
            f"[yellow]ℹ -F {split_files} ajustado para {total_parts} parte(s) "
            f"(máximo de arquivos disponíveis no relatório).[/yellow]"
        )

    generated_at = datetime.now(timezone.utc).isoformat()
    god_glossary = get_god_glossary()

    for part_idx, chunk in enumerate(chunks, start=1):
        meta = {
            "version": "2026.Chief.v2",
            "generated_at": generated_at,
            "target_project": os.path.basename(root),
            "token_optimization": "ENABLED" if concat else "DISABLED",
            "focus_applied": focus if focus else "NONE",
            "no_docstrings": no_docstrings,
        }
        if total_parts > 1:
            meta["part"] = part_idx
            meta["total_parts"] = total_parts
            meta["files_in_part"] = len(chunk)

        report = {
            report_type: meta,
            "economic_summary": economic_summary,
            "codebase_map": chunk,
        }

        if part_idx == 1:
            report["god_glossary"] = god_glossary
            if optval_mapping and not suppress_mapping:
                report["optval_mapping"] = dict(sorted(optval_mapping.items()))

        if ai_export:
            ai_base = (output[:-5] if output.endswith('.json') else output) + "_llm.xml"
            ai_output = _split_output_path(ai_base, part_idx, total_parts)
            _save_llm_report(report, ai_output, console, include_source=include_source, no_docstrings=no_docstrings)

        if md_export:
            md_base = _md_path(output)
            md_output = _split_output_path(md_base, part_idx, total_parts)
            _save_md_report(report, md_output, console, include_source=include_source, no_docstrings=no_docstrings)

        if not ai_export and not md_export:
            from doxoade.commands.intelligence_systems.intelligence_utils import minify_dict_keys, VariableOptimizer
            json_base = output if Path(output).suffix else f"{output}.json"
            json_output = _split_output_path(json_base, part_idx, total_parts) if total_parts > 1 else output
            payload = minify_dict_keys(report, VariableOptimizer.KEY_MINIFY_MAP, active=minify_keys)
            with open(json_output, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(payload, f, indent=None if concat else 2, ensure_ascii=False)
            console.print(f"\n[bold green]✅ Dossiê NEXUS Gerado: {json_output}[/bold green]")
            is_intact, msg = verify_dossier_integrity(json_output)
            if not is_intact:
                console.print(f"[bold red]⚠️ [ANÚBIS] {msg}[/bold red]")

def _calculate_distribution(files):
    dist = {}
    for f in files:
        g = f.get("god_assignment", "Unknown")
        dist[g] = dist.get(g, 0) + 1
    return dist

import tempfile
import shutil

def _save_md_report(report_data, output_path, console, include_source=False, no_docstrings=False):
    lines = []
    meta = None
    for key in report_data.keys():
        if key.endswith("intelligence_report"):
            meta = report_data[key]
            break

    if meta and meta.get("total_parts", 1) > 1:
        lines.append(f"# 🧠 Doxoade Intelligence Report (Part {meta['part']}/{meta['total_parts']})\n")
    else:
        lines.append("# 🧠 Doxoade Intelligence Report\n")

    if meta:
        lines.append(f"**Target:** `{meta.get('target_project')}`")
        lines.append(f"**Generated:** {meta.get('generated_at')}")
        lines.append(f"**Focus:** {meta.get('focus_applied') or 'NONE'}")
        if meta.get("total_parts", 1) > 1:
            lines.append(f"**Part:** {meta['part']}/{meta['total_parts']} ({meta.get('files_in_part', 0)} files)\n")
        else:
            lines.append("")

    # D10 — Seção de Mapeamento Global
    mapping = report_data.get("optval_mapping", {})
    if mapping:
        lines.append("## 🔤 Variable Mapping (Opt-Val)\n")
        lines.append("| Original | Suggested |")
        lines.append("|:---|:---|")
        for orig, sug in mapping.items():
            lines.append(f"| `{orig}` | `{sug}` |")
        lines.append("")

    eco = report_data.get("economic_summary", {})
    lines.append("## 📊 Project Summary\n")
    lines.append(f"- **Files Scanned:** {eco.get('total_files_scanned', 0)}")
    lines.append(f"- **Files in Report:** {eco.get('total_files_in_report', 0)}")
    if meta and meta.get("total_parts", 1) > 1:
        lines.append(f"- **Files in Part:** {meta.get('files_in_part', 0)}")
    lines.append(f"- **Avg Complexity:** {eco.get('average_complexity_in_report', 0):.2f}")
    lines.append(f"- **Debt Tags:** {eco.get('total_debt_tags_in_report', 0)}")
    if "total_graph_edges" in eco:
        lines.append(f"- **Graph Edges:** {eco.get('total_graph_edges', 0)} (Depth: {eco.get('graph_depth', 0)})")
    lines.append("")

    glossary = report_data.get("god_glossary", {})
    if glossary:
        lines.append("## 🏛️ God Glossary\n")
        for god, desc in glossary.items():
            lines.append(f"- **{god}**: {desc}")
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
        if debt > 0 or mpot > 0:
            lines.append(f"- **⚠️ Technical Debt:** {debt} tags, {mpot} ProDeNov violations")

        graph_n = f.get('graph_neighbors', [])
        if graph_n:
            lines.append("- **Graph Neighbors:**")
            for neighbor in graph_n:
                lines.append(f"  - `{neighbor}`")

        src = f.get('source_minified')
        if src and include_source:
            lang = MD_LANG.get(Path(path).suffix.lower(), '')
            fence = _md_fence(src)
            lines.append(f"\n{fence}{lang}")
            lines.append(src)
            lines.append(f"{fence}\n")
        else:
            lines.append("")

    md_output = _md_path(output_path)
    content = "\n".join(lines)

    try:
        with open(md_output, 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
    except Exception as e:
        console.print(f"[red]✘ Falha ao gerar MD: {e}[/red]")
        return

    console.print(f"\n[bold magenta]🤖 Dossiê Markdown Gerado: {md_output}[/bold magenta]")

def _save_llm_report(report_data, output_path, console, include_source=False, no_docstrings=False):
    """Traduz o JSON arquitetural para um formato XML bem indentado e legível (PASC 11.0)."""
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
        if meta.get("total_parts", 1) > 1:
            lines.append(f'  <part>{meta.get("part")}</part>')
            lines.append(f'  <total_parts>{meta.get("total_parts")}</total_parts>')
            lines.append(f'  <files_in_part>{meta.get("files_in_part", 0)}</files_in_part>')
            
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
            if classes:
                lines.append(f'      <classes>{", ".join(str(c) for c in classes)}</classes>')
            
            funcs = f.get('functions', [])
            if funcs:
                # 🛡️ Se -s (source) ou -nd (no-docstrings) está ativo, formata lista compacta
                if include_source or no_docstrings:
                    funcs_str = []
                    for fn in funcs:
                        if isinstance(fn, str): 
                            funcs_str.append(fn)
                        elif isinstance(fn, dict): 
                            funcs_str.append(str(fn.get('name', 'unknown')))
                        else: 
                            funcs_str.append(str(getattr(fn, 'name', fn)))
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
                            else:
                                lines.append(f'        <function name="{fn}"></function>')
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
            if debt > 0 or mpot > 0:
                lines.append(f'      <technical_debt tags="{debt}" mpot_violations="{mpot}" />')
            
            graph_n = f.get('graph_neighbors', [])
            if graph_n:
                lines.append('      <graph_neighbors>')
                for neighbor in graph_n:
                    lines.append(f'        <neighbor>{neighbor}</neighbor>')
                lines.append('      </graph_neighbors>')
            
            src = f.get('source_minified')
            trunc = f.get('source_truncated_at')
            if src:
                safe_src = src.replace(']]>', ']]]]><![CDATA[>')
                attr = f' truncated_at="{trunc}"' if trunc else ''
                lines.append(f'      <source_code{attr}><![CDATA[')
                for code_line in safe_src.splitlines():
                    lines.append(code_line)
                lines.append('      ]]></source_code>')
            
            lines.append('    </file>')
        
        lines.append('  </codebase_map>')
        lines.append('</doxoade_nexus_report>')

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))
            
        console.print(f"\n[bold magenta]🤖 Dossiê LLM-Ready Gerado: {output_path}[/bold magenta]")

        from doxoade.commands.intelligence_systems.intelligence_truncation import verify_dossier_integrity
        is_intact, msg = verify_dossier_integrity(output_path)
        if not is_intact:
            console.print(f"[bold red]⚠️ [ANÚBIS] {msg}[/bold red]")
        else:
            console.print(f"[bold green]✔ [MA'AT] Dossiê gravado com integridade validada. {msg}[/bold green]")

def _run_analyze_coverage(scan_paths, cli_excludes, verbose, ext_excludes, level):
    """Auditoria de Cobertura: Blacklist, Extensões e Integridade de Parsing (Nexus Scan)."""
    from doxoade.commands.intelligence_systems.intelligence_engine import analyze_file_chief
    from doxoade.commands.intelligence_systems.intelligence_utils import get_ignore_spec
    from rich.table import Table
    
    scan_paths = scan_paths if scan_paths else ('.',)
    root = _find_project_root(os.getcwd())
    
    console = Console()

    extra_patterns = []
    for excl in cli_excludes:
        normalized = excl.replace('\\', '/')
        excl_abs = os.path.abspath(excl)
        if os.path.exists(excl_abs):
            normalized = os.path.relpath(excl_abs, root).replace('\\', '/')
        if normalized and not normalized.endswith('/'):
            normalized += '/'
        extra_patterns.append(normalized)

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
        if os.path.isfile(p_abs):
            all_files_raw.append(p_abs)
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
                if ext:
                    unsupported_exts[ext] = unsupported_exts.get(ext, 0) + 1
                continue
                
            stats["target"] += 1
            
            # CAMADA 3: Integridade de Parsing
            try:
                res = analyze_file_chief(f_abs, root, source=True)  # ← força source
                if res.get("source_minified"):
                    stats["with_source"] += 1
                if res.get("error"):
                    stats["failed"] += 1
                    failures.append({"file": rel_path, "reason": res["error"]})
                elif res.get("status") == "corrupt":
                    stats["corrupt"] += 1
                    failures.append({"file": rel_path, "reason": "Syntax/Parse Error (AST failed)"})
                else:
                    stats["success"] += 1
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
        for ext, count in sorted_exts:
            ext_table.add_row(ext if ext else "[dim](sem extensão)[/dim]", str(count))
            
        console.print(ext_table)
        console.print("[dim]💡 Dica: Para adicionar suporte nativo, crie um analisador (ex: intelligence_java.py) e adicione a extensão em `VALID_EXTS` no `intelligence_engine.py` e aqui na auditoria.[/dim]")

    # Validação Final
    total_processed = stats["success"] + stats["failed"] + stats["corrupt"]
    if total_processed == stats["target"]:
        console.print("\n[bold green]🎯 VEREDICTO: 100% dos arquivos alvo foram processados pelo motor.[/bold green]")
    else:
        console.print("\n[bold red]⚠️ VEREDICTO: Houve perda de arquivos no pipeline de parsing![/bold red]")

    # Detalhes (Verbose)
    if verbose:
        if ignored_files:
            console.print(f"\n[bold yellow]📂 Arquivos Ignorados pela Blacklist ({len(ignored_files)}):[/bold yellow]")
            for f in ignored_files[:10]: 
                console.print(f"  [dim]- {f}[/dim]")
            if len(ignored_files) > 10:
                console.print(f"  [dim]... e mais {len(ignored_files) - 10} arquivos.[/dim]")
                
        if failures:
            console.print(f"\n[bold red]🐞 Arquivos com Falha de Parsing ({len(failures)}):[/bold red]")
            fail_table = Table(show_header=True, header_style="bold red")
            fail_table.add_column("Arquivo")
            fail_table.add_column("Motivo")
            for f in failures:
                fail_table.add_row(f["file"], f["reason"])
            console.print(fail_table)

def _strip_ansi(text: str) -> str:
    return ANSI_ESCAPE.sub('', text) if text else ""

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
    if m:
        return [l.strip().lstrip('- ') for l in m.group(1).split('\n') if l.strip().startswith(('doxoade', '-'))]
    return []

def _cmd_to_xml(cmd, name: str) -> ET.Element:
    """Converte um comando Click diretamente em XML compacto (sem dict intermediário)."""
    elem = ET.Element("cmd", name=name)
    
    desc = _strip_ansi(cmd.help or "").strip()
    if desc:
        elem.set("desc", desc)
    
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
                if d not in ("Sentinel.UNSET", "None", "", "False"):
                    attrs["default"] = d
            
            ET.SubElement(elem, "opt", **attrs)
    
    # Subcomandos (recursão)
    if isinstance(cmd, click.MultiCommand):
        ctx = click.Context(cmd)
        for sub_name in cmd.list_commands(ctx):
            sub_cmd = cmd.get_command(ctx, sub_name)
            if sub_cmd:
                elem.append(_cmd_to_xml(sub_cmd, sub_name))
    
    return elem

def generate_manifest():
    """Gera o manifesto XML compacto e salva automaticamente com blindagem de I/O."""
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
        if cmd:
            root.append(_cmd_to_xml(cmd, cmd_name))
            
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
        try:
            out_path.unlink() # Tenta deletar o arquivo travado
        except PermissionError:
            click.secho(f"⚠️ [ANÚBIS] Arquivo travado por outro programa. Feche-o (ex: Notepad++) e tente novamente.", fg="yellow")
            return

    try:
        out_path.write_text(xml_str, encoding="utf-8")
        cmd_count = len(list(root.iter("cmd")))
        line_count = xml_str.count('\n') + 1
        click.secho(f"✅ [THOTH] Manifesto gerado: {out_path}", fg="green", bold=True)
        click.secho(f"   📦 {cmd_count} comandos | {line_count} linhas | {len(xml_str)//1024}KB", fg="cyan")
    except OSError as e:
        raise RuntimeError(f"🚨 [ANÚBIS] Falha crítica ao gravar em '{out_path}'. Detalhes: {e}")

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

    # Teste 3: _split_output_path e _split_report_files
    print("\n[TESTE 3] _split_output_path / _split_report_files")
    assert _split_output_path(_md_path("exemplo"), 1, 2) == "exemplo_1.md"
    assert _split_output_path(_md_path("exemplo"), 2, 2) == "exemplo_2.md"
    assert _split_output_path(_md_path("exemplo"), 1, 1) == "exemplo.md"

    sample_entries = [
        {"path": "a.py", "source_minified": "x" * 1000},
        {"path": "b.py", "source_minified": "y" * 400},
        {"path": "c.py", "source_minified": "z" * 400},
    ]
    parts = _split_report_files(sample_entries, 2, include_source=True)
    assert len(parts) == 2
    assert sum(len(p) for p in parts) == 3  # nenhum arquivo perdido ou duplicado
    print("[OK] Teste 3 passou")
    
    print("\n[✔] Todos os testes de intelligence passaram!")

    # Teste 4: _save_report ponta a ponta com -F (split_files=2)
    print("\n[TESTE 4] _save_report com -F (MD, XML, JSON)")
    from io import StringIO
    quiet_console = Console(file=StringIO(), force_terminal=False)
    sample_report_files = [
        {
            "path": "alpha.py", "god_assignment": "Zeus", "complexity": 5,
            "status": "stable", "functions": ["f1"], "debt_tags": [],
            "mpot_4_violations": 0, "source_minified": "def f1():\n    return 1\n" * 40,
        },
        {
            "path": "beta.py", "god_assignment": "Anúbis", "complexity": 3,
            "status": "stable", "functions": ["f2"], "debt_tags": [],
            "mpot_4_violations": 0, "source_minified": "def f2():\n    return 2\n" * 10,
        },
        {
            "path": "gamma.py", "god_assignment": "Hades", "complexity": 2,
            "status": "stable", "functions": ["f3"], "debt_tags": [],
            "mpot_4_violations": 0, "source_minified": "def f3():\n    return 3\n" * 10,
        },
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        base_out = os.path.join(tmpdir, "exemplo")

        # 4a) Markdown
        _save_report(
            sample_report_files, base_out, tmpdir, concat=False, focus=None,
            ai_export=False, md_export=True, console=quiet_console,
            include_source=True, split_files=2,
        )
        md1 = Path(f"{base_out}_1.md").read_text(encoding="utf-8")
        md2 = Path(f"{base_out}_2.md").read_text(encoding="utf-8")
        assert "## 🏛️ God Glossary" in md1, "Parte 1 MD deve conter God Glossary"
        assert "## 🏛️ God Glossary" not in md2, "Parte 2 MD NÃO deve conter God Glossary"
        assert "Part 1/2" in md1 and "Part 2/2" in md2, "Cabeçalhos de parte ausentes no MD"

        # 4b) XML (--ai-export)
        _save_report(
            sample_report_files, base_out, tmpdir, concat=False, focus=None,
            ai_export=True, md_export=False, console=quiet_console,
            include_source=True, split_files=2,
        )
        xml1_path = f"{base_out}_llm_1.xml"
        xml2_path = f"{base_out}_llm_2.xml"
        assert verify_dossier_integrity(xml1_path)[0], "XML parte 1 inválido"
        assert verify_dossier_integrity(xml2_path)[0], "XML parte 2 inválido"
        assert "<god_glossary>" in Path(xml1_path).read_text(encoding="utf-8")
        assert "<god_glossary>" not in Path(xml2_path).read_text(encoding="utf-8")

        # 4c) JSON
        _save_report(
            sample_report_files, base_out, tmpdir, concat=False, focus=None,
            ai_export=False, md_export=False, console=quiet_console,
            include_source=False, split_files=2,
        )
        j1 = json.loads(Path(f"{base_out}_1.json").read_text(encoding="utf-8"))
        j2 = json.loads(Path(f"{base_out}_2.json").read_text(encoding="utf-8"))
        assert "god_glossary" in j1 and "god_glossary" not in j2
        assert len(j1["codebase_map"]) + len(j2["codebase_map"]) == 3
    print("[OK] Teste 4 passou")
