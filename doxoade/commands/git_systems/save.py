# -*- coding: utf-8 -*-
# doxoade/commands/git_systems/save.py
"""
Comando Save - v81.0 Gold + SimilarityMatcher Integration.
Gatekeeper Ma'at (Produção) & Anúbis (Infraestrutura).
NOVO: Sugestões automáticas de correção via SimilarityMatcher.
"""
import sys
import doxoade.tools.aegis.nexus_db as sqlite3  # noqa
import re
import os
import click
import subprocess
from datetime import datetime, timezone
from typing import Dict, Any, Tuple, Set, List
from rich.console import Console
from pathlib import Path
from doxoade.commands.check import run_check_logic
from doxoade.core_database import get_db_connection
from doxoade.tools.display    import _present_results
from doxoade.tools.doxcolors  import Fore, Style
from doxoade.tools.git        import _run_git_command
from doxoade.tools.filesystem import is_ignored
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.tools.alexandria.engine import alexandria_write, alexandria_flush
from doxoade.commands.git_systems.git_feature import get_features_summary, clear_features, load_features
from doxoade.commands.impact_systems.impact_contracts import (
    analyze_contracts_from_file,
)
from doxoade.commands.impact_systems.impact_utils import path_to_module_name
from doxoade.tools.git.pre_commit_guard import scan_merge_markers, format_report

version = ''

def _suggest_fixes(staged_files: List[str], auto_apply: bool = False) -> int:
    """
    Sugere correções automáticas para arquivos staged usando SimilarityMatcher.
    
    Parâmetros:
    -----------
    staged_files : List[str]
        Lista de arquivos staged para commit.
    auto_apply : bool
        Se True, aplica correções automaticamente sem confirmação.
    
    Retorna:
    --------
    int
        Número de correções aplicadas.
    """
    try:
        from doxoade.commands.lazarus_systems.save_integration import SaveIntegration
        
        integration = SaveIntegration()
        suggestions = integration.analyze_staged_files(staged_files)
        
        if not suggestions:
            click.echo(f"{Fore.GREEN}✔ Nenhuma correção automática sugerida.{Style.RESET_ALL}")
            return 0
        
        click.echo(f"\n{Fore.CYAN}🔍 {len(suggestions)} sugestão(ões) de correção encontrada(s):{Style.RESET_ALL}")
        
        applied = integration.apply_corrections(suggestions, auto_apply=auto_apply)
        
        # Força flush para persistir qualquer aprendizado
        alexandria_flush(timeout=5.0)
        
        return applied
        
    except Exception as e:
        click.echo(f"{Fore.YELLOW}⚠ Falha ao sugerir correções: {e}{Style.RESET_ALL}")
        return 0

def _build_semantic_commits(analysis, message):
    """Monta a lista de commits semânticos a partir da análise inteligente."""
    cats = analysis['categories']
    summary = analysis['summary']
    
    commits = []
    
    if summary['structural_moves'] > 0:
        commits.append({
            'type': 'refactor',
            'message': 'refactor(architecture): reorganiza módulos em subsistemas',
            'files': [m['from'] for m in cats['STRUCTURAL_MOVE']] + [m['to'] for m in cats['STRUCTURAL_MOVE']],
        })
    
    if summary['real_changes'] > 0 or summary['real_deletes'] > 0:
        commits.append({
            'type': 'feat',
            'message': message or 'feat: atualizações de funcionalidade',
            'files': cats['REAL_CHANGE'] + cats['REAL_DELETE'],
        })
    
    if summary['eol_noise'] > 0:
        commits.append({
            'type': 'chore',
            'message': 'chore: normaliza EOLs e whitespace',
            'files': cats['EOL_NOISE'],
        })
    
    if summary['untracked'] > 0:
        commits.append({
            'type': 'chore',
            'message': 'chore: adiciona novos arquivos não rastreados',
            'files': cats['UNTRACKED'],
        })
    
    return commits

def _get_staged_python_files(git_root):
    """Filtra o Stage contra lixo, testes e arquivos deletados."""
    res = _run_git_command(['diff', '--name-only', '--cached', '--diff-filter=AMR', '--', '*.py'], capture_output=True)
    if not res:
        return []
    
    valid = []
    for f in res.splitlines():
        p = os.path.normpath(os.path.join(git_root, f.strip())).replace('\\', '/')
        # Só permite arquivos que não estão no ignore e não são testes/diagnósticos
        if os.path.isfile(p) and not is_ignored(p, git_root):
            if not any(x in p for x in ['regression_tests', 'diagnostic', 'fixtures']):
                valid.append(p)
    
    return valid

def _heavy_scan_staged(git_root: str, limite: int) -> dict:
    """Arquivos pesados atualmente no stage (todos os tipos, não só .py)."""
    raw = _run_git_command(['diff', '--name-only', '--cached', '--diff-filter=AMR'],
                           capture_output=True, silent_fail=True) or ''
    pesados = {}
    for c in (l.strip() for l in raw.splitlines() if l.strip()):
        p = Path(git_root) / c
        if p.is_file() and not p.is_symlink() and p.stat().st_size >= limite:
            pesados[c] = p.stat().st_size
    return pesados


