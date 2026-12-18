# Relatório de Teste da Hybrid Engine (mmap)

*Gerado em hybrid_engine_test_20261210_195807.csv*

## 1. Wall Time (ms)

| M_NOS | Worker 32 (ms) | Worker 64 (ms) | Razão (64/32) |
|---|---|---|---|
| 100000 | 32.29 | 40.47 | 1.25x |
| 1000000 | 340.63 | 420.60 | 1.23x |
| 10000000 | 3563.19 | 4615.35 | 1.30x |

## 2. Comparação com o Modelo de Pipes (Fase 6.3)

| M_NOS | Pipes 32 (ms) | mmap 32 (ms) | Ganho (Pipes/mmap) |
|---|---|---|---|
| 100000 | 62.15 | 32.29 | 1.92x |
| 1000000 | 400.75 | 340.63 | 1.18x |
| 10000000 | 3665.02 | 3563.19 | 1.03x |

## 3. Conclusão
A engine com mmap deve apresentar um ganho sobre o modelo de pipes, especialmente em tamanhos menores, onde o overhead fixo do pipe é proporcionalmente maior. O ganho absoluto em wall time valida a escolha do mmap.
