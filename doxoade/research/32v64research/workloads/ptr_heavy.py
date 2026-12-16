# doxoade/research/32v64research/workloads/ptr_heavy.py
import sys
from fnv import checksum_from_int

M_NOS    = 100_000
N_PASSES = 10

def main():
    valor = [0] * M_NOS
    prox  = [-1] * M_NOS
    head  = -1
    
    for i in range(M_NOS):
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
