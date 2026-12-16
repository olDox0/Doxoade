# Blitz — Doxoade Vitality System

**Caminho do módulo:** `doxoade/commands/vitality_sys/`
**Documento:** `doxoade/docs/Blitzplans/Vitality_Sys.md`
**Branch de trabalho:** `feature/vitality-sys`
**Base inicial:** `main` — commit `bace342317bb1221ea20d153a172999a6015d5d9`
**Estado:** Fases 0 e 1 concluídas; Fase 1 validada no Windows em 05/12/2026 (20 testes unitários aprovados).
**Protocolo de desenvolvimento:** `doxoade/docs/Protocols/ProDeNov.md`

---

## 1. Objetivo

Desenvolver o **Doxoade Vitality System (`vitality_sys`)**, um subsistema opcional de acompanhamento periódico do bem-estar do desenvolvedor.

O sistema coleta respostas voluntárias, armazena os registros de forma protegida, produz análises históricas e disponibiliza os resultados pelo CLI e pela IDE Lite XL/Frameless.

O Vitality deve funcionar como serviço independente. No MVP, o Frameless será um launcher para os mesmos comandos CLI; uma interface nativa bidirecional fica como extensão posterior, pois o IPC atual é de acionamento e não define resposta estruturada.

O nome `health` não será reutilizado: o Doxoade já possui `doxoade health`, comando destinado à auditoria da qualidade do código.

## 2. Escopo funcional aprovado

### 2.1 Questionário inicial

O check-in diário terá três campos:

| Campo | Tipo | Regra |
|---|---|---|
| Humor | Inteiro | Escala de 0 a 10 |
| Energia | Inteiro | Escala de 0 a 10 |
| Nota do dia | Texto livre | Opcional |

A escala será consistente: 0 representa o nível mínimo e 10 o máximo do indicador. A interface deve explicar a escala sem sugerir que exista uma interpretação clínica universal.

Regras de interação:

- O desenvolvedor pode responder ou pular o check-in.
- A nota do dia pode permanecer vazia.
- Humor e energia devem ser validados no intervalo de 0 a 10.
- Nenhuma resposta é obrigatória para continuar usando o Doxoade.
- Pular não será convertido em nota zero.
- Ausência de registro não será interpretada como resposta negativa.
- Uma submissão diária deve ser única por contexto, mesmo que CLI e IDE estejam abertos ao mesmo tempo.
- A origem da interação (`cli` ou `ide`) poderá ser registrada como metadado protegido.

No primeiro ciclo, o questionário será diário. A configuração de horário deverá ser explícita; o módulo não deve começar a interromper o desenvolvedor antes de existir uma configuração válida.

### 2.2 Agendamento

O scheduler verificará o horário configurado quando o CLI ou a IDE iniciar/ficar disponível. O MVP não terá daemon próprio e não prometerá despertar o Doxoade quando ele estiver fechado.

Política inicial:

1. Usar o fuso horário local configurado/detectado.
2. Verificar se o horário diário já foi atingido.
3. Permitir uma janela de tolerância configurável para check-in atrasado.
4. Consultar o estado do dia antes de apresentar o questionário.
5. Permitir somente uma resposta concluída ou uma ação de pular por dia e contexto.
6. Se a janela de tolerância expirar, não acumular perguntas antigas; o próximo check-in será no próximo ciclo.
7. Tratar mudanças de fuso horário e horário de verão sem duplicar registros.
8. Usar uma operação atômica para impedir que CLI e IDE reivindiquem simultaneamente o mesmo check-in.

A configuração deverá contemplar, no mínimo: módulo habilitado, horário diário, fuso horário e tolerância. O valor padrão de horário permanece configurável pelo usuário; não será inventado no código.

### 2.3 Comportamento não intrusivo

O gancho de inicialização não poderá bloquear o uso normal do Doxoade.

Não apresentar o questionário em situações como:

- `--help`, `--version`, autocompletion e comandos de diagnóstico de inicialização;
- execução sem terminal interativo, entrada redirecionada ou saída automatizada;
- ambiente de CI/automação;
- execução explicitamente não interativa;
- comandos do próprio grupo `vitality-sys`, evitando prompts recursivos.

Falhas do Vitality devem ser registradas sem interromper o comando principal do Doxoade. O usuário poderá desabilitar o check-in sem desinstalar o módulo.

## 3. Arquitetura e limites de responsabilidade

O núcleo será independente das interfaces. A estrutura inicial proposta é:

```text
doxoade/commands/vitality_sys/
├── __init__.py
├── cli.py
├── models.py
├── config.py
├── scheduler.py
├── questionnaire.py
├── service.py
├── crypto.py
├── storage.py
├── repository.py
├── analytics.py
└── renderer.py
```

Responsabilidades:

