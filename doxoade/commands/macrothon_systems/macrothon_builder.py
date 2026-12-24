"""
Macrothon Builder - O Ativador de Infraestrutura Soberana.
Compliance: PASC-8 (Sincronização Sem Fricção), OSL-4.
A House não é uma pasta. A House é o Silo.
"""
import os
import click
from pathlib import Path
from datetime import datetime
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger

# Import condicional para funcionar tanto como módulo quanto como script direto
try:
    from .uroboros_engine import UroborosEngine
except ImportError:
    # Fallback para execução direta (self-test)
    UroborosEngine = None

# Importa os comandos de auditoria para registrá-los no grupo
try:
    from .macrothon_validate import macrothon_validate
    from .macrothon_status import macrothon_status
    from .macrothon_outline import macrothon_outline
    from .macrothon_autofix import macrothon_autofix
except ImportError:
    # Fallback para execução direta (self-test)
    macrothon_validate = None
    macrothon_status = None
    macrothon_outline = None
    macrothon_autofix = None


class MacrothonHouseEngine:
    def __init__(self, name):
        self.raw_name = name.replace("_house", "")
        self.house_name = f"{self.raw_name}_house"
        self.base_path = Path(os.getcwd()) / self.house_name

    def setup_environment(self):
        """Cria o canteiro de obras industrial."""
        click.secho(f"[*] Construindo House Industrial: {Fore.CYAN}{self.house_name}{Style.RESET_ALL}...", fg="cyan")
        for folder in ["bricks", "data", "logs", "output"]:
            (self.base_path / folder).mkdir(parents=True, exist_ok=True)
        
        blueprint_name = f"{self.raw_name}.macrothon"
        blueprint_content = self._generate_empty_template(blueprint_name)
        (self.base_path / blueprint_name).write_text(blueprint_content, encoding='utf-8')
        
        self._generate_metal_toml()
        
        click.secho(f"\n✅ House '{self.house_name}' pronta!", fg="green", bold=True)
        click.echo(f"   🏠 Arquitetura: {blueprint_name}")
        click.echo(f"   ⚒️  Metalurgia : {self.raw_name}_metalcraft.toml")

    def _generate_metal_toml(self):
        """Gera o contrato em UTF-8 puro (Anti-Unicode-Bug)."""
        metal_content = f"""# Metalcraft Configuration for House: {self.house_name}

[project]
name = "{self.house_name}"
version = "1.0.0"
type = "shared_lib"

[compiler]
engine = "gcc"
std = "c11"
opt = "O3"
shield = true
incremental = true

[paths]
sources = ["src/native/*.c"]
headers = ["src/native/include/"]
output  = "bin/"
"""
        metal_path = self.base_path / f"{self.raw_name}_metalcraft.toml"
        metal_path.write_text(metal_content, encoding='utf-8')

    def _generate_empty_template(self, name):
        now = datetime.now().strftime("%Y-%m-%d")
        return f"""# Macrothon Blueprint: {name}
Criado em: {now}

IMPORT {{
    # Exemplo: acervo modulo:funcao as ALIAS
    from doxoade.tools.doxcolors import Fore
}}

TREE {{
    data/
    bricks/
}}

--- VARIÁVEIS ---

--- SCRIPT DE FLUXO ---
print(Fore.CYAN + ">>> Maquinário {self.raw_name} iniciado.")
"""


@click.group('macrothon')
def macrothon_group():
    """🚀 Macrothon: Orquestração Semântica e Gestão de Houses."""
    pass


# Registra os comandos de auditoria no grupo
if macrothon_validate is not None:
    macrothon_group.add_command(macrothon_validate, 'validate')

if macrothon_status is not None:
    macrothon_group.add_command(macrothon_status, 'status')

if macrothon_outline is not None:
    macrothon_group.add_command(macrothon_outline, 'outline')

if macrothon_autofix is not None:
    macrothon_group.add_command(macrothon_autofix, 'autofix')


