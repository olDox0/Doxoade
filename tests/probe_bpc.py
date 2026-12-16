# probe_bpc.py  —  Horus do BPC1: quanto o container ainda comprime? (só leitura)
# Uso:  python probe_bpc.py .doxoade\backups\backup_XXXX.tar.gz
import sys, os, tarfile, zlib, lzma
from collections import defaultdict
try:
    import zstandard as zstd
    HAS_ZSTD = True
except Exception:
    HAS_ZSTD = False

path = sys.argv[1]
raw = open(path, "rb").read()
print(f"container        : {len(raw)/1024/1024:7.2f} MB  ({path})")

# PILAR 1 — o container JÁ comprimido ainda comprime? (lzma-9 = teto prático)
lz = lzma.compress(raw, preset=9)
print(f"  recomprim.lzma9: {len(lz)/1024/1024:7.2f} MB  "
      f"ratio {len(lz)/len(raw)*100:6.2f}%  "
      f"-> {'NADA a ganhar (entropia alta): pilar 1 MORRE' if len(lz)/len(raw) > 0.985 else 'há headroom (inesperado!)'}")

# PILARES 2/3 — por extensão, quão comprimível é o CONTEÚDO cru (teto vs. o gzip do tar)
cru = comp_z = comp_lz = 0
by_ext = defaultdict(lambda: [0, 0, 0])   # ext -> [cru, lzma, zstd]
cctx = zstd.ZstdCompressor(level=9) if HAS_ZSTD else None
with tarfile.open(path, "r:gz") as tar:
    for m in tar:
        if not m.isfile():
            continue
        f = tar.extractfile(m)
        if not f:
            continue
        data = f.read()
        ext = os.path.splitext(m.name)[1].lower() or "<none>"
        l = lzma.compress(data, preset=6)
        z = cctx.compress(data) if cctx else l
        cru += len(data); comp_lz += len(l); comp_z += len(z)
        e = by_ext[ext]; e[0] += len(data); e[1] += len(l); e[2] += len(z)

print(f"\nconteúdo cru total: {cru/1024/1024:7.2f} MB")
print(f"  teto lzma-6     : {comp_lz/1024/1024:7.2f} MB  ({comp_lz/cru*100:5.1f}%)")
if HAS_ZSTD:
    print(f"  zstd-9 sem dict : {comp_z/1024/1024:7.2f} MB  ({comp_z/cru*100:5.1f}%)  "
          f"<- o que o Thoth MELHORA com .zdict")
print(f"\npor extensão (cru -> lzma%, zstd%):  headroom = onde o dict/delta vale")
for ext, (c, l, z) in sorted(by_ext.items(), key=lambda kv: -kv[1][0])[:12]:
    zs = f"{z/c*100:5.1f}%" if HAS_ZSTD else "  n/a "
    print(f"  {ext:<8} {c/1024:9.1f} KB -> lzma {l/c*100:5.1f}%  zstd {zs}")