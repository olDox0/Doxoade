# doxoade/commands/ask_systems/ask_cmd.py
"""
Interface CLI para o Sistema de Perguntas (Ask).
Permite ao desenvolvedor buscar comandos usando linguagem natural.

Exemplo:
  doxoade ask "como verificar integridade de arquivo"
  doxoade ask "comando para limpar cache"
"""
import sys
import click
from pathlib import Path

project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.tools.doxcolors import Fore, Style
from .ask_engine import AskEngine

@click.group("ask", help="🧠 Assistente de Descoberta de Comandos (NLP)")
def ask_group():
    pass

@ask_group.command("search", help="Busca comandos baseados em descrição em linguagem natural.")
@click.argument("query", type=str, required=True)
@click.option("--top", "-k", default=3, help="Número de sugestões (padrão: 3)")
def cmd_ask_search(query: str, top: int):
    """Executa a busca semântica."""
    click.echo(f"\n{Fore.CYAN}🔍 Buscando por:{Style.RESET_ALL} '{query}'\n")
    
    try:
        engine = AskEngine()
        results = engine.search(query, top_k=top)
        
        if not results:
            click.echo(f"{Fore.YELLOW}⚠️ Nenhum comando encontrado com alta relevância.{Style.RESET_ALL}")
            click.echo(f"{Style.DIM}Dica: Tente usar palavras-chave como 'verificar', 'limpar', 'git', 'build'.{Style.RESET_ALL}")
            click.echo(f"{Style.DIM}Alternativa: Use 'doxoade --help' para ver a lista completa.{Style.RESET_ALL}\n")
            return

        click.echo(f"{Fore.GREEN}✅ Sugestões encontradas:{Style.RESET_ALL}\n")
        
        for i, (doc, score) in enumerate(results, 1):
            confidence = "🟢 Alta" if score > 0.4 else "🟡 Média" if score > 0.25 else "🟠 Baixa"
            
            click.echo(f"{Fore.MAGENTA}{i}. {doc['name']}{Style.RESET_ALL} {Style.DIM}(Confiança: {confidence}, Score: {score:.2f}){Style.RESET_ALL}")
            click.echo(f"   {Fore.WHITE}{doc['desc']}{Style.RESET_ALL}")
            click.echo(f"   {Style.DIM}Rota: {doc['route']}{Style.RESET_ALL}")
            
            # Dica de uso
            click.echo(f"   {Fore.CYAN}💡 Use:{Style.RESET_ALL} `doxoade {doc['name']} --help` para ver detalhes.\n")
            
    except Exception as e:
        click.echo(f"{Fore.RED}❌ Erro ao processar a pergunta: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()

# Alias para facilitar: 'doxoade ask "pergunta"' funciona direto se chamarmos o search como default
# Mas o Click group requer um subcomando. Podemos fazer um truque ou deixar como 'doxoade ask search "..."'.
# Para UX melhor, vamos criar um comando padrão que intercepta.

@ask_group.command("help", hidden=True)
def cmd_ask_help():
    click.echo("Use: doxoade ask search \"sua pergunta aqui\"")

if __name__ == "__main__":
    ask_group()
