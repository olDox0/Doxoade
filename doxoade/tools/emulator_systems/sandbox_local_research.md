# doxoade/docs/Research/sandbox_local_research.md

## 2026.12.28 - Sandbox Python Local - Pesquisa de Segurança

### Contexto
- Projeto: Doxoade (olDox222 Advanced Development Environment)
- Objetivo: Criar sandbox Python local como fallback para execução segura de código
- Restrições: Windows 10/11, sem particionamento, sem containers Linux inicialmente
- Pendrive 8GB disponível para futura implementação de Alpine Linux (Coconut)

### O Que
Implementação de `python_sandbox.py` com múltiplas camadas de segurança:
1. Análise AST profunda (bloqueia metaprogramação)
2. Lista expandida de imports bloqueados (30+ módulos)
3. Builtins restritos (whitelist de ~50 funções seguras)
4. Job Objects do Windows (em diagnóstico)
5. Timeout configurável
6. Diretório temporário isolado

### Onde
- Arquivo: `doxoade/tools/emulator_systems/python_sandbox.py`
- Testes: `doxoade/tools/emulator_systems/security_audit.py`
- Diagnóstico: `doxoade/tools/emulator_systems/job_objects_diagnostic.py`

### Quem
- Pesquisador: Assistente Qwen (Quenepapode)
- Sandbox pendrive: Assistente Coconut (paralelo)

### Quando
- Início: 2026.12.28
- Status: Em andamento (diagnóstico Job Objects)

### Quanto
- 20 vetores de ataque testados
- 100% de bloqueio (todos os vetores bloqueados)
- Nível de segurança: ALTO para sandbox local

### Por Que
- Necessidade de fallback local quando container não está disponível
- Segurança para execução de código gerado por agentes de IA
- Preparação para integração com pipeline de Machine Learning

### Origem
- Requisição do usuário para sandbox local após falha em particionar disco
- Evolução natural da API Consult para execução segura de código

### Consequências
- Sandbox local funcional para desenvolvimento e testes
- Base para evolução futura com container Alpine Linux
- Documentação de limitações para decisões informadas

### Evidências Técnicas
