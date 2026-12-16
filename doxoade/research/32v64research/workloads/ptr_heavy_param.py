import sys
from fnv import checksum_from_int

N_PASSES = 10

def main():
    if len(sys.argv) < 2:
        print("uso: python ptr_heavy_param.py <M_NOS>", file=sys.stderr)
        return 1
    m_nos = int(sys.argv[1])
    if m_nos <= 0:
        print("M_NOS invalido", file=sys.stderr)
        return 1

    valor = [0] * m_nos
    prox  = [-1] * m_nos
    head  = -1

    for i in range(m_nos):
        valor[i] = i
        prox[i]  = head
        head     = i

    soma = 0
    for _ in range(N_PASSES):
        n = head
        while n != -1:
            soma += valor[n]
            n = prox[n]

    cs = checksum_from_int(soma)
    print(f"checksum=0x{cs:016x}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
