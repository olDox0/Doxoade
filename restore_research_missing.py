
from pathlib import Path
import hashlib
import os
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent

SRC = ROOT.parent / "research-recovery-staging" / "doxoade" / "research"
DST = ROOT / "doxoade" / "research"


def sha256(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.digest()


def main():
    if not SRC.is_dir():
        raise FileNotFoundError(f"Staging nao encontrado: {SRC}")

    DST.mkdir(parents=True, exist_ok=True)

    copied = 0
    identical = 0
    conflicts = []

    for source in sorted(SRC.rglob("*")):
        if not source.is_file():
            continue

        relative = source.relative_to(SRC)
        target = DST / relative

        # Nunca sobrescrever arquivos existentes.
        if target.exists() or target.is_symlink():
            if target.is_file() and sha256(source) == sha256(target):
                identical += 1
            else:
                conflicts.append(str(relative))
            continue

        target.parent.mkdir(parents=True, exist_ok=True)

        # Copiar para temporario, verificar e somente entao instalar.
        fd, temp_name = tempfile.mkstemp(
            prefix=target.name + ".",
            suffix=".recovery-tmp",
            dir=target.parent,
        )
        os.close(fd)

        temp = Path(temp_name)

        try:
            shutil.copy2(source, temp)

            if temp.stat().st_size != source.stat().st_size:
                raise RuntimeError(f"Tamanho divergente: {relative}")

            if sha256(source) != sha256(temp):
                raise RuntimeError(f"SHA-256 divergente: {relative}")

            # No Windows, rename nao substitui destino existente.
            temp.rename(target)
            copied += 1

        finally:
            temp.unlink(missing_ok=True)

    print("\n=== RECUPERACAO CONCLUIDA ===")
    print("Copiados e verificados:", copied)
    print("Ja existentes e identicos:", identical)
    print("Conflitos preservados:", len(conflicts))

    if conflicts:
        print("\n=== CONFLITOS ===")
        for item in conflicts:
            print(item)


if __name__ == "__main__":
    main()
