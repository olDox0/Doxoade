# fix_audio_daemon.py
import re
from pathlib import Path

p = Path("doxoade/tools/audio_systems/audio_daemon.py")
content = p.read_text(encoding="utf-8")

# 1. Encontrar a função run_self_test completa (do 'def' até o próximo 'def' ou 'if __name__' no mesmo nível)
lines = content.split("\n")
start_idx = None
end_idx = None

for i, line in enumerate(lines):
    if line.startswith("def run_self_test("):
        start_idx = i
    elif start_idx is not None and (line.startswith("def ") or line.startswith("if __name__")) and not line.startswith("    "):
        end_idx = i
        break

if start_idx is None:
    print("✖ Função run_self_test não encontrada")
    exit(1)

if end_idx is None:
    end_idx = len(lines)

# 2. Extrair a função
func_lines = lines[start_idx:end_idx]
func_text = "\n".join(func_lines)

# 3. Remover da posição atual
new_lines = lines[:start_idx] + lines[end_idx:]

# 4. Inserir antes de 'def main()'
for i, line in enumerate(new_lines):
    if line.startswith("def main("):
        insert_idx = i
        break
else:
    print("✖ Função main() não encontrada")
    exit(1)

# 5. Reconstruir o arquivo
final_lines = new_lines[:insert_idx] + func_lines + [""] + new_lines[insert_idx:]
final_content = "\n".join(final_lines)

p.write_text(final_content, encoding="utf-8")
print(f"✔ run_self_test movido para antes de main() (linhas {start_idx}-{end_idx} → {insert_idx})")