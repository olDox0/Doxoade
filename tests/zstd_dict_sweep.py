#!/usr/bin/env python
# zstd_dict_sweep.py
# -*- coding: utf-8 -*-
"""
zstd_dict_sweep.py
Mede o ponto ótimo de Ma'at para dicionários Zstandard.
Calcula: Ganho Líquido = (Economia Bruta) - (Custo do Dicionário)
"""
import zstandard as zstd
from pathlib import Path

def main():
    list_file = Path("zstd_files.txt")
    if not list_file.exists():
        print("[ERRO] zstd_files.txt não encontrado.")
        return

    print("1. Carregando corpus de teste (todos os arquivos fonte)...")
    with open(list_file, 'r', encoding='utf-8') as f:
        file_paths = [line.strip() for line in f if line.strip()]
    
    samples = []
    total_raw_size = 0
    for fp in file_paths:
        try:
            data = Path(fp).read_bytes()
            samples.append(data)
            total_raw_size += len(data)
        except Exception:
            pass
            
    print(f"   Corpus: {len(samples)} arquivos | {total_raw_size / 1024:.1f} KB (Raw)")
    
    print("2. Comprimindo baseline (Zstd Puro, Nível 9)...")
    cctx_no_dict = zstd.ZstdCompressor(level=9)
    compressed_no_dict = [cctx_no_dict.compress(s) for s in samples]
    total_size_no_dict = sum(len(c) for c in compressed_no_dict)
    print(f"   Baseline: {total_size_no_dict / 1024:.1f} KB\n")
    
    print("3. Iniciando Sweep de Tamanhos de Dicionário (Algoritmo COVER)...")
    dict_sizes_kb = [8, 16, 32, 64, 128, 256, 512, 1024,]
    
    print("\n" + "="*85)
    print(f"{'TAMANHO ALVO':<14} | {'TAMANHO REAL':<14} | {'COMP+DICT':<12} | {'ECONOMIA':<12} | {'GANHO LÍQUIDO':<15} | VEREDITO")
    print("-" * 85)
    
    best_net_gain = -999999
    best_size_kb = 0
    
    for size_kb in dict_sizes_kb:
        size_bytes = size_kb * 1024
        
        # Treinar dicionário
        dict_data = zstd.train_dictionary(size_bytes, samples)
        actual_dict_size = len(dict_data.as_bytes())
        
        # Comprimir COM dicionário
        cctx_with_dict = zstd.ZstdCompressor(level=9, dict_data=dict_data)
        compressed_with_dict = [cctx_with_dict.compress(s) for s in samples]
        total_size_with_dict = sum(len(c) for c in compressed_with_dict)
        
        # Cálculo de Ma'at
        gross_savings = total_size_no_dict - total_size_with_dict
        net_gain = gross_savings - actual_dict_size  # A regra de ouro: o dict tem que pagar o próprio peso
        
        if net_gain > best_net_gain:
            best_net_gain = net_gain
            best_size_kb = size_kb
            
        verdict = "✅ SE PAGA" if net_gain > 0 else "❌ PREJUÍZO"
        
        print(f"{size_kb:>5} KB       | {actual_dict_size/1024:>8.1f} KB     | "
              f"{total_size_with_dict/1024:>8.1f} KB | "
              f"{gross_savings/1024:>8.1f} KB | "
              f"{net_gain/1024:>+10.1f} KB | {verdict}")
              
    print("="*85)
    print(f"\n🏆 PONTO ÓTIMO DE MA'AT: O dicionário de {best_size_kb} KB maximiza o ganho líquido ({best_net_gain/1024:+.1f} KB).")
    print("   (Quanto maior o ganho líquido, mais o dicionário 'se paga' sem inchar o storage).")

if __name__ == "__main__":
    main()