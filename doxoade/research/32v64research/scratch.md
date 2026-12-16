# Fase 0 (extensão) — Pseudocódigo dos sistemas no geral

> Documento de desenho. Pseudocódigo com ideias anotadas. Não é implementação.
> Referência: `PLANO.md`, contratos da fundação (FNV-1a 64 bits fixado).

---

## 0. Visão geral do pipeline

```
[Fase 1] env_check.ps1
      │  produz: logs/env_<ts>.log + env_state.json (fatos do ambiente)
      ▼
[Fase 2] setup_toolchain.ps1
      │  lê: env_state.json
      │  produz: toolchain/mingw32/, logs/setup_<ts>.log, toolchain_state.json
      ▼
[Fase 3] build.ps1 + workloads/*
      │  lê: toolchain_state.json
      │  produz: bin/<workload>_<bits>.exe, checksums esperados (manifest)
      ▼
[Fase 4] run_bench.py
      │  lê: env_state.json, toolchain_state.json, manifest de workloads
      │  produz: results/raw_<ts>.csv, logs/run_<ts>.log, results/report_<ts>.md
      ▼
[Fase 5] expansão (mesmos contratos, mais workloads/métricas)
```

**Princípio:** cada fase produz um **artefato de estado** (JSON ou log) que a fase seguinte consome. Nenhuma fase relê o ambiente por conta própria — ela lê o estado registrado. Isso evita divergência entre o que foi detectado e o que foi usado.

**Ideia anotada:** os arquivos `*_state.json` são a "memória" do pipeline. Se uma fase falhar, a próxima sabe exatamente o que tinha disponível. `[IDEIA: versionar o schema desses JSONs desde a Fase 1, para não quebrar compatibilidade na Fase 5]`

---

## 1. `env_check.ps1` — Fase 1

```
função main():
    ts = timestamp()
    log = abrir_log("logs/env_" + ts + ".log")
    estado = dicionário vazio

    registrar(log, "INFO", "iniciando env_check")

    # --- SO e hardware ---
    estado.os        = Get-ComputerInfo(selecionar: OsName, OsVersion, OsBuildNumber, OsArchitecture)
    estado.cpu       = Get-CimInstance(Win32_Processor) → {name, cores, threads, max_clock}
    estado.ram_total = Get-CimInstance(Win32_ComputerSystem).TotalPhysicalMemory
    estado.ram_livre = Get-CimInstance(Win32_OperatingSystem).FreePhysicalMemory

    # --- bits do Python atual ---
    estado.python_atual = executar("python -c 'import struct,sys; print(struct.calcsize(\"P\")*8)'")
    estado.python_versao = executar("python --version")
    # [IDEIA: procurar Python 32 bits em caminhos conhecidos (Program Files (x86)\Python*)
    #  e registrar se existe, sem tentar instalar]

    # --- toolchain existente ---
    estado.gcc_path  = where("gcc")            # pode ser vazio
    se estado.gcc_path != vazio:
        estado.gcc_versao  = executar("gcc --version")
        estado.gcc_m32_ok  = testar_compilacao("hello.c", "-m32")  # compila E executa
        estado.gcc_m64_ok  = testar_compilacao("hello.c", "-m64")
    senão:
        estado.gcc_m32_ok = false
        estado.gcc_m64_ok = false

    # --- hypervisor ---
    estado.hyperv_launch = executar("bcdedit /enum {current}") → filtrar hypervisorlaunchtype
    estado.hyperv_ativo  = (hyperv_launch == "Auto") e (CsHypervisorPresent == true)
    # [IDEIA: distinguir VBS/Core Isolation de Hyper-V "clássico"; ambos afetam medição,
    #  mas o relatório deve dizer qual]

    # --- energia ---
    estado.plano_energia = executar("powercfg /getactivescheme")
    # [IDEIA: propor troca para "Alto desempenho" mas NÃO trocar automaticamente;
    #  registrar a atual e avisar se não for a recomendada]

    # --- pagefile ---
    estado.pagefile = Get-CimInstance(Win32_PageFileUsage) → {allocated, current_usage}
    # [IDEIA: registrar se é gerenciado pelo sistema ou fixo; se fixo, o tamanho]

    # --- persistir ---
    escrever_json("logs/env_state_" + ts + ".json", estado)
    registrar_resumo(log, estado)   # linhas legíveis + avisos (WARN) para riscos

    fechar_log()
    retornar estado
```

**Saídas:**
- `logs/env_<ts>.log` — legível, com `WARN` para cada risco detectado (Hyper-V ativo, Python 32 ausente, gcc sem `-m32`).
- `logs/env_state_<ts>.json` — consumido pelas fases 2 e 4.

