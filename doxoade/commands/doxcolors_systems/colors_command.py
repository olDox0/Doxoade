# -*- coding: utf-8 -*-
# doxoade\commands\doxcolors_systems\colors_command.py
import click
import os
import re
import sys
import shutil
import time

from datetime import datetime
from pathlib import Path

import doxoade.tools as dox_tools
from doxoade.tools.doxcolors import DoxColors, Fore, Style, NexusUI, colors
# Localização do motor no Doxoade
DOXCOLORS_SOURCE_PATH = Path(dox_tools.__file__).parent / 'doxcolors.py'

# Template de configuração
COLORS_CONF_TEMPLATE = """
# Padrão Nexus de Identidade Visual
[PRIMARY]   = #006CFF
[SUCCESS]   = #26bc5f
[ERROR]     = #FF6700
[WARNING]   = #E8AA00
[STABLE]    = #B0B0B0
[VOLATILE]  = #FF00FF
[DEBUG]     = 1;30
""".strip()

class ColorMigrator:
    def __init__(self, target_path, apply=False, module_prefix='utils'):
        self.target_path = Path(target_path).resolve()
        self.apply = apply
        self.modifications = 0
        self.module_prefix = module_prefix
        self.target_module = f"{module_prefix}.doxcolors"

    def run(self):
        label = "AUDITORIA (DRY-RUN)" if not self.apply else "MIGRAÇÃO REAL"
        click.secho(f"🎨 Doxcolors Embedded Migration: {label}", fg="cyan", bold=True)
        
        dest_dir = self._find_best_dest()
        
        if self.apply:
            self._inject_file(dest_dir)
        else:
            click.echo(f"📍 Destino planejado: {dest_dir.relative_to(self.target_path)}/doxcolors.py")

        self._scan_and_refactor()
        
        click.echo('\n' + '─' * 60)
        status = "seriam alterados" if not self.apply else "foram modificados"
        click.secho(f"✔ Resumo: {self.modifications} arquivo(s) {status}.", fg="green", bold=True)

    def _find_best_dest(self) -> Path:
        for name in [self.module_prefix, 'utils', 'tools']:
            candidate = self.target_path / name
            if candidate.exists() and candidate.is_dir():
                return candidate
        return self.target_path

    def _inject_file(self, dest_dir: Path):
        """Injeta o motor doxcolors.py com Header de Identidade Nexus."""
        target_file = dest_dir / 'doxcolors.py'
        
        if not DOXCOLORS_SOURCE_PATH.exists():
            click.secho(f"   [FALHA] Fonte não encontrada em {DOXCOLORS_SOURCE_PATH}", fg="red")
            return

        # 1. Lê o conteúdo original do motor
        source_content = DOXCOLORS_SOURCE_PATH.read_text(encoding='utf-8')

        # 2. Gera o Header dinâmico
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        header = (
            f"# -*- coding: utf-8 -*-\n"
            f"# {'─' * 60}\n"
            f"# NEXUS UI ENGINE (Embedded Version)\n"
            f"# Sincronizado por: Doxoade Control\n"
            f"# Data: {timestamp}\n"
            f"# Projeto Alvo: {self.target_path.name}\n"
            f"# Compliance: MPoT-1, PASC-6.4 (High-Performance UI)\n"
            f"# {'─' * 60}\n\n"
        )

        # 3. Limpeza: Remove headers de desenvolvimento originais se existirem
        # Evita duplicar a linha de coding: utf-8
        clean_content = re.sub(r'^# -\*- coding: utf-8 -\*-\n', '', source_content)
        
        # 4. Combina e salva
        final_code = header + clean_content
        
        try:
            target_file.write_text(final_code, encoding='utf-8')
            click.secho(f"   [OK] Motor Nexus injetado e atualizado em: {target_file.name}", fg="green")
        except Exception as e:
            click.secho(f"   [ERRO] Falha na escrita do motor: {e}", fg="red")

    def _scan_and_refactor(self):
        ignore_dirs = {'.git', 'venv', '__pycache__', 'build', 'dist', 'sysutils.egg-info'}
        for root, dirs, files in os.walk(self.target_path):
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            for file in files:
                if file.endswith('.py') and file != 'doxcolors.py':
                    self._refactor_file(Path(root) / file)

    def _refactor_file(self, file_path: Path):
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            if "colorama" not in content: return

            lines = content.splitlines(keepends=True)
            new_lines, made_change, diff_log = [], False, []

            for i, line in enumerate(lines):
                new_line = line
                # Caso A: from colorama import Fore, Style, init
                if "from colorama import" in line:
                    # Remove o 'init' da lista de nomes e limpa vírgulas extras
                    clean_names = line.replace("from colorama import", "").strip()
                    names = [n.strip() for n in clean_names.split(",") if n.strip() != "init"]
                    new_line = f"from {self.target_module} import {', '.join(names)}\n"
                
                # Caso B: import colorama
                elif "import colorama" in line:
                    new_line = f"import {self.target_module} as colorama\n"
                
                # Caso C: chamada de função init() isolada
                elif "init(" in line and "colorama" in line:
                    new_line = "" # Remove a linha completamente

                if new_line != line:
                    made_change = True
                    diff_log.append((i + 1, line.strip(), new_line.strip()))
                    if new_line == "": continue
                new_lines.append(new_line)

            if made_change:
                self.modifications += 1
                click.secho(f"\n📝 {file_path.relative_to(self.target_path)}", fg="white", bold=True)
                for ln, old, new in diff_log:
                    click.echo(f"   L{ln}: ", nl=False)
                    click.secho(f"- {old}", fg="red", nl=False)
                    if new:
                        click.echo("  ->  ", nl=False)
                        click.secho(new, fg="green")
                    else:
                        click.secho(" (REMOVIDO)", fg="yellow")

                if self.apply:
                    shutil.copy2(file_path, file_path.with_suffix('.py.bak'))
                    file_path.write_text("".join(new_lines), encoding='utf-8')
                    click.secho("   [SALVO]", fg="green")
        except Exception as e:
            click.echo(f"   [ERRO] {file_path.name}: {e}")

