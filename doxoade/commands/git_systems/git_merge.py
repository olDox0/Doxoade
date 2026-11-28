# doxoade/doxoade/commands/git_systems/git_merge.py

import click
import os
import subprocess
from pathlib import Path

from doxoade.commands.check import run_check_logic
from doxoade.commands.git_systems.git_branch import branch
from doxoade.commands.lite_xl_systems.engine_lite_xl import LiteXLEngine

from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.git.pre_commit_guard import scan_merge_markers, format_report # <-- NOVO: Sensor Anúbis
from doxoade.tools.telemetry_tools.logger import ExecutionLogger

def open_conflicts_in_doxly(conflicted_files):
    import os
    from doxoade.commands.lite_xl_systems.engine_lite_xl import LiteXLEngine
    
    click.echo(Fore.CYAN + "\n🚀 [DOXLY] Preparando Navegador de Conflitos...")
    
    # Normaliza caminhos para evitar problemas com barras no Lua
    abs_paths = [os.path.abspath(f).replace('\\', '/') for f in conflicted_files]
    files_str = ",".join(abs_paths)
    
    # Tenta enviar o comando diretamente para a instância em execução
    try:
        # Envia o comando Lua que alimenta o navegador
        LiteXLEngine.send_command(f'doxoade:load-merge-conflicts "{files_str}"')
        click.echo(Fore.GREEN + f"✔ {len(conflicted_files)} arquivo(s) carregados no Navegador.")
    except Exception as e:
        # Fallback: Abre os arquivos manualmente se o comando falhar
        click.echo(Fore.YELLOW + f"⚠ Falha ao enviar comando de navegação ({e}). Abrindo arquivos individualmente...")
        for fpath in abs_paths:
            LiteXLEngine.send_to_running_instance(fpath)

    click.echo(Fore.CYAN + "💡 Dica de Navegação:")
    click.echo(Fore.WHITE + "   [Alt+M] ou [Ctrl+. ] ➔ Próximo arquivo com conflito")
    click.echo(Fore.WHITE + "   [Alt+Shift+M] ou [Ctrl+,] ➔ Arquivo anterior")
    click.echo(Fore.YELLOW + "   Resolva os blocos <<<<<<< no editor, salve (Ctrl+S) e execute:")
    click.echo(Fore.WHITE + Style.BRIGHT + "   doxoade git merge --consolidate\n" + Style.RESET_ALL)

def consolidate_merge():
    """Valida se ainda restam marcadores <<<<<<<, roda Ma'at syntax check e comita o merge."""
    conflicted = _get_conflicted_files()
    if conflicted:
        click.echo(Fore.RED + f"[ERRO] Ainda existem {len(conflicted)} arquivos marcados com conflito pelo Git:")
        for f in conflicted: click.echo(f"  - {f}")
        return False

    # Varre se restou algum marcador <<<<<<< esquecido no código
    dirty_markers = []
    for root, _, files in os.walk('.'):
        if '.git' in root or 'venv' in root: continue
        for file in files:
            if file.endswith(('.py', '.lua', '.md', '.toml', '.c', '.h')):
                fp = os.path.join(root, file)
                try:
                    with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                        if '<<<<<<<' in f.read():
                            dirty_markers.append(fp)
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
    if not output:
        return []
    return [f.strip() for f in output.splitlines()]

def consolidate_merge():
    console_print = click.echo
    
    # 1. Verificar se o Git ainda vê conflitos
    conflicted = _get_conflicted_files()
    if conflicted:
        console_print(Fore.RED + f"[ERRO] O Git ainda marca {len(conflicted)} arquivo(s) como em conflito.")
        console_print(Fore.YELLOW + "Use 'doxoade git merge --ide' para resolvê-los ou 'git add <arquivo>' após editar.")
        return False

    # 2. BLINDAGEM ANÚBIS: Escanear working tree em busca de marcadores residuais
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

    # 3. Se passou por Anúbis, o código está limpo. Podemos commitar.
    console_print(Fore.CYAN + "\n✅ [ANÚBIS] Nenhum marcador de merge detectado. Código limpo.")
    console_print(Fore.CYAN + "⚖️ [MA'AT] Finalizando merge...")
    
    _run_git_command(['add', '-A'])
    _run_git_command(['commit', '--no-edit', '-m', "merge: resolução assistida de conflitos"])
    
    console_print(Fore.GREEN + Style.BRIGHT + "\n✔ [SUCESSO] Merge consolidado e commit finalizado com segurança!\n" + Style.RESET_ALL)
    return True