**Ideias anotadas:**
- `[IDEIA: teste de compilação "hello.c" deve compilar E executar; compilar sem executar não prova WOW64 funcional]`
- `[IDEIA: registrar o timestamp do boot e uptime; benchmark em máquina recém-ligada tem serviços de boot ativos]`
- `[PENDENTE: env_check aborta se Hyper-V ativo, ou só avisa? Proposta: só avisa e registra]`

---

## 2. `setup_toolchain.ps1` — Fase 2

```
função main():
    estado_env = ler_json("logs/env_state_<último>.json")
    ts = timestamp()
    log = abrir_log("logs/setup_" + ts + ".log")
    estado_tc = dicionário vazio

    registrar(log, "INFO", "iniciando setup_toolchain")

    # --- caso 1: gcc existente já cobre -m32 e -m64 ---
    se estado_env.gcc_m32_ok e estado_env.gcc_m64_ok:
        estado_tc.modo = "reutilizar_gcc_existente"
        estado_tc.gcc32 = estado_env.gcc_path
        estado_tc.gcc64 = estado_env.gcc_path
        registrar(log, "INFO", "gcc existente cobre ambos os modos")

    # --- caso 2: precisa de toolchain 32 bits standalone ---
    senão se não estado_env.gcc_m32_ok:
        estado_tc.modo = "instalar_mingw32_standalone"

        # [IDEIA: URL e SHA256 fixos no script, não descobertos em runtime.
        #  Reprodutibilidade > "sempre pegar a última versão"]
        pacote = { url: "<URL fixa MinGW-w64 i686 standalone>",
                   sha256: "<hash fixo>",
                   destino: "toolchain/mingw32/" }

        baixar(pacote.url, "tmp/")
        se sha256("tmp/") != pacote.sha256:
            registrar(log, "ERROR", "checksum do pacote não confere")
            abortar()   # [PENDENTE: abortar ou tentar URL alternativa?]

        extrair("tmp/", pacote.destino)
        estado_tc.gcc32 = pacote.destino + "bin/i686-w64-mingw32-gcc.exe"
        estado_tc.gcc64 = estado_env.gcc_path   # 64 bits usa o existente, se houver
        # [IDEIA: se não houver gcc 64 bits, baixar o par x86_64 do MESMO release,
        #  para manter consistência de versão entre 32 e 64]

        # --- validação obrigatória: compilar E executar hello.c ---
        ok32 = testar_compilacao(estado_tc.gcc32, "hello.c")
        ok64 = testar_compilacao(estado_tc.gcc64, "hello.c")
        se não (ok32 e ok64):
            registrar(log, "ERROR", "validação falhou: 32=" + ok32 + " 64=" + ok64)
            # [PENDENTE: abortar ou registrar degradação?]

    # --- Python 32 bits ---
    se estado_env.python32_existe:
        estado_tc.python32 = estado_env.python32_path
    senão:
        estado_tc.python32 = null
        registrar(log, "WARN", "Python 32 bits ausente; combinações Python/32 serão puladas")

    escrever_json("logs/toolchain_state_" + ts + ".json", estado_tc)
    fechar_log()
    retornar estado_tc
```

**Ideias anotadas:**
- `[IDEIA: o script NUNCA altera PATH global. Os caminhos ficam no toolchain_state.json e o build/run usam caminho absoluto]`
- `[IDEIA: guardar o SHA256 do compilador extraído (não só do .7z) para detectar corrupção pós-extração]`
- `[PENDENTE: política de falha — abortar vs degradar. Proposta: degradar e registrar, exceto se NENHUM compilador funcionar]`

---

## 3. Workloads — Fase 3

### 3.1 Contrato comum a toda workload (C e Python)

```
entrada:  parâmetros fixos (tamanho, seed) — via argv ou constante compilada
processo:
    1. gerar/consumir dados deterministicamente (mesma seed → mesmos dados)
    2. executar a carga
    3. calcular resultado (ex.: soma acumulada, vetor final)
    4. checksum = FNV1a_64(bytes(resultado))
saída:    stdout = "checksum=0x<16hex> tempo_interno_ms=<float>"
exit:     0 se sucesso
```

**Ideia anotada:** `[IDEIA: a workload NÃO mede o próprio tempo para o CSV — o runner mede por fora. O tempo interno serve só como sanity check e para detectar se o processo foi morto no meio]`

### 3.2 FNV-1a 64 bits (contrato fixado)

```
função fnv1a_64(bytes):
    h = 0xcbf29ce484222325
    para cada b em bytes:
        h = h XOR b
        h = (h * 0x100000001b3) mod 2^64
    retornar h
```

Implementação idêntica em C (`uint64_t`) e Python (`& 0xFFFFFFFFFFFFFFFF` a cada passo). Sem biblioteca externa.

### 3.3 `cpu_bound`

