"""
🔍 [MACROTHON VALIDATE] — Sensor de Contratos Cross-Module (v3 - Defaults via AST).
Valida comunicação arquitetural entre módulos Python staged OU a partir de um outline consolidado.

Arquitetura:
  - Modo 1 (staged): Extrai contratos de arquivos staged e valida
  - Modo 2 (outline): Lê outline.macrothon consolidado e valida cross-module
  - Usa AST real do Python para detectar parâmetros com default (precisão)
  - Gera relatório forense detalhado

Uso:
  doxoade macrothon validate [OPTIONS]
  doxoade macrothon validate --from-outline .doxoade/macrothon/outline/skinwalker_city_outline.macrothon
"""
from __future__ import annotations

import ast
import os
import sys
from pathlib import Path
from typing import List, Dict, Optional, Set

import click
from rich.console import Console
from rich.table import Table

from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger


console = Console()


def _get_staged_python_files(git_root: str) -> List[str]:
    """Filtra o Stage contra lixo, testes e arquivos deletados."""
    from doxoade.tools.git import _run_git_command
    from doxoade.tools.filesystem import is_ignored
    
    res = _run_git_command(
        ['diff', '--name-only', '--cached', '--diff-filter=AMR', '--', '*.py'],
        capture_output=True,
    )
    if not res:
        return []
    
    valid = []
    for f in res.splitlines():
        p = os.path.normpath(os.path.join(git_root, f.strip())).replace('\\', '/')
        if os.path.isfile(p) and not is_ignored(p, git_root):
            if not any(x in p for x in ['regression_tests', 'diagnostic', 'fixtures']):
                valid.append(p)
    
    return valid


def _extract_defaults_from_source(
    base_path: Path,
    module_name: str,
    func_name: str
) -> Set[str]:
    """
    Extrai nomes de parâmetros com default value do código Python real via AST.
    
    Args:
        base_path: Diretório raiz do projeto
        module_name: Nome do módulo (ex: "skinwalker_city.core.engine")
        func_name: Nome da função (ex: "end_turn")
    
    Returns:
        Set de nomes de parâmetros que têm default value
    """
    # Converte módulo em caminho de arquivo
    file_path = base_path / (module_name.replace('.', os.sep) + '.py')
    
    if not file_path.exists():
        return set()
    
    try:
        source = file_path.read_text(encoding='utf-8')
        tree = ast.parse(source)
    except Exception:
        return set()
    
    # Busca a função no AST
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name != func_name:
                continue
            
            # Coleta nomes de parâmetros com default
            defaults_set = set()
            args = node.args
            
            # Parâmetros posicionais com default
            # args.defaults contém os defaults dos últimos N parâmetros posicionais
            num_positional = len(args.posonlyargs) + len(args.args)
            num_defaults = len(args.defaults)
            
            if num_defaults > 0:
                # Os defaults se aplicam aos últimos N parâmetros
                all_positional = args.posonlyargs + args.args
                for arg in all_positional[num_positional - num_defaults:]:
                    defaults_set.add(arg.arg)
            
            # Parâmetros keyword-only com default
            for i, arg in enumerate(args.kwonlyargs):
                if args.kw_defaults[i] is not None:
                    defaults_set.add(arg.arg)
            
            return defaults_set
    
    return set()


def _validate_from_outline(outline_path: Path, git_root: str) -> List[Dict]:
    """
    Valida contratos a partir de um outline.macrothon consolidado.
    Usa AST real para detectar parâmetros com default.
    """
    try:
        from doxoade.research.macrothon_exp.src.parser import parse_macrothon
    except ImportError:
        console.print(f"{Fore.RED}✘ Erro: parser do Macrothon não disponível.{Style.RESET_ALL}")
        return []
    
    # 1. Lê o outline
    try:
        source = outline_path.read_text(encoding='utf-8')
    except Exception as e:
        console.print(f"{Fore.RED}✘ Erro ao ler outline: {e}{Style.RESET_ALL}")
        return []
    
    # 2. Extrai módulos individuais do outline
    modules_raw = _split_outline_into_modules(source)
    
    if not modules_raw:
        console.print(f"{Fore.YELLOW}⚠ Nenhum módulo encontrado no outline.{Style.RESET_ALL}")
        return []
    
    # 3. Parseia cada módulo
    parsed_modules = []
    for mod_source, mod_label in modules_raw:
        try:
            model = parse_macrothon(mod_source)
            if model.module_name:
                parsed_modules.append(model)
        except Exception as e:
            console.print(f"{Fore.YELLOW}⚠ Falha ao parsear {mod_label}: {e}{Style.RESET_ALL}")
    
    if not parsed_modules:
        console.print(f"{Fore.YELLOW}⚠ Nenhum módulo válido encontrado.{Style.RESET_ALL}")
        return []
    
    # 4. Executa cross-validation com AST real para defaults
    base_path = outline_path.resolve().parents[3]
    return _cross_validate_modules(parsed_modules, base_path)


