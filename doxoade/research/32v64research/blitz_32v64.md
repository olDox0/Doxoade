# doxoade/research/32v64research/blitz_32v64.md

# Blitz de Planejamento — `doxoade/research/32v64research/blitz_32v64.md`

> **Status:** rascunho para revisão pós-Fase 0
> **Data:** 2026-12-06
> **Autor:** olDox222
> **Local:** `doxoade/research/32v64research/`

---

## 1. Objetivo

Desenvolver um **harness de benchmark nativo** (Windows x64, sem virtualização) capaz de medir e comparar o desempenho de cargas canônicas executadas em **32 bits vs 64 bits**, nas linguagens **C** e **Python**, com validação por checksum, coleta automatizada de métricas e geração de relatório.

O entregável principal é o **pipeline reutilizável** — o resultado numérico do primeiro ciclo é consequência, não o produto final.

---

## 2. Escopo

### 2.1 Dentro do escopo

| Item | Decisão |
|---|---|
| Execução | Nativa no Windows 10 x64 (WOW64 para binários 32 bits) |
| Linguagens | C (MinGW-w64 `-m32`/`-m64`) e Python (interpretadores 32/64 bits, se disponíveis) |
| Cargas | `cpu_bound`, `mem_bound`, `ptr_heavy` |
| Métricas | wall time, CPU time, pico de RSS, page faults, context switches |
| Validação | checksum determinístico por execução; 32 == 64 obrigatório |
| Repetições | N ≥ 30, warm-up descartado, mediana + IQR |
| Saída | CSV bruto + relatório markdown + logs brutos |
| Toolchain | MinGW-w64 standalone extraído localmente (sem MSYS2, sem PATH global) |

### 2.2 Fora do escopo (por ora)

- QEMU / virtualização (inviável para user-mode no Windows; system-mode invalida medição)
- Comparação cross-OS
- Otimização dos benchmarks
- Análise estatística avançada (mediana/IQR basta no primeiro ciclo)
- Instalação automática de Python 32 bits (degradação graciosa: pula e registra)

### 2.3 Premissa a testar (não assumir como verdade)

A hipótese de que "32 bits é 10–25% mais rápido" **não é tratada como premissa**. O desenho separa os efeitos (CPU-bound vs memory-bound vs pointer-heavy) justamente para verificar em qual condição, se alguma, a vantagem aparece.

---

## 3. Ambiente alvo (levantado em 2026-12-06)

| Item | Valor | Implicação |
|---|---|---|
| CPU | Intel Celeron N2808 @ 1.58 GHz, 2C/2T | Sem HT; ruído de medição alto |
| RAM | 2 GB (~196 MB livres no momento da coleta) | Restrição crítica; swap pode contaminar |
| SO | Windows 10 Home 19045, x64 | WOW64 para binários 32 bits |
| Hypervisor | `CsHypervisorPresent: True` | **Precisa verificar**; se ativo, registrar como variável não-controlada |
| Pagefile | 1 GB, ~639 MB livres | Fixar tamanho antes da bateria |
| Energia | A verificar | Forçar "Alto desempenho" no `env_check.ps1` |

---

## 4. Fases

### Fase 0 — Rascunho e revisão da fundação

**Entrega:** documento de fundação com contratos de dados e decisões de design.

Congelar antes de codar:

1. **Contrato do CSV bruto** — colunas, unidades, tipos:
   ```
   workload, lang, bits, rep, wall_time_ms, cpu_time_ms,
   peak_rss_kb, page_faults, ctx_switches, checksum, valid, notes
   ```
2. **Contrato do log bruto** — formato `[timestamp] [level] [workload/bits/rep] mensagem`.
3. **Contrato do checksum** — algoritmo idêntico em C e Python (proposta: FNV-1a 64 bits).
4. **Definição de execução válida** — checksum bateu + exit code 0 + tempo plausível.
5. **Parâmetros fixos** — N, warm-up, tamanhos de entrada, seed.
6. **Estrutura de pastas** — confirmada como contrato.
7. **Degradação graciosa** — comportamento quando Python 32 bits ou toolchain 32 bits ausentes.