| Arquivo | Responsabilidade |
|---|---|
| `__init__.py` | API pública mínima do pacote |
| `cli.py` | Grupo Click e comandos `vitality-sys` |
| `models.py` | Modelos, enums e validações de domínio |
| `config.py` | Leitura, validação e persistência das preferências |
| `scheduler.py` | Cálculo de vencimento, tolerância e idempotência |
| `questionnaire.py` | Fluxo de perguntas e validação das respostas |
| `service.py` | Orquestração entre scheduler, questionário, storage e analytics |
| `crypto.py` | Interfaces criptográficas, envelope encryption e gestão de chaves |
| `storage.py` | Serialização, criptografia e operações de alto nível sobre registros |
| `repository.py` | Único ponto de acesso SQL/SQLite, schema e transações |
| `analytics.py` | Agregações e estatísticas dos registros autorizados |
| `renderer.py` | Renderização textual dos indicadores e heatmaps |
| `ide_adapter.py` | API/DTO controlada para integração com Lite XL/Frameless |
| `tests/README.md` | Matriz inicial de testes por componente |

A separação de SQL em `repository.py` segue o ProDeNov: os outros módulos não devem abrir conexões nem executar SQL diretamente. Os módulos de UI também não terão acesso direto ao banco.

Cada arquivo deverá permanecer focado e, conforme o ProDeNov, abaixo do limite de 50 KB. Dividir um módulo somente quando a responsabilidade ou o tamanho justificarem.

### 3.1 Fluxo de dados

```text
CLI / IDE
    │
    ▼
Interface Adapter
    │
    ▼
Vitality Service
    ├── Scheduler
    ├── Questionnaire
    ├── Storage
    │     ├── Crypto
    │     └── Repository
    └── Analytics
            │
            ▼
        Renderer / DTO
```

As interfaces recebem modelos/DTOs controlados pelo serviço. Nenhuma camada deverá compartilhar conexão SQLite, chave criptográfica ou objeto interno de armazenamento com a outra.

## 4. Contratos de dados

### 4.1 Registro conceitual

O modelo lógico deverá comportar:

| Campo | Finalidade |
|---|---|
| `record_id` | Identificador aleatório do registro |
| `timestamp_utc` | Instante da resposta |
| `local_date` | Data local usada para a regra diária |
| `timezone` | Fuso considerado no check-in |
| `mood` | Humor de 0 a 10 |
| `energy` | Energia de 0 a 10 |
| `daily_note` | Nota opcional |
| `source` | CLI ou IDE |
| `context_id` | Contexto ao qual o registro pertence |
| `schema_version` | Versão do formato |

Esses campos descrevem o modelo lógico. Dados pessoais e temporais deverão ser criptografados antes da persistência. A estrutura física do banco deverá manter o mínimo de metadados em claro.

### 4.2 Estado do check-in

O sistema deverá diferenciar:

- concluído: existem respostas válidas;
- pulado: o desenvolvedor escolheu não responder;
- pendente/em andamento: estado transitório, com expiração segura;
- ausente: nenhum registro dentro da janela — inferido pela ausência, nunca convertido em zero.

Pular não gera um registro de humor/energia. O estado de pulo pode ser contabilizado separadamente, sem registrar conteúdo que o desenvolvedor não forneceu.

### 4.3 Idempotência e concorrência

A chave lógica de unicidade será o contexto + data local. A estratégia física deverá evitar expor a data de check-in em texto claro: avaliar identificador determinístico derivado por HMAC com chave de índice protegida.

As operações de reivindicação e conclusão devem ser transacionais. Uma segunda interface deverá receber o estado atual (já concluído, pulado ou em andamento) e não abrir um segundo questionário concorrente.

## 5. Criptografia e proteção dos dados

### 5.1 Algoritmo pós-quântico

A intenção original de usar Kyber será implementada usando o padrão **ML-KEM**, formalizado pelo NIST no FIPS 203. A proposta inicial é ML-KEM-768.

ML-KEM é um mecanismo de encapsulamento de chaves (KEM), não um algoritmo de criptografia de registros. Portanto, não será usado diretamente para cifrar notas ou linhas SQLite.

Antes de congelar a implementação, a Fase 2 deverá revisar o estado atual das erratas do FIPS 203 e testar a conformidade do backend escolhido. O próprio NIST publicou uma nota sobre uma questão identificada para correção futura; a implementação deverá seguir a publicação e suas atualizações vigentes, não uma cópia antiga do Kyber.

### 5.2 Envelope encryption proposto

1. Gerar uma chave de dados aleatória (DEK) por contexto e geração de chave.
2. Criar/guardar um par ML-KEM-768 para o contexto.
3. Encapsular um segredo para a chave pública ML-KEM.
4. Derivar uma chave de proteção (KEK) por KDF aprovada, com contexto e versão vinculados.
5. Proteger a DEK com AEAD.
6. Usar a DEK para criptografar cada payload com nonce único.
7. Validar autenticação/integridade antes de entregar dados ao serviço.

A escolha concreta de AEAD e do backend de KDF será fechada na Fase 2, com base em implementação mantida, disponibilidade multiplataforma, vetores de teste, licença e dependências. AES-256-GCM ou ChaCha20-Poly1305 são candidatos; não implementar criptografia própria.

O cabeçalho criptográfico deverá guardar versão do formato, identificadores de algoritmo, salt/nonce, encapsulamento ML-KEM, material de chave envolvido e demais campos necessários à recuperação. Dados autenticados associados (AAD) deverão vincular versão do schema, contexto e identificador do registro.

### 5.3 Custódia de chaves

A chave privada ML-KEM não poderá ficar em texto claro ao lado do banco. Criar uma abstração de key provider para permitir integração com armazenamento seguro do sistema operacional e, quando necessário, proteção por segredo fornecido pelo usuário com KDF resistente a ataques de força bruta.

