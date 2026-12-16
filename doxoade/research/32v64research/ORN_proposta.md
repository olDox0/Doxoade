# Relatório de Contexto: Sistema de Pesquisa 32v64 e Módulo de Dependências

**Projeto:** Doxoade — Research & Dependency Management  
**Data:** 12 de Dezembro de 2026  
**Autor:** olDox222  
**Propósito:** Fornecer contexto completo para o assistente do ORN realizar a experimentação de 32 bits no backend de IA.

---

## 1. Resumo Executivo

Este relatório documenta a infraestrutura construída no projeto Doxoade para investigar o comportamento de sistemas de 32 bits em ambientes Windows x64. O trabalho produziu dois artefatos principais:

1. **Módulo de Dependências (`dependency_mod`):** sistema de download, extração e validação de toolchains, com foco em compiladores 32 bits.
2. **Harness de Pesquisa (`32v64research`):** pipeline completo de benchmark, medição de footprint, análise de cache e teste de sistema híbrido.

A conclusão central da pesquisa é que **o 32 bits não é mais rápido** em processamento quando o overhead de IPC é eliminado, mas é **menor** (em RAM e disco) e **mais portátil**. Essa conclusão é a base para a experimentação no ORN: o objetivo não é velocidade, é **footprint**.

---

## 2. Módulo de Dependências (`doxoade.commands.dependency_mod`)

### 2.1. Propósito

Gerenciar toolchains e dependências do Doxoade sem poluir o PATH global do sistema. O módulo baixa, extrai e valida compiladores, registrando o estado em JSON para consumo por outras fases.

### 2.2. Estrutura

```
doxoade/commands/dependency_mod/
├── __init__.py
├── cmd_dep_mod.py          # Grupo Click `dependece`
├── installer.py            # Download, extração, validação, PATH
└── extract_minimal.py      # Extração seletiva de .7z
```

### 2.3. Comandos disponíveis

| Comando | Função |
|---|---|
| `doxoade dependece status` | Mostra estado do gcc 32 bits |
| `doxoade dependece install-gcc` | Baixa WinLibs i686, extrai, valida |
| `doxoade dependece install-gcc --force` | Reinstala mesmo se presente |
| `doxoade dependece self-test` | Valida instalação ponta a ponta |

### 2.4. Decisões técnicas críticas

| Decisão | Motivo |
|---|---|
| **PATH injetado apenas no processo** (`os.environ`) | Evita poluir o sistema; subprocessos herdam |
| **Validação compila + executa** | Compilar sem executar não prova WOW64 funcional |
| **`py7zr` como fallback** | 7-Zip externo tem BCJ2; `py7zr` não suporta BCJ2, mas é puro Python |
| **Extrações seletivas** | Evita extrair 735 MB de ferramentas não usadas |
| **Caminho curto para o toolchain** (`C:\mingw32`) | MinGW não lida bem com espaços no caminho do linker |

### 2.5. Estado atual do ambiente

```json
{
  "gcc32": { "path": "C:\\mingw32\\mingw32\\bin\\i686-w64-mingw32-gcc.exe", "ok": true },
  "gcc64": { "path": "...\\thirdparty\\w64devkit\\bin\\gcc.exe", "ok": true },
  "python32": null,
  "hypervisor": { "ativo": true },
  "energia": { "plano": "Alto desempenho" },
  "pagefile": { "total_mb": 1183, "used_mb": 641 }
}
```

---

## 3. Harness de Pesquisa (`32v64research`)

### 3.1. Propósito

Pipeline de benchmark e medição de footprint para comparar 32 vs 64 bits em cargas canônicas. O entregável é o **procedimento reutilizável**, não apenas os números.

### 3.2. Estrutura

```
32v64research/
├── env_check.py            # Fase 1: diagnóstico de ambiente
├── setup_toolchain.py      # Fase 2: validação do toolchain
├── build.py                # Fase 3: compilação das workloads
├── run_bench.py            # Fase 4: orquestrador de benchmark
├── run_sweep.py            # Fase 5: sweep de tamanho
├── run_streaming.py        # Fase 6.2: streaming e quantização
├── hybrid_orchestrator.py  # Fase 6.3: híbrido com pipes
├── test_hybrid_engine.py   # Fase 7: híbrido com mmap
├── test_stress.py          # Fase 8: estresse multidimensional
├── workloads/              # Cargas em C e Python
├── bin/                    # Binários compilados
├── logs/                   # Logs e estados JSON
├── results/                # CSVs e relatórios
└── hybrid_engine/          # Engine híbrida (mmap + eventos)
```

