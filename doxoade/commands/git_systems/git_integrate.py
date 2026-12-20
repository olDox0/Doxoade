# doxoade/commands/git_systems/git_integrate.py
import click
import subprocess
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger

@click.command('integrate')
@click.option('--source', '-s', default=None, help='Branch de origem (padrão: branch atual).')
@click.option('--target', '-t', default='main', help='Branch de destino (padrão: main).')
@click.option('--push/--no-push', '-p/-np', default=True, help='Faz push da branch de destino após o merge.')
@click.option('--check/--no-check', '-c/-nc', default=True, help='Executa "doxoade check" na branch de destino antes do merge.')
@click.pass_context
def integrate_cmd(ctx, source, target, push, check):
    """🛡️ Integra uma branch na target (ex: feature -> main) com segurança máxima."""
    with ExecutionLogger('git_integrate', '.', ctx.params) as logger:
        current = (_run_git_command(['branch', '--show-current'], capture_output=True) or '').strip()
        source_branch = source or current
        target_branch = target
        
        if not source_branch or not target_branch:
            click.echo(Fore.RED + "[ERRO] Não foi possível determinar as branches de origem e destino.")
            return
            
        if source_branch == target_branch:
            click.echo(Fore.YELLOW + f"[AVISO] Origem e destino são iguais ('{source_branch}'). Nada a fazer.")
            return

        click.echo(Fore.CYAN + Style.BRIGHT + f"\n🛡️ [INTEGRATE] Preparando integração segura: {Fore.YELLOW}{source_branch}{Fore.CYAN} ➔ {Fore.GREEN}{target_branch}{Style.RESET_ALL}")

        # 1. Guardas de estado
        status = _run_git_command(['status', '--porcelain'], capture_output=True)
        if status and status.strip():
            click.echo(Fore.RED + "[ERRO] Working tree não está limpa. Faça save ou stash antes de integrar.")
            return

        # 2. Atualizar referências
        click.echo(Fore.CYAN + "  [1/5] Atualizando referências remotas (git fetch)...")
        _run_git_command(['fetch', '--all', '--prune'], capture_output=True)

        # 3. Checkout e atualização da target
        click.echo(Fore.CYAN + f"  [2/5] Alternando para '{target_branch}' e atualizando...")
        if not _run_git_command(['checkout', target_branch], capture_output=True):
            click.echo(Fore.RED + f"[ERRO] Falha ao fazer checkout em '{target_branch}'.")
            return
        
        behind = _run_git_command(['rev-list', '--count', f'HEAD..origin/{target_branch}'], capture_output=True, silent_fail=True) or '0'
        if behind.strip() != '0':
            click.echo(Fore.YELLOW + f"  [INFO] '{target_branch}' está atrás do origin. Fazendo pull...")
            if not _run_git_command(['pull', 'origin', target_branch, '--no-edit'], capture_output=True):
                click.echo(Fore.RED + "[ERRO] Falha ao atualizar a branch de destino. Resolva conflitos manualmente.")
                _run_git_command(['checkout', source_branch], silent_fail=True)
                return

        # 4. Check de segurança (Opcional mas recomendado)
        if check:
            click.echo(Fore.CYAN + "  [3/5] Executando auditoria de segurança (doxoade check --fast)...")
            res = subprocess.run(['doxoade', 'check', '--fast'], capture_output=True, text=True)
            if res.returncode != 0:
                click.echo(Fore.RED + "  [ALERTA] 'doxoade check' encontrou problemas. Abortando merge por segurança.")
                click.echo(Fore.YELLOW + "  > Use --no-check para forçar a integração, mas isso não é recomendado.")
                _run_git_command(['checkout', source_branch], silent_fail=True)
                return
            click.echo(Fore.GREEN + "  ✔ Auditoria aprovada.")
        else:
            click.echo(Fore.CYAN + "  [3/5] Auditoria de segurança ignorada (--no-check).")

        # 5. Merge seguro (--no-ff para preservar histórico)
        click.echo(Fore.CYAN + f"  [4/5] Realizando merge de '{source_branch}' em '{target_branch}'...")
        merge_msg = f"merge: integrar {source_branch} em {target_branch}"
        merge_args = ['merge', '--no-ff', '-m', merge_msg, source_branch]
        if not _run_git_command(merge_args, capture_output=True):
            click.echo(Fore.RED + f"[ERRO] Conflito de merge ao integrar '{source_branch}' em '{target_branch}'.")
            click.echo(Fore.YELLOW + "  > Use 'doxoade git merge' para resolver os conflitos.")
            # Não faz checkout de volta para o usuário resolver o conflito na target
            return

        # 6. Push
        if push:
            click.echo(Fore.CYAN + f"  [5/5] Enviando '{target_branch}' atualizada para o remoto...")
            if not _run_git_command(['push', 'origin', target_branch], capture_output=True):
                click.echo(Fore.RED + "[ERRO] Falha ao fazer push da branch de destino.")
            else:
                click.echo(Fore.GREEN + "  ✔ Push realizado com sucesso.")
        else:
            click.echo(Fore.YELLOW + "  [INFO] Push ignorado (--no-push).")

        # 7. Retorno à origem
        click.echo(Fore.CYAN + f"  [6/6] Retornando para a branch de origem '{source_branch}'...")
        _run_git_command(['checkout', source_branch], silent_fail=True)

        click.echo(Fore.GREEN + Style.BRIGHT + "\n✅ [INTEGRATE] Integração concluída com sucesso e segurança!" + Style.RESET_ALL)
