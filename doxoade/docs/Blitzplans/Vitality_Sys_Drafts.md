# Vitality System — Rascunho Arquitetural (Revisão R1)

**Estado:** DRAFT — mapa revisto após inspeção de contratos e integração Lite XL.
**Branch:** `feature/vitality-sys`
**Blitz principal:** `Vitality_Sys.md`

Os arquivos em `doxoade/commands/vitality_sys/` são placeholders arquiteturais,
não uma implementação funcional.

## 1. Vista de componentes

```mermaid
flowchart TD
    CLI["Doxoade CLI"] --> Factory["factory.py"]
    MAIN["doxoade/__main__.py"] --> Startup["startup.py"]
    Startup --> Factory
    Factory --> Service["service.py"]
    Service --> Scheduler["scheduler.py"]
    Service --> Questionnaire["questionnaire.py"]
    Service --> Storage["storage.py"]
    Storage --> Crypto["crypto.py"]
    Storage --> Repo["repository.py"]
    Service --> Analytics["analytics.py"]
    Analytics --> Renderer["renderer.py"]
    Renderer --> CLI
    IDE["Lite XL / Frameless"] --> HUD["13d_frameless_hud.lua"]
    HUD --> Launcher["_run_async / command dispatcher"]
    Launcher --> CLI
    IPC["01_ipc_dispatcher.lua + .ipc_queue"] -. "acionamento Lua" .-> HUD
    Future["ide_adapter.py (opcional)"] -. "painel nativo futuro" .-> Service
```

No MVP, o Frameless chama os mesmos comandos CLI; não existe segundo conjunto
de regras de questionário ou análise. O adaptador nativo é opcional e fica
condicionado à existência de um canal bidirecional seguro.

## 2. Integração Lite XL confirmada

### 2.1 Mecanismos encontrados

- `template/01_ipc_dispatcher.lua` monitora `.ipc_queue`, lê comandos
  `doxoade:...` e chama `command.perform`.
- `lite_xl_process.py` possui `send_to_running_instance`, que escreve na fila
  IPC caminhos/ações específicos já suportados.
- `template/13d_frameless_hud.lua` registra comandos via `command.add` e
  possui `_run_async` para lançar subcomandos Doxoade.

O mecanismo existente permite acionar comandos, mas não fornece um canal
genérico de resposta estruturada bidirecional.

### 2.2 Estratégia do MVP

1. O botão Health chama `doxoade vitality-sys checkin --source=ide`,
   `timeline` ou `heatmap` pelo launcher do Frameless.
2. Os comandos usam o mesmo `VitalityService`, armazenamento e renderer do CLI.
3. `--source=ide` preserva a origem do check-in sem mudar o modelo de dados.
4. O destino da saída (console/terminal/painel disponível) será comprovado
   numa PoC da Fase 6.
5. O CLI executa todo o check-in dentro de um único processo Python.
6. Tokens de reserva, chaves e payloads não atravessam a fila IPC.
7. O gatilho periódico enquanto Lite XL estiver aberto será desenhado na Fase 6;
   não iniciar daemon Python nem criar subprocesso a cada frame.

O painel nativo com request/response poderá ser construído posteriormente.
O placeholder `ide_adapter.py` fica reservado a essa extensão; não é necessário
para o primeiro launcher.

## 3. Fronteiras e invariantes do núcleo

- `factory.py` é o composition root e constrói a árvore de dependências.
- `startup.py` contém somente elegibilidade e fluxo do prompt automático.
- `__main__.py` recebe um hook pequeno; não contém lógica de domínio.
- `cli.py` é o adaptador CLI para o mesmo serviço.
- `scheduler.py` calcula elegibilidade; não inicia daemon nem apresenta UI.
- `questionnaire.py` define SUBMIT/SKIP/CANCEL; não importa Click/Lite XL.
- `service.py` orquestra casos de uso.
- `storage.py` deriva índices opacos e coordena cifra/repositório; não conhece SQL.
- `repository.py` é o único módulo autorizado a importar `sqlite3`.
- `crypto.py` fornece KEM/KDF/AEAD, envelope de DEK e índices HMAC.
- `analytics.py` processa apenas registros autorizados em memória.
- `renderer.py` apresenta modelos; não acessa banco ou chaves.
- Tokens de reserva permanecem em Python; nunca serializar para Lua.

