# DRAFT — Matriz de testes do Vitality System

Os testes serão implementados por fase. Usar somente fixtures sintéticas e
chaves descartáveis; nunca inserir dados pessoais reais em testes.

| Área | Cobertura planejada |
|---|---|
| Models | Tipos, limites 0–10, campos opcionais e estados |
| Config | Defaults, entradas inválidas e timezone |
| Scheduler | Janela, tolerância, virada do dia e DST |
| Questionnaire | Responder, nota vazia, pular e cancelar |
| Crypto | Vetores ML-KEM, AEAD, adulteração e chave incorreta |
| Repository | Transação, unicidade, concorrência e migração |
| Storage | Cifra antes da gravação e autenticação na leitura |
| Service | Idempotência, fluxo completo e falhas isoladas |
| Analytics | Ausência, zero válido e amostras pequenas |
| CLI | Lazy loading, help, modo não interativo e regressão health |
| IDE | DTO, transporte e coexistência com CLI |