def _split_outline_into_modules(source: str) -> List[tuple]:
    """
    Divide um outline.macrothon em blocos de módulo individuais.
    """
    modules = []
    current_lines = []
    current_label = ""
    
    for line in source.splitlines():
        if line.startswith('MODULE '):
            if current_lines:
                modules.append(('\n'.join(current_lines), current_label))
            current_lines = [line]
            current_label = line[7:].strip()
        elif line.startswith('# ---') or line.startswith('# ==='):
            if current_lines and any(l.startswith('DEF ') or l.startswith('CALL') for l in current_lines):
                modules.append(('\n'.join(current_lines), current_label))
                current_lines = []
                current_label = ""
            elif current_lines:
                current_lines.append(line)
        else:
            if current_lines:
                current_lines.append(line)
    
    if current_lines:
        modules.append(('\n'.join(current_lines), current_label))
    
    return modules


def _cross_validate_modules(modules: List, base_path: Path) -> List[Dict]:
    """
    Executa validação cross-module entre múltiplos módulos parseados.
    Usa AST real para detectar parâmetros com default.
    """
    violations = []
    
    # 1. Cria índice global de funções (module.func → contratos)
    func_index: Dict[str, Dict] = {}
    for model in modules:
        for func in model.functions:
            key = f"{model.module_name}.{func.name}"
            
            # Extrai parâmetros do outline
            param_names = [c.name for c in func.contracts]
            
            # Busca defaults no código Python real via AST
            defaults = _extract_defaults_from_source(
                base_path, 
                model.module_name, 
                func.name
            )
            
            func_index[key] = {
                'module': model.module_name,
                'func_name': func.name,
                'params': param_names,
                'defaults': defaults,  # Set de nomes com default
            }
    
    # 2. Para cada módulo, valida chamadas externas
    for model in modules:
        for func in model.functions:
            for call in func.calls:
                if not call.is_external:
                    continue
                
                # Busca função alvo em outros módulos
                for target_key, target_data in func_index.items():
                    if target_data['func_name'] != call.target:
                        continue
                    if target_data['module'] == model.module_name:
                        continue
                    
                    # Compara contratos
                    call_params = _map_positional_args(
                        call.contracts, 
                        target_data['params']
                    )
                    callee_params = target_data['params']
                    callee_defaults = target_data['defaults']
                    
                    # Detecta args faltando (mas ignora se tem default)
                    for param_name in callee_params:
                        if param_name not in call_params:
                            # Se tem default, não é violação
                            if param_name in callee_defaults:
                                continue
                            
                            violations.append({
                                'file': model.module_name,
                                'line': 0,
                                'type': 'MISSING_ARGS',
                                'callee': f"{target_data['module']}.{call.target}",
                                'detail': f"Parâmetro '{param_name}' esperado mas não passado",
                                'severity': 'ERROR',
                            })
                    
                    # Detecta args extras
                    for param_name in call_params:
                        if param_name not in callee_params:
                            violations.append({
                                'file': model.module_name,
                                'line': 0,
                                'type': 'UNEXPECTED_KWARG',
                                'callee': f"{target_data['module']}.{call.target}",
                                'detail': f"Parâmetro '{param_name}' passado mas não aceito",
                                'severity': 'ERROR',
                            })
    
    # 3. Agrupa violações por módulo
    grouped: Dict[str, List] = {}
    for v in violations:
        grouped.setdefault(v['file'], []).append(v)
    
    return [{'file': k, 'module': k, 'violations': v} for k, v in grouped.items()]


def _map_positional_args(call_contracts: List, callee_params: List[str]) -> Dict[str, str]:
    """Mapeia args posicionais (arg0, arg1) para nomes reais do callee."""
    result = {}
    pos_idx = 0
    
    for c in call_contracts:
        if c.name.startswith('arg'):
            if pos_idx < len(callee_params):
                result[callee_params[pos_idx]] = c.type_hint or ''
                pos_idx += 1
        else:
            result[c.name] = c.type_hint or ''
    
    return result


