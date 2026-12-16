#!/usr/bin/env python3
import csv
import statistics
from pathlib import Path

def formatar_tempo(ms):
    return f"{ms:.2f}"

def gerar_relatorio(csv_path: Path, out_path: Path, manifest: dict):
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        dados = list(reader)

    # Agrupar por workload, lang, bits
    grupos = {}
    invalidos = 0
    for row in dados:
        if row["valid"] != "True":
            invalidos += 1
            continue
        key = (row["workload"], row["lang"], row["bits"])
        if key not in grupos:
            grupos[key] = []
        grupos[key].append(float(row["wall_time_ms"]))

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Relatório de Benchmark 32 vs 64 bits\n\n")
        f.write(f"*Gerado automaticamente em {csv_path.name}*\n\n")
        
        if invalidos > 0:
            f.write(f"> **Aviso:** {invalidos} execuções inválidas (verifique o log).\n\n")

        f.write("## Medianas de Wall Time (ms)\n\n")
        f.write("| Workload | Lang | 32 bits | 64 bits | Razão (64/32) |\n")
        f.write("|---|---|---|---|---|\n")

        for w_name in manifest.keys():
            for lang in ["c", "python"]:
                t32 = grupos.get((w_name, lang, "32"))
                t64 = grupos.get((w_name, lang, "64"))

                med32 = statistics.median(t32) if t32 else None
                med64 = statistics.median(t64) if t64 else None
                
                str32 = formatar_tempo(med32) if med32 else "N/A"
                str64 = formatar_tempo(med64) if med64 else "N/A"
                
                razao = "N/A"
                if med32 and med64 and med32 > 0:
                    razao = f"{med64/med32:.2f}x"

                f.write(f"| {w_name} | {lang.upper()} | {str32} | {str64} | {razao} |\n")

        f.write("\n## Notas Metodológicas\n")
        f.write("- **Wall Time:** Mediana de 30 execuções (warm-up de 3 descartado).\n")
        f.write("- **Razão (64/32):** Valores > 1.0 indicam que 64 bits foi mais lento. Valores < 1.0 indicam que 64 bits foi mais rápido.\n")
        f.write("- **Ambiente:** Python 32 bits ausente, portanto as métricas de Python são apenas para 64 bits.\n")
