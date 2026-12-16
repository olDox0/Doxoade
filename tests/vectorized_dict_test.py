#!/usr/bin/env python
# vectorized_dict_test.py
# -*- coding: utf-8 -*-
"""
vectorized_dict_test.py
Teste de Dicionário Vetorizado (Tokenização Semântica) vs Zstd Puro.
Aplica a Regra de Ma'at: O overhead do léxico deve ser menor que a economia gerada.
"""
import zstandard as zstd
import re
from collections import Counter
from pathlib import Path

def extract_top_patterns(data: bytes, num_patterns: int = 256, min_len: int = 4, max_len: int = 32):
    """
    Extrai os padrões mais frequentes (simulando uma versão simplificada do COVER).
    Retorna uma lista de (padrão_bytes, frequencia).
    """
    # Para ser rápido e seguro, usamos uma janela deslizante otimizada
    counts = Counter()
    data_len = len(data)
    
    # Amostragem inteligente para não estourar a RAM em 6MB
    stride = max(1, data_len // 500000) 
    
    for i in range(0, data_len - min_len + 1, stride):
        for length in range(min_len, min(max_len + 1, data_len - i + 1)):
            chunk = data[i:i+length]
            # Filtra apenas chunks que parecem texto/código válido (imprimível)
            if all(32 <= b < 127 or b in (9, 10, 13) for b in chunk):
                counts[chunk] += 1

    # Ordena por frequência e pega os top N
    top = counts.most_common(num_patterns)
    
    # Filtra para garantir que pegamos padrões que realmente se pagam (ganho > 0)
    # Ganho estimado = (freq * len) - (freq * 2 bytes do token) - (len + 2 bytes de overhead no léxico)
    valid_patterns = []
    for pattern, freq in top:
        gross_savings = freq * (len(pattern) - 2)
        dict_cost = len(pattern) + 2
        if gross_savings > dict_cost:
            valid_patterns.append((pattern, freq))
            
    # Ordena por comprimento (decrescente) para evitar substituição parcial (ex: substituir "dox" antes de "doxoade")
    valid_patterns.sort(key=lambda x: len(x[0]), reverse=True)
    return valid_patterns[:num_patterns]

def main():
    list_file = Path("zstd_files.txt")
    if not list_file.exists():
        print("[ERRO] zstd_files.txt não encontrado.")
        return

    print("1. Carregando corpus...")
    with open(list_file, 'r', encoding='utf-8') as f:
        file_paths = [line.strip() for line in f if line.strip()]
    
    # Vamos testar em um subconjunto representativo para o teste de vetorização ser rápido
    # ou em tudo se a RAM permitir. 6MB cabe tranquilo.
    all_data = b""
    for fp in file_paths:
        try:
            all_data += Path(fp).read_bytes()
        except Exception:
            pass
            
    print(f"   Corpus total: {len(all_data) / 1024:.1f} KB")

    print("2. Comprimindo Baseline (Zstd Puro, Nível 9)...")
    cctx_base = zstd.ZstdCompressor(level=9)
    baseline_compressed = cctx_base.compress(all_data)
    baseline_size = len(baseline_compressed)
    print(f"   Baseline: {baseline_size / 1024:.1f} KB")

    print("3. Extraindo padrões para Dicionário Vetorizado (Top 256)...")
    patterns = extract_top_patterns(all_data, num_patterns=256, min_len=5, max_len=40)
    print(f"   Encontrados {len(patterns)} padrões viáveis.")

    print("4. Construindo Léxico e Tokenizando...")
    # Mapeia cada padrão para um token de 2 bytes (começando em \x00\x01 para evitar conflitos com texto normal)
    token_map = {}
    lexicon_bytes = bytearray()
    
    for idx, (pattern, freq) in enumerate(patterns):
        # Token de 2 bytes: \x00\x01, \x00\x02, ..., \x00\xff, \x01\x00, etc.
        token = bytes([0x00, idx + 1]) if idx < 255 else bytes([0x01, idx - 254])
        token_map[pattern] = token
        
        # O léxico precisa armazenar: [Tamanho do Padrão (1 byte)] + [Token (2 bytes)] + [Padrão (N bytes)]
        lexicon_bytes.append(len(pattern))
        lexicon_bytes.extend(token)
        lexicon_bytes.extend(pattern)

    lexicon_size = len(lexicon_bytes)
    print(f"   Tamanho do Léxico (Overhead): {lexicon_size / 1024:.2f} KB")

    # Tokenização: substitui os padrões no dados brutos
    # (Como ordenamos por tamanho decrescente, padrões maiores são substituídos primeiro, evitando bugs)
    tokenized_data = all_data
    for pattern, token in token_map.items():
        tokenized_data = tokenized_data.replace(pattern, token)

    tokenized_size = len(tokenized_data)
    print(f"   Tamanho após Tokenização (bruto): {tokenized_size / 1024:.1f} KB")

    print("5. Comprimindo Dados Tokenizados (Zstd Nível 9)...")
    cctx_vec = zstd.ZstdCompressor(level=9)
    vectorized_compressed = cctx_vec.compress(tokenized_data)
    compressed_vec_size = len(vectorized_compressed)
    print(f"   Tamanho Comprimido (apenas dados): {compressed_vec_size / 1024:.1f} KB")

    print("\n" + "="*80)
    print(" RESULTADOS: REGRA DE MA'AT (Dicionário Vetorizado)")
    print("="*80)
    print(f"{'1. Tamanho Original (Bruto)':<40} : {len(all_data):>10} bytes")
    print(f"{'2. Zstd Puro (Nível 9)':<40} : {baseline_size:>10} bytes  (Ratio: {baseline_size/len(all_data):.2%})")
    print("-" * 80)
    print(f"{'3. Dados Tokenizados + Zstd (Nível 9)':<40} : {compressed_vec_size:>10} bytes")
    print(f"{'4. Overhead do Léxico Vetorizado':<40} : {lexicon_size:>10} bytes")
    print("-" * 80)
    
    total_vectorized_size = compressed_vec_size + lexicon_size
    print(f"{'5. CUSTO TOTAL VETORIZADO (3 + 4)':<40} : {total_vectorized_size:>10} bytes")
    print("=" * 80)
    
    net_savings = baseline_size - total_vectorized_size
    
    if net_savings > 0:
        print(f"\n✅ SUCESSO DE MA'AT: A vetorização economizou {net_savings} bytes ({net_savings/baseline_size:.2%}) em relação ao Zstd puro.")
        print("   O dicionário vetorial se paga e deve ser considerado para o formato final.")
    else:
        print(f"\n⚠️  FALHA DE MA'AT: A vetorização custou {abs(net_savings)} bytes a MAIS que o Zstd puro.")
        print("   Para este tipo de dado (código Python/C), o Zstd nativo já é tão eficiente que a tokenização não compensa o overhead do léxico.")
        print("   *Nota: Este método costuma ser MUITO mais eficaz em XML/JSON (Thoth) do que em código-fonte.*")
    print("=" * 80)

if __name__ == "__main__":
    main()