**Critério de saída:** documento revisado e aprovado.

---

### Fase 1 — `env_check.ps1`

**Entrega:** script que registra o ambiente e valida pré-condições.

Verifica e registra:
- Bits do Python atual (`struct.calcsize("P")*8`)
- Presença de Python 32 bits (caminho separado)
- Presença de `gcc` e suporte a `-m32`/`-m64`
- Estado do Hyper-V (`bcdedit /enum {current}`)
- Plano de energia ativo (`powercfg /getactivescheme`)
- Tamanho do pagefile
- Versão do SO, CPU, RAM
- Saída: `logs/env_<timestamp>.log`

**Critério de saída:** log gerado revela se o experimento é viável no estado atual e informa o escopo real da Fase 2.

---

### Fase 2 — `setup_toolchain.ps1`

**Entrega:** instalação/validação sob medida do toolchain.

Comportamento:
1. Checar `gcc` existente e suporte a `-m32`/`-m64`.
2. Se `-m32` indisponível, baixar MinGW-w64 standalone i686 (registrar URL + SHA256).
3. Extrair para `toolchain/mingw32/` (não versionado, não no PATH global).
4. Validar com `hello.c` compilado e executado em ambos os modos.
5. Registrar versões e caminhos em `logs/setup_<timestamp>.log`.

**Critério de saída:** `hello.c` compila e roda em 32 e 64 bits.

---

### Fase 3 — Workloads

**Entrega:** cargas canônicas em C e Python, com checksum.

| Workload | Carga | O que testa |
|---|---|---|
| `cpu_bound` | Loop numérico puro, sem alocação dinâmica | Diferença de registradores/instruções |
| `mem_bound` | Percorrer array grande | Largura de banda de memória, cache |
| `ptr_heavy` | Estrutura com muitos ponteiros (árvore/lista encadeada) | Pegada de memória de ponteiros, cache locality |

Cada workload:
- Recebe parâmetros fixos (tamanho, seed) via linha de comando ou constante.
- Produz checksum determinístico ao final.
- Tem versão C e Python **com o mesmo algoritmo e mesmo checksum esperado**.

**Critério de saída:** checksum 32 == 64 para cada workload, em cada linguagem.

---

### Fase 4 — `run_bench.py`

**Entrega:** orquestrador ponta a ponta.

Comportamento:
1. Lê matriz de configuração (workload × lang × bits × N).
2. Para cada combinação: executa N repetições como subprocesso, descarta warm-up.
3. Coleta métricas via `psutil.Process` (RSS, page faults, ctx switches) + `GetProcessTimes` (CPU time) + wall time.
4. Valida checksum e exit code; marca `valid`.
5. Escreve `results/raw_<timestamp>.csv` e `logs/run_<timestamp>.log`.
6. Gera `results/report_<timestamp>.md` com medianas, IQR, razão 64/32, status de checksum, avisos de ambiente.

**Critério de saída:** loop ponta a ponta fechado com uma carga (`cpu_bound`) e ambas as linguagens disponíveis.

---

### Fase 5 — Expansão

**Entrega:** pipeline generalizado.

Itens:
- Mais workloads (ex.: alocação dinâmica, I/O leve, recursão).
- Mais métricas (cache misses via ETW, se viável).
- Análise estatística além de mediana/IQR (se necessário).
- Documentação de uso e reprodutibilidade.
- Automação de múltiplas baterias (ex.: antes/depois de mudança de ambiente).

---

## 5. Estrutura de arquivos (contrato)

```
doxoade/research/32v64research/
├── PLANO.md                  # este documento
├── FUNDACAO.md               # Fase 0 (a criar)
├── env_check.ps1             # Fase 1
├── setup_toolchain.ps1       # Fase 2
├── build.ps1                 # Fase 3 (compilação C)
├── run_bench.py              # Fase 4
├── workloads/
│   ├── cpu_bound.c / .py
│   ├── mem_bound.c / .py
│   └── ptr_heavy.c / .py
├── toolchain/
│   └── mingw32/              # extraído pelo setup, não versionado
├── logs/
│   ├── env_<timestamp>.log
│   ├── setup_<timestamp>.log
│   └── run_<timestamp>.log
└── results/
    ├── raw_<timestamp>.csv
    └── report_<timestamp>.md
```

