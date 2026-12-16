#!/usr/bin/env python
# hybrid_codec_test.py
# -*- coding: utf-8 -*-
"""
hybrid_codec_test.py
Pipeline de Compressão Híbrida (Ma'at Stack):
Camada 1: Tokenização Vetorizada (padrões semânticos)
Camada 2: RLE Adaptativo (runs de tokens/bytes)
Camada 3: Zstd (entropia residual)

Objetivo: medir se a combinação RLE+Vetor+Zstd supera o Zstd puro.
"""
import zstandard as zstd
from collections import Counter
from pathlib import Path

def extract_top_patterns(data: bytes, num_patterns: int = 256, min_len: int = 5, max_len: int = 40):
    """Extrai padrões frequentes para tokenização."""
    counts = Counter()
    data_len = len(data)
    stride = max(1, data_len // 500000)
    
    for i in range(0, data_len - min_len + 1, stride):
        for length in range(min_len, min(max_len + 1, data_len - i + 1)):
            chunk = data[i:i+length]
            if all(32 <= b < 127 or b in (9, 10, 13) for b in chunk):
                counts[chunk] += 1

    top = counts.most_common(num_patterns)
    valid = []
    for pattern, freq in top:
        gross = freq * (len(pattern) - 2)
        cost = len(pattern) + 2
        if gross > cost:
            valid.append((pattern, freq))
            
    valid.sort(key=lambda x: len(x[0]), reverse=True)
    return valid[:num_patterns]

def tokenize(data: bytes, patterns):
    """Substitui padrões por tokens de 2 bytes."""
    token_map = {}
    lexicon = bytearray()
    
    for idx, (pattern, _) in enumerate(patterns):
        token = bytes([0x00, idx + 1]) if idx < 255 else bytes([0x01, idx - 254])
        token_map[pattern] = token
        lexicon.append(len(pattern))
        lexicon.extend(token)
        lexicon.extend(pattern)
    
    result = data
    for pattern, token in token_map.items():
        result = result.replace(pattern, token)
    
    return result, bytes(lexicon)

def rle_encode(data: bytes, min_run: int = 4):
    """
    RLE Adaptativo: comprime runs de bytes iguais.
    Formato: [MARKER][COUNT][BYTE] para runs >= min_run.
    MARKER = byte menos frequente no corpus.
    """
    if not data:
        return data, b''
    
    freq = Counter(data)
    marker = min(range(256), key=lambda b: freq.get(b, 0))
    
    result = bytearray()
    i = 0
    n = len(data)
    
    while i < n:
        b = data[i]
        j = i + 1
        while j < n and data[j] == b:
            j += 1
        run_len = j - i
        
        if run_len >= min_run:
            # Codifica run: MARKER + COUNT + BYTE
            # COUNT pode ser > 255, então dividimos em chunks de 255
            while run_len > 0:
                chunk = min(run_len, 255)
                result.append(marker)
                result.append(chunk)
                result.append(b)
                run_len -= chunk
        else:
            # Literal: se for o marker, escapa com MARKER + 0x00
            for k in range(i, j):
                if data[k] == marker:
                    result.append(marker)
                    result.append(0x00)
                else:
                    result.append(data[k])
        i = j
    
    return bytes(result), bytes([marker])

def main():
    list_file = Path("zstd_files.txt")
    if not list_file.exists():
        print("[ERRO] zstd_files.txt não encontrado.")
        return

    print("1. Carregando corpus...")
    with open(list_file, 'r', encoding='utf-8') as f:
        file_paths = [line.strip() for line in f if line.strip()]
    
    all_data = b""
    for fp in file_paths:
        try:
            all_data += Path(fp).read_bytes()
        except Exception:
            pass
            
    print(f"   Corpus total: {len(all_data) / 1024:.1f} KB")

    print("\n2. Baseline: Zstd Puro (Nível 9)...")
    cctx_base = zstd.ZstdCompressor(level=9)
    baseline = cctx_base.compress(all_data)
    baseline_size = len(baseline)
    print(f"   Tamanho: {baseline_size / 1024:.1f} KB")

    print("\n3. Camada 1: Tokenização Vetorizada...")
    patterns = extract_top_patterns(all_data, num_patterns=256, min_len=5, max_len=40)
    tokenized, lexicon = tokenize(all_data, patterns)
    print(f"   Padrões extraídos: {len(patterns)}")
    print(f"   Léxico: {len(lexicon) / 1024:.2f} KB")
    print(f"   Dados tokenizados: {len(tokenized) / 1024:.1f} KB")

    print("\n4. Camada 2: RLE Adaptativo nos dados tokenizados...")
    rle_data, marker_info = rle_encode(tokenized, min_run=4)
    print(f"   Marker RLE: 0x{marker_info[0]:02X}")
    print(f"   Dados após RLE: {len(rle_data) / 1024:.1f} KB")
    rle_savings = len(tokenized) - len(rle_data)
    print(f"   Economia do RLE: {rle_savings / 1024:.1f} KB ({rle_savings/len(tokenized):.1%})")

    print("\n5. Camada 3: Zstd nos dados RLE...")
    cctx_hybrid = zstd.ZstdCompressor(level=9)
    hybrid_compressed = cctx_hybrid.compress(rle_data)
    hybrid_size = len(hybrid_compressed)
    print(f"   Tamanho final (apenas dados): {hybrid_size / 1024:.1f} KB")

    print("\n" + "="*80)
    print(" RESULTADOS: PIPELINE HÍBRIDO (Ma'at Stack)")
    print("="*80)
    print(f"{'1. Tamanho Original':<40} : {len(all_data):>10} bytes")
    print(f"{'2. Zstd Puro (Nível 9)':<40} : {baseline_size:>10} bytes  (Ratio: {baseline_size/len(all_data):.2%})")
    print("-" * 80)
    print(f"{'3. Léxico Vetorizado (Overhead)':<40} : {len(lexicon):>10} bytes")
    print(f"{'4. Dados Tokenizados + RLE + Zstd':<40} : {hybrid_size:>10} bytes")
    print("-" * 80)
    
    total_hybrid = len(lexicon) + len(marker_info) + hybrid_size
    print(f"{'5. CUSTO TOTAL HÍBRIDO (3 + 4 + marker)':<40} : {total_hybrid:>10} bytes")
    print("=" * 80)
    
    net_savings = baseline_size - total_hybrid
    
    if net_savings > 0:
        print(f"\n✅ SUCESSO DE MA'AT: O pipeline híbrido economizou {net_savings} bytes ({net_savings/baseline_size:.2%}).")
        print("   A combinação Tokenização + RLE + Zstd supera o Zstd puro.")
        print("   Este codec deve ser integrado ao formato de backup Doxoade.")
    else:
        print(f"\n⚠️  FALHA DE MA'AT: O pipeline híbrido custou {abs(net_savings)} bytes a MAIS.")
        print("   Para código-fonte, o Zstd puro já é ótimo.")
        print("   *Nota: O ganho pode ser significativo em XML/JSON (Thoth).*")
    print("=" * 80)

if __name__ == "__main__":
    main()