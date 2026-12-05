# Vitality System — Rascunho Arquitetural (Revisão R1)

**Estado:** DRAFT — mapa revisto após inspeção de contratos.  
**Branch:** `feature/vitality-sys`  
**Blitz principal:** `Vitality_Sys.md`

Os arquivos em `doxoade/commands/vitality_sys/` são placeholders de arquitetura,
não uma implementação funcional.

## 1. Vista de componentes

```mermaid
flowchart TD
    CLI["Doxoade CLI"] --> CLIAdapter["cli.py"]
    IDE["Lite XL / Frameless"] --> IDEAdapter["ide_adapter.py"]
    MAIN["doxoade/__main__.py"] --> Startup["startup.py"]
    CLIAdapter --> Factory["factory.py"]
    IDEAdapter --> Factory
    Startup --> Factory
    Factory --> Service["service.py"]
    Service --> Scheduler["scheduler.py"]
    Service --> Questionnaire["questionnaire.py"]
    Service --> Storage["storage.py"]
    Service --> Analytics["analytics.py"]
    Storage --> Crypto["crypto.py"]
    Storage --> Repo["repository.py"]
    Analytics --> Renderer["renderer.py"]
    Analytics --> IDEAdapter
```

## 2. Limites e invariantes

- `factory.py` é o composition root e constrói a árvore de dependências.
- `startup.py` contém somente elegibilidade e fluxo do prompt automático.
- `__main__.py` recebe um hook pequeno; não contém lógica de domínio.
- `cli.py` e `ide_adapter.py` são adaptadores do mesmo serviço.
- `scheduler.py` calcula elegibilidade; não inicia daemon nem apresenta UI.
- `questionnaire.py` define resultado SUBMIT/SKIP/CANCEL; não importa Click/Lite XL.
- `service.py` orquestra casos de uso e não conhece transporte de IDE.
- `storage.py` deriva índices opacos e coordena cifra/repositório; não conhece SQL.
- `repository.py` é o único módulo autorizado a importar `sqlite3`.
- `crypto.py` fornece KEM/KDF/AEAD, envelope de DEK e índices HMAC.
- `analytics.py` processa apenas registros autorizados e descriptografados em memória.
- `renderer.py` apresenta modelos; não lê banco, chaves ou notas diretamente.
- Tokens de reserva permanecem em Python; a IDE recebe somente handle temporário.
- Nenhum dado pessoal vai para telemetria, logs ou cache persistente em claro.

## 3. Fluxo de check-in

```mermaid
sequenceDiagram
    participant Entry as CLI / IDE / Startup
    participant Factory as Factory
    participant Service as VitalityService
    participant Scheduler as Scheduler
    participant Storage as VitalityStorage
    participant Repo as SQLite Repository
    participant UI as Questionnaire Port

    Entry->>Factory: build_vitality_service()
    Factory-->>Entry: service
    Entry->>Service: begin_checkin(context, now)
    Service->>Scheduler: local_date + evaluate window
    Scheduler-->>Service: due / not due + window_closes_at
    Service->>Storage: get_daily_status(context, local_date, now)
    Storage->>Repo: expire leases + get slot status(HMAC)
    Repo-->>Storage: status / none
    Service->>Storage: reserve_daily_slot(context, date, lease_expiry)
    Storage->>Repo: reserve slot atomically
    Repo-->>Storage: random reservation token / none
    Storage-->>Service: reservation token
    Service-->>Entry: CheckInStartResult(session)
    Entry->>UI: collect submit / skip / cancel
    alt Submit
        UI-->>Entry: validated answers
        Entry->>Service: submit_checkin(session, answers)
        Service->>Storage: save_completed_checkin(...)
        Storage->>Storage: serialize + AEAD with active DEK
        Storage->>Repo: insert encrypted payload + completed
    else Skip
        Entry->>Service: skip_checkin(session)
        Service->>Repo: mark skipped atomically
    else Cancel
        Entry->>Service: cancel_checkin(session)
        Service->>Repo: release lease
    end
```

**Duas expirações distintas:**

- `window_closes_at`: fim da janela de elegibilidade definida pelo horário e tolerância.
- `lease_expires_at`: validade curta da reserva concorrente. Uma sessão abandonada
  expira e pode ser reivindicada novamente enquanto a janela ainda estiver aberta.

Pular fecha o slot como `skipped`; cancelar apenas libera a reserva; responder
grava payload cifrado e conclui o slot na mesma transação.

## 4. Arquitetura criptográfica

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