A implementação deverá falhar de forma explícita quando não puder proteger a chave privada; nunca fazer fallback silencioso para armazenamento em texto claro.

Planejar rotação de chaves, backup/recuperação e migração de formato desde a primeira versão do envelope. Testar perda de chave, arquivo corrompido, chave incompatível, nonce inválido e autenticação falha.

### 5.4 Limites de segurança

Criptografia local em repouso não protege os dados enquanto o usuário está logado e o processo está desbloqueado, nem compensa comprometimento do sistema operacional, malware ou captura de memória.

ML-KEM não autentica a identidade de uma pessoa nem substitui autorização de acesso. Compartilhamento remoto, sincronização multiusuário, assinatura digital e ingestão centralizada ficam fora do MVP e exigirão protocolo específico.

Não gravar humor, energia, nota, chaves, segredo compartilhado ou payload descriptografado em logs, mensagens de erro, telemetria ou arquivos temporários sem proteção.

## 6. Armazenamento e contextos

### 6.1 Persistência

Usar SQLite como backend inicial, encapsulado exclusivamente por `repository.py`. O banco será separado da telemetria do Timeline e não reutilizará `command_history` ou `events`.

O caminho físico será resolvido pelo mecanismo global de diretórios do Doxoade, com um espaço dedicado ao Vitality. Não fixar caminho dependente de Windows; manter compatibilidade Windows/Linux.

A configuração de agendamento não deverá conter respostas ou notas pessoais. Backups de dados devem permanecer criptografados. Exportação descriptografada será uma ação explícita, com aviso e destino escolhido pelo usuário.

### 6.2 Isolamento de contextos

O modelo deverá suportar contextos identificados, mas o MVP terá somente o contexto pessoal local ativado por padrão.

Contextos adicionais (por exemplo, contextos de produção) precisarão de:

- identificador e finalidade próprios;
- conjunto de chaves independente;
- permissão explícita e indicação clara de qual contexto está ativo;
- política própria de acesso, retenção e exportação;
- proibição de compartilhar automaticamente dados pessoais entre contextos.

A existência de suporte técnico a contextos não autoriza coleta ou reutilização de dados para avaliação de produtividade, seleção ou monitoramento de terceiros. Qualquer uso em ambiente de produção exigirá análise jurídica, de finalidade e de acesso compatível com dados pessoais sensíveis.

## 7. Análise e visualização

A camada de análise será independente do Timeline, mas poderá seguir seu padrão arquitetural de modelo + agregação + renderer.

Referências existentes:

- `doxoade/commands/timeline_systems/tml_engine/activity_heatmap.py`
- `doxoade/commands/timeline_systems/tml_display/heatmap_renderer.py`
- `doxoade/commands/timeline_systems/tml_data/`

Reutilizar conceitos visuais e padrões de composição; não reutilizar queries, agregadores ou tabelas de telemetria.

### 7.1 Heatmaps

Apresentar duas matrizes alinhadas:

- **Humor:** paleta vermelha, escala 0–10.
- **Energia:** paleta amarela, escala 0–10.

A apresentação deverá diferenciar dia sem resposta de resposta zero. A legenda precisa explicitar as faixas de valor. O renderer textual deverá funcionar sem depender da IDE.

### 7.2 Estatísticas iniciais

- média de humor por período;
- média de energia por período;
- quantidade de respostas;
- taxa de check-ins concluídos;
- quantidade de check-ins pulados;
- dias sem resposta;
- evolução semanal/mensal;
- distribuição dos valores;
- correlação descritiva entre humor e energia, somente quando houver amostra suficiente e sempre sem inferir causalidade.

O usuário poderá selecionar um dia para consultar a nota, que só será descriptografada para a consulta autorizada. Estatísticas nunca devem apresentar ausência como zero.

O Vitality é um instrumento de autorregistro e visualização pessoal. Não fornece diagnóstico médico, prognóstico ou recomendação clínica.

## 8. Interfaces e integração

### 8.1 CLI

Novo grupo Click:

```text
doxoade vitality-sys
doxoade vitality-sys status
doxoade vitality-sys settings
doxoade vitality-sys timeline
doxoade vitality-sys heatmap
doxoade vitality-sys export
```

O grupo deverá ser registrado no mapa lazy de `doxoade/cli.py`, sem alterar ou substituir `doxoade health`.

O comando principal abre o check-in quando apropriado; os subcomandos fornecem configuração, estado, consulta e exportação. A sintaxe final será validada na implementação para manter consistência com Click e com o roteador existente.

### 8.2 Inicialização do CLI

Ponto de integração previsto: `doxoade/__main__.py`.

Adicionar um hook pequeno, tolerante a falhas e sem import pesado no caminho normal. Ele delegará ao serviço e respeitará os filtros de interatividade descritos na Seção 2.3.

Não adicionar lógica de negócio, SQL ou criptografia diretamente em `__main__.py`. Não aumentar o tempo de boot perceptivelmente. O hook deverá ser medido e poderá ser desabilitado por configuração.

### 8.3 IDE / Frameless

Arquivos e mecanismos existentes confirmados:

