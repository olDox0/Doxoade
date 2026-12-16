# BLITZ REPLANEJAMENTO: BENZAITEN + HERMES + WEBSYS

**Projeto:** Doxoade / SysUtils  
**Data:** 2026-12-06  
**Status:** Pausa Estratégica para Consolidação  
**Conformidade:** ProDeNov (Seções 0-7)

---

## 0. Resumo Executivo

O ecossistema **Benzaiten** (GUI nativa + WebView2 + ponte Hermes) está **funcional em 70%**:

| Componente | Status | Evidência |
|---|---|---|
| `websys build` (inline + shadow) | ✅ Estável | 27KB, 108ms |
| `benzaiten_gui` (janela WebView2) | ⚠️ Funcional | Janela abre, mas latência de 26s |
| `HermesRouter` (Python) | ⚠️ Unidirecional | JS→Python funciona, Python→JS não |
| `dx_hermes.js` (JS universal) | ⚠️ Funcional | Depende de `__dx_receive__` |
| Shadowing (auto-instrumentação) | ❌ Silencioso | Nenhum evento `ui`/`focus` no log |
| Android APK (benzaiten_shell) | ✅ Funcional | 56KB, deploy wireless OK |
| Telemetria desktop | ⚠️ Parcial | Coletor não parseia logs |

**Decisão:** Pausar feature creep, consolidar a base, fechar DT-001/DT-002 antes de escalar.

---

## 1. Matriz de Complexidade Atual (ProDeNov 0.x)

| Componente | Complexidade | Status | Risco |
|---|---|---|---|
| `websys build` (inline + shadow) | Baixa | ✅ Estável | Nenhum |
| `benzaiten_gui` (janela WebView2) | Média | ⚠️ Funcional | DT-003 latência |
| `HermesRouter` (Python) | Média | ⚠️ Unidirecional | **DT-001 crítico** |
| `dx_hermes.js` (JS universal) | Média | ⚠️ Funcional | Depende de `__dx_receive__` |
| Shadowing (auto-instrumentação) | Alta | ❌ Silencioso | **DT-002 bloqueia diagnóstico** |
| Android APK (benzaiten_shell) | Média | ✅ Funcional | Nenhum |
| Telemetria desktop | Média | ⚠️ Parcial | Coletor não parseia logs |

---

## 2. Dívidas Técnicas Críticas

### DT-001: Ponte Unidirecional (Crítica — Bloqueia UX)

**Sintoma:** JS envia mensagens, Python recebe e processa, mas resposta nunca volta ao JS.

```
[JS→PY] {"id":"dx_1_...","action":"sysutils:ping"}  ← chega
[HERMES] → resposta id=dx_1_... status=success       ← Python envia
[JS] Timeout: sysutils:ping                           ← JS não recebe
```

**Causa raiz suspeita:**
1. `dxgui_eval_js` no C++ usa wrapper com `document.addEventListener('DOMContentLoaded', ...)` que pode não disparar se o DOM já estiver pronto
2. O `webview_eval` retorna `result=0` (sucesso) mas o JS não executa
3. Escape de JSON no `_send_response` pode estar quebrando strings

**Mitigação proposta:**
- Substituir `addEventListener('DOMContentLoaded')` por `setTimeout(..., 0)` no C++
- Adicionar log forense no C++ para confirmar execução do `webview_eval`
- Testar `window.__dx_receive__` manualmente via DevTools (F12)

**Prioridade:** 🔴 Alta (bloqueia qualquer interação real)

---

### DT-002: Shadowing Silencioso (Alta — Bloqueia Diagnóstico)

**Sintoma:** O `DIAGNOSTIC_RUNTIME` é injetado no build, mas nenhum evento `ui`, `focus`, `mutation` aparece nos logs.

**Causa raiz suspeita:**
1. Ordem de injeção: shadow pode estar sendo inserido **depois** do `dx_hermes.js`, então `window.__doxoade.emit` não existe quando o shadow tenta usá-lo
2. O `addEventListener` monkey-patch não cobre `onclick` inline (vetor 3)
3. Os eventos são emitidos mas o `emit` falha silenciosamente

**Mitigação proposta:**
- Verificar ordem de injeção no `_inline` do `build_web.py`
- Adicionar `console.info('[Shadow] ativo')` no topo do runtime para confirmar injeção
- Testar com `addEventListener` explícito no `script.js` para isolar o vetor

**Prioridade:** 🟡 Média (bloqueia observabilidade)

