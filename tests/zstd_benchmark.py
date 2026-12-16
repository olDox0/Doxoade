#!/usr/bin/env python
# zstd_benchmark.py
# -*- coding: utf-8 -*-
"""
zstd_benchmark.py
Treina um dicionário Zstandard e compara a compressão com e sem ele.
Usa a API nativa do Python, evitando problemas de PATH no Windows.
"""
import os
import zstandard as zstd
from pathlib import Path

def main():
    list_file = Path("zstd_files.txt")
    if not list_file.exists():
        print("[ERRO] zstd_files.txt não encontrado. Rode: python probe_patterns.py doxoade --gen-zstd-list")
        return

    print("1. Lendo lista de arquivos para treinamento...")
    with open(list_file, 'r', encoding='utf-8') as f:
        file_paths = [line.strip() for line in f if line.strip()]

    print(f"   Encontrados {len(file_paths)} arquivos.")
    
    def file_iterator():
        for fp in file_paths:
            try:
                with open(fp, 'rb') as f:
                    yield f.read()
            except Exception:
                pass

    print("2. Treinando dicionário Zstandard (isso pode levar alguns segundos)...")
    samples = list(file_iterator())
    print(f"   {len(samples)} amostras carregadas na memória.")
    
    # train_dictionary retorna um objeto ZstdCompressionDict
    dict_data = zstd.train_dictionary(110 * 1024, samples)
    
    dict_path = Path("doxoade_python.dict")
    with open(dict_path, 'wb') as f:
        f.write(dict_data.as_bytes())
    
    print(f"   [OK] Dicionário salvo em: {dict_path.resolve()}")
    print(f"   Tamanho do dicionário: {len(dict_data.as_bytes()) / 1024:.2f} KB")

    print("\n3. Testando compressão em 'doxoade/cli.py'...")
    test_file = Path("doxoade/cli.py")
    if not test_file.exists():
        print("   [ERRO] Arquivo de teste não encontrado.")
        return

    with open(test_file, 'rb') as f:
        raw_data = f.read()

    original_size = len(raw_data)

    # Compressão SEM dicionário (nível 9 para comparação justa)
    cctx_no_dict = zstd.ZstdCompressor(level=9)
    compressed_no_dict = cctx_no_dict.compress(raw_data)
    size_no_dict = len(compressed_no_dict)

    # Compressão COM dicionário (nível 9)
    # Passamos o objeto dict_data diretamente, não .as_bytes()
    cctx_with_dict = zstd.ZstdCompressor(level=9, dict_data=dict_data)
    compressed_with_dict = cctx_with_dict.compress(raw_data)
    size_with_dict = len(compressed_with_dict)

    print("\n" + "="*60)
    print(" RESULTADOS DA COMPRESSÃO (Zstandard Nível 9)")
    print("="*60)
    print(f"{'Tamanho Original':<25} : {original_size:>8} bytes")
    print(f"{'Com Zstd (sem dict)':<25} : {size_no_dict:>8} bytes  (Ratio: {size_no_dict/original_size:.2%})")
    print(f"{'Com Zstd (COM dict)':<25} : {size_with_dict:>8} bytes  (Ratio: {size_with_dict/original_size:.2%})")
    print("-" * 60)
    
    savings = size_no_dict - size_with_dict
    if savings > 0:
        print(f"{'GANHO LÍQUIDO DO DICIONÁRIO':<25} : {savings:>8} bytes  ({savings/size_no_dict:.2%} menor que o Zstd puro)")
        print("✅ O dicionário SE PAGA e melhora a compressão!")
    else:
        print(f"{'GANHO LÍQUIDO DO DICIONÁRIO':<25} : {savings:>8} bytes")
        print("⚠️  O dicionário não trouxe benefício para este arquivo específico (pode valer para o projeto todo).")
    print("="*60)

if __name__ == "__main__":
    main()