### 3.3. Workloads implementadas

| Workload | Carga | O que testa |
|---|---|---|
| `cpu_bound` | Loop numérico puro (10⁷ iterações) | Diferença de registradores/instruções |
| `mem_bound` | Percorrer array contíguo (10⁶ int32) | Largura de banda de memória, cache |
| `ptr_heavy` | Lista encadeada (10⁵–10⁷ nós) | Pegada de ponteiros, cache locality |
| `streaming` | Buffer contíguo em janelas (10⁵–10⁷) | Largura de banda pura |
| `ptr_heavy_param` | Lista encadeada parametrizável | Sweep de tamanho |

### 3.4. Contrato de checksum (FNV-1a 64 bits)

Toda workload produz um checksum determinístico do resultado. O checksum é idêntico em C e Python, o que permite validar que 32 e 64 bits fizeram o mesmo trabalho.

```c
uint64_t fnv1a_64(const uint8_t *data, size_t len) {
    uint64_t h = 0xcbf29ce484222325ULL;
    for (size_t i = 0; i < len; i++) { h ^= data[i]; h *= 0x100000001b3ULL; }
    return h;
}
```

---

## 4. Resultados Experimentais (Fases 4–8)

### 4.1. Benchmark inicial (Fase 4)

| Workload | C 32 (ms) | C 64 (ms) | Razão | Vencedor |
|---|---|---|---|---|
| `cpu_bound` | 73.05 | 40.55 | 0.56x | **64 bits** (~44% mais rápido) |
| `mem_bound` | 97.40 | 56.58 | 0.58x | **64 bits** (~42% mais rápido) |
| `ptr_heavy` | 77.19 | 86.30 | 1.12x | **32 bits** (~12% mais rápido) |

### 4.2. Sweep de tamanho (Fase 5)

| M_NOS | C 32 (ms) | C 64 (ms) | Razão | Vencedor |
|---|---|---|---|---|
| 10³ | 29.86 | 198.31 | 6.64x | 32 bits |
| 10⁵ | 64.51 | 89.46 | 1.39x | 32 bits |
| 10⁶ | 388.38 | 892.18 | 2.30x | 32 bits |
| 10⁷ | 3655.22 | 10263.94 | 2.81x | 32 bits |

**Três regimes identificados:**
1. **Alocação** (10³–5×10⁴): 32 bits vence por 6.6x (custo do `malloc`).
2. **Cache** (10⁵–2×10⁵): 32 bits vence por 1.4x (lista cabe no L2).
3. **Largura de banda** (5×10⁵–10⁷): 32 bits vence por 2–3x (metade dos bytes).

### 4.3. Streaming e quantização (Fase 6.2)

| TAM | Tipo | C 32 (ms) | C 64 (ms) | Razão |
|---|---|---|---|---|
| 10⁷ | int32 | 371 | 340 | 0.92x |
| 10⁷ | int16 | 323 | 298 | 0.92x |
| 10⁷ | int8 | 282 | 254 | 0.90x |

**Conclusão:** em cargas contíguas, o 64 bits empata ou vence ligeiramente. A vantagem do 32 bits no `ptr_heavy` é **específica do ponteiro**, não da arquitetura.

### 4.4. Engine híbrida com `mmap` (Fase 7)

| Tamanho | Pipes 32 (ms) | mmap 32 (ms) | Ganho | mmap 64 (ms) | Razão 64/32 |
|---|---|---|---|---|---|
| 10⁵ | 62.15 | 31.34 | 2x | 30.69 | 0.98x |
| 10⁶ | 400.75 | 333.08 | 1.2x | 321.61 | 0.97x |
| 10⁷ | 3665.02 | 3550.12 | 1.03x | 3589.46 | 1.01x |

**Conclusão:** com o IPC otimizado (`mmap` + eventos nomeados), os tempos de 32 e 64 bits se **igualam**. O ganho anterior do 32 bits era um artefato do overhead de IPC.

### 4.5. Teste de estresse (Fase 8)

O teste crashou ao atingir o limite de RAM (50M nós em 64 bits = ~1.6 GB). Isso confirmou que o ambiente tem um teto físico intransponível. A informação obtida é que **o empate do 64 bits dura até onde a RAM permite**, e o limite não foi atingido por falta de processamento, mas por falta de memória.

---

## 5. Conclusões Consolidadas

### 5.1. O que o 32 bits NÃO é

- **Não é mais rápido** em processamento quando o IPC é otimizado.
- **Não é uma vantagem arquitetural** intrínseca para cargas pointer-heavy (a diferença era medição, não arquitetura).

### 5.2. O que o 32 bits É

- **Menor:** o RSS do 32 bits é ~metade do 64 bits para estruturas com ponteiros (confirmado no sweep: 161 MB vs 317 MB em 10⁷ nós).
- **Mais portátil:** roda em sistemas de 32 bits, em hardware antigo, em ambientes com RAM limitada.
- **Mais adequado para edge:** em dispositivos com 2 GB de RAM (como o Amaranth), o 32 bits permite mais streams simultâneos ou mais dados em cache.

### 5.3. Recomendação para o ORN

O branch 32 bits do ORN deve focar em **footprint**, não em velocidade. As métricas relevantes são:
- **Tamanho do binário** (`llama-cli.exe` 32 vs 64).
- **Peak RSS** (runtime puro + modelo de 100MB).
- **Viabilidade no Amaranth** (RSS total < 1.5 GB).
- **Funcionalidade** (mesma saída com seed fixa).

A performance será pior (10–30%), mas isso é aceitável se o sistema **couber** no Amaranth. O NeuralXP prova que é possível.

---

## 6. Lições Aprendidas (para o assistente do ORN)

| Lição | Detalhe |
|---|---|
| **Caminho sem espaços é obrigatório** | O linker do MinGW quebra com espaços no caminho. Use `C:\mingw32` (não `C:\Users\...\Projeto OADE\...`). |
| **PATH do processo, não do sistema** | Injete o `bin` do compilador no `os.environ["PATH"]` do subprocesso, não no PATH global. |
| **`mmap` + eventos nomeados** | IPC com `mmap` + `CreateEventW`/`WaitForSingleObject` é ~2x mais rápido que pipes em cargas pequenas. |
| **BCJ2 no 7z** | O `py7zr` não suporta BCJ2. Use 7-Zip externo para extrair `.7z` do WinLibs. |
| **Ruído do Hyper-V** | Hyper-V ativo distorce `wall time`. Mediana de 30 repetições ajuda, mas o `cpu_time` seria mais estável. |
| **RAM é o teto real** | Com 2 GB de RAM, 50M nós em 64 bits (~1.6 GB) crasha. O limite não é arquitetural, é físico. |

---

## 7. Artefatos de Referência

| Arquivo | Conteúdo |
|---|---|
| `results/raw_20261210_133555.csv` | Benchmark inicial (Fase 4) |
| `results/sweep_20261210_142204.csv` | Sweep de tamanho (Fase 5) |
| `results/streaming_20261210_150754.csv` | Streaming e quantização (Fase 6.2) |
| `results/hybrid_20261210_152355.csv` | Híbrido com pipes (Fase 6.3) |
| `results/hybrid_engine_test_20261210_195807.csv` | Híbrido com mmap (Fase 7) |
| `results/stress_*.csv` | Teste de estresse (Fase 8) |
| `report_analise_qualitativa.md` | Análise qualitativa (3 regimes) |
| `report_os_tres_regimes.md` | Documentação dos 3 regimes |
| `report_quatizacao_streaming.md` | Quantização e streaming |

---

## 8. Próximos Passos no ORN (Branch 32 bits)

1. **Build do llama.cpp 32 bits** com as flags do NeuralXP (`-march=core2`, `-DGGML_BMI2=OFF`).
2. **Medir o binário** (`llama-cli.exe` 32 vs 64).
3. **Medir o RSS** (runtime puro + modelo de 100MB).
4. **Validar a saída** (mesmo prompt, mesma seed).
5. **Documentar** os resultados no branch `experiment/32bit`.

**Critério de sucesso:** RSS total com modelo de 100MB < 1.5 GB (viável no Amaranth com folga).

---

*Documento gerado em 12/12/2026. Este relatório é a base para a experimentação de 32 bits no ORN e deve ser lido em conjunto com os CSVs e relatórios referenciados.*
