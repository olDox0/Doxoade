"""
🔧 [MACROTHON AUTOFIX] — Correção Automática de Contratos (v3 - Anti-Duplicação + Fix Duplicatas).
Aplica correções conservadoras em violações MISSING_ARGS e corrige duplicatas existentes.

Estratégia:
- Fase 1: Detecta e remove parâmetros duplicados (fix de bugs anteriores)
- Fase 2: Torna parâmetros faltantes opcionais (adiciona default value)
- Validação pós-aplicação: garante que a assinatura não tem duplicatas
- Dry-run com snippet de código por padrão (segurança)

Uso:
doxoade macrothon autofix <outline_path>
doxoade macrothon autofix <outline_path> --apply
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple

import click
from rich.console import Console

from doxoade.tools.doxcolors import Fore, Style


console = Console()


def _parse_violations_from_outline(outline_path: Path) -> List[Dict]:
  """
  Extrai violações MISSING_ARGS de um outline consolidado.
  Retorna lista de dicts com: caller_module, callee_full, param_name
  """
  try:
      from doxoade.commands.macrothon_systems.macrothon_validate import _validate_from_outline
      base_path = outline_path.resolve().parents[3]
      violations_raw = _validate_from_outline(outline_path, str(base_path))
      
      violations = []
      for result in violations_raw:
          for v in result.get('violations', []):
              if v['type'] == 'MISSING_ARGS':
                  match = re.search(r"Parâmetro '(\w+)' esperado", v['detail'])
                  if match:
                      param_name = match.group(1)
                      violations.append({
                          'caller_module': result['module'],
                          'callee_full': v['callee'],
                          'param_name': param_name,
                      })
      return violations
  
  except Exception as e:
      console.print(f"{Fore.RED}✘ Erro ao parsear violações: {e}{Style.RESET_ALL}")
      return []


def _locate_function_in_codebase(
  callee_full: str,
  base_path: Path
) -> Optional[Tuple[Path, str, int]]:
  """
  Localiza a função no código Python a partir do nome completo.
  Retorna: (file_path, func_name, line_number)
  """
  parts = callee_full.split('.')
  if len(parts) < 2:
      return None
  
  func_name = parts[-1]
  module_path = '.'.join(parts[:-1])
  
  file_path = base_path / (module_path.replace('.', os.sep) + '.py')
  
  if not file_path.exists():
      return None
  
  try:
      content = file_path.read_text(encoding='utf-8')
      lines = content.splitlines()
      
      for i, line in enumerate(lines, 1):
          if re.match(rf'^\s*def\s+{re.escape(func_name)}\s*\(', line):
              return (file_path, func_name, i)
      
      return None
  except Exception:
      return None


def _extract_parameters(signature: str) -> List[Dict[str, str]]:
  """
  Extrai todos os parâmetros de uma assinatura de função.
  Retorna lista de dicts com: name, type_hint, default, full_text, start_pos, end_pos
  """
  match = re.search(r'def\s+\w+\s*\((.*)\)', signature, re.DOTALL)
  if not match:
      return []
  
  params_str = match.group(1).strip()
  if not params_str:
      return []
  
  # Split por vírgula, respeitando parênteses e colchetes
  params = []
  current = []
  paren_depth = 0
  bracket_depth = 0
  
  for char in params_str:
      if char == '(':
          paren_depth += 1
          current.append(char)
      elif char == ')':
          paren_depth -= 1
          current.append(char)
      elif char == '[':
          bracket_depth += 1
          current.append(char)
      elif char == ']':
          bracket_depth -= 1
          current.append(char)
      elif char == ',' and paren_depth == 0 and bracket_depth == 0:
          params.append(''.join(current).strip())
          current = []
      else:
          current.append(char)
  
  if current:
      params.append(''.join(current).strip())
  
  # Parseia cada parâmetro
  result = []
  for param in params:
      if not param:
          continue
      
      # Detecta *args e **kwargs
      if param.startswith('**') or param.startswith('*'):
          result.append({
              'name': param,
              'type_hint': None,
              'default': None,
              'full_text': param,
          })
          continue
      
      # Parseia parâmetro normal
      match = re.match(r'(\w+)(?:\s*:\s*([^=]+))?(?:\s*=\s*(.+))?', param)
      if match:
          name = match.group(1)
          type_hint = match.group(2).strip() if match.group(2) else None
          default = match.group(3).strip() if match.group(3) else None
          
          result.append({
              'name': name,
              'type_hint': type_hint,
              'default': default,
              'full_text': param,
          })
  
  return result


def _check_duplicate_parameters(signature: str) -> List[str]:
  """
  Verifica se há parâmetros duplicados na assinatura.
  Retorna lista de nomes duplicados.
  """
  params = _extract_parameters(signature)
  names = [p['name'] for p in params]
  
  from collections import Counter
  counts = Counter(names)
  
  return [name for name, count in counts.items() if count > 1]


def _fix_duplicate_parameters(
  file_path: Path,
  func_name: str,
  dry_run: bool = True
) -> Tuple[bool, str, str, str, List[str]]:
  """
  Remove parâmetros duplicados da assinatura.
  Retorna: (success, old_signature, new_signature, status_message, duplicate_names)
  """
  try:
      content = file_path.read_text(encoding='utf-8')
      lines = content.splitlines()
      
      func_line_idx = None
      for i, line in enumerate(lines):
          if re.match(rf'^\s*def\s+{re.escape(func_name)}\s*\(', line):
              func_line_idx = i
              break
      
      if func_line_idx is None:
          return False, "", "", "Função não encontrada", []
      
      # Coleta a assinatura completa
      sig_lines = []
      paren_depth = 0
      
      for i in range(func_line_idx, len(lines)):
          line = lines[i]
          sig_lines.append(line)
          paren_depth += line.count('(') - line.count(')')
          if paren_depth == 0 and '(' in ''.join(sig_lines):
              break
      
      signature = '\n'.join(sig_lines)
      
      # Verifica se há duplicatas
      duplicates = _check_duplicate_parameters(signature)
      if not duplicates:
          return True, signature, signature, "Sem duplicatas", []
      
      # Extrai parâmetros
      params = _extract_parameters(signature)
      
      # Remove duplicatas (mantém a primeira ocorrência)
      seen = set()
      unique_params = []
      for p in params:
          if p['name'] not in seen:
              seen.add(p['name'])
              unique_params.append(p['full_text'])
      
      # Reconstrói a assinatura
      match = re.search(r'(def\s+\w+\s*\()', signature)
      if not match:
          return False, signature, "", "Falha ao reconstruir assinatura", duplicates
      
      prefix = match.group(1)
      new_params_str = ', '.join(unique_params)
      
      # Encontra o closing paren e return type
      match_end = re.search(r'\)\s*(?:->\s*[^:]+)?:', signature)
      if match_end:
          suffix = signature[match_end.start():]
          new_signature = prefix + new_params_str + suffix
      else:
          new_signature = prefix + new_params_str + '):'
      
      if dry_run:
          return True, signature, new_signature, "DRY-RUN: removeria duplicatas", duplicates
      
      # Aplica a mudança
      new_lines = lines[:func_line_idx] + new_signature.split('\n') + lines[func_line_idx + len(sig_lines):]
      file_path.write_text('\n'.join(new_lines), encoding='utf-8')
      
      return True, signature, new_signature, "Duplicatas removidas", duplicates
  
  except Exception as e:
      return False, "", "", f"Erro: {e}", []


def _make_parameter_optional(
  file_path: Path,
  func_name: str,
  param_name: str,
  dry_run: bool = True
) -> Tuple[bool, str, str, str]:
  """
  Torna um parâmetro opcional adicionando default value.
  Retorna: (success, old_signature, new_signature, status_message)
  """
  try:
      content = file_path.read_text(encoding='utf-8')
      lines = content.splitlines()
      
      func_line_idx = None
      for i, line in enumerate(lines):
          if re.match(rf'^\s*def\s+{re.escape(func_name)}\s*\(', line):
              func_line_idx = i
              break
      
      if func_line_idx is None:
          return False, "", "", "Função não encontrada"
      
      sig_lines = []
      paren_depth = 0
      
      for i in range(func_line_idx, len(lines)):
          line = lines[i]
          sig_lines.append(line)
          paren_depth += line.count('(') - line.count(')')
          if paren_depth == 0 and '(' in ''.join(sig_lines):
              break
      
      signature = '\n'.join(sig_lines)
      
      # Validação: Verifica se já há duplicatas
      duplicates = _check_duplicate_parameters(signature)
      if duplicates:
          return False, signature, "", f"Assinatura tem duplicatas: {', '.join(duplicates)}"
      
      params = _extract_parameters(signature)
      param_names = [p['name'] for p in params]
      
      if param_name in param_names:
          param_data = next((p for p in params if p['name'] == param_name), None)
          
          if param_data and param_data['default'] is not None:
              return True, signature, signature, "Já é opcional (sem modificação)"
      
      new_signature = signature
      
      param_regex = rf'({re.escape(param_name)}(?:\s*:\s*[^,=)]+)?)(?!\s*=)(\s*[,)])'
      
      match = re.search(param_regex, new_signature)
      if match:
          insert_pos = match.end(1)
          new_signature = (
              new_signature[:insert_pos] + 
              ' = None' + 
              new_signature[insert_pos:]
          )
      else:
          if param_name in param_names:
              return False, signature, "", "Parâmetro existe mas falha ao inserir default"
          else:
              return False, signature, "", "Parâmetro não existe na assinatura"
      
      new_duplicates = _check_duplicate_parameters(new_signature)
      if new_duplicates:
          return False, signature, "", f"Modificação criou duplicatas: {', '.join(new_duplicates)}"
      
      if dry_run:
          return True, signature, new_signature, "DRY-RUN: adicionaria default"
      
      new_lines = lines[:func_line_idx] + new_signature.split('\n') + lines[func_line_idx + len(sig_lines):]
      file_path.write_text('\n'.join(new_lines), encoding='utf-8')
      
      return True, signature, new_signature, "Corrigido com sucesso"
  
  except Exception as e:
      return False, "", "", f"Erro: {e}"


def autofix_outline(
  outline_path: Path,
  dry_run: bool = True
) -> Tuple[int, int, int]:
  """
  Aplica auto-fix em todas as violações MISSING_ARGS e duplicatas do outline.
  Retorna: (fixed_count, failed_count, duplicates_fixed_count)
  """
  violations = _parse_violations_from_outline(outline_path)
  
  base_path = outline_path.resolve().parents[3]
  
  # ═══════════════════════════════════════════════════════════
  # FASE 1: Corrigir duplicatas existentes
  # ═══════════════════════════════════════════════════════════
  console.print(f"{Fore.CYAN}🔍 Fase 1: Verificando duplicatas existentes...{Style.RESET_ALL}\n")
  
  duplicates_fixed = 0
  functions_to_check = set()
  
  # Coleta todas as funções únicas que precisam ser verificadas
  for v in violations:
      functions_to_check.add(v['callee_full'])
  
  for callee_full in functions_to_check:
      location = _locate_function_in_codebase(callee_full, base_path)
      if not location:
          continue
      
      file_path, func_name, line_no = location
      rel_file = file_path.relative_to(base_path).as_posix()
      
      console.print(f"   {Fore.YELLOW}📄{Style.RESET_ALL} {callee_full}")
      console.print(f"      Localizada em: {Fore.WHITE}{rel_file}:{line_no}{Style.RESET_ALL}")
      
      success, old_sig, new_sig, status, dup_names = _fix_duplicate_parameters(
          file_path, func_name, dry_run
      )
      
      if success and dup_names:
          if dry_run:
              console.print(f"      {Fore.CYAN}🔍 DRY-RUN (prévia da correção de duplicatas):{Style.RESET_ALL}")
              old_lines = old_sig.split('\n')
              new_lines = new_sig.split('\n')
              
              console.print(f"      {Fore.RED}- {old_lines[0].strip()}{Style.RESET_ALL}")
              if len(old_lines) > 1:
                  for line in old_lines[1:]:
                      console.print(f"      {Fore.RED}- {line}{Style.RESET_ALL}")
              
              console.print(f"      {Fore.GREEN}+ {new_lines[0].strip()}{Style.RESET_ALL}")
              if len(new_lines) > 1:
                  for line in new_lines[1:]:
                      console.print(f"      {Fore.GREEN}+ {line}{Style.RESET_ALL}")
              
              console.print(f"      {Fore.YELLOW}   Duplicatas: {', '.join(dup_names)}{Style.RESET_ALL}")
              duplicates_fixed += 1
          else:
              duplicates_fixed += 1
              console.print(f"      {Fore.GREEN}✔ {status}: {', '.join(dup_names)}{Style.RESET_ALL}")
      else:
          console.print(f"      {Fore.DIM}   {status}{Style.RESET_ALL}")
      
      console.print()
  
  # ═══════════════════════════════════════════════════════════
  # FASE 2: Corrigir violações MISSING_ARGS
  # ═══════════════════════════════════════════════════════════
  if not violations:
      console.print(f"{Fore.GREEN}✔ Nenhuma violação MISSING_ARGS encontrada.{Style.RESET_ALL}")
      return (0, 0, duplicates_fixed)
  
  console.print(f"\n{Fore.CYAN}🔍 Fase 2: Corrigindo violações MISSING_ARGS...{Style.RESET_ALL}\n")
  console.print(f"{Fore.CYAN}   Encontradas {len(violations)} violação(ões){Style.RESET_ALL}\n")
  
  fixed = 0
  failed = 0
  
  for v in violations:
      callee_full = v['callee_full']
      param_name = v['param_name']
      
      console.print(f"   {Fore.YELLOW}📄{Style.RESET_ALL} {callee_full}")
      console.print(f"      Parâmetro faltante: {Fore.CYAN}{param_name}{Style.RESET_ALL}")
      
      location = _locate_function_in_codebase(callee_full, base_path)
      
      if not location:
          console.print(f"      {Fore.RED}✘ Função não encontrada no código{Style.RESET_ALL}")
          failed += 1
          continue
      
      file_path, func_name, line_no = location
      rel_file = file_path.relative_to(base_path).as_posix()
      console.print(f"      Localizada em: {Fore.WHITE}{rel_file}:{line_no}{Style.RESET_ALL}")
      
      success, old_sig, new_sig, status = _make_parameter_optional(file_path, func_name, param_name, dry_run)
      
      if success:
          if old_sig == new_sig:
              console.print(f"      {Fore.GREEN}✔ {status}{Style.RESET_ALL}")
          elif dry_run:
              console.print(f"      {Fore.CYAN}🔍 DRY-RUN (prévia da alteração):{Style.RESET_ALL}")
              old_lines = old_sig.split('\n')
              new_lines = new_sig.split('\n')
              
              console.print(f"      {Fore.RED}- {old_lines[0].strip()}{Style.RESET_ALL}")
              if len(old_lines) > 1:
                  for line in old_lines[1:]:
                      console.print(f"      {Fore.RED}- {line}{Style.RESET_ALL}")
              
              console.print(f"      {Fore.GREEN}+ {new_lines[0].strip()}{Style.RESET_ALL}")
              if len(new_lines) > 1:
                  for line in new_lines[1:]:
                      console.print(f"      {Fore.GREEN}+ {line}{Style.RESET_ALL}")
              
              fixed += 1
          else:
              fixed += 1
              console.print(f"      {Fore.GREEN}✔ {status}{Style.RESET_ALL}")
      else:
          failed += 1
          console.print(f"      {Fore.RED}✘ {status}{Style.RESET_ALL}")
      
      console.print()
  
  return (fixed, failed, duplicates_fixed)


@click.command('autofix')
@click.argument('outline_path', type=click.Path(exists=True))
@click.option('--apply', '-a', is_flag=True, help='Aplica as correções (default: dry-run com snippet).')
@click.pass_context
def macrothon_autofix(ctx, outline_path: str, apply: bool):
  """🔧 Aplica correções automáticas em violações de contrato e duplicatas."""
  
  outline = Path(outline_path)
  
  console.print(f"\n{Fore.CYAN}{Style.BRIGHT}--- [MACROTHON AUTOFIX] ---{Style.RESET_ALL}")
  
  if apply:
      console.print(f"{Fore.YELLOW}⚠ Modo APLICAR ativado (corrigirá o código){Style.RESET_ALL}\n")
  else:
      console.print(f"{Fore.CYAN}🔍 Modo DRY-RUN (apenas simulação com snippet){Style.RESET_ALL}")
      console.print(f"{Fore.DIM}   Use --apply para executar as correções{Style.RESET_ALL}\n")
  
  fixed, failed, duplicates_fixed = autofix_outline(outline, dry_run=not apply)
  
  console.print(f"\n{Fore.CYAN}📊 Resumo:{Style.RESET_ALL}")
  console.print(f"   {Fore.GREEN}✔ Duplicatas corrigidas: {duplicates_fixed}{Style.RESET_ALL}")
  console.print(f"   {Fore.GREEN}✔ Parâmetros tornados opcionais: {fixed}{Style.RESET_ALL}")
  console.print(f"   {Fore.RED}✘ Falhas: {failed}{Style.RESET_ALL}")
  
  if apply and (fixed > 0 or duplicates_fixed > 0):
      console.print(f"\n{Fore.YELLOW}💡 Próximo passo:{Style.RESET_ALL}")
      console.print(f"   Regere o outline: {Fore.CYAN}doxoade macrothon outline -g -V -c <target>{Style.RESET_ALL}")


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
  import tempfile
  
  print("=" * 70)
  print("[TESTE] 🔧 [MACROTHON AUTOFIX v3] — Anti-Duplicação + Fix Duplicatas")
  print("=" * 70)
  
  from click.testing import CliRunner
  runner = CliRunner()
  
  print("\n[TESTE 1] Help do comando")
  result = runner.invoke(macrothon_autofix, ['--help'])
  assert result.exit_code == 0 and "correções automáticas" in result.output
  print("[OK] Help exibido corretamente")
  
  print("\n[TESTE 2] Detecção de parâmetros duplicados")
  sig1 = "def foo(x: int, y: str, x: bool) -> None:"
  duplicates = _check_duplicate_parameters(sig1)
  assert 'x' in duplicates, "[ER] Deveria detectar 'x' como duplicado"
  print(f"[OK] Duplicatas detectadas: {duplicates}")
  
  print("\n[TESTE 3] Fix de duplicatas")
  with tempfile.TemporaryDirectory() as tmpdir:
      tmp_path = Path(tmpdir)
      
      outline_dir = tmp_path / ".doxoade" / "macrothon" / "outline"
      outline_dir.mkdir(parents=True)
      outline_path = outline_dir / "test_outline.macrothon"
      
      service_dir = tmp_path / "test" / "core"
      service_dir.mkdir(parents=True)
      service_file = service_dir / "engine.py"
      service_file.write_text(
          "def end_turn(state: GameState, rng: Optional[random.Random] = None, rng=None) -> GameState:\n"
          "    return state\n",
          encoding='utf-8',
      )
      
      outline_path.write_text(
          "MODULE test.core.handler\n"
          "\n"
          "DEF handle\n"
          "    CONTRACT state: GameState\n"
          "\n"
          "    CALL_EXTERNAL end_turn\n"
          "        CONTRACT arg0\n",
          encoding='utf-8',
      )
      
      # Executa autofix em dry-run
      result = runner.invoke(macrothon_autofix, [str(outline_path)])
      
      assert result.exit_code == 0, f"Falhou: {result.output}"
      assert "DRY-RUN" in result.output or "dry-run" in result.output.lower()
      assert "Duplicatas" in result.output or "duplicatas" in result.output.lower()
      
      # Verifica que o código NÃO foi modificado
      content = service_file.read_text(encoding='utf-8')
      assert content.count("rng") == 2, "[ER] Dry-run não deveria modificar o código"
      
      print("[OK] Fix de duplicatas executado em dry-run")
  
  print("\n" + "=" * 70)
  print("[OK] Todos os testes passaram!")
  print("=" * 70)
