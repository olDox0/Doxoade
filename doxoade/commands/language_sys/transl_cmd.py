# -*- coding: utf-8 -*-
# doxoade/commands/language_sys/transl_cmd.py
"""
Comando 'doxoade transl' — tradução léxica EN→PT.
Registrado em cli.py: 'transl': 'doxoade.commands.language_sys.transl_cmd:transl_command'
"""
import click
from doxoade.tools.doxcolors import Fore, Style
from .translator import translate_sentence


@click.command("transl")
@click.argument("text", nargs=-1, required=True)
@click.option("--src", "-s", default="en", help="Idioma de origem (default: en)")
@click.option("--dst", "-d", default="pt", help="Idioma de destino (default: pt)")
@click.option("--verbose", "-v", is_flag=True, help="Mostra tokens e origem")
def transl_command(text, src, dst, verbose):
    """
    Tradução léxica de uma frase (EN→PT por padrão).

    Exemplo:
        doxoade transl "joe walk to your mother house"
    """
    sentence = " ".join(text)
    result = translate_sentence(sentence, src_lang=src, dst_lang=dst)
    click.echo(result["translated"])
    if verbose:
        click.echo(f"{Fore.LIGHTBLACK_EX}--- {result['note']}{Fore.RESET}")
        for t in result["tokens"]:
            color = Fore.GREEN if t["source"] == "direct" else (
                Fore.YELLOW if t["source"] == "via_synonym" else Fore.LIGHTBLACK_EX)
            click.echo(f"  {t['token']!r} -> {color}{t['translation']!r}{Fore.RESET} "
                       f"({t['source']})")
