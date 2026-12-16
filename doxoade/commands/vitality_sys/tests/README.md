# Vitality System — Matriz de testes

Testes implementados na Fase 1 usam somente dados sintéticos, sem SQLite,
criptografia, chaves reais ou dados pessoais.

Executar na raiz do repositório:

```cmd
python -m unittest doxoade.commands.vitality_sys.tests.test_phase1 -v
```

| Área | Cobertura |
|---|---|
| Models | Escala 0–10, bool rejeitado como inteiro, estados e token fora de repr |
| Questionnaire | Nota vazia, Unicode e texto multilinha |
| Config | Defaults desabilitados, round-trip JSON, schema desconhecido e timezone inválido |
| Scheduler | Janela semiaberta, status terminal/pending, próximo horário, DST gap/fold e datetime naive |
| Payload codec | JSON UTF-8, round-trip, versão incompatível e chaves duplicadas |
| Crypto | KeyGen/Encaps/Decaps, KDF, envelopes, AEAD e adulteração — Fase 2 |
| Repository | Reserva atômica, token hash, expiração, transação e migração — Fase 2 |
| Storage | HMAC de índices, cifra antes da gravação e leitura autenticada — Fase 2 |
| Service | Início/resposta/pulo/cancelamento e idempotência — Fase 3 |
| Analytics | Dias ausentes, zero válido, série temporal e amostras pequenas — Fase 5 |
| CLI / Startup | Lazy loading, check-in manual, help, não interativo e regressão health — Fase 4 |
| IDE | Launcher, polling, TTL, transporte e coexistência com CLI — Fase 6 |

A correlação humor/energia somente será apresentada com pelo menos cinco pares
de respostas e será descrita como associação exploratória, sem inferência
causal, significância estatística ou interpretação clínica.
