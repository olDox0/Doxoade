
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
TARGET = "rescue/amaranth-full-7619"
REPORT = ROOT.parent / "merge-blocker-audit-v2.txt"


def git(args):
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    ).stdout


def normalize(data):
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def main():
    raw_paths = git([
        "ls-files", "--others", "--exclude-standard", "-z"
    ])

    counts = {
        "IDENTICO": [],
        "SO_FINAIS_DE_LINHA": [],
        "CONTEUDO_DIFERENTE": [],
        "SEM_BLOB_NO_DESTINO": [],
    }

    for raw in raw_paths.split(b"\0"):
        if not raw:
            continue

        rel = raw.decode("utf-8", errors="surrogateescape")
        path = ROOT / rel

        if not path.is_file():
            continue

        result = subprocess.run(
            ["git", "show", f"{TARGET}:{rel}"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )

        if result.returncode != 0:
            counts["SEM_BLOB_NO_DESTINO"].append(rel)
            continue

        local = path.read_bytes()
        committed = result.stdout

        if local == committed:
            category = "IDENTICO"
        elif b"\0" not in local and b"\0" not in committed:
            if normalize(local) == normalize(committed):
                category = "SO_FINAIS_DE_LINHA"
            else:
                category = "CONTEUDO_DIFERENTE"
        else:
            category = "CONTEUDO_DIFERENTE"

        counts[category].append(rel)

    lines = [
        f"DESTINO: {TARGET}",
        "Comparacao de arquivos nao rastreados com blobs do destino.",
        "",
    ]

    for category, paths in counts.items():
        lines.append(f"=== {category}: {len(paths)} ===")
        lines.extend(paths)
        lines.append("")

    total = sum(map(len, counts.values()))
    lines.append(f"TOTAL CLASSIFICADO: {total}")

    report = "\n".join(lines) + "\n"
    REPORT.write_text(report, encoding="utf-8")

    print(report)
    print(f"Relatorio: {REPORT}")


if __name__ == "__main__":
    main()