```
C:
    int64 acc = 0
    para i de 0 até N_ITER:
        acc = (acc + i*7 + 3) mod 2^63   # operação inteira, sem alocação
    resultado = acc
    checksum = fnv1a_64(bytes(resultado))

Python:
    acc = 0
    para i em range(N_ITER):
        acc = (acc + i*7 + 3) & 0x7FFFFFFFFFFFFFFF
    resultado = acc
    checksum = fnv1a_64(resultado.to_bytes(8, 'little'))
```

`[PENDENTE: N_ITER — proposta 10^8, validar tempo no Celeron]`

### 3.4 `mem_bound`

```
C:
    int32 arr[TAM]  # TAM = 10^7 proposto
    preencher arr com padrão determinístico (seed)
    soma = 0
    para rep de 0 até N_PASSES:
        para i de 0 até TAM:
            soma += arr[i]
    checksum = fnv1a_64(bytes(soma))

Python:
    # [IDEIA: Python puro com list é lento demais para 10^7; considerar array('i')
    #  ou numpy? numpy muda a natureza do benchmark. Decidir na revisão]
    arr = [padrão determinístico] * TAM
    soma = sum(arr) * N_PASSES
    checksum = fnv1a_64(soma.to_bytes(...))
```

`[PENDENTE: usar array('i') do stdlib para Python, para comparar maçãs com maçãs]`
`[PENDENTE: TAM e N_PASSES — 10^7 × 10 pode estourar RAM em 32 bits]`

### 3.5 `ptr_heavy`

```
C:
    struct Node { int valor; Node* proximo; }
    construir lista de M nós (M = 10^6 proposto)
    percorrer N_PASSES vezes, acumulando valor
    checksum = fnv1a_64(bytes(acumulado))

Python:
    # [IDEIA: lista encadeada em Python puro é caríssima (objetos, refcount).
    #  Alternativas: simular com índices em list (mais justo) ou aceitar o custo.
    #  Decidir na revisão — essa é a workload mais sensível à escolha]
```

`[PENDENTE crítico: como implementar ptr_heavy em Python de forma comparável ao C]`
`[PENDENTE: M e N_PASSES vs 2 GB de RAM]`

### 3.6 `build.ps1`

```
função main():
    estado_tc = ler_json("logs/toolchain_state_<último>.json")
    manifest = dicionário vazio

    para cada workload em [cpu_bound, mem_bound, ptr_heavy]:
        se estado_tc.gcc32 != null:
            compilar(estado_tc.gcc32, workload + ".c", "-m32", "-O2",
                     saída="bin/" + workload + "_32.exe")
            manifest[workload]["32"] = { bin: "...", bits: 32 }
        se estado_tc.gcc64 != null:
            compilar(estado_tc.gcc64, workload + ".c", "-m64", "-O2",
                     saída="bin/" + workload + "_64.exe")
            manifest[workload]["64"] = { bin: "...", bits: 64 }

    # validar checksum esperado: rodar cada binário uma vez e comparar 32 vs 64
    para cada workload no manifest:
        se ambos 32 e 64 existem:
            cs32 = executar_e_extrair_checksum(manifest[workload]["32"].bin)
            cs64 = executar_e_extrair_checksum(manifest[workload]["64"].bin)
            se cs32 != cs64:
                registrar("ERROR", "checksum divergente em " + workload)
                manifest[workload]["valido"] = false
            senão:
                manifest[workload]["checksum_esperado"] = cs32
                manifest[workload]["valido"] = true

    escrever_json("logs/workload_manifest_<ts>.json", manifest)
```

**Ideia anotada:** `[IDEIA: -O2 fixo para todos; otimização é parte do contrato, não variável]`

---

## 4. `run_bench.py` — Fase 4

