# BLITZ-BENZAITEN-SYSUTILS: Estado, Dívidas e Roteiro Android

**Projeto:** `Projeto SysUtils` / `Doxoade Benzaiten`
**Data:** 2026-12-05
**Status:** Base Funcional com Dívidas Críticas de Ponte
**Conformidade:** `ProDeNov` (Seções 0 a 7)

---

## 0. Resumo Executivo

O sistema `websys` + `benzaiten_gui` está **operacional em 70%**:
- ✅ Build inline com shadowing funciona (28KB, 137ms)
- ✅ Janela WebView2 abre via `dxgui.dll`
- ✅ Navegação HTTP local funciona (GET 200)
- ✅ JS envia mensagens ao Python via `__dx_send__` (log confirma)
- ❌ **Resposta Python→JS não chega** (ponte unidirecional)
- ❌ **Shadowing não emite eventos de UI** (silêncio total)
- ⚠️ **Latência de 60s na criação da janela** (anormal)

**Decisão:** Documentar como dívida técnica e avançar para testes Android, onde a ponte `__dx_native__.send` (Java `@JavascriptInterface`) pode ser mais estável que o `webview_bind` do C++.

---

## 1. Matriz de Complexidade (ProDeNov 0.x)

| Componente | Complexidade | Status | Risco |
|---|---|---|---|
| `websys build` (inline + shadow) | Baixa | ✅ Estável | Nenhum |
| `benzaiten_gui` (janela WebView2) | Média | ⚠️ Funcional | Latência 60s |
| `HermesRouter` (Python) | Média | ⚠️ Unidirecional | Resposta não chega |
| `dx_hermes.js` (JS universal) | Média | ⚠️ Funcional | Depende de `__dx_receive__` |
| Shadowing (auto-instrumentação) | Alta | ❌ Silencioso | Eventos não emitidos |
| Android APK (benzaiten_shell) | Média | 🔄 Pendente | RIT 1 & 2 |

---

## 2. Dívidas Técnicas Identificadas

### DT-001: Ponte Unidirecional (Crítica)
**Sintoma:**
```
[JS→PY] {"id":"dx_1_otwadk","action":"sysutils:ping","payload":{"msg":"init"}}
```
A mensagem chega ao Python, o `HermesRouter` registra, mas `__dx_receive__` nunca é chamado no JS.

**Causas Hipotéticas:**
1. `dxgui_eval_js` no C++ não executa o callback (wrapper de `document.readyState` pode estar falhando)
2. O `safe_json` no `_send_response` tem escape incorreto (aspas duplas dentro de aspas simples)
3. O `webview_eval` retorna código de erro silencioso

**Mitigação:**
- Adicionar log no `dxgui_eval_js` do C++ para confirmar execução
- Testar `__dx_receive__` manual via DevTools (`--debug`)
- Simplificar o payload de resposta para `{"id":"...","status":"success","payload":{}}`

**Prioridade:** 🔴 Alta (bloqueia funcionalidade)

---

### DT-002: Shadowing Silencioso (Alta)
**Sintoma:** Nenhum evento `ui`, `focus`, `mutation`, `evt` aparece nos logs após clicar nos botões.

**Causas Hipotéticas:**
1. O `DIAGNOSTIC_RUNTIME` não está sendo injetado antes do `script.js` (ordem de inline)
2. O `addEventListener` monkey-patch não cobre `onclick` inline (vetor 3)
3. Os eventos são emitidos mas o `emit` falha silenciosamente

**Mitigação:**
- Verificar ordem de injeção no `_inline`: shadow deve vir **antes** de `dx_hermes.js` e `script.js`
- Adicionar `console.info('[Shadow] ativo')` no topo do runtime para confirmar injeção
- Testar com `addEventListener` explícito no `script.js` para isolar o vetor

**Prioridade:** 🟡 Média (bloqueia diagnóstico)

---

### DT-003: Latência de 60s na Criação da Janela (Média)
**Sintoma:**
```
02:26:59,012 [INFO] Criando janela Benzaiten...
02:27:59,527 [INFO] Janela Benzaiten criada com sucesso  ← 60s depois
```

**Causas Hipotéticas:**
1. `webview_create` está fazendo download do WebView2 Runtime na primeira execução
2. O `dxgui_create_window` está bloqueando em alguma chamada de rede
3. O `os.add_dll_directory` está causando delay de resolução de DLL

