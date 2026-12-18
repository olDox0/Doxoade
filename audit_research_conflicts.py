
from pathlib import Path
import hashlib
import subprocess

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "research-recovery-staging" / "doxoade" / "research"
DST = ROOT / "doxoade" / "research"
REPORT = ROOT.parent / "research-conflict-audit.txt"


def digest(data):
    return hashlib.sha256(data).hexdigest()[:12]


def normalize(data):
    # Todos os conflitos conhecidos sao arquivos textuais.
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def git_blob(spec):
    result = subprocess.run(
        ["git", "show", spec],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )

    if result.returncode != 0:
        return None

    return result.stdout


def relation(a, b):
    if a is None:
        return "AUSENTE"
    if b is None:
        return "SEM_REFERENCIA"

    return "IGUAL" if normalize(a) == normalize(b) else "DIFERENTE"


def main():
    if not SRC.is_dir():
        raise FileNotFoundError(f"Snapshot nao encontrado: {SRC}")

    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    lines = []
    counts = {}

    lines.append(f"HEAD: {head}")
    lines.append("Comparacao com finais de linha normalizados.")
    lines.append("=" * 110)

    for source in sorted(SRC.rglob("*")):
        if not source.is_file():
            continue

        relative = source.relative_to(SRC)
        target = DST / relative

        if not target.is_file():
            continue

        snapshot = source.read_bytes()
        worktree = target.read_bytes()

        if normalize(snapshot) == normalize(worktree):
            continue

        repo_path = "doxoade/research/" + relative.as_posix()

        committed = git_blob(f"HEAD:{repo_path}")
        staged = git_blob(f":{repo_path}")

        wt_head = relation(worktree, committed)
        idx_head = relation(staged, committed)
        snap_head = relation(snapshot, committed)
        wt_idx = relation(worktree, staged)

        if committed is None:
            category = "SEM_BLOB_NO_HEAD"
        elif wt_head == "IGUAL":
            category = "WORKTREE_IGUAL_HEAD"
        elif snap_head == "IGUAL":
            category = "SNAPSHOT_IGUAL_HEAD"
        elif wt_idx == "IGUAL":
            category = "ALTERACAO_STAGED"
        else:
            category = "DIVERGENCIA_LOCAL"

        counts[category] = counts.get(category, 0) + 1

        lines.append("")
        lines.append(f"ARQUIVO: {relative.as_posix()}")
        lines.append(f"  Categoria:       {category}")
        lines.append(f"  Worktree/HEAD:   {wt_head}")
        lines.append(f"  Index/HEAD:      {idx_head}")
        lines.append(f"  Snapshot/HEAD:   {snap_head}")
        lines.append(f"  Worktree/Index:  {wt_idx}")
        lines.append(
            f"  Bytes S/W/H:     {len(snapshot)}/"
            f"{len(worktree)}/"
            f"{len(committed) if committed is not None else 'ausente'}"
        )

        lines.append(
            f"  SHA S/W/H:       {digest(snapshot)}/"
            f"{digest(worktree)}/"
            f"{digest(committed) if committed is not None else 'ausente'}"
        )

    lines.append("")
    lines.append("=" * 110)
    lines.append("RESUMO")

    for category, amount in sorted(counts.items()):
        lines.append(f"{category}: {amount}")

    lines.append(f"Total de conflitos auditados: {sum(counts.values())}")

    report = "\n".join(lines) + "\n"
    REPORT.write_text(report, encoding="utf-8")

    print(report)
    print(f"\nRelatorio salvo em: {REPORT}")


if __name__ == "__main__":
    main()
