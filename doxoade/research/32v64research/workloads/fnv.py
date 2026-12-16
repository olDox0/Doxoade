MASK64 = 0xFFFFFFFFFFFFFFFF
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