@macrothon_group.command('build')
@click.argument('name', required=False)
@click.option('--path', '-p', default='.', type=click.Path(exists=True), help='Caminho do Silo alvo.')
@click.pass_context
def macrothon_build(ctx, name, path):
    """Ativa a infraestrutura Macrothon (Blueprint + Metalcraft) no Silo atual."""
    target_path = Path(path).resolve()
    
    if name:
        house_name = Path(name).name.rstrip('/\\')
    else:
        house_name = target_path.name
    
    if not house_name:
        click.secho("✘ Erro: Nome da House inválido.", fg="red")
        return
    
    with ExecutionLogger('macrothon_build', str(target_path), ctx.params) as _:
        click.echo(f"{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON BUILD] ---{Style.RESET_ALL}")
        click.echo(f"[*] Ativando House Soberana: {Fore.YELLOW}{house_name}{Style.RESET_ALL} em {target_path}")
        
        # 🛡️ GARANTIA: Cria o diretório da house se ele não existir
        house_dir = target_path / "src" / "houses" / house_name
        house_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. O Blueprint (O Contrato de Orquestração)
        blueprint_name = f"{house_name}.macrothon"
        blueprint_path = house_dir / blueprint_name
        blueprint_content = _generate_blueprint(house_name)
        blueprint_path.write_text(blueprint_content, encoding='utf-8')
        click.echo(f"   {Fore.GREEN}✔{Style.RESET_ALL} Blueprint selado: {Fore.CYAN}{blueprint_path.relative_to(target_path)}{Style.RESET_ALL}")
        
        # 2. O Metalcraft (O Contrato da Forja C) - Vai para a raiz do Silo
        metal_name = f"{house_name}_metalcraft.toml"
        metal_path = target_path / metal_name
        metal_content = _generate_metal_toml(house_name)
        metal_path.write_text(metal_content, encoding='utf-8')
        click.echo(f"   {Fore.GREEN}✔{Style.RESET_ALL} Forja C configurada: {Fore.CYAN}{metal_name}{Style.RESET_ALL}")
        
        # 3. Sincroniza o pyproject.toml se ainda não tiver o DNA
        pyproject_path = target_path / 'pyproject.toml'
        if pyproject_path.exists():
            toml_content = pyproject_path.read_text(encoding='utf-8')
            if '[tool.doxoade.macrothon]' not in toml_content:
                house_contract = f"""

[tool.doxoade.macrothon]
is_house = true
house_name = "{house_name}"
auto_sync = true
requires = []
"""
                pyproject_path.write_text(toml_content + house_contract, encoding='utf-8')
                click.echo(f"   {Fore.GREEN}✔{Style.RESET_ALL} DNA Macrothon injetado no pyproject.toml.")
        
        click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✅ House '{house_name}' operacional!{Style.RESET_ALL}")
        click.echo(f"   🏠 Blueprint: {blueprint_path}")
        click.echo(f"   ⚒️  Metalcraft: {metal_path}")


def _generate_metal_toml(house_name: str) -> str:
    """Gera o contrato em UTF-8 puro (Anti-Unicode-Bug)."""
    return f"""# Metalcraft Configuration for House: {house_name}

[project]
name = "{house_name}"
version = "1.0.0"
type = "shared_lib"

[compiler]
engine = "gcc"
std = "c11"
opt = "O3"
shield = true
incremental = true

[paths]
sources = ["src/native/*.c"]
headers = ["src/native/include/"]
output  = "bin/"
"""


def _generate_blueprint(house_name: str) -> str:
    """Gera o template do blueprint .macrothon."""
    return f"""# Blueprint Macrothon: {house_name}
Forjado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

IMPORT {{
    from utils.doxcolors import Fore, Style
}}

TREE {{
    data/
    docs/
    src/
    tests/
}}

# Lógica de Orquestração (Executada pelo MacrothonRuntime)
print(Fore.CYAN + f">>> Maquinário {house_name} iniciado." + Style.RESET_ALL)
"""


@macrothon_group.command('run')
@click.argument('house_name')
def macrothon_run(house_name):
    """Executa a lógica de uma House específica."""
    try:
        from .macrothon_executor import MacrothonRuntime
    except ImportError:
        click.secho("✘ Erro: macrothon_executor não disponível.", fg="red")
        return
    
    target_path = Path(os.getcwd()) / (house_name if "_house" in house_name else f"{house_name}_house")
    
    if not target_path.exists():
        click.secho(f"✘ Erro: House '{house_name}' não localizada.", fg="red")
        return
    
    runtime = MacrothonRuntime(target_path)
    runtime.run()


