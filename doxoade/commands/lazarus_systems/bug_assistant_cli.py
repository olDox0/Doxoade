# doxoade/commands/lazarus_systems/bug_assistant_cli.py
"""
CLI para o Lázaro Bug Assistant v3.2.

Comandos:
- diagnose: Diagnostica um erro manualmente
- ask: Diagnostica + sugere comandos (integração com Ask Engine)
- stats: Mostra estatísticas do sistema
- test: Executa auto-testes
"""

import click
import sys
import time
import json
from pathlib import Path

project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.commands.lazarus_systems.bug_assistant import LazaroBugAssistant
from doxoade.tools.doxcolors import Fore, Style


@click.group("bug-assistant", help="🩺 Assistente de Bugs Híbrido (4 camadas)")
def bug_assistant_cli():
    pass


@bug_assistant_cli.command("diagnose", help="Diagnostica um erro manualmente")
@click.argument("error_msg")
@click.option("--type", "-t", default="UNKNOWN", help="Tipo do erro (ex: ModuleNotFoundError)")
def cmd_diagnose(error_msg: str, type: str):
    """Diagnostica um erro usando as 4 camadas híbridas."""
    click.echo(f"\n{Fore.CYAN}🔍 Diagnosticando erro...{Style.RESET_ALL}")
    click.echo(f"  Mensagem: {error_msg}")
    click.echo(f"  Tipo: {type}\n")
    
    t0 = time.perf_counter()
    assistant = LazaroBugAssistant()
    assistant.initialize()
    
    result = assistant.diagnose(error_msg, type)
    elapsed = (time.perf_counter() - t0) * 1000
    
    click.echo(f"{Fore.GREEN}📋 Resultado do Diagnóstico:{Style.RESET_ALL}")
    click.echo(f"  {'=' * 60}")
    click.echo(f"  {Fore.YELLOW}Categoria:{Style.RESET_ALL}    {result.category}")
    click.echo(f"  {Fore.YELLOW}Confiança:{Style.RESET_ALL}    {result.confidence:.2f}")
    click.echo(f"  {Fore.YELLOW}Fonte:{Style.RESET_ALL}        {result.source}")
    click.echo(f"  {Fore.YELLOW}Diagnóstico:{Style.RESET_ALL}  {result.diagnosis}")
    click.echo(f"  {Fore.YELLOW}Sugestão:{Style.RESET_ALL}     {result.suggestion}")
    
    if result.snippet:
        click.echo(f"\n  {Fore.CYAN}💡 Snippet de Correção:{Style.RESET_ALL}")
        click.echo(f"  {'-' * 60}")
        for line in result.snippet.split('\n')[:10]:
            click.echo(f"    {line}")
        if len(result.snippet.split('\n')) > 10:
            click.echo(f"    {Style.DIM}... (snippet truncado){Style.RESET_ALL}")
    
    if result.project_context:
        click.echo(f"\n  {Fore.MAGENTA}📦 Contexto do Projeto:{Style.RESET_ALL}")
        click.echo(f"    {result.project_context}")
    
    if result.related_commands:
        click.echo(f"\n  {Fore.MAGENTA}🛠️ Comandos Sugeridos (ranqueados por frequência):{Style.RESET_ALL}")
        for i, cmd in enumerate(result.related_commands, 1):
            click.echo(f"    {i}. doxoade {cmd}")
    
    click.echo(f"\n  {Style.DIM}Tempo de diagnóstico: {elapsed:.2f}ms{Style.RESET_ALL}")
    click.echo(f"  {'=' * 60}\n")