O KEM é executado ao criar/rotacionar a DEK, não em cada registro. A chave
privada ML-KEM fica sob o KeyProvider. A DEK é protegida pelo segredo KEM
derivado via KDF; os payloads são cifrados com AEAD.

O SQLite recebe somente:
- `checkin_slots`: slot_index HMAC, estado, hash de token e expiração do lease;
- `records`: record_id aleatório, context_index HMAC, versão da DEK, payload cifrado;
- `key_envelopes`: context_index HMAC, versão da DEK e envelope cifrado.

Datas, humor, energia, nota e context_id permanecem dentro do payload protegido.
Índices determinísticos reduzem exposição direta, mas ainda revelam igualdade e
padrões de acesso. Expiração do lease é metadado operacional em UTC.

## 5. Fluxo de consulta

```mermaid
flowchart TD
    Request["CLI heatmap / IDE Health"] --> Service["VitalityService"]
    Service --> Storage["VitalityStorage"]
    Storage --> Repo["SQLite Repository"]
    Repo --> Envelopes["Encrypted records + key envelopes"]
    Envelopes --> Storage
    Storage --> Crypto["Unwrap DEK + authenticate/decrypt"]
    Crypto --> Values["Authorized in-memory records"]
    Values --> Analytics["analytics.py"]
    Analytics --> Snapshot["Heatmap + TrendPoint + statistics DTO"]
    Snapshot --> CLI["renderer.py / CLI"]
    Snapshot --> IDE["IDE panel"]
```

A análise ocorre somente após autenticação e autorização. Notas não são enviadas
ao renderer de heatmap; o detalhe diário é uma ação separada e explícita.

## 6. Integrações do host

### CLI / boot
- Registrar `vitality-sys` no mapa lazy de `doxoade/cli.py`.
- Fornecer `vitality-sys checkin` para execução manual.
- `doxoade/__main__.py` chama `startup.py` somente como hook mínimo.
- Filtrar help/version, CI, autocompletion, stdin não interativo e comandos do
  próprio Vitality.
- Imports e abertura do banco ficam adiados até o check-in ser elegível.

### IDE / Frameless
- O botão aciona `ide_adapter.py`.
- O adaptador Python mantém a sessão/token de reserva em memória.
- Lua recebe somente identificador/handle opaco e temporário.
- Lite XL precisa consultar o scheduler por polling leve enquanto estiver aberto,
  sem daemon Python independente e sem bloquear a UI.
- Transporte IPC/processo ainda depende da inspeção do Doxly existente.

## 7. Placeholders e contratos

| Arquivo | Limite principal |
|---|---|
| `models.py` | Tipos, estados, decisões e DTOs; sem I/O |
| `config.py` | Preferências; sem dados pessoais |
| `scheduler.py` | Timezone/janela; sem banco ou UI |
| `questionnaire.py` | SUBMIT/SKIP/CANCEL e validação |
| `service.py` | Casos de uso; não conhece UI/SQL |
| `factory.py` | Construção de dependências |
| `startup.py` | Gate do prompt automático |
| `crypto.py` | KeyGen/KEM/KDF/AEAD/DEK/HMAC |
| `repository.py` | SQL/SQLite, slots, records e key envelopes |
| `storage.py` | Serialização, índices e coordenação criptográfica |
| `analytics.py` | Séries, heatmaps e estatística descritiva |
| `renderer.py` | Apresentação CLI |
| `cli.py` | Comandos Click |
| `ide_adapter.py` | Handles, polling e DTOs para Lite XL |
| `tests/README.md` | Matriz de testes |

## 8. Questões que continuam abertas

1. Backend ML-KEM e situação atual das erratas FIPS 203.
2. KDF/AEAD finais e KeyProvider disponível em cada plataforma do MVP.
3. Forma de backup/recuperação da chave privada e rotação de DEK.
4. Política DST para horários inexistentes/ambíguos.
5. Transporte existente entre Lite XL e Python.
6. Resolvedor de diretórios e formato de configuração canônicos.
7. Política de retenção e exportação.
8. Tamanho mínimo de amostra para correlação descritiva.

## 9. Critério de aprovação da Fase 0

- Os placeholders correspondem a esta arquitetura.
- O Blitz principal descreve os mesmos fluxos e fronteiras.
- SQLite aparece somente em `repository.py`.
- O ciclo de reserva, cancelamento, pulo e conclusão está definido.
- O token de reserva não atravessa a fronteira IDE/Lua.
- A composição de dependências e o gate de startup estão separados.
- Todos os métodos continuam marcados como DRAFT; não existe funcionalidade
  parcialmente implementada.
- Revisão local de sintaxe e diff ainda deverá ser realizada antes de iniciar
  a Fase 1.

