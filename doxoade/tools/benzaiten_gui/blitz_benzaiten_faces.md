Blitzplan gerado conforme ProDeNov §1.2 e §5.7.

---

# ⚡ BLITZPLAN: `doxoade gui faces` CLI
**Data:** 2026-12-17  
**Autor:** olDox222 + IA  
**Status:** Rascunho → Aprovação  
**Branch Sugerida:** `feat/benzaiten-faces-cli`

## 0. Contexto & Objetivo
Criar subcomando `doxoade gui faces` para scaffolding, registro e build rápido de interfaces web (Benzaiten Webview2). Foco em prototipagem funcional com estrutura `frontend/` + `backend/` clara. Android é escopo futuro; arquitetura atual deve ser compatível.

## 1. Arquitetura Decidida
| Decisão | Justificativa |
|---|---|
| **Launcher C leve** como padrão de build | Build <2s, portável para Android shell futuro, PyInstaller como opção `--standalone` |
| **Registro global** em `%USERPROFILE%\.doxoade\benzaiten\faces_registry.json` | Coerente com motor global Benzaiten (§5.7 centralização) |
| **Template embutido** em `doxoade/tools/benzaiten_gui/templates/web_app/` | Zero dependência externa, copy-on-scaffold |
| **Auto-build da DLL** se ausente | UX fluida, log informativo obrigatório |
| **Estrutura `{frontend/, backend/}`** | Separação clara de concerns (ProDeNov §2.1.6.4) |

## 2. Placeholders & Arquivos

### 2.1 Novos Arquivos
```
doxoade/commands/gui_faces_cmd.py          # CLI click: faces, --add, --build, --list
doxoade/tools/benzaiten_gui/faces_manager.py  # Lógica: scaffold, registry, build orchestration
doxoade/tools/benzaiten_gui/templates/web_app/
├── frontend/
│   ├── index.html                         # Template base com dx_hermes.js stub
│   ├── style.css                          # Reset mínimo + variáveis CSS
│   └── script.js                          # Boilerplate com __dx_send__ example
└── backend/
    └── app.py                             # HermesRouter + ação ping pré-configurada
```

### 2.2 Modificações
```
doxoade/commands/gui_cmd.py                # Adicionar grupo `faces` ao grupo `gui` existente
```

## 3. Planos A/B/C (Anti Long Shot)

| Etapa | Plano A | Plano B | Plano C |
|---|---|---|---|
| **Scaffold** | Copiar template interno | Gerar arquivos inline via string | Erro claro + link para docs |
| **Registry** | JSON em `.doxoade/benzaiten/` | Fallback para dict em memória (warn) | Abortar com mensagem de permissão |
| **Build Launcher** | Compilar C launcher + embed path Python | Gerar .bat/.sh wrapper | PyInstaller direto (lento, warn) |
| **DLL Auto-Build** | Chamar `build_gui()` internamente | Sugerir comando manual | Continuar só com modo `--web` browser |
| **Run --web** | Abrir browser + subir server local | Server sem browser (log URL) | Erro se porta indisponível |

## 4. Tasklist Sequencial (RIT)

- [ ] **T1:** Criar `templates/web_app/` com frontend+backend boilerplate
- [ ] **T2:** Implementar `faces_manager.py` (scaffold, registry CRUD, build launcher)
- [ ] **T3:** Implementar `gui_faces_cmd.py` (click commands: list, add, build, run)
- [ ] **T4:** Integrar ao `gui_group` em `gui_cmd.py`
- [ ] **T5:** Auto-teste no próprio arquivo (`if __name__ == "__main__"`)
- [ ] **T6:** Teste E2E: `faces --add notepad_dx` → `faces --build notepad_dx` → `faces --run notepad_dx --web`
- [ ] **T7:** Revisão de regressão + documentação dirty

## 5. Pré-requisitos Verificados
- ✅ `core.py` já tem `_find_benzaiten_bin_dir()` e `_require_web()`
- ✅ `hermes_router.py` funcional para bridge JS↔PY
- ✅ `build_gui` em `gui_cmd.py` reutilizável para auto-build
- ✅ `serve_app` em `web_systems/serve.py` para modo `--web`

## 6. Riscos & Mitigações
| Risco | Prob. | Mitigação |
|---|---|---|
| Template desatualizado vs core Benzaiten | Média | Template importa `dx_hermes.js` via CDN local fallback |
| Registry corrompido por write simultâneo | Baixa | Write atômico (tmp + rename) |
| Launcher C não encontra Python no PATH | Média | Detecção em runtime + erro descritivo |
| DT-001 (ponte unidirecional) bloqueia teste | Alta | Modo `--web` browser funciona independente; bridge fix é task separada |

---

Esboço congelado com as definições. Segue o **Blitzplan Definitivo** para implementação.

---

