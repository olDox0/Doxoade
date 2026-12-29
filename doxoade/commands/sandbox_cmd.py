# -*- coding: utf-8 -*-
"""COCONUT — Interface de gerenciamento do sandbox."""

import click

@click.group("coconut")
#@click.group("sandbox")
def sandbox_group():
    """Gerenciamento do sandbox Coconut."""
    pass


@sandbox_group.command("status")
def sandbox_status():
    """Consulta o estado operacional do Coconut."""
    click.echo("[COCONUT] Gerenciamento ainda não conectado.")


@sandbox_group.command("doctor")
def sandbox_doctor():
    """Diagnóstico do ambiente Coconut."""
    click.echo("[COCONUT] Diagnóstico ainda não implementado.")
