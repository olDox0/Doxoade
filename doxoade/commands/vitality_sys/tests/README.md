# DRAFT — Matriz de testes do Vitality System

Os testes serão implementados por fase. Usar somente fixtures sintéticas e
chaves descartáveis; nunca inserir dados pessoais reais em testes.

| Área | Cobertura planejada |
|---|---|
| Models | Tipos, limites 0–10, campos opcionais e estados |
| Config | Defaults, entradas inválidas, timezone |
| Scheduler | Janela de elegibilidade, lease de reserva, virada do dia, DST |
| Questionnaire | Responder, nota vazia, pular, cancelar |
| Crypto | KeyGen/Encaps/Decaps, KDF, envelopes, AEAD e adulteração |
| KeyProvider | Chave privada protegida, ausência de backend e recuperação |
| Repository | Reserva atômica, token hash, expiração, transação e migração |
| Storage | HMAC de índices, cifra antes da gravação e leitura autenticada |
| Service | Início/resposta/pulo/cancelamento e idempotência |
| Analytics | Dias ausentes, zero válido, série temporal e amostras pequenas |
| CLI | Lazy loading, checkin manual, help, não interativo, regressão health |
| Startup | Filtros de argv, CI, stdin e falha isolada |
| IDE | Polling, handle opaco, TTL, transporte e coexistência com CLI |

Os arquivos de teste não devem conter dados pessoais reais. Usar fixtures
sintéticas e chaves descartáveis específicas para teste.