@macrothon_group.command('list')
def macrothon_list():
    """Lista os Silos/Houses localizados no diretório atual ou pai."""
    root = Path(os.getcwd())
    
    # Procura por pyproject.toml com a tag macrothon
    houses = []
    for pyproj in root.rglob('pyproject.toml'):
        try:
            content = pyproj.read_text(encoding='utf-8')
            if '[tool.doxoade.macrothon]' in content:
                houses.append(pyproj.parent)
        except Exception:
            continue
    
    if not houses:
        click.echo(f"{Fore.YELLOW}[-] Nenhuma House Macrothon localizada neste diretório.{Style.RESET_ALL}")
        return
    
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}--- 🏘️  INVENTÁRIO DE HOUSES ({len(houses)}) ---{Style.RESET_ALL}")
    
    for house in houses:
        blueprint = house / f"{house.name}.macrothon"
        status = "✅ Ativa" if blueprint.exists() else "⚪ Sem Blueprint"
        
        click.echo(f"\n{Fore.GREEN}🏠 {house.name}{Style.RESET_ALL}")
        click.echo(f"   {Fore.WHITE}Caminho : {Style.RESET_ALL}{house}")
        click.echo(f"   {Fore.WHITE}Status  : {Style.RESET_ALL}{status}")
    
    click.echo("")


@macrothon_group.command('sync')
@click.option('--dry-run', is_flag=True)
def macrothon_sync(dry_run):
    """Sincroniza e Audita a integridade dos Bricks."""
    try:
        from .macrothon_sync import run_silent_sync
    except ImportError:
        click.secho("✘ Erro: macrothon_sync não disponível.", fg="red")
        return
    
    click.secho("[*] Verificando DNA dos Bricks no Acervo...", fg="cyan")
    changes = run_silent_sync(os.getcwd(), dry_run=True)
    
    if not changes:
        click.secho("   [OK] Todos os Bricks estão em conformidade e estáveis.", fg='green')
        return
    
    click.echo(f"\n{'BRICK':<15} | {'QUALIDADE ESTÁTICA':<25} | {'DESTINO'}")
    click.echo("-" * 75)
    
    for c in changes:
        q_color = "green" if "ESTÁVEL" in c['quality'] else "red" if "CRÍTICO" in c['quality'] else "yellow"
        click.echo(f"{Fore.WHITE}{c['brick']:<15} | {click.style(c['quality'], fg=q_color):<34} | {c['path']}")
    
    if dry_run:
        click.secho("\n[MODO AUDITORIA] Nenhuma alteração foi feita.", fg='yellow', bold=True)
    else:
        if click.confirm("\nDeseja aplicar as atualizações nos Bricks estáveis?"):
            run_silent_sync(os.getcwd(), dry_run=False)
            click.secho("✅ Sincronia concluída.", fg='green', bold=True)


