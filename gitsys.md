# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-19T20:47:35.408645+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 29
- **Files in Report:** 29
- **Avg Complexity:** 28.52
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

### ⚡ [Dionísio] `doxoade/commands/git_systems/git_archivist.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** __init__, nuclear_purge, remove_files_from_commit, delete_commit, _is_dirty, _is_head, list_commit_assets

```python
import subprocess
import sys
import os
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.filesystem import _get_venv_python_executable
class GitArchivist:
    def __init__(self, root): self.root = root
    def nuclear_purge(self, patterns: list, dry_run: bool=False):
        os.chdir(self.root)
        python_exe = _get_venv_python_executable(self.root) or sys.executable
        cmd = [python_exe, '-m', 'git_filter_repo', '--force']
        if dry_run: cmd.append('--analyze')
        for p in patterns:
            p = p.replace('\\', '/')
            if '*' in p: cmd.extend(['--path-glob', p])
            else: cmd.extend(['--path', p])
        cmd.append('--invert-paths')
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', shell=False)
            if res.returncode == 0: return (True, 'O passado foi reescrito. Histórico purificado.')
            else: return (False, res.stderr)
        except Exception as e: return (False, str(e))
    def remove_files_from_commit(self, commit_hash, files: list):
        print(f'{Fore.YELLOW}🧪 Iniciando cirurgia no commit {commit_hash}...{Style.RESET_ALL}')
        if self._is_dirty(): return (False, 'Working tree está suja. Faça save ou stash antes da cirurgia.')
        try:
            is_head = self._is_head(commit_hash)
            if is_head:
                for f in files: subprocess.run(['git', 'reset', 'HEAD^', f], check=True, capture_output=True)
                subprocess.run(['git', 'commit', '--amend', '--no-edit'], check=True, capture_output=True)
                return (True, 'Arquivos removidos do commit HEAD.')
            else: return (False, 'Modificar commits antigos via CLI exige Rebase Interativo (Feature em Lab).')
        except Exception as e: return (False, str(e))
    def delete_commit(self, commit_hash):
        if not self._is_head(commit_hash): return (False, 'Por segurança, só é permitido apagar o último commit (HEAD) via CLI.')
        try:
            subprocess.run(['git', 'reset', '--soft', 'HEAD^'], check=True)
            return (True, 'Commit desfeito. As mudanças voltaram para o Stage (Prontas para novo save).')
        except Exception as e: return (False, str(e))
    def _is_dirty(self):
        res = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        return bool(res.stdout.strip())
    def _is_head(self, commit_hash):
        head_hash = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        return head_hash.startswith(commit_hash) or commit_hash.lower() == 'head'
    def list_commit_assets(self, commit_hash, show_all=False):
        target = commit_hash if commit_hash else 'HEAD'
        try:
            from doxoade.dnm import DNM
            dnm = DNM(self.root)
            cmd = ['git', 'ls-tree', '-r', '-l', target]
            res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            if res.returncode != 0: return (False, f"Commit '{target}' não encontrado.")
            files_data = []
            for line in res.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 5:
                    size_bytes = int(parts[3]) if parts[3].isdigit() else 0
                    path = parts[4]
                    if not show_all and dnm.is_ignored(os.path.join(self.root, path)): continue
                    files_data.append({'path': path, 'size': size_bytes / 1024, 'type': os.path.splitext(path)[1]})
            return (True, files_data)
        except Exception as e: return (False, str(e))
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_branch.py`
- **Complexity:** 36 | **Status:** stable
- **Functions:** _get_current_branch, _get_default_base_branch, _render_branches_table, branch
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import re
import click
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
def _get_current_branch():
    branch = _run_git_command(['branch', '--show-current'], capture_output=True)
    return (branch or '').strip()
def _get_default_base_branch():
    for candidate in ('main', 'master'):
        if _run_git_command(['rev-parse', '--verify', candidate], capture_output=True, silent_fail=True): return candidate
    return 'main'
def _render_branches_table():
    fmt = '%(if)%(HEAD)%(then)*%(else) %(end)%(refname:short)\t%(upstream:short)\t%(objectname:short)\t%(contents:subject)'
    raw = _run_git_command(['for-each-ref', 'refs/heads', f'--format={fmt}'], capture_output=True) or ''
    if not raw.strip():
        click.echo('(sem branches)')
        return
    click.echo(Fore.WHITE + Style.BRIGHT + 'HEAD Branch                 Upstream                      Hash     Subject' + Style.RESET_ALL)
    for line in raw.splitlines():
        parts = line.split('\t')
        branch_col = parts[0] if len(parts) > 0 else ''
        upstream_col = parts[1] if len(parts) > 1 and parts[1] else '-'
        hash_col = parts[2] if len(parts) > 2 else '-'
        subject_col = parts[3] if len(parts) > 3 else '-'
        click.echo(f'{branch_col:<28} {upstream_col:<29} {hash_col:<8} {subject_col}')
@click.command('branch')
@click.pass_context
@click.option('--list', 'list_branches', is_flag=True, help='Lista branches locais com rastreamento.')
@click.option('--create', help='Cria uma branch e já faz checkout nela.')
@click.option('--switch', 'switch_to', help='Troca para uma branch existente.')
@click.option('--delete', 'delete_branch', help='Remove uma branch local.')
@click.option('--force-delete', is_flag=True, help='Força remoção da branch local (--delete).')
@click.option('--cleanup-merged', is_flag=True, help='Remove branches já mergeadas no branch base.')
@click.option('--base', default=None, help='Branch base para análises de merge (padrão: main/master).')
@click.option('--drop-commits', type=int, help='Apaga os últimos N commits da branch atual (reset --hard HEAD~N).')
@click.option('--origin', 'origin_guard', help='Publica HEAD em origin/<base> com guarda de hash remoto (ex.: --origin b935a7f).')
@click.option('--yes', is_flag=True, help='Não pede confirmação em operações destrutivas.')
def branch(ctx, list_branches, create, switch_to, delete_branch, force_delete, cleanup_merged, base, drop_commits, origin_guard, yes):
    with ExecutionLogger('branch', '.', ctx.params) as logger:
        if list_branches:
            click.echo(Fore.CYAN + '--- [BRANCH] Status das branches locais ---')
            _run_git_command(['fetch', '--all', '--prune'], capture_output=True, silent_fail=True)
            _render_branches_table()
            return
        if create:
            click.echo(Fore.CYAN + f"Criando branch '{create}'...")
            if not _run_git_command(['checkout', '-b', create]):
                logger.add_finding('error', 'Falha ao criar branch.')
                sys.exit(1)
            click.echo(Fore.GREEN + f"[OK] Branch '{create}' criada e selecionada.")
            return
        if switch_to:
            click.echo(Fore.CYAN + f"Trocando para branch '{switch_to}'...")
            if not _run_git_command(['checkout', switch_to]):
                logger.add_finding('error', 'Falha ao trocar de branch.')
                sys.exit(1)
            click.echo(Fore.GREEN + '[OK] Branch ativa atualizada.')
            return
        if delete_branch:
            current = _get_current_branch()
            if delete_branch == current:
                click.echo(Fore.RED + '[ERRO] Não é permitido remover a branch atual.')
                sys.exit(1)
            if not yes and (not click.confirm(Fore.YELLOW + f"Confirma remoção da branch local '{delete_branch}'?")):
                click.echo(Fore.YELLOW + '[BRANCH] Operação cancelada.')
                return
            delete_flag = '-D' if force_delete else '-d'
            if not _run_git_command(['branch', delete_flag, delete_branch]):
                logger.add_finding('error', f'Falha ao remover branch {delete_branch}.')
                sys.exit(1)
            click.echo(Fore.GREEN + f"[OK] Branch '{delete_branch}' removida.")
            return
        if cleanup_merged:
            base_branch = base or _get_default_base_branch()
            click.echo(Fore.CYAN + f"Limpando branches já mergeadas em '{base_branch}'...")
            merged = _run_git_command(['branch', '--merged', base_branch], capture_output=True) or ''
            candidates = []
            current = _get_current_branch()
            for line in merged.splitlines():
                branch_name = line.replace('*', '').strip()
                if branch_name and branch_name not in {base_branch, current}: candidates.append(branch_name)
            if not candidates:
                click.echo(Fore.GREEN + '[OK] Nenhuma branch mergeada para limpar.')
                return
            click.echo(Fore.YELLOW + 'Branches candidatas: ' + ', '.join(candidates))
            if not yes and (not click.confirm('Deseja remover todas essas branches locais?')):
                click.echo(Fore.YELLOW + '[BRANCH] Operação cancelada.')
                return
            removed = 0
            for name in candidates:
                if _run_git_command(['branch', '-d', name], silent_fail=True): removed += 1
            click.echo(Fore.GREEN + f'[OK] {removed} branch(es) removida(s).')
            return
        if drop_commits is not None:
            if drop_commits <= 0:
                click.echo(Fore.RED + '[ERRO] --drop-commits precisa ser maior que zero.')
                sys.exit(1)
            current = _get_current_branch() or 'HEAD'
            click.echo(Fore.RED + Style.BRIGHT + f"Modo destrutivo: apagar {drop_commits} commit(s) da branch '{current}'.")
            preview = _run_git_command(['log', '--oneline', f'-{drop_commits}'], capture_output=True, silent_fail=True) or ''
            if preview:
                click.echo(Fore.YELLOW + 'Commits que serão descartados:')
                click.echo(preview)
            if not yes and (not click.confirm('Confirma reset --hard? Esta ação não pode ser desfeita facilmente.')):
                click.echo(Fore.YELLOW + '[BRANCH] Operação cancelada.')
                return
            if not _run_git_command(['reset', '--hard', f'HEAD~{drop_commits}']):
                logger.add_finding('error', 'Falha ao apagar commits com reset --hard.')
                sys.exit(1)
            click.echo(Fore.GREEN + '[OK] Histórico local reescrito com sucesso.')
            return
        if origin_guard:
            base_branch = base or _get_default_base_branch()
            local_branch_ref = f'refs/heads/{base_branch}'
            remote_branch_ref = f'refs/remotes/origin/{base_branch}'
            has_local_base = bool(_run_git_command(['show-ref', '--verify', '--quiet', local_branch_ref], silent_fail=True))
            has_remote_base = bool(_run_git_command(['show-ref', '--verify', '--quiet', remote_branch_ref], silent_fail=True))
            if not (has_local_base or has_remote_base):
                if re.fullmatch('[0-9a-fA-F]{7,40}', base_branch):
                    click.echo(Fore.RED + "[ERRO] '--base' espera nome de branch, não hash de commit.")
                    click.echo(Fore.YELLOW + 'Exemplo correto: doxoade branch --base main --origin <hash_remoto>')
                else: click.echo(Fore.RED + f"[ERRO] Branch base '{base_branch}' não existe (local/remoto).")
                sys.exit(1)
            remote_ref = f'origin/{base_branch}'
            click.echo(Fore.CYAN + f'Sincronização segura: HEAD -> {remote_ref} (guard={origin_guard})')
            _run_git_command(['fetch', 'origin', base_branch], capture_output=True, silent_fail=True)
            remote_hash = _run_git_command(['rev-parse', remote_ref], capture_output=True, silent_fail=True)
            if not remote_hash:
                logger.add_finding('error', f'Falha ao ler hash remoto de {remote_ref}.')
                click.echo(Fore.RED + f'[ERRO] Não foi possível obter o hash atual de {remote_ref}.')
                sys.exit(1)
            remote_hash = remote_hash.strip()
            guard = origin_guard.strip().lower()
            guard_matches_remote = remote_hash.lower().startswith(guard)
            guard_is_local_anchor = False
            if not guard_matches_remote:
                guard_commit = _run_git_command(['rev-parse', '--verify', guard], capture_output=True, silent_fail=True)
                if guard_commit:
                    guard_commit = guard_commit.strip()
                    guard_is_local_anchor = bool(_run_git_command(['merge-base', '--is-ancestor', guard_commit, 'HEAD'], silent_fail=True))
            if not guard_matches_remote and (not guard_is_local_anchor):
                click.echo(Fore.RED + f'[ERRO] Guarda não confere com remoto nem com âncora local válida. Remoto atual: {remote_hash[:12]}')
                click.echo(Fore.YELLOW + "Dica 1: use o hash remoto atual: 'git log origin/{base} -n 1 --oneline'.".format(base=base_branch))
                click.echo(Fore.YELLOW + 'Dica 2: ou informe um commit local ancestral de HEAD como âncora de segurança.')
                sys.exit(1)
            if guard_is_local_anchor and (not guard_matches_remote): click.echo(Fore.YELLOW + '[BRANCH] Guarda interpretada como âncora local de HEAD (não como hash remoto atual).')
            if not yes:
                try:
                    if not click.confirm(f'Confirmar push seguro para origin/{base_branch} usando --force-with-lease?'):
                        click.echo(Fore.YELLOW + '[BRANCH] Operação cancelada.')
                        return
                except click.Abort:
                    click.echo(Fore.YELLOW + '[BRANCH] Confirmação abortada (modo não interativo?). Use --yes para prosseguir.')
                    return
            lease = f'refs/heads/{base_branch}:{remote_hash}'
            if not _run_git_command(['push', '--force-with-lease=' + lease, 'origin', f'HEAD:refs/heads/{base_branch}']):
                logger.add_finding('error', 'Falha no push seguro para origin.')
                click.echo(Fore.RED + '[ERRO] Push seguro falhou. O remoto pode ter mudado.')
                sys.exit(1)
            click.echo(Fore.GREEN + f'[OK] origin/{base_branch} atualizado com segurança.')
            return
        click.echo(ctx.get_help())
```

### ⚡ [Dionísio] `doxoade/commands/git_systems/git_bridge.py`
- **Complexity:** 1 | **Status:** stable
- **Functions:** __init__, display_issues

```python
import subprocess
from doxoade.tools.doxcolors import Fore, Style
class GitHubBridge:
    def __init__(self, root: str = '.'): self.root = root
    def display_issues(self):
        print(f"{Fore.CYAN}🪽 [HERMES-BRIDGE] Verificando issues do Olimpo...{Style.RESET_ALL}")
        try:
            res = subprocess.run(['gh', 'issue', 'list'], capture_output=True, text=True, cwd=self.root)
            if res.returncode == 0 and res.stdout.strip(): print(res.stdout)
            else: print(f"{Fore.YELLOW}Nenhuma issue encontrada ou GitHub CLI ('gh') não configurado.{Style.RESET_ALL}")
        except Exception as e: print(f"{Fore.YELLOW}GitHub CLI não detectado no PATH. ({e}){Style.RESET_ALL}")
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_clean.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** _read_gitignore, _find_mismatched_files, _untrack_files, git_clean

```python
import os
import sys
import fnmatch
import click
from doxoade.tools.doxcolors import Fore
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
__version__ = '37.3 Alfa (Hardening)'
def _read_gitignore(path, logger):
    gitignore_path = os.path.join(path, '.gitignore')
    if not os.path.exists(gitignore_path):
        logger.add_finding('error', 'Arquivo .gitignore não encontrado.')
        return None
    try:
        with open(gitignore_path, 'r', encoding='utf-8', errors='replace') as f: return [line.strip() for line in f if line.strip() and (not line.startswith('
    except IOError as e:
        logger.add_finding('error', f'Não foi possível ler o .gitignore: {e}')
        return None
def _find_mismatched_files(ignore_patterns, logger):
    tracked_files_str = _run_git_command(['ls-files'], capture_output=True)
    if tracked_files_str is None:
        logger.add_finding('error', 'Falha ao listar os arquivos rastreados pelo Git.')
        return None
    tracked_files = tracked_files_str.splitlines()
    files_to_remove = set()
    for pattern in ignore_patterns:
        normalized_pattern = pattern + '*' if pattern.endswith('/') else pattern
        matches = fnmatch.filter(tracked_files, normalized_pattern)
        files_to_remove.update(matches)
    return sorted(list(files_to_remove))
def _untrack_files(files_to_remove, logger):
    click.echo(Fore.CYAN + 'Removendo arquivos do índice do Git...')
    success_count = 0
    for f in files_to_remove:
        if _run_git_command(['rm', '--cached', f]): success_count += 1
    if success_count == len(files_to_remove):
        logger.add_finding('info', f'{success_count} arquivos removidos do rastreamento.', details=', '.join(files_to_remove))
        click.echo(Fore.GREEN + '\n[OK] Arquivos removidos do rastreamento.')
        click.echo(Fore.YELLOW + "Suas alterações foram preparadas (staged). Finalize com 'doxoade save'.")
        return True
    else:
        logger.add_finding('error', 'Ocorreu um erro ao remover um ou mais arquivos do índice.')
        click.echo(Fore.RED + '[ERRO] Falha ao remover um ou mais arquivos.')
        return False
@click.command('git-clean')
@click.pass_context
def git_clean(ctx):
    path = '.'
    arguments = ctx.params
    with ExecutionLogger('git-clean', path, arguments) as logger:
        click.echo(Fore.CYAN + '--- [GIT-CLEAN] Procurando por arquivos rastreados indevidamente ---')
        ignore_patterns = _read_gitignore(path, logger)
        if ignore_patterns is None: sys.exit(1)
        files_to_remove = _find_mismatched_files(ignore_patterns, logger)
        if files_to_remove is None: sys.exit(1)
        if not files_to_remove:
            click.echo(Fore.GREEN + '[OK] Nenhum arquivo rastreado indevidamente encontrado.')
            return
        click.echo(Fore.YELLOW + '\nArquivos rastreados que correspondem ao .gitignore:')
        for f in files_to_remove: click.echo(f'  - {f}')
        if click.confirm(Fore.RED + '\nDeseja parar de rastrear (untrack) TODOS estes arquivos?'):
            if not _untrack_files(files_to_remove, logger): sys.exit(1)
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_cmd.py`
- **Complexity:** 38 | **Status:** stable
- **Functions:** git_group, git_auto, _resolve_target_branch, pull_cmd, branch_cmd, issues_cmd, audit_deps
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os
import sys
import click
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from .git_feature import feature_cmd
from .git_merge import merge as merge_cmd
@click.group('git')
def git_group(): pass
git_group.add_command(feature_cmd, 'feature')
git_group.add_command(merge_cmd, 'merge')
@git_group.command('auto')
@click.option('--push/--no-push', '-p/-np', default=True, help='Envia commits locais automaticamente (Padrão: True).')
@click.option('--prefer', type=click.Choice(['remote', 'local', 'interactive']), default='remote', help='Estratégia padrão de resolução.')
@click.pass_context
def git_auto(ctx, push, prefer):
    from doxoade.commands.git_systems.git_engine import GitEngine
    engine = GitEngine(os.getcwd())
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🤖 [AUTOPILOT GIT] Iniciando Reconciliação Soberana (Pull + Push)...{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Estação Atual:{Fore.RESET} {Fore.YELLOW}{engine.get_station_name().upper()}{Fore.RESET}")
    click.echo(f"  {Fore.WHITE}Branch:{Fore.RESET} {engine.get_current_branch()}\n")
    res = engine.autopilot(prefer=prefer if prefer != 'interactive' else None, auto_push=push)
    if res['healed_merge']: click.echo(f"  {Fore.GREEN}✔ [AUTO-HEAL] Merge travado anterior foi limpo com segurança.{Style.RESET_ALL}")
    if res.get('healed_lan_branch'): click.echo(f"  {Fore.GREEN}✔ [AUTO-HEAL] {res['lan_msg']}{Style.RESET_ALL}")
    if res.get('cleaned_lan_branches'):
        branches_str = ", ".join(res['cleaned_lan_branches'])
        click.echo(f"  {Fore.GREEN}✔ [AUTO-HEAL] Branchs temporárias de LAN removidas: {branches_str}{Style.RESET_ALL}")
    if res['status'] == 'NETWORK_ERROR':
        click.echo(f"\n{Fore.RED}{Style.BRIGHT}✖ [REDE OFFLINE] {res['action_taken']}{Style.RESET_ALL}\n")
        click.echo(f"{Fore.YELLOW}💡 Dica: Verifique sua conexão com o servidor Git ou use 'git pull' nativo para debug.{Style.RESET_ALL}")
        return
    elif res['status'] == 'CONFLICT':
        from doxoade.commands.git_systems.git_merge import merge as run_merge
        ctx.invoke(run_merge)
        return
    elif res['status'] == 'PULLED': click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✔ [ATUALIZADO] {res['action_taken']}{Style.RESET_ALL}\n")
    elif res['status'] == 'AHEAD':
        if push:
            engine.autopilot(auto_push=True)
            click.echo(f"{Fore.GREEN}✔ Commits enviados automaticamente para o servidor!{Style.RESET_ALL}\n")
        else: click.echo(f"\n{Fore.YELLOW}ℹ [PENDENTE DE ENVIO] {res['action_taken']}{Style.RESET_ALL}")
    elif res['status'] == 'SYNCED': click.echo(f"{Fore.GREEN}✔ {res['action_taken']}{Style.RESET_ALL}\n")
def _resolve_target_branch(engine, requested_branch: str = None) -> str:
    if requested_branch: return requested_branch
    current = engine.get_current_branch()
    if current in ("dox-live", "dox-live-sync"):
        engine.normalize_transient_branches()
        current = engine.get_current_branch()
    remote_check = _run_git_command(
        ['ls-remote', '--heads', 'origin', current],
        capture_output=True,
        silent_fail=True,
        cwd=str(engine.root)
    )
    if remote_check and remote_check.strip(): return current
    for main_candidate in ('main', 'master'):
        main_ref = _run_git_command(
            ['ls-remote', '--heads', 'origin', main_candidate],
            capture_output=True,
            silent_fail=True,
            cwd=str(engine.root)
        )
        if main_ref and main_ref.strip(): return main_candidate
    return current or 'main'
@git_group.command('pull')
@click.option('--subscribe', '-s', is_flag=True, help='Subscreve todas as atualizações do servidor preservando modificações locais.')
@click.option('--force', '-f', is_flag=True, help='Força a sincronização global (Reset Hard).')
@click.option('--dry-run', is_flag=True, help='Apenas simula o pull sem aplicar no disco.')
@click.option('--apply', '-a', is_flag=True, default=True, help='Aplica as alterações no disco (Padrão: True).')
@click.option('--conflicts', '-c', is_flag=True, help='Exibe a Matriz de Colisão detalhada (Locais vs Remotos).')
@click.option('--diff', '-d', 'diff_file', is_flag=False, flag_value='ALL', default=None, help='Exibe o diff forense.')
@click.option('--file', '-p', 'target_files', multiple=True, help='Puxa/sobrescreve apenas os arquivos especificados.')
@click.option('--remote', '-r', default='origin', show_default=True, help='Remote de destino.')
@click.option('--branch', '-b', default=None, help='Branch específico (padrão: branch principal ou atual).')
@click.pass_context
def pull_cmd(ctx, subscribe, force, dry_run, apply, conflicts, diff_file, target_files, remote, branch):
    from doxoade.commands.git_systems.git_engine import GitEngine
    with ExecutionLogger('git_pull', os.getcwd(), ctx.params) as logger:
        engine = GitEngine(os.getcwd())
        engine.clean_transient_build_artifacts()
        target_branch = _resolve_target_branch(engine, branch)
        is_apply_mode = not dry_run
        if (Path(engine.root) / ".git" / "MERGE_HEAD").exists():
            click.echo(f"{Fore.YELLOW}{Style.BRIGHT}⚠ [AUTO-HEAL] Detectado merge inacabado bloqueando o Git.{Style.RESET_ALL}")
            if is_apply_mode or click.confirm("Deseja auto-curar o estado travado e prosseguir?"):
                engine.heal_stuck_merge()
                click.echo(f"{Fore.GREEN}✔ Estado restaurado com segurança. Continuando...{Fore.RESET}\n")
            else:
                click.echo(f"{Fore.RED}✖ Operação cancelada. Use 'doxoade merge --abort'.{Fore.RESET}")
                return
        fetch_ok, fetch_msg = engine.fetch_remote(remote=remote, branch=target_branch)
        if not fetch_ok:
            click.echo(f"\n{Fore.RED}{Style.BRIGHT}✖ [REDE OFFLINE] Não foi possível contatar '{remote}'.{Style.RESET_ALL}")
            click.echo(f"  ↳ Detalhe: {fetch_msg}\n")
            return
        click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}⚡ NEXUS-GIT :: SINCRONIZAÇÃO SOBERANA [{engine.get_station_name().upper()}]{Style.RESET_ALL}")
        click.echo(f"  {Fore.WHITE}Branch Alvo:{Fore.RESET} {Fore.YELLOW}{target_branch}{Fore.RESET} | {Fore.WHITE}Remote:{Fore.RESET} {remote}\n")
        current_local = engine.get_current_branch()
        if current_local != target_branch:
            click.echo(f"  {Fore.CYAN}ℹ [ESTAÇÃO] Alternando branch local: {current_local} -> {target_branch}{Fore.RESET}")
            _run_git_command(['checkout', target_branch], silent_fail=True, cwd=str(engine.root))
        if diff_file:
            if diff_file == 'ALL':
                click.echo(f"{Fore.CYAN}🔍 Diff Forense Global contra {remote}/{target_branch}:{Style.RESET_ALL}")
                diff_text = _run_git_command(['diff', f'{remote}/{target_branch}'], capture_output=True, cwd=str(engine.root)) or "Nenhuma diferença."
            else:
                click.echo(f"{Fore.CYAN}🔍 Diff Forense de '{diff_file}':{Style.RESET_ALL}")
                diff_text = engine.get_file_diff(diff_file, remote=remote, branch=target_branch)
            for line in diff_text.splitlines():
                if line.startswith('+'): click.echo(Fore.GREEN + line + Style.RESET_ALL)
                elif line.startswith('-'): click.echo(Fore.RED + line + Style.RESET_ALL)
                elif line.startswith('@@'): click.echo(Fore.CYAN + line + Style.RESET_ALL)
                else: click.echo(line)
            click.echo()
            return
        if subscribe:
            sub_report = engine.subscribe_safe_remote(remote=remote, branch=target_branch, apply_changes=is_apply_mode)
            if not is_apply_mode:
                click.echo(f"{Fore.YELLOW}{Style.BRIGHT}🔍 [DRY-RUN] PRÉVIA DE SUBSCRIÇÃO DO SERVIDOR (--subscribe){Style.RESET_ALL}")
                click.echo(f"  • Arquivos que serão subscritos do servidor: {Fore.GREEN}{sub_report['total_to_update']}{Fore.RESET}")
                click.echo(f"  • Modificações locais preservadas intactas : {Fore.CYAN}{len(sub_report['preserved_items'])}{Fore.RESET}")
                click.echo(f"\n{Fore.YELLOW}💡 Para efetivar no disco: doxoade git pull --subscribe --apply{Fore.RESET}\n")
                return
            click.echo(f"{Fore.GREEN}{Style.BRIGHT}✔ [APPLY] SUBSCRIÇÃO CONCLUÍDA!{Style.RESET_ALL}")
            click.echo(f"  • Arquivos atualizados: {len(sub_report['updated_files'])} | Preservados: {len(sub_report['preserved_items'])}\n")
            return
        if target_files:
            if not is_apply_mode:
                click.echo(f"{Fore.YELLOW}[DRY-RUN] Execute com --apply para puxar os {len(target_files)} arquivos selecionados.{Fore.RESET}\n")
                return
            res = engine.pull_selective_files(list(target_files), remote=remote, branch=target_branch, apply_changes=True)
            for f in res['success_files']: click.echo(f"  {Fore.GREEN}✔ Atualizado:{Fore.RESET} {f}")
            for f in res['failed_files']: click.echo(f"  {Fore.RED}✖ Falha:{Fore.RESET} {f}")
            return
        if force:
            report = engine.force_pull_reset(branch=target_branch, remote=remote, apply_changes=is_apply_mode)
            if not report['success']:
                click.echo(f"{Fore.RED}✖ Erro: {report.get('error')}{Fore.RESET}")
                sys.exit(1)
            if not is_apply_mode:
                click.echo(f"{Fore.YELLOW}[DRY-RUN] Use 'doxoade git pull --force --apply' para forçar o estado do servidor.{Fore.RESET}\n")
                return
            click.echo(f"{Fore.GREEN}✔ Reset Hard aplicado com backup prévio em .doxoade/git_recovery/.{Fore.RESET}\n")
            return
        engine.create_safety_snapshot(reason="pre_pull")
        report = engine.smart_pull_sync(remote=remote, branch=target_branch, apply_changes=is_apply_mode)
        if is_apply_mode:
            merge_res = _run_git_command(['merge', f'{remote}/{target_branch}', '--no-edit'], capture_output=True, cwd=str(engine.root))
            if merge_res: click.echo(f"{Fore.GREEN}✔ [PULL] Alterações de '{remote}/{target_branch}' integradas com sucesso!{Fore.RESET}\n")
            else:
                click.echo(f"{Fore.YELLOW}⚠ Conflito de merge detectado. Acionando assistente...{Fore.RESET}")
                from doxoade.commands.git_systems.git_merge import merge as run_merge
                ctx.invoke(run_merge)
@git_group.command('branch')
@click.option('--new', '-n', help='Cria uma nova branch.')
@click.option('--list', '-l', is_flag=True, help='Lista branches.')
@click.option('--done', '-d', help='Finaliza branch.')
def branch_cmd(new, list, done):
    from doxoade.commands.git_systems.git_flow import GitFlowManager
    flow = GitFlowManager(os.getcwd())
    if new: flow.create_branch(new)
    elif list: flow.list_branches()
    elif done: flow.finish_branch(done)