## 4. Fluxo de check-in

```mermaid
sequenceDiagram
    participant Entry as CLI / Startup / Frameless
    participant Factory as Factory
    participant Service as VitalityService
    participant Scheduler as Scheduler
    participant Storage as VitalityStorage
    participant Repo as SQLite Repository
    participant UI as Questionnaire Port

    Entry->>Factory: build_vitality_service()
    Factory-->>Entry: service
    Entry->>Service: begin_checkin(context, now)
    Service->>Scheduler: local date + evaluate window
    Scheduler-->>Service: due / not due + window_closes_at
    Service->>Storage: get_daily_status(context, date, now)
    Storage->>Repo: expire leases + get slot status(HMAC)
    Repo-->>Storage: status / none
    Service->>Storage: reserve_daily_slot(context, date, lease_expiry)
    Storage->>Repo: reserve slot atomically
    Repo-->>Storage: reservation token / none
    Storage-->>Service: token stays in Python
    Service-->>Entry: check-in session in same process
    Entry->>UI: collect submit / skip / cancel
    alt Submit
        UI-->>Entry: validated answers
        Entry->>Service: submit_checkin(session, answers)
        Service->>Storage: encrypt + commit completed
        Storage->>Repo: encrypted payload + completed atomically
    else Skip
        Entry->>Service: skip_checkin(session)
        Service->>Repo: mark skipped atomically
    else Cancel
        Entry->>Service: cancel_checkin(session)
        Service->>Repo: release lease
    end
```

A janela `window_closes_at` define elegibilidade (horário + tolerância).
O lease `lease_expires_at` é uma reserva curta. Pular fecha o slot; cancelar
libera a reserva; responder grava o payload cifrado e conclui o slot na mesma
transação.

## 5. Arquitetura criptográfica

```mermaid
flowchart TD
    KEM["ML-KEM keypair por contexto"] --> KE["Encaps(context public key)"]
    KE --> SS["Shared secret"]
    SS --> KDF["KDF + salt + domain separation"]
    KDF --> KEK["KEK"]
    DEK["Random DEK por contexto/key generation"] --> WRAP["AEAD wrap DEK"]
    KEK --> WRAP
    WRAP --> KeyEnvelope["Key envelope versionado"]
    DEK --> RecordAEAD["AEAD + nonce único por registro"]
    RecordAEAD --> Ciphertext["Encrypted record payload"]
    KeyEnvelope --> Repo["Repository"]
    Ciphertext --> Repo
    KP["KeyProvider: private key + index key"] --> KEM
    KP --> IDX["HMAC index derivation"]
    IDX --> Repo
```

O KEM é executado ao criar/rotacionar a DEK, não em cada registro. O KeyProvider
protege a chave privada. A DEK é envolvida com AEAD usando KEK derivada do segredo
KEM; payloads são cifrados com AEAD.

O SQLite recebe somente:
- `checkin_slots`: slot_index HMAC, estado, hash de token e expiração do lease;
- `records`: record_id aleatório, context_index HMAC, versão da DEK e payload;
- `key_envelopes`: context_index HMAC, versão da DEK e envelope cifrado.

Datas, humor, energia, notas e context_id permanecem no payload cifrado. Índices
HMAC ainda revelam igualdade/padrões de acesso; não significam metadados zero.

## 6. Fluxo de consulta