def _heavy_gate(git_root: str, console: Console, min_mb: float) -> bool:
    """
    🏋️ [HEAVY] Sensor de peso integrado ao save.
    - Lixo conhecido novo (checkpoint-*, .old, .bak...): ignora sozinho (com backup).
    - Demais pesados: o dev decide um a um ([i]gnorar / [m]anter / [s]air).
    Retorna True para prosseguir com o commit, False para abortar.
    """
    from doxoade.commands.git_systems.git_heavy import MB, _git, _aplicar, _regra_segura

    pesados = _heavy_scan_staged(git_root, int(min_mb * MB))
    if not pesados:
        console.print(f'[bold green]✔ [HEAVY] Stage limpo: nada acima de {min_mb:g} MB.[/bold green]')
        return True

    console.print(f'\n[bold red]🏋️ [HEAVY] {len(pesados)} arquivo(s) >= {min_mb:g} MB no stage:[/bold red]')
    for c, t in sorted(pesados.items(), key=lambda x: -x[1]):
        console.print(f'   {t / MB:>8.1f} MB │ {c}')

    # Index atual (para rm --cached) x HEAD (rastreados de verdade, para o aviso)
    no_index = set(filter(None, _git(['ls-files', '-z'], git_root).split('\0')))
    head_raw = _run_git_command(['ls-tree', '-r', '--name-only', 'HEAD'],
                                capture_output=True, silent_fail=True) or ''
    no_head = {l.strip() for l in head_raw.splitlines() if l.strip()}

    seguros, duvidas = [], []
    for c in sorted(pesados):
        regra = None if c in no_head else _regra_segura(c)
        if regra:
            seguros.append(regra)
        else:
            duvidas.append(c)
    seguros = sorted(set(seguros))

    mudou = False
    if seguros:
        console.print('[bold yellow]⚖️ [HEAVY] Lixo conhecido: ignorando automaticamente '
                      '(backup em .doxoade/git_recovery)[/bold yellow]')
        for r in seguros:
            console.print(f'   [green]+ {r}[/green]')
        _aplicar(Path(git_root), seguros, no_index)
        mudou = True

    for c in duvidas:
        aviso = ' (rastreado: ignorar APAGA nas outras máquinas no pull)' if c in no_head else ''
        r = click.prompt(f'{c}{aviso}\n  [i]gnorar, [m]anter, [s]air',
                         type=click.Choice(['i', 'm', 's']), default='m', show_default=False)
        if r == 's':
            console.print('[bold red]✖ Commit cancelado pelo usuário (sensor de peso).[/bold red]')
            return False
        if r == 'i':
            _aplicar(Path(git_root), [c], no_index)
            mudou = True

    if mudou:
        # As regras novas do .gitignore também precisam entrar no commit
        _run_git_command(['add', '.gitignore'], silent_fail=True)
    return True


def _heavy_preview(git_root: str, console: Console, min_mb: float) -> None:
    """Prévia somente leitura (dry-run do --alfa): o que o sensor analisaria."""
    from doxoade.commands.git_systems.git_heavy import MB, _locais
    try:
        locais, _ = _locais(Path(git_root), int(min_mb * MB))
    except Exception:
        return
    if not locais:
        console.print(f'[bold green]✔ [HEAVY] Prévia: nada acima de {min_mb:g} MB no disco.[/bold green]')
        return
    console.print(f'\n[bold yellow]🏋️ [HEAVY] Prévia: {len(locais)} arquivo(s) >= {min_mb:g} MB '
                  f'entrariam na análise do commit:[/bold yellow]')
    for c, t in sorted(locais.items(), key=lambda x: -x[1]):
        console.print(f'   {t / MB:>8.1f} MB │ {c}')