@git_group.command('issues')
@click.option('--sync', '-s', is_flag=True, help='Sincroniza issues.')
def issues_cmd(sync):
    from doxoade.commands.git_systems.git_bridge import GitHubBridge
    bridge = GitHubBridge(os.getcwd())
    bridge.display_issues()
@git_group.command('audit-deps')
@click.option('--fix', is_flag=True, help='Atualiza dependências vulneráveis.')
def audit_deps(fix):
    from doxoade.commands.git_systems.git_health import DependencyGuard
    guard = DependencyGuard(os.getcwd())
    guard.check_health(auto_fix=fix)
```

### ⚡ [Dionísio] `doxoade/commands/git_systems/git_engine.py`
- **Complexity:** 48 | **Status:** stable
- **Functions:** __init__, get_station_name, clean_transient_build_artifacts, autopilot, create_safety_snapshot, heal_stuck_merge, normalize_transient_branches, cleanup_transient_branches, get_current_branch, get_remote_tracking, is_dirty, fetch_remote, detect_collisions, smart_pull_sync, subscribe_safe_remote, get_file_diff, pull_selective_files, force_pull_reset
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import time
import shutil
import platform
import subprocess
from typing import Dict, Any, Tuple, Optional, List
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
class GitEngine:
    def __init__(self, root: Optional[str | Path] = None):
        self.root = Path(root or os.getcwd()).resolve()
        self.recovery_dir = self.root / ".doxoade" / "git_recovery"
    @staticmethod
    def get_station_name() -> str:
        name = platform.node().lower().replace(" ", "_").strip()
        return name if name else "station"
    def clean_transient_build_artifacts(self) -> None:
        transient_patterns = [
            "doxoade/tools/hermes_systems/native/.bridge_build_cache.json",
            "doxoade/tools/hermes_systems/native/hermes_async_log.dll",
        ]
        for pattern in transient_patterns:
            target = self.root / pattern
            if target.exists(): _run_git_command(['checkout', '--', pattern], capture_output=True, silent_fail=True, cwd=str(self.root))
    def autopilot(self, prefer: Optional[str] = None, auto_push: bool = True) -> Dict[str, Any]:
        station = self.get_station_name()
        branch = self.get_current_branch()
        remote = 'origin'
        remote_ref = f"{remote}/{branch}"
        self.clean_transient_build_artifacts()
        snapshot_dir = self.create_safety_snapshot(reason="autopilot")
        healed_merge = self.heal_stuck_merge()
        is_dirty = self.is_dirty()
        matrix = self.detect_collisions(remote=remote, branch=branch)
        report = {
            'station': station,
            'branch': branch,
            'ahead': 0,
            'behind': 0,
            'is_dirty': is_dirty,
            'collisions': matrix['collisions'],
            'healed_merge': healed_merge,
            'snapshot': str(snapshot_dir) if snapshot_dir else None,
            'status': 'SYNCED',
            'action_taken': ''
        }
        fetch_ok, fetch_msg = self.fetch_remote(remote=remote, branch=branch)
        if not fetch_ok:
            report['status'] = 'NETWORK_ERROR'
            report['action_taken'] = f"⚠️ Servidor inacessível. Impossível sincronizar agora. Detalhes: {fetch_msg}"
            return report
        rev_count_raw = _run_git_command(['rev-list', '--left-right', '--count', f'HEAD...{remote_ref}'], capture_output=True, silent_fail=True, cwd=str(self.root)) or '0\t0'
        parts = rev_count_raw.strip().split()
        report['ahead'] = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else 0
        report['behind'] = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if matrix['collisions']:
            report['status'] = 'CONFLICT'
            if prefer == 'remote':
                self.force_pull_reset(branch=branch, remote=remote, apply_changes=True)
                report['action_taken'] = "Conflito resolvido: arquivos do Servidor aceitos com sucesso."
            elif prefer == 'local':
                _run_git_command(['merge', '--abort'], silent_fail=True, cwd=str(self.root))
                report['action_taken'] = "Conflito resolvido: alterações locais preservadas intactas."
            return report
        if report['behind'] > 0:
            sync_res = self.smart_pull_sync(remote=remote, branch=branch, apply_changes=True)
            if sync_res['success']:
                report['status'] = 'PULLED'
                report['action_taken'] = f"Recebidos {report['behind']} commit(s) do servidor com sucesso."
            else:
                report['status'] = 'ERROR'
                report['action_taken'] = sync_res.get('action_summary', 'Falha no pull automático.')
            return report
        if report['ahead'] > 0:
            report['status'] = 'AHEAD'
            if auto_push:
                push_ok = _run_git_command(['push', remote, branch], capture_output=True, cwd=str(self.root))
                if push_ok: report['action_taken'] = f"Enviados {report['ahead']} commit(s) desta estação para o servidor."
                else: report['action_taken'] = "Falha ao enviar commits para o servidor."
            else: report['action_taken'] = f"Você tem {report['ahead']} commit(s) pronto(s) para subir."
            return report
        report['action_taken'] = "Repositório 100% atualizado e sincronizado."
        return report
    def create_safety_snapshot(self, reason: str = "pre_sync") -> Optional[Path]:
        try:
            status_raw = _run_git_command(['status', '--porcelain'], capture_output=True, cwd=str(self.root))
            if not status_raw or not status_raw.strip(): return None  
            self.recovery_dir.mkdir(parents=True, exist_ok=True)
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            station = self.get_station_name()
            snapshot_dir = self.recovery_dir / f"snapshot_{station}_{timestamp}_{reason}"
            snapshot_dir.mkdir(parents=True, exist_ok=True)
            files_saved = 0
            for line in status_raw.splitlines():
                if len(line) > 3:
                    rel_path = line[3:].strip().strip('"').replace("\\", "/")
                    if " -> " in rel_path: rel_path = rel_path.split(" -> ")[1]
                    src_file = self.root / rel_path
                    if src_file.exists() and src_file.is_file():
                        dest_file = snapshot_dir / rel_path
                        dest_file.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(str(src_file), str(dest_file))
                        files_saved += 1
            snapshots = sorted(self.recovery_dir.glob("snapshot_*"), key=lambda p: p.stat().st_mtime)
            if len(snapshots) > 8:
                for old in snapshots[:-8]: shutil.rmtree(str(old), ignore_errors=True)
            return snapshot_dir if files_saved > 0 else None
        except Exception: return None
    def heal_stuck_merge(self) -> bool:
        merge_head = self.root / ".git" / "MERGE_HEAD"
        if not merge_head.exists(): return False
        self.create_safety_snapshot(reason="auto_heal_merge")
        ok = _run_git_command(['merge', '--abort'], capture_output=True, silent_fail=True, cwd=str(self.root))
        if not ok or merge_head.exists():
            try:
                merge_head.unlink(missing_ok=True)
                merge_msg = self.root / ".git" / "MERGE_MSG"
                merge_msg.unlink(missing_ok=True)
                merge_mode = self.root / ".git" / "MERGE_MODE"
                merge_mode.unlink(missing_ok=True)
            except Exception: pass
        return True
    def normalize_transient_branches(self) -> Tuple[bool, str]:
        current_branch = self.get_current_branch()
        if current_branch in ("dox-live", "dox-live-sync"):
            primary_branch = "main"
            if not _run_git_command(['rev-parse', '--verify', 'main'], capture_output=True, silent_fail=True, cwd=str(self.root)): primary_branch = "master"
            if self.is_dirty(): _run_git_command(['stash', 'push', '-m', 'auto_stash_lan_cleanup'], capture_output=True, silent_fail=True, cwd=str(self.root))
            _run_git_command(['checkout', primary_branch], capture_output=True, silent_fail=True, cwd=str(self.root))
            _run_git_command(['merge', current_branch, '--no-edit'], capture_output=True, silent_fail=True, cwd=str(self.root))
            _run_git_command(['stash', 'pop'], capture_output=True, silent_fail=True, cwd=str(self.root))
            _run_git_command(['branch', '-D', current_branch], capture_output=True, silent_fail=True, cwd=str(self.root))
            return True, f"Branch temporária '{current_branch}' normalizada e fundida em '{primary_branch}'."
        return False, ""
    def cleanup_transient_branches(self) -> List[str]:
        cleaned = []
        for branch in ["dox-live", "dox-live-sync"]:
            exists = _run_git_command(['rev-parse', '--verify', branch], capture_output=True, silent_fail=True, cwd=str(self.root))
            if exists:
                current = self.get_current_branch()
                if current == branch: continue 
                _run_git_command(['branch', '-D', branch], capture_output=True, silent_fail=True, cwd=str(self.root))
                cleaned.append(branch)
        return cleaned
    def get_current_branch(self) -> str:
        branch = _run_git_command(['branch', '--show-current'], capture_output=True, cwd=str(self.root))
        if branch and branch.strip(): return branch.strip()
        head = _run_git_command(['rev-parse', '--short', 'HEAD'], capture_output=True, cwd=str(self.root))
        return (head or 'HEAD').strip()
    def get_remote_tracking(self, branch: str) -> Optional[str]:
        tracking = _run_git_command(
            ['rev-parse', '--abbrev-ref', f'{branch}@{{u}}'],
            capture_output=True,
            silent_fail=True,
            cwd=str(self.root)
        )
        return tracking.strip() if (tracking and tracking.strip()) else None
    def is_dirty(self) -> bool:
        status = _run_git_command(['status', '--porcelain'], capture_output=True, cwd=str(self.root))
        return bool(status and status.strip())
    def fetch_remote(self, remote: str = "origin", branch: Optional[str] = None) -> Tuple[bool, str]:
        cmd = ['fetch', remote, '--prune']
        if branch: cmd.append(branch)
        res = _run_git_command(cmd, capture_output=True, cwd=str(self.root))
        if res is not None: return (True, "Fetch realizado com sucesso.")
        return (False, f"Falha ao executar fetch em {remote}.")
    def detect_collisions(self, remote: str = 'origin', branch: Optional[str] = None) -> Dict[str, Any]:
        current_branch = branch or self.get_current_branch()
        remote_ref = f"{remote}/{current_branch}"
        status_raw = _run_git_command(['status', '--porcelain'], capture_output=True, cwd=str(self.root)) or ''
        local_dirty: Dict[str, str] = {}
        for line in status_raw.splitlines():
            if line.strip():
                code = line[:2].strip()
                path = line[3:].strip().strip('"').replace('\\', '/')
                local_dirty[path] = code
        diff_raw = _run_git_command(
            ['diff', '--name-status', f'HEAD..{remote_ref}'],
            capture_output=True,
            silent_fail=True,
            cwd=str(self.root)
        ) or ''
        remote_changes: Dict[str, str] = {}
        for line in diff_raw.splitlines():
            if line.strip():
                parts = line.split('\t')
                code = parts[0][0]
                path = parts[1].strip().strip('"').replace('\\', '/')
                remote_changes[path] = code
        collisions = []
        for f, loc_code in local_dirty.items():
            if f in remote_changes:
                collisions.append({
                    'file': f,
                    'local_status': loc_code,
                    'remote_status': remote_changes[f]
                })
        safe_remote = [
            {'file': f, 'remote_status': code}
            for f, code in remote_changes.items()
            if f not in local_dirty
        ]
        local_only = [
            {'file': f, 'local_status': code}
            for f, code in local_dirty.items()
            if f not in remote_changes
        ]
        return {
            'remote_ref': remote_ref,
            'branch': current_branch,
            'collisions': collisions,
            'safe_remote': safe_remote,
            'local_only': local_only,
            'total_collisions': len(collisions),
            'total_safe_remote': len(safe_remote),
            'total_local_only': len(local_only)
        }
    def smart_pull_sync(self, remote: str = 'origin', branch: Optional[str] = None, apply_changes: bool = True) -> Dict[str, Any]:
        target_branch = branch or self.get_current_branch()
        remote_ref = f"{remote}/{target_branch}"
        self.clean_transient_build_artifacts()
        old_head = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, cwd=str(self.root)) or ''
        old_head = old_head.strip()
        self.fetch_remote(remote=remote, branch=target_branch)
        matrix = self.detect_collisions(remote=remote, branch=target_branch)
        report = {
            'success': True,
            'matrix': matrix,
            'old_head': old_head,
            'new_head': old_head,
            'commits_received': [],
            'diff_stat': '',
            'already_up_to_date': True,
            'action_summary': ''
        }
        if not apply_changes: return report
        self.create_safety_snapshot(reason="smart_pull")
        pull_res = _run_git_command(['merge', '--no-edit', remote_ref], capture_output=True, cwd=str(self.root))
        new_head = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, cwd=str(self.root)) or ''
        new_head = new_head.strip()
        report['new_head'] = new_head
        if old_head != new_head and old_head:
            report['already_up_to_date'] = False
            fmt = "%h [%an] %s"
            log_raw = _run_git_command(['log', f'--format={fmt}', f'{old_head}..{new_head}'], capture_output=True, cwd=str(self.root)) or ''
            report['commits_received'] = [l.strip() for l in log_raw.splitlines() if l.strip()]
            stat_raw = _run_git_command(['diff', '--shortstat', old_head, new_head], capture_output=True, cwd=str(self.root)) or ''
            report['diff_stat'] = stat_raw.strip()
            report['action_summary'] = f"{len(report['commits_received'])} commit(s) integrados."
        else:
            report['already_up_to_date'] = True
            report['action_summary'] = "Repositório já se encontra no topo do remoto."
        return report
    def subscribe_safe_remote(
        self,
        remote: str = 'origin',
        branch: Optional[str] = None,
        apply_changes: bool = False
    ) -> Dict[str, Any]:
        matrix = self.detect_collisions(remote=remote, branch=branch)
        remote_ref = matrix['remote_ref']
        safe_items = matrix['safe_remote']
        report = {
            'remote_ref': remote_ref,
            'total_to_update': len(safe_items),
            'safe_items': safe_items,
            'preserved_items': matrix['local_only'],
            'collisions_prevented': matrix['collisions'],
            'updated_files': [],
            'failed_files': [],
            'apply': apply_changes
        }
        if not apply_changes or not safe_items: return report
        self.create_safety_snapshot(reason="subscribe")
        batch_size = 20
        to_checkout = [item['file'] for item in safe_items if item['remote_status'] != 'D']
        to_delete = [item['file'] for item in safe_items if item['remote_status'] == 'D']
        for i in range(0, len(to_checkout), batch_size):
            batch = to_checkout[i:i + batch_size]
            cmd = ['checkout', remote_ref, '--'] + batch
            ok = _run_git_command(cmd, capture_output=True, cwd=str(self.root))
            if ok: report['updated_files'].extend(batch)
            else: report['failed_files'].extend(batch)
        for del_file in to_delete:
            del_path = self.root / del_file
            if del_path.exists():
                try:
                    os.remove(del_path)
                    report['updated_files'].append(del_file + " (Removido)")
                except Exception: report['failed_files'].append(del_file)
        return report
    def get_file_diff(self, file_path: str, remote: str = 'origin', branch: Optional[str] = None) -> str:
        current_branch = branch or self.get_current_branch()
        remote_ref = f"{remote}/{current_branch}"
        norm_path = file_path.replace('\\', '/')
        diff_out = _run_git_command(
            ['diff', f'{remote_ref}', '--', norm_path],
            capture_output=True,
            silent_fail=True,
            cwd=str(self.root)
        )
        return diff_out or "(Nenhuma diferença encontrada ou arquivo novo)"
    def pull_selective_files(
        self,
        files: List[str],
        remote: str = 'origin',
        branch: Optional[str] = None,
        apply_changes: bool = False
    ) -> Dict[str, Any]:
        current_branch = branch or self.get_current_branch()
        remote_ref = f"{remote}/{current_branch}"
        report = {
            'target_files': files,
            'remote_ref': remote_ref,
            'apply': apply_changes,
            'success_files': [],
            'failed_files': []
        }
        if not apply_changes: return report
        self.create_safety_snapshot(reason="selective_pull")
        for f in files:
            norm_path = f.replace('\\', '/')
            ok = _run_git_command(['checkout', remote_ref, '--', norm_path], capture_output=True, cwd=str(self.root))
            if ok: report['success_files'].append(norm_path)
            else: report['failed_files'].append(norm_path)
        return report
    def force_pull_reset(
        self,
        branch: Optional[str] = None,
        remote: str = 'origin',
        apply_changes: bool = False
    ) -> Dict[str, Any]:
        current_branch = branch or self.get_current_branch()
        remote_ref = f"{remote}/{current_branch}"
        fetch_ok, fetch_msg = self.fetch_remote(remote=remote, branch=current_branch)
        if not fetch_ok: return {'success': False, 'mode': 'APPLY' if apply_changes else 'DRY-RUN', 'error': fetch_msg}
        tracking = self.get_remote_tracking(current_branch)
        matrix = self.detect_collisions(remote=remote, branch=current_branch)
        report = {
            'branch': current_branch,
            'remote': remote,
            'remote_ref': remote_ref,
            'tracking_configured': bool(tracking),
            'matrix': matrix,
            'is_dirty': self.is_dirty(),
            'mode': 'APPLY' if apply_changes else 'DRY-RUN',
            'plan_executed': None,
            'success': True,
            'actions_taken': []
        }
        if not apply_changes: return report
        self.create_safety_snapshot(reason="force_pull_reset")
        try:
            if not tracking:
                _run_git_command(['branch', f'--set-upstream-to={remote_ref}', current_branch], capture_output=True, cwd=str(self.root))
                report['actions_taken'].append(f"Upstream vinculado: {remote_ref}")
            _run_git_command(['reset', '--hard', remote_ref], capture_output=True, cwd=str(self.root))
            report['actions_taken'].append(f"Reset Hard aplicado para {remote_ref}")
            report['plan_executed'] = "PLANO A (Standard Upstream + Hard Reset)"
            return report
        except Exception as err_plan_a:
            try:
                _run_git_command(['checkout', '-B', current_branch, remote_ref], capture_output=True, cwd=str(self.root))
                report['actions_taken'].append(f"[FALLBACK] Checkout forçado sobre {remote_ref}")
                report['plan_executed'] = f"PLANO B (Fallback: {err_plan_a})"
                return report
            except Exception as e: return {'success': False, 'error': str(e)}
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_feature.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** _get_features_path, load_features, save_features, add_feature, clear_features, get_features_summary, feature_cmd

```python
import os
import json
import click
from pathlib import Path
from datetime import datetime
from doxoade.tools.doxcolors import Fore, Style
FEATURES_FILE = ".doxoade/pending_features.json"
def _get_features_path(): return Path.cwd() / FEATURES_FILE
def load_features():
    path = _get_features_path()
    if path.exists():
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("features", [])
        except Exception: return []
    return []
def save_features(features):
    path = _get_features_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f: json.dump({"features": features}, f, indent=2, ensure_ascii=False)
def add_feature(text):
    features = load_features()
    features.append({
        "timestamp": datetime.now().isoformat(),
        "text": text
    })
    save_features(features)
def clear_features(): save_features([])
def get_features_summary():
    features = load_features()
    if not features: return ""
    lines = ["\n\n📝 Changelog Acumulado (Doxoade Tracker):"]
    for f in features: lines.append(f"- {f['text']}")
    return "\n".join(lines)
@click.command('feature')
@click.argument('text', required=False)
@click.option('--list', '-l', 'list_features', is_flag=True, help='Lista as features acumuladas.')
@click.option('--clear', '-c', is_flag=True, help='Limpa o registro de features acumuladas.')
def feature_cmd(text, list_features, clear):
    if clear:
        clear_features()
        click.echo(Fore.GREEN + "✔ Registro de features limpo com sucesso.")
        return
    if list_features or not text:
        features = load_features()
        if not features:
            click.echo(Fore.YELLOW + "Nenhuma feature acumulada no momento.")
            return
        click.echo(Fore.CYAN + f"📝 Features Acumuladas ({len(features)}):")
        for i, f in enumerate(features, 1): click.echo(f"  {Fore.WHITE}{i}. {f['text']} {Style.DIM}({f['timestamp'][:10]}){Style.RESET_ALL}")
        return
    add_feature(text)
    click.echo(Fore.GREEN + f"✔ Feature registrada: '{text}'")
    click.echo(Fore.CYAN + "💡 Ela será incluída automaticamente no próximo 'doxoade save'." + Style.RESET_ALL)
```

### ⚡ [Poseidon] `doxoade/commands/git_systems/git_flow.py`
- **Complexity:** 0 | **Status:** stable
- **Functions:** __init__, create_branch, list_branches

```python
import subprocess
from doxoade.tools.doxcolors import Fore, Style
class GitFlowManager:
    def __init__(self, root): self.root = root
    def create_branch(self, name):
        prefix = 'feature/' if not '/' in name else ''
        full_name = f'{prefix}{name}'
        print(f'{Fore.CYAN}🚀 Criando nova frente de trabalho: {full_name}{Style.RESET_ALL}')
        subprocess.run(['git', 'checkout', '-b', full_name])
    def list_branches(self):
        print(f'\n{Fore.WHITE}{Style.BRIGHT}🌿 Ramos da Árvore de Código:{Style.RESET_ALL}')
        subprocess.run(['git', 'branch', '-vv'])
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_health.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** __init__, check_health, _perform_rebuild_protocol

```python
import subprocess
import sys
import click
from doxoade.tools.doxcolors import Fore, Style
class DependencyGuard:
    def __init__(self, root): self.root = root
    def check_health(self, auto_fix=False):
        print(f'{Fore.CYAN}🛡  [DEPENDABOT-LOCAL] Analisando suprimentos...{Style.RESET_ALL}')
        python_exe = sys.executable
        try:
            print('   > Verificando vulnerabilidades (Safety Audit)...')
            res = subprocess.run([python_exe, '-m', 'safety', 'check', '-r', 'requirements.txt'], capture_output=True, text=True)
            if res.returncode != 0:
                print(Fore.RED + '   ✘ Vulnerabilidades encontradas!')
                print(Style.DIM + res.stdout)
            else: print(Fore.GREEN + '   ✔ Nenhuma vulnerabilidade conhecida detectada.')
            print('\n   > Verificando versões obsoletas...')
            res_out = subprocess.run([python_exe, '-m', 'pip', 'list', '--outdated'], capture_output=True, text=True)
            if res_out.stdout:
                print(Fore.YELLOW + '   ⚠ Dependências desatualizadas:')
                print(Style.DIM + res_out.stdout)
                if auto_fix: self._perform_rebuild_protocol()
            else: print(Fore.GREEN + '   ✔ Todas as dependências estão no Estado de Ouro.')
        except Exception as e: print(Fore.RED + f'   ✘ Falha no diagnóstico de dependências: {e}')
    def _perform_rebuild_protocol(self):
        if click.confirm(f"\n{Fore.CYAN}Deseja rodar o 'doxoade rebuild' para curar o ambiente?"): subprocess.run(['doxoade', 'rebuild'])
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_merge.py`
- **Complexity:** 47 | **Status:** stable
- **Functions:** open_conflicts_in_doxly, consolidate_merge, _get_conflicted_files, consolidate_merge, _parse_and_resolve_file, merge
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import os
import subprocess
from pathlib import Path
from doxoade.commands.check import run_check_logic
from doxoade.commands.git_systems.git_branch import branch
from doxoade.commands.lite_xl_systems.engine_lite_xl import LiteXLEngine
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.git.pre_commit_guard import scan_merge_markers, format_report 
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
def open_conflicts_in_doxly(conflicted_files):
    import os
    from doxoade.commands.lite_xl_systems.engine_lite_xl import LiteXLEngine
    click.echo(Fore.CYAN + "\n🚀 [DOXLY] Preparando Navegador de Conflitos...")
    abs_paths = [os.path.abspath(f).replace('\\', '/') for f in conflicted_files]
    files_str = ",".join(abs_paths)
    try:
        LiteXLEngine.send_command(f'doxoade:load-merge-conflicts "{files_str}"')
        click.echo(Fore.GREEN + f"✔ {len(conflicted_files)} arquivo(s) carregados no Navegador.")
    except Exception as e:
        click.echo(Fore.YELLOW + f"⚠ Falha ao enviar comando de navegação ({e}). Abrindo arquivos individualmente...")
        for fpath in abs_paths: LiteXLEngine.send_to_running_instance(fpath)
    click.echo(Fore.CYAN + "💡 Dica de Navegação:")
    click.echo(Fore.WHITE + "   [Alt+M] ou [Ctrl+. ] ➔ Próximo arquivo com conflito")
    click.echo(Fore.WHITE + "   [Alt+Shift+M] ou [Ctrl+,] ➔ Arquivo anterior")
    click.echo(Fore.YELLOW + "   Resolva os blocos <<<<<<< no editor, salve (Ctrl+S) e execute:")
    click.echo(Fore.WHITE + Style.BRIGHT + "   doxoade git merge --consolidate\n" + Style.RESET_ALL)
def consolidate_merge():
    conflicted = _get_conflicted_files()
    if conflicted:
        click.echo(Fore.RED + f"[ERRO] Ainda existem {len(conflicted)} arquivos marcados com conflito pelo Git:")
        for f in conflicted: click.echo(f"  - {f}")
        return False
    dirty_markers = []
    for root, _, files in os.walk('.'):
        if '.git' in root or 'venv' in root: continue
        for file in files:
            if file.endswith(('.py', '.lua', '.md', '.toml', '.c', '.h')):
                fp = os.path.join(root, file)
                try:
                    with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                        if '<<<<<<<' in f.read(): dirty_markers.append(fp)
                except Exception: pass
    if dirty_markers:
        click.echo(Fore.RED + Style.BRIGHT + "\n🚨 ATENÇÃO: Marcadores '<<<<<<<' ainda encontrados nos arquivos:")
        for dm in dirty_markers: click.echo(Fore.YELLOW + f"  ✖ {dm}")
        click.echo(Fore.RED + "Remova os marcadores antes de consolidar o merge!\n")
        return False
    click.echo(Fore.CYAN + "\n⚖️ [MA'AT] Auditando sintaxe dos arquivos resolvidos...")
    _run_git_command(['add', '-A'])
    _run_git_command(['commit', '--no-edit', '-m', "merge: resolução assistida de conflitos"])
    click.echo(Fore.GREEN + Style.BRIGHT + "✔ [SUCESSO] Merge consolidado e commit finalizado!\n")
    return True
def _get_conflicted_files():
    output = _run_git_command(['diff', '--name-only', '--diff-filter=U'], capture_output=True)
    if not output: return []
    return [f.strip() for f in output.splitlines()]
def consolidate_merge():
    console_print = click.echo
    conflicted = _get_conflicted_files()
    if conflicted:
        console_print(Fore.RED + f"[ERRO] O Git ainda marca {len(conflicted)} arquivo(s) como em conflito.")
        console_print(Fore.YELLOW + "Use 'doxoade git merge --ide' para resolvê-los ou 'git add <arquivo>' após editar.")
        return False
    console_print(Fore.CYAN + "\n⚖️ [ANÚBIS] Escaneando working tree em busca de marcadores de merge residuais...")
    git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True)
    merge_findings = scan_merge_markers(Path(git_root) if git_root else Path('.'))
    if merge_findings:
        report = format_report(merge_findings)
        console_print(report)
        real_conflicts = sum(1 for f in merge_findings if f["has_conflict"])
        if real_conflicts > 0:
            console_print(Fore.RED + Style.BRIGHT + "\n🚨 CONSOLIDAÇÃO BLOQUEADA: Marcadores de merge ainda presentes no código!")
            console_print(Fore.YELLOW + "💡 Abra os arquivos listados acima no Doxly, remova os blocos <<<<<<< / ======= / >>>>>>> e salve.")
            return False
    console_print(Fore.CYAN + "\n✅ [ANÚBIS] Nenhum marcador de merge detectado. Código limpo.")
    console_print(Fore.CYAN + "⚖️ [MA'AT] Finalizando merge...")
    _run_git_command(['add', '-A'])
    _run_git_command(['commit', '--no-edit', '-m', "merge: resolução assistida de conflitos"])
    console_print(Fore.GREEN + Style.BRIGHT + "\n✔ [SUCESSO] Merge consolidado e commit finalizado com segurança!\n" + Style.RESET_ALL)
    return True
def _parse_and_resolve_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f: lines = f.readlines()
    except IOError:
        click.echo(Fore.RED + f"[ERRO] Não foi possível ler '{filepath}'.")
        return False
    new_content = []
    i = 0
    resolved_count = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('<<<<<<<'):
            ours_block = []
            theirs_block = []
            marker_head = line.strip()
            i += 1
            while i < len(lines) and (not lines[i].startswith('=======')):
                ours_block.append(lines[i])
                i += 1
            i += 1
            while i < len(lines) and (not lines[i].startswith('>>>>>>>')):
                theirs_block.append(lines[i])
                i += 1
            marker_tail = lines[i].strip() if i < len(lines) else '>>>>>>> ???'
            click.echo(Fore.YELLOW + '\n' + '=' * 50)
            click.echo(Fore.YELLOW + f'CONFLITO DETECTADO EM: {filepath}')
            click.echo('=' * 50)
            click.echo(Fore.CYAN + '--- [1] LOCAL (Ours / HEAD) ---')
            for l in ours_block: click.echo(f'  {l.strip()}')
            click.echo(Fore.MAGENTA + '\n--- [2] REMOTO (Theirs / Incoming) ---')
            for l in theirs_block: click.echo(f'  {l.strip()}')
            choice = ''
            while choice not in ['1', '2', '3', '4']:
                click.echo(Fore.WHITE + '\nEscolha:')
                click.echo('  1. Manter LOCAL (O que eu fiz)')
                click.echo('  2. Aceitar REMOTO (O que veio do merge)')
                click.echo('  3. Manter AMBOS (Local primeiro, depois Remoto)')
                click.echo('  4. Pular (Editar manualmente depois)')
                choice = click.prompt('Opção', type=str)
            if choice == '1':
                new_content.extend(ours_block)
                resolved_count += 1
            elif choice == '2':
                new_content.extend(theirs_block)
                resolved_count += 1
            elif choice == '3':
                new_content.extend(ours_block)
                new_content.extend(theirs_block)
                resolved_count += 1
            elif choice == '4':
                new_content.append(marker_head + '\n')
                new_content.extend(ours_block)
                new_content.append('=======\n')
                new_content.extend(theirs_block)
                new_content.append(marker_tail + '\n')
                click.echo(Fore.YELLOW + '   > Bloco mantido com marcadores.')
        else: new_content.append(line)
        i += 1
    with open(filepath, 'w', encoding='utf-8') as f: f.writelines(new_content)
    return resolved_count > 0