# --- GRUPO CLI ---

@click.group('doxcolors', invoke_without_command=True)
@click.option('--path', '-p', default='.', type=click.Path(exists=True))
@click.option('--apply', is_flag=True, help='Aplica as mudanças.')
@click.option('--prefix', default='utils', help='Pasta/Módulo onde o motor será injetado.')
@click.pass_context
def doxcolors_cmd(ctx, path, apply, prefix):
    """Refatoração Colorama -> Doxcolors Embedded."""
    if ctx.invoked_subcommand is None:
        migrator = ColorMigrator(target_path=path, apply=apply, module_prefix=prefix)
        migrator.run()

@doxcolors_cmd.command('config')
def config():
    """Cria arquivo colors.conf."""
    config_file = Path('colors.conf')
    if config_file.exists() and not click.confirm("Sobrescrever colors.conf?"): return
    config_file.write_text(COLORS_CONF_TEMPLATE, encoding='utf-8')
    click.secho("[OK] colors.conf criado.", fg="green")
    
@doxcolors_cmd.command('play')
@click.argument('file', type=click.Path(exists=True))
@click.option('--interval', '-i', default=0.1, help="Velocidade da animação.")
@click.option('--loops', '-l', default=1, help="Quantidade de repetições.")
def play_animation_command(file, interval, loops):
    """Reproduz um arquivo de animação Nexus (.nxa ou .txt)."""
    from doxoade.tools.doxcolors import colors
    
    frames = colors.UI.load_animation(file)
    if not frames:
        click.secho("[ERRO] Nenhum frame encontrado no arquivo.", fg="red")
        return
        
    click.secho(f"[*] Reproduzindo: {file}", fg="cyan")
    colors.UI.play_animation(frames, interval=interval, loops=loops)
    
