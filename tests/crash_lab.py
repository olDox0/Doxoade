# -*- coding: utf-8 -*-
import ctypes
import time

def marco_seguro_alfa():
    print("[VULCAN] Marco 1: Sistema operando normalmente.")
    time.sleep(0.5)

def marco_seguro_beta():
    print("[VULCAN] Marco 2: Preparando para entrar no abismo...")
    time.sleep(0.5)

def provocar_incidente_real():
    """Força um estouro de hardware que a Sotéria deve capturar."""
    print("\n[VULCAN] Invocando VIOLAÇÃO DE HARDWARE (SegFault)...")
    # Tenta escrever o valor 1 no endereço 0. 
    # Isso é fatal e o sinal ignora o interpretador Python.
    ctypes.memset(0, 1, 1) 

if __name__ == "__main__":
    marco_seguro_alfa()
    marco_seguro_beta()
    provocar_incidente_real()