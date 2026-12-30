---
2026.12.30 - Phasmoid - Catálogo não existe e eventos não persistem
- Contexto: Execução de phantom-test --catalog e --report
- Problema: (1) FileNotFoundError: catalog_index.json; (2) --report mostra 0 sacrifícios
- Origem: (1) Arquivo JSON não foi criado; (2) Eventos não são carregados ao iniciar
- Evidências: Traceback em execução de phantom-test --catalog
- Solução: (1) Criar catalog_index.json com 14 testes; (2) Adicionar _load_events()
- Consequência: Sistema Phasmoid agora funciona completamente
---
2026.12.30 - Phasmoid - Plano B: Auto-geração do catálogo
- Contexto: Sandbox em evolução constante, manutenção frequente necessária
- Problema: Plano A (catálogo embutido) não permite fácil adição de novos testes
- Origem: Necessidade de flexibilidade para adicionar vetores de ataque conforme descobertos
- Evidências: Discussão sobre manutenção frequente da sandbox
- Solução: Plano B - auto-geração com fallback para catálogo embutido
- Consequência: Catálogo gerado automaticamente na primeira execução, editável posteriormente
- Vantagens: Flexibilidade, escalabilidade, facilidade de manutenção
---