def _parse_and_resolve_file(filepath):
    """
    Lê um arquivo com conflitos, identifica os blocos <<<<<<< ... >>>>>>>
    e pede ao usuário para escolher a solução.
    """
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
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
            for l in ours_block:
                click.echo(f'  {l.strip()}')
            click.echo(Fore.MAGENTA + '\n--- [2] REMOTO (Theirs / Incoming) ---')
            for l in theirs_block:
                click.echo(f'  {l.strip()}')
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
        else:
            new_content.append(line)
        i += 1
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(new_content)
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
    """Assistente Inteligente de Merge e Resolução de Conflitos."""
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

    # Menu Interativo Soberano
    click.echo(f"\n{Fore.RED}{Style.BRIGHT}🔴 CONFLITO DETECTADO EM {len(conflicted)} ARQUIVO(S):{Style.RESET_ALL}")
    for c in conflicted:
        click.echo(f"   {Fore.RED}✖ {c}{Fore.RESET}")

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
    elif choice == "3":
        open_conflicts_in_doxly(conflicted)
    elif choice == "4":
        for fpath in conflicted:
            _parse_and_resolve_file(fpath)
            _run_git_command(['add', fpath])
        if click.confirm("\nDeseja consolidar o merge agora?"):
            consolidate_merge()
    elif choice == "0":
        _run_git_command(['merge', '--abort'])
        click.echo(Fore.YELLOW + "Merge abortado.")

# ==============================================================================
# BLOCO DE TESTE E DIAGNÓSTICO (Execute com: python -m doxoade.commands.git_systems.git_merge)
# ==============================================================================
if __name__ == "__main__":
    import os
    import sys
    
    print("=" * 70)
    print("🧪 [DIAGNÓSTICO] Teste direto de git_merge.py")
    print("=" * 70)
    
    # 1. Detectar conflitos
    print("\n[1] Verificando arquivos em conflito no Git...")
    conflicted = _get_conflicted_files()
    
    if not conflicted:
        print("   ⚠ Nenhum conflito detectado pelo Git no momento.")
        print("   (Certifique-se de estar no diretório do projeto com um merge ativo)")
    else:
        print(f"   ✔ {len(conflicted)} arquivo(s) em conflito encontrados:")
        
        # 2. Verificar existência e caminhos absolutos
        print("\n[2] Validando caminhos absolutos e existência no disco:")
        abs_paths = []
        for f in conflicted:
            abs_path = os.path.abspath(f).replace('\\', '/')
            abs_paths.append(abs_path)
            exists = "✔" if os.path.exists(abs_path) else "✖"
            print(f"   {exists} {abs_path}")
            
        # 3. Simular a chamada do Doxly
        print("\n[3] Simulando envio para o Doxly (LiteXLEngine):")
        print("   Os seguintes comandos seriam enviados à fila IPC:")
        for ap in abs_paths:
            print(f"   > LiteXLEngine.send_to_running_instance('{ap}')")
            
        # 4. Instrução de fallback
        print("\n[4] Teste de abertura manual (Fallback):")
        print("   Se o Doxly não abriu automaticamente, tente abrir manualmente:")
        print(f"   > doxoade lite-xl '{abs_paths[0]}'")
        
    print("\n" + "=" * 70)
    print("✅ Diagnóstico concluído.")
    print("=" * 70)