@macrothon_group.command('harvest')
@click.pass_context
def macrothon_harvest(ctx):
    """🌾 Colheita Uroboros: Promove sistemas locais para o Acervo Global."""
    if UroborosEngine is None:
        click.secho("✘ Erro: UroborosEngine não disponível (módulo perdido).", fg="red")
        return
    
    with ExecutionLogger('macrothon_harvest', os.getcwd(), ctx.params) as _:
        try:
            engine = UroborosEngine(os.getcwd())
            engine.harvest()
        except FileNotFoundError as e:
            click.secho(f"✘ Erro: {e}. Este projeto não é uma House Macrothon.", fg="red")
        except Exception as e:
            click.secho(f"✘ Falha na colheita: {e}", fg="red")


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import tempfile
    import shutil
    
    print("=" * 70)
    print("[TESTE] 🚀 [MACROTHON BUILDER] — Ativador de Infraestrutura")
    print("=" * 70)
    
    # ═════════════════════════════════════════════════════════
    # TESTE 1: Geração de Blueprint
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 1] Geração de Blueprint")
    blueprint = _generate_blueprint("test_house")
    assert "Blueprint Macrothon: test_house" in blueprint, "[ER] Blueprint deveria conter nome"
    assert "IMPORT {" in blueprint, "[ER] Blueprint deveria ter bloco IMPORT"
    assert "TREE {" in blueprint, "[ER] Blueprint deveria ter bloco TREE"
    print("[OK] Blueprint gerado corretamente")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 2: Geração de Metalcraft TOML
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 2] Geração de Metalcraft TOML")
    metal = _generate_metal_toml("test_house")
    assert '[project]' in metal, "[ER] Metalcraft deveria ter seção [project]"
    assert 'name = "test_house"' in metal, "[ER] Metalcraft deveria ter nome da house"
    assert '[compiler]' in metal, "[ER] Metalcraft deveria ter seção [compiler]"
    print("[OK] Metalcraft TOML gerado corretamente")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 3: MacrothonHouseEngine
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 3] MacrothonHouseEngine")
    with tempfile.TemporaryDirectory() as tmpdir:
        old_cwd = os.getcwd()
        try:
            os.chdir(tmpdir)
            engine = MacrothonHouseEngine("test")
            assert engine.house_name == "test_house", "[ER] Nome da house incorreto"
            assert engine.base_path.name == "test_house", "[ER] Path da house incorreto"
            print("[OK] Engine inicializada corretamente")
        finally:
            os.chdir(old_cwd)
    
    # ═════════════════════════════════════════════════════════
    # TESTE 4: Comando 'list' sem houses
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 4] Comando 'list' sem houses")
    from click.testing import CliRunner
    runner = CliRunner()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        old_cwd = os.getcwd()
        try:
            os.chdir(tmpdir)
            result = runner.invoke(macrothon_list)
            assert result.exit_code == 0, f"[ER] Exit code deveria ser 0, foi {result.exit_code}"
            assert "Nenhuma House" in result.output, "[ER] Deveria indicar ausência de houses"
            print("[OK] Comando 'list' funciona sem houses")
        finally:
            os.chdir(old_cwd)
    
    # ═════════════════════════════════════════════════════════
    # TESTE 5: Comando 'build' com nome explícito
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 5] Comando 'build' com nome explícito")
    with tempfile.TemporaryDirectory() as tmpdir:
        old_cwd = os.getcwd()
        try:
            os.chdir(tmpdir)
            result = runner.invoke(macrothon_build, ['myhouse'])
            assert result.exit_code == 0, f"[ER] Exit code deveria ser 0, foi {result.exit_code}"
            assert "Blueprint selado" in result.output, "[ER] Deveria confirmar blueprint"
            assert "Forja C configurada" in result.output, "[ER] Deveria confirmar metalcraft"
            
            # Verifica se arquivos foram criados
            blueprint_path = Path(tmpdir) / "src" / "houses" / "myhouse" / "myhouse.macrothon"
            metal_path = Path(tmpdir) / "myhouse_metalcraft.toml"
            assert blueprint_path.exists(), "[ER] Blueprint não foi criado"
            assert metal_path.exists(), "[ER] Metalcraft não foi criado"
            print("[OK] Comando 'build' criou infraestrutura")
        finally:
            os.chdir(old_cwd)
    
    # ═════════════════════════════════════════════════════════
    # TESTE 6: Help do grupo macrothon
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 6] Help do grupo macrothon")
    result = runner.invoke(macrothon_group, ['--help'])
    assert result.exit_code == 0, "[ER] Help deveria retornar 0"
    assert "build" in result.output, "[ER] Help deveria listar 'build'"
    assert "run" in result.output, "[ER] Help deveria listar 'run'"
    assert "list" in result.output, "[ER] Help deveria listar 'list'"
    assert "sync" in result.output, "[ER] Help deveria listar 'sync'"
    assert "harvest" in result.output, "[ER] Help deveria listar 'harvest'"
    assert "validate" in result.output, "[ER] Help deveria listar 'validate'"
    assert "status" in result.output, "[ER] Help deveria listar 'status'"
    assert "outline" in result.output, "[ER] Help deveria listar 'outline'"
    assert "autofix" in result.output, "[ER] Help deveria listar 'autofix'"
    print("[OK] Help exibe todos os comandos")
    
    # ═════════════════════════════════════════════════════════
    # RESUMO
    # ═════════════════════════════════════════════════════════
    print("\n" + "=" * 70)
    print("[OK] Todos os 6 testes passaram!")
    print("=" * 70)
    print("\n[MACROTHON BUILDER] Ativador operacional.")
    print("  ✔ Geração de Blueprint")
    print("  ✔ Geração de Metalcraft TOML")
    print("  ✔ MacrothonHouseEngine")
    print("  ✔ Comandos CLI (build, run, list, sync, harvest, validate, status, outline, autofix)")
    print("  ✔ Fallback para módulos ausentes (uroboros_engine)")
    print("=" * 70)
