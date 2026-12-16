# -*- coding: utf-8 -*-
# research/language/scripts/09_extract_disambig_pairs.py
"""
Extrai pares (contexto, tradução) do TSV EN-PT para desambiguação.
Alinhamento híbrido: posição relativa + morfologia PT + fallback "única candidata".

Arquitetura STRAP (Streaming, Assíncrono, Pitstop):
  Reader → fila de chunks → N workers (multiprocessing) → Writer
  Cache de traduções por worker. Progressbar. Pitstop via KeyboardInterrupt.

Entrada: research/language/data/tatoeba_en_pt/sentences.tsv
Saída:   research/language/data/tatoeba_en_pt/disambig_pairs.jsonl
"""
import json
import os
import re
import sys
import time
from multiprocessing import Pool, cpu_count
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "tatoeba_en_pt"
TSV = DATA / "sentences.tsv"
OUT = DATA / "disambig_pairs.jsonl"

sys.path.insert(0, str(ROOT / "scripts"))
from importlib import import_module
repo = import_module("06_language_repository")

TOKEN_RE = re.compile(r"[A-Za-zÀ-ÿ]+(?:'[A-Za-zÀ-ÿ]+)?")
VERB_SUFFIXES_PT = ("ar", "er", "ir")
NOUN_SUFFIXES_PT = ("ção", "são", "dade", "mento", "agem", "ura", "eza", "ice", "ismo")

# cache global por worker
_TRANS_CACHE: dict[str, list[dict]] = {}


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def tokenize(s: str) -> list[str]:
    return TOKEN_RE.findall(s.lower())


def is_verb_pt(word: str) -> bool:
    return word.endswith(VERB_SUFFIXES_PT)


def is_noun_pt(word: str) -> bool:
    return any(word.endswith(s) for s in NOUN_SUFFIXES_PT)


def translate_cached(w: str) -> list[dict]:
    if w not in _TRANS_CACHE:
        try:
            _TRANS_CACHE[w] = repo.translate(w, "en", "pt")
        except Exception:
            _TRANS_CACHE[w] = []
    return _TRANS_CACHE[w]


def parse_line(line: str) -> tuple[str, str] | None:
    parts = [p.strip() for p in line.rstrip("\n").split("\t")]
    if len(parts) >= 3:
        if parts[0].isdigit():
            return parts[1], parts[2]
        return parts[0], parts[1]
    if len(parts) == 2:
        return parts[0], parts[1]
    return None


def process_chunk(chunk: list[str]) -> list[dict]:
    """Processa uma lista de linhas, retorna pares extraídos."""
    out = []
    for line in chunk:
        parsed = parse_line(line)
        if parsed is None:
            continue
        en_sent, pt_sent = parsed
        en_tokens = tokenize(en_sent)
        pt_tokens = tokenize(pt_sent)
        if not en_tokens or not pt_tokens:
            continue
        m, n = len(en_tokens), len(pt_tokens)
        for i, w in enumerate(en_tokens):
            tr = translate_cached(w)
            if not tr:
                continue
            cands = {t["text"].lower() for t in tr}
            present = [c for c in cands if c in pt_tokens]
            if not present:
                continue
            expected_pos = int(i / max(m, 1) * n)
            near = [c for c in present
                    if any(abs(pt_tokens.index(c) - expected_pos) <= 2
                           for _ in [0] if c in pt_tokens)]
            if len(near) > 1:
                if w.endswith(("ing", "ed")):
                    near = [c for c in near if is_verb_pt(c)]
                elif is_noun_pt(w):
                    near = [c for c in near if not is_verb_pt(c)]
            if len(near) == 1:
                chosen = near[0]
            elif len(present) == 1:
                chosen = present[0]
            else:
                continue
            prev = en_tokens[i - 1] if i > 0 else "<s>"
            nxt = en_tokens[i + 1] if i + 1 < m else "</s>"
            out.append({
                "word": w, "prev": prev, "next": nxt,
                "translation": chosen,
                "en_sent": en_sent, "pt_sent": pt_sent,
            })
    return out


def progress_bar(done: int, total: int, elapsed: float) -> str:
    if total <= 0:
        return f"[{done}] {elapsed:.1f}s"
    pct = done / total * 100
    width = 30
    filled = int(width * done / total)
    bar = "█" * filled + "░" * (width - filled)
    rate = done / elapsed if elapsed > 0 else 0
    eta = (total - done) / rate if rate > 0 else 0
    return f"[{bar}] {pct:5.1f}% ({done}/{total}) {rate:.0f}/s ETA {eta:.0f}s"


def main() -> int:
    if not TSV.exists():
        safe_print(f"[ER] TSV ausente: {TSV}")
        return 1
    total_lines = sum(1 for _ in open(TSV, "r", encoding="utf-8", errors="replace"))
    safe_print(f"[INFO] TSV: {total_lines} linhas")

    CHUNK = 500
    import os
    workers = max(1, (os.cpu_count() or 2) * 2)  # HT: 2 núcleos → 4 threads
    safe_print(f"[INFO] {workers} workers, chunks de {CHUNK}")

    # Reader + Pool (processamento paralelo)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done = 0
    total_pairs = 0
    start = time.time()
    last_update = start

    with open(OUT, "w", encoding="utf-8") as fout, \
         open(TSV, "r", encoding="utf-8", errors="replace") as fin, \
         Pool(processes=workers) as pool:
        try:
            while True:
                chunk = []
                for _ in range(CHUNK):
                    line = fin.readline()
                    if not line:
                        break
                    chunk.append(line)
                if not chunk:
                    break
                # processa o chunk em paralelo (dividido em sub-chunks por worker)
                sub = max(1, len(chunk) // workers)
                parts = [chunk[i:i + sub] for i in range(0, len(chunk), sub)]
                results = pool.map(process_chunk, parts)
                for batch in results:
                    for p in batch:
                        fout.write(json.dumps(p, ensure_ascii=False) + "\n")
                        total_pairs += 1
                done += len(chunk)
                now = time.time()
                if now - last_update >= 0.5 or done >= total_lines:
                    safe_print(progress_bar(done, total_lines, now - start))
                    last_update = now
        except KeyboardInterrupt:
            safe_print("\n[!] Interrompido pelo usuário — gravando o que já foi processado...")
        except Exception as e:
            safe_print(f"[ER] {type(e).__name__}: {e}")
            return 1

    elapsed = time.time() - start
    safe_print(f"\n[OK] {total_pairs} pares extraídos em {elapsed:.1f}s")
    safe_print(f"[OK] {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