@click.command('merge')
@click.pass_context
@click.argument('branch', required=False)
@click.option('--abort', is_flag=True, help='Aborta o merge em andamento.')
@click.option('--doxly', '-d', is_flag=True, help='Abre os arquivos conflitados diretamente no Doxly (Lite XL).')
@click.option('--consolidate', '-c', is_flag=True, help='Verifica marcadores, valida sintaxe e finaliza o merge.')
@click.option('--theirs', is_flag=True, help='Aceita a versão do servidor para todos os conflitos.')
@click.option('--ours', is_flag=True, help='Mantém a versão local para todos os conflitos.')
def merge(ctx, branch, abort, doxly, consolidate, theirs, ours):
    if abort:
        _run_git_command(['merge', '--abort'])
        click.echo(Fore.YELLOW + "✔ Merge abortado com sucesso.")
        return
    if consolidate:
        consolidate_merge()
        return
    conflicted = _get_conflicted_files()
    if not conflicted:
        click.echo(Fore.GREEN + "Nenhum conflito pendente.")
        return
    if theirs:
        for f in conflicted:
            _run_git_command(['checkout', '--theirs', f])
            _run_git_command(['add', f])
        consolidate_merge()
        return
    if ours:
        for f in conflicted:
            _run_git_command(['checkout', '--ours', f])
            _run_git_command(['add', f])
        consolidate_merge()
        return
    if doxly:
        open_conflicts_in_doxly(conflicted)
        return
    click.echo(f"\n{Fore.RED}{Style.BRIGHT}🔴 CONFLITO DETECTADO EM {len(conflicted)} ARQUIVO(S):{Style.RESET_ALL}")
    for c in conflicted: click.echo(f"   {Fore.RED}✖ {c}{Fore.RESET}")
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}Como deseja resolver?{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}[1] ☁️  Aceitar versão do SERVIDOR (Theirs){Fore.RESET}")
    click.echo(f"  {Fore.WHITE}[2] 💻  Manter versão LOCAL desta máquina (Ours){Fore.RESET}")
    click.echo(f"  {Fore.GREEN}[3] 🚀  Abrir no Doxly (Lite XL) para resolver visualmente{Fore.RESET}")
    click.echo(f"  {Fore.YELLOW}[4] 🔍  Assistente CLI (Linha a linha no terminal){Fore.RESET}")
    click.echo(f"  {Fore.WHITE}[0] 🛑  Abortar Merge{Fore.RESET}")
    choice = click.prompt(Fore.CYAN + "Opção" + Fore.RESET, type=str, default="3")
    if choice == "1":
        for f in conflicted:
            _run_git_command(['checkout', '--theirs', f])
            _run_git_command(['add', f])
        consolidate_merge()
    elif choice == "2":
        for f in conflicted:
            _run_git_command(['checkout', '--ours', f])
            _run_git_command(['add', f])
        consolidate_merge()
    elif choice == "3": open_conflicts_in_doxly(conflicted)
    elif choice == "4":
        for fpath in conflicted:
            _parse_and_resolve_file(fpath)
            _run_git_command(['add', fpath])
        if click.confirm("\nDeseja consolidar o merge agora?"): consolidate_merge()
    elif choice == "0":
        _run_git_command(['merge', '--abort'])
        click.echo(Fore.YELLOW + "Merge abortado.")
if __name__ == "__main__":
    import os
    import sys
    print("=" * 70)
    print("🧪 [DIAGNÓSTICO] Teste direto de git_merge.py")
    print("=" * 70)
    print("\n[1] Verificando arquivos em conflito no Git...")
    conflicted = _get_conflicted_files()
    if not conflicted:
        print("   ⚠ Nenhum conflito detectado pelo Git no momento.")
        print("   (Certifique-se de estar no diretório do projeto com um merge ativo)")
    else:
        print(f"   ✔ {len(conflicted)} arquivo(s) em conflito encontrados:")
        print("\n[2] Validando caminhos absolutos e existência no disco:")
        abs_paths = []
        for f in conflicted:
            abs_path = os.path.abspath(f).replace('\\', '/')
            abs_paths.append(abs_path)
            exists = "✔" if os.path.exists(abs_path) else "✖"
            print(f"   {exists} {abs_path}")
        print("\n[3] Simulando envio para o Doxly (LiteXLEngine):")
        print("   Os seguintes comandos seriam enviados à fila IPC:")
        for ap in abs_paths: print(f"   > LiteXLEngine.send_to_running_instance('{ap}')")
        print("\n[4] Teste de abertura manual (Fallback):")
        print("   Se o Doxly não abriu automaticamente, tente abrir manualmente:")
        print(f"   > doxoade lite-xl '{abs_paths[0]}'")
    print("\n" + "=" * 70)
    print("✅ Diagnóstico concluído.")
    print("=" * 70)
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_new.py`
- **Complexity:** 22 | **Status:** stable
- **Functions:** _get_remote_default_branch, _check_large_files, _auto_quarantine_gitignore, git_new
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os
import re
import sys
import click
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
__version__ = '35.0 Guardian (Auto-Audit & Autopilot)'
def _get_remote_default_branch():
    out = _run_git_command(['ls-remote', '--symref', 'origin', 'HEAD'], capture_output=True, silent_fail=True)
    if out:
        match = re.search(r'ref:\s+refs/heads/(\S+)\s+HEAD', out)
        if match: return match.group(1).strip()
    return None
def _check_large_files(threshold_mb=99):
    large_files = []
    for root, dirs, files in os.walk('.'):
        if '.git' in root: continue
        for f in files:
            fp = os.path.join(root, f)
            try:
                size_mb = os.path.getsize(fp) / (1024 * 1024)
                if size_mb > threshold_mb: large_files.append((fp, size_mb))
            except OSError: continue
    return large_files
def _auto_quarantine_gitignore(big_files):
    gitignore_path = '.gitignore'
    quarantine_marker = '
    if os.path.exists(gitignore_path):
        with open(gitignore_path, 'r', encoding='utf-8') as f:
            if quarantine_marker in f.read(): return True 
    click.echo(Fore.YELLOW + '\n[ANÚBIS] Aplicando quarentena automática no .gitignore...')
    try:
        with open(gitignore_path, 'a', encoding='utf-8') as gitignore:
            gitignore.write(f'\n{quarantine_marker}\n')
            for f_path, _ in big_files:
                clean_path = f_path.replace('\\', '/')
                gitignore.write(f'{clean_path}\n')
                click.echo(Fore.RED + f'  ✘ Banido: {clean_path}')
        click.echo(Fore.GREEN + '[OK] Regras de exclusão seladas permanentemente.')
        return True
    except IOError as e:
        click.echo(Fore.RED + f'[ERRO] Falha ao escrever no .gitignore: {e}')
        return False
@click.command('git-new')
@click.pass_context
@click.argument('message')
@click.argument('remote_url')
def git_new(ctx, message, remote_url):
    path = '.'
    arguments = ctx.params
    with ExecutionLogger('git-new', path, arguments) as logger:
        click.echo(Fore.CYAN + f'--- [GIT-NEW v{__version__}] Publicando no GitHub ---')
        in_repo = _run_git_command(['rev-parse', '--is-inside-work-tree'], capture_output=True, silent_fail=True)
        if in_repo != 'true':
            child_repos = [d for d in os.listdir('.') if os.path.isdir(os.path.join(d, '.git'))]
            if len(child_repos) == 1:
                os.chdir(child_repos[0])
                click.echo(Fore.CYAN + f'[AUTO] Entrando em: {child_repos[0]}')
            else:
                click.echo(Fore.YELLOW + '[INFO] Inicializando novo repositório Git local...')
                _run_git_command(['init'])
        click.echo(Fore.CYAN + 'Passo 0: Auditando arquivos para o GitHub...')
        big_files = _check_large_files()
        if big_files:
            click.echo(Fore.RED + Style.BRIGHT + '\n[ALERTA] Arquivos gigantes detectados (Limite GitHub = 100MB):')
            for f, size in big_files: click.echo(Fore.RED + f'  - {f} ({size:.2f} MB)')
            if _auto_quarantine_gitignore(big_files):
                click.echo(Fore.CYAN + '[OSÍRIS] Purgando o índice do Git (git rm -r --cached .)...')
                _run_git_command(['rm', '-r', '--cached', '.'], silent_fail=True)
                click.echo(Fore.GREEN + '[OK] Índice limpo. O monstro foi esquecido pelo Git.')
            else: click.echo(Fore.YELLOW + '[AVISO] Falha na quarentena. Prosseguindo por conta e risco...')
        else: click.echo(Fore.GREEN + '[OK] Nenhum arquivo gigante detectado.')
        click.echo(Fore.YELLOW + f"\nPasso 1: Configurando remote 'origin' -> {remote_url}")
        _run_git_command(['remote', 'remove', 'origin'], capture_output=True, silent_fail=True)
        if not _run_git_command(['remote', 'add', 'origin', remote_url]):
            click.echo(Fore.RED + '[ERRO] Falha ao adicionar remote.')
            sys.exit(1)
        click.echo(Fore.YELLOW + 'Passo 2: Preparando arquivos (git add)...')
        _run_git_command(['add', '.'])
        has_commits = _run_git_command(['rev-parse', '--verify', 'HEAD'], capture_output=True, silent_fail=True)
        if not has_commits:
            click.echo(Fore.YELLOW + 'Passo 3: Criando commit inicial...')
            _run_git_command(['commit', '-m', message])
        else:
            status = _run_git_command(['status', '--porcelain'], capture_output=True)
            if status and status.strip():
                click.echo(Fore.YELLOW + 'Passo 3: Commitando alterações pendentes...')
                _run_git_command(['commit', '-m', message])
            else: click.echo(Fore.GREEN + 'Passo 3: [PULADO] Nada a commitar (Índice limpo ou sem alterações).')
        current_branch = (_run_git_command(['branch', '--show-current'], capture_output=True) or 'master').strip()
        default_branch = _get_remote_default_branch()
        click.echo(Fore.YELLOW + f"\nPasso 4: Enviando para '{remote_url}'...")
        if default_branch and default_branch != current_branch:
            click.echo(Fore.CYAN + f'   > [HERMES] Branch padrão do remoto: "{default_branch}" (local: "{current_branch}").')
            _run_git_command(['fetch', 'origin', default_branch], silent_fail=True)
            click.echo(Fore.CYAN + f'   > Unificando históricos ({current_branch} + {default_branch})...')
            _run_git_command(['merge', f'origin/{default_branch}', '--allow-unrelated-histories', '--no-edit',
                              '-m', f'Hermes Bridge: unificação {current_branch} -> {default_branch}'], silent_fail=True)
        if _run_git_command(['push', '-u', 'origin', current_branch]):
            if default_branch and default_branch != current_branch:
                _run_git_command(['push', 'origin', f'{current_branch}:{default_branch}'], silent_fail=True)
                click.echo(Fore.GREEN + f'   > [OK] Vitrine "{default_branch}" sincronizada.')
            click.echo(Fore.GREEN + Style.BRIGHT + '\n[GIT-NEW] SUCESSO! Projeto publicado e sincronizado.')
            return
        click.echo(Fore.CYAN + '   > Tentando reconciliação (Pull --rebase)...')
        if _run_git_command(['pull', 'origin', current_branch, '--rebase', '--allow-unrelated-histories'], silent_fail=True):
            if _run_git_command(['push', '-u', 'origin', current_branch]):
                click.echo(Fore.GREEN + Style.BRIGHT + '\n[GIT-NEW] SUCESSO! (Reconciliado).')
                return
        click.echo(Fore.RED + '[ERRO FATAL] Push falhou mesmo após todas as tentativas de reconciliação.')
        sys.exit(1)
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_pr.py`
- **Complexity:** 17 | **Status:** stable
- **Functions:** _current_branch, _remote_url, _to_https_remote, _build_compare_url, _resolve_base_branch, pr

```python
import re
import click
from doxoade.tools.doxcolors import Fore
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.commands.git_systems.git_branch import branch
def _current_branch(): return (_run_git_command(['branch', '--show-current'], capture_output=True) or '').strip()
def _remote_url(remote_name='origin'): return (_run_git_command(['remote', 'get-url', remote_name], capture_output=True, silent_fail=True) or '').strip()
def _to_https_remote(url):
    if url.startswith('git@github.com:'): return 'https://github.com/' + url.split(':', 1)[1].replace('.git', '')
    if url.startswith('https://github.com/'): return url.replace('.git', '')
    return ''
def _build_compare_url(remote_url, branch, base):
    base_url = _to_https_remote(remote_url)
    if not base_url: return ''
    return f'{base_url}/compare/{base}...{branch}?expand=1'
def _resolve_base_branch(base):
    if _run_git_command(['rev-parse', '--verify', base], capture_output=True, silent_fail=True): return base
    for fallback in ('main', 'master'):
        if fallback != base and _run_git_command(['rev-parse', '--verify', fallback], capture_output=True, silent_fail=True):
            click.echo(Fore.YELLOW + f"[AVISO] Base '{base}' não encontrada localmente. Usando '{fallback}'.")
            return fallback
    click.echo(Fore.YELLOW + f"[AVISO] Base '{base}' não encontrada. Mantendo valor informado para comparação remota.")
    return base
@click.command('pr')
@click.pass_context
@click.option('--status', 'show_status', is_flag=True, help='Mostra status do branch para abertura de PR.')
@click.option('--push', is_flag=True, help='Faz push da branch atual (set-upstream se necessário).')
@click.option('--open', 'open_url', is_flag=True, help='Exibe URL pronta para abrir PR no GitHub.')
@click.option('--base', default='main', help='Branch base da PR (default: main).')
@click.option('--template', is_flag=True, help='Gera título e bullets com base nos commits locais.')
def pr(ctx, show_status, push, open_url, base, template):
    with ExecutionLogger('pr', '.', ctx.params):
        branch = _current_branch()
        if not branch:
            click.echo(Fore.RED + '[ERRO] Não foi possível detectar o branch atual.')
            return
        base = _resolve_base_branch(base)
        remote = _remote_url('origin')
        tracking = _run_git_command(['rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{u}'], capture_output=True, silent_fail=True)
        if show_status:
            click.echo(Fore.CYAN + f'--- [PR] Diagnóstico da branch {branch} ---')
            status = _run_git_command(['status', '-sb'], capture_output=True) or ''
            click.echo(status if status else '(status indisponível)')
            ahead = _run_git_command(['rev-list', '--count', f'{base}..{branch}'], capture_output=True, silent_fail=True) or '0'
            behind = _run_git_command(['rev-list', '--count', f'{branch}..{base}'], capture_output=True, silent_fail=True) or '0'
            click.echo(Fore.WHITE + f'Commits para PR: {ahead} | Defasagem para {base}: {behind}')
        if push:
            if tracking and tracking.strip(): ok = _run_git_command(['push'])
            else: ok = _run_git_command(['push', '--set-upstream', 'origin', branch])
            if ok: click.echo(Fore.GREEN + '[OK] Branch enviada para o remoto.')
            else:
                click.echo(Fore.RED + '[ERRO] Falha no push da branch atual.')
                return
        if template:
            log_text = _run_git_command(['log', '--oneline', f'{base}..{branch}'], capture_output=True, silent_fail=True) or ''
            lines = [line.strip() for line in log_text.splitlines() if line.strip()]
            title = lines[0].split(' ', 1)[1] if lines else f'Atualizações em {branch}'
            click.echo(Fore.CYAN + '\nSugestão de PR:')
            click.echo(f'Título: {title}')
            if lines:
                click.echo('Descrição:')
                for item in lines[:8]:
                    msg = re.sub('^[a-f0-9]+\\s+', '', item)
                    click.echo(f'- {msg}')
            else: click.echo('- Sem commits novos em relação à base selecionada.')
        if open_url:
            compare_url = _build_compare_url(remote, branch, base)
            if compare_url:
                click.echo(Fore.GREEN + 'URL para criar Pull Request:')
                click.echo(compare_url)
            else: click.echo(Fore.YELLOW + '[AVISO] Remote não é GitHub HTTPS/SSH reconhecido.')
        if not any([show_status, push, template, open_url]): click.echo(ctx.get_help())
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_search.py`
- **Complexity:** 118 | **Status:** stable
- **Functions:** _gh_installed, _check_gh_available, _build_license_filter, _build_search_query, _filter_copyleft, _run_gh_search, _shorten, _render_results_table, _ensure_references_dir, _clone_result, _write_ref_metadata, _detect_package_manager, _install_gh, _login_gh, _do_check, _get_default_branch, _cache_path, _fetch_remote_tree, _fetch_remote_file, _extract_python_outline, _render_tree, _render_outline, git_search, _render_remote_contracts
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import base64
import shutil
import subprocess
import webbrowser
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import click
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
__version__ = '1.2 Alfa (Reference Hunter + Remote Navigator)'
PERMISSIVE_LICENSES: Tuple[str, ...] = (
    'mit', 'apache-2.0', 'bsd-2-clause', 'bsd-3-clause',
    'isc', 'unlicense', '0bsd',
)
COPYLEFT_LICENSES: Tuple[str, ...] = (
    'gpl-2.0', 'gpl-3.0', 'agpl-3.0',
    'lgpl-2.1', 'lgpl-3.0', 'mpl-2.0',
)
REFERENCES_DIR_NAME = 'references'
REF_METADATA_FILE = '.doxoade_ref.json'
CACHE_DIR_NAME = '.doxoade/cache/git_search'
_EXCLUDE_CONTRACT_PATTERNS = (
    'tests/', 'test_', 'conftest.py',
    'docs/examples/', 'docs/guide/',
    '_test.py',
)
def _gh_installed() -> bool: return shutil.which('gh') is not None
def _check_gh_available() -> Tuple[bool, str]:
    gh_path = shutil.which('gh')
    if not gh_path:
        return False, (
            "GitHub CLI ('gh') não encontrado no PATH.\n"
            "  ↳ Instalação automática: doxoade git-search --install\n"
            "  ↳ Setup completo:        doxoade git-search --setup\n"
            "  ↳ Diagnóstico:           doxoade git-search --check"
        )
    try:
        res = subprocess.run(['gh', 'auth', 'status'],
                             capture_output=True, text=True, timeout=10)
        if res.returncode != 0:
            return False, (
                "GitHub CLI encontrado, mas não autenticado.\n"
                "  ↳ Execute: doxoade git-search --login"
            )
    except subprocess.TimeoutExpired: return False, "Timeout ao verificar autenticação do 'gh'."
    except Exception as e: return False, f"Falha ao verificar 'gh auth status': {e}"
    return True, ""
def _build_license_filter(liberal: bool) -> str:
    if not liberal: return ''
    return ','.join(PERMISSIVE_LICENSES)
def _build_search_query(
    query: str,
    language: Optional[str],
    min_stars: int,
    updated_after: Optional[str],
    exclude_copyleft: bool,
) -> str:
    parts: List[str] = [query.strip()] if query.strip() else []
    if language: parts.append(f'language:{language.lower()}')
    if min_stars > 0: parts.append(f'stars:>={min_stars}')
    if updated_after: parts.append(f'pushed:>={updated_after}')
    return ' '.join(parts)
