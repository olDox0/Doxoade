import sys

M_NOS    = 100_000
N_PASSES = 10
MASK64   = 0xFFFFFFFFFFFFFFFF
FNV_OFFSET = 0xcbf29ce484222325
FNV_PRIME  = 0x100000001b3

def fnv1a_64(data: bytes) -> int:
    h = FNV_OFFSET
    for b in data:
        h ^= b
        h = (h * FNV_PRIME) & MASK64
    return h

def checksum_from_int(v: int) -> int:
    return fnv1a_64((v & MASK64).to_bytes(8, "little"))

def main():
    # arrays paralelos: valor[i] e prox[i] (índice do nó anterior, -1 = fim)
    valor = [0] * M_NOS
    prox  = [-1] * M_NOS
    head  = -1
    for i in range(M_NOS):
        valor[i] = i
        prox[i]  = head   # aponta para o anterior (ou -1)
        head     = i      # novo head é o atual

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