---

### DT-003: Latência de 60s na Criação da Janela (Média — Impacta UX)

**Sintoma:**
```
16:46:56 [INFO] Criando janela Benzaiten...
16:47:22 [INFO] Janela Benzaiten criada com sucesso  ← 26s depois
```

**Causa raiz suspeita:**
1. `webview_create` está fazendo download do WebView2 Runtime na primeira execução
2. O `dxgui_create_window` está bloqueando em alguma chamada de rede
3. O `os.add_dll_directory` está causando delay de resolução de DLL

**Mitigação proposta:**
- Verificar se o WebView2 Runtime está instalado
- Adicionar log no `dxgui_create_window` do C++ para identificar o gargalo
- Testar com `DXGUI_VERBOSE=1` para ativar `dxtrace`

**Prioridade:** 🟢 Baixa (impacta UX de dev, não funcionalidade)

---

## 3. Roteiro de Implementação Priorizado

### Fase 1: Fechamento de DT-001 (Ponte Bidirecional) — **Crítico**

| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T1.1 | Corrigir `dxgui_eval_js` no C++ (remover `DOMContentLoaded`) | `window.__dx_receive__` executa via DevTools | 🔴 |
| T1.2 | Adicionar logs forenses no C++ (`WEBVIEW_EVAL_RESULT`) | Log mostra `result=0` e preview do JS | 🔴 |
| T1.3 | Testar self-test da ponte no `sysutils_gui_cmd.py` | `[HERMES] self-test OK` aparece no log | 🔴 |
| T1.4 | Validar round-trip completo | Status muda para "Conectado ✔" na UI | 🔴 |

**Meta:** Ponte bidirecional funcional em **1 sessão de trabalho**.

---

### Fase 2: Fechamento de DT-002 (Shadowing Robusto) — **Alta**

| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T2.1 | Verificar ordem de injeção no `_inline` | Shadow vem **antes** de `dx_hermes.js` | 🟡 |
| T2.2 | Adicionar `console.info('[Shadow] ativo')` | Mensagem aparece no DevTools | 🟡 |
| T2.3 | Testar eventos `ui`, `focus`, `mutation` | Logs aparecem no terminal Python | 🟡 |
| T2.4 | Validar telemetria desktop | Dashboard mostra `Mensagens JS→PY > 0` | 🟡 |

**Meta:** Shadowing emite eventos de UI em **1 sessão de trabalho**.

---

### Fase 3: Consolidação da Base (Estabilidade) — **Média**

| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T3.1 | Documentar arquitetura Hermes (contrato JS↔Python) | `docs/hermes_contract.md` criado | 🟢 |
| T3.2 | Criar teste de integração automático | `doxoade test hermes` passa | 🟢 |
| T3.3 | Otimizar latência de criação da janela (DT-003) | Janela abre em <5s | 🟢 |
| T3.4 | Adicionar healthcheck do WebView2 | `doxoade gui diag` mostra status | 🟢 |

**Meta:** Base estável e documentada em **2 sessões de trabalho**.

---

### Fase 4: Expansão Controlada (Novos Apps) — **Futura**

| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T4.1 | Criar template `doxoade websys init <app>` | Novo app em 1 comando | 🟢 |
| T4.2 | Portar `thoth_gui.html` para Benzaiten | Busca funciona no desktop | 🟢 |
| T4.3 | Integrar Shiva media (streaming) | Telemetria de buffer/jitter | 🟢 |
| T4.4 | Integrar ORN (fila de mensagens) | Telemetria de backlog/drop | 🟢 |

**Meta:** 2 apps adicionais rodando em **3 sessões de trabalho**.

---

## 4. Arquitetura Consolidada