def _filter_copyleft(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    filtered = []
    for repo in results:
        lic_obj = repo.get('license') or {}
        spdx = (lic_obj.get('spdxId') or lic_obj.get('name') or '').lower()
        if any(c in spdx for c in ('gpl', 'agpl', 'lgpl', 'mpl')): continue
        filtered.append(repo)
    return filtered
_GH_JSON_FIELDS = (
    'fullName,description,stargazersCount,forksCount,'
    'language,license,updatedAt,url,isArchived,isFork'
)
def _run_gh_search(
    query: str,
    license_filter: str,
    limit: int,
    sort: str,
) -> Tuple[bool, List[Dict[str, Any]], str]:
    cmd: List[str] = [
        'gh', 'search', 'repos', query,
        '--limit', str(limit),
        '--sort', sort,
        '--json', _GH_JSON_FIELDS,
    ]
    if license_filter: cmd.extend(['--license', license_filter])
    try:
        res = subprocess.run(
            cmd, capture_output=True, text=True,
            timeout=30, encoding='utf-8', errors='replace',
        )
    except subprocess.TimeoutExpired: return False, [], 'Timeout (>30s) ao consultar GitHub.'
    except Exception as e: return False, [], f'Falha ao executar gh: {e}'
    if res.returncode != 0: return False, [], (res.stderr or res.stdout or 'Erro desconhecido do gh.').strip()
    try: data = json.loads(res.stdout or '[]')
    except json.JSONDecodeError as e: return False, [], f'Resposta do gh não é JSON válido: {e}'
    return True, data, ''
def _shorten(text: str, limit: int) -> str:
    text = (text or '').replace('\n', ' ').strip()
    return text if len(text) <= limit else text[: limit - 1] + '…'
def _render_results_table(results: List[Dict[str, Any]]) -> None:
    if not results:
        click.echo(Fore.YELLOW + '\n⚠  Nenhum repositório encontrado com os filtros atuais.' + Style.RESET_ALL)
        click.echo(Style.DIM + '   Dica: tente --any-license ou --min-stars 0.' + Style.RESET_ALL)
        return
    click.echo()
    header = (
        f"{Style.BRIGHT}{'
        f"{'LINGUAGEM':<12} │ {'LICENÇA':<14} │ {'ATUALIZADO':<10}{Style.RESET_ALL}"
    )
    click.echo(header)
    click.echo(Fore.WHITE + '─' * 3 + '─┼─' + '─' * 38 + '─┼─' + '─' * 7 + '─┼─'
               + '─' * 12 + '─┼─' + '─' * 14 + '─┼─' + '─' * 10 + Style.RESET_ALL)
    for i, repo in enumerate(results, 1):
        name = _shorten(repo.get('fullName', '?'), 38)
        stars = repo.get('stargazersCount', 0)
        lang = _shorten(repo.get('language') or '—', 12)
        lic_obj = repo.get('license') or {}
        lic = _shorten(lic_obj.get('spdxId') or lic_obj.get('name') or '—', 14)
        updated = (repo.get('updatedAt') or '')[:10] or '—'
        lic_lower = lic.lower()
        if any(p in lic_lower for p in ('mit', 'apache', 'bsd', 'isc', 'unlicense')): lic_color = Fore.GREEN
        elif any(c in lic_lower for c in ('gpl', 'agpl', 'lgpl', 'mpl')): lic_color = Fore.RED
        else: lic_color = Fore.YELLOW
        archived = Fore.RED + ' [ARQUIVADO]' + Style.RESET_ALL if repo.get('isArchived') else ''
        click.echo(
            f"{Fore.CYAN}{i:<3}{Style.RESET_ALL} │ "
            f"{Fore.WHITE}{name:<38}{Style.RESET_ALL} │ "
            f"{Fore.YELLOW}{stars:>7,}{Style.RESET_ALL} │ "
            f"{Fore.CYAN}{lang:<12}{Style.RESET_ALL} │ "
            f"{lic_color}{lic:<14}{Style.RESET_ALL} │ "
            f"{Style.DIM}{updated:<10}{Style.RESET_ALL}{archived}"
        )
        desc = repo.get('description')
        if desc: click.echo(f"    {Style.DIM}└─ {_shorten(desc, 100)}{Style.RESET_ALL}")
    click.echo()
    click.echo(Style.DIM + '💡 --clone N → clonar o resultado N em ./references/' + Style.RESET_ALL)
    click.echo(Style.DIM + '💡 --open      → abrir o repositório no navegador' + Style.RESET_ALL)
    click.echo(Style.DIM + '💡 --repo OWNER/REPO --contracts → ver assinaturas sem clonar' + Style.RESET_ALL)
def _ensure_references_dir(project_root: Path) -> Path:
    ref_dir = project_root / REFERENCES_DIR_NAME
    ref_dir.mkdir(parents=True, exist_ok=True)
    gitignore = project_root / '.gitignore'
    marker = '
    entry = f'{REFERENCES_DIR_NAME}/'
    if gitignore.exists():
        content = gitignore.read_text(encoding='utf-8', errors='ignore')
        if entry not in content.splitlines():
            with open(gitignore, 'a', encoding='utf-8') as f: f.write(f'\n{marker}\n{entry}\n')
    else: gitignore.write_text(f'{marker}\n{entry}\n', encoding='utf-8')
    return ref_dir
def _clone_result(repo_full_name: str, ref_dir: Path) -> Tuple[bool, str, Optional[Path]]:
    safe_name = repo_full_name.replace('/', '__')
    dest = ref_dir / safe_name
    if dest.exists(): return False, f'Já existe: {dest}', dest
    url = f'https://github.com/{repo_full_name}.git'
    click.echo(Fore.CYAN + f'\n📦 Clonando {repo_full_name} → {dest}...' + Style.RESET_ALL)
    try:
        res = subprocess.run(
            ['git', 'clone', '--depth=1', url, str(dest)],
            capture_output=True, text=True, timeout=300,
        )
    except subprocess.TimeoutExpired: return False, 'Timeout (>300s) ao clonar.', None
    if res.returncode != 0: return False, (res.stderr or 'erro desconhecido').strip(), None
    return True, 'clone concluído', dest
def _write_ref_metadata(dest: Path, repo: Dict[str, Any]) -> None:
    try:
        commit = _run_git_command(
            ['rev-parse', 'HEAD'], capture_output=True,
            silent_fail=True, cwd=str(dest),
        ) or 'unknown'
    except Exception: commit = 'unknown'
    lic_obj = repo.get('license') or {}
    meta = {
        'repo': repo.get('fullName'),
        'url': repo.get('url'),
        'license': lic_obj.get('spdxId') or lic_obj.get('name'),
        'stars': repo.get('stargazersCount', 0),
        'language': repo.get('language'),
        'cloned_at': datetime.now(timezone.utc).isoformat(),
        'commit': commit.strip(),
        'purpose': 'reference_only',
        'study_notes': '',
    }
    (dest / REF_METADATA_FILE).write_text(
        json.dumps(meta, indent=2, ensure_ascii=False),
        encoding='utf-8',
    )
def _detect_package_manager() -> Optional[Tuple[str, List[str]]]:
    import platform
    system = platform.system().lower()
    candidates: List[Tuple[str, str, str]] = []
    if system == 'windows':
        candidates = [
            ('winget', 'winget',
             'winget install --id GitHub.cli -e --source winget '
             '--accept-package-agreements --accept-source-agreements'),
            ('choco', 'choco', 'choco install gh -y'),
            ('scoop', 'scoop', 'scoop install gh'),
        ]
    elif system == 'darwin': candidates = [('brew', 'brew', 'brew install gh')]
    else:
        candidates = [
            ('apt',    'apt-get', 'sudo apt-get install -y gh'),
            ('dnf',    'dnf',     'sudo dnf install -y gh'),
            ('yum',    'yum',     'sudo yum install -y gh'),
            ('pacman', 'pacman',  'sudo pacman -S --noconfirm gh'),
            ('apk',    'apk',     'sudo apk add github-cli'),
        ]
    for name, probe, cmd in candidates:
        if shutil.which(probe): return name, cmd.split()
    return None
def _install_gh(auto_yes: bool = False) -> Tuple[bool, str]:
    if _gh_installed(): return True, "GitHub CLI já instalado."
    pm = _detect_package_manager()
    if not pm:
        return False, (
            "Nenhum gerenciador de pacotes suportado encontrado.\n"
            "  ↳ Instale manualmente: https://cli.github.com/"
        )
    name, cmd = pm
    click.echo(f"\n{Fore.CYAN}📦 Gerenciador detectado: {Fore.YELLOW}{name}{Style.RESET_ALL}")
    click.echo(f"  {Style.DIM}Comando: {' '.join(cmd)}{Style.RESET_ALL}")
    if not auto_yes:
        if not click.confirm(Fore.YELLOW + f'\nExecutar "{name} install" agora?' + Style.RESET_ALL): return False, "Instalação cancelada pelo usuário."
    click.echo(Fore.CYAN + f'\n🚀 Executando instalação via {name}...' + Style.RESET_ALL)
    try:
        res = subprocess.run(cmd, text=True, timeout=600)
        if res.returncode != 0: return False, f'{name} retornou código {res.returncode}.'
    except subprocess.TimeoutExpired: return False, 'Timeout (>600s) na instalação.'
    except Exception as e: return False, f'Falha ao executar {name}: {e}'
    if _gh_installed(): return True, f'GitHub CLI instalado via {name}.'
    return False, (
        f'{name} retornou sucesso, mas "gh" não está no PATH.\n'
        '  ↳ Abra um novo terminal ou reinicie o prompt.'
    )
def _login_gh(auto_yes: bool = False) -> Tuple[bool, str]:
    if not _gh_installed(): return False, 'gh não instalado.'
    try:
        res = subprocess.run(['gh', 'auth', 'status'],
                             capture_output=True, text=True, timeout=10)
        if res.returncode == 0: return True, 'Já autenticado no GitHub.'
    except Exception: pass
    if not auto_yes:
        if not click.confirm(Fore.YELLOW + '\nIniciar login via navegador (web) agora?' + Style.RESET_ALL): return False, 'Login cancelado.'
    click.echo(Fore.CYAN + '\n🔐 Iniciando login web do GitHub CLI...' + Style.RESET_ALL)
    click.echo(Fore.WHITE + '   ATENÇÃO: O gh exibirá um código de uso único e pedirá para pressionar ENTER.' + Style.RESET_ALL)
    click.echo(Fore.WHITE + '   Se o navegador não abrir, acesse manualmente: https://github.com/login/device' + Style.RESET_ALL)
    click.echo(Fore.WHITE + '   Cole o código exibido no terminal e autorize.\n' + Style.RESET_ALL)
    env = os.environ.copy()
    env['BROWSER'] = 'none'
    env['GH_BROWSER'] = 'none'
    try:
        res = subprocess.run(
            ['gh', 'auth', 'login', '--web', '--git-protocol', 'https'],
            env=env,
        )
        if res.returncode == 0: return True, 'Login web concluído com sucesso.'
        return False, f'gh auth login --web retornou código {res.returncode}.'
    except Exception as e: return False, f'Falha no login web: {e}'
def _do_check() -> int:
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🔍 [GIT-SEARCH] Diagnóstico do ambiente{Style.RESET_ALL}\n")
    gh_path = shutil.which('gh')
    if gh_path:
        click.echo(f"  {Fore.GREEN}✔ gh instalado:{Style.RESET_ALL} {gh_path}")
        try:
            res = subprocess.run(['gh', '--version'],
                                 capture_output=True, text=True, timeout=5)
            version = (res.stdout or '').splitlines()[0] if res.stdout else '?'
            click.echo(f"  {Fore.WHITE}Versão:{Style.RESET_ALL} {version}")
        except Exception: pass
    else:
        click.echo(f"  {Fore.RED}✘ gh NÃO instalado{Style.RESET_ALL}")
        pm = _detect_package_manager()
        if pm:
            click.echo(f"  {Fore.CYAN}💡 Gerenciador disponível:{Style.RESET_ALL} {pm[0]}")
            click.echo(f"  {Fore.CYAN}💡 Para instalar:{Style.RESET_ALL} doxoade git-search --install")
        else:
            click.echo(f"  {Fore.YELLOW}⚠ Nenhum gerenciador suportado detectado.{Style.RESET_ALL}")
            click.echo(f"  ↳ Baixe manualmente: https://cli.github.com/")
        return 1
    try:
        res = subprocess.run(['gh', 'auth', 'status'],
                             capture_output=True, text=True, timeout=10)
        if res.returncode == 0:
            click.echo(f"  {Fore.GREEN}✔ Autenticado no GitHub{Style.RESET_ALL}")
            for line in (res.stdout or '').splitlines(): click.echo(f"  {Style.DIM}{line.strip()}{Style.RESET_ALL}")
            return 0
        click.echo(f"  {Fore.YELLOW}⚠ Não autenticado{Style.RESET_ALL}")
        click.echo(f"  {Fore.CYAN}💡 Para autenticar:{Style.RESET_ALL} doxoade git-search --login")
        return 1
    except Exception as e:
        click.echo(f"  {Fore.RED}✘ Falha ao verificar auth: {e}{Style.RESET_ALL}")
        return 1
def _get_default_branch(repo: str) -> str:
    try:
        res = subprocess.run(
            ['gh', 'repo', 'view', repo,
             '--json', 'defaultBranchRef',
             '--jq', '.defaultBranchRef.name'],
            capture_output=True, text=True, timeout=15,
        )
        if res.returncode == 0 and res.stdout.strip(): return res.stdout.strip()
    except Exception: pass
    return 'main'
def _cache_path(project_root: Path, repo: str, suffix: str) -> Path:
    safe = repo.replace('/', '__')
    cache_dir = project_root / CACHE_DIR_NAME
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / f'{safe}_{suffix}.json'
def _fetch_remote_tree(
    repo: str, branch: str, project_root: Path, use_cache: bool = True,
) -> List[Dict[str, Any]]:
    cache_file = _cache_path(project_root, repo, f'tree_{branch}')
    if use_cache and cache_file.exists():
        try:
            data = json.loads(cache_file.read_text(encoding='utf-8'))
            if isinstance(data, list): return data
        except Exception: pass
    try:
        res = subprocess.run(
            ['gh', 'api',
             f'repos/{repo}/git/trees/{branch}?recursive=1',
             '--jq', '.tree[] | {path: .path, type: .type, size: .size}'],
            capture_output=True, text=True, timeout=60,
        )
        if res.returncode != 0:
            click.echo(Fore.RED + f'✘ Falha ao listar árvore: {(res.stderr or "").strip()}' + Style.RESET_ALL)
            return []
        items: List[Dict[str, Any]] = []
        for line in res.stdout.strip().splitlines():
            if line.strip():
                try: items.append(json.loads(line))
                except json.JSONDecodeError: continue
    except subprocess.TimeoutExpired:
        click.echo(Fore.RED + '✘ Timeout ao listar árvore (>60s).' + Style.RESET_ALL)
        return []
    except Exception as e:
        click.echo(Fore.RED + f'✘ Falha ao listar árvore: {e}' + Style.RESET_ALL)
        return []
    try: cache_file.write_text(json.dumps(items, ensure_ascii=False), encoding='utf-8')
    except Exception: pass
    return items
def _fetch_remote_file(
    repo: str, path: str, branch: str,
    project_root: Optional[Path] = None,
) -> Optional[str]:
    import hashlib
    cache_file: Optional[Path] = None
    if project_root is not None:
        key = hashlib.sha256(f'{repo}:{path}:{branch}'.encode()).hexdigest()[:16]
        cache_dir = project_root / CACHE_DIR_NAME / 'content'
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_file = cache_dir / f'{key}.py'
        if cache_file.exists():
            try: return cache_file.read_text(encoding='utf-8', errors='replace')
            except Exception: pass
    try:
        res = subprocess.run(
            ['gh', 'api',
             f'repos/{repo}/contents/{path}?ref={branch}',
             '--jq', '.content'],
            capture_output=True, text=True, timeout=30,
        )
        if res.returncode != 0:
            click.echo(Fore.RED + f'✘ Falha ao ler arquivo: {(res.stderr or "").strip()}' + Style.RESET_ALL)
            return None
        raw = (res.stdout or '').strip().replace('\n', '')
        content = base64.b64decode(raw).decode('utf-8', errors='replace')
    except Exception as e:
        click.echo(Fore.RED + f'✘ Falha ao decodificar arquivo: {e}' + Style.RESET_ALL)
        return None
    if cache_file is not None:
        try: cache_file.write_text(content, encoding='utf-8')
        except Exception: pass
    return content
def _extract_python_outline(source: str, path: str) -> List[Dict[str, Any]]:
    import ast
    try: tree = ast.parse(source)
    except SyntaxError: return []
    results: List[Dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            kind = 'class' if isinstance(node, ast.ClassDef) else 'function'
            doc = ast.get_docstring(node) or ''
            summary = doc.strip().splitlines()[0] if doc.strip() else ''
            results.append({
                'path': path,
                'name': node.name,
                'kind': kind,
                'line': node.lineno,
                'doc': summary[:120],
            })
    return results
def _render_tree(items: List[Dict[str, Any]], branch: str, path_filter: Optional[str] = None) -> None:
    if not items:
        click.echo(Fore.YELLOW + '⚠ Nenhum item encontrado na árvore.' + Style.RESET_ALL)
        return
    filtered = items
    if path_filter:
        prefix = path_filter.rstrip('/') + '/'
        filtered = [i for i in items if i['path'].startswith(prefix) or i['path'] == path_filter]
    n_files = sum(1 for i in filtered if i.get('type') == 'blob')
    n_dirs = sum(1 for i in filtered if i.get('type') == 'tree')
    click.echo(f"{Style.DIM}Branch: {branch} │ {n_files} arquivos │ {n_dirs} diretórios{Style.RESET_ALL}\n")
    by_dir: Dict[str, List[Dict[str, Any]]] = {}
    for item in filtered:
        path = item['path']
        if path_filter: rel = path[len(path_filter.rstrip('/')):].lstrip('/')
        else: rel = path
        if not rel: continue
        parts = rel.split('/')
        if len(parts) == 1: d = '.' if item.get('type') == 'blob' else parts[0]
        else: d = '/'.join(parts[:-1]) if item.get('type') == 'blob' else '/'.join(parts[:-1]) or parts[0]
        by_dir.setdefault(d, []).append(item)
    for d in sorted(by_dir.keys()):
        click.echo(Fore.CYAN + f'📁 {d}/' + Style.RESET_ALL)
        for item in sorted(by_dir[d], key=lambda x: x['path']):
            if path_filter: rel = item['path'][len(path_filter.rstrip('/')):].lstrip('/')
            else: rel = item['path']
            name = rel.split('/')[-1]
            if item.get('type') == 'tree': continue
            size = item.get('size') or 0
            size_str = f'{size / 1024:.1f} KB' if size > 0 else '—'
            click.echo(f"   📄 {Fore.WHITE}{name:<40}{Style.RESET_ALL} {Style.DIM}{size_str:>10}{Style.RESET_ALL}")
def _render_outline(
    repo: str, items: List[Dict[str, Any]], branch: str,
    path_filter: Optional[str] = None,
    project_root: Optional[Path] = None,
) -> None:
    py_files = [
        i['path'] for i in items
        if i.get('type') == 'blob' and i['path'].endswith('.py')
    ]
    if path_filter:
        prefix = path_filter.rstrip('/') + '/'
        py_files = [p for p in py_files if p.startswith(prefix) or p == path_filter]
    if not py_files:
        click.echo(Fore.YELLOW + '⚠ Nenhum arquivo .py encontrado.' + Style.RESET_ALL)
        return
    click.echo(Fore.CYAN + Style.BRIGHT + f'📋 Outline de {len(py_files)} arquivo(s) .py' + Style.RESET_ALL)
    click.echo(Style.DIM + f'   Branch: {branch}{Style.RESET_ALL}\n')
    total_symbols = 0
    for py_file in py_files:
        source = _fetch_remote_file(repo, py_file, branch, project_root=project_root)
        if source is None:
            click.echo(Fore.RED + f'  ✘ {py_file} (falha ao ler)' + Style.RESET_ALL)
            continue
        symbols = _extract_python_outline(source, py_file)
        if not symbols: continue
        total_symbols += len(symbols)
        click.echo(Fore.CYAN + f'📄 {py_file}' + Style.RESET_ALL)
        for sym in symbols:
            kind_color = Fore.MAGENTA if sym['kind'] == 'class' else Fore.GREEN
            kind_tag = 'class' if sym['kind'] == 'class' else 'func '
            doc_str = f"  {Style.DIM}\"{sym['doc']}\"{Style.RESET_ALL}" if sym['doc'] else ''
            click.echo(
                f"   {Style.DIM}L{sym['line']:<4}{Style.RESET_ALL} "
                f"{kind_color}{kind_tag}{Style.RESET_ALL} "
                f"{Fore.WHITE}{sym['name']:<35}{Style.RESET_ALL}"
                f"{doc_str}"
            )
        click.echo()
    click.echo(Style.DIM + f'Total: {total_symbols} símbolo(s) em {len(py_files)} arquivo(s)' + Style.RESET_ALL)
@click.command('git-search')
@click.argument('query', required=False)
@click.option('--language', '-l', help='Filtra por linguagem (python, c, cpp, rust, go).')
@click.option('--limit', '-n', default=15, type=int, show_default=True,
              help='Número máximo de resultados.')
@click.option('--sort', type=click.Choice(['stars', 'forks', 'updated', 'best-match']),
              default='stars', show_default=True, help='Critério de ordenação.')
@click.option('--min-stars', default=0, type=int, help='Mínimo de estrelas.')
@click.option('--updated-after', help='Data mínima de atualização (YYYY-MM-DD).')
@click.option('--liberal/--any-license', default=True, show_default=True,
              help='Restringe a licenças permissivas (MIT/Apache/BSD/ISC).')
@click.option('--exclude-copyleft/--no-exclude', default=True, show_default=True,
              help='Exclui GPL/AGPL/LGPL da busca (pós-filtro em Python).')
@click.option('--exclude-tests', is_flag=True,
              help='Exclui tests/, docs/examples/, conftest.py do --outline/--contracts.')
@click.option('--json', 'output_json', is_flag=True, help='Saída em JSON.')
@click.option('--clone', '-c', 'clone_index', type=int, default=None,
              help='Clona o resultado N (1-based) para ./references/.')
@click.option('--open', 'open_browser', is_flag=True,
              help='Abre o repositório no navegador.')
@click.option('--readme', 'show_readme', is_flag=True,
              help='Exibe um resumo do README do primeiro resultado.')
@click.option('--install', 'do_install', is_flag=True,
              help='Instala o GitHub CLI (gh) via gerenciador nativo.')
@click.option('--login', 'do_login', is_flag=True,
              help='Inicia "gh auth login" (web) após verificar instalação.')
@click.option('--setup', 'do_setup', is_flag=True,
              help='Atalho: --install + --login (setup completo).')
@click.option('--check', 'do_check', is_flag=True,
              help='Apenas verifica se gh está instalado e autenticado.')
@click.option('--yes', '-y', 'auto_yes', is_flag=True,
              help='Não pede confirmação em operações de instalação.')
@click.option('--repo', 'target_repo', default=None,
              help='Repositório alvo (OWNER/REPO) para navegação remota.')
@click.option('--tree', 'do_tree', is_flag=True,
              help='Lista a árvore completa do repositório remoto.')
@click.option('--outline', 'do_outline', is_flag=True,
              help='Lista funções/classes + docstrings dos .py remotos.')
@click.option('--file', 'file_path', default=None,
              help='Lê um arquivo específico do repositório remoto.')
@click.option('--path', 'path_filter', default=None,
              help='Filtra --tree/--outline por subdiretório.')
@click.option('--branch', default=None,
              help='Branch específico (padrão: detecta automaticamente).')
@click.option('--no-cache', is_flag=True,
              help='Ignora cache local da árvore.')
@click.option('--contracts', 'do_contracts', is_flag=True,
              help='Lista contratos públicos (assinaturas) dos .py remotos.')
@click.pass_context
def git_search(
    ctx,
    query: Optional[str],
    language: Optional[str],
    limit: int,
    sort: str,
    min_stars: int,
    updated_after: Optional[str],
    liberal: bool,
    exclude_copyleft: bool,
    output_json: bool,
    clone_index: Optional[int],
    open_browser: bool,
    show_readme: bool,
    do_install: bool,
    do_login: bool,
    do_setup: bool,
    do_check: bool,
    auto_yes: bool,
    target_repo: Optional[str],
    do_tree: bool,
    do_outline: bool,
    file_path: Optional[str],
    path_filter: Optional[str],
    branch: Optional[str],
    no_cache: bool,
    do_contracts: bool,
    exclude_tests: bool,
):
    project_root = Path(os.getcwd())
    if do_check: sys.exit(_do_check())
    if clone_index is not None and target_repo and not query:
        with ExecutionLogger('git-search-clone', str(project_root), ctx.params) as logger:
            ok, err = _check_gh_available()
            if not ok:
                click.echo(Fore.RED + '\n✘ [GIT-SEARCH] ' + err + Style.RESET_ALL)
                sys.exit(1)
            try:
                meta_res = subprocess.run(
                    ['gh', 'api', f'repos/{target_repo}'],
                    capture_output=True, text=True, timeout=20,
                )
                if meta_res.returncode != 0:
                    err_msg = (meta_res.stderr or meta_res.stdout or '').strip()
                    click.echo(Fore.RED + f'✘ Repositório não encontrado: {target_repo}' + Style.RESET_ALL)
                    if err_msg: click.echo(Style.DIM + f'  {err_msg[:200]}' + Style.RESET_ALL)
                    sys.exit(1)
                raw = json.loads(meta_res.stdout)
            except Exception as e:
                click.echo(Fore.RED + f'✘ Falha ao consultar repo: {e}' + Style.RESET_ALL)
                sys.exit(1)
            full_name = raw.get('full_name') or target_repo
            repo_meta = {
                'fullName': full_name,
                'url': raw.get('html_url') or f'https://github.com/{full_name}',
                'stargazersCount': raw.get('stargazers_count', 0),
                'language': raw.get('language'),
                'license': raw.get('license') or {},
                'isArchived': raw.get('archived', False),
                'isFork': raw.get('fork', False),
            }
            ref_dir = _ensure_references_dir(project_root)
            ok, msg, dest = _clone_result(full_name, ref_dir)
            if not ok:
                click.echo(Fore.RED + f'✘ Clone falhou: {msg}' + Style.RESET_ALL)
                sys.exit(1)
            _write_ref_metadata(dest, repo_meta)
            click.echo(Fore.GREEN + f'✔ Clone concluído: {dest}' + Style.RESET_ALL)
            click.echo(Style.DIM + f'  Metadados: {dest / REF_METADATA_FILE}' + Style.RESET_ALL)
            return
    if clone_index is not None and target_repo and not query:
        with ExecutionLogger('git-search-clone', str(project_root), ctx.params) as logger:
            ok, err = _check_gh_available()
            if not ok:
                click.echo(Fore.RED + '\n✘ [GIT-SEARCH] ' + err + Style.RESET_ALL)
                sys.exit(1)
            try:
                meta_res = subprocess.run(
                    ['gh', 'repo', 'view', target_repo,
                     '--json', 'nameWithOwner,description,stargazersCount,'
                               'forksCount,licenseInfo,primaryLanguage,url,'
                               'isArchived,isFork,updatedAt'],
                    capture_output=True, text=True, timeout=20,
                )
                if meta_res.returncode != 0:
                    click.echo(Fore.RED + f'✘ Repositório não encontrado: {target_repo}' + Style.RESET_ALL)
                    sys.exit(1)
                raw_meta = json.loads(meta_res.stdout)
            except Exception as e:
                click.echo(Fore.RED + f'✘ Falha ao consultar repo: {e}' + Style.RESET_ALL)
                sys.exit(1)
            repo_meta = {
                'fullName': raw_meta.get('nameWithOwner'),
                'url': raw_meta.get('url'),
                'stargazersCount': raw_meta.get('stargazersCount', 0),
                'language': (raw_meta.get('primaryLanguage') or {}).get('name'),
                'license': raw_meta.get('licenseInfo') or {},
                'isArchived': raw_meta.get('isArchived', False),
                'isFork': raw_meta.get('isFork', False),
            }
            ref_dir = _ensure_references_dir(project_root)
            ok, msg, dest = _clone_result(target_repo, ref_dir)
            if not ok:
                click.echo(Fore.RED + f'✘ Clone falhou: {msg}' + Style.RESET_ALL)
                sys.exit(1)
            _write_ref_metadata(dest, repo_meta)
            click.echo(Fore.GREEN + f'✔ Clone concluído: {dest}' + Style.RESET_ALL)
            click.echo(Style.DIM + f'  Metadados: {dest / REF_METADATA_FILE}' + Style.RESET_ALL)
            return
    if do_install or do_login or do_setup:
        with ExecutionLogger('git-search-setup', str(project_root), ctx.params) as logger:
            ok = True
            if do_setup or do_install:
                ok_inst, msg = _install_gh(auto_yes=auto_yes)
                click.echo((Fore.GREEN + '✔ ' if ok_inst else Fore.RED + '✘ ') + msg + Style.RESET_ALL)
                ok = ok and ok_inst
                if not ok_inst: logger.add_finding('error', msg)
            if ok and (do_setup or do_login):
                ok_log, msg = _login_gh(auto_yes=auto_yes)
                click.echo((Fore.GREEN + '✔ ' if ok_log else Fore.RED + '✘ ') + msg + Style.RESET_ALL)
                ok = ok and ok_log
                if not ok_log: logger.add_finding('error', msg)
        sys.exit(0 if ok else 1)
    nav_mode = do_tree or do_outline or file_path is not None or do_contracts
    if nav_mode:
        if not target_repo:
            click.echo(Fore.RED + '[ERRO] --tree/--outline/--file exigem --repo OWNER/REPO.' + Style.RESET_ALL)
            sys.exit(1)
        with ExecutionLogger('git-search-nav', str(project_root), ctx.params) as logger:
            ok, err = _check_gh_available()
            if not ok:
                click.echo(Fore.RED + '\n✘ [GIT-SEARCH] ' + err + Style.RESET_ALL)
                logger.add_finding('error', err)
                sys.exit(1)
            detected_branch = branch or _get_default_branch(target_repo)
            click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}☤ [GIT-SEARCH] {Fore.WHITE}v{__version__}{Style.RESET_ALL}")
            click.echo(f"  {Fore.WHITE}Repo   :{Style.RESET_ALL} {Fore.YELLOW}{target_repo}{Style.RESET_ALL}")
            click.echo(f"  {Fore.WHITE}Branch :{Style.RESET_ALL} {Fore.CYAN}{detected_branch}{Style.RESET_ALL}")
            if path_filter: click.echo(f"  {Fore.WHITE}Filtro :{Style.RESET_ALL} {path_filter}")
            click.echo()
            if file_path is not None:
                content = _fetch_remote_file(
                    target_repo, file_path, detected_branch,
                    project_root=project_root,
                )
                if content is None:
                    logger.add_finding('error', f'Arquivo não encontrado: {file_path}')
                    sys.exit(1)
                click.echo(Fore.CYAN + f'📄 {file_path}' + Style.RESET_ALL)
                click.echo(Fore.WHITE + '─' * 60 + Style.RESET_ALL)
                for i, line in enumerate(content.splitlines(), 1): click.echo(f"{Style.DIM}{i:>4}{Style.RESET_ALL} │ {line}")
                click.echo(Fore.WHITE + '─' * 60 + Style.RESET_ALL)
                click.echo(Style.DIM + f'{len(content.splitlines())} linhas | {len(content)} bytes' + Style.RESET_ALL)
                return
            items = _fetch_remote_tree(target_repo, detected_branch, project_root,
                                       use_cache=not no_cache)
            if not items:
                logger.add_finding('error', 'Falha ao obter árvore remota.')
                sys.exit(1)
            if do_tree: _render_tree(items, detected_branch, path_filter)
            if do_outline:
                _render_outline(
                    target_repo, items, detected_branch,
                    path_filter, project_root=project_root,
                )
            if do_contracts:
                _render_remote_contracts(
                    target_repo, items, detected_branch,
                    path_filter=path_filter,
                    exclude_tests=exclude_tests,
                    project_root=project_root,
                )
            logger.add_finding('info',
                               f'Navegação remota: {target_repo}@{detected_branch}',
                               category='GIT-SEARCH')
        return
    with ExecutionLogger('git-search', str(project_root), ctx.params) as logger:
        if (open_browser or clone_index is not None or show_readme) and not query and not target_repo:
            click.echo(Fore.RED + '[ERRO] Use --repo OWNER/REPO junto de --clone.' + Style.RESET_ALL)
            sys.exit(1)
        if not query and not target_repo:
            click.echo(ctx.get_help())
            return
        ok, err = _check_gh_available()
        if not ok:
            click.echo(Fore.RED + '\n✘ [GIT-SEARCH] ' + err + Style.RESET_ALL)
            logger.add_finding('error', err)
            sys.exit(1)
        license_filter = _build_license_filter(liberal)
        final_query = _build_search_query(
            query=query, language=language, min_stars=min_stars,
            updated_after=updated_after, exclude_copyleft=exclude_copyleft,
        )
        click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}☤ [GIT-SEARCH] {Fore.WHITE}v{__version__}{Style.RESET_ALL}")
        click.echo(f"  {Fore.WHITE}Query    :{Style.RESET_ALL} {final_query}")
        click.echo(f"  {Fore.WHITE}Licenças :{Style.RESET_ALL} "
                   f"{Fore.GREEN}{license_filter or '(qualquer)'}{Style.RESET_ALL}")
        if exclude_copyleft:
            click.echo(f"  {Fore.WHITE}Excluindo:{Style.RESET_ALL} "
                       f"{Fore.RED}{', '.join(COPYLEFT_LICENSES)}{Style.RESET_ALL}")
        click.echo()
        success, results, err = _run_gh_search(final_query, license_filter, limit, sort)
        if not success:
            click.echo(Fore.RED + f'✘ Falha na busca: {err}' + Style.RESET_ALL)
            logger.add_finding('error', f'gh search falhou: {err}')
            sys.exit(1)
        if exclude_copyleft:
            before = len(results)
            results = _filter_copyleft(results)
            if len(results) < before: click.echo(Style.DIM + f'   (filtro pós-busca: {before - len(results)} repo(s) copyleft descartado(s))' + Style.RESET_ALL)
        if output_json:
            click.echo(json.dumps(results, indent=2, ensure_ascii=False))
            return
        _render_results_table(results)
        if not results: return
        if clone_index is not None:
            if not (1 <= clone_index <= len(results)):
                click.echo(Fore.RED + f'[ERRO] --clone deve estar entre 1 e {len(results)}.' + Style.RESET_ALL)
                sys.exit(1)
            target = results[clone_index - 1]
            ref_dir = _ensure_references_dir(project_root)
            ok, msg, dest = _clone_result(target['fullName'], ref_dir)
            if not ok:
                click.echo(Fore.RED + f'✘ Clone falhou: {msg}' + Style.RESET_ALL)
                logger.add_finding('error', msg)
                sys.exit(1)
            _write_ref_metadata(dest, target)
            click.echo(Fore.GREEN + f'✔ Clone concluído: {dest}' + Style.RESET_ALL)
            click.echo(Style.DIM + f'  Metadados: {dest / REF_METADATA_FILE}' + Style.RESET_ALL)
        if open_browser:
            url = results[0].get('url')
            if url:
                click.echo(Fore.CYAN + f'\n🌐 Abrindo {url}' + Style.RESET_ALL)
                webbrowser.open(url)
        if show_readme:
            first = results[0]['fullName']
            click.echo(Fore.CYAN + f'\n📖 README de {first}:' + Style.RESET_ALL)
            try:
                res = subprocess.run(
                    ['gh', 'repo', 'view', first,
                     '--json', 'description,homepageUrl,licenseInfo,primaryLanguage'],
                    capture_output=True, text=True, timeout=20,
                )
                if res.returncode == 0:
                    data = json.loads(res.stdout)
                    click.echo(f"  {Fore.WHITE}Descrição:{Style.RESET_ALL} {data.get('description') or '—'}")
                    hp = data.get('homepageUrl')
                    if hp: click.echo(f"  {Fore.WHITE}Homepage :{Style.RESET_ALL} {hp}")
                    lic = (data.get('licenseInfo') or {}).get('spdxId') or '—'
                    click.echo(f"  {Fore.WHITE}Licença  :{Style.RESET_ALL} {lic}")
                    lang = (data.get('primaryLanguage') or {}).get('name') or '—'
                    click.echo(f"  {Fore.WHITE}Linguagem:{Style.RESET_ALL} {lang}")
                else: click.echo(Style.DIM + '  (não foi possível obter o README)' + Style.RESET_ALL)
            except Exception as e: click.echo(Fore.YELLOW + f'  ⚠ Falha ao consultar README: {e}' + Style.RESET_ALL)
        logger.add_finding(
            'info',
            f'Busca "{query}" retornou {len(results)} resultado(s).',
            category='GIT-SEARCH',
        )