@doxcolors_cmd.command('new-anim')
@click.argument('name')
def create_anim_template(name):
    """Cria um template de animação para o usuário editar."""
    filename = f"{name}.nxa"
    template = "Frame 1\n===FRAME===\nFrame 2\n===FRAME===\nFrame 3"
    Path(filename).write_text(template, encoding='utf-8')
    click.secho(f"[OK] Template criado: {filename}", fg="green")
    
@doxcolors_cmd.command('load')
@click.argument('file', type=click.Path(exists=True))
@click.option('--seconds', '-s', default=3)
@click.option('--interval', '-i', default=0.1)
@click.option('--debug', '-d', is_flag=True, help="Habilita moldura de debug.")
def load_test_command(file, seconds, interval, debug):
    """Testa uma animação assíncrona com proteção contra ghosting."""
    from doxoade.tools.doxcolors import colors
    
    click.secho(f"[*] Testando: {os.path.basename(file)}", fg="cyan")
    
    # CORREÇÃO: Usar o loader da UI que agora suporta debug
    try:
        with colors.UI.loader(file, interval=interval, debug=debug) as anim:
            time.sleep(seconds)
    except KeyboardInterrupt:
        pass
        
    click.secho("\n[OK] Teste finalizado.", fg="green")
    
@doxcolors_cmd.command('play')
@click.argument('file', type=click.Path(exists=True))
@click.option('--interval', '-i', default=0.1)
@click.option('--loops', '-l', default=1)
@click.option('--ping-pong', '-pp', is_flag=True, help="Efeito ida e volta.")
def play_animation_command(file, interval, loops, ping_pong):
    from doxoade.tools.doxcolors import colors
    frames = colors.UI.load_animation(file)
    # Usamos a classe diretamente para suportar loops no play estático
    # (Ou podemos usar o loader se preferir assíncrono)
    colors.UI.play_animation(frames, interval=interval, loops=loops)

@doxcolors_cmd.command('load')
@click.argument('file', type=click.Path(exists=True))
@click.option('--seconds', '-s', default=3)
@click.option('--interval', '-i', default=0.1)
@click.option('--debug', '-d', is_flag=True)
@click.option('--ping-pong', '-pp', is_flag=True, help="Efeito ida e volta.")
def load_test_command(file, seconds, interval, debug, ping_pong):
    from doxoade.tools.doxcolors import colors
    click.secho(f"[*] Modo {'Ping-Pong' if ping_pong else 'Linear'}: {os.path.basename(file)}", fg="cyan")
    
    with colors.UI.loader(file, interval=interval, debug=debug, ping_pong=ping_pong) as anim:
        time.sleep(seconds)
    
    click.secho("\n[OK] Teste finalizado.", fg="green")
    
@doxcolors_cmd.command('probe')
def probe_colors():
    """Testa e exibe a capacidade cromática do terminal atual."""
    support = DoxColors.detect_support()
    level_map = {0: "Nenhum", 4: "ANSI 16", 8: "ANSI 256", 24: "TrueColor (24-bit)"}
    
    # 🛡️ Usa print direto com UTF-8 para evitar que o click.echo filtre códigos 24-bit no Windows
    print(f"🔍 [PROBE] Nível de Suporte: {Fore.PRIMARY}{level_map.get(support, 'TrueColor')}{Style.RESET_ALL}")
    
    # Teste de Gradiente Linear
    test_text = "NEXUS PERFORMANCE UI"
    if support >= 8:
        print("🎨 Teste TrueColor: " + NexusUI.gradient_text(test_text))
    else:
        print("🎨 Teste Fallback: " + Fore.PRIMARY + test_text + Style.RESET_ALL)

    # Exibe a paleta ativa em blocos visuais
    print("\n📋 Paleta Ativa (colors.conf):")
    for color_name in ['PRIMARY', 'SUCCESS', 'ERROR', 'WARNING', 'STABLE', 'EMERALD', 'ORANGE']:
        if hasattr(Fore, color_name):
            c = getattr(Fore, color_name)
            raw_code = c.replace(chr(27), 'ESC')
            # Imprime o bloco colorido com reset imediato
            print(f"  • {color_name:<10}: {c}██████{Style.RESET_ALL} (Code: {raw_code})")
    
    sys.stdout.flush()