```
┌─────────────────────────────────────────────────────────────┐
│  Frontend (HTML/CSS/JS)                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ index.html   │  │ style.css    │  │ script.js    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                                    │               │
│         ▼                                    ▼               │
│  ┌──────────────────────────────────────────────────┐      │
│  │ dx_hermes.js (Ponte Universal)                   │      │
│  │  - Detecta host (benzaiten/android/mock)         │      │
│  │  - Expõe window.__dx__.call(action, payload)     │      │
│  │  - Escuta window.__dx_receive__(response)        │      │
│  └──────────────────────────────────────────────────┘      │
│         │                                                    │
│         ▼                                                    │
│  ┌──────────────────────────────────────────────────┐      │
│  │ DIAGNOSTIC_RUNTIME (Shadowing)                   │      │
│  │  - Monkey-patch addEventListener                 │      │
│  │  - Intercepta fetch/XHR                          │      │
│  │  - Captura erros globais                         │      │
│  │  - Emite eventos via __doxoade.emit()            │      │
│  └──────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────┘
         │                                    │
         │ __dx_send__(json)                  │ __dx_receive__(json)
         ▼                                    ▼
┌─────────────────────────────────────────────────────────────┐
│  Backend Python (HermesRouter)                               │
│  ┌──────────────────────────────────────────────────┐      │
│  │ HermesRouter                                     │      │
│  │  - Registra handlers: router.register_action()   │      │
│  │  - Recebe mensagens via window.on_message()      │      │
│  │  - Envia respostas via window.eval_js()          │      │
│  └──────────────────────────────────────────────────┘      │
│         │                                                    │
│         ▼                                                    │
│  ┌──────────────────────────────────────────────────┐      │
│  │ Handlers de Ação                                 │      │
│  │  - sysutils:ping → retorna {"pong": true}        │      │
│  │  - sysutils:echo → retorna {"echoed": text}      │      │
│  │  - telemetry:report → grava no log               │      │
│  └──────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────┘
         │
         │ ctypes (dxgui.dll)
         ▼
┌─────────────────────────────────────────────────────────────┐
│  Motor Nativo (Benzaiten)                                    │
│  ┌──────────────────────────────────────────────────┐      │
│  │ dxgui_win.c (C++)                                │      │
│  │  - Cria janela WebView2                          │      │
│  │  - Injeta __dx_send__ via webview_bind           │      │
│  │  - Escuta mensagens via callback Python          │      │
│  │  - Envia respostas via webview_eval              │      │
│  └──────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Métricas de Sucesso

| Métrica | Atual | Meta |
|---|---|---|
| Tempo de build (websys) | 108ms | <200ms ✅ |
| Tamanho do APK | 56.8 KB | <100KB ✅ |
| Latência de criação da janela | 26s | <5s |
| Ping round-trip (JS→PY→JS) | ∞ (não responde) | <500ms |
| Eventos shadow por clique | 0 | ≥3 (`ui`, `evt`, `focus`) |
| Tempo de deploy Android | <10s | <10s ✅ |

---

## 6. Riscos e Mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| WebView2 Runtime não instalado no PC | Média | Alto | Documentar pré-requisito |
| `webview_bind` tem bug de timing | Alta | Alto | Usar Android como referência |
| Shadowing quebra em produção | Média | Médio | Flag `--no-shadow` no build |
| APK muito grande (>1MB) | Baixa | Baixo | Otimizar assets, remover logs |
| ADB desconecta durante deploy | Média | Baixo | Retry automático no `adb_manager` |

---

## 7. Próximos Passos Imediatos

1. **Aprovar este documento** com o usuário
2. **Executar Fase 1** (DT-001):
   - Corrigir `dxgui_eval_js` no C++
   - Recompile com `doxoade gui build --force`
   - Testar `doxoade sysutils-gui -v`
3. **Validar ponte bidirecional**:
   - Abrir DevTools (F12) na janela
   - Executar `window.__dx_receive__('{"id":"test","status":"success","payload":{}}')`
   - Confirmar que o callback é chamado
4. **Executar Fase 2** (DT-002):
   - Verificar ordem de injeção no build
   - Testar eventos de UI
5. **Documentar resultados** e retornar à Fase 3

---

## 8. Decisões Arquiteturais

### 8.1. Por que não usar `pywebview`?
- **Dependência de .NET SDK** (quebra no Amaranth com 2GB RAM)
- **Tamanho do binário** (~15MB vs 40KB do `dxgui.dll`)
- **Controle fino** sobre `webview_bind` e `webview_eval`

### 8.2. Por que shadowing via monkey-patch?
- **Zero poluição no código-fonte** do dev
- **Captura automática** de eventos que o dev esqueceu de logar
- **Portável** entre PC (Benzaiten) e Android (WebView nativo)

### 8.3. Por que Hermes Router em vez de REST?
- **Bidirecional** (Python pode empurrar eventos para o JS)
- **Sem overhead de HTTP** (tudo via message passing)
- **Contrato tipado** (JSON schema validável)

---

**Assinatura:**
- **Autor:** olDox222
- **Revisor:** (pendente)
- **Data de Revisão:** (pendente)

---