def _render_remote_contracts(
    repo: str,
    items: List[Dict[str, Any]],
    branch: str,
    path_filter: Optional[str] = None,
    exclude_tests: bool = False,
    project_root: Optional[Path] = None,
) -> None:
    from doxoade.commands.impact_systems.impact_contracts import extract_contracts
    import ast
    py_files = [
        i['path'] for i in items
        if i.get('type') == 'blob' and i['path'].endswith('.py')
    ]
    if path_filter:
        prefix = path_filter.rstrip('/') + '/'
        py_files = [p for p in py_files if p.startswith(prefix) or p == path_filter]
    if not py_files:
        click.echo(Fore.YELLOW + '⚠ Nenhum arquivo .py encontrado.' + Style.RESET_ALL)
        return
    click.echo(Fore.CYAN + Style.BRIGHT
               + f'📋 Contratos públicos de {len(py_files)} arquivo(s) .py'
               + Style.RESET_ALL)
    click.echo(Style.DIM + f'   Branch: {branch}{Style.RESET_ALL}\n')
    total_contracts = 0
    total_files_with_contracts = 0
    skipped_files = 0
    for py_file in py_files:
        source = _fetch_remote_file(repo, py_file, branch, project_root=project_root)
        if source is None:
            skipped_files += 1
            continue
        try: tree = ast.parse(source, filename=py_file)
        except SyntaxError:
            skipped_files += 1
            continue
        contracts = extract_contracts(tree, py_file)
        if not contracts: continue
        total_contracts += len(contracts)
        total_files_with_contracts += 1
        click.echo(Fore.CYAN + f'📄 {py_file}' + Style.RESET_ALL)
        for name, c in sorted(contracts.items()):
            param_parts = []
            for p in c['params']:
                ptype = p['type'] or 'Any'
                pdef = f" = {p['default']}" if p['default'] else ''
                param_parts.append(f"{Fore.WHITE}{p['name']}{Style.RESET_ALL}: "
                                   f"{Fore.CYAN}{ptype}{Style.RESET_ALL}{pdef}")
            params_str = ', '.join(param_parts)
            ret = c['returns'] or 'Any'
            async_pfx = f"{Fore.MAGENTA}async {Style.RESET_ALL}" if c['is_async'] else ''
            raises_str = ''
            if c['raises']: raises_str = f" {Fore.RED}raises ({', '.join(c['raises'])}){Style.RESET_ALL}"
            click.echo(
                f"   {Fore.GREEN}ƒ {async_pfx}{name}{Style.RESET_ALL}"
                f"({params_str}) -> {Fore.YELLOW}{ret}{Style.RESET_ALL}{raises_str}"
            )
        click.echo()
    summary = (f'Total: {total_contracts} contrato(s) em '
               f'{total_files_with_contracts} arquivo(s) .py')
    if skipped_files: summary += f' ({skipped_files} arquivo(s) ignorado(s) por erro)'
    click.echo(Style.DIM + summary + Style.RESET_ALL)
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_workflow.py`
- **Complexity:** 25 | **Status:** stable
- **Functions:** _format_git_status, _analyze_impact, release, sync

```python
import sys
import click
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.commands.git_systems.git_branch import branch
__version__ = '34.2 Alfa (Safe Sync)'
def _format_git_status(status_line):
    if not status_line.strip(): return ''
    parts = status_line.split('\t')
    if len(parts) < 2: return status_line
    code = parts[0][0]
    file = parts[1]
    if code == 'A': return f'{Fore.GREEN}[NOVO] {file}{Style.RESET_ALL}'
    if code == 'M': return f'{Fore.YELLOW}[MODIFICADO] {file}{Style.RESET_ALL}'
    if code == 'D': return f'{Fore.RED}[DELETADO] {file} (PERIGO!){Style.RESET_ALL}'
    if code == 'R': return f'{Fore.CYAN}[RENOMEADO] {file}{Style.RESET_ALL}'
    return f'[{code}] {file}'
def _analyze_impact(remote, branch):
    click.echo(Fore.WHITE + '\n🔍 [SAFE MODE] Analisando impacto da sincronização...')
    _run_git_command(['fetch', remote])
    remote_ref = f'{remote}/{branch}'
    incoming_changes = _run_git_command(['diff', '--name-status', f'HEAD..{remote_ref}'], capture_output=True)
    outgoing_changes = _run_git_command(['diff', '--name-status', f'{remote_ref}..HEAD'], capture_output=True)
    has_danger = False
    click.echo(Fore.CYAN + '\n📥 [INCOMING] O que o SERVIDOR fará no seu PC (Pull):')
    if incoming_changes and incoming_changes.strip():
        for line in incoming_changes.splitlines():
            formatted = _format_git_status(line)
            click.echo(f'   {formatted}')
            if '[DELETADO]' in formatted: has_danger = True
    else: click.echo(Fore.WHITE + Style.DIM + '   (Nenhuma alteração vinda do servidor)')
    click.echo(Fore.MAGENTA + '\n📤 [OUTGOING] O que VOCÊ fará no Servidor (Push):')
    if outgoing_changes and outgoing_changes.strip():
        for line in outgoing_changes.splitlines():
            formatted = _format_git_status(line)
            click.echo(f'   {formatted}')
            if '[DELETADO]' in formatted: has_danger = True
    else: click.echo(Fore.WHITE + Style.DIM + '   (Nenhuma alteração local para enviar)')
    if has_danger:
        click.echo(Fore.RED + Style.BRIGHT + '\n🚨 ALERTA: Existem arquivos marcados para DELEÇÃO!')
        click.echo(Fore.RED + '   Verifique se isso é intencional antes de prosseguir.')
    click.echo(Fore.WHITE + '-' * 60)
    if click.confirm(Fore.YELLOW + 'Deseja aplicar estas alterações (Pull + Push)?'): return True
    return False
@click.command('release')
@click.pass_context
@click.argument('version')
@click.argument('message')
@click.option('--remote', default='origin', help='Nome do remote Git.')
def release(ctx, version, message, remote):
    with ExecutionLogger('release', '.', ctx.params) as logger:
        click.echo(Fore.CYAN + f'--- [RELEASE] Criando tag Git para versão {version} ---')
        if not _run_git_command(['tag', version, '-a', '-m', message]):
            logger.add_finding('error', 'Falha ao criar a tag Git local.')
            sys.exit(1)
        click.echo(Fore.GREEN + f"[OK] Tag Git '{version}' criada com sucesso.")
        if _run_git_command(['push', remote, version]): click.echo(Fore.GREEN + f"[OK] Tag '{version}' enviada para o remote '{remote}'.")
        else: logger.add_finding('warning', f"Falha ao enviar a tag para o remote '{remote}'.")