- `doxoade/commands/lite_xl_systems/template/13d_frameless_hud.lua`: registra
  ações no `command.add` e possui `_run_async` para lançar comandos Doxoade.
- `doxoade/commands/lite_xl_systems/template/01_ipc_dispatcher.lua`: monitora
  `.ipc_queue` e encaminha linhas `doxoade:...` ao dispatcher Lua.
- `doxoade/commands/lite_xl_systems/lite_xl_process.py`: possui envio de eventos
  para a instância Lite XL por meio da fila IPC existente.

O mecanismo existente permite acionar comandos, mas não fornece por si só uma
resposta estruturada bidirecional entre Lua e Python.

**MVP aprovado para desenho:** adicionar botão **Health/Vitality** no Frameless.
O botão utilizará o dispatcher existente e o launcher para chamar os comandos
`doxoade vitality-sys checkin --source=ide`, `timeline` e `heatmap`. Assim,
CLI e IDE reutilizam o mesmo serviço, renderer e regras de segurança. O destino
da saída (console, terminal ou painel disponível) será validado por uma PoC
na Fase 6.

A camada Lua será somente interface. Ela não abrirá SQLite, não carregará chaves
e não manipulará respostas. O processo CLI iniciado pelo botão deverá executar
o ciclo completo de check-in dentro de um único processo Python; nenhum token
de reserva, DEK ou payload pessoal atravessa a fila IPC.

**Agendamento enquanto a IDE permanece aberta:** a Fase 6 deverá projetar um
gatilho periódico leve no ciclo de vida do Lite XL, sem daemon Python dedicado
e sem subprocesso por frame. O mecanismo exato (poll de baixo custo, sinal
auxiliar ou uso controlado do IPC) será validado antes de implementar. O
scheduler Python continuará sendo a autoridade final para vencimento e
idempotência.

Um painel nativo totalmente bidirecional fica como extensão posterior.
`ide_adapter.py` é um placeholder opcional para esse futuro; não é dependência
do primeiro launcher Frameless. Se implementado, tokens de reserva permanecerão
no processo Python e nunca serão serializados para Lua.

O mecanismo de instalação/atualização do template e o comando efetivamente
registrado pelo Lite XL deverão ser confirmados antes de alterar o arquivo.

### 8.4 Empacotamento

O `pyproject.toml` usa lista explícita de pacotes. Ao criar `doxoade.commands.vitality_sys`, verificar e atualizar a lista `tool.setuptools.packages` para incluir o novo pacote. Validar instalação editable e build do pacote.

## 9. Fases de implementação

Cada fase deverá terminar com testes e evidências antes de iniciar a próxima. Plano B deverá ser mantido para dependências externas e integrações de plataforma.

### Fase 0 — Preparação, isolamento e rascunhos

**Objetivo:** garantir o isolamento do desenvolvimento e desenhar a estrutura antes de implementar comportamento.

#### 0.1 — Preparação do ambiente

- Criar/usar branch `feature/vitality-sys` derivada de `main`.
- Registrar este Blitz e o mapa arquitetural.
- Confirmar estado do working tree local antes de qualquer operação Git local.
- Mapear contratos reais de CLI, boot, Timeline, resolvedor de diretórios, empacotamento e instalação do Frameless.
- Definir matriz de plataformas do MVP e registrar restrições conhecidas.

#### 0.2 — Rascunho geral do sistema

- Desenhar a vista de componentes e os fluxos de check-in e consulta.
- Identificar fronteiras: adaptadores, serviço, domínio, scheduler, criptografia, storage, repository, analytics e renderer.
- Definir fluxo de dados, confiança, autorização e pontos em que dados ficam descriptografados apenas em memória.
- Mapear contratos entre CLI, IDE e serviço comum.
- Relacionar dependências e integração com componentes existentes sem pressupor APIs ainda não verificadas.

#### 0.3 — Placeholders dos componentes (ProDeNov §2)

Preparar os arquivos-base dentro de `doxoade/commands/vitality_sys/`. Cada arquivo deverá conter:
1. comentário com caminho relativo;
2. docstring com objetivo, escopo e limitações;
3. imports planejados, sem introduzir dependências novas desnecessárias;
4. assinaturas e docstrings das funções/classes;
5. fluxo previsto e dependências entre componentes;
6. boundaries/concerns explícitos.

Os placeholders serão identificados como **DRAFT** e poderão usar `NotImplementedError` para impedir que sejam confundidos com funcionalidades prontas. Não implementar SQL, criptografia, coleta, agendamento ou renderização nesta etapa.

Arquivos previstos: `__init__.py`, `models.py`, `config.py`, `scheduler.py`, `questionnaire.py`, `crypto.py`, `repository.py`, `storage.py`, `analytics.py`, `renderer.py`, `service.py`, `cli.py` e `ide_adapter.py`, além da matriz de testes em `tests/README.md`.

#### 0.4 — Revisão dos rascunhos

- Conferir que os contratos e fluxos concordam com o Blitz principal.
- Confirmar que apenas `repository.py` importa SQLite.
- Confirmar que CLI e IDE não possuem lógica duplicada.
- Conferir que nenhum módulo de UI acessa chaves, payloads cifrados ou SQL diretamente.
- Rodar compilação sintática e revisão de diff; isso valida somente a estrutura, não o funcionamento.
- Registrar questões abertas para a fase correspondente.

