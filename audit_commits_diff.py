import subprocess
import sys
from collections import defaultdict

BASE_COMMIT = sys.argv[1] if len(sys.argv) > 1 else "352ae2f"
TARGET_COMMIT = sys.argv[2] if len(sys.argv) > 2 else "HEAD"

def run(cmd, input_text=None):
    res = subprocess.run(
        cmd,
        input=input_text,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    return res.stdout

raw = run(["git", "diff", "--name-status", BASE_COMMIT, TARGET_COMMIT])
entries = []
all_paths = []

for line in raw.splitlines():
    if not line.strip():
        continue
    parts = line.split("\t")
    status = parts[0][0]
    path = parts[-1]
    entries.append((status, path))
    all_paths.append(path)

ignored_raw = run(["git", "check-ignore", "--stdin"], input_text="\n".join(all_paths))
ignored = set(ignored_raw.splitlines())

grouped = defaultdict(list)
for status, path in entries:
    if path not in ignored:
        grouped[status].append(path)

labels = {
    "D": "REMOVIDOS NO TARGET (existem no base, faltam no target)",
    "M": "MODIFICADOS (diferentes entre base e target)",
    "A": "ADICIONADOS NO TARGET (novos em relacao ao base)",
}

with open("relatorio_auditoria_commits.txt", "w", encoding="utf-8") as f:
    f.write(f"BASE: {BASE_COMMIT} -> TARGET: {TARGET_COMMIT}\n")
    f.write(f"Ignorados pelo .gitignore filtrados: {len(ignored)}\n\n")
    for code in ("D", "M", "A"):
        items = sorted(grouped[code])
        f.write(f"=== {labels.get(code, code)}: {len(items)} ===\n")
        for p in items:
            f.write(f"{p}\n")
        f.write("\n")

print(f"Concluido: D={len(grouped['D'])}, M={len(grouped['M'])}, A={len(grouped['A'])}, Ignorados={len(ignored)}")
print("Salvo em: relatorio_auditoria_commits.txt")