```
função main():
    env  = ler_json(env_state mais recente)
    tc   = ler_json(toolchain_state mais recente)
    mani = ler_json(workload_manifest mais recente)
    ts   = timestamp()

    log   = abrir_log("logs/run_" + ts + ".log")
    csv   = abrir_csv("results/raw_" + ts + ".csv")
    escrever_cabecalho(csv, ["workload","lang","bits","rep",
                             "wall_time_ms","cpu_time_ms","peak_rss_kb",
                             "page_faults","checksum","valid","notes"])

    resultados = []

    para cada workload no mani onde mani[workload].valido:
        para cada lang em ["c", "python"]:
            para cada bits em [32, 64]:

                binário = resolver_binário(workload, lang, bits, mani, tc)
                se binário == null:
                    registrar(log, "WARN", "combinação ausente: " + workload + "/" + lang + "/" + bits)
                    escrever_csv(csv, {..., valid: false, notes: "combinacao_ausente"})
                    continuar

                # --- warm-up ---
                para w de 1 até WARMUP_N:
                    executar(binário)   # descarta

                # --- medições ---
                para rep de 1 até N_REP:
                    processo = iniciar(binário)   # subprocesso
                    p = psutil.Process(processo.pid)

                    t0 = perf_counter()
                    stdout, stderr = capturar(processo)
                    t1 = perf_counter()

                    wall = (t1 - t0) * 1000
                    cpu  = processo.cpu_times().user + processo.cpu_times().system
                    rss  = p.memory_info().peak_wset / 1024   # KB
                    pf   = p.memory_info().page_faults
                    cs   = extrair_checksum(stdout)

                    valid = (processo.returncode == 0) e
                            (cs == mani[workload].checksum_esperado)
                    notes = ""
                    se processo.returncode != 0: notes += "exit_" + returncode + ";"
                    se cs != esperado:           notes += "checksum_mismatch;"

                    linha = {workload, lang, bits, rep, wall, cpu, rss,
                             pf, cs, valid, notes}
                    escrever_csv(csv, linha)
                    resultados.adicionar(linha)
                    registrar(log, "INFO", formatar(linha))

    fechar_csv(csv)
    gerar_relatorio(resultados, env, tc, "results/report_" + ts + ".md")
    fechar_log()
```

### 4.1 `gerar_relatorio()`

```
função gerar_relatorio(resultados, env, tc, caminho):
    md = abrir(caminho)

    escrever(md, "# Relatório de benchmark 32v64 — " + ts)
    escrever(md, "## Ambiente")
    escrever(md, tabela_de(env))     # SO, CPU, RAM, hyperv, energia, pagefile

    escrever(md, "## Toolchain")
    escrever(md, tabela_de(tc))

    escrever(md, "## Resultados (mediana e IQR)")
    para cada (workload, lang):
        agrupar resultados válidos por bits
        mediana32, iqr32 = estatisticas(grupo32.wall_time_ms)
        mediana64, iqr64 = estatisticas(grupo64.wall_time_ms)
        razão = mediana64 / mediana32
        escrever(md, linha_tabela(workload, lang, mediana32, iqr32,
                                  mediana64, iqr64, razão))

    escrever(md, "## Validação de checksum")
    se todos os pares 32/64 bateram:
        escrever(md, "✓ Todos os checksums 32 == 64.")
    senão:
        escrever(md, "✗ Divergências detectadas — ver logs.")

    escrever(md, "## Avisos de ambiente")
    se env.hyperv_ativo: escrever(md, "- Hyper-V ativo: medições podem estar distorcidas")
    se env.plano_energia != "Alto desempenho": escrever(md, "- Plano de energia não é Alto desempenho")
    se tc.python32 == null: escrever(md, "- Python 32 bits ausente: combinações puladas")

    escrever(md, "## Como analisar manualmente")
    escrever(md, "CSV bruto: results/raw_" + ts + ".csv")
    escrever(md, "Log de execução: logs/run_" + ts + ".log")
    fechar(md)
```

**Ideias anotadas:**
- `[IDEIA: o runner mede wall time por fora; o tempo interno da workload só serve para detectar processo morto no meio]`
- `[IDEIA: warm-up roda e descarta — mas registrar no log que rodou, para auditoria]`
- `[IDEIA: outliers extremos são marcados em notes, não descartados silenciosamente]`
- `[PENDENTE: ctx_switches entra na Fase 4 ou só na Fase 5?]`

---

## 5. Resumo dos `[PENDENTE]` para a revisão da Fase 0

1. `env_check` aborta se Hyper-V ativo, ou só avisa? *(proposta: só avisa)*
2. `setup_toolchain` degrada ou aborta em falha de validação? *(proposta: degrada, exceto se nenhum compilador funcionar)*
3. N_ITER de `cpu_bound` — 10⁸ é viável no Celeron?
4. TAM e N_PASSES de `mem_bound` — 10⁷ × 10 cabe em 2 GB?
5. M e N_PASSES de `ptr_heavy` — 10⁶ nós cabe em 2 GB?
6. Como implementar `ptr_heavy` em Python de forma comparável ao C?
7. `mem_bound` em Python: `list` puro, `array('i')`, ou outro?
8. `ctx_switches` na Fase 4 ou 5?
9. N_REP=30 e WARMUP=3 confirmados?
10. Formato exato do relatório markdown (seções acima são proposta).

---

## 6. Feedback esperado do rascunho

O rascunho acima é o **desenho do sistema no geral**. O feedback dele deve responder:

- As fases estão bem separadas? Alguma dependência circular?
- Os `*_state.json` são suficientes como "memória" entre fases?
- O contrato de workload (C e Python idênticos) é realista para `ptr_heavy`?
- A degradação graciosa está no lugar certo (setup vs run)?
- Falta algum artefato de estado?

Com esse feedback, revisamos o `PLANO.md` e só então codamos a Fase 1.

---


