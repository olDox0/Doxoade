
from pathlib import Path
import hashlib
import subprocess

ROOT = Path(__file__).resolve().parent
TARGET = "rescue/amaranth-full-7619"
REPORT = ROOT.parent / "merge-blocker-audit.txt"


def git(args):
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout


def git_blob_hash(path):
    size = path.stat().st_size
    digest = hashlib.sha1()
    digest.update(f"blob {size}\0".encode())

    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


def main():
    tree = git([
        "ls-tree", "-r", "-z", "--full-tree", TARGET
    ])

    blobs = {}
    gitlinks = {}

    for entry in tree.split(b"\0"):
        if not entry:
            continue

        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = metadata.decode().split()
        path = raw_path.decode("utf-8", errors="surrogateescape")

        if kind == "blob":
            blobs[path] = oid
        elif mode == "160000":
            gitlinks[path] = oid

    untracked = git([
        "ls-files", "--others", "-z"
    ]).split(b"\0")

    exact = []
    different = []
    directories = []
    checked = 0

    for raw_path in untracked:
        if not raw_path:
            continue

        rel = raw_path.decode(
            "utf-8", errors="surrogateescape"
        )
        target_oid = blobs.get(rel)

        if target_oid is None:
            continue

        path = ROOT / rel

        if not path.is_file():
            continue

        checked += 1
        actual_oid = git_blob_hash(path)

        if actual_oid == target_oid:
            exact.append(rel)
        else:
            different.append((rel, path.stat().st_size))

    # Um diretório local pode bloquear um arquivo do commit.
    for rel in blobs:
        path = ROOT / rel
        if path.is_dir():
            directories.append(rel)

    # Gitlinks existentes: apenas identificar, nunca alterar.
    existing_gitlinks = [
        (rel, oid)
        for rel, oid in gitlinks.items()
        if (ROOT / rel).exists()
    ]

    lines = [
        f"DESTINO: {TARGET}",
        f"ARQUIVOS NA ARVORE DE DESTINO: {len(blobs)}",
        f"UNTRACKED COM CAMINHO NO DESTINO: {checked}",
        f"IDENTICOS AO COMMIT: {len(exact)}",
        f"DIFERENTES DO COMMIT: {len(different)}",
        f"DIRETORIOS BLOQUEADORES: {len(directories)}",
        f"GITLINKS JA EXISTENTES: {len(existing_gitlinks)}",
        "",
        "=== DIFERENTES: PRESERVAR E INVESTIGAR ===",
    ]

    for rel, size in different:
        lines.append(f"{rel} ({size} bytes)")

    lines += [
        "",
        "=== DIRETORIOS BLOQUEADORES ===",
    ]

    lines.extend(directories)

    lines += [
        "",
        "=== GITLINKS EXISTENTES: NAO ALTERADOS ===",
    ]

    for rel, oid in existing_gitlinks:
        lines.append(f"{rel} -> {oid}")

    report = "\n".join(lines) + "\n"
    REPORT.write_text(report, encoding="utf-8")

    print(report)
    print(f"Relatorio: {REPORT}")


if __name__ == "__main__":
    main()