@doxcolors_cmd.command('matrix')
def matrix_colors():
    """Bateria intensiva de estresse cromático (16c, 256c, TrueColor, Back e Estilos)."""
    import sys
    from doxoade.tools.doxcolors import DoxColors, Fore, Back, Style, NexusUI

    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    print(f"\n{Fore.PRIMARY}══════════════════════════════════════════════════════════════════════════{Style.RESET_ALL}")
    print(f" 🎨 {Fore.PRIMARY}{Style.BRIGHT}DOXOADE NEXUS — BATERIA INTENSIVA DE CALIBRAÇÃO CROMÁTICA{Style.RESET_ALL}")
    print(f"{Fore.PRIMARY}══════════════════════════════════════════════════════════════════════════{Style.RESET_ALL}\n")

    # 1. PALETA CENTRAL NEXUS (TrueColor 24-bit em colunas duplas para economizar altura)
    print(f"{Style.BRIGHT}■ 1. PALETA CENTRAL NEXUS (TrueColor 24-bit):{Style.RESET_ALL}")
    tokens = [
        ("PRIMARY", Fore.PRIMARY), ("SUCCESS", Fore.SUCCESS),
        ("ERROR", Fore.ERROR), ("WARNING", Fore.WARNING),
        ("EMERALD", Fore.EMERALD), ("ORANGE", Fore.ORANGE),
        ("VOLATILE", Fore.VOLATILE), ("XYZ", Fore.XYZ),
        ("STABLE", Fore.STABLE), ("GREY", Fore.GREY),
        ("LIGHTYELLOW", Fore.LIGHTYELLOW),
    ]
    for i in range(0, len(tokens), 2):
        t1 = tokens[i]
        c1_str = f"  {t1[1]}██████{Style.RESET_ALL} {t1[0]:<12}"
        if i + 1 < len(tokens):
            t2 = tokens[i+1]
            c2_str = f"    {t2[1]}██████{Style.RESET_ALL} {t2[0]:<12}"
            print(f"{c1_str}{c2_str}")
        else:
            print(c1_str)

    # 2. ANSI 16 CORES (Quebradas em 2 linhas: 8 Normais e 8 Bright)
    print(f"\n{Style.BRIGHT}■ 2. ANSI 16 CORES (Padrão e Bright):{Style.RESET_ALL}")
    std_16 = [
        ("Black", Fore.BLACK), ("Red", Fore.RED), ("Green", Fore.GREEN), ("Yellow", Fore.YELLOW),
        ("Blue", Fore.BLUE), ("Magenta", Fore.MAGENTA), ("Cyan", Fore.CYAN), ("White", Fore.WHITE),
    ]
    bright_16 = [
        ("L-Black", Fore.LIGHTBLACK_EX), ("L-Red", Fore.LIGHTRED_EX), ("L-Green", Fore.LIGHTGREEN_EX), ("L-Yellow", Fore.LIGHTYELLOW_EX),
        ("L-Blue", Fore.LIGHTBLUE_EX), ("L-Magenta", Fore.LIGHTMAGENTA_EX), ("L-Cyan", Fore.LIGHTCYAN_EX), ("L-White", Fore.LIGHTWHITE_EX)
    ]
    print("  Normal : " + "".join(f"{c}█ {name:<8}{Style.RESET_ALL} " for name, c in std_16))
    print("  Bright : " + "".join(f"{c}█ {name:<8}{Style.RESET_ALL} " for name, c in bright_16))

    # 3. CORES DE FUNDO (Background / Highlighting)
    print(f"\n{Style.BRIGHT}■ 3. CORES DE FUNDO (Background / Highlighting):{Style.RESET_ALL}")
    backs = [
        ("BG RED", Back.RED, Fore.WHITE),
        ("BG GREEN", Back.GREEN, Fore.BLACK),
        ("BG YELLOW", Back.YELLOW, Fore.BLACK),
        ("BG BLUE", Back.BLUE, Fore.WHITE),
        ("BG MAGENTA", Back.MAGENTA, Fore.WHITE),
        ("BG CYAN", Back.CYAN, Fore.BLACK),
        ("BG WHITE", Back.WHITE, Fore.BLACK),
    ]
    print(" " + "".join(f" {bcode}{fcode} {name} {Style.RESET_ALL} " for name, bcode, fcode in backs))

    # 4. CUBO DE 256 CORES (Fatiado em 3 linhas para não estourar a tela)
    print(f"\n{Style.BRIGHT}■ 4. AMOSTRAGEM ANSI 256 CORES (Color Cube & Grayscale):{Style.RESET_ALL}")
    for r in range(0, 6, 2):
        row_str = "  "
        for g in range(6):
            for b in range(6):
                idx = 16 + (r * 36) + (g * 6) + b
                row_str += f"\x1b[38;5;{idx}m██"
            row_str += " "
        print(row_str + Style.RESET_ALL)

    gray_buf = "  Escala de Cinza: "
    for g in range(232, 256):
        gray_buf += f"\x1b[38;5;{g}m█"
    print(gray_buf + Style.RESET_ALL)

    # 5. GRADIENTES TRUECOLOR LINEARES (38 blocos - proporção visual perfeita)
    print(f"\n{Style.BRIGHT}■ 5. GRADIENTES TRUECOLOR INTERPOLADOS (Nexus Engine):{Style.RESET_ALL}")
    grad_bar = "██████████████████████████████████████"
    print("  Nexus Core : " + NexusUI.gradient_text(grad_bar, "#006CFF", "#26BC5F"))
    print("  Cyberpunk  : " + NexusUI.gradient_text(grad_bar, "#00FFFF", "#FF007F"))
    print("  Sunset     : " + NexusUI.gradient_text(grad_bar, "#FF3B00", "#FFD700"))

    # 6. CENÁRIOS REAIS COMPOSTOS
    print(f"\n{Style.BRIGHT}■ 6. CENÁRIOS REAIS COMPOSTOS (Múltiplas Cores por Linha):{Style.RESET_ALL}")
    print(f"  {Fore.LIGHTBLACK_EX}[23:10:12]{Style.RESET_ALL} {Fore.CYAN}[HERMES]{Style.RESET_ALL} Status: {Fore.SUCCESS}ATIVO{Style.RESET_ALL} | CPU: {Fore.WARNING}1.25ms{Style.RESET_ALL} | Modo: {Fore.PRIMARY}SOBERANO{Style.RESET_ALL}")
    print(f"  {Fore.LIGHTBLACK_EX}[23:10:13]{Style.RESET_ALL} {Fore.RED}{Style.BRIGHT}[SECURITY_ALERT]{Style.RESET_ALL} Tentativa em {Fore.YELLOW}/dev/root{Style.RESET_ALL} -> {Back.RED}{Fore.WHITE} BLOQUEADO {Style.RESET_ALL}")
    print(f"  {Style.BRIGHT}Texto Negrito{Style.RESET_ALL} | {Style.DIM}Texto Dim/Apagado{Style.RESET_ALL} | {Style.ITALIC}Texto Itálico{Style.RESET_ALL}\n")
    sys.stdout.flush()

