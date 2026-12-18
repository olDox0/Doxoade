import sys
import array
from fnv import checksum_from_int

WINDOW = 1024

def main():
    if len(sys.argv) < 3:
        print("uso: python streaming.py <TAM> <TIPO> (32, 16, 8)", file=sys.stderr)
        return 1
    tam = int(sys.argv[1])
    tipo = int(sys.argv[2])
    if tam <= 0 or tipo not in (32, 16, 8):
        print("parametros invalidos", file=sys.stderr)
        return 1

    n_janelas = tam // WINDOW
    soma_total = 0

    if tipo == 32:
        arr = array.array("i", [0] * tam)
        for i in range(tam):
            arr[i] = (i * 2654435761) & 0x7FFFFFFF
    elif tipo == 16:
        # array('h') = signed short (2 bytes)
        arr = array.array("h", [0] * tam)
        for i in range(tam):
            arr[i] = (i * 2654435761) & 0x7FFF
    else:
        # array('b') = signed char (1 byte)
        arr = array.array("b", [0] * tam)
        for i in range(tam):
            arr[i] = (i * 2654435761) & 0x7F

    for w in range(n_janelas):
        s = 0
        for i in range(WINDOW):
            s += arr[w * WINDOW + i]
        soma_total += s

    cs = checksum_from_int(soma_total)
    print(f"checksum=0x{cs:016x}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