---

## 6. Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Hyper-V ativo distorce medições | Registrar no `env_check`; se possível, desativar temporariamente e documentar |
| 2 GB de RAM causa swap durante benchmark | Fixar pagefile; fechar processos; registrar page faults como métrica |
| Throttling térmico no Celeron | Monitorar `MaxClockSpeed` real; executar com ventilação; N alto + mediana |
| Python 32 bits ausente | Degradação graciosa: pula combinação e registra no relatório |
| Toolchain 32 bits indisponível | `setup_toolchain.ps1` resolve; se falhar, C 32 bits é pulado |
| Checksum divergente entre 32 e 64 bits | Marca execução como inválida; relatório destaca; investigação manual |
| Ruído de medição com 2 núcleos | N ≥ 30, mediana + IQR, registrar variância |

---

## 7. Decisões pendentes (a resolver na Fase 0)

1. Algoritmo de checksum definitivo (FNV-1a 64 bits é a proposta).
2. Tamanhos de entrada de cada workload.
3. N exato de repetições e quantas descartar como warm-up.
4. Comportamento exato em degradação graciosa (pular vs abortar).
5. Se `ctx_switches` entra no CSV desde a Fase 4 ou só na Fase 5.
6. Formato exato do relatório markdown (seções, tabelas).

---

# Plano Formal — Sistema de Experimentação `32v64research`

> **Status:** consolidado para implementação
> **Data:** 2026-12-07
> **Local:** `doxoade/research/32v64research/`
> **Baseado em:** Fase 0 (fundação), Fase 1 (env_check), Fase 2 (setup_toolchain), feedback do módulo de dependências

---

## 1. Objetivo

Desenvolver um **harness de benchmark nativo** (Windows x64, sem virtualização) para medir e comparar o desempenho de cargas canônicas executadas em **32 bits vs 64 bits**, em **C** e **Python**, com validação por checksum, coleta automatizada de métricas e relatório.

O entregável principal é o **pipeline reutilizável**. O resultado numérico do primeiro ciclo é consequência, não produto final.

---

## 2. Decisões de fundação (fechadas)

| Item | Decisão |
|---|---|
| Orquestração | **Python** (não PowerShell). Comandos nativos via `subprocess`. |
| Execução | Nativa no Windows (WOW64 para 32 bits). Sem QEMU/VM. |
| Checksum | **FNV-1a 64 bits**, implementação idêntica em C e Python. |
| Log | **ASCII puro** (sem acentos/travessões). |
| JSON | UTF-8 com `ensure_ascii=False`. |
| Relatório | Markdown UTF-8 (aberto em editor). |
| Modo de desenvolvimento | `DOXOADE_MODE=direct` para evitar wrapper interativo. |
| Hyper-V | Aceitar e registrar como variável não-controlada. |
| Pagefile | Monitorar; page faults como métrica primária. |
| Python 32 bits | Degradação graciosa (só 64 bits neste ciclo). |
| Toolchain 32 bits | WinLibs i686 (pacote mínimo ~108 MiB) via `doxoade dependece install-gcc`. |
| Toolchain 64 bits | w64devkit atual (já funcional). |
| PATH | Injetado apenas no processo do Doxoade, nunca no sistema. |
| Extração `.7z` | `py7zr` (biblioteca Python, sem dependência externa). |

---

## 3. Estrutura de arquivos (contrato)

```
doxoade/research/32v64research/
├── PLANO.md                    # este documento
├── FUNDACAO.md                 # contratos detalhados (Fase 0)
├── env_check.py                # Fase 1 (implementado)
├── setup_toolchain.py          # Fase 2 (implementado, delega ao dependency_mod)
├── build.py                    # Fase 3 (compilação C)
├── run_bench.py                # Fase 4 (orquestrador)
├── workloads/
│   ├── cpu_bound.c / .py
│   ├── mem_bound.c / .py
│   └── ptr_heavy.c / .py
├── logs/
│   ├── env_<ts>.log
│   ├── env_state_<ts>.json
│   ├── setup_<ts>.log
│   ├── toolchain_state_<ts>.json
│   ├── build_<ts>.log
│   ├── workload_manifest_<ts>.json
│   └── run_<ts>.log
├── results/
│   ├── raw_<ts>.csv
│   └── report_<ts>.md
└── thirdparty/                 # gerenciado pelo dependency_mod
    ├── w64devkit/              # 64 bits (existente)
    └── mingw32/                # 32 bits (WinLibs i686)
```

