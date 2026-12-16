# doxoade/research/32v64research/workloads/mem_bound.py
import sys
import array
from fnv import checksum_from_int

TAM = 1_000_000
N_PASSES = 10

def main():
    arr = array.array("i", [0] * TAM)
    for i in range(TAM):
        arr[i] = (i * 2654435761) & 0x7FFFFFFF
        
    soma = 0
    for _ in range(N_PASSES):
        soma += sum(arr)
        
    cs = checksum_from_int(soma)
    print(f"checksum=0x{cs:016x}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