```mermaid
flowchart TD
    Request["CLI heatmap / Frameless action"] --> Service["VitalityService"]
    Service --> Storage["VitalityStorage"]
    Storage --> Repo["SQLite Repository"]
    Repo --> Envelopes["Encrypted records + key envelopes"]
    Envelopes --> Storage
    Storage --> Crypto["Unwrap DEK + authenticate/decrypt"]
    Crypto --> Values["Authorized in-memory records"]
    Values --> Analytics["analytics.py"]
    Analytics --> Snapshot["Heatmap + TrendPoint + statistics"]
    Snapshot --> Renderer["renderer.py"]
    Renderer --> CLI["CLI / IDE-launched command"]
```

Nenhuma nota pessoal será incluída automaticamente no heatmap. A consulta de
detalhes do dia será uma ação separada e explícita.

## 7. Placeholders e contratos

| Arquivo | Limite principal |
|---|---|
| `models.py` | Tipos, estados, invariantes e DTOs; sem I/O |
| `payload_codec.py` | JSON UTF-8 versionado para CheckIn; sem pickle, I/O ou cifra |
| `config.py` | Preferências; sem dados pessoais |
| `scheduler.py` | Timezone/janela/lease; sem banco ou UI |
| `questionnaire.py` | SUBMIT/SKIP/CANCEL e validação |
| `service.py` | Casos de uso; sem acoplamento a UI/SQL |
| `factory.py` | Composition root |
| `startup.py` | Gate de prompt automático |
| `crypto.py` | KeyGen/KEM/KDF/AEAD/DEK/HMAC |
| `repository.py` | SQL/SQLite, slots, records e key envelopes |
| `storage.py` | Serialização, índices e coordenação criptográfica |
| `analytics.py` | Séries, heatmaps e estatística descritiva |
| `renderer.py` | Apresentação CLI |
| `cli.py` | Comandos Click, incluindo check-in manual |
| `ide_adapter.py` | Extensão futura de painel nativo, fora do MVP |
| `tests/README.md` | Matriz de testes |

## 8. Questões para a Fase 6

1. Onde `_run_async` entrega stdout/stderr na versão/plataforma suportada?
2. O heatmap será aberto no terminal ou em painel do Lite XL no MVP?
3. Como o gatilho periódico informa à IDE que o check-in venceu sem polling pesado?
4. O mecanismo IPC de arquivo deve ganhar uma resposta estruturada ou basta lançar comandos?
5. Qual é o fallback equivalente ao helper Windows `start ... cmd /c` em Linux?

## 9. Contratos definidos na Fase 1\n\n- Preferências em `~/.doxoade/vitality/settings.json`, com override opcional por `DOXOADE_CONFIG_HOME`; não gravar configuração dentro do projeto.\n- JSON de configuração com `schema_version=1`; arquivo ausente retorna defaults desabilitados, versão desconhecida ou conteúdo inválido falha fechado.\n- Defaults: módulo desabilitado, horário/fuso não configurados, tolerância de 60 minutos e lease de 300 segundos; ambos são ajustáveis.\n- `zoneinfo.ZoneInfo` usa identificadores IANA; `tzdata` é dependência para plataformas sem base IANA nativa, especialmente Windows.\n- Horário DST ambíguo escolhe `fold=0`; horário inexistente avança pelo tamanho do gap. A janela é semiaberta `[início, fechamento)` e a tolerância é duração real medida em UTC.\n- Alterar fuso não reescreve payloads históricos; o novo fuso vale para avaliações futuras.\n- Payload CheckIn é JSON UTF-8 determinístico, schema 1, chaves estritas e sem pickle.\n- Correlação descritiva exige ao menos cinco pares e não implica causalidade ou diagnóstico.\n\n## 10. Critério de aprovação da Fase 0

- Placeholders e Blitz concordam com os contratos.
- SQLite aparece somente em `repository.py`.
- Janela de elegibilidade e lease são estados separados.
- O ciclo iniciar/responder/pular/cancelar está definido.
- O token de reserva não cruza Lua/IPC.
- A integração Frameless reutiliza comandos CLI no MVP.
- Painel nativo é extensão, não dependência do primeiro launcher.
- Todos os métodos permanecem DRAFT.
- Revisão local de sintaxe e diff ainda deverá ser executada antes da Fase 1.