def _validate_staged_files(staged_files: List[str], git_root: str) -> List[Dict]:
    """Validação tradicional via macrothon_guard (arquivos staged)."""
    from doxoade.tools.macrothon_guard import macrothon_check_staged
    return macrothon_check_staged(staged_files, git_root)


@click.command('validate')
@click.option('--from-outline', '-fo', type=click.Path(exists=True), 
              help='Valida a partir de um outline.macrothon consolidado.')
@click.option('--verbose', '-v', is_flag=True, help='Mostra detalhes completos das violações.')
@click.option('--fix-suggestions', '-f', is_flag=True, help='Sugere correções automáticas.')
@click.option('--block-on-error', '-b', is_flag=True, default=True, 
              help='Bloqueia commit se houver ERRORs (só modo staged).')
@click.pass_context
def macrothon_validate(ctx, from_outline: Optional[str], verbose: bool, 
                       fix_suggestions: bool, block_on_error: bool):
    """🔍 Valida contratos cross-module (staged ou outline consolidado)."""
    
    with ExecutionLogger('macrothon_validate', os.getcwd(), ctx.params) as logger:
        console.print(f"\n{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON VALIDATE] ---{Style.RESET_ALL}")
        
        # Determina base_path
        try:
            from doxoade.tools.git import _run_git_command
            git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True, silent_fail=True)
            git_root = git_root.strip() if git_root else os.getcwd()
        except Exception:
            git_root = os.getcwd()
        
        # ═══════════════════════════════════════════════════════════
        # MODO 1: Validação a partir de OUTLINE consolidado
        # ═══════════════════════════════════════════════════════════
        if from_outline:
            console.print(f"{Fore.WHITE}Validando contratos a partir de outline consolidado...{Style.RESET_ALL}\n")
            
            outline_path = Path(from_outline)
            if not outline_path.is_absolute():
                outline_path = Path(git_root) / outline_path
            
            console.print(f"{Fore.CYAN}📄 Outline: {outline_path}{Style.RESET_ALL}")
            console.print(f"{Fore.CYAN}🔍 Executando análise cross-module (com AST real para defaults)...{Style.RESET_ALL}\n")
            
            results = _validate_from_outline(outline_path, git_root)
            
            if not results:
                console.print(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Nenhuma violação de contrato detectada.{Style.RESET_ALL}")
                console.print(f"{Fore.DIM}  Os módulos no outline estão consistentemente acoplados.{Style.RESET_ALL}")
                return
            
            # Exibe relatório
            _display_violations(results, git_root, verbose, fix_suggestions)
            return
        
        # ═══════════════════════════════════════════════════════════
        # MODO 2: Validação tradicional (arquivos staged)
        # ═══════════════════════════════════════════════════════════
        console.print(f"{Fore.WHITE}Validando comunicação arquitetural entre módulos staged...{Style.RESET_ALL}\n")
        
        staged_files = _get_staged_python_files(git_root)
        
        if not staged_files:
            console.print(f"{Fore.YELLOW}⚠ Nenhum arquivo Python staged encontrado.{Style.RESET_ALL}")
            console.print(f"{Fore.DIM}  Use 'git add <arquivo>' ou --from-outline <arquivo>.{Style.RESET_ALL}")
            return
        
        console.print(f"{Fore.CYAN}📊 Arquivos staged: {len(staged_files)}{Style.RESET_ALL}")
        for f in staged_files[:5]:
            rel_path = os.path.relpath(f, git_root).replace('\\', '/')
            console.print(f"   {Fore.WHITE}• {rel_path}{Style.RESET_ALL}")
        if len(staged_files) > 5:
            console.print(f"   {Fore.DIM}... e mais {len(staged_files) - 5} arquivo(s){Style.RESET_ALL}")
        
        console.print()
        console.print(f"{Fore.CYAN}🔍 Executando análise de contratos...{Style.RESET_ALL}")
        
        results = _validate_staged_files(staged_files, git_root)
        
        if not results:
            console.print(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Nenhuma violação de contrato detectada.{Style.RESET_ALL}")
            console.print(f"{Fore.DIM}  Os módulos staged estão consistentemente acoplados.{Style.RESET_ALL}")
            return
        
        # Exibe relatório
        _display_violations(results, git_root, verbose, fix_suggestions)
        
        # Bloqueia commit se houver erros (modo staged)
        errors = sum(1 for r in results for v in r['violations'] if v['severity'] == 'ERROR')
        if errors > 0 and block_on_error:
            console.print(
                f"\n{Fore.RED}{Style.BRIGHT}✖ Validação falhou: {errors} erro(s) de contrato.{Style.RESET_ALL}"
            )
            sys.exit(1)


def _display_violations(results: List[Dict], git_root: str, verbose: bool, fix_suggestions: bool):
    """Exibe relatório de violações formatado."""
    total_violations = sum(len(r['violations']) for r in results)
    errors = sum(1 for r in results for v in r['violations'] if v['severity'] == 'ERROR')
    warnings = total_violations - errors
    
    console.print(
        f"\n{Fore.RED}{Style.BRIGHT}⚖ [MACROTHON] {total_violations} violação(ões) detectada(s) "
        f"em {len(results)} módulo(s):{Style.RESET_ALL}"
    )
    console.print(f"   {Fore.RED}✘ {errors} erro(s){Style.RESET_ALL}")
    console.print(f"   {Fore.YELLOW}⚠ {warnings} aviso(s){Style.RESET_ALL}\n")
    
    # Tabela resumo
    table = Table(title="Resumo por Módulo")
    table.add_column("Módulo", style="cyan")
    table.add_column("Erros", justify="right", style="red")
    table.add_column("Avisos", justify="right", style="yellow")
    
    for r in results:
        errs = sum(1 for v in r['violations'] if v['severity'] == 'ERROR')
        warns = sum(1 for v in r['violations'] if v['severity'] == 'WARNING')
        table.add_row(r['module'], str(errs), str(warns))
    
    console.print(table)
    console.print()
    
    # Detalhes por módulo
    for r in results:
        console.print(f"   {Fore.YELLOW}📄 {r['module']}{Style.RESET_ALL}")
        
        for v in r['violations']:
            sev_color = "red" if v['severity'] == 'ERROR' else "yellow"
            icon = "✘" if v['severity'] == 'ERROR' else "⚠"
            
            line_info = f"L{v['line']}" if v['line'] > 0 else ""
            callee_info = f"→ {v['callee']}" if v['callee'] else ""
            
            console.print(
                f"     [{sev_color}]{icon} [{v['type']}][/{sev_color}] "
                f"{line_info} {callee_info}"
            )
            
            if verbose or fix_suggestions:
                console.print(f"       {Fore.DIM}{v['detail']}{Style.RESET_ALL}")
                
                if fix_suggestions:
                    suggestion = _generate_fix_suggestion(v)
                    if suggestion:
                        console.print(f"       {Fore.CYAN}💡 {suggestion}{Style.RESET_ALL}")
            
            console.print()
    
    # Resolução
    console.print(f"{Fore.YELLOW}💡 Resolução:{Style.RESET_ALL}")
    console.print(f"   1. Corrija as violações de contrato nos módulos indicados")
    console.print(f"   2. Use {Fore.CYAN}--verbose{Style.RESET_ALL} para ver detalhes completos")
    console.print(f"   3. Use {Fore.CYAN}--fix-suggestions{Style.RESET_ALL} para sugestões de correção")
    console.print(f"   4. Regere o outline: {Fore.CYAN}doxoade macrothon outline -g -c <target>{Style.RESET_ALL}")


def _generate_fix_suggestion(violation: dict) -> Optional[str]:
    """Gera sugestão de correção para uma violação."""
    vtype = violation['type']
    callee = violation['callee']
    detail = violation['detail']
    
    if vtype == 'MISSING_ARGS':
        import re
        match = re.search(r"Parâmetro '(\w+)' esperado", detail)
        if match:
            param_name = match.group(1)
            return f"Adicione o parâmetro '{param_name}' na chamada de {callee}"
    
    elif vtype == 'UNEXPECTED_KWARG':
        import re
        match = re.search(r"Parâmetro '(\w+)' passado", detail)
        if match:
            param_name = match.group(1)
            return f"Remova o parâmetro '{param_name}' da chamada de {callee}"
    
    elif vtype == 'ORPHAN_FUNC':
        import re
        match = re.search(r"Função privada '(\w+)'", detail)
        if match:
            func_name = match.group(1)
            return f"Função '{func_name}' nunca é chamada. Considere removê-la ou torná-la pública."
    
    return None


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import tempfile
    
    print("=" * 70)
    print("[TESTE] 🔍 [MACROTHON VALIDATE v3] — Defaults via AST")
    print("=" * 70)
    
    from click.testing import CliRunner
    runner = CliRunner()
    
    # Teste 1: Help
    print("\n[TESTE 1] Help do comando")
    result = runner.invoke(macrothon_validate, ['--help'])
    assert result.exit_code == 0, "[ER] Help deveria retornar 0"
    assert "from-outline" in result.output, "[ER] Help deveria listar --from-outline"
    print("[OK] Help exibido corretamente")
    
    # Teste 2: Extração de defaults via AST
    print("\n[TESTE 2] Extração de defaults via AST")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Cria módulo Python com função que tem defaults
        (tmp_path / "test_module.py").write_text(
            "def process(user_id: str, include_history: bool = False, verbose: bool = True):\n"
            "    return {'user_id': user_id}\n",
            encoding='utf-8',
        )
        
        defaults = _extract_defaults_from_source(tmp_path, "test_module", "process")
        
        assert 'user_id' not in defaults, "[ER] user_id não deveria ter default"
        assert 'include_history' in defaults, "[ER] include_history deveria ter default"
        assert 'verbose' in defaults, "[ER] verbose deveria ter default"
        
        print(f"[OK] Defaults extraídos: {defaults}")
    
    # Teste 3: Validação com parâmetros opcionais (não deve gerar violação)
    print("\n[TESTE 3] Validação com parâmetros opcionais")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Cria estrutura .doxoade/macrothon/outline/
        outline_dir = tmp_path / ".doxoade" / "macrothon" / "outline"
        outline_dir.mkdir(parents=True)
        
        # Cria módulos Python
        (tmp_path / "service.py").write_text(
            "def process(user_id: str, verbose: bool = False):\n"
            "    return {'user_id': user_id}\n",
            encoding='utf-8',
        )
        (tmp_path / "handler.py").write_text(
            "from .service import process\n"
            "def handle(user_id: str):\n"
            "    return process(user_id)\n",  # Não passa 'verbose', mas tem default
            encoding='utf-8',
        )
        
        # Cria outline
        outline = outline_dir / "test_outline.macrothon"
        outline.write_text(
            "MODULE test.service\n"
            "\n"
            "DEF process\n"
            "    CONTRACT user_id: str, verbose: bool\n"
            "    RETURN dict\n"
            "\n"
            "MODULE test.handler\n"
            "\n"
            "DEF handle\n"
            "    CONTRACT user_id: str\n"
            "\n"
            "    CALL_EXTERNAL process\n"
            "        CONTRACT arg0\n",
            encoding='utf-8',
        )
        
        results = _validate_from_outline(outline, tmp_path)
        
        # Não deveria gerar violação porque 'verbose' tem default
        total_violations = sum(len(r['violations']) for r in results)
        assert total_violations == 0, f"[ER] Não deveria gerar violação, gerou {total_violations}"
        
        print("[OK] Parâmetros com default não geram violação")
    
    # Teste 4: Validação com parâmetro obrigatório faltando (deve gerar violação)
    print("\n[TESTE 4] Validação com parâmetro obrigatório faltando")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        outline_dir = tmp_path / ".doxoade" / "macrothon" / "outline"
        outline_dir.mkdir(parents=True)
        
        # Cria módulos Python - 'verbose' NÃO tem default
        (tmp_path / "service.py").write_text(
            "def process(user_id: str, verbose: bool):\n"
            "    return {'user_id': user_id}\n",
            encoding='utf-8',
        )
        (tmp_path / "handler.py").write_text(
            "from .service import process\n"
            "def handle(user_id: str):\n"
            "    return process(user_id)\n",  # Não passa 'verbose'
            encoding='utf-8',
        )
        
        outline = outline_dir / "test_outline.macrothon"
        outline.write_text(
            "MODULE test.service\n"
            "\n"
            "DEF process\n"
            "    CONTRACT user_id: str, verbose: bool\n"
            "    RETURN dict\n"
            "\n"
            "MODULE test.handler\n"
            "\n"
            "DEF handle\n"
            "    CONTRACT user_id: str\n"
            "\n"
            "    CALL_EXTERNAL process\n"
            "        CONTRACT arg0\n",
            encoding='utf-8',
        )
        
        results = _validate_from_outline(outline, tmp_path)
        
        # Deveria gerar violação porque 'verbose' não tem default
        total_violations = sum(len(r['violations']) for r in results)
        assert total_violations > 0, "[ER] Deveria gerar violação para parâmetro obrigatório"
        
        print(f"[OK] Violação detectada: {total_violations}")
    
    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram!")
    print("=" * 70)