**Mitigação:**
- Verificar se o WebView2 Runtime está instalado (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.dll`)
- Adicionar log no `dxgui_create_window` do C++ para identificar o gargalo
- Testar com `DXGUI_VERBOSE=1` para ativar `dxtrace`

**Prioridade:** 🟡 Média (impacta UX de dev)

---

### DT-004: Favicon 404 (Baixa)
**Sintoma:** `GET /favicon.ico HTTP/1.1" 404`

**Mitigação:** Adicionar `<link rel="icon" href="data:,">` no HTML ou servir um favicon vazio.

**Prioridade:** 🟢 Baixa (ruído de log)

---

## 3. Roteiro Android (RIT 3 & 4)

### 3.1. Objetivo
Validar a ponte Hermes no Android, onde o `@JavascriptInterface` do Java é mais maduro que o `webview_bind` do C++.

### 3.2. Pré-requisitos (RIT 1 & 2)
- [x] `android_sys/core/sdk_installer.py` — SDK headless configurado
- [x] `android_sys/templates/benzaiten_shell/` — Casca APK com `MainActivity.java`
- [x] `android_sys/core/apk_builder.py` — Pipeline `aapt2 + d8 + apksigner`
- [ ] `android_sys/core/hermes_android.py` — Bridge Python↔JS via ADB

### 3.3. Tasklist RIT 3 (Compilação e Deploy)

| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T3.1 | `sysutils android build --source static/sysutils_gui` | APK gerado em `data/android_build/` com `index.html` inline | 🔴 |
| T3.2 | `sysutils android deploy` | APK instalado via `adb install -r` | 🔴 |
| T3.3 | `sysutils android run` | App abre automaticamente no celular | 🟡 |
| T3.4 | Validação visual | Interface renderiza sem erros de JS | 🔴 |

### 3.4. Tasklist RIT 4 (Homologação da Ponte)

| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T4.1 | Botão "Ping Backend" no celular | Log aparece no terminal Python via ADB | 🔴 |
| T4.2 | Resposta Python→JS | Status muda para "Conectado ✔" no celular | 🔴 |
| T4.3 | Shadowing no Android | Eventos `ui`, `focus` aparecem no log | 🟡 |
| T4.4 | Teste de latência | Ping responde em <500ms | 🟡 |

### 3.5. Arquitetura da Ponte Android

```
┌─────────────────────────────────────────────────────────────┐
│  Celular Android (benzaiten_shell APK)                      │
│                                                             │
│  ┌──────────────────┐      ┌──────────────────────────┐   │
│  │  WebView         │      │  MainActivity.java       │   │
│  │  ┌────────────┐  │      │  ┌────────────────────┐  │   │
│  │  │ index.html │  │◄────►│  │ @JavascriptInterface│  │   │
│  │  │ dx_hermes.js│  │ send │  │ __dx_native__.send()│  │   │
│  │  │ script.js  │  │      │  └────────────────────┘  │   │
│  │  └────────────┘  │      │           │              │   │
│  └──────────────────┘      └───────────┼──────────────┘   │
│                                         │                  │
│                                         ▼                  │
│                              ┌────────────────────┐       │
│                              │  Logcat / ADB      │       │
│                              │  (bridge para PC)  │       │
│                              └────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
          │
          │ Wi-Fi / USB
          ▼
┌─────────────────────────────────────────────────────────────┐
│  PC (Doxoade)                                               │
│                                                             │
│  ┌──────────────────┐      ┌──────────────────────────┐   │
│  │  adb_manager.py  │◄────►│  hermes_android.py       │   │
│  │  (logcat -s)     │      │  (parse JSON, dispatch)  │   │
│  └──────────────────┘      └──────────────────────────┘   │
│           │                                                │
│           ▼                                                │
│  ┌──────────────────┐                                      │
│  │  HermesRouter    │                                      │
│  │  (sysutils:ping) │                                      │
│  └──────────────────┘                                      │
└─────────────────────────────────────────────────────────────┘
```

### 3.6. Diferenças Críticas: Desktop vs Android

| Aspecto | Desktop (Benzaiten C++) | Android (Java WebView) |
|---|---|---|
| **Bridge JS→Native** | `webview_bind("__dx_send__", ...)` | `@JavascriptInterface public void send(String)` |
| **Bridge Native→JS** | `webview_eval("window.__dx_receive__(...)")` | `webView.evaluateJavascript("window.__dx_receive__(...)", null)` |
| **Timing** | Assíncrono via `webview_dispatch` | Assíncrono via `webView.post()` |
| **Maturidade** | ⚠️ Experimental (60s de latência) | ✅ Estável (API oficial Google) |
| **Debug** | DevTools via `--debug` | Chrome DevTools via `chrome://inspect` |

**Hipótese:** A ponte Android será mais estável porque o `@JavascriptInterface` é uma API oficial do Android desde a API 17, enquanto o `webview_bind` do `webview.h` é uma camada adicional que pode ter bugs de timing.

---

## 4. Plano de Ação Imediato

### Fase 1: Documentação (Atual)
- [x] Criar `blitz_benzaiten_sysutils.md`
- [ ] Revisar com o usuário

### Fase 2: Testes Android (RIT 3 & 4)
- [ ] Executar `sysutils android build --source static/sysutils_gui --apply`
- [ ] Validar APK gerado (tamanho, assets inline)
- [ ] Deploy via `sysutils android deploy`
- [ ] Testar ponte no celular

### Fase 3: Retorno ao Desktop (Se Android funcionar)
- [ ] Comparar comportamento da ponte Android vs Desktop
- [ ] Identificar se o bug está no `dxgui_eval_js` ou no `HermesRouter._send_response`
- [ ] Corrigir DT-001 com base nos aprendizados do Android

### Fase 4: Shadowing Robusto
- [ ] Corrigir ordem de injeção do `DIAGNOSTIC_RUNTIME`
- [ ] Validar eventos `ui`, `focus`, `mutation` no Android
- [ ] Portar correções de volta ao Desktop

---

## 5. Métricas de Sucesso

| Métrica | Atual | Meta |
|---|---|---|
| Tempo de build | 137ms | <200ms ✅ |
| Tamanho do APK | N/A | <500KB |
| Latência de criação da janela | 60s | <5s |
| Ping round-trip (JS→PY→JS) | ∞ (não responde) | <500ms |
| Eventos shadow por clique | 0 | ≥3 (`ui`, `evt`, `focus`) |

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

## 7. Próximos Passos

1. **Aprovar este documento** com o usuário
2. **Executar RIT 3**: `sysutils android build --source static/sysutils_gui --apply`
3. **Validar APK** no celular via `sysutils android deploy`
4. **Testar ponte** com botão "Ping Backend"
5. **Documentar resultados** e retornar ao Desktop se necessário

---

**Assinatura:**
- **Autor:** olDox222
- **Revisor:** (pendente)
- **Data de Revisão:** (pendente)