**Plano B:** se uma integração existente ainda não estiver clara, manter a interface como Protocol/DTO e adiar a implementação do adaptador concreto. Não inventar API ou alterar arquivos de boot/IDE durante o rascunho.

**Saída:** Blitz atualizado, mapa visual e placeholders estruturalmente revisados, sem comportamento funcional.

#### 0.5 — Revisão arquitetural R1

- Diferenciar janela diária de elegibilidade e lease de reserva concorrente.
- Definir que KEM protege uma DEK por geração/contexto; AEAD protege cada payload.
- Completar o contrato de KeyGen, custódia de chave privada e chave de índice.
- Tornar a composição de dependências explícita por `factory.py`.
- Isolar a política de prompt automático em `startup.py`.
- Completar os fluxos de iniciar, responder, pular e cancelar em CLI/IDE.
- Definir polling leve da IDE enquanto permanecer aberta.
- Revisar assinaturas, DTOs, diagramas e testes previstos.

**Estado:** revisão R1 incorporada nos rascunhos. A Fase 0 somente será encerrada após conferência local dos placeholders e aprovação do mapa atualizado.

### Fase 1 — Modelos, configuração e contratos

**Objetivo:** estabilizar o domínio antes da persistência.

- Implementar modelos/enums incluindo `CheckInStartResult`, `CheckInSession`,
  `QuestionnaireAction` e pontos de tendência com data/período.
- Definir serialização/versionamento lógico do payload (JSON UTF-8 estrito, sem pickle).
- Implementar configuração de horário, timezone e TTL do lease.
- Formalizar `window_closes_at` (elegibilidade) separadamente de
  `lease_expires_at` (reserva concorrente).
- Política DST: horário ambíguo usa a primeira ocorrência (fold=0); horário inexistente avança pelo tamanho do gap.
- Janela semiaberta [horário configurado, fechamento), com tolerância medida como duração real em UTC.
- Mudança de fuso não reescreve registros anteriores; a data local futura segue o fuso configurado no momento da avaliação.
- Formalizar transições pending → completed/skipped ou release/cancel.
- Persistir preferências em JSON versionado fora do projeto, em ~/.doxoade/vitality/settings.json; aceitar DOXOADE_CONFIG_HOME como override.
- Manter o sistema desabilitado por padrão enquanto horário e fuso não forem configurados.
- Adotar defaults operacionais de 60 minutos para tolerância e 300 segundos para lease, ambos configuráveis.
- Incluir payload_codec.py com JSON UTF-8 determinístico, schema explícito e rejeição de versões/campos inválidos; sem pickle.
- Criar testes puros de validação, configuração, codec e scheduler, sem banco ou criptografia.
- Exigir pelo menos cinco pares para expor correlação humor/energia, sem inferência clínica ou causal.
- Definir os limites da estatística de correlação para amostras pequenas.

**Saída:** modelos, configuração, codec e scheduler testados; contratos de domínio documentados. A reserva atômica e os leases persistidos continuam sendo responsabilidade das Fases 2–3.

### Fase 2 — Criptografia e persistência

**Objetivo:** comprovar proteção real antes de armazenar dados pessoais.

#### 2.0 — Pré-investigação de backend (05/12/2026)

Pesquisa documental realizada antes da PoC:

- A página oficial do NIST para FIPS 203 ainda exibe a planning note de 17/11/2025 sobre uma questão a corrigir em futura revisão e aponta a planilha "Errata (potential updates)". O conteúdo detalhado da planilha ainda precisa ser inspecionado antes de congelar parâmetros/backend. Não presumir que a nota, isoladamente, invalide ML-KEM.
  Referência: https://csrc.nist.gov/pubs/fips/203/final
- O NIST SP 800-227 foi finalizado em 18/09/2025 e fornece recomendações para uso de KEM, pós-processamento do segredo, confirmação de chave e gerenciamento/eliminação de material intermediário.
  Referência: https://csrc.nist.gov/pubs/sp/800/227/final
- OpenSSL 3.5 documenta suporte nativo a ML-KEM-512, ML-KEM-768 e ML-KEM-1024 nos providers default e FIPS. É candidato prioritário para PoC via interface EVP/C shim estreito; a disponibilidade real depende da versão de libcrypto instalada e deve ser verificada em Windows e Linux. A existência do provider FIPS não deve ser confundida com certificação da instalação inteira.
  Referências: https://docs.openssl.org/3.5/man7/EVP_KEM-ML-KEM/ e https://docs.openssl.org/3.5/man7/EVP_PKEY-ML-KEM/
- A versão mais recente encontrada de liboqs-python é 0.16.0.2, publicada em 28/10/2026. Ela corrige validação ausente de tamanhos de chaves/ciphertexts que poderia permitir recuperação do segredo compartilhado ML-KEM com chave pública curta. A versão 0.16.0.1 também corrigiu execução de comandos via shell no instalador automático.
  Referência: https://github.com/open-quantum-safe/liboqs-python/releases
- O próprio projeto Open Quantum Safe caracteriza liboqs/liboqs-python como ferramentas de prototipagem/avaliação e não recomenda tratá-las como uma escolha automática para produção. Portanto, liboqs-python poderá ser comparador de PoC, sempre em versão fixa e sem instalação/build automático em runtime, mas não será presumido como backend final.
  Referência: https://github.com/open-quantum-safe/liboqs-python#limitations-and-security