@bug_assistant_cli.command("ask", help="Diagnostica erro + sugere comandos (Ask Engine expandido)")
@click.argument("query")
@click.option("--top", "-k", default=3, help="Número de comandos sugeridos")
def cmd_ask(query: str, top: int):
    """
    Diagnóstico inteligente com sugestão de comandos.
    
    Exemplo:
        doxoade bug-assistant ask "ModuleNotFoundError: No module named 'requests'"
        doxoade bug-assistant ask "erro de sintaxe na linha 10"
    """
    click.echo(f"\n{Fore.CYAN}🔍 Buscando solução para: '{query}'{Style.RESET_ALL}\n")
    
    t0 = time.perf_counter()
    assistant = LazaroBugAssistant()
    assistant.initialize()
    
    # Tenta extrair tipo de erro da query
    error_type = 'UNKNOWN'
    error_patterns = [
        r'(ModuleNotFoundError|ImportError|KeyError|AttributeError|IndexError|'
        r'SyntaxError|IndentationError|FileNotFoundError|PermissionError|'
        r'ZeroDivisionError|TypeError|ValueError|NameError)',
    ]
    for pattern in error_patterns:
        match = re.search(pattern, query)
        if match:
            error_type = match.group(1)
            break
    
    result = assistant.diagnose(query, error_type)
    elapsed = (time.perf_counter() - t0) * 1000
    
    # Output formatado
    click.echo(f"{Fore.GREEN}📋 Diagnóstico:{Style.RESET_ALL}")
    click.echo(f"  {Fore.YELLOW}Categoria:{Style.RESET_ALL}    {result.category}")
    click.echo(f"  {Fore.YELLOW}Confiança:{Style.RESET_ALL}    {result.confidence:.2f}")
    click.echo(f"  {Fore.YELLOW}Fonte:{Style.RESET_ALL}        {result.source}")
    click.echo(f"  {Fore.YELLOW}Diagnóstico:{Style.RESET_ALL}  {result.diagnosis}")
    click.echo(f"  {Fore.YELLOW}Sugestão:{Style.RESET_ALL}     {result.suggestion}")
    
    if result.snippet:
        click.echo(f"\n  {Fore.CYAN}💡 Snippet de Correção:{Style.RESET_ALL}")
        click.echo(f"  {'-' * 60}")
        for line in result.snippet.split('\n')[:10]:
            click.echo(f"    {line}")
        if len(result.snippet.split('\n')) > 10:
            click.echo(f"    {Style.DIM}... (snippet truncado){Style.RESET_ALL}")
    
    if result.related_commands:
        click.echo(f"\n  {Fore.MAGENTA}🛠️ Comandos Sugeridos (top {top}):{Style.RESET_ALL}")
        for i, cmd in enumerate(result.related_commands[:top], 1):
            click.echo(f"    {i}. doxoade {cmd}")
    
    click.echo(f"\n  {Style.DIM}Tempo: {elapsed:.2f}ms{Style.RESET_ALL}\n")


@bug_assistant_cli.command("stats", help="Mostra estatísticas do sistema")
def cmd_stats():
    """Mostra estatísticas do Lázaro Bug Assistant."""
    click.echo(f"\n{Fore.CYAN}📊 Estatísticas do Lázaro Bug Assistant v3.2{Style.RESET_ALL}")
    click.echo(f"  {'=' * 60}")
    
    assistant = LazaroBugAssistant()
    assistant.initialize()
    stats = assistant.get_stats()
    
    click.echo(f"  {Fore.YELLOW}Inicializado:{Style.RESET_ALL}           {stats['is_initialized']}")
    click.echo(f"  {Fore.YELLOW}Banco de Dados:{Style.RESET_ALL}         {stats['db_path']}")
    click.echo(f"  {Fore.YELLOW}Cache Dir:{Style.RESET_ALL}              {stats['cache_dir']}")
    click.echo(f"  {Fore.YELLOW}Regras Hardcoded:{Style.RESET_ALL}       {stats['rules_count']}")
    click.echo(f"  {Fore.YELLOW}MNB Treinado:{Style.RESET_ALL}           {stats['mnb_trained']}")
    click.echo(f"  {Fore.YELLOW}BugsinPy Carregado:{Style.RESET_ALL}     {stats['bugsnpy_loaded']} ({stats['bugsnpy_count']} bugs)")
    click.echo(f"  {Fore.YELLOW}Ask Engine:{Style.RESET_ALL}             {stats['ask_engine_initialized']}")
    click.echo(f"  {Fore.YELLOW}Command Ranker:{Style.RESET_ALL}         {stats['command_ranker_loaded']} ({stats['command_freq_count']} comandos)")
    
    if stats['lexicon_stats']:
        lex = stats['lexicon_stats']
        click.echo(f"\n  {Fore.CYAN}Knowledge Lexicon:{Style.RESET_ALL}")
        click.echo(f"    Mensagens: {lex['total_messages']}")
        click.echo(f"    Categorias: {lex['total_categories']}")
        click.echo(f"    Snippets: {lex['messages_with_snippet']}/{lex['total_messages']} ({lex['snippet_coverage']:.1f}%)")
        
        click.echo(f"\n  {Fore.MAGENTA}Distribuição de Categorias (Top 10):{Style.RESET_ALL}")
        sorted_cats = sorted(lex['category_distribution'].items(), key=lambda x: x[1], reverse=True)[:10]
        for cat, count in sorted_cats:
            bar = '█' * int(count / max(lex['category_distribution'].values()) * 30)
            click.echo(f"    {cat:<20} {count:>5} {bar}")
    
    click.echo(f"  {'=' * 60}\n")


@bug_assistant_cli.command("test", help="Executa auto-testes")
def cmd_test():
    """Executa auto-testes do Lázaro Bug Assistant."""
    click.echo(f"\n{Fore.CYAN}🧪 Executando auto-testes...{Style.RESET_ALL}\n")
    
    from doxoade.commands.lazarus_systems.bug_assistant import test_bug_assistant
    
    try:
        test_bug_assistant()
        click.echo(f"\n{Fore.GREEN}✅ Todos os auto-testes passaram{Style.RESET_ALL}\n")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}❌ Teste falhou: {e}{Style.RESET_ALL}\n")
        sys.exit(1)


# Import necessário para o comando 'ask'
import re

if __name__ == "__main__":
    bug_assistant_cli()
