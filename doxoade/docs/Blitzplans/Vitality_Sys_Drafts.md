# Vitality System — Rascunho Arquitetural

**Estado:** DRAFT — referência visual da Fase 0.  
**Branch:** `feature/vitality-sys`  
**Blitz principal:** `Vitality_Sys.md`

Este documento mostra a composição dos sistemas antes da implementação. Os
arquivos em `doxoade/commands/vitality_sys/` são placeholders com contratos e
assinaturas; não constituem uma versão funcional.

## 1. Vista geral

```mermaid
flowchart TD
    CLI["Doxoade CLI"] --> CLIAdapter["cli.py"]
    IDE["Lite XL / Frameless"] --> IDEAdapter["ide_adapter.py"]
    BOOT["doxoade/__main__.py"] --> Service["service.py"]
    CLIAdapter --> Service
    IDEAdapter --> Service
    Service --> Scheduler["scheduler.py"]
    Service --> Questionnaire["questionnaire.py"]
    Service --> Storage["storage.py"]
    Service --> Analytics["analytics.py"]
    Storage --> Crypto["crypto.py"]
    Storage --> Repository["repository.py"]
    Analytics --> Renderer["renderer.py"]
    Renderer --> CLI
    Analytics --> IDEAdapter
```

## 2. Fronteiras e invariantes

- `service.py` é a fronteira dos casos de uso.
- `cli.py` e `ide_adapter.py` são adaptadores; não possuem regras de domínio.
- `scheduler.py` calcula vencimento; não inicia daemon nem coleta respostas.
- `questionnaire.py` define validação/porta de interação; não importa UI concreta.
- `storage.py` coordena cifra e repositório; não conhece SQL.
- `repository.py` é o único arquivo autorizado a importar `sqlite3`.
- `crypto.py` define contratos; o backend concreto será escolhido na Fase 2.
- `analytics.py` recebe valores já autorizados em memória; não lê banco nem chaves.
- `renderer.py` apresenta modelos; não calcula estatísticas nem acessa notas por conta própria.
- O hook de `__main__.py` apenas solicita ao serviço uma verificação não intrusiva.
- O botão Health no Frameless aciona o adaptador IDE; Lua não acessa banco ou chaves.

## 3. Fluxo de check-in

```mermaid
sequenceDiagram
    participant Entry as CLI/IDE/Boot
    participant Service as VitalityService
    participant Scheduler as Scheduler
    participant Repo as Repository
    participant UI as Questionnaire Port
    participant Store as Storage/Crypto

    Entry->>Service: evaluate_prompt(context, now)
    Service->>Scheduler: evaluate_checkin(...)
    Scheduler-->>Service: due / not due
    Service->>Repo: reserve_daily_slot(...)
    Repo-->>Service: reservation result
    Service-->>Entry: prompt allowed / already handled
    Entry->>UI: collect answers or skip
    UI-->>Entry: answers / skip
    Entry->>Service: submit / skip
    Service->>Store: save protected record
    Store->>Repo: persist encrypted envelope
```

A sequência é conceitual. Na implementação, a reserva diária deverá ser
transacional e nenhuma resposta poderá ser gravada antes de passar pela camada
criptográfica. O detalhe final de aquisição/finalização do slot será fechado
nas Fases 1–2.

## 4. Fluxo de consulta

```mermaid
flowchart TD
    Request["CLI heatmap / IDE Health"] --> Service["VitalityService"]
    Service --> Storage["VitalityStorage"]
    Storage --> Repo["SQLite Repository"]
    Repo --> Envelope["Encrypted envelopes"]
    Envelope --> Storage
    Storage --> Crypto["Authenticate + decrypt"]
    Crypto --> Values["Authorized in-memory records"]
    Values --> Analytics["analytics.py"]
    Analytics --> DTO["Heatmap + statistics DTO"]
    DTO --> Renderer["renderer.py / IDE panel"]
```

A consulta só entrega registros após autenticação criptográfica. Não registrar
payload descriptografado em logs, cache persistente ou telemetria.

## 5. Placeholders por arquivo

| Arquivo | Contrato previsto | Não deve fazer |
|---|---|---|
| `models.py` | Objetos e enums do domínio | I/O, SQL, UI |
| `config.py` | Ler/salvar preferências | Guardar notas/respostas |
| `scheduler.py` | Calcular janela e próximo horário | Daemon, UI, banco |
| `questionnaire.py` | Validar e coordenar perguntas por Protocol | Importar Click/Lite XL |
| `crypto.py` | KEM, AEAD, KDF e key-provider abstraídos | Criptografia própria |
| `repository.py` | SQLite, schema, transações e índices opacos | Descriptografar ou renderizar |
| `storage.py` | Serializar/cifrar/recuperar | SQL ou UI |
| `analytics.py` | Agregações e tendências descritivas | SQL, chaves ou diagnóstico |
| `renderer.py` | Heatmap Rich/textual | Persistência ou regras de domínio |
| `service.py` | Orquestração e casos de uso | Acoplar-se a CLI/IDE concreta |
| `cli.py` | Comandos Click | SQL, criptografia ou scheduler próprio |
| `ide_adapter.py` | DTO/operações controladas para IDE | IPC não validado, SQL ou chaves |
| `tests/README.md` | Matriz de testes | Dados de saúde reais |

## 6. Contratos ainda em aberto

1. Formato de configuração e resolvedor canônico de diretórios.
2. Backend ML-KEM-768, AEAD, KDF e armazenamento seguro de chaves.
3. Representação física do envelope e índice HMAC para idempotência.
4. Modelo de transação para estados pending/completed/skipped.
5. Protocolo de comunicação real entre Lite XL e Python.
6. Paletas/legenda e dimensões finais do heatmap.
7. Política explícita de retenção, exportação, backup e exclusão.

## 7. Critério de saída da Fase 0

- Todos os arquivos-base têm caminho, docstring, imports planejados e assinaturas.
- Limites entre UI, domínio, storage, repository e crypto estão claros.
- SQLite aparece somente em `repository.py`.
- O mapa visual e o Blitz concordam com os placeholders.
- Placeholders são identificados como DRAFT e não executam lógica funcional.
- Nenhuma dependência criptográfica ou mudança no boot/CLI/Lua foi introduzida.
- A estrutura passa por compilação sintática sem afirmar que o módulo funciona.

Após a revisão dos rascunhos, a Fase 1 implementará modelos, configuração e scheduler.