**Decisão provisória:** comparar OpenSSL 3.5 e liboqs-python 0.16.0.2 em PoC isolada. Nenhum backend foi aprovado para persistência real. A PoC deve verificar disponibilidade de ML-KEM-768, vetores de teste, interoperabilidade KeyGen/Encaps/Decaps, tratamento de tamanhos inválidos, dependências nativas, licença, instalação offline e comportamento multiplataforma.


- Revisar erratas e orientação atual do FIPS 203 na data da implementação.
  A página oficial do NIST registra uma nota de planejamento de 17/11/2025
  sobre uma questão que será corrigida em atualização futura; a errata vigente
  precisa ser consultada antes de congelar o backend.
- Usar NIST SP 800-227 (final, 18/09/2025) como orientação de uso seguro de KEM.
- Avaliar backends ML-KEM-768 disponíveis nas plataformas do MVP.
- Criar PoC com vetores de teste oficiais/confiáveis e verificar KeyGen,
  Encaps/Decaps e comportamento de falha.
- Comparar dependências, licença, manutenção, binários, interoperabilidade e
  custo de instalação.
- Implementar key provider com geração/custódia segura de par ML-KEM por
  contexto e chave de índice HMAC independente.
- Implementar envelope de DEK por contexto/geração; KEM não deverá ser
  executado a cada registro.
- Implementar KDF com domínio/contexto/versionamento e AEAD para DEK/payload.
- Definir nonce, AAD, formato versionado, rotação e recuperação.
- Implementar `repository.py` e `storage.py` com slots, records e key envelopes.
- Testar integridade, concorrência, recuperação, rotação e falhas de chave.

**Plano B:** se um backend Python não atender as plataformas, avaliar biblioteca
nativa mantida por meio de binding controlado. Se ML-KEM ou custódia segura não
estiverem disponíveis na plataforma-alvo, manter o módulo desabilitado nessa
plataforma ou adiar a Fase 2; não usar armazenamento em texto claro, não trocar
silenciosamente por criptografia clássica e não criar implementação própria.
A Fase 2 não será concluída sem estratégia de chave privada segura.

**Saída:** persistência criptografada validada em ambiente de teste.

### Fase 3 — Questionnaire e scheduler

**Objetivo:** fechar o ciclo funcional do check-in.

- Implementar as perguntas e validação.
- Implementar salvar, pular e cancelar.
- Implementar janela de elegibilidade e timezone.
- Implementar lease separado com TTL para concorrência.
- Implementar iniciar, responder, pular e cancelar; cancelamento libera lease.
- Testar CLI/IDE concorrentes, cancelamento, crash, expiração e reinício.

**Saída:** check-in local funcional, ainda sem integração automática de boot/IDE.

### Fase 4 — Integração CLI e boot

**Objetivo:** tornar a coleta acessível pelo Doxoade.

- Criar grupo Click `vitality-sys`.
- Registrar o grupo no mapa lazy de `doxoade/cli.py`.
- Criar composição de dependências em `factory.py`.
- Implementar filtro/fluxo de startup em `startup.py`.
- Adicionar chamada mínima de `startup.py` em `doxoade/__main__.py`.
- Implementar `vitality-sys checkin`, status e settings.
- Testar `--help`, comandos não interativos, CI, entrada redirecionada e falhas do subsistema.
- Medir impacto no tempo de boot.

**Saída:** fluxo CLI integrado sem regressão nos comandos existentes.

### Fase 5 — Analytics e renderização CLI

**Objetivo:** permitir consultar o histórico protegido.

- Implementar agregações de humor e energia.
- Construir modelos de heatmap independentes do Timeline.
- Criar renderer Rich/textual com paletas distintas.
- Implementar consultas por período e detalhe de dia.
- Testar dias sem resposta, zero válido, anos bissextos, mudança de fuso e amostras pequenas.

**Saída:** histórico e heatmaps utilizáveis pelo terminal.

### Fase 6 — Integração IDE

**Objetivo:** disponibilizar check-in e consultas a partir do Frameless.

- Confirmar o mecanismo de implantação do template Lua.
- Adicionar botão, tooltip e ações que chamam o CLI compartilhado.
- Validar destino de saída de `_run_async` e fallback de terminal por plataforma.
- Projetar gatilho periódico leve enquanto a IDE estiver aberta, sem daemon.
- Não transmitir tokens, chaves ou respostas pelo IPC existente.
- Testar coexistência com CLI, concorrência, polling e prompts duplicados.
- Deixar painel nativo bidirecional como extensão, não como gate do MVP.

**Saída:** botão Health funcional e reutilizando os comandos/serviços do CLI.

### Fase 7 — Revisão de segurança e regressão

**Objetivo:** validar o sistema completo.

- Testar KeyGen/Encaps/Decaps e vetores de ML-KEM.
- Testar autenticação AEAD, corrupção de payload, nonce e AAD.
- Testar perda, recuperação, rotação e backup de chave/contexto.
- Auditar logs, arquivos temporários e exportações.
- Verificar isolamento de contextos.
- Rodar testes de regressão de CLI, boot, Timeline e Lite XL.
- Validar empacotamento e instalação.
- Revisar documentação e comportamento de desativação.

