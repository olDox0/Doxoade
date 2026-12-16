#!/usr/bin/env python
# probe_patterns.py
# -*- coding: utf-8 -*-
"""
probe_patterns.py
Ferramenta de medição de padrões para compressão:
- entropia
- frequência de bytes
- runs (RLE potential)
- n-grams repetidos
- ganho estimado
- árvore de padrões
- poda de redundâncias (Maximal Repeats)
- geração de lista para Zstd Dictionary Trainer

Objetivo: decidir se padrões/RLE "se pagam" antes de virar mecanismo de storage.
"""
import argparse
import math
import os
from collections import Counter
from pathlib import Path

SOURCE_EXTS = {
    ".py", ".c", ".h", ".cpp", ".hpp", ".cc", ".hh", ".pyx", ".pxd",
    ".md", ".txt", ".toml", ".json", ".xml", ".html", ".css", ".js",
    ".yaml", ".yml", ".csv", ".tsv", ".rst", ".s", ".asm", ".bat", ".sh",
}

IGNORE_DIRS = {
    ".git", "venv", ".venv", "__pycache__", ".doxoade", ".doxoade_cache",
    "build", "dist", "node_modules", "w64devkit", "tests",
    "regression_tests", "pytest_temp_dir", "recovery_zone", "nppBackup",
}


def iter_files(path: Path):
    if path.is_file():
        yield path
        return

    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
        for name in files:
            p = Path(root) / name
            if p.suffix.lower() in SOURCE_EXTS:
                yield p


def read_corpus(path: Path, max_bytes: int) -> bytes:
    buf = bytearray()
    for p in iter_files(path):
        try:
            data = p.read_bytes()
        except Exception:
            continue

        remaining = max_bytes - len(buf)
        if remaining <= 0:
            break

        if len(data) > remaining:
            buf.extend(data[:remaining])
            break

        buf.extend(data)

    return bytes(buf)


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0

    n = len(data)
    counts = Counter(data)
    ent = 0.0

    for c in counts.values():
        p = c / n
        ent -= p * math.log2(p)

    return ent


def print_top_bytes(data: bytes, top: int = 20):
    if not data:
        return

    n = len(data)
    counts = Counter(data).most_common(top)

    print("\n=== Top bytes ===")
    print(f"{'BYTE':<8} | {'CHAR':<6} | {'COUNT':>10} | {'FREQ':>8}")
    print("-" * 44)

    for b, c in counts:
        ch = chr(b) if 32 <= b < 127 else "."
        print(f"0x{b:02X}     | {ch:<6} | {c:>10} | {c/n:>7.2%}")


def run_stats(data: bytes, min_run: int = 4):
    """
    Mede potencial de RLE.
    Modelo simplificado:
      run longa  -> MARKER COUNT BYTE
      literal MARKER -> precisa escape
    Isso é uma estimativa, não um codec final.
    """
    if not data:
        return

    freq = Counter(data)
    # marker candidato: byte menos frequente
    marker = min(range(256), key=lambda b: freq.get(b, 0))

    i = 0
    n = len(data)

    runs = 0
    max_run = 0
    max_run_byte = None
    gross_savings = 0
    marker_literal_count = 0

    while i < n:
        b = data[i]
        j = i + 1

        while j < n and data[j] == b:
            j += 1

        run_len = j - i

        if run_len > max_run:
            max_run = run_len
            max_run_byte = b

        if run_len >= min_run:
            runs += 1
            chunks = (run_len + 254) // 255
            encoded_len = 3 * chunks
            gross_savings += run_len - encoded_len
        else:
            if b == marker:
                marker_literal_count += run_len

        i = j

    # custo aproximado de escapar literais do marker
    net_savings = gross_savings - marker_literal_count

    print("\n=== RLE potential ===")
    print(f"min_run analisado       : {min_run}")
    print(f"runs >= min_run         : {runs}")
    print(f"maior run               : {max_run} bytes")
    if max_run_byte is not None:
        ch = chr(max_run_byte) if 32 <= max_run_byte < 127 else "."
        print(f"byte do maior run       : 0x{max_run_byte:02X} ({ch})")
    print(f"marker sugerido         : 0x{marker:02X}")
    print(f"marker literals         : {marker_literal_count}")
    print(f"gross savings estimado  : {gross_savings} bytes")
    print(f"net savings estimado    : {net_savings} bytes")

    if net_savings > 0:
        print("veredito                : RLE PODE valer a pena")
    else:
        print("veredito                : RLE provavelmente NÃO vale")