---

## 4. Módulo de dependências (integração)

### 4.1 Estrutura

```
doxoade/commands/dependency_mod/
├── __init__.py
├── cmd_dep_mod.py              # grupo Click `dependece`
└── installer.py                # download, extração (py7zr), PATH
```

### 4.2 Comandos

| Comando | Função |
|---|---|
| `doxoade dependece status` | Mostra estado do gcc 32 bits |
| `doxoade dependece install-gcc` | Baixa WinLibs i686, extrai, valida |
| `doxoade dependece install-gcc --force` | Reinstala mesmo se presente |

### 4.3 Decisões técnicas

- **Download:** WinLibs i686 `.7z` (~108 MiB), sem LLVM.
- **URL:** a ser fixada após confirmação na página de releases do GitHub (a tag `r3` retornou 404; usar `r1` ou a tag que contiver o asset).
- **SHA256:** fixado no código após download manual do `.sha256` correspondente.
- **Extração:** `py7zr` (puro Python, sem 7-Zip externo).
- **PATH:** `os.environ["PATH"]` apenas no processo; subprocessos herdam.
- **Validação:** compila **e executa** `hello.c`; compilar sem executar não prova WOW64.

### 4.4 Pendências do módulo

1. Confirmar URL exata do asset i686 na release correta.
2. Obter SHA256 do `.sha256` oficial.
3. Adicionar `py7zr` ao `requirements.txt`.

---

## 5. Fases (estado atual)

| Fase | Artefato | Status |
|---|---|---|
| **0** — Fundação | `PLANO.md`, `FUNDACAO.md` | ✅ Consolidado |
| **1** — `env_check.py` | `env_state_<ts>.json` | ✅ Implementado e validado |
| **2** — `setup_toolchain.py` | `toolchain_state_<ts>.json` | ⚠️ Implementado; bloqueado pelo download do WinLibs |
| **3** — Workloads | `workload_manifest_<ts>.json` | ⏳ Aguardando Fase 2 |
| **4** — `run_bench.py` | `raw_<ts>.csv`, `report_<ts>.md` | ⏳ Aguardando Fase 3 |
| **5** — Expansão | — | ⏳ Futuro |

---

## 6. Contratos de dados

### 6.1 `env_state_<ts>.json` (Fase 1 — validado)

```json
{
  "os": { "name", "version", "release", "build", "architecture", "uptime_min" },
  "cpu": { "name", "cores", "threads", "max_mhz" },
  "ram": { "total_kb", "free_kb" },
  "python_atual": { "bits", "version", "path" },
  "python32": null,
  "gcc": { "path", "version", "m32_ok", "m64_ok" },
  "hypervisor": { "launch_type", "cs_hypervisor", "ativo" },
  "energia": { "plano" },
  "pagefile": { "total_mb", "used_mb", "free_mb" },
  "avisos": [ { "tag", "msg" } ],
  "timestamp": "...",
  "script_version": "0.1.0"
}
```

### 6.2 `toolchain_state_<ts>.json` (Fase 2 — a validar)

```json
{
  "modo": "w64devkit_64 + winlibs_32",
  "gcc64": { "path": "...", "ok": true },
  "gcc32": { "path": "...", "ok": true },
  "python32": null,
  "avisos": [],
  "timestamp": "...",
  "script_version": "0.1.0"
}
```

### 6.3 `workload_manifest_<ts>.json` (Fase 3 — a criar)

```json
{
  "cpu_bound": {
    "32": { "bin": "bin/cpu_bound_32.exe", "checksum_esperado": "0x..." },
    "64": { "bin": "bin/cpu_bound_64.exe", "checksum_esperado": "0x..." },
    "valido": true
  },
  "mem_bound": { ... },
  "ptr_heavy": { ... }
}
```