**Saída:** relatório de testes, riscos conhecidos e checklist de release.

### Fase 8 — Merge e integração

**Objetivo:** integrar somente o que foi validado.

- Atualizar a branch com o `main` mais recente.
- Resolver conflitos sem descartar trabalho alheio.
- Executar a suíte final na branch.
- Revisar o diff completo e arquivos gerados.
- Abrir PR ou executar merge acordado para `main`.
- Confirmar que o `main` mantém o comportamento original de `doxoade health`.

**Saída:** Vitality integrado, com histórico Git preservado.

## 10. Testes e critérios de aceitação

### Testes de domínio

- Rejeitar humor/energia fora de 0–10 e valores não inteiros.
- Aceitar nota vazia e preservar nota Unicode/multilinha.
- Distinguir zero, ausência e pulo.
- Não gerar dois check-ins para o mesmo contexto/data local.
- Respeitar horário, tolerância e fuso.

### Testes de persistência e criptografia

- Nenhum valor de humor, energia ou nota em texto claro no banco.
- Nenhuma chave privada em texto claro ao lado do banco.
- Descriptografia correta com chave válida.
- Falha fechada com chave errada, nonce inválido ou payload adulterado.
- Backup criptografado recuperável com o procedimento documentado.
- Rotação e migração de formato testadas.
- SQL restrito a `repository.py`.

### Testes de integração

- CLI e IDE compartilham a mesma regra de check-in.
- CLI e IDE não duplicam o questionário.
- O boot segue funcionando se o Vitality falhar.
- `doxoade health` continua apontando para a auditoria de código.
- Comandos de ajuda, CI e execução não interativa não apresentam perguntas.
- Heatmaps diferenciam dia sem resposta de valor zero.
- O botão do Frameless aciona o serviço correto.
- Instalação do pacote inclui o subpacote novo.

### Critério geral de conclusão

O módulo somente estará pronto para merge quando as fases 1–7 estiverem validadas, os riscos criptográficos estiverem documentados, os testes de regressão passarem e o diff não contiver alterações alheias ao Vitality.

## 11. Segurança, privacidade e governança

Os registros são dados pessoais sensíveis quando relacionados à saúde. O padrão será local, privado e voluntário.

- Coletar somente os campos aprovados.
- Não enviar dados automaticamente à rede.
- Não adicionar respostas à telemetria convencional do Doxoade.
- Não reutilizar respostas para avaliação de produtividade.
- Manter contexto pessoal separado de contextos de produção.
- Permitir desativar a coleta e excluir/exportar dados de forma explícita.
- Documentar retenção, backup, recuperação e exclusão.
- Antes de habilitar uso organizacional/produção, definir finalidade, base legal, transparência, controle de acesso e retenção conforme a LGPD.

O Vitality é ferramenta de autorregistro, não sistema médico ou diagnóstico clínico.

## 12. Pontos para confirmação durante a implementação

Estas decisões não bloqueiam o planejamento, mas deverão ser fechadas antes da fase correspondente:

1. Política concreta para horários locais ambíguos/inexistentes e mudança de fuso.
2. Duração configurável da janela de elegibilidade e TTL padrão do lease.
3. Backend ML-KEM, KDF, AEAD e KeyProvider por plataforma, após revisão de erratas.
4. Resolvedor global definitivo do diretório de dados.
5. Transporte real entre Lite XL e Python e forma de manter handles apenas no lado Python.
6. Política de retenção, backup, recuperação e exclusão criptográfica.
7. Se contextos de produção permanecerão apenas como extensão posterior ao MVP.
8. Política de amostra mínima e apresentação da correlação humor/energia.

## 13. Referências internas e normativas

- Protocolo de desenvolvimento: `doxoade/docs/Protocols/ProDeNov.md`.
- CLI lazy router: `doxoade/cli.py`.
- Inicialização do Doxoade: `doxoade/__main__.py`.
- Timeline engine: `doxoade/commands/timeline_systems/tml_engine/activity_heatmap.py`.
- Timeline renderer: `doxoade/commands/timeline_systems/tml_display/heatmap_renderer.py`.
- Vitality architecture sketch: `doxoade/docs/Blitzplans/Vitality_Sys_Drafts.md`.
- Frameless HUD template: `doxoade/commands/lite_xl_systems/template/13d_frameless_hud.lua`.
- Lite XL IPC dispatcher: `doxoade/commands/lite_xl_systems/template/01_ipc_dispatcher.lua`.
- Lite XL process/IPC helper: `doxoade/commands/lite_xl_systems/lite_xl_process.py`.
- Empacotamento: `pyproject.toml`.
- NIST FIPS 203 — ML-KEM: https://csrc.nist.gov/pubs/fips/203/final
- NIST SP 800-227 — Recommendations for Key-Encapsulation Mechanisms: https://csrc.nist.gov/pubs/sp/800/227/final
- LGPD — Lei nº 13.709/2018, especialmente arts. 5º e 11: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm


## 14. Revisão arquitetural R1 — decisões e correções

Esta revisão foi realizada após a primeira versão dos placeholders da Fase 0.
Os contratos foram atualizados para reduzir ambiguidades antes do início da
implementação funcional.

