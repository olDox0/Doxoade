# tests/debug_canary.py
def processar_calculo(a, b):
    # Vamos monitorar 'x'
    x = a * 10
    print(f"[*] Calculando: {x} / {b}")
    return x / b

if __name__ == "__main__":
    val = processar_calculo(100, 2) # Vai disparar ZeroDivisionError
    print(val)