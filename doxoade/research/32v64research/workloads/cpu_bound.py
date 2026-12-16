# doxoade/research/32v64research/workloads/cpu_bound.py
import sys
from fnv import checksum_from_int

N_ITER = 10_000_000
SEED   = 0xDEADBEEF
MASK63 = 0x7FFFFFFFFFFFFFFF

def main():
    acc = SEED
    for i in range(N_ITER):
        acc = (acc + i * 7 + 3) & MASK63
    cs = checksum_from_int(acc)
    print(f"checksum=0x{cs:016x}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