### R1.1 — Janela diária versus reserva de sessão

A janela de elegibilidade é calculada pelo horário configurado e pela tolerância.
O lease é uma trava curta contra duas interfaces simultâneas e deve expirar
independentemente. Cancelar libera o lease; pular finaliza o dia como skipped;
responder persiste o payload e conclui o slot atomicamente.

### R1.2 — Envelope criptográfico e gerenciamento de chaves

A arquitetura passa a separar:
- par ML-KEM do contexto, com chave privada sob KeyProvider;
- DEK aleatória por contexto/geração;
- ciphertext KEM + KDF + AEAD para envolver a DEK;
- AEAD com nonce único para cada payload;
- chave HMAC de índice independente das chaves de cifragem.

O envelope de DEK é persistido separadamente dos registros. A rotação cria nova
geração, preservando as gerações antigas enquanto houver payloads dependentes.

**Gate de segurança:** o FIPS 203 continua sendo a especificação ML-KEM, mas a
página oficial do NIST contém uma nota de planejamento de 17/11/2025 indicando
uma questão que será corrigida em futura atualização. A Fase 2 deverá consultar
a planilha de erratas e as orientações vigentes antes de aprovar backend ou
parâmetros. O NIST SP 800-227 final (18/09/2025) será referência adicional para
uso de KEMs. Não congelar implementação baseada somente em uma cópia antiga
da especificação.

### R1.3 — Persistência e metadados

O banco manterá tabelas conceituais para slots, payloads cifrados e envelopes
de DEK. Datas, notas, humor e energia permanecem dentro dos payloads cifrados.
Índices HMAC evitam armazenar contexto/data em texto claro, mas não eliminam
todo vazamento de padrão: igualdade de índices, frequência e expiração de lease
continuam sendo metadados observáveis.

### R1.4 — Composition root e startup

`factory.py` será o ponto único de composição de dependências. `startup.py`
conterá as regras de elegibilidade do prompt automático e será chamado de forma
mínima por `doxoade/__main__.py`. Imports criptográficos e acesso ao banco
permanecem lazy.

### R1.5 — Contrato da IDE

A IDE não receberá tokens de reserva, DEKs, chaves privadas ou conexão SQLite.
O adaptador Python manterá tokens e sessões em memória, expondo apenas handles
temporários. O transporte será escolhido após inspeção do mecanismo atual do
Doxly. Enquanto Lite XL estiver aberto, deverá existir polling leve, sem daemon
Python separado.

### R1.6 — Estado da revisão

- Estrutura e contratos dos placeholders atualizados.
- Fluxo de check-in manual incluído no CLI, com origem CLI/IDE distinguível.
- Integração Frameless baseada em launcher CLI foi identificada.
- IPC existente foi classificado como acionamento, sem resposta estruturada definida.
- `ide_adapter.py` permanece opcional para futura interface nativa.
- Plano criptográfico detalhado e condicionado à revisão atual do NIST.
- Revisão R1 incorporada e Fase 0 validada localmente em 05/12/2026.
- Fase 1 validada em Windows em 05/12/2026: compileall, 20 testes unitários e diff --check aprovados; working tree limpo.


---

**Estado de execução:** Fases 0 e 1 encerradas. A Fase 1 implementa domínio, preferências versionadas, codec JSON e cálculo temporal puro; validação local concluída em Windows em 05/12/2026 com 20 testes aprovados, compilação sintática e diff limpo. Criptografia/persistência pertencem à Fase 2; CLI, startup, boot e integração Lua continuam como DRAFT. Não tratar os demais placeholders como funcionalidades prontas.


## 15. Investigação de recuperação — protocolo de verificação (07/12/2026)

A PoC integrada de recuperação ainda não passou no gate. Os ensaios mostram
que a captura via SecureString consegue receber texto sintético completo e que
uma revisão do transporte removeu a falha explícita de BOM/ASCII; contudo, a
execução mais recente terminou em `Recovery-key checksum mismatch`. Isso não
prova, isoladamente, que o checksum esteja errado: geração, cópia, normalização,
decodificação, checksum e transporte ainda precisam ser comparados por vetores
independentes.

Foi criada a branch isolada
`test/vitality-recovery-verification`, derivada desta branch de funcionalidade.
Ela contém:

- `doxoade/commands/vitality_sys/tests/RECOVERY_VERIFICATION.md`: RIT por
  camadas, matriz de falhas, critérios de aprovação e regras de segurança;
- `doxoade/commands/vitality_sys/tests/probe_recovery_transport.py`: verificador
  sintético de transporte, que espera exatamente 58 bytes ASCII A e não revela
  o conteúdo recebido.

O verificador não valida chaves reais e não implementa recuperação. Primeiro
deve ser aprovado o transporte sintético sem BOM, NUL ou terminador de linha.
Depois devem ser testados isoladamente normalização, decodificação Base32 e
checksum com vetores fixos independentes. Somente então executar restore e
verify integrados.

**Bloqueio:** não alterar a implementação criptográfica nem aprovar recuperação
até obter o código-fonte completo atual do gerador/normalizador/checksum e
vetores reproduzíveis. Nenhum segredo real deve ser enviado ao chat, Git ou logs.