def _process_finding_for_learning(cursor: sqlite3.Cursor, finding: sqlite3.Row, 
                                  modified_files: Set[str], new_commit_hash: str, 
                                  project_path: str) -> bool:
    """
    Analisa um finding individual e, se resolvido no commit, registra a solução.
    MPoT-5: Contratos de validação de entrada implementados.
    """
    if cursor is None or finding is None or modified_files is None:
        raise ValueError('Parâmetros de banco ou dados de commit inválidos.')
    
    file_path = finding['file']
    if not file_path:
        return False
    
    normalized_path = file_path.replace('\\', '/')
    if normalized_path not in modified_files:
        return False
    
    corrected_content = _run_git_command(['show', f'{new_commit_hash}:{normalized_path}'], 
                                         capture_output=True, silent_fail=True)
    if not corrected_content:
        return False
    
    alexandria_write("""
        INSERT OR REPLACE INTO solutions 
        (finding_hash, stable_content, commit_hash, project_path, timestamp, file_path, message, error_line) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        finding['finding_hash'], 
        corrected_content, 
        new_commit_hash, 
        project_path, 
        datetime.now(timezone.utc).isoformat(), 
        file_path, 
        finding['message'], 
        finding['line']
    ))
    
    return True

def _learn_solutions_from_commit(new_commit_hash: str, project_path: str):
    """
    Orquestra o aprendizado de soluções a partir de um commit recém-criado.
    Removido parâmetro 'logger' não utilizado (Fix Deepcheck).
    """
    console = Console()
    console.print('\n[bold cyan]--- [LEARN] Buscando soluções para aprender... ---[/bold cyan]')
    
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        modified_files_str = _run_git_command(['diff-tree', '--no-commit-id', '--name-only', '-r', new_commit_hash], 
                                              capture_output=True, silent_fail=True) or ''
        modified_files = set((f.strip().replace('\\', '/') for f in modified_files_str.splitlines()))
        
        if not modified_files:
            return
        
        cursor.execute("""
            SELECT DISTINCT f.finding_hash, f.file, f.line, f.message, f.category
            FROM findings f
            JOIN events e ON f.event_id = e.id
            WHERE e.project_path = ?
            AND f.severity IN ('CRITICAL', 'ERROR')
            AND datetime(e.timestamp) > datetime('now', '-1 day')
            AND f.finding_hash NOT IN (SELECT finding_hash FROM solutions WHERE project_path = ?)
        """, (project_path, project_path))
        
        findings = cursor.fetchall()
        
        learned_count = 0
        for f in findings:
            if _process_finding_for_learning(cursor, f, modified_files, new_commit_hash, project_path):
                learned_count += 1
                console.print(f"   [green] > Solução aprendida:[/green] {f['message'][:50]}...")
            
            _abstract_and_learn_template(cursor, {'message': f['message'], 'category': f['category']})
        
        conn.commit()
        
        if learned_count > 0:
            console.print(f'[bold green][GÊNESE] {learned_count} nova(s) solução(ões) integrada(s).[/bold green]')
    
    finally:
        if conn:
            conn.close()

def _get_template_for_message(message: str) -> Tuple[str, str, str]:
    """
    Mapeia mensagens de erro para padrões de templates.
    MPoT-7: Retorna tupla de strings vazias em vez de None para consistência.
    """
    if not message:
        return ('', '', '')
    
    rules = [
        (r"'(.+?)' imported but unused", "'<MODULE>' imported but unused", 'FIX_UNUSED_IMPORT', 'DEADCODE'),
        (r"redefinition of unused '(.+?)' from line \d+", "redefinition of unused '<VAR>' from line <LINE>", 'REMOVE_LINE', 'DEADCODE'),
        (r"f-string is missing placeholders", 'f-string is missing placeholders', 'REMOVE_F_PREFIX', 'STYLE'),
        (r"undefined name '(.+?)'", "undefined name '<VAR>'", 'ADD_IMPORT_OR_DEFINE', 'RUNTIME-RISK'),
        (r"Uso de 'except:' genérico", "Uso de 'except:' genérico detectado", 'FIX_BARE_EXCEPT', 'SECURITY'),
    ]
    
    for regex, pattern, template, category in rules:
        if re.search(regex, message):
            return (pattern, template, category)
    
    return ('', '', '')

def _abstract_and_learn_template(cursor: sqlite3.Cursor, concrete_finding: Dict[str, Any]) -> bool:
    """Extrai e persiste padrões abstratos de solução no banco de dados."""
    if cursor is None:
        raise ValueError('Cursor do banco de dados é obrigatório.')
    
    pattern, template, category = _get_template_for_message(concrete_finding.get('message', ''))
    
    if not pattern:
        return False
    
    cursor.execute('SELECT id, confidence FROM solution_templates WHERE problem_pattern = ?', (pattern,))
    existing = cursor.fetchone()
    
    if existing:
        alexandria_write('UPDATE solution_templates SET confidence = ? WHERE id = ?', 
                        (existing['confidence'] + 1, existing['id']))
    else:
        alexandria_write("""
            INSERT INTO solution_templates 
            (problem_pattern, solution_template, category, created_at) 
            VALUES (?, ?, ?, ?)
        """, (pattern, template, category, datetime.now(timezone.utc).isoformat()))
    
    return True

def _check_contract_violations(staged_python: list[str], git_root: str) -> list[dict]:
    """
    Verifica violações de contrato nos arquivos Python staged.
    Retorna lista de dicts:
        [{'file': str, 'module': str, 'violations': list[...]}]
    """
    from doxoade.commands.impact_systems.impact_contracts import (
        analyze_contracts_from_file,
    )
    from doxoade.commands.impact_systems.impact_utils import path_to_module_name
    
    results = []
    for py_file in staged_python:
        try:
            module_name = path_to_module_name(py_file, git_root)
        except Exception:
            module_name = py_file
        
        try:
            _, _, violations = analyze_contracts_from_file(py_file, module_name)
        except Exception as e:
            # Falha silenciosa: se o parser quebrar, não bloqueia commit
            continue
        
        if violations:
            results.append({
                'file': py_file,
                'module': module_name,
                'violations': violations,
            })
    
    return results

@click.command('save')
@click.argument('message', required=False)
@click.option('--local',    '-l', is_flag=True, help='Salva e comita apenas localmente (sem push para o remoto).')
@click.option('--archives', '-r', help='Lista arquivos de um commit.')
@click.option('--force',    '-f', is_flag=True, help='Força o commit ignorando erros de qualidade.')
@click.option('--smart',    '-s', is_flag=True, help='🧠 Analisa e propõe commits semânticos (DRY-RUN por padrão).')
@click.option('--apply',    '-ap', is_flag=True, help='🛠️ Executa os commits propostos pelo --smart (sem esta flag, apenas prévia).')
@click.option('--alfa',     '-al', is_flag=True, help='🏷️ Gera mensagem automática no padrão Alfa (Versão + Arquivos + Data).')
@click.option('--amend',    '-am', is_flag=True, help='✏️ Edita a mensagem do último commit (git commit --amend).')
@click.option('--skip-contracts', '-skc', is_flag=True, help='Pula a verificação de contratos públicos (Fase 5).')
@click.option('--force-merge', '-F', 'force_merge', is_flag=True, help='⚠️ Força o commit ignorando marcadores de merge (NÃO RECOMENDADO).')
@click.option('--force-ignore', is_flag=True, help='⚠️ Ignora violações do .gitignore (NÃO RECOMENDADO).')
@click.option('--purge-ignore', is_flag=True, help='Purga automaticamente arquivos que violam o .gitignore.')
@click.option('--remove-commit','-rc', help='Apaga o último commit.')
@click.option('--update-base',  '-ub', default='origin/main', show_default=True, help='Base usada para gerar resumo automático de atualização.')
@click.option('--branch', 'branch_target', help='Após salvar, faz merge local da branch atual para a branch alvo.')
@click.option('--merge', 'merge_target', help='Alias de --branch (ex.: --merge main).')
@click.option('--suggest-fixes', '-sf', is_flag=True, help='🔧 Sugere correções automáticas via SimilarityMatcher antes do commit.')
@click.option('--auto-fix', '-af', is_flag=True, help='🤖 Aplica correções automáticas sem confirmação (use com --suggest-fixes).')
@click.option('--skip-heavy', '-skh', is_flag=True, help='⏭️ Pula o sensor de peso (HEAVY).')
@click.option('--min-mb', type=click.FloatRange(min=0.001), default=3.0, show_default=True,
              help='🏋️ Threshold (MB) do sensor de peso no save.')
@click.pass_context
def save(ctx, message, local, archives, remove_commit, branch_target, merge_target,
         update_base, force, smart, apply, alfa, amend, skip_contracts, force_merge,
         force_ignore, purge_ignore, suggest_fixes, auto_fix, skip_heavy, min_mb):
    """Executa commit seguro com aprendizado automatizado."""
    console = Console()
    project_path = os.getcwd()
    
    # ═══ TRACKER DE FEATURES ═══
    tracker_features = load_features()
    tracker_text = get_features_summary()
    
    if tracker_features:
        console.print(f"\n[bold cyan]📝 [TRACKER] Features Acumuladas ({len(tracker_features)}):[/bold cyan]")
        for f in tracker_features:
            console.print(f"  [white]• {f['text']}[/white]")
        
        # Injeta no corpo da mensagem do commit
        if message:
            message = message + tracker_text
        else:
            message = f"feat: atualizações de rotina{tracker_text}"
    
    # ═══ ARQUIVISTA ═══
    if remove_commit or archives:
        from doxoade.commands.git_systems.git_archivist import GitArchivist
        archivist = GitArchivist(project_path)
        
        if remove_commit:
            if click.confirm(f'{Fore.RED}⚠️ APAGAR commit {remove_commit}?'):
                success, err = archivist.delete_commit(remove_commit)
                click.echo(Fore.GREEN + '✔ OK' if success else Fore.RED + f'✘ {err}')
            return
        
        if archives:
            success, data = archivist.list_commit_assets(archives)
            if success:
                for item in sorted(data, key=lambda x: x['size'], reverse=True):
                    click.echo(f"  {item['size']:>7.1f} KB │ {item['path']}")
            return
    
    # ═══ MOTORALFA: Automação do Padrão Doxoade ═══
    if alfa:
        from doxoade.tools.git import analyze_git_changes
        analysis = analyze_git_changes('.')
        message = _build_alfa_template(project_path, analysis, message)
        console.print(f'[bold gold3]🏷️ [SAVE] Padrão Doxoade Ativado:[/bold gold3] {message}')
        
        # 🔍 DRY-RUN POR PADRÃO: se não tem --apply, apenas mostra e sai
        if not apply:
            if not skip_heavy:
                git_root = (_run_git_command(['rev-parse', '--show-toplevel'],
                                            capture_output=True) or '.').strip()
                _heavy_preview(git_root, console, min_mb)
            console.print(f'[bold yellow]🔍 DRY-RUN concluído. Use --apply para commitar.[/bold yellow]')
            return
    
    # ═══ AMEND: Edita mensagem do último commit ═══
    if amend:
        if not message:
            click.echo(Fore.RED + 'Erro: --amend exige uma mensagem.')
            return
        
        console.print(f'[bold cyan]✏️ [AMEND] Editando mensagem do último commit...[/bold cyan]')
        
        if _run_git_command(['commit', '--amend', '-m', message]):
            console.print(f'[bold green]✔ Mensagem atualizada: {message}[/bold green]')
        else:
            click.echo(Fore.RED + '[ERRO] Falha ao editar commit.')
        return
    
    # ═══ SMART MODE: Commits Semânticos ═══
    if smart:
        from doxoade.tools.git import analyze_git_changes
        from doxoade.tools.doxcolors import Style
        
        analysis = analyze_git_changes('.')
        
        if analysis['total'] == 0:
            click.echo(Fore.GREEN + '[OK] Nada a commitar.')
            return
        
        summary = analysis['summary']
        click.echo(Fore.CYAN + '\n🧠 [SMART MODE] Análise de Mudanças:\n')
        click.echo(f"  📊 Total de arquivos: {analysis['total']}")
        click.echo(f"     ├─ Ruído EOL: {Fore.YELLOW}{summary['eol_noise']}{Style.RESET_ALL}")
        click.echo(f"     ├─ Movimentações: {Fore.CYAN}{summary['structural_moves']}{Style.RESET_ALL}")
        click.echo(f"     ├─ Mudanças reais: {Fore.GREEN}{summary['real_changes']}{Style.RESET_ALL}")
        click.echo(f"     └─ Deleções reais: {Fore.RED}{summary['real_deletes']}{Style.RESET_ALL}")
        
        commits_proposed = _build_semantic_commits(analysis, message)
        
        if not commits_proposed:
            click.echo(Fore.YELLOW + '[AVISO] Nenhuma categoria de commit identificada.')
            return
        
        for i, commit in enumerate(commits_proposed, 1):
            click.echo(f"\n  {i}. [{commit['type'].upper()}] {commit['message']}")
            click.echo(f"     Arquivos: {len(commit['files'])}")
            for f in commit['files'][:5]:
                click.echo(f"       - {f}")
            if len(commit['files']) > 5:
                click.echo(f"       ... e mais {len(commit['files']) - 5} arquivos")
        
        if not apply:
            click.echo(Fore.YELLOW + '\n🔍 DRY-RUN concluído. Nenhuma alteração foi aplicada.')
            click.echo(Fore.CYAN + '   > Use --apply para executar (ou --apply --force para pular a confirmação).')
            return
        
        if not force and not click.confirm(Fore.YELLOW + '\nAplicar estes commits semânticos?'):
            click.echo(Fore.YELLOW + '[CANCELADO] Operação abortada.')
            return
        
        applied = 0
        for commit in commits_proposed:
            click.echo(Fore.CYAN + f"\n▶ Commitando: {commit['message']}")
            
            if 'EOL' in commit['message']:
                # 🌊 Renormaliza o índice contra a regra nova (autocrlf/.gitattributes)
                _run_git_command(['add', '--renormalize', '--'] + commit['files'], silent_fail=True)
            else:
                for f in commit['files']:
                    _run_git_command(['add', f], silent_fail=True)
            
            if _run_git_command(['commit', '-m', commit['message']], silent_fail=True):
                applied += 1
            else:
                click.echo(Fore.RED + f'[ERRO] Falha no commit: {commit["message"]}')
        
        new_hash = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, silent_fail=True)
        
        if new_hash and applied:
            _learn_solutions_from_commit(new_hash, os.getcwd())
        
        click.echo(Fore.GREEN + f'\n✅ {applied}/{len(commits_proposed)} commits criados com sucesso!')
        return
    
    # ═══ SAVE NORMAL ═══
    with ExecutionLogger('save', project_path, ctx.params):
        current_branch = (_run_git_command(['branch', '--show-current'], capture_output=True) or '').strip()
        final_merge_target = merge_target or branch_target
        
        if branch_target and merge_target and (branch_target != merge_target):
            click.echo(Fore.RED + 'Erro: use apenas um alvo entre --branch e --merge (ou o mesmo valor em ambos).')
            sys.exit(1)
        
        if not message and final_merge_target:
            message = _build_update_message(current_branch or 'HEAD', final_merge_target, update_base)
            console.print(f'[bold cyan][SAVE] Mensagem automática gerada:[/bold cyan] {message}')
        
        if not message:
            click.echo(Fore.RED + 'Erro: Mensagem obrigatória para save (ou use --merge/--branch para gerar automático).')
            return
        
        pre_hash = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, silent_fail=True)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # 🐺 [ANÚBIS] SENSOR DE PRÉ-COMMIT — Guardião contra marcadores de merge
        # ═══════════════════════════════════════════════════════════════════════════════
        _run_git_command(['add', '.'])
        git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # 🐺 [ANÚBIS] SENSOR DE .GITIGNORE — Guardião contra vazamento de infra
        # ═══════════════════════════════════════════════════════════════════════════════
        from pathlib import Path
        if not force_ignore:
            from doxoade.tools.git.pre_commit_guard import scan_gitignore_violations, format_gitignore_report
            console.print("[bold cyan]🐺 [ANÚBIS] Verificando violações do .gitignore...[/bold cyan]")
            
            ignore_violations = scan_gitignore_violations(Path(git_root))
            
            if ignore_violations:
                report = format_gitignore_report(ignore_violations)
                console.print(report)
                
                if purge_ignore:
                    console.print("[bold yellow]⚖️ [ANÚBIS] Purgando arquivos violadores...[/bold yellow]")
                    for v in ignore_violations:
                        subprocess.run(
                            ['git', 'rm', '--cached', v['file']],
                            capture_output=True,
                            cwd=git_root
                        )
                    console.print(f"[bold green]✔ {len(ignore_violations)} arquivo(s) removido(s) do índice.[/bold green]")
                else:
                    console.print(f"[bold red]✖ Commit bloqueado: {len(ignore_violations)} violação(ões) do .gitignore.[/bold red]")
                    console.print("[yellow]  Use --purge-ignore para remover automaticamente ou --force-ignore para forçar.[/yellow]")
                    sys.exit(1)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # 🐺 [ANÚBIS] SENSOR DE PRÉ-COMMIT — Guardião contra marcadores de merge
        # ═══════════════════════════════════════════════════════════════════════════════
        from pathlib import Path
        if not force_merge:
            console.print("[bold cyan]🐺 [ANÚBIS] Escaneando working tree em busca de conflitos...[/bold cyan]")
            
            merge_findings = scan_merge_markers(Path(git_root))
            
            if merge_findings:
                report = format_report(merge_findings)
                console.print(report)
                
                # Conta conflitos reais vs falsos positivos
                real_conflicts = sum(1 for f in merge_findings if f["has_conflict"])
                
                if real_conflicts > 0:
                    console.print(f"[bold red]✖ Commit bloqueado: {real_conflicts} conflito(s) real(is) detectado(s).[/bold red]")
                    sys.exit(1)
                else:
                    # Falsos positivos: avisa mas permite continuar
                    console.print(f"[bold yellow]⚠️ {len(merge_findings)} arquivo(s) com marcadores isolados (possível documentação).[/bold yellow]")
                    console.print("[yellow]  Prosseguindo... (use --force-merge para bloquear mesmo assim)[/yellow]\n")
        
        status_after_add = _run_git_command(['status', '--porcelain'], capture_output=True, silent_fail=True) or ''
        
        if not status_after_add.strip():
            console.print('[bold yellow][SAVE] Nada para salvar (working tree clean).[/bold yellow]')
            if final_merge_target:
                _auto_merge_local(current_branch, final_merge_target, merge_message=message, force=force)
            return

        # ═══════════════════════════════════════════════════════════════════════════════
        # 🏋️ [HEAVY] SENSOR DE PESO — resolve arquivos grandes antes do commit
        # ═══════════════════════════════════════════════════════════════════════════════
        if (not force) and (not skip_heavy):
            console.print(f'[bold cyan]🏋️ [HEAVY] Escaneando stage (threshold {min_mb:g} MB)...[/bold cyan]')
            if not _heavy_gate(git_root, console, min_mb):
                sys.exit(1)
            # O gate pode ter alterado .gitignore/index: re-sincroniza o status
            status_after_add = _run_git_command(['status', '--porcelain'],
                                                capture_output=True, silent_fail=True) or ''
            if not status_after_add.strip():
                console.print('[bold yellow][SAVE] Nada restou para salvar após o sensor de peso.[/bold yellow]')
                return
        
        staged_prod = _get_staged_python_files(git_root)
        
        from doxoade.dnm import DNM
        dnm = DNM(project_path)
        leaks = [os.path.relpath(f, git_root) for f in staged_prod if dnm.is_ignored(f)]
        
        if leaks and (not force):
            console.print('\n[bold yellow]⚖️ [ANÚBIS] Vazamento de Infra detectado![/bold yellow]')
            for l in leaks:
                console.print(f'   {Fore.RED}✘ {l}')
            
            if click.confirm('\nPurificar stage automaticamente?'):
                for l in leaks:
                    subprocess.run(['git', 'rm', '--cached', os.path.join(git_root, l)], capture_output=True)
                staged_prod = _get_staged_python_files(git_root)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # 🔍 [MACROTHON GUARD] — Sensor de Contratos via DSL (Cross & Intra Module)
        # ═══════════════════════════════════════════════════════════════════════════════
        if staged_prod and (not force) and (not skip_contracts):
            console.print("[bold cyan]🔍 [MACROTHON] Auditando contratos cross-module e intra-module...[/bold cyan]")
            
            from doxoade.tools.macrothon_guard import macrothon_check_staged
            macrothon_results = macrothon_check_staged(staged_prod, git_root)
            
            if macrothon_results:
                total_violations = sum(len(r['violations']) for r in macrothon_results)
                console.print(
                    f"\n[bold red]⚖️ [MACROTHON] {total_violations} violação(ões) de contrato detectada(s) "
                    f"em {len(macrothon_results)} arquivo(s):[/bold red]"
                )
                
                for r in macrothon_results:
                    rel_file = os.path.relpath(r['file'], git_root).replace('\\', '/')
                    console.print(f"\n   [yellow]📄 {rel_file}[/yellow]")
                    
                    for v in r['violations']:
                        sev_color = "red" if v['severity'] == 'ERROR' else "yellow"
                        icon = "✘" if v['severity'] == 'ERROR' else "⚠️"
                        
                        # Formata a linha do erro de forma limpa
                        line_info = f"L{v['line']}" if v['line'] > 0 else "L?"
                        callee_info = f"→ {v['callee']}" if v['callee'] else ""
                        
                        console.print(
                            f"     [{sev_color}]{icon} [{v['type']}][/{sev_color}] "
                            f"{line_info} {callee_info} ({v['detail']})"
                        )
                
                if not click.confirm(
                    '\nContinuar commit mesmo com violações de contrato detectadas pelo Macrothon?'
                ):
                    console.print('[bold red]✖ Commit cancelado pelo usuário.[/bold red]')
                    sys.exit(1)
                
                console.print('[yellow]⚠️ Prosseguindo com violações (usuário confirmou).[/yellow]')
            else:
                console.print('[bold green]✔ [MACROTHON] Nenhuma violação de contrato detectada.[/bold green]')
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # 🔧 [LAZARO] SimilarityMatcher — Sugestões de Correção Automática
        # ═══════════════════════════════════════════════════════════════════════════════
        if suggest_fixes and staged_prod:
            console.print("\n[bold cyan]🔧 [LÁZARO] Analisando arquivos staged para correções automáticas...[/bold cyan]")
            
            fixes_applied = _suggest_fixes(staged_prod, auto_apply=auto_fix)
            
            if fixes_applied > 0:
                console.print(f"[bold green]✔ {fixes_applied} correção(ões) aplicada(s). Re-stageando arquivos...[/bold green]")
                # Re-stageia os arquivos modificados
                for f in staged_prod:
                    _run_git_command(['add', f], silent_fail=True)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # 🚀 COMMIT
        # ═══════════════════════════════════════════════════════════════════════════════
        if not _run_git_command(['commit', '-m', message]):
            click.echo(Fore.RED + "[ERRO] Falha ao executar 'git commit'.")
            sys.exit(1)
        
        # 🏷️ ATUALIZAÇÃO AUTOMÁTICA DE VERSÃO
        if _update_version_file(git_root):
            _run_git_command(['add', 'doxoade/_version.py'], silent_fail=True)
            _run_git_command(['commit', '--amend', '--no-edit'], silent_fail=True)
            console.print(f'[bold cyan]🏷️ Versão atualizada em _version.py[/bold cyan]')
        
        console.print('[bold green]✔ Conhecimento sepultado com sucesso.[/bold green]')
        
        new_hash = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, silent_fail=True)
        
        if new_hash and new_hash != pre_hash:
            _learn_solutions_from_commit(new_hash, project_path)
        
        if final_merge_target:
            _auto_merge_local(current_branch, final_merge_target, merge_message=message, force=force)
        
        new_hash = _run_git_command(['rev-parse', 'HEAD'], capture_output=True)
        
        if new_hash:
            _capture_delta_knowledge(new_hash.strip(), ".")
        
        console.print('[bold green]\n[OK] Alfa 71.10: Commit finalizado e Gênese atualizada.[/bold green]')
        
        if not local:
            current_branch = _run_git_command(['branch', '--show-current'], capture_output=True) or 'main'
            current_branch = current_branch.strip()
            
            console.print(f"\n[bold cyan]🚀 [AUTO-PUSH] Enviando para origin/{current_branch}...[/bold cyan]")
            
            push_res = _run_git_command(['push', 'origin', current_branch], capture_output=True, silent_fail=True)
            
            if push_res is not None:
                console.print(f"[bold green]✔ [AUTO-PUSH] Código sincronizado com sucesso no origin/{current_branch}![/bold green]\n")
            else:
                console.print(f"[bold yellow]⚠️ [OFFLINE] Commit local seguro, mas o push falhou (sem conexão ou rejeitado pelo servidor).[/bold yellow]\n")
        else:
            console.print(f"\n[yellow]💾 [LOCAL] Salvo apenas localmente (--local ativado). Push ignorado.[/yellow]\n")
        
        is_dry_run = smart and not apply
        
        if tracker_features and not is_dry_run:
            clear_features()
            console.print("[bold green]✔ [TRACKER] Registro de features limpo para o próximo ciclo.[/bold green]")

def _build_update_message(source_branch: str, target_branch: str, base_ref: str='origin/main') -> str:
    """Gera mensagem de commit resumindo atualização desde a base."""
    logs = _run_git_command(['log', '--oneline', f'{base_ref}..HEAD'], capture_output=True, silent_fail=True) or ''
    
    subjects = []
    for line in logs.splitlines():
        clean = line.strip()
        if not clean:
            continue
        parts = clean.split(' ', 1)
        subjects.append(parts[1] if len(parts) > 1 else clean)
    
    if not subjects:
        return f'sync(save): atualização de {source_branch} para {target_branch}'
    
    title = f'sync(save): merge {source_branch} -> {target_branch} ({len(subjects)} atualização(ões))'
    body = ' | '.join(subjects[:4])
    
    if len(subjects) > 4:
        body += f' | +{len(subjects) - 4} adicionais'
    
    return f'{title} :: {body}'

def _verify_succession_integrity():
    """Garante que as tecnologias citadas no save v94 existam de fato."""
    if not any((f.endswith('.pyd') for f in os.listdir('.doxoade/vulcan/bin'))):
        return (False, 'Regressão detectada: Binários Vulcan ausentes.')
    
    if not os.path.exists('doxoade/commands/audit_systems/maat_engine.py'):
        return (False, "Regressão detectada: Ma'at Engine perdido.")
    
    return (True, 'Integridade de Sucessão confirmada.')

def _auto_merge_local(source_branch: str, target_branch: str, merge_message: str=None, force: bool=False) -> bool:
    """Faz merge local assistido de source -> target e retorna para source."""
    console = Console()
    
    if not source_branch or not target_branch:
        console.print('[bold yellow][SAVE] Merge automático ignorado: branch inválida.[/bold yellow]')
        return False
    
    if source_branch == target_branch:
        console.print(f'[bold yellow][SAVE] Branch de origem e destino são iguais: {source_branch}.[/bold yellow]')
        return False
    
    remote_names = (_run_git_command(['remote'], capture_output=True, silent_fail=True) or '').splitlines()
    
    if target_branch in [name.strip() for name in remote_names if name.strip()]:
        console.print(f"[bold red][SAVE] Alvo '{target_branch}' é um remote, não uma branch local. Use uma branch local (ex.: --merge main).[/bold red]")
        return False
    
    local_ref = f'refs/heads/{target_branch}'
    if not _run_git_command(['show-ref', '--verify', '--quiet', local_ref], silent_fail=True):
        console.print(f"[bold red][SAVE] Branch alvo '{target_branch}' não existe localmente.[/bold red]")
        return False
    
    if not force and (not click.confirm(f"Aplicar merge local de '{source_branch}' em '{target_branch}' agora?")):
        console.print('[bold yellow][SAVE] Merge automático cancelado.[/bold yellow]')
        return False
    
    console.print(f'[bold cyan][SAVE] Merge local automático: {source_branch} -> {target_branch}[/bold cyan]')
    
    if not _run_git_command(['checkout', target_branch]):
        console.print(f"[bold red][SAVE] Falha ao trocar para '{target_branch}'.[/bold red]")
        return False
    
    merge_args = ['merge', '--no-ff']
    
    if merge_message:
        merge_args.extend(['-m', merge_message])
    else:
        merge_args.append('--no-edit')
    
    merge_args.append(source_branch)
    
    merge_ok = _run_git_command(merge_args)
    
    if not merge_ok:
        console.print("[bold red][SAVE] Merge automático falhou. Use 'doxoade merge <branch>' para resolver conflitos.[/bold red]")
        _run_git_command(['checkout', source_branch], silent_fail=True)
        return False
    
    _run_git_command(['checkout', source_branch], silent_fail=True)
    console.print('[bold green][SAVE] Merge local concluído com sucesso.[/bold green]')
    
    return True

def _capture_delta_knowledge(new_commit_hash, project_path):
    """Minerador de Conhecimento em Tempo Real (v2 - Batch Optimized)."""
    from doxoade.core_database import get_db_connection
    import os
    
    conn = get_db_connection()
    
    query = "SELECT * FROM open_incidents WHERE project_path = ?"
    old_incidents = conn.execute(query, (os.path.abspath(project_path),)).fetchall()
    
    if not old_incidents:
        conn.close()
        return
    
    # Batch: pega TODAS as mudanças do commit em UMA única chamada
    try:
        cmd_diff = ["git", "diff", f"{new_commit_hash}^", new_commit_hash, "--unified=0"]
        res_diff = subprocess.run(cmd_diff, capture_output=True, text=True, 
                                  encoding='utf-8', errors='ignore')
        
        if res_diff.returncode != 0:
            conn.close()
            return
        
        # Parse do diff uma única vez
        changes = _parse_diff_output(res_diff.stdout)
        
        # Cruza com incidentes (O(1) lookup)
        for inc in old_incidents:
            f_path = inc['file_path']
            f_line = inc['line']
            
            if f_path in changes:
                file_changes = changes[f_path]
                
                # Busca a linha específica no diff
                if f_line in file_changes:
                    snippet_broken, snippet_fixed = file_changes[f_line]
                    
                    if snippet_broken and snippet_fixed and snippet_broken != snippet_fixed:
                        alexandria_write("""
                            UPDATE knowledge_lexicon 
                            SET snippet_broken = ?, snippet_fixed = ?, tags = 'AUTODIDATA'
                            WHERE finding_hash = ?
                        """, (snippet_broken, snippet_fixed, inc['finding_hash']))
    
    except Exception as e:
        import sys, os
        from traceback import print_tb as exc_trace
        exc_obj, exc_tb = sys.exc_info()
        f_name = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _capture_delta_knowledge\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
    
    conn.commit()
    conn.close()

def _parse_diff_output(diff_text):
    """Parse git diff output em estrutura indexada (uma única passagem)."""
    changes = {}
    current_file = None
    current_hunk_old_start = 0
    current_hunk_new_start = 0
    
    for line in diff_text.splitlines():
        if line.startswith('+++ b/'):
            current_file = line[6:]
            changes[current_file] = {}
        
        elif line.startswith('@@'):
            # Parse hunk header: @@ -old_start,old_count +new_start,new_count @@
            import re
            match = re.search(r'@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
            if match:
                current_hunk_old_start = int(match.group(1))
                current_hunk_new_start = int(match.group(2))
        
        elif current_file and line.startswith('-') and not line.startswith('---'):
            # Linha removida
            old_line = current_hunk_old_start
            current_hunk_old_start += 1
            
            if old_line not in changes[current_file]:
                changes[current_file][old_line] = (line[1:].strip(), None)
            else:
                changes[current_file][old_line] = (line[1:].strip(), changes[current_file][old_line][1])
        
        elif current_file and line.startswith('+') and not line.startswith('+++'):
            # Linha adicionada
            new_line = current_hunk_new_start
            current_hunk_new_start += 1
            
            # Associa com a linha antiga mais próxima (heurística simples)
            for old_line in list(changes[current_file].keys())[-3:]:
                if changes[current_file][old_line][1] is None:
                    changes[current_file][old_line] = (changes[current_file][old_line][0], line[1:].strip())
                    break
    
    return changes

def _get_last_alfa_version(git_root='.'):
    """Extrai a última versão Alfa do histórico Git."""
    log = _run_git_command(['log', '--grep=[Aa]lfa', '-1', '--format=%s'], capture_output=True, silent_fail=True, cwd=git_root)
    
    if not log:
        log = _run_git_command(['log', '-1', '--format=%s'], capture_output=True, silent_fail=True, cwd=git_root)
    
    match = re.search(r'[Aa]lfa\s+(\d+)', log or '')
    return int(match.group(1)) if match else 847

def _get_total_commits(git_root='.'):
    """Conta o número total de commits no repositório."""
    count = _run_git_command(['rev-list', '--count', 'HEAD'], capture_output=True, silent_fail=True, cwd=git_root)
    return int(count) if count and count.isdigit() else 0

def _build_alfa_template(git_root, analysis, user_msg=None):
    """Gera a mensagem padrão Doxoade: Alfa [V+1] (+N arquivos) : YMD... : Resumo"""
    last_v = _get_last_alfa_version(git_root)
    total_files = analysis['total'] if analysis else 0
    next_v = last_v + 1 + total_files
    today = datetime.now().strftime('%Y.%m.%d')
    
    # Constrói resumo automático inteligente se o usuário não fornecer
    if not user_msg:
        parts = []
        
        if analysis:
            cats = analysis['categories']
            
            if cats.get('STRUCTURAL_MOVE'):
                dirs = set(p.split('/')[1].replace('_systems', '').upper() for p in [m['to'] for m in cats['STRUCTURAL_MOVE']] if len(p.split('/')) > 2)
                if dirs:
                    parts.append(f"{', '.join(dirs)} - Refatoração estrutural")
            
            if cats.get('REAL_CHANGE'):
                parts.append(f"{len(cats['REAL_CHANGE'])} modificações reais")
            
            if cats.get('UNTRACKED'):
                parts.append(f"{len(cats['UNTRACKED'])} novos módulos")
        
        user_msg = " | ".join(parts) if parts else "Manutenção e atualizações gerais"
    
    return f"Alfa {next_v} (+{total_files} arquivos) : YMD {today} : {user_msg}"

def _update_version_file(git_root: str) -> bool:
    """🏷️ Sincroniza doxoade/_version.py com o número total de commits (Hades-Link)."""
    from pathlib import Path
    
    count = _run_git_command(['rev-list', '--count', 'HEAD'], capture_output=True, silent_fail=True, cwd=git_root)
    
    if not count or not count.isdigit():
        return False
    
    version_file = Path(git_root) / 'doxoade' / '_version.py'
    
    if not version_file.exists():
        return False
    
    # Escreve os dois nomes: __init__.py importa `version`, mas o padrão histórico é `__version__`
    new_content = (
        "# doxoade/doxoade/_version.py\n"
        f"version = '{count}.0'\n"
        f"__version__ = '{count}.0'\n"
    )
    
    try:
        version_file.write_text(new_content, encoding='utf-8')
        return True
    except Exception:
        return False