### 6.4 CSV bruto (Fase 4 — a criar)

```
workload,lang,bits,rep,wall_time_ms,cpu_time_ms,peak_rss_kb,page_faults,checksum,valid,notes
```

### 6.5 Log bruto (todas as fases)

```
[YYYY-MM-DDTHH:MM:SS.mmm] [LEVEL] [contexto] mensagem
```

---

## 7. Workloads (tamanhos reduzidos)

| Workload | Carga | Tamanho (C) | Memória estimada |
|---|---|---|---|
| `cpu_bound` | Loop numérico puro | 10⁷ iterações | ~0 |
| `mem_bound` | Percorrer array | 10⁶ `int32` | ~4 MB |
| `ptr_heavy` | Lista encadeada | 10⁵ nós | ~1.6 MB (C), ~10 MB (Python) |

**Regra:** medir RAM livre antes de cada bateria; registrar no relatório. Se livre < 150 MB, abortar com aviso.

---

## 8. Checksum FNV-1a 64 bits (contrato fixo)

```python
def fnv1a_64(data: bytes) -> int:
    h = 0xcbf29ce484222325
    for b in data:
        h ^= b
        h = (h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return h
```

- Entrada: bytes do **resultado** da workload (não do input).
- Saída: inteiro 64 bits, representado como `0x` + 16 hex no CSV.
- Implementação idêntica em C (`uint64_t`) e Python.

---

## 9. Riscos e mitigações (atualizado)

| Risco | Estado | Mitigação |
|---|---|---|
| Hyper-V ativo | **Confirmado** | Aceitar e registrar como não-controlado |
| RAM livre ~200 MB | **Confirmado crítico** | Workloads reduzidos; page faults como métrica primária |
| Pagefile 641 MB usado em repouso | **Confirmado** | Monitorar; registrar no relatório |
| Python 32 bits ausente | **Confirmado** | Degradação graciosa (só 64 bits) |
| Toolchain 32 bits ausente | **Em resolução** | `doxoade dependece install-gcc` (WinLibs i686) |
| 7-Zip ausente | **Confirmado** | `py7zr` (puro Python) |
| URL do WinLibs instável | **Confirmado** | Fixar URL após confirmação manual |
| Throttling térmico | Não testado | N≥30, mediana + IQR, ventilação |

---

## 10. Protocolo de trabalho

```
PLANO.md (este documento)
   ↓
Rascunho (placeholders + ideias no código, por fase)
   ↓
Feedback do rascunho
   ↓
Revisão do PLANO.md
   ↓
Próxima fase
```

O rascunho **não é implementação final** — é o desenho do sistema no geral, com ideias anotadas em comentários. As fases revisam o sistema conforme avançam.

---

## 11. Próximos passos imediatos

1. **Resolver o download do WinLibs i686:**
   - Acessar a página de releases do GitHub manualmente.
   - Localizar o asset `winlibs-i686-*.7z` (~108 MiB) na tag correta.
   - Copiar a URL exata e o SHA256.
   - Atualizar `WINLIBS_URL` e `WINLIBS_SHA256` no `installer.py`.
2. **Adicionar `py7zr`** ao `requirements.txt` e substituir `_extrair_7z` pela versão com `py7zr`.
3. **Rodar `doxoade dependece install-gcc`** e validar `gcc32_ok: True`.
4. **Rodar `setup_toolchain.py`** e gerar `toolchain_state_<ts>.json` válido.
5. **Prosseguir para a Fase 3** (workloads).

---

## 12. Critério de conclusão da Fase 2

A Fase 2 está concluída quando:

1. `doxoade dependece status` mostra `gcc32_ok: True`.
2. `setup_toolchain.py` gera `toolchain_state_<ts>.json` com `gcc32.ok = true` e `gcc64.ok = true`.
3. O log da Fase 2 registra o caminho absoluto de ambos os compiladores.
4. Os avisos de degradação (Python 32 bits, Hyper-V) estão registrados.

---

*Este plano é o documento de referência. Qualquer desvio deve ser registrado aqui antes de prosseguir.*