# ⚡ BLITZPLAN: `doxoade gui faces` CLI
**Data:** 2026-12-17 | **Branch:** `feat/benzaiten-faces-cli`
**Status:** Aprovado → Implementação

## 0. Decisões Congeladas
| Tópico | Decisão | Justificativa |
|---|---|---|
| Storage | Local (`tools/faces/{nome}/`) + Registry Global | Portável, git-friendly, indexação centralizada |
| Run padrão | WebView2 (BenzaitenWindow) | Experiência nativa; `--web` como fallback funcional |
| Shadowing | **Ativo por padrão** no template | Diagnóstico contínuo sem custo de setup |
| Build inicial | Launcher C leve | <2s, portável Android futuro; PyInstaller = `--standalone` |
| Auto-build DLL | Sim, com log informativo | UX fluida conforme §5.7.1.4 |
| Template engine | Copy simples (shutil) | Zero deps novas, Jinja2 só se necessário depois |

## 1. Placeholders & Arquivos

### 1.1 Novos Arquivos
```
doxoade/commands/gui_faces_cmd.py              # CLI Click: faces group + subcommands
doxoade/tools/benzaiten_gui/faces_manager.py   # Lógica: scaffold, registry, build, run
doxoade/tools/benzaiten_gui/templates/web_app/
├── frontend/
│   ├── index.html                             # HTML base + shadow runtime inline
│   ├── style.css                              # Reset + variáveis CSS Benzaiten
│   └── script.js                              # Boilerplate __dx_send__ + ping
└── backend/
    └── app.py                                 # HermesRouter + serve entrypoint
```

### 1.2 Modificações
```
doxoade/commands/gui_cmd.py                    # Adicionar grupo `faces` ao grupo `gui`
```

## 2. Tasklist Sequencial (RIT)

- [ ] **T1:** Criar `templates/web_app/` com shadow runtime inline no `index.html`
- [ ] **T2:** Implementar `faces_manager.py` (scaffold, registry JSON atômico, build launcher, auto-build DLL)
- [ ] **T3:** Implementar `gui_faces_cmd.py` (add, list, build, run com --web/--standalone)
- [ ] **T4:** Integrar ao `gui_group` em `gui_cmd.py`
- [ ] **T5:** Self-teste no próprio arquivo (`if __name__ == "__main__"`)
- [ ] **T6:** Teste E2E: add → build → run (WebView2 + --web)
- [ ] **T7:** Revisão de regressão + dirty commands

## 3. Planos A/B/C

| Etapa | Plano A | Plano B | Plano C |
|---|---|---|---|
| Scaffold | Copiar template interno | Gerar inline via string | Erro descritivo + docs |
| Registry | JSON atômico em `.doxoade/benzaiten/` | Dict em memória (warn) | Abortar com msg permissão |
| Build | Launcher C + embed python path | .bat/.sh wrapper | PyInstaller direto (warn lento) |
| DLL ausente | Auto-build com log | Sugerir comando manual | Modo --web browser only |
| Run WebView2 | BenzaitenWindow(mode="web") | Fallback automático browser | Erro se DLL + browser falhar |
| Porta server | Porta 0 (auto) | Range 8765-8815 | Erro descritivo |

## 4. Riscos & Mitigações

| Risco | Prob. | Mitigação |
|---|---|---|
| DT-001 bloqueia WebView2 | Alta | `--web` funciona independente; bridge fix é task separada |
| Launcher C não acha Python | Média | Detecção runtime + flag `--python-path` + erro claro |
| Template desatualizado | Média | Versionamento em `face.json` + aviso de mismatch |
| Write simultâneo registry | Baixa | Write atômico (tmp + rename) |
| Shadow runtime quebra UI | Baixa | Try/catch isolado no runtime; nunca derruba app dev |

## 5. Pré-requisitos Verificados
- ✅ `core.py`: `_find_benzaiten_bin_dir()`, `_require_web()`, `BenzaitenWindow(mode="web")`
- ✅ `hermes_router.py`: Router funcional para bridge JS↔PY
- ✅ `build_gui` em `gui_cmd.py`: Reutilizável para auto-build
- ✅ `serve_app` em `web_systems/serve.py`: Server local com porta auto
- ✅ `DIAGNOSTIC_RUNTIME` em `build_web.py`: Shadow runtime já existente, adaptar para template

## 6. Critérios de Aceite
1. `doxoade gui faces --add notepad_dx` cria `tools/faces/notepad_dx/{frontend,backend}/`
2. `doxoade gui faces --build notepad_dx` gera exe launcher (<2s) ou avisa fallback
3. `doxoade gui faces --run notepad_dx` abre WebView2 com shadow ativo
4. `doxoade gui faces --run notepad_dx --web` abre browser como fallback
5. Registry global atualizado atomicamente após cada `--add`
6. Auto-build da DLL dispara automaticamente se ausente, com log informativo

---