@doxcolors_cmd.command('test-channels')
def test_channels_cmd():
    """Testa múltiplos métodos de impressão de cores: print, click.echo, click.secho e Panteões."""
    import sys
    from doxoade.tools.doxcolors import Fore, Back, Style, NexusUI

    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    print(f"\n{Fore.PRIMARY}══════════════════════════════════════════════════════════════════════════{Style.RESET_ALL}")
    print(f" 🧪 {Fore.PRIMARY}{Style.BRIGHT}DOXOADE — PROVA DOS CANAIS DE SAÍDA E CORES DE COMANDO{Style.RESET_ALL}")
    print(f"{Fore.PRIMARY}══════════════════════════════════════════════════════════════════════════{Style.RESET_ALL}\n")

    # CANAL 1: print() com Fore / TrueColor
    print(f"{Style.BRIGHT}■ CANAL 1: print() com Fore Nexus:{Style.RESET_ALL}")
    print(f"  {Fore.PRIMARY}● PRIMARY (Azul){Style.RESET_ALL}   {Fore.SUCCESS}● SUCCESS (Verde){Style.RESET_ALL}   {Fore.ERROR}● ERROR (Laranja/Vermelho){Style.RESET_ALL}")
    print(f"  {Fore.WARNING}● WARNING (Âmbar){Style.RESET_ALL}   {Fore.EMERALD}● EMERALD (Esmeralda){Style.RESET_ALL} {Fore.VOLATILE}● VOLATILE (Magenta){Style.RESET_ALL}")

    # CANAL 2: click.echo() com ANSI codes
    print(f"\n{Style.BRIGHT}■ CANAL 2: click.echo() com ANSI codes:{Style.RESET_ALL}")
    click.echo(f"  {Fore.CYAN}● Ciano via click.echo{Style.RESET_ALL}  |  {Fore.LIGHTYELLOW}● Amarelo Claro via click.echo{Style.RESET_ALL}", color=True)

    # CANAL 3: click.secho() nativo do Click
    print(f"\n{Style.BRIGHT}■ CANAL 3: click.secho() nativo:{Style.RESET_ALL}")
    click.secho("  ● Texto Verde (fg='green')", fg="green")
    click.secho("  ● Texto Vermelho Negrito (fg='red', bold=True)", fg="red", bold=True)
    click.secho("  ● Texto Amarelo no Fundo Azul (fg='yellow', bg='blue')", fg="yellow", bg="blue")

    # CANAL 4: sys.stdout.write() direto
    print(f"\n{Style.BRIGHT}■ CANAL 4: sys.stdout.write() de baixo nível:{Style.RESET_ALL}")
    sys.stdout.write(f"  \x1b[38;2;255;140;0m● Laranja Puro 24-bit\x1b[0m | \x1b[38;2;0;255;140m● Verde Menta 24-bit\x1b[0m | \x1b[38;2;205;0;255m● Roxo Elétrico 24-bit\x1b[0m\n")

    # CANAL 5: Paleta Oficial dos Panteões do Doxoade
    print(f"\n{Style.BRIGHT}■ CANAL 5: Identidade Cromática dos Panteões (Doxoade System):{Style.RESET_ALL}")
    pantheons = [
        ("ZEUS", "⚡", Fore.YELLOW, "Kernel, Orquestrador, Root (__main__, CLI)"),
        ("ARES", "⚔️ ", Fore.RED, "Força Bruta, Segurança, Hack, Check"),
        ("ANÚBIS", "🐺", Fore.LIGHTYELLOW_EX, "Auditoria, Contratos, Validação, Gate"),
        ("ATENA", "🦉", Fore.BLUE, "Estratégia, Arquitetura, Análise Profunda"),
        ("HERMES", "🪽", Fore.CYAN, "Comunicação, IPC, Bridges, Middlewares"),
        ("HADES", "💀", Fore.ORANGE, "Persistência, DB, Snapshots, Blackbox"),
        ("DIONÍSIO", "🍷", Fore.MAGENTA, "Caos Criativo, Plugins, Laboratório"),
        ("HORUS", "🦅", Fore.GREEN, "Observabilidade, Telemetria, Chronos"),
        ("VULCAN", "🔥", Fore.XYZ, "Compilação Nativa C/Cython de Alta Performance"),
    ]
    for name, icon, col, desc in pantheons:
        print(f"  {col}{icon} {name:<10}{Style.RESET_ALL} : {desc}")

    print(f"\n{Fore.PRIMARY}══════════════════════════════════════════════════════════════════════════{Style.RESET_ALL}\n")
    sys.stdout.flush()