def _prune_counts(counts: dict, keep: int) -> dict:
    """
    Poda de segurança: mantém apenas os itens mais frequentes.
    Isso evita explosão de RAM em corpus grande.
    """
    if len(counts) <= keep:
        return counts

    return dict(
        sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:keep]
    )


def ngram_candidates(
    data: bytes,
    n: int,
    min_count: int,
    top: int,
    stride: int = 1,
    max_entries: int = 50000,
    keep_entries: int = 25000,
):
    """
    Mineração de n-grams com memória controlada.
    - usa chave inteira (até 8 bytes) em vez de bytes objeto no dict
    - stride > 1 amostra o corpus e estima contagem
    - poda automática se o dict crescer demais
    """
    if len(data) <= n:
        return []

    # Modo safe: só trabalho bem com n <= 8.
    if n > 8:
        return []

    counts = {}
    end = len(data) - n + 1
    inserts = 0

    for i in range(0, end, stride):
        key = int.from_bytes(data[i:i+n], "little")
        counts[key] = counts.get(key, 0) + 1
        inserts += 1

        # poda periódica
        if inserts % 100000 == 0 and len(counts) > max_entries:
            counts = _prune_counts(counts, keep_entries)

    # poda final
    if len(counts) > max_entries:
        counts = _prune_counts(counts, keep_entries)

    out = []
    token_size = 2

    for key, count in counts.items():
        est_count = count * stride
        if est_count < min_count:
            continue

        pat = key.to_bytes(n, "little")
        dict_cost = len(pat) + 3
        gain = est_count * (len(pat) - token_size) - dict_cost

        if gain > 0:
            out.append((gain, est_count, len(pat), pat))

    out.sort(key=lambda x: x[0], reverse=True)
    return out[:top]


def show_candidates(title: str, candidates, top: int = 20):
    print(f"\n=== {title} ===")

    if not candidates:
        print("  nenhum candidato com ganho positivo")
        return

    print(f"{'GAIN':>8} | {'COUNT':>6} | {'LEN':>3} | {'HEX':<32} | ASCII")
    print("-" * 90)

    for gain, count, plen, pat in candidates[:top]:
        ascii_repr = "".join(chr(b) if 32 <= b < 127 else "." for b in pat)
        hex_repr = pat.hex()
        if len(hex_repr) > 32:
            hex_repr = hex_repr[:29] + "..."
        print(f"{gain:>8} | {count:>6} | {plen:>3} | {hex_repr:<32} | {ascii_repr!r}")


def build_tree(candidates):
    tree = {}
    for gain, count, plen, pat in candidates:
        node = tree
        for b in pat:
            node = node.setdefault(b, {})
        node["$"] = (gain, count)
    return tree


def tree_best_gain(node):
    best = node.get("$", (0, 0))[0]
    for k, v in node.items():
        if k != "$":
            best = max(best, tree_best_gain(v))
    return best


def print_tree(node, prefix="", top=10, depth=0, max_depth=5):
    if depth > max_depth:
        return

    items = [(k, v) for k, v in node.items() if k != "$"]
    items.sort(key=lambda kv: tree_best_gain(kv[1]), reverse=True)

    for k, v in items[:top]:
        ch = chr(k) if 32 <= k < 127 else "."
        print(f"{prefix}└─ 0x{k:02X} {ch}")

        if "$" in v:
            gain, count = v["$"]
            print(f"{prefix}   terminal gain={gain} count={count}")

        print_tree(v, prefix + "   ", top=top, depth=depth + 1, max_depth=max_depth)


def prune_redundant_patterns(candidates, freq_tolerance=0.15):
    """
    Remove 'cacos' (substrings) que são apenas pedaços de uma string maior
    com a mesma frequência (Maximal Repeats approximation).
    
    Exemplo:
    Se 'doxoade.commands.' aparece 500 vezes.
    'doxoade.c', 'oxoade.co', etc. também aparecerão ~500 vezes.
    Eles são redundantes e só incham o dicionário.
    """
    # 1. Ordena do MAIOR para o MENOR comprimento (para garantir que a string pai seja avaliada antes)
    sorted_cands = sorted(candidates, key=lambda x: x[2], reverse=True)
    kept = []
    
    for gain, count, plen, pat in sorted_cands:
        is_redundant = False
        
        # 2. Verifica se este padrão é apenas um pedaço de um padrão maior já aceito
        for k_gain, k_count, k_len, k_pat in kept:
            if pat in k_pat:
                # Se a frequência for "parecida" (dentro da tolerância), é caco.
                if count <= k_count * (1 + freq_tolerance) and count >= k_count * (1 - freq_tolerance):
                    is_redundant = True
                    break
                    
        if not is_redundant:
            kept.append((gain, count, plen, pat))
            
    # 3. Reordena por ganho para exibição final
    kept.sort(key=lambda x: x[0], reverse=True)
    return kept