@click.command('sync')
@click.pass_context
@click.option('--remote', default='origin', help='Nome do remote Git.')
@click.option('--force', is_flag=True, help='Força o envio das alterações (git push --force).')
@click.option('--safe', is_flag=True, help='Modo seguro: Analisa e pede confirmação antes de alterar arquivos.')
def sync(ctx, remote, force, safe):
    with ExecutionLogger('sync', '.', ctx.params) as logger:
        click.echo(Fore.CYAN + f"--- [SYNC] Sincronizando branch com o remote '{remote}' ---")
        current_branch = _run_git_command(['branch', '--show-current'], capture_output=True)
        if not current_branch: current_branch = _run_git_command(['rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True)
        if not current_branch or 'HEAD' in current_branch:
            logger.add_finding('error', 'Não foi possível determinar o branch atual (Detached HEAD?).')
            sys.exit(1)
        current_branch = current_branch.strip()
        if safe:
            if not _analyze_impact(remote, current_branch):
                click.echo(Fore.YELLOW + '\n[SYNC] Operação cancelada pelo usuário.')
                sys.exit(0)
        click.echo(Fore.YELLOW + '\nPasso 1: Puxando as últimas alterações (git pull)...')
        if not _run_git_command(['pull', '--no-edit', remote, current_branch]):
            click.echo(Fore.RED + "[AVISO] 'git pull' falhou (possível divergência de histórico).")
            if not force:
                logger.add_finding('error', "Falha ao executar 'git pull'. Use --force se deseja sobrescrever o remote (CUIDADO).")
                sys.exit(1)
            else: click.echo(Fore.YELLOW + '   > Ignorando falha no pull devido à flag --force.')
        else: click.echo(Fore.GREEN + '[OK] Repositório local atualizado.')
        click.echo(Fore.YELLOW + '\nPasso 2: Enviando alterações locais (git push)...')
        status_output = _run_git_command(['status', '-sb'], capture_output=True) or ''
        is_ahead = 'ahead' in status_output
        if force:
            click.echo(Fore.RED + Style.BRIGHT + f"   > [ATENÇÃO] Modo FORCE ativado. Sobrescrevendo histórico no remote '{remote}'...")
            push_args = ['push', '--force', remote, current_branch]
        else: push_args = ['push', remote, current_branch]
        if not is_ahead and (not force) and ('behind' not in status_output): click.echo(Fore.GREEN + '[OK] Nenhum commit local novo para enviar.')
        elif not _run_git_command(push_args):
            logger.add_finding('error', "Falha ao executar 'git push'.")
            sys.exit(1)
        else:
            msg_success = '[OK] Envio forçado concluído com sucesso.' if force else '[OK] Commits locais enviados com sucesso.'
            click.echo(Fore.GREEN + msg_success)
```

### ⚡ [Zeus] `doxoade/commands/git_systems/save.py`
- **Complexity:** 102 | **Status:** stable
- **Functions:** _build_semantic_commits, _get_staged_python_files, _process_finding_for_learning, _learn_solutions_from_commit, _get_template_for_message, _abstract_and_learn_template, _check_contract_violations, save, _build_update_message, _verify_succession_integrity, _auto_merge_local, _capture_delta_knowledge, _get_last_alfa_version, _get_total_commits, _build_alfa_template, _update_version_file
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import doxoade.tools.aegis.nexus_db as sqlite3  
import re
import os
import click
import subprocess
from datetime import datetime, timezone
from typing import Dict, Any, Tuple, Set
from rich.console import Console
from pathlib import Path
from doxoade.commands.check import run_check_logic
from doxoade.core_database import get_db_connection
from doxoade.tools.display    import _present_results
from doxoade.tools.doxcolors  import Fore
from doxoade.tools.git        import _run_git_command
from doxoade.tools.filesystem import is_ignored
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.tools.alexandria.engine import alexandria_write
from doxoade.commands.git_systems.git_feature import get_features_summary, clear_features, load_features
from doxoade.commands.impact_systems.impact_contracts import (
    analyze_contracts_from_file,
)
from doxoade.commands.impact_systems.impact_utils import path_to_module_name
from doxoade.tools.git.pre_commit_guard import scan_merge_markers, format_report
__version__ = ''
def _build_semantic_commits(analysis, message):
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
    res = _run_git_command(['diff', '--name-only', '--cached', '--diff-filter=AMR', '--', '*.py'], capture_output=True)
    if not res: return []
    valid = []
    for f in res.splitlines():
        p = os.path.normpath(os.path.join(git_root, f.strip())).replace('\\', '/')
        if os.path.isfile(p) and not is_ignored(p, git_root):
            if not any(x in p for x in ['regression_tests', 'diagnostic', 'fixtures']): valid.append(p)
    return valid
def _process_finding_for_learning(cursor: sqlite3.Cursor, finding: sqlite3.Row, modified_files: Set[str], new_commit_hash: str, project_path: str) -> bool:
    if cursor is None or finding is None or modified_files is None: raise ValueError('Parâmetros de banco ou dados de commit inválidos.')
    file_path = finding['file']
    if not file_path: return False
    normalized_path = file_path.replace('\\', '/')
    if normalized_path not in modified_files: return False
    corrected_content = _run_git_command(['show', f'{new_commit_hash}:{normalized_path}'], capture_output=True, silent_fail=True)
    if not corrected_content: return False
    alexandria_write('INSERT OR REPLACE INTO solutions \n           (finding_hash, stable_content, commit_hash, project_path, timestamp, file_path, message, error_line) \n           VALUES (?, ?, ?, ?, ?, ?, ?, ?)', (finding['finding_hash'], corrected_content, new_commit_hash, project_path, datetime.now(timezone.utc).isoformat(), file_path, finding['message'], finding['line']))
    return True
def _learn_solutions_from_commit(new_commit_hash: str, project_path: str):
    console = Console()
    console.print('\n[bold cyan]--- [LEARN] Buscando soluções para aprender... ---[/bold cyan]')
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        modified_files_str = _run_git_command(['diff-tree', '--no-commit-id', '--name-only', '-r', new_commit_hash], capture_output=True, silent_fail=True) or ''
        modified_files = set((f.strip().replace('\\', '/') for f in modified_files_str.splitlines()))
        if not modified_files: return
        cursor.execute("\n            SELECT DISTINCT f.finding_hash, f.file, f.line, f.message, f.category\n            FROM findings f\n            JOIN events e ON f.event_id = e.id\n            WHERE e.project_path = ?\n            AND f.severity IN ('CRITICAL', 'ERROR')\n            AND datetime(e.timestamp) > datetime('now', '-1 day')\n            AND f.finding_hash NOT IN (SELECT finding_hash FROM solutions WHERE project_path = ?)\n        ", (project_path, project_path))
        findings = cursor.fetchall()
        learned_count = 0
        for f in findings:
            if _process_finding_for_learning(cursor, f, modified_files, new_commit_hash, project_path):
                learned_count += 1
                console.print(f"   [green]> Solução aprendida:[/green] {f['message'][:50]}...")
                _abstract_and_learn_template(cursor, {'message': f['message'], 'category': f['category']})
        conn.commit()
        if learned_count > 0: console.print(f'[bold green][GÊNESE] {learned_count} nova(s) solução(ões) integrada(s).[/bold green]')
    finally:
        if conn: conn.close()
def _get_template_for_message(message: str) -> Tuple[str, str, str]:
    if not message: return ('', '', '')
    rules = [("'(.+?)' imported but unused", "'<MODULE>' imported but unused", 'FIX_UNUSED_IMPORT', 'DEADCODE'), ("redefinition of unused '(.+?)' from line \\d+", "redefinition of unused '<VAR>' from line <LINE>", 'REMOVE_LINE', 'DEADCODE'), ('f-string is missing placeholders', 'f-string is missing placeholders', 'REMOVE_F_PREFIX', 'STYLE'), ("undefined name '(.+?)'", "undefined name '<VAR>'", 'ADD_IMPORT_OR_DEFINE', 'RUNTIME-RISK'), ("Uso de 'except:' genérico", "Uso de 'except:' genérico detectado", 'FIX_BARE_EXCEPT', 'SECURITY')]
    for regex, pattern, template, category in rules:
        if re.search(regex, message): return (pattern, template, category)
    return ('', '', '')
def _abstract_and_learn_template(cursor: sqlite3.Cursor, concrete_finding: Dict[str, Any]) -> bool:
    if cursor is None: raise ValueError('Cursor do banco de dados é obrigatório.')
    pattern, template, category = _get_template_for_message(concrete_finding.get('message', ''))
    if not pattern: return False
    cursor.execute('SELECT id, confidence FROM solution_templates WHERE problem_pattern = ?', (pattern,))
    existing = cursor.fetchone()
    if existing: alexandria_write('UPDATE solution_templates SET confidence = ? WHERE id = ?', (existing['confidence'] + 1, existing['id']))
    else: alexandria_write('INSERT INTO solution_templates (problem_pattern, solution_template, category, created_at) VALUES (?, ?, ?, ?)', (pattern, template, category, datetime.now(timezone.utc).isoformat()))
    return True
def _check_contract_violations(staged_python: list[str], git_root: str) -> list[dict]:
    from doxoade.commands.impact_systems.impact_contracts import (
        analyze_contracts_from_file,
    )
    from doxoade.commands.impact_systems.impact_utils import path_to_module_name
    results = []
    for py_file in staged_python:
        try: module_name = path_to_module_name(py_file, git_root)
        except Exception: module_name = py_file
        try: _, _, violations = analyze_contracts_from_file(py_file, module_name)
        except Exception as e:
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
@click.option('--skip-contracts', '-skc', is_flag=True,
              help='Pula a verificação de contratos públicos (Fase 5).')
@click.option('--force', '-F', 'force_save', is_flag=True,
              help='⚠ Força o commit ignorando marcadores de merge (NÃO RECOMENDADO).')
@click.option('--remove-commit','-rc', help='Apaga o último commit.')
@click.option('--update-base',  '-ub', default='origin/main', show_default=True, help='Base usada para gerar resumo automático de atualização.')
@click.option('--branch', 'branch_target', help='Após salvar, faz merge local da branch atual para a branch alvo.')
@click.option('--merge', 'merge_target', help='Alias de --branch (ex.: --merge main).')
@click.pass_context
def save(ctx, message, local, archives, remove_commit, branch_target, merge_target,
         update_base, force, smart, apply, alfa, amend, skip_contracts, force_save):
    console = Console()
    project_path = os.getcwd()
    tracker_features = load_features()
    tracker_text = get_features_summary()
    if tracker_features:
        console.print(f"\n[bold cyan]📝 [TRACKER] Features Acumuladas ({len(tracker_features)}):[/bold cyan]")
        for f in tracker_features: console.print(f"  [white]• {f['text']}[/white]")
        if message: message = message + tracker_text
        else: message = f"feat: atualizações de rotina{tracker_text}"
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
                for item in sorted(data, key=lambda x: x['size'], reverse=True): click.echo(f"  {item['size']:>7.1f} KB │ {item['path']}")
            return
    if alfa:
        from doxoade.tools.git import analyze_git_changes
        analysis = analyze_git_changes('.')
        message = _build_alfa_template(project_path, analysis, message)
        console.print(f'[bold gold3]🏷️ [SAVE] Padrão Doxoade Ativado:[/bold gold3] {message}')
        if not apply:
            console.print(f'[bold yellow]🔍 DRY-RUN concluído. Use --apply para commitar.[/bold yellow]')
            return
    if amend:
        if not message:
            click.echo(Fore.RED + 'Erro: --amend exige uma mensagem.')
            return
        console.print(f'[bold cyan]✏️ [AMEND] Editando mensagem do último commit...[/bold cyan]')
        if _run_git_command(['commit', '--amend', '-m', message]): console.print(f'[bold green]✔ Mensagem atualizada: {message}[/bold green]')
        else: click.echo(Fore.RED + '[ERRO] Falha ao editar commit.')
        return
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
            for f in commit['files'][:5]: click.echo(f"       - {f}")
            if len(commit['files']) > 5: click.echo(f"       ... e mais {len(commit['files']) - 5} arquivos")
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
                _run_git_command(['add', '--renormalize', '--'] + commit['files'], silent_fail=True)
            else:
                for f in commit['files']: _run_git_command(['add', f], silent_fail=True)
            if _run_git_command(['commit', '-m', commit['message']], silent_fail=True): applied += 1
            else: click.echo(Fore.RED + f'[ERRO] Falha no commit: {commit["message"]}')
        new_hash = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, silent_fail=True)
        if new_hash and applied: _learn_solutions_from_commit(new_hash, os.getcwd())
        click.echo(Fore.GREEN + f'\n✅ {applied}/{len(commits_proposed)} commits criados com sucesso!')
        return 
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
        _run_git_command(['add', '.'])
        git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True)
        from pathlib import Path
        if not force_save:
            console.print("[bold cyan]🐺 [ANÚBIS] Escaneando working tree em busca de conflitos...[/bold cyan]")
            merge_findings = scan_merge_markers(Path(git_root))  
            if merge_findings:
                report = format_report(merge_findings)
                console.print(report)
                real_conflicts = sum(1 for f in merge_findings if f["has_conflict"])
                if real_conflicts > 0:
                    console.print(f"[bold red]✖ Commit bloqueado: {real_conflicts} conflito(s) real(is) detectado(s).[/bold red]")
                    sys.exit(1)
                else:
                    console.print(f"[bold yellow]⚠ {len(merge_findings)} arquivo(s) com marcadores isolados (possível documentação).[/bold yellow]")
                    console.print("[yellow]  Prosseguindo... (use --force-merge para bloquear mesmo assim)[/yellow]\n")
        status_after_add = _run_git_command(['status', '--porcelain'], capture_output=True, silent_fail=True) or ''
        if not status_after_add.strip():
            console.print('[bold yellow][SAVE] Nada para salvar (working tree clean).[/bold yellow]')
            if final_merge_target: _auto_merge_local(current_branch, final_merge_target, merge_message=message, force=force)
            return
        staged_prod = _get_staged_python_files(git_root)
        from doxoade.dnm import DNM
        dnm = DNM(project_path)
        leaks = [os.path.relpath(f, git_root) for f in staged_prod if dnm.is_ignored(f)]
        if leaks and (not force):
            console.print('\n[bold yellow]⚖  [ANÚBIS] Vazamento de Infra detectado![/bold yellow]')
            for l in leaks: console.print(f'   {Fore.RED}✘ {l}')
            if click.confirm('\nPurificar stage automaticamente?'):
                for l in leaks: subprocess.run(['git', 'rm', '--cached', os.path.join(git_root, l)], capture_output=True)
                staged_prod = _get_staged_python_files(git_root)
        if staged_prod and (not force) and (not skip_contracts):
            console.print("   > [MA'AT-CONTRACTS] Auditando contratos públicos...")
            contract_violations = _check_contract_violations(staged_prod, git_root)
            if contract_violations:
                total = sum(len(r['violations']) for r in contract_violations)
                console.print(
                    f"\n[bold red]⚖ [MA'AT-CONTRACTS] {total} violação(ões) em "
                    f"{len(contract_violations)} arquivo(s):[/bold red]"
                )
                for r in contract_violations:
                    console.print(f"\n   [yellow]📄 {os.path.relpath(r['file'], git_root)}[/yellow]")
                    for v in r['violations']:
                        sev_color = "red" if v['type'] in ('MISSING_ARGS', 'UNEXPECTED_KWARG') else "yellow"
                        console.print(
                            f"     [{sev_color}]✘ [{v['type']}][/{sev_color}] "
                            f"L{v['line']} → {v['callee']} "
                            f"({v['detail']})"
                        )
                if not click.confirm(
                    '\nContinuar commit mesmo com violações de contrato?'
                ):
                    console.print('[bold red]Commit cancelado pelo usuário.[/bold red]')
                    sys.exit(1)
                console.print('[yellow]⚠ Prosseguindo com violações (usuário confirmou).[/yellow]')
            else: console.print('[bold green]✔ Nenhuma violação de contrato detectada.[/bold green]')
        if not _run_git_command(['commit', '-m', message]):
            click.echo(Fore.RED + "[ERRO] Falha ao executar 'git commit'.")
            sys.exit(1)
        if _update_version_file(git_root):
            _run_git_command(['add', 'doxoade/_version.py'], silent_fail=True)
            _run_git_command(['commit', '--amend', '--no-edit'], silent_fail=True)
            console.print(f'[bold cyan]🏷️ Versão atualizada em _version.py[/bold cyan]')
        console.print('[bold green]✔ Conhecimento sepultado com sucesso.[/bold green]')
        new_hash = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, silent_fail=True)
        if final_merge_target: _auto_merge_local(current_branch, final_merge_target, merge_message=message, force=force)
        new_hash = _run_git_command(['rev-parse', 'HEAD'], capture_output=True)
        if new_hash: _capture_delta_knowledge(new_hash.strip(), ".")
        console.print('[bold green]\n[OK] Alfa 71.10: Commit finalizado e Gênese atualizada.[/bold green]')
        if not local:
            current_branch = _run_git_command(['branch', '--show-current'], capture_output=True) or 'main'
            current_branch = current_branch.strip()
            console.print(f"\n[bold cyan]🚀 [AUTO-PUSH] Enviando para origin/{current_branch}...[/bold cyan]")
            push_res = _run_git_command(['push', 'origin', current_branch], capture_output=True, silent_fail=True)
            if push_res is not None: console.print(f"[bold green]✔ [AUTO-PUSH] Código sincronizado com sucesso no origin/{current_branch}![/bold green]\n")
            else: console.print(f"[bold yellow]⚠ [OFFLINE] Commit local seguro, mas o push falhou (sem conexão ou rejeitado pelo servidor).[/bold yellow]\n")
        else: console.print(f"\n[yellow]💾 [LOCAL] Salvo apenas localmente (--local ativado). Push ignorado.[/yellow]\n")
        is_dry_run = smart and not apply
        if tracker_features and not is_dry_run:
            clear_features()
            console.print("[bold green]✔ [TRACKER] Registro de features limpo para o próximo ciclo.[/bold green]")
def _build_update_message(source_branch: str, target_branch: str, base_ref: str='origin/main') -> str:
    logs = _run_git_command(['log', '--oneline', f'{base_ref}..HEAD'], capture_output=True, silent_fail=True) or ''
    subjects = []
    for line in logs.splitlines():
        clean = line.strip()
        if not clean: continue
        parts = clean.split(' ', 1)
        subjects.append(parts[1] if len(parts) > 1 else clean)
    if not subjects: return f'sync(save): atualização de {source_branch} para {target_branch}'
    title = f'sync(save): merge {source_branch} -> {target_branch} ({len(subjects)} atualização(ões))'
    body = ' | '.join(subjects[:4])
    if len(subjects) > 4: body += f' | +{len(subjects) - 4} adicionais'
    return f'{title} :: {body}'
def _verify_succession_integrity():
    if not any((f.endswith('.pyd') for f in os.listdir('.doxoade/vulcan/bin'))): return (False, 'Regressão detectada: Binários Vulcan ausentes.')
    if not os.path.exists('doxoade/commands/audit_systems/maat_engine.py'):
        return (False, "Regressão detectada: Ma'at Engine perdido.")
    return (True, 'Integridade de Sucessão confirmada.')
def _auto_merge_local(source_branch: str, target_branch: str, merge_message: str=None, force: bool=False) -> bool:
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
    if merge_message: merge_args.extend(['-m', merge_message])
    else: merge_args.append('--no-edit')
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
    from doxoade.core_database import get_db_connection
    import subprocess
    conn = get_db_connection()
    query = "SELECT * FROM open_incidents WHERE project_path = ?"
    old_incidents = conn.execute(query, (os.path.abspath(project_path),)).fetchall()
    for inc in old_incidents:
        f_hash = inc['finding_hash']
        f_path = inc['file_path']
        f_line = inc['line']
        try:
            cmd_before = ["git", "show", f"{new_commit_hash}^:{f_path}"]
            res_before = subprocess.run(cmd_before, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            cmd_after = ["git", "show", f"{new_commit_hash}:{f_path}"]
            res_after = subprocess.run(cmd_after, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if res_before.returncode == 0 and res_after.returncode == 0:
                lines_before = res_before.stdout.splitlines()
                lines_after = res_after.stdout.splitlines()
                snippet_broken = lines_before[f_line-1].strip() if f_line <= len(lines_before) else None
                snippet_fixed  = lines_after[f_line-1].strip() if f_line <= len(lines_after) else None
                if snippet_broken and snippet_fixed and snippet_broken != snippet_fixed:
                    alexandria_write("""
                        UPDATE knowledge_lexicon 
                        SET snippet_broken = ?, snippet_fixed = ?, tags = 'AUTODIDATA'
                        WHERE finding_hash = ?
                    """, (snippet_broken, snippet_fixed, f_hash))
        except Exception as e:
            import sys as _dox_sys, os as _dox_os
            from traceback import print_tb as exc_trace
            exc_obj, exc_tb = _dox_sys.exc_info() 
            f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_n = exc_tb.tb_lineno
            exc_trace(exc_tb)
            print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _capture_delta_knowledge\033[0m")
            print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
            continue
    conn.commit()
    conn.close()
def _get_last_alfa_version(git_root='.'):
    log = _run_git_command(['log', '--grep=[Aa]lfa', '-1', '--format=%s'], capture_output=True, silent_fail=True, cwd=git_root)
    if not log: log = _run_git_command(['log', '-1', '--format=%s'], capture_output=True, silent_fail=True, cwd=git_root)
    match = re.search(r'[Aa]lfa\s+(\d+)', log or '')
    return int(match.group(1)) if match else 847
def _get_total_commits(git_root='.'):
    count = _run_git_command(['rev-list', '--count', 'HEAD'], capture_output=True, silent_fail=True, cwd=git_root)
    return int(count) if count and count.isdigit() else 0
def _build_alfa_template(git_root, analysis, user_msg=None):
    last_v = _get_last_alfa_version(git_root)
    total_files = analysis['total'] if analysis else 0
    next_v = last_v + 1 + total_files
    today = datetime.now().strftime('%Y.%m.%d')
    if not user_msg:
        parts = []
        if analysis:
            cats = analysis['categories']
            if cats.get('STRUCTURAL_MOVE'):
                dirs = set(p.split('/')[1].replace('_systems', '').upper() for p in [m['to'] for m in cats['STRUCTURAL_MOVE']] if len(p.split('/')) > 2)
                if dirs: parts.append(f"{', '.join(dirs)} - Refatoração estrutural")
            if cats.get('REAL_CHANGE'): parts.append(f"{len(cats['REAL_CHANGE'])} modificações reais")
            if cats.get('UNTRACKED'): parts.append(f"{len(cats['UNTRACKED'])} novos módulos")
        user_msg = " | ".join(parts) if parts else "Manutenção e atualizações gerais"
    return f"Alfa {next_v} (+{total_files} arquivos) : YMD {today} : {user_msg}"
def _update_version_file(git_root: str) -> bool:
    from pathlib import Path
    count = _run_git_command(['rev-list', '--count', 'HEAD'], capture_output=True, silent_fail=True, cwd=git_root)
    if not count or not count.isdigit(): return False
    version_file = Path(git_root) / 'doxoade' / '_version.py'
    if not version_file.exists(): return False
    new_content = (
        "
        f"__version__ = '{count}.0'\n"
        f"version = '{count}.0'\n"
    )
    try:
        version_file.write_text(new_content, encoding='utf-8')
        return True
    except Exception: return False
```

### ⚡ [Dionísio] `doxoade/tools/git/pre_commit_guard.py`
- **Complexity:** 22 | **Status:** stable
- **Functions:** scan_merge_markers, _scan_file, _has_real_conflict, format_report
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
MERGE_MARKERS = (
    "<<<<<<< ",  
    "=======",   
    ">>>>>>> ",  
)
WATCHED_EXTENSIONS = (
    ".py", ".lua", ".md", ".toml", ".c", ".h", ".cpp", ".hpp",
    ".json", ".yaml", ".yml", ".txt", ".rst", ".cfg", ".ini",
)
IGNORED_DIRS = {
    ".git", "venv", ".venv", "env", "__pycache__", "node_modules",
    "dist", "build", ".doxoade_cache", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", "w64devkit", ".doxoade",
}
def scan_merge_markers(
    root: Path,
    max_files: int = 5000,
    max_file_size_kb: int = 5120,
) -> List[Dict]:
    if not root.exists(): return []
    if not root.is_dir(): return []
    findings: List[Dict] = []
    files_scanned = 0
    stack: List[Path] = [root]
    while stack and files_scanned < max_files:
        current = stack.pop()
        if current.name in IGNORED_DIRS: continue
        try:
            for item in current.iterdir():
                if item.is_dir(): stack.append(item)
                elif item.is_file():
                    if item.suffix.lower() not in WATCHED_EXTENSIONS: continue
                    try:
                        size_kb = item.stat().st_size / 1024
                        if size_kb > max_file_size_kb: continue
                    except OSError: continue
                    result = _scan_file(item, root)
                    if result: findings.append(result)
                    files_scanned += 1
                    if files_scanned >= max_files: break
        except PermissionError: continue
        except OSError: continue
    return findings
def _scan_file(file_path: Path, root: Path) -> Optional[Dict]:
    markers: List[Tuple[int, str]] = []
    try:
        try: content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError: content = file_path.read_text(encoding="latin-1", errors="ignore")
        lines = content.splitlines()
        for line_no, line in enumerate(lines, start=1):
            stripped = line.lstrip()
            if stripped.startswith("<<<<<<< "): markers.append((line_no, "HEAD"))
            elif stripped.startswith("=======") and len(stripped) == 7: markers.append((line_no, "SEPARATOR"))
            elif stripped.startswith(">>>>>>> "): markers.append((line_no, "REMOTE"))
        if not markers: return None
        has_real_conflict = _has_real_conflict(markers)
        if not has_real_conflict:
            return None
        rel_path = str(file_path.relative_to(root)).replace("\\", "/")
        return {
            "file": rel_path,
            "lines": [m[0] for m in markers],
            "markers": markers,
            "has_conflict": True,  
        }
    except Exception: return None
def _has_real_conflict(markers: List[Tuple[int, str]]) -> bool:
    has_head = any(m[1] == "HEAD" for m in markers)
    has_sep = any(m[1] == "SEPARATOR" for m in markers)
    has_remote = any(m[1] == "REMOTE" for m in markers)
    return has_head and has_sep and has_remote
def format_report(findings: List[Dict]) -> str:
    if not findings: return ""
    from doxoade.tools.doxcolors import Fore, Style
    lines = [
        f"\n{Fore.RED}{Style.BRIGHT}⚖ [ANÚBIS] {len(findings)} arquivo(s) com marcadores de merge!{Style.RESET_ALL}",
        f"{Fore.YELLOW}   O commit foi bloqueado para proteger o histórico.{Style.RESET_ALL}\n",
    ]
    for finding in findings:
        file_path = finding["file"]
        conflict_icon = "🔴" if finding["has_conflict"] else "🟡"
        lines.append(f"  {conflict_icon} {Fore.WHITE}{file_path}{Style.RESET_ALL}")
        shown_lines = finding["lines"][:5]
        lines_str = ", ".join(f"L{ln}" for ln in shown_lines)
        lines.append(f"     ↳ Linhas: {Fore.CYAN}{lines_str}{Style.RESET_ALL}")
        if len(finding["lines"]) > 5: lines.append(f"     ↳ ... e mais {len(finding['lines']) - 5} linha(s)")
        if finding["has_conflict"]: lines.append(f"     ↳ {Fore.RED}Conflito real detectado (HEAD + ======= + REMOTE){Style.RESET_ALL}")
        lines.append("")
    lines.append(f"{Fore.YELLOW}💡 Resolução:{Style.RESET_ALL}")
    lines.append(f"   1. Abra os arquivos e resolva os blocos <<<<<<< / ======= / >>>>>>>")
    lines.append(f"   2. Ou use: {Fore.CYAN}doxoade merge --doxly{Style.RESET_ALL} (resolvedor visual)")
    lines.append(f"   3. Ou force (não recomendado): {Fore.YELLOW}doxoade save --force{Style.RESET_ALL}\n")
    return "\n".join(lines)
if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] Sensor de Pré-Commit — Anúbis")
    print("=" * 70)
    print("\n[TESTE 1] Arquivo sem marcadores")
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        clean_file = Path(tmpdir) / "clean.py"
        clean_file.write_text("def foo():\n    return 42\n")
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 0, "[ER] Deveria retornar vazio"
        print("[OK] Arquivo limpo não gera falsos positivos")
    print("\n[TESTE 2] Arquivo com conflito real")
    with tempfile.TemporaryDirectory() as tmpdir:
        conflict_file = Path(tmpdir) / "conflict.py"
        conflict_file.write_text(
            "def foo():\n"
            "<<<<<<< HEAD\n"
            "    return 1\n"
            "=======\n"
            "    return 2\n"
            ">>>>>>> remote\n"
        )
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 1, "[ER] Deveria detectar 1 arquivo"
        assert findings[0]["has_conflict"], "[ER] Deveria marcar como conflito real"
        assert findings[0]["file"] == "conflict.py", "[ER] Caminho relativo incorreto"
        print("[OK] Conflito real detectado corretamente")
    print("\n[TESTE 3] Falso positivo (markdown com '=======')")
    with tempfile.TemporaryDirectory() as tmpdir:
        doc_file = Path(tmpdir) / "doc.md"
        doc_file.write_text("
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 0, "[ER] Não deveria detectar como conflito"
        print("[OK] Falso positivo evitado")
    print("\n[TESTE 4] Diretórios ignorados (.git, venv)")
    with tempfile.TemporaryDirectory() as tmpdir:
        git_dir = Path(tmpdir) / ".git"
        git_dir.mkdir()
        (git_dir / "conflict.py").write_text("<<<<<<< HEAD\n=======\n>>>>>>> remote\n")
        venv_dir = Path(tmpdir) / "venv"
        venv_dir.mkdir()
        (venv_dir / "conflict.py").write_text("<<<<<<< HEAD\n=======\n>>>>>>> remote\n")
        findings = scan_merge_markers(Path(tmpdir))
        assert len(findings) == 0, "[ER] Deveria ignorar .git e venv"
        print("[OK] Diretórios ignorados corretamente")
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
```

### ⚡ [Zeus] `doxoade/commands/check.py`
- **Complexity:** 17 | **Status:** stable
- **Functions:** check, _render_output, _apply_modular_fixes, _has_blocking_findings, _get_probe_path
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import click
from .check_systems.check_state import CheckState
from .check_systems.check_engine import run_check_logic
from doxoade.tools.doxcolors import Fore
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.commands.check_systems.check_notepadpp import run_npp_workflow
__all__ = ['check', 'run_check_logic']
@click.command('check')
@click.argument('path', type=click.Path(exists=True), default='.')
@click.option('--archives', '-a', is_flag=True, help='Modo Dossiê.')
@click.option('--clones', '-c', is_flag=True, help='Detecção de código duplicado (DRY).')
@click.option('--continue-on-error', '-coe', is_flag=True, help='Não para em erros de sintaxe.')
@click.option('--exclude', '-x', multiple=True, help='Ignora categorias específicas.')
@click.option('--fast', '-t', is_flag=True, help='Ignora análise de complexidade pesada.')
@click.option('--fix', '-f', is_flag=True, help='Aplica correções automáticas.')
@click.option('--fix-specify', '-fs', type=str, help='Executa apenas um tipo de reparo.')
@click.option('--full-power', '-fp', is_flag=True, help='Desativa ALB e força varredura total.')
@click.option('--no-cache', '-no', is_flag=True, help='Ignora o cache de arquivos.')
@click.option('--npp', is_flag=True, help='Integração com Notepad++.')
@click.option('--npp-clear', '-nppc', is_flag=True, help='Limpa marcações no editor.')
@click.option('--only', '-o', type=str, help='Filtra apenas uma categoria.')
@click.option('--security', '-s', is_flag=True, help='Ativa auditoria Aegis (Bandit/Safety).')
@click.option('--structural-risk', '-sr', default=False, show_default=True, help='Classifica risco estrutural Python (dinamismo/import hooks).')
@click.option('--ai/--no-ai', default=False, show_default=True, help='Aciona ponte IA (ORN) quando houver achados bloqueantes.')
@click.option('--format', 'out_fmt', type=click.Choice(['text', 'json']), default='text')
@click.option('--archaeology', '--arc', is_flag=True, help='Investiga a origem histórica de cada achado (Git Blame).')
@click.pass_context
def check(ctx, path: str, **kwargs):
    from .check_systems.check_io import CheckIO
    io = CheckIO(path)
    if kwargs.get('npp_clear'):
        from .check_systems.check_notepadpp import cleanup_npp_bridge
        cleanup_npp_bridge(io.project_root)
        return
    with ExecutionLogger('check', io.project_root, ctx.params) as logger:
        state = CheckState(root=io.project_root, target_path=io.target_abs, is_full_power=kwargs.get('full_power'))
        from .check_systems.check_engine import run_audit_engine
        run_audit_engine(state, io, **kwargs)
        if kwargs.get('security'):
            from .check_systems.check_security import analyze_security
            analyze_security(state)
        if kwargs.get('structural_risk', True):
            from .check_systems.check_structural import analyze_structural_risk
            analyze_structural_risk(state, io, **kwargs)
        from .check_systems.check_filters import apply_filters
        apply_filters(state, **kwargs)
        from .check_systems.check_refactor import analyze_refactor_opportunities
        analyze_refactor_opportunities(state)
        if kwargs.get('fix') or kwargs.get('fix_specify'): _apply_modular_fixes(state, kwargs.get('fix_specify'))
        if kwargs.get('npp'):
            run_npp_workflow(path, **kwargs)
            return
        from doxoade.tools.db_utils import _update_open_incidents
        _update_open_incidents(state.findings, state.target_path)
        for f in state.findings:
            logger.add_finding(
                f['severity'],
                f['message'],
                f.get('category'),
                f.get('file'),
                f.get('line'),
            )
        try:
            from .check_systems.check_lua_integration import signal_litexl_audit
            signal_litexl_audit(
                target_file=state.target_path,
                findings=state.findings,
                project_root=io.project_root,
                summary=state.summary,
            )
        except Exception: pass
        _render_output(state, kwargs)
        if kwargs.get('ai') and _has_blocking_findings(state):
            from ..API.orn_bridge import dispatch_check_errors_to_orn
            attempts = dispatch_check_errors_to_orn(path=state.target_path, summary=state.summary, findings=state.findings)
            if kwargs.get('out_fmt') == 'text':
                for item in attempts:
                    status = 'OK' if item.ok else 'FALHA'
                    click.echo(Fore.CYAN + f'[ORN-BRIDGE:{item.mode}] {status} - {item.detail}')
    from doxoade.tools.streamer import ufs
    ufs.clear()
    import sys
    if _has_blocking_findings(state): sys.exit(1)
def _render_output(state: CheckState, kwargs: dict):
    from .check_systems.check_utils import render_archived_view, _render_issue_summary
    from doxoade.tools.display import _present_results
    if kwargs.get('out_fmt') == 'json':
        import json
        click.echo(json.dumps({'summary': state.summary, 'findings': state.findings}, indent=2))
        return
    if kwargs.get('archives'): render_archived_view(state)
    else:
        legacy_data = {'summary': state.summary, 'findings': state.findings}
        _present_results('text', legacy_data)
    _render_issue_summary(state.findings, **kwargs)
def _apply_modular_fixes(state, fix_specify):
    from .check_systems.check_fixer import apply_fixes_to_state
    count = apply_fixes_to_state(state, fix_specify)
    if count > 0: click.echo(Fore.GREEN + f"\n✨ Auto-reparo concluído: {count} incidentes resolvidos.")
def _has_blocking_findings(state: CheckState) -> bool:
    if state.summary.get('critical', 0) > 0 or state.summary.get('errors', 0) > 0: return True
    for finding in state.findings:
        sev = str(finding.get('severity', '')).upper()
        if sev in {'ERROR', 'CRITICAL'}: return True
        if str(finding.get('category', '')).upper() == 'SYNTAX': return True
    return False
def _get_probe_path(probe_name):
    import os
    curr = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(curr, '..', 'probes', probe_name))
```

### ⚡ [Dionísio] `doxoade/commands/impact_systems/impact_contracts.py`
- **Complexity:** 64 | **Status:** stable
- **Functions:** _has_public_decorator, _has_return_annotation, _is_public, _annotation_to_str, _has_public_decorator, _is_public, _extract_param_info, extract_contracts, index_callers, detect_contract_violations, analyze_contracts_from_file, render_contracts_cli, contracts_to_mermaid, __init__, visit_FunctionDef, visit_AsyncFunctionDef, visit_Call, _node_id, _short_sig
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
from typing import Any, Dict, List, Optional, Tuple
def _has_public_decorator(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    PUBLIC_DECORATORS = {
        'command', 'group', 'option', 'argument',     
        'fixture', 'task',                            
        'route', 'get', 'post', 'put', 'delete',      
        'public', 'api',                              
    }
    for dec in node.decorator_list:
        target = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(target, ast.Attribute) and target.attr in PUBLIC_DECORATORS: return True
        if isinstance(target, ast.Name) and target.id in PUBLIC_DECORATORS: return True
    return False
def _has_return_annotation(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool: return node.returns is not None
def _is_public(
    name: str,
    node: ast.FunctionDef | ast.AsyncFunctionDef | None = None,
    promote_typed: bool = True,
) -> bool:
    if name.startswith('__') and name.endswith('__'): return True
    if not name.startswith('_'): return True
    if node is None: return False
    if _has_public_decorator(node): return True
    if promote_typed and _has_return_annotation(node): return True
    return False
def _annotation_to_str(node: Optional[ast.AST]) -> Optional[str]:
    if node is None: return None
    try: return ast.unparse(node)
    except Exception: return None
def _has_public_decorator(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    PUBLIC_DECORATORS = {
        'command', 'group', 'option', 'argument',     
        'fixture', 'task',                            
        'route', 'get', 'post', 'put', 'delete',      
        'public', 'api',                              
    }
    for dec in node.decorator_list:
        target = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(target, ast.Attribute) and target.attr in PUBLIC_DECORATORS: return True
        if isinstance(target, ast.Name) and target.id in PUBLIC_DECORATORS: return True
    return False
def _is_public(
    name: str,
    node: ast.FunctionDef | ast.AsyncFunctionDef | None = None,
    promote_typed: bool = True,
) -> bool:
    if name.startswith('__') and name.endswith('__'): return True
    if not name.startswith('_'): return True
    if node is None: return False
    if _has_public_decorator(node): return True
    if promote_typed and node.returns is not None: return True
    return False
def _extract_param_info(
    args: ast.arguments, param: ast.arg, arg_index: int
) -> Dict[str, Any]:
    default_expr = None
    positional = args.args
    defaults = args.defaults
    n_defaults = len(defaults)
    n_positional = len(positional)
    defaults_offset = n_positional - n_defaults
    if arg_index >= defaults_offset and arg_index < n_positional:
        default_node = defaults[arg_index - defaults_offset]
        default_expr = _annotation_to_str(default_node)
    return {
        'name': param.arg,
        'type': _annotation_to_str(param.annotation),
        'default': default_expr,
    }
def extract_contracts(tree: ast.AST, module: str) -> Dict[str, Dict[str, Any]]:
    contracts: Dict[str, Dict[str, Any]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
        if not _is_public(node.name, node=node): continue
        params: List[Dict[str, Any]] = []
        all_positional = list(node.args.args)
        for i, p in enumerate(all_positional): params.append(_extract_param_info(node.args, p, i))
        for p in node.args.kwonlyargs:
            params.append({
                'name': p.arg,
                'type': _annotation_to_str(p.annotation),
                'default': 'kwonly',
            })
        if node.args.vararg:
            params.append({
                'name': f'*{node.args.vararg.arg}',
                'type': _annotation_to_str(node.args.vararg.annotation),
                'default': 'variadic',
            })
        if node.args.kwarg:
            params.append({
                'name': f'**{node.args.kwarg.arg}',
                'type': _annotation_to_str(node.args.kwarg.annotation),
                'default': 'variadic',
            })
        returns = _annotation_to_str(node.returns)
        raises: List[str] = []
        for child in ast.iter_child_nodes(node):
            for sub in ast.walk(child):
                if isinstance(sub, ast.Raise) and isinstance(sub.exc, ast.Call):
                    if isinstance(sub.exc.func, ast.Name):
                        exc_name = sub.exc.func.id
                        if exc_name not in raises: raises.append(exc_name)
                elif isinstance(sub, ast.Raise) and isinstance(sub.exc, ast.Name):
                    exc_name = sub.exc.id
                    if exc_name not in raises: raises.append(exc_name)
        contracts[node.name] = {
            'module': module,
            'line': node.lineno,
            'params': params,
            'returns': returns,
            'raises': raises,
            'is_async': isinstance(node, ast.AsyncFunctionDef),
            'required_args': sum(
                1 for p in params
                if p['default'] is None or p['default'] == 'kwonly'
            ),
        }
    return contracts
class CallerExtractor(ast.NodeVisitor):
    def __init__(self, module: str):
        self.module = module
        self.current_func: Optional[str] = None
        self.callers: Dict[str, List[Dict[str, Any]]] = {}
        self._func_stack: List[str] = []
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._func_stack.append(node.name)
        prev = self.current_func
        self.current_func = node.name
        self.generic_visit(node)
        self.current_func = prev
        self._func_stack.pop()
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None: self.visit_FunctionDef(node)  
    def visit_Call(self, node: ast.Call) -> None:
        callee_name: Optional[str] = None
        is_self_call = False
        is_super_call = False
        if isinstance(node.func, ast.Name): callee_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            callee_name = node.func.attr
            if isinstance(node.func.value, ast.Name):
                if node.func.value.id in ('self', 'cls'): is_self_call = True
            if isinstance(node.func.value, ast.Call):
                if isinstance(node.func.value.func, ast.Name):
                    if node.func.value.func.id == 'super': is_super_call = True
        if callee_name:
            caller = self.current_func or '<module>'
            self.callers.setdefault(callee_name, []).append({
                'caller': caller,
                'module': self.module,
                'line': node.lineno,
                'args_passed': len(node.args),
                'kwargs_passed': [kw.arg for kw in node.keywords if kw.arg],
                'has_star_args': any(isinstance(a, ast.Starred) for a in node.args),
                'has_star_kwargs': any(kw.arg is None for kw in node.keywords),
                'is_self_call': is_self_call,      
                'is_super_call': is_super_call,    
            })
        self.generic_visit(node)
def index_callers(tree: ast.AST, module: str) -> Dict[str, List[Dict[str, Any]]]:
    extractor = CallerExtractor(module)
    extractor.visit(tree)
    return extractor.callers
def detect_contract_violations(
    contracts: Dict[str, Dict[str, Any]],
    callers: Dict[str, List[Dict[str, Any]]],
) -> List[Dict[str, Any]]:
    violations: List[Dict[str, Any]] = []
    for callee_name, contract in contracts.items():
        if contract.get('is_click_invoked'): continue
        declared_params = contract['params']
        declared_names = {p['name'] for p in declared_params}
        required_positional = contract['required_args']
        has_injected_ctx = contract.get('has_injected_ctx', False)
        for call in callers.get(callee_name, []):
            if call['has_star_args'] or call['has_star_kwargs']: continue
            if call.get('is_self_call') or call.get('is_super_call'): continue
            n_pos = call['args_passed']
            n_kw = len(call['kwargs_passed'])
            n_total = n_pos + n_kw
            n_req = required_positional
            effective_total = n_total + (1 if has_injected_ctx else 0)
            if n_total < n_req:
                violations.append({
                    'type': 'MISSING_ARGS',
                    'callee': callee_name,
                    'caller': call['caller'],
                    'module': call['module'],
                    'line': call['line'],
                    'expected': f'>={n_req}',
                    'got': n_total,
                    'detail': f"Faltam {n_req - n_total} argumento(s) obrigatório(s) "
                              f"(pos={n_pos}, kw={n_kw}, esperado>={n_req})",
                })
            elif n_total > len(declared_params):
                violations.append({
                    'type': 'EXTRA_ARGS',
                    'callee': callee_name,
                    'caller': call['caller'],
                    'module': call['module'],
                    'line': call['line'],
                    'expected': f'<={len(declared_params)}',
                    'got': n_total,
                    'detail': f"Excesso de {n_total - len(declared_params)} argumento(s)",
                })
            for kw_name in call['kwargs_passed']:
                if kw_name not in declared_names:
                    violations.append({
                        'type': 'UNEXPECTED_KWARG',
                        'callee': callee_name,
                        'caller': call['caller'],
                        'module': call['module'],
                        'line': call['line'],
                        'expected': 'kwarg declarado',
                        'got': kw_name,
                        'detail': f"kwarg '{kw_name}' não existe na assinatura",
                    })
    return violations
def analyze_contracts_from_file(
    file_path: str, module_name: str
) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, List[Dict[str, Any]]], List[Dict[str, Any]]]:
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f: source = f.read()
    try: tree = ast.parse(source, filename=file_path)
    except SyntaxError as e:
        return {}, {}, [{
            'type': 'SYNTAX_ERROR',
            'callee': '-',
            'caller': '-',
            'module': module_name,
            'line': e.lineno or 0,
            'expected': '-',
            'got': '-',
            'detail': f'Sintaxe inválida: {e.msg}',
        }]
    contracts = extract_contracts(tree, module_name)
    callers = index_callers(tree, module_name)
    violations = detect_contract_violations(contracts, callers)
    return contracts, callers, violations
def render_contracts_cli(
    contracts: Dict[str, Dict[str, Any]],
    violations: List[Dict[str, Any]],
    module: str,
    verbose: bool = False,
) -> None:
    from doxoade.tools.doxcolors import Fore, Style
    if not contracts:
        print(Fore.YELLOW + f"  (nenhum contrato público em '{module}')" + Style.RESET_ALL)
        return
    print(Fore.CYAN + f"  Módulo: {Fore.WHITE}{module}" + Style.RESET_ALL)
    print(Fore.CYAN + f"  Contratos públicos: {Fore.WHITE}{len(contracts)}{Style.RESET_ALL}")
    print()
    for name, c in sorted(contracts.items()):
        param_parts = []
        for p in c['params']:
            ptype = p['type'] or 'Any'
            pdef = f" = {p['default']}" if p['default'] else ''
            param_parts.append(f"{Fore.WHITE}{p['name']}{Style.RESET_ALL}: {Fore.CYAN}{ptype}{Style.RESET_ALL}{pdef}")
        params_str = ', '.join(param_parts)
        ret_str = c['returns'] or 'Any'
        ret_colored = f"{Fore.YELLOW}{ret_str}{Style.RESET_ALL}"
        async_prefix = f"{Fore.MAGENTA}async {Style.RESET_ALL}" if c['is_async'] else ''
        raises_str = ''
        if c['raises']:
            raises_list = ', '.join(c['raises'])
            raises_str = f" {Fore.RED}raises ({raises_list}){Style.RESET_ALL}"
        print(f"  {Fore.GREEN}ƒ {async_prefix}{name}{Style.RESET_ALL}({params_str}) -> {ret_colored}{raises_str}")
        if verbose: print(f"     {Style.DIM}Linha {c['line']} | required_args={c['required_args']}{Style.RESET_ALL}")
    if violations:
        print()
        print(Fore.RED + f"  ⚠ {len(violations)} violação(ões) de contrato:" + Style.RESET_ALL)
        for v in violations:
            sev_color = Fore.RED if v['type'] in ('MISSING_ARGS', 'UNEXPECTED_KWARG') else Fore.YELLOW
            print(
                f"    {sev_color}✘ [{v['type']}]{Style.RESET_ALL} "
                f"{Fore.WHITE}{v['caller']}{Style.RESET_ALL}:{v['line']} → "
                f"{Fore.CYAN}{v['callee']}{Style.RESET_ALL} "
                f"({v['detail']})"
            )
    else:
        print()
        print(Fore.GREEN + "  ✔ Nenhuma violação de contrato detectada." + Style.RESET_ALL)
def contracts_to_mermaid(
    contracts: Dict[str, Dict[str, Any]],
    callers: Dict[str, List[Dict[str, Any]]],
    module: str,
) -> str:
    def _node_id(name: str) -> str: return 'c_' + name.replace('.', '_').replace('-', '_')
    def _short_sig(name: str, c: Dict[str, Any]) -> str:
        n_params = len(c['params'])
        ret = (c['returns'] or 'Any')[:20]
        return f"{name}({n_params} args)<br/>→ {ret}"
    lines = ['flowchart LR']
    lines.append('  classDef publicFunc fill:
    lines.append('  classDef callerFunc fill:
    for name, c in contracts.items():
        nid = _node_id(name)
        label = _short_sig(name, c)
        lines.append(f'  {nid}["{label}"]:::publicFunc')
    seen_edges = set()
    for callee, calls in callers.items():
        if callee not in contracts: continue
        for call in calls:
            caller = call['caller']
            if caller == '<module>':
                caller_nid = 'c_module'
                if caller_nid not in seen_edges:
                    lines.append(f'  {caller_nid}(["📦 {module}"])')
                    seen_edges.add(caller_nid)
            else:
                caller_nid = _node_id(caller)
                if caller_nid not in seen_edges:
                    lines.append(f'  {caller_nid}["{caller}()"]:::callerFunc')
                    seen_edges.add(caller_nid)
            callee_nid = _node_id(callee)
            args_label = f"{call['args_passed']} args"
            edge_key = (caller_nid, callee_nid, call['line'])
            if edge_key not in seen_edges:
                lines.append(f'  {caller_nid} -- "{args_label}" --> {callee_nid}')
                seen_edges.add(edge_key)
    return '\n'.join(lines)
```

### ⚡ [Hades] `doxoade/commands/impact_systems/impact_utils.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** get_file_metadata, load_impact_cache, save_impact_cache, path_to_module_name, resolve_relative_import, get_coupling_status

```python
import os
import json
from pathlib import Path
def get_file_metadata(fp: str) -> tuple:
    try:
        st = os.stat(fp)
        return (int(st.st_mtime), st.st_size)
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context='get_file_metadata', debug=True)
        return (0, 0)
def load_impact_cache(root_path: str) -> dict:
    cache_file = Path(root_path) / '.doxoade_cache' / 'impact_index.json'
    if not cache_file.exists(): return {}
    try:
        with open(cache_file, 'r', encoding='utf-8') as f: return json.load(f)
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context='load_impact_cache', debug=True)
        return {}
def save_impact_cache(root_path: str, data: dict):
    cache_dir = Path(root_path) / '.doxoade_cache'
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / 'impact_index.json'
    try:
        with open(cache_file, 'w', encoding='utf-8') as f: json.dump(data, f, indent=2)
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context=f'Erro ao escrever {cache_file}', debug=True)
def path_to_module_name(file_path: str, search_path: str) -> str:
    try:
        rel_path = os.path.relpath(file_path, search_path)
        base = os.path.splitext(rel_path)[0]
        return base.replace(os.sep, '.').replace('/', '.')
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context='path_to_module_name', debug=True)
        return 'unknown'
def resolve_relative_import(module: str, level: int, current_module: str) -> str:
    if level == 0: return module
    parts = current_module.split('.')
    target_parts = parts[:-level]
    if module: target_parts.append(module)
    return '.'.join(target_parts)
def get_coupling_status(fan_out: int, fan_in: int):
    from doxoade.tools.doxcolors import Fore
    total = fan_out + fan_in
    if total == 0: return (0.0, (Fore.GREEN, 'Independente'))
    instability = fan_out / total
    if instability > 0.7: return (instability, (Fore.RED, 'Frágil/Dependente'))
    if instability < 0.3: return (instability, (Fore.CYAN, 'Sólido/Central'))
    return (instability, (Fore.YELLOW, 'Estável'))
```

### ⚡ [Anúbis] `doxoade/commands/lite_xl_systems/engine_lite_xl.py`
- **Complexity:** 15 | **Status:** stable
- **Functions:** run_health_gate, get_probe_dir, get_probe_files, get_template_files, generate_sovereign_init, get_workspace_dir, get_workspace_backup_dir, get_session_artifacts, backup_workspace_state, restore_workspace_state, get_stable_init_path, get_broken_init_path, promote_to_stable_snapshot, restore_stable_snapshot, get_code_snippet, fix_templates, get_user_dir, get_template_dir, get_init_lua_path, get_session_log_path, get_error_txt_path, get_ipc_queue_path, bootstrap_templates_if_missing, verify_templates, find_executable, is_process_alive, is_running, focus_running_window, resolve_target_path, _blank_keep_lines, compile_scan_lua, _get_lua_manager, _find_lua_runtime, ensure_lua_runtime, lua_runtime_info, true_compile_check, probe_boot, send_to_running_instance, cleanup_old_shims, install_terminal_shims, diagnose_init_file, parse_keybindings, audit_keybindings, graceful_shutdown, launch_with_safety_guard, install_sovereign_config, _clear_ipc_queue, kill_ghost_processes, get_sandbox_dir, generate_sandbox_init, launch_sandbox, get_shadow_harness_path, run_shadow_audit
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from typing import Dict, List, Tuple, Any, Optional, Union
from pathlib import Path
from .lite_xl_paths import LiteXLPaths
from .lite_xl_init_builder import LiteXLInitBuilder
from .lite_xl_snapshots import LiteXLSnapshots
from .lite_xl_process import LiteXLProcess
from .lite_xl_diagnostics import LiteXLDiagnostics
NOTEPADPP_CANONICAL_KEYS = {
    "ctrl+n": "doxoade:new-doc",
    "ctrl+o": "core:open-file",
    "ctrl+s": "doxoade.commands.git_systems.save:save",
    "ctrl+shift+s": "doc:save-all",
    "ctrl+w": "root:close",
    "ctrl+f": "find-replace:find",
    "ctrl+h": "find-replace:replace",
    "f3": "find-replace:repeat-find",
    "shift+f3": "find-replace:previous-find",
    "ctrl+g": "doc:go-to-line",
    "ctrl+d": "doc:duplicate-lines",
    "ctrl+q": "doc:toggle-line-comments",
    "ctrl+tab": "root:switch-to-next-tab",
    "ctrl+shift+tab": "root:switch-to-previous-tab",
    "ctrl+alt+d": "root:move-tab-to-opposite-panel",
    "ctrl+,": "doxoade:open-init-lua",
    "ctrl+alt+y": "doxoade:toggle-litexl-in-tree",
    "ctrl+alt+o": "treeview:add-project-folder",
    "ctrl+alt+r": "treeview:remove-project-folder",
    "ctrl+alt+c": "doxoade:copy-path-menu",
    "f1": "doxoade:show-shortcuts-cheat-sheet",
}
KNOWN_LITEXL_MODULES = {
    "core": "Core Engine",
    "core.common": "Common Utilities & Fuzzy Match",
    "core.config": "Configuration System",
    "core.style": "Theme & Styling",
    "core.command": "Command Dispatcher",
    "core.keymap": "Keymap Manager",
    "core.node": "Node Tree Layout",
    "core.docview": "Document View",
    "core.doc": "Document Buffer",
    "core.view": "Base View",
    "core.rootview": "Root Layout View",
    "core.rencache": "Render Cache System",
    "core.logview": "Log Viewer Panel",
    "renderer": "C-Level Native Renderer (Global)",
    "system": "C-Level System API (Global)",
    "regex": "C-Level Regex Engine",
}
UNIVERSAL_RENCACHE_POLYFILL = (
    'local rencache = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)'
)
UNIVERSAL_RENDERER_POLYFILL = (
    'local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)'
)
class LiteXLEngine:
    @classmethod
    def run_health_gate(cls) -> Dict[str, Any]: return LiteXLDiagnostics.run_health_gate()
    @classmethod
    def get_probe_dir(cls) -> Path: return LiteXLPaths.get_probe_dir()
    @classmethod
    def get_probe_files(cls) -> List[Path]: return LiteXLPaths.get_probe_files()
    @classmethod
    def get_template_files(cls) -> List[Path]: return LiteXLInitBuilder.get_template_files()
    @classmethod
    def generate_sovereign_init(cls) -> str: return LiteXLInitBuilder.generate_sovereign_init()
    @classmethod
    def get_workspace_dir(cls) -> Path: return LiteXLPaths.get_workspace_dir()
    @classmethod
    def get_workspace_backup_dir(cls) -> Path: return LiteXLPaths.get_workspace_backup_dir()
    @classmethod
    def get_session_artifacts(cls) -> List[Path]: return LiteXLSnapshots.get_session_artifacts()
    @classmethod
    def backup_workspace_state(cls) -> bool: return LiteXLSnapshots.backup_workspace_state()
    @classmethod
    def restore_workspace_state(cls) -> bool: return LiteXLSnapshots.restore_workspace_state()
    @classmethod
    def get_stable_init_path(cls) -> Path: return LiteXLPaths.get_stable_init_path()
    @classmethod
    def get_broken_init_path(cls) -> Path: return LiteXLPaths.get_broken_init_path()
    @classmethod
    def promote_to_stable_snapshot(cls) -> bool: return LiteXLSnapshots.promote_to_stable_snapshot()
    @classmethod
    def restore_stable_snapshot(cls) -> Tuple[bool, str]: return LiteXLSnapshots.restore_stable_snapshot()
    @staticmethod
    def get_code_snippet(line_no, radius=2) -> List[Tuple[int, bool, str]]: return LiteXLInitBuilder.get_code_snippet(line_no, radius)
    @classmethod
    def fix_templates(cls, dry_run=True) -> Dict[str, Any]: return LiteXLInitBuilder.fix_templates(dry_run)
    @staticmethod
    def get_user_dir() -> Path: return LiteXLPaths.get_user_dir()
    @classmethod
    def get_template_dir(cls) -> Path: return LiteXLPaths.get_template_dir()
    @classmethod
    def get_init_lua_path(cls) -> Path: return LiteXLPaths.get_init_lua_path()
    @classmethod
    def get_session_log_path(cls) -> Path: return LiteXLPaths.get_session_log_path()
    @classmethod
    def get_error_txt_path(cls) -> Path: return LiteXLPaths.get_error_txt_path()
    @classmethod
    def get_ipc_queue_path(cls) -> Path: return LiteXLPaths.get_ipc_queue_path()
    @classmethod
    def bootstrap_templates_if_missing(cls): return LiteXLPaths.bootstrap_templates_if_missing()
    @classmethod
    def verify_templates(cls) -> Dict[str, Any]: return LiteXLInitBuilder.verify_templates()
    @classmethod
    def find_executable(cls) -> Optional[Path]: return LiteXLProcess.find_executable()
    @classmethod
    def is_process_alive(cls) -> bool: return LiteXLProcess.is_process_alive()
    @classmethod
    def is_running(cls, focus_window=True) -> bool: return LiteXLProcess.is_running(focus_window)
    @classmethod
    def focus_running_window(cls) -> bool: return LiteXLProcess.focus_running_window()
    @classmethod
    def resolve_target_path(cls, raw_path) -> Tuple[Optional[str], bool, bool]: return LiteXLProcess.resolve_target_path(raw_path)
    @staticmethod
    def _blank_keep_lines() -> str: return LiteXLInitBuilder._blank_keep_lines()
    @classmethod
    def compile_scan_lua(cls, source) -> List[str]: return LiteXLInitBuilder.compile_scan_lua(source)
    @classmethod
    def _get_lua_manager(cls): return LiteXLPaths._get_lua_manager()
    @classmethod
    def _find_lua_runtime(cls) -> Optional[str]: return LiteXLPaths._find_lua_runtime()
    @classmethod
    def ensure_lua_runtime(cls) -> Optional[str]: return LiteXLPaths.ensure_lua_runtime()
    @classmethod
    def lua_runtime_info(cls) -> Optional[Tuple[str, str]]: return LiteXLPaths.lua_runtime_info()
    @classmethod
    def true_compile_check(cls, path) -> Optional[str]: return LiteXLInitBuilder.true_compile_check(path)
    @classmethod
    def probe_boot(cls, timeout=8.0, start_time=None) -> bool: return LiteXLProcess.probe_boot(timeout, start_time)
    @classmethod
    def send_to_running_instance(cls, target_path) -> Tuple[bool, str]: return LiteXLProcess.send_to_running_instance(target_path)
    @classmethod
    def cleanup_old_shims(cls): return LiteXLProcess.cleanup_old_shims()
    @classmethod
    def install_terminal_shims(cls) -> List[str]: return LiteXLProcess.install_terminal_shims()
    @classmethod
    def diagnose_init_file(cls, init_path) -> Dict[str, Any]: return LiteXLDiagnostics.diagnose_init_file(init_path)
    @classmethod
    def parse_keybindings(cls, init_path: Path) -> dict:
        import re
        from collections import defaultdict
        raw_bytes = init_path.read_bytes() if init_path.exists() else b""
        if raw_bytes.startswith(b"\x1bLua"):
            user_dir = cls.get_user_dir()
            fallback_sources = [
                user_dir / ".doxoade" / "diagnostics" / "last_preflight_aot_production.lua",
                user_dir / ".doxoade" / "diagnostics" / "last_preflight_aot_test.lua",
            ]
            content = ""
            for src in fallback_sources:
                if src.exists():
                    content = src.read_text(encoding="utf-8", errors="replace")
                    break
            if not content:
                from .lite_xl_init_builder import LiteXLInitBuilder
                content = LiteXLInitBuilder.generate_sovereign_init()
        else: content = raw_bytes.decode("utf-8", errors="replace")
        content = re.sub(r'--\[\[.*?\]\]', '', content, flags=re.DOTALL)
        content = re.sub(r'--[^\n]*', '', content)
        keymaps = defaultdict(list)
        pattern_str = re.compile(r'\[\s*["\']([a-zA-Z0-9_+\-]+)["\']\s*\]\s*=\s*["\']([a-zA-Z0-9_\-:]+)["\']')
        for match in pattern_str.finditer(content):
            key_combo = match.group(1).strip().lower()
            if ":" not in key_combo and "+" not in key_combo and not key_combo.startswith("f") and key_combo not in (
                "tab", "escape", "return", "enter", "space", "backspace", "delete"
            ):
                continue
            command = match.group(2).strip()
            if command not in keymaps[key_combo]: keymaps[key_combo].append(command)
        pattern_tbl = re.compile(r'\[\s*["\']([a-zA-Z0-9_+\-]+)["\']\s*\]\s*=\s*\{(.*?)\}', re.DOTALL)
        for match in pattern_tbl.finditer(content):
            key_combo = match.group(1).strip().lower()
            if "+" not in key_combo and not key_combo.startswith("f") and key_combo not in (
                "tab", "escape", "return", "enter", "space", "backspace", "delete"
            ):
                continue
            tbl_content = match.group(2)
            cmds = re.findall(r'["\']([a-zA-Z0-9_\-:]+)["\']', tbl_content)
            for cmd in cmds:
                cmd = cmd.strip()
                if cmd and cmd not in keymaps[key_combo]: keymaps[key_combo].append(cmd)
        return dict(keymaps)
    @classmethod
    def audit_keybindings(cls, init_path: Path) -> dict:
        keymaps = cls.parse_keybindings(init_path)
        NPP_ESSENTIALS = {
            "ctrl+c": ["doc:copy"],
            "ctrl+v": ["doc:paste"],
            "ctrl+x": ["doc:cut"],
            "ctrl+z": ["doc:undo"],
            "ctrl+y": ["doc:redo"],
            "ctrl+s": ["doc:save"],
            "ctrl+shift+s": ["doc:save-all"],
            "ctrl+f": ["find-replace:find"],
            "ctrl+h": ["find-replace:replace", "doxoade:interactive-find-replace"],
            "ctrl+o": ["core:open-file", "doxoade:open-file"],
            "ctrl+n": ["core:new-doc", "doxoade:new-doc"],
            "ctrl+w": ["root:close"],
            "ctrl+tab": ["root:switch-to-next-tab"],
            "ctrl+shift+tab": ["root:switch-to-previous-tab"],
            "ctrl+q": ["doc:toggle-line-comments"],
            "ctrl+d": ["doc:duplicate-lines"],
        }
        npp_covered = []
        npp_missing = []
        for key, expected_cmds in NPP_ESSENTIALS.items():
            if key in keymaps:
                if any(cmd in keymaps[key] for cmd in expected_cmds): npp_covered.append({"key": key, "cmds": keymaps[key]})
                else: npp_missing.append({"key": key, "expected": expected_cmds[0], "actual": keymaps[key]})
            else: npp_missing.append({"key": key, "expected": expected_cmds[0], "actual": None})
        bindings_list = []
        for k, v in sorted(keymaps.items()): bindings_list.append({"raw_key": k, "command": ", ".join(v)})
        return {
            "npp_covered": npp_covered,
            "npp_missing": npp_missing,
            "bindings_list": bindings_list,
            "raw_map": keymaps,
            "total": len(keymaps)
        }
    @classmethod
    def graceful_shutdown(cls, timeout=1.5) -> bool: return LiteXLProcess.graceful_shutdown(timeout)
    @classmethod
    def launch_with_safety_guard(cls, target_path=None, restore_session=True, *args, **kwargs) -> Tuple[bool, str]: return LiteXLProcess.launch_with_safety_guard(target_path, restore_session, *args, **kwargs)
    @classmethod
    def install_sovereign_config(cls, force=False, backup=True, **kwargs) -> Tuple[bool, str]: return LiteXLInitBuilder.install_sovereign_config(force, backup, **kwargs)
    @classmethod
    def _clear_ipc_queue(cls) -> None: return LiteXLProcess._clear_ipc_queue()
    @classmethod
    def kill_ghost_processes(cls): return LiteXLProcess.kill_ghost_processes()
    @classmethod
    def get_sandbox_dir(cls) -> Path: return LiteXLPaths.get_sandbox_dir()
    @classmethod
    def generate_sandbox_init(cls, test_module=None) -> str: return LiteXLInitBuilder.generate_sandbox_init(test_module)
    @classmethod
    def launch_sandbox(cls, target_file=None) -> Tuple[bool, str]: return LiteXLProcess.launch_sandbox(target_file)
    @classmethod
    def get_shadow_harness_path(cls) -> Path: return LiteXLDiagnostics.get_shadow_harness_path()
    @classmethod
    def run_shadow_audit(cls) -> Dict[str, Any]: return LiteXLDiagnostics.run_shadow_audit()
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
    if not DB_FILE.parent.exists(): DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    import doxoade.tools.aegis.nexus_db as sqlite3
    import inspect
    try:
        stack = inspect.stack()
        caller_path = stack[1].filename if len(stack) > 1 else "unknown"
        caller_name = os.path.basename(caller_path)
    except Exception: caller_name = "internal"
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
    except Exception: pass
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA cache_size=-4000")
    if os.environ.get("DOXOADE_HORUS_ACTIVE") == "1": conn.execute("PRAGMA synchronous=FULL")
    else: conn.execute("PRAGMA synchronous=NORMAL")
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
def _m_v10_v14_genesis(cursor): cursor.execute("\n    CREATE TABLE IF NOT EXISTS solution_templates (\n        id INTEGER PRIMARY KEY AUTOINCREMENT,\n        problem_pattern TEXT NOT NULL UNIQUE,\n        solution_template TEXT NOT NULL,\n        category TEXT NOT NULL,\n        confidence INTEGER DEFAULT 1,\n        created_at TEXT NOT NULL,\n        type TEXT DEFAULT 'HARDCODED',\n        diff_pattern TEXT\n    );")
def _m_v15_chronos(cursor):
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS command_history (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, session_uuid TEXT NOT NULL,\n        timestamp TEXT NOT NULL, command_name TEXT NOT NULL,\n        full_command_line TEXT NOT NULL, working_dir TEXT NOT NULL,\n        exit_code INTEGER, duration_ms REAL, cpu_percent REAL DEFAULT 0,\n        peak_memory_mb REAL DEFAULT 0, io_read_mb REAL DEFAULT 0,\n        io_write_mb REAL DEFAULT 0, profile_data TEXT, system_info TEXT,\n        line_profile_data TEXT\n    );')
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS file_audit (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, command_id INTEGER NOT NULL,\n        file_path TEXT NOT NULL, operation_type TEXT NOT NULL,\n        diff_content TEXT, backup_path TEXT,\n        FOREIGN KEY (command_id) REFERENCES command_history (id)\n    );')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cmd_hist_ts ON command_history(timestamp);')
def _m_v19_payloads(cursor):
    try: cursor.execute('ALTER TABLE command_history ADD COLUMN compressed_payload BLOB;')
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
    finally: conn.close()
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
            try: stats['counts'][t] = alexandria_write(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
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
        if conn: conn.close()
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
    finally: conn.close()
def get_db_path(): return GLOBAL_DB_FILE
def start_persistence_worker():
    from .tools.db_utils import start_persistence_worker as start_real
    start_real()
def get_active_db_path(): return GLOBAL_DB_FILE
def _resolve_db_logic(): return GLOBAL_DB_FILE
def _validate_dynamic_payload(payload: str, mode: str):
    if os.environ.get('DOXOADE_AUTHORIZED_RUN') == '1': return 
    payload_clean = payload.replace(" ", "").replace("\t", "").lower()
def alexandria_write(query, params=()):
    from doxoade.tools.alexandria.engine import alexandria
    q = query.strip().upper()
    if q.startswith(('SELECT', 'PRAGMA', 'EXPLAIN')):
        from doxoade.core_database import get_db_connection
        conn = get_db_connection()
        try: return conn.execute(query, params)
        finally: pass  
    alexandria.enqueue(query, params)
DB_FILE = get_active_db_path()
```

### ⚡ [Dionísio] `doxoade/dnm.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** __init__, _load_ignore_spec, is_ignored, scan

```python
import os
import logging
from typing import List, Optional
from pathlib import Path
from doxoade.tools.filesystem import is_ignored as central_is_ignored
from doxoade.tools.filesystem import _get_project_config
try: import pathspec
except ImportError: 
    pathspec = None
    logging.warning("Módulo 'pathspec' não encontrado. O DNM usará filtragem simplificada.")
    import importlib
    try: pathspec = importlib.import_module('pathspec')
    except Exception as e:
        import traceback
        print(f'\x1b[31m ■ Erro: {e}')
        traceback.print_tb(e.__traceback__)
        raise
try: import msvcrt 
except ImportError: msvcrt = None 
class DNM:
    SYSTEM_IGNORES = {
        '__pycache__', '.git', '.hg', '.svn', '.tox', '.venv',
        'venv', 'pytest_temp_dir', 'recovery_zone',
        'tmp', 'env', 'node_modules', '.idea', '.vscode',
        'dist', 'build', 'doxoade.egg-info', 'htmlcov', '.pytest_cache',
        'thirdparty', 'nppBackup', 'tests', 'regression_tests'
    }
    FORGE_JUNK = {
        'foundry', 'opt_py', 'staging', 'lib_bin', 
        '.doxoade_cache', 'c_lang_build', 'obj'
    }
    def __init__(self, root_path: str='.'):
        self.root = Path(root_path).resolve()
        self.ignore_spec = self._load_ignore_spec()
    def _load_ignore_spec(self) -> Optional[pathspec.PathSpec]:
        patterns = list(self.SYSTEM_IGNORES)
        try:
            config = _get_project_config(None, start_path=str(self.root))
            toml_ignores = config.get('ignore', [])
            patterns.extend(toml_ignores)
        except Exception: pass
        gitignore = self.root / '.gitignore'
        if gitignore.exists():
            try:
                with open(gitignore, 'r', encoding='utf-8') as f: patterns.extend(f.read().splitlines())
            except Exception: pass
        if len(patterns) == len(self.SYSTEM_IGNORES):
            patterns.append('*.pyc')
            patterns.append('__pycache__/')
        if pathspec is None: return None
        return pathspec.PathSpec.from_lines('gitwildmatch', patterns)
    def is_ignored(self, file_path) -> bool:
        abs_p = os.path.abspath(file_path).replace('\\', '/')
        path_parts = set(abs_p.lower().split('/'))
        if not path_parts.isdisjoint(self.FORGE_JUNK): return True
        if any(x in abs_p for x in ['nppBackup', '.bak', 'pytest_temp_dir']): return True
        if central_is_ignored(abs_p, str(self.root)): return True
        return False
    def scan(self, extensions: Optional[List[str]]=None, include_internal: bool = False) -> List[str]:
        valid_files = []
        if extensions: extensions = {e.lower() if e.startswith('.') else f'.{e.lower()}' for e in extensions}
        for root, dirs, files in os.walk(str(self.root)):
            dirs[:] = [d for d in dirs if d.lower() not in self.FORGE_JUNK and not self.is_ignored(Path(root) / d)]
            for file in files:
                file_path = Path(root) / file
                if extensions and file_path.suffix.lower() not in extensions: continue
                if self.is_ignored(file_path) and not include_internal: continue
                canonical_path = str(file_path.absolute()).replace('\\', '/')
                valid_files.append(canonical_path)
        return sorted(valid_files)
try:
    from doxoade.tools.vulcan.bridge import vulcan_bridge
    vulcan_bridge.apply_turbo('dnm', globals())
except Exception as e:
    import sys as dox_exc_sys
    _, exc_obj, exc_tb = dox_exc_sys.exc_info()
    fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
    line_number = exc_tb.tb_lineno
    print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
```

### ⚡ [Hades] `doxoade/tools/aegis/nexus_db.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** connect, __getattr__, __init__, execute, __getattr__, __iter__, __init__, row_factory, row_factory, commit, rollback, cursor, __enter__, __exit__, __getattr__

```python
# -*- coding: utf-8 -*-
import sqlite3 as real_sqlite3  
import logging
Error = real_sqlite3.Error
OperationalError = real_sqlite3.OperationalError
IntegrityError = real_sqlite3.IntegrityError
DatabaseError = real_sqlite3.DatabaseError
ProgrammingError = real_sqlite3.ProgrammingError
Row = real_sqlite3.Row
class AegisCursor:
    def __init__(self, cursor): self._cursor = cursor
    def execute(self, sql, parameters=()):
        forbidden = ['DROP TABLE', 'TRUNCATE', 'ATTACH DATABASE', 'DETACH DATABASE']
        sql_upper = sql.upper()
        for cmd in forbidden:
            if cmd in sql_upper:
                logging.error(f"Aegis DB Block: Tentativa de executar comando proibido: {cmd}")
                raise PermissionError(f"Aegis DB Firewall: O comando '{cmd}' foi bloqueado por política de segurança.")
        return self._cursor.execute(sql, parameters)
    def __getattr__(self, name): return getattr(self._cursor, name)
    def __iter__(self): return iter(self._cursor)
class AegisConnection:
    def __init__(self, conn): self._conn = conn
    @property
    def row_factory(self): return self._conn.row_factory
    @row_factory.setter
    def row_factory(self, value): self._conn.row_factory = value
    def commit(self): self._conn.commit()
    def rollback(self): self._conn.rollback()
    def cursor(self): return AegisCursor(self._conn.cursor())
    def __enter__(self): return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type: self._conn.rollback()
        else: self._conn.commit()
    def __getattr__(self, name): return getattr(self._conn, name)
def connect(*args, **kwargs):
    if 'check_same_thread' not in kwargs: kwargs['check_same_thread'] = False
    conn = real_sqlite3.connect(*args, **kwargs)
    return AegisConnection(conn)
def __getattr__(name): return getattr(real_sqlite3, name)
```

### ⚡ [Hades] `doxoade/tools/alexandria/engine.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** alexandria_write, __init__, enqueue, _init_db_structure, _worker
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import queue
import sqlite3
import threading
from pathlib import Path
class AlexandriaEngine:
    def __init__(self):
        self.queue = queue.Queue()
        self._thread = None
        self._idle_timeout = 0.1  
        self._lock = threading.Lock()
    def enqueue(self, query, params=()):
        self.queue.put((query, params))
        with self._lock:
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(target=self._worker, daemon=True)
                self._thread.start()
    def _init_db_structure(self, cursor: sqlite3.Cursor):
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS operational_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                subsystem TEXT,
                action TEXT,
                data TEXT,
                pid INTEGER,
                level TEXT,
                message TEXT,
                details TEXT
            )
        """)
        cursor.execute("PRAGMA table_info(operational_logs)")
        colunas_existentes = {info[1] for info in cursor.fetchall()}
        colunas_modernas = [
            ("subsystem", "TEXT"),
            ("action", "TEXT"),
            ("data", "TEXT"),
            ("pid", "INTEGER"),
            ("level", "TEXT"),
            ("message", "TEXT"),
            ("details", "TEXT")
        ]
        for nome_coluna, tipo_coluna in colunas_modernas:
            if nome_coluna not in colunas_existentes:
                try: cursor.execute(f"ALTER TABLE operational_logs ADD COLUMN {nome_coluna} {tipo_coluna}")
                except sqlite3.OperationalError: pass
    def _worker(self):
        from doxoade.tools.core_locator import GLOBAL_DB_FILE, GLOBAL_DATA_DIR
        GLOBAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
        os.makedirs(os.path.dirname(str(GLOBAL_DB_FILE)), exist_ok=True)
        conn = sqlite3.connect(str(GLOBAL_DB_FILE), timeout=30.0)
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")
        cursor = conn.cursor()
        self._init_db_structure(cursor)
        conn.commit()
        while True:
            try:
                task = self.queue.get(timeout=self._idle_timeout)
                if task is None: break
                batch = [task]
                while not self.queue.empty() and len(batch) < 50:
                    try: batch.append(self.queue.get_nowait())
                    except queue.Empty: break
                try:
                    cursor.execute("BEGIN TRANSACTION")
                    for q, p in batch: cursor.execute(q, p)
                    conn.commit()
                except sqlite3.OperationalError as e:
                    conn.rollback()
                    if "no such column" in str(e) or "has no column" in str(e):
                        self._init_db_structure(cursor)
                        cursor.execute("BEGIN TRANSACTION")
                        for q, p in batch: cursor.execute(q, p)
                        conn.commit()
                    else: raise e
                for _ in batch: self.queue.task_done()
            except queue.Empty:
                break
            except Exception as e:
                try: conn.rollback()
                except Exception: pass
                try: self.queue.task_done()
                except ValueError: pass
        conn.close()
alexandria = AlexandriaEngine()
def alexandria_write(query, params=()): alexandria.enqueue(query, params)
```

### ⚡ [Zeus] `doxoade/tools/display.py`
- **Complexity:** 25 | **Status:** stable
- **Functions:** _get_lexicon_remedy, _get_icon, _present_results, _print_finding_details, _print_summary, _present_diff_output, _format_timestamp, _print_summary

```python
import click
import re, sys
from collections import Counter
from datetime import datetime
from doxoade.tools.doxcolors import Fore, Style
from doxoade.core_database import get_db_connection
from .display_systems import display_elements as ui
def _get_lexicon_remedy(f_hash, message=None):
    try:
        conn = get_db_connection()
        res = conn.execute("SELECT snippet_fixed FROM knowledge_lexicon WHERE finding_hash = ?", (f_hash,)).fetchone()
        if not res and message: res = conn.execute("SELECT snippet_fixed FROM knowledge_lexicon WHERE message = ? LIMIT 1", (message,)).fetchone()
        conn.close()
        return res[0] if res else None
    except Exception as e:
        import logging as _dox_log
        _dox_log.error(f"[INFRA] _get_lexicon_remedy: {e}")
        return None
def _get_icon(emoji, fallback):
    try:
        emoji.encode(sys.stdout.encoding or 'ascii')
        return emoji
    except UnicodeEncodeError: return fallback
ICON_LIGHTBULB = _get_icon('💡', '[!]')
ICON_WRENCH = _get_icon('🛠', '->')
def _present_results(output_format, results, max_issues=50, verbose=False):
    findings = results.get('findings', [])
    summary = results.get('summary', {})
    if output_format == 'json':
        import json
        click.echo(json.dumps(results, indent=2))
        return
    if not findings:
        click.secho("\n✨ [ESTADO DE OURO] Excelência mantida.", fg='green', bold=True)
        return
    ui.sep(color=Fore.WHITE, dim=False)
    click.echo(f"{Fore.CYAN}{Style.BRIGHT}🔍 RESULTADOS DA AUDITORIA{Style.RESET_ALL}")
    click.echo(f"   Criticos: {summary.get('critical')} | Erros: {summary.get('errors')} | Avisos: {summary.get('warnings')}")
    ui.sep(color=Fore.WHITE, dim=False)
    grouped = {}
    for f in findings:
        path = f.get('file') or 'GLOBAL'
        grouped.setdefault(path, []).append(f)
    for file_path, issues in grouped.items():
        ui.file_panel(file_path)
        for finding in issues: _print_finding_details(finding)
    ui.sep()
def _print_finding_details(finding):
    severity = finding.get('severity', 'INFO').upper()
    category = (finding.get('category') or 'UNCATEGORIZED').upper()
    f_hash = finding.get('finding_hash') or finding.get('hash')
    file_path = finding.get('file')
    line_num = finding.get('line', 0)
    action = finding.get('suggestion_action')
    click.echo(ui.badge(severity, category, finding.get('message')))
    click.echo(f"     {Style.DIM}↳ {Fore.CYAN}{file_path}:{line_num}{Style.RESET_ALL}")
    ui.code_block(file_path, line_num, finding.get('snippet'))
    remedy_text = _get_lexicon_remedy(f_hash)
    if action:
        orig_line_idx = line_num - 1 if action == 'FIX_BLOCK_SYNTAX' else line_num
        original_line = ""
        if finding.get('snippet'): original_line = finding['snippet'].get(str(orig_line_idx)) or finding['snippet'].get(orig_line_idx, "")
        ui.remedy(
            f"doxoade check --fix -fs {action}", 
            is_historical=False,
            fixed_content=finding.get('suggestion_content'),
            original_content=original_line,
            line_num=orig_line_idx
        )
    if finding.get('archaeology'):
        arc = finding['archaeology']
        attr = finding.get('attrition')
        click.echo(f"     {Fore.BLUE}🏛️  ORIGEM: {Fore.WHITE}{arc['date_str']} ({arc['hash'][:7]})")
        if attr and attr.get('evidence'):
            click.echo(f"     {Fore.MAGENTA}🥀 ATRIÇÃO: {Fore.WHITE}Uso removido em {attr['date']} ({attr['hash'][:7]})")
            for line in attr['evidence']: click.echo(f"      {Fore.RED}{Style.DIM} - {line[:70]}{Style.RESET_ALL}")
def _print_summary(results, ignored_count):
    findings = results.get('findings', [])
    display_findings = [f for f in findings if f.get('hash') not in (ignored_count or set())]
    click.echo(Style.BRIGHT + '\n' + '-' * 60)
    if not display_findings:
        click.echo(Fore.GREEN + '[OK] Análise concluída. Nenhum problema encontrado!')
        return
    category_counts = Counter((f['category'] for f in display_findings))
    if category_counts:
        click.echo(Fore.CYAN + '📊 Distribuição e Filtros:')
        click.echo(Fore.WHITE + f"{'CATEGORIA':<20} | {'QTD':<5} | {'AÇÃO SUGERIDA'}")
        click.echo(Fore.WHITE + '-' * 60)
        CRITICAL_CATS = {'SECURITY', 'CRITICAL', 'SYNTAX', 'RISK-MUTABLE'}
        for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            if category in CRITICAL_CATS: cat_color, action = (Fore.RED, f'{Fore.RED}CORRIGIR IMEDIATAMENTE')
            else: cat_color, action = (Fore.YELLOW, f'{Style.DIM}--exclude {category}{Style.RESET_ALL}')
            click.echo(f'{cat_color}{category:<20}{Style.RESET_ALL} | {Fore.WHITE}{count:<5}{Style.RESET_ALL} | {action}')
    click.echo(Fore.WHITE + '-' * 60)
    total = len(display_findings)
    click.echo(f'[FIM] {total} Problema(s) listado(s).')
def _present_diff_output(output, error_line_number=None):
    lines_to_print = []
    in_relevant_hunk = error_line_number is None
    for line in output.splitlines():
        if line.startswith('@@'):
            match = re.search('@@ -(\\d+)(,(\\d+))? \\+(\\d+)(,(\\d+))? @@(.*)', line)
            if not match: continue
            start_line = int(match.group(1))
            lines_to_print.append(Fore.CYAN + f'Mudanças perto da linha {start_line}')
            in_relevant_hunk = True
        elif in_relevant_hunk:
            if line.startswith('+'): lines_to_print.append(Fore.GREEN + f'     + | {line[1:]}')
            elif line.startswith('-'): lines_to_print.append(Fore.RED + f'     - | {line[1:]}')
            elif line.startswith(' '): lines_to_print.append(Fore.WHITE + f'       | {line[1:]}')
    if lines_to_print: click.echo('\n'.join(lines_to_print))
def _format_timestamp(iso_str):
    try:
        dt_utc = datetime.fromisoformat(iso_str.replace('Z', '+00:00'))
        dt_local = dt_utc.astimezone()
        return dt_local.strftime('%Y-%m-%d %H:%M:%S')
    except Exception as e:
        import logging as _dox_log
        _dox_log.error(f"[INFRA] _format_timestamp: {e}")
        return iso_str
def _print_summary(results, ignored_count):
    findings = results.get('findings', [])
    if not findings: return
    category_counts = Counter((f['category'] for f in findings))
    click.echo(Fore.CYAN + '📊 Distribuição e Filtros:')
    for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True): click.echo(f"   {Fore.WHITE}{category:<20} | {Fore.YELLOW}{count:<5}")
    click.echo(Fore.WHITE + '-' * 60)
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
if not hasattr(builtins, '_doxoade_original_print'): builtins._doxoade_original_print = builtins.print
_original_print = builtins._doxoade_original_print
def _force_reset():
    try:
        if os.name == 'nt': os.system('')
        sys.stdout.write('\033[0m')
        sys.stdout.flush()
        sys.stderr.write('\033[0m')
        sys.stderr.flush()
    except KeyboardInterrupt: pass
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1": return True
    if os.name != 'nt': return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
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
    except Exception: pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not _ansi_enabled(): return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1": return True
    if os.name != 'nt': return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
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
    except Exception: pass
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
        if not text or not isinstance(text, str): return ""
        try:
            return rendered_text
        except Exception:
            return text
    @staticmethod
    def load_animation(file_path, separator="===FRAME==="):
        try:
            with open(file_path, 'r', encoding='utf-8') as f: content = f.read()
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
                while len(lines) < self.canvas_height: lines.append("")
                frame_buffer = ""
                for i, line in enumerate(lines):
                    clean_line = line.rstrip()
                    safe_line = clean_line[:term_width - 15]
                    prefix = f"\x1b[90m{i+1:02} |\x1b[0m " if self.debug else ""
                    frame_buffer += f"\r{prefix}{self.base_color}{safe_line}\x1b[0m\x1b[K"
                    if i < self.canvas_height - 1: frame_buffer += "\n"
                self.atomic_frames.append(frame_buffer)
    def _animate(self):
        if hasattr(sys, '_doxoade_current_tracer'): sys.settrace(sys._doxoade_current_tracer)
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
                    if not is_first_draw and not self._force_redraw: sys.stdout.write(up_cmd)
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
            else: idx = (idx + 1) % count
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
                        if i < self.canvas_height - 1: sys.stdout.write("\n")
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
            if self._thread and self._thread.is_alive(): self._thread.join(timeout=1.0)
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
    def __exit__(self, *args): self.stop()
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
        try: builtins._doxoade_original_print(*args, **kwargs)
        except: pass  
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
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)): kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception as e:
            pass
    if autoreset:
        atexit.register(_force_reset)
```

### ⚡ [Dionísio] `doxoade/tools/filesystem.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** _find_project_root, _get_project_config, get_file_metadata, _get_venv_python_executable, _is_path_ignored, collect_files_to_analyze, is_ignored, collect_project_files

```python
import os
from pathlib import Path
try: import tomllib as toml
except ModuleNotFoundError: import toml
SYSTEM_IGNORES = {
    '__init__.py', '.gitignore', 'pyproject.toml', 'README.md', 'LICENSE',
    'venv', '.git', '__pycache__', 'build', 'dist', '.doxoade', '.doxoade_cache', 
    'node_modules', '.vscode', '.idea', 'pytest_temp_dir', '.dox_agent_workspace',
    'thirdparty', 'w64devkit', 'tests', 'regression_tests',
}
def _find_project_root(start_path='.'):
    current_path = Path(start_path).resolve()
    if current_path.is_file(): current_path = current_path.parent
    search_path = current_path
    while search_path != search_path.parent:
        if (search_path / 'pyproject.toml').is_file(): return str(search_path)
        if (search_path / '.git').is_dir(): return str(search_path)
        search_path = search_path.parent
    return str(current_path)
def _get_project_config(logger=None, start_path='.', override_search_path=None):
    start_path = os.path.abspath(start_path)
    root_path = _find_project_root(start_path)
    config = {'ignore': [], 'source_dir': '.', 'root_path': root_path}
    config_path = os.path.join(root_path, 'pyproject.toml')
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                data = toml.load(f)
                config.update(data.get('tool', {}).get('doxoade', {}))
        except Exception as e:
            if logger: logger.add_finding('WARNING', f'Erro no TOML: {e}')
    if override_search_path: config['search_path'] = os.path.abspath(override_search_path)
    else:
        source_dir = config.get('source_dir', '.')
        config['search_path'] = os.path.abspath(os.path.join(root_path, source_dir))
    return config
def get_file_metadata(file_path: str):
    try:
        st = os.stat(file_path)
        return (float(st.st_mtime), int(st.st_size))
    except (OSError, FileNotFoundError): return (0.0, 0)
def _get_venv_python_executable(start_path='.'):
    abs_start = os.path.abspath(start_path)
    venv_dir = os.path.join(abs_start, 'venv')
    if not os.path.exists(venv_dir):
        project_root = _find_project_root(abs_start)
        venv_dir = os.path.join(project_root, 'venv')
    exe_name = 'python.exe' if os.name == 'nt' else 'python'
    scripts_dir = 'Scripts' if os.name == 'nt' else 'bin'
    python_executable = os.path.join(venv_dir, scripts_dir, exe_name)
    if os.path.exists(python_executable): return os.path.abspath(python_executable)
    return None
def _is_path_ignored(file_path, project_path):
    config = _get_project_config(None, start_path=project_path)
    ignore_list = {p.strip('/\\').lower() for p in config.get('ignore', [])}
    ignore_list.update({'venv', '.git', '__pycache__', '.doxoade_cache', '.dox_agent_workspace'})
    try: rel_path = os.path.relpath(file_path, project_path)
    except ValueError: return True
    parts = rel_path.replace('\\', '/').split('/')
    for part in parts:
        if part.lower() in ignore_list or (part.startswith('.') and part != '.'): return True
    return False
def collect_files_to_analyze(config, cmd_line_ignore=None):
    if cmd_line_ignore is None: cmd_line_ignore = []
    search_path = config.get('search_path', '.')
    config_ignore = [p.strip('/\\').lower() for p in config.get('ignore', [])]
    cmd_line_ignore_list = [p.strip('/\\').lower() for p in list(cmd_line_ignore)]
    folders_to_ignore = set(config_ignore + cmd_line_ignore_list)
    folders_to_ignore.update([
        'venv', 'build', 'dist', '.git', '__pycache__', '.doxoade_cache', 'pytest_temp_dir',
        '.dox_agent_workspace', '.dox_agent_workspace', 'tests', 'regression_tests'
    ])
    files_to_check = []
    abs_search_path = os.path.abspath(search_path)
    VALID_EXTS = ('.py', '.c', '.cpp', '.h', '.hpp')
    for root, dirs, files in os.walk(abs_search_path, topdown=True):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d.lower() not in folders_to_ignore]
        rel_root = os.path.relpath(root, abs_search_path)
        if any((part.lower() in folders_to_ignore for part in rel_root.split(os.sep))): continue
        for file in files:
            if file.endswith(VALID_EXTS): files_to_check.append(os.path.join(root, file))
    return files_to_check
def is_ignored(path: str, project_root: str, extra_patterns: set=None) -> bool:
    try: rel_path = os.path.relpath(path, project_root).replace('\\', '/')
    except ValueError: return True
    parts = rel_path.lower().split('/')
    combined_ignores = SYSTEM_IGNORES.union(extra_patterns or set())
    return any((part in combined_ignores for part in parts))
def collect_project_files(search_path: str, project_root: str, extra_ignores: set=None):
    combined_ignores = SYSTEM_IGNORES.union(extra_ignores or set())
    VALID_EXTS = ('.py', '.c', '.cpp', '.h', '.hpp')
    for root, dirs, files in os.walk(search_path, topdown=True):
        dirs[:] = [d for d in dirs if d.lower() not in combined_ignores and (not d.startswith('.'))]
        for file in files:
            if file.endswith(VALID_EXTS): yield os.path.join(root, file)
```

### ⚡ [Anúbis] `doxoade/tools/git.py`
- **Complexity:** 72 | **Status:** stable
- **Functions:** _normalize_for_hash, _get_file_content_hash, _detect_move_pair, analyze_git_changes, _run_git_command, _get_git_commit_hash, _get_detailed_diff_stats, _get_last_commit_info, _get_file_history_metadata, _get_historical_content, _get_line_history, _trace_symbol_death, _get_symbol_attrition, _get_symbol_attrition_point, _find_symbol_crime_scene
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import subprocess
import os
import re
import hashlib
import difflib
from doxoade.tools.doxcolors import Fore
import hashlib
from typing import Dict, Any, Optional, List
def _normalize_for_hash(content: str) -> str:
    lines = [l.rstrip() for l in content.replace('\r\n', '\n').split('\n')]
    while lines and lines[-1] == '': lines.pop()
    return '\n'.join(lines)
def _get_file_content_hash(file_path: str) -> Optional[str]:
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f: return hashlib.sha256(_normalize_for_hash(f.read()).encode('utf-8')).hexdigest()
    except OSError: return None
def _detect_move_pair(deleted_path: str, untracked_files: list, git_root: str, threshold=0.80) -> Optional[str]:
    deleted_name = os.path.basename(deleted_path)
    deleted_content = _run_git_command(['show', f'HEAD:{deleted_path}'], capture_output=True, silent_fail=True, cwd=git_root)
    if not deleted_content: return None
    deleted_norm = _normalize_for_hash(deleted_content)
    best_ratio, best_match = 0.0, None
    for candidate in untracked_files:                      
        if os.path.basename(candidate) != deleted_name: continue
        try:
            with open(os.path.join(git_root, candidate), 'r', encoding='utf-8', errors='ignore') as f: new_norm = _normalize_for_hash(f.read())
        except OSError: continue
        ratio = difflib.SequenceMatcher(None, deleted_norm, new_norm).ratio()
        if ratio > best_ratio: best_ratio, best_match = ratio, candidate
    return best_match if (best_match and best_ratio >= threshold) else None
def analyze_git_changes(git_root: str = '.') -> Dict[str, Any]:
    git_root = os.path.abspath(git_root)
    status_raw = _run_git_command(['status', '--porcelain', '-uall'], capture_output=True, silent_fail=True, cwd=git_root)
    if not status_raw: return {'total': 0, 'categories': {}, 'summary': {}}
    lines = [l for l in status_raw.split('\n') if l.strip()]
    modified, deleted, untracked = [], [], []
    for line in lines:
        code = line[:2].strip()
        path = line[3:].strip().strip('"')
        if ' -> ' in path and code.startswith('R'):
            parts = path.split(' -> ')
            deleted.append(parts[0]); untracked.append(parts[1])
            continue
        if code in ('M', 'MM', 'AM'): modified.append(path)
        elif code in ('D', 'AD'): deleted.append(path)
        elif code in ('??', 'A'): untracked.append(path)
    eol_noise, real_modified = [], []
    for path in modified:
        full_path = os.path.join(git_root, path)
        if not os.path.exists(full_path): real_modified.append(path); continue
        current_hash = _get_file_content_hash(full_path)
        head_content = _run_git_command(['show', f'HEAD:{path}'], capture_output=True, silent_fail=True, cwd=git_root)
        if head_content is not None:
            head_hash = hashlib.sha256(_normalize_for_hash(head_content).encode('utf-8')).hexdigest()
            if current_hash == head_hash: eol_noise.append(path)
            else: real_modified.append(path)
        else: real_modified.append(path)
    structural_moves, real_deletes = [], []
    for deleted_path in deleted:
        new_location = _detect_move_pair(deleted_path, untracked, git_root)
        if new_location:
            structural_moves.append({'from': deleted_path, 'to': new_location})
            if new_location in untracked: untracked.remove(new_location)
        else: real_deletes.append(deleted_path)
    return {
        'total': len(lines),
        'categories': {
            'EOL_NOISE': eol_noise, 'STRUCTURAL_MOVE': structural_moves,
            'REAL_CHANGE': real_modified, 'REAL_DELETE': real_deletes, 'UNTRACKED': untracked,
        },
        'summary': {
            'eol_noise': len(eol_noise), 'structural_moves': len(structural_moves),
            'real_changes': len(real_modified), 'real_deletes': len(real_deletes), 'untracked': len(untracked),
        },
    }
def _run_git_command(args, capture_output=False, silent_fail=False, cwd=None):
    try:
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        command = ['git'] + args
        result = subprocess.run(
            command,
            capture_output=capture_output,
            stdin=subprocess.DEVNULL,  
            text=True,
            check=True,
            encoding='utf-8',
            errors='replace',
            env=env,
            cwd=cwd
        )
        return result.stdout.strip() if capture_output else True
    except (FileNotFoundError, subprocess.CalledProcessError):
        if not silent_fail:
            if not capture_output: print(Fore.RED + '[ERRO GIT] O comando falhou.')
        return None
def _get_git_commit_hash(path):
    original_dir = os.getcwd()
    try:
        if os.path.exists(path): os.chdir(path)
        hash_output = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, silent_fail=True)
        return hash_output if hash_output else 'N/A'
    except Exception: return 'N/A'
    finally: os.chdir(original_dir)
def _get_detailed_diff_stats(show_code: bool=False, target_path: str=None, cwd: str=None):
    from .git import _run_git_command
    num_args = ['diff', '--numstat']
    if target_path: num_args.extend(['--', target_path])
    numstat_raw = _run_git_command(num_args, capture_output=True, silent_fail=True, cwd=cwd)
    line_counts = {}
    if numstat_raw:
        for line in numstat_raw.splitlines():
            parts = line.split()
            if len(parts) >= 3:
                added = int(parts[0]) if parts[0].isdigit() else 0
                removed = int(parts[1]) if parts[1].isdigit() else 0
                line_counts[parts[2]] = {'added': added, 'removed': removed}
    diff_args = ['diff', '-U1' if show_code else '-U0', '--no-color']
    if target_path: diff_args.extend(['--', target_path])
    diff_raw = _run_git_command(diff_args, capture_output=True, silent_fail=True, cwd=cwd)
    changes = []
    current_file = None
    ln_plus, ln_minus = (0, 0)
    hunk_pattern = re.compile('^@@ -(\\d+)(?:,\\d+)? \\+(\\d+)(?:,\\d+)? @@')
    func_pattern = re.compile('^[+-]\\s*(?:async\\s+)?def\\s+([a-zA-Z_][a-zA-Z0-9_]*)')
    comment_pattern = re.compile('^([+-])\\s*
    if diff_raw:
        for line in diff_raw.splitlines():
            if line.startswith('+++ b/'):
                path = line[6:]
                current_file = {'path': path, 'added': line_counts.get(path, {}).get('added', 0), 'removed': line_counts.get(path, {}).get('removed', 0), 'functions': {}, 'comments': [], 'hunks': []}
                changes.append(current_file)
                continue
            if line.startswith(('diff --git', 'index ', '--- a/', 'old mode', 'new mode')): continue
            if not current_file: continue
            hunk_match = hunk_pattern.match(line)
            if hunk_match:
                ln_minus = int(hunk_match.group(1))
                ln_plus = int(hunk_match.group(2))
                continue
            if line.startswith('+'):
                f_match = func_pattern.match(line)
                if f_match:
                    name = f_match.group(1)
                    current_file['functions'][name] = {'type': '+', 'line': ln_plus}
                c_match = comment_pattern.match(line)
                if c_match: current_file['comments'].append({'text': c_match.group(2).strip(), 'line': ln_plus, 'type': '+'})
                if show_code: current_file['hunks'].append({'line': ln_plus, 'content': line, 'type': 'add'})
                ln_plus += 1
            elif line.startswith('-'):
                f_match = func_pattern.match(line)
                if f_match:
                    name = f_match.group(1)
                    if name in current_file['functions']: current_file['functions'][name]['type'] = '*'
                    else: current_file['functions'][name] = {'type': '-', 'line': ln_minus}
                c_match = comment_pattern.match(line)
                if c_match: current_file['comments'].append({'text': c_match.group(2).strip(), 'line': ln_minus, 'type': '-'})
                if show_code: current_file['hunks'].append({'line': ln_minus, 'content': line, 'type': 'rem'})
                ln_minus += 1
            elif show_code and (not line.startswith('\\')):
                current_file['hunks'].append({'line': ln_plus, 'content': line, 'type': 'ctx'})
                ln_plus += 1
                ln_minus += 1
    for c in changes: c['functions'] = [{'name': k, **v} for k, v in c['functions'].items()]
    return changes
def _get_last_commit_info(cwd: str=None):
    fmt = '%h|%an|%as|%s'
    raw = _run_git_command(['log', '-1', f'--format={fmt}'], capture_output=True, silent_fail=True, cwd=cwd)
    if not raw: return None
    parts = raw.strip().split('|')
    if len(parts) < 4: return None
    return {'hash': parts[0], 'author': parts[1], 'date': parts[2], 'subject': parts[3]}
def _get_file_history_metadata(path: str, limit: int=10):
    fmt = '%h|%as|%an|%s'
    cmd = ['log', f'-{limit}', f'--format={fmt}', '--', path]
    raw = _run_git_command(cmd, capture_output=True, silent_fail=True)
    history = []
    if raw:
        for line in raw.splitlines():
            parts = line.split('|')
            if len(parts) >= 4: history.append({'hash': parts[0], 'date': parts[1], 'author': parts[2], 'subject': parts[3]})
    return history
def _get_historical_content(path: str, commit_hash: str) -> str: return _run_git_command(['show', f'{commit_hash}:{path}'], capture_output=True, silent_fail=True) or ''
def _get_line_history(file_path: str, line_num: int) -> dict:
    import subprocess
    import datetime
    if not file_path or line_num <= 0: return None
    try:
        cmd = ['git', 'blame', '-L', f'{line_num},{line_num}', '--porcelain', file_path]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if res.returncode != 0: return None
        lines = res.stdout.splitlines()
        if not lines: return None
        info = {
            'hash': lines[0].split()[0],
            'author': 'N/A',
            'date_str': 'N/A',
            'summary': 'N/A'
        }
        for ln in lines:
            if ln.startswith('author '): info['author'] = ln[7:].strip()
            if ln.startswith('author-time '): 
                ts = int(ln[12:].strip())
                info['date_str'] = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M')
            if ln.startswith('summary '): info['summary'] = ln[8:].strip()
        return info
    except Exception: return None
def _trace_symbol_death(file_path: str, symbol: str) -> dict:
    import subprocess
    try:
        cmd = ['git', 'log', '-S', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '--', file_path]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        if not res.stdout.strip(): return None
        last_change = res.stdout.splitlines()[0]
        h, date, msg = last_change.split('|')
        return {'hash': h, 'date': date, 'msg': msg}
    except Exception: return None
def _get_symbol_attrition(file_path: str, symbol: str) -> list:
    import subprocess
    if not symbol or len(symbol) < 2: return []
    try:
        cmd = ['git', 'log', '-S', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '--', file_path]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        history = []
        if res.stdout.strip():
            for line in res.stdout.splitlines():
                h, date, msg = line.split('|', 2)
                history.append({'hash': h, 'date': date, 'msg': msg})
        return history 
    except Exception: return []
def _get_symbol_attrition_point(file_path: str, symbol: str) -> dict:
    import subprocess
    if not symbol or len(symbol) < 2: return None
    try:
        cmd_log = ['git', 'log', '-G', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '-n', '1', '--', file_path]
        res_log = subprocess.run(cmd_log, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if not res_log.stdout.strip(): return None
        h, date, msg = res_log.stdout.split('|', 2)
        cmd_show = ['git', 'show', '-U0', h, '--', file_path]
        res_show = subprocess.run(cmd_show, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        evidence = []
        if res_show.returncode == 0:
            for line in res_show.stdout.splitlines():
                if line.startswith('-') and not line.startswith('---') and symbol in line:
                    if '[DOX-UNUSED]' in line: continue
                    clean_line = line[1:].strip()
                    if clean_line: evidence.append(clean_line)
        return {
            'hash': h, 'date': date, 'msg': msg,
            'evidence': evidence[:3] 
        }
    except Exception: return None
def _find_symbol_crime_scene(file_path: str, symbol: str) -> dict:
    import subprocess
    if not symbol or len(symbol) < 2: return None
    try:
        cmd_log = ['git', 'log', '-G', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '-n', '1', '--', file_path]
        res_log = subprocess.run(cmd_log, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if not res_log.stdout.strip(): return None
        h, date, msg = res_log.stdout.split('|', 2)
        cmd_show = ['git', 'show', '-U0', h, '--', file_path]
        res_show = subprocess.run(cmd_show, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        evidence = []
        if res_show.returncode == 0:
            for line in res_show.stdout.splitlines():
                if line.startswith('-') and not line.startswith('---') and symbol in line:
                    clean_line = line[1:].strip()
                    if clean_line: evidence.append(clean_line)
        return {
            'hash': h, 'date': date, 'msg': msg,
            'evidence': evidence[:3] 
        }
    except Exception: return None
```

### ⚡ [Zeus] `doxoade/tools/telemetry_tools/logger.py`
- **Complexity:** 20 | **Status:** stable
- **Functions:** _patched_json_dumps, chief_heartbeat, default, __init__, add_finding, __enter__, __exit__

```python
# -*- coding: utf-8 -*-
import os
import ast
import sys
import json
import time
import click
import hashlib
import inspect
from threading import RLock
from datetime import datetime
from doxoade.tools.alexandria.engine import alexandria_write
_CHIEF_CONN = None
_HEARTBEAT_LOCK = RLock()
_HEARTBEAT_CACHE = {}
_LOG_BUFFER = []
_LAST_FLUSH_TIME = time.monotonic()
BUFFER_SIZE_LIMIT = 100   
BUFFER_TIME_LIMIT = 5.0  
THROTTLE_INTERVAL = 2.0
class ASTEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ast.AST): return ast.dump(obj)
        if isinstance(obj, type): return obj.__name__
        if hasattr(obj, '__dict__'): return str(obj)
        return super().default(obj)
_original_json_dumps = json.dumps
def _patched_json_dumps(obj, *args, **kwargs):
    if 'cls' not in kwargs: kwargs['cls'] = ASTEncoder
    return _original_json_dumps(obj, *args, **kwargs)
json.dumps = _patched_json_dumps
def chief_heartbeat(subsystem: str, action: str, details: dict):
    try:
        now_time = time.monotonic()
        subsystem_upper = subsystem.upper()
        action_upper = action.upper()
        cache_key = f"{subsystem_upper}:{action_upper}"
        if (subsystem_upper in ["VULCAN", "SHADOW"]) and ("IN" in action_upper or "ENTER" in action_upper):
            frame = inspect.currentframe()
            try:
                caller = frame.f_back.f_back.f_back
                if caller:
                    details['caller_context'] = {
                        'func': caller.f_code.co_name,
                        'file': os.path.basename(caller.f_code.co_filename),
                        'line': caller.f_lineno
                    }
            except Exception: pass
            finally: del frame 
        details_str = str(details.get('caller_context', '')) + str(details.get('category', ''))
        current_hash = hashlib.md5(details_str.encode('utf-8', 'ignore')).hexdigest()
        with _HEARTBEAT_LOCK:
            if cache_key in _HEARTBEAT_CACHE:
                last_logged, last_details_hash = _HEARTBEAT_CACHE[cache_key]
                if (now_time - last_logged) < THROTTLE_INTERVAL:
                    if current_hash == last_details_hash: return
            _HEARTBEAT_CACHE[cache_key] = (now_time, current_hash)
        from doxoade.tools.alexandria.engine import alexandria_write
        alexandria_write(
            'INSERT INTO operational_logs (timestamp, subsystem, action, data, pid) VALUES (?, ?, ?, ?, ?)',
            (datetime.now().isoformat(), subsystem_upper, action_upper,
             json.dumps(details, ensure_ascii=False, cls=ASTEncoder),  
             os.getpid())
        )
        if os.getpid() % 100 == 0:
            alexandria_write(
                'DELETE FROM operational_logs WHERE id NOT IN (SELECT id FROM operational_logs ORDER BY id DESC LIMIT 2000)'
            )
    except Exception as e:
        if os.environ.get('VULCAN_VERBOSE') == '1':
            print(f"\x1b[33m [LOG-FAIL] {subsystem}:{action} -> {e}\x1b[0m")
class ExecutionLogger:
    def __init__(self, command_name, path, arguments):
        self.command_name = command_name
        self.path = path
        self.arguments = arguments
        self.start_time = time.monotonic()
        self.results = {'summary': {'critical': 0, 'errors': 0, 'warnings': 0, 'info': 0}, 'findings': []}
        self.is_json_output = '--format=json' in sys.argv or (isinstance(arguments, dict) and arguments.get('output_format') == 'json')
        self.start_dt = datetime.now().strftime('%H:%M:%S')
        if not self.is_json_output:
            from doxoade.tools.doxcolors import Fore, Style
            click.echo(f"{Fore.CYAN}{Style.DIM}[{self.start_dt}] Executando {command_name}...{Style.RESET_ALL}")
    def add_finding(self, severity, message, category='UNCATEGORIZED', file=None, line=None, **kwargs):
        severity = severity.upper()
        category = category.upper()
        f_path = os.path.relpath(file, self.path) if file and os.path.isabs(file) else file
        finding_hash = None
        if f_path and line and message:
            unique_str = f"{f_path}:{line}:{message}"
            finding_hash = hashlib.sha256(unique_str.encode('utf-8', 'ignore')).hexdigest()
        finding = {
            'severity': severity, 'category': category, 'message': message,
            'hash': finding_hash, 'file': f_path, 'line': line
        }
        finding.update(kwargs)
        self.results['findings'].append(finding)
        sev_key = severity.lower() if severity.lower() in self.results['summary'] else 'info'
        self.results['summary'][sev_key] = self.results['summary'].get(sev_key, 0) + 1
    def __enter__(self): return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        import json
        import zlib
        import click
        import traceback
        from doxoade.rescue import activate_protocol
        execution_time_ms = (time.monotonic() - self.start_time) * 1000
        exit_code = 0
        if exc_type is not None:
            if issubclass(exc_type, SystemExit): exit_code = exc_val.code if isinstance(exc_val.code, int) else (1 if exc_val.code else 0)
            elif not issubclass(exc_type, KeyboardInterrupt): exit_code = 1 
        if os.environ.get('DOXOADE_RESCUE') == '0': return 
        if exc_type is not None and (not issubclass(exc_type, (SystemExit, KeyboardInterrupt))):
            if not issubclass(exc_type, (click.exceptions.Exit, click.exceptions.Abort)):
                error_data = ''.join(traceback.format_exception(exc_type, exc_val, exc_tb))
                from doxoade.rescue import activate_protocol
                activate_protocol(error_data, exit_code=exit_code)
        compressed_payload = None
        try:
            payload_data = {
                "input": {"args": self.arguments},
                "output": {
                    "summary": self.results['summary'],
                    "findings": self.results['findings'][:100] 
                }
            }
            raw_payload = json.dumps(payload_data, ensure_ascii=False).encode('utf-8')
            compressed_payload = zlib.compress(raw_payload)
        except Exception: pass
        try:
            from doxoade.tools.db_utils import _log_execution, stop_persistence_worker
            _log_execution(
                self.command_name, self.path, self.results,
                self.arguments, execution_time_ms,
                exit_code=exit_code, payload=compressed_payload
            )
            stop_persistence_worker()
        except Exception: pass
        if not self.is_json_output:
            from doxoade.tools.doxcolors import Fore, Style
            duration = (time.monotonic() - self.start_time)
            color = Fore.GREEN if exit_code == 0 else Fore.RED
            label = "✔ Sucesso" if exit_code == 0 else "✘ Falha"
            click.echo(f'{color}{Style.DIM}[{self.command_name}] {label} em {duration:.3f}s{Style.RESET_ALL}')
```