def generate_zstd_training_list(path: Path, output_file: str = "zstd_files.txt"):
    """
    Gera uma lista de arquivos compatíveis com o Zstd Dictionary Trainer,
    respeitando os mesmos filtros de diretórios e extensões do probe.
    """
    files = list(iter_files(path))
    abs_files = [str(f.resolve()) for f in files]
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for file_path in abs_files:
            f.write(file_path + '\n')
            
    print(f"\n[OK] Lista de {len(abs_files)} arquivos gerada em: {output_file}")
    print("Comando sugerido para treinar o dicionário Zstd:")
    print(f"  zstd --train {output_file} --maxdict=110KB -o doxoade_python.dict")
    print("Ou, para treinar direto no diretório (o zstd respeita .gitignore):")
    print(f"  zstd --train -r doxoade/ --maxdict=110KB -o doxoade_python.dict")


def main():
    parser = argparse.ArgumentParser(
        description="Mede padrões, repetições e potencial de compressão (modo safe)."
    )
    parser.add_argument("path", help="arquivo ou diretório")
    parser.add_argument("--max-bytes", type=int, default=262144,
                        help="tamanho máximo do corpus em bytes (padrão 256 KB)")
    parser.add_argument("--top", type=int, default=20,
                        help="quantos candidatos mostrar")
    parser.add_argument("--min-count", type=int, default=16,
                        help="contagem mínima para considerar padrão")
    parser.add_argument("--ngrams", default="3,4,8",
                        help="lista de n-grams, ex: 3,4,8")
    parser.add_argument("--max-counter", type=int, default=50000,
                        help="tamanho máximo do contador antes da poda")
    parser.add_argument("--stride", type=int, default=0,
                        help="amostragem manual (0 = automático)")
    parser.add_argument("--gen-zstd-list", action="store_true",
                        help="gera lista de arquivos para treinamento de dicionário Zstd e sai")

    args = parser.parse_args()
    path = Path(args.path)

    if not path.exists():
        print(f"[ERRO] caminho não existe: {path}")
        return

    # Se o usuário pediu apenas para gerar a lista, fazemos isso e encerramos.
    if args.gen_zstd_list:
        generate_zstd_training_list(path)
        return

    data = read_corpus(path, args.max_bytes)

    if not data:
        print("[ERRO] nenhum dado lido")
        return

    print(f"Corpus lido: {len(data)} bytes")

    ent = shannon_entropy(data)
    print(f"Entropia: {ent:.4f} bits/byte (máx 8.0)")

    if ent > 7.7:
        print("Nota: entropia alta -> dado provavelmente já compactado ou binário.")
    elif ent < 5.8:
        print("Nota: entropia baixa/média -> bom candidato para padrões/dicionário.")

    print_top_bytes(data, top=args.top)
    run_stats(data, min_run=4)

    ns = []
    for x in args.ngrams.split(","):
        x = x.strip()
        if x.isdigit():
            ns.append(int(x))

    all_candidates = []

    for n in ns:
        if n > 8:
            print(f"\n=== {n}-gram candidates ===")
            print("  pulado (n > 8 no modo safe)")
            continue

        if args.stride > 0:
            stride = args.stride
        else:
            # stride automático para proteger RAM
            if len(data) > 250000 and n >= 8:
                stride = 4
            elif len(data) > 400000 and n >= 4:
                stride = 2
            else:
                stride = 1

        cands = ngram_candidates(
            data,
            n,
            args.min_count,
            args.top,
            stride=stride,
            max_entries=args.max_counter,
            keep_entries=max(1000, args.max_counter // 2),
        )

        title = f"{n}-gram candidates"
        if stride > 1:
            title += f" (stride={stride}, contagem estimada)"

        show_candidates(title, cands, top=args.top)
        all_candidates.extend(cands)

    if all_candidates:
        all_candidates.sort(key=lambda x: x[0], reverse=True)
        
        print("\n=== Pattern tree (top gains) ===")
        
        # APLICA A PODA DE REDUNDÂNCIAS AQUI
        pruned_candidates = prune_redundant_patterns(all_candidates, freq_tolerance=0.15)
        
        print(f"  (Poda aplicada: reduziu de {len(all_candidates)} para {len(pruned_candidates)} padrões únicos)")
        
        tree = build_tree(pruned_candidates[:args.top])
        print_tree(tree, top=10, max_depth=5)
    else:
        print("\n=== Pattern tree ===")
        print("  nenhum padrão candidato relevante")


if __name__ == "__main__":
    main()