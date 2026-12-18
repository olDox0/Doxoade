# DIRTY: doxoade gui faces CLI
**Data:** 2026-12-17 | **Branch:** feat/benzaiten-faces-cli | **Status:** T1-T4 concluida

## Comandos Rapidos

### Ciclo Completo
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx
    doxoade gui faces run notepad_dx
    doxoade gui faces run notepad_dx --web

### Gerenciamento
    doxoade gui faces list
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx --standalone
    doxoade gui faces run notepad_dx --width 1200 --height 800 --web

### Self-Testes Diretos (ProDeNov SS3.1.9)
    python -m doxoade.tools.benzaiten_gui.faces_manager
    python -m doxoade.commands.gui_faces_cmd

### Diagnostico
    doxoade gui diag
    doxoade gui build
    cat .doxoade/websys/notepad_dx/runtime.log

### Reset Registry
    python -c "from doxoade.tools.benzaiten_gui.faces_manager import _write_registry; _write_registry({})"

## Troubleshooting

| Sintoma | Causa | Solucao |
|---------|-------|---------|
| DLL ausente | dxgui.dll nao existe | doxoade gui build |
| Compilador C nao encontrado | gcc fora do PATH | Instalar w64devkit ou --standalone |
| Face nao abre WebView2 | DT-001 ponte unidirecional | Usar --web |
| Nome invalido | Caracteres especiais | Usar [a-zA-Z0-9_] |
| Ping nao responde browser | HermesRouter nao iniciado | Verificar backend/app.py |
| Registry corrompido | Write simultaneo | Deletar faces_registry.json |
| Shadow nao aparece | Template desatualizado | Recriar com --force |

## Estrutura Gerada por Face
    tools/faces/{nome}/
      frontend/index.html    (Shadow runtime + Hermes bridge)
      frontend/style.css     (Tema escuro Benzaiten)
      frontend/script.js     (Ping via dx_send)
      backend/app.py         (HermesRouter + serve entrypoint)
      face.json              (Metadados)
      {nome}.exe             (Launcher C apos build)

## Paths Importantes
    Templates:       doxoade/tools/benzaiten_gui/templates/web_app/
    Registry Global: %USERPROFILE%/.doxoade/benzaiten/faces_registry.json
    Faces Locais:    {project}/tools/faces/{nome}/
    DLL Benzaiten:   %USERPROFILE%/.doxoade/benzaiten/dxgui.dll
    Logs Runtime:    .doxoade/websys/{nome}/runtime.log

## Notas Tecnicas
    DT-001: Ponte Python->JS unidirecional. Modo --web funciona independente.
    Shadow: Ativo por padrao. Desativar so se causar conflito.
    Launcher C: Build <2s. Fallback automatico para .bat/.sh se gcc ausente.
    Auto-build DLL: Dispara silenciosamente durante faces build.
    Android: Escopo futuro. Arquitetura atual compativel com shell Android.

# DIRTY: doxoade gui faces CLI
**Data:** 2026-12-17 | **Branch:** feat/benzaiten-faces-cli | **Status:** T1-T4 concluida

## Comandos Rapidos

### Ciclo Completo
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx
    doxoade gui faces run notepad_dx
    doxoade gui faces run notepad_dx --web

### Gerenciamento
    doxoade gui faces list
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx --standalone
    doxoade gui faces run notepad_dx --width 1200 --height 800 --web

### Self-Testes Diretos (ProDeNov SS3.1.9)
    python -m doxoade.tools.benzaiten_gui.faces_manager
    python -m doxoade.commands.gui_faces_cmd

### Diagnostico
    doxoade gui diag
    doxoade gui build
    cat .doxoade/websys/notepad_dx/runtime.log

### Reset Registry
    python -c "from doxoade.tools.benzaiten_gui.faces_manager import _write_registry; _write_registry({})"

## Troubleshooting

| Sintoma | Causa | Solucao |
|---------|-------|---------|
| DLL ausente | dxgui.dll nao existe | doxoade gui build |
| Compilador C nao encontrado | gcc fora do PATH | Instalar w64devkit ou --standalone |
| Face nao abre WebView2 | DT-001 ponte unidirecional | Usar --web |
| Nome invalido | Caracteres especiais | Usar [a-zA-Z0-9_] |
| Ping nao responde browser | HermesRouter nao iniciado | Verificar backend/app.py |
| Registry corrompido | Write simultaneo | Deletar faces_registry.json |
| Shadow nao aparece | Template desatualizado | Recriar com --force |

## Estrutura Gerada por Face
    tools/faces/{nome}/
      frontend/index.html    (Shadow runtime + Hermes bridge)
      frontend/style.css     (Tema escuro Benzaiten)
      frontend/script.js     (Ping via dx_send)
      backend/app.py         (HermesRouter + serve entrypoint)
      face.json              (Metadados)
      {nome}.exe             (Launcher C apos build)

## Paths Importantes
    Templates:       doxoade/tools/benzaiten_gui/templates/web_app/
    Registry Global: %USERPROFILE%/.doxoade/benzaiten/faces_registry.json
    Faces Locais:    {project}/tools/faces/{nome}/
    DLL Benzaiten:   %USERPROFILE%/.doxoade/benzaiten/dxgui.dll
    Logs Runtime:    .doxoade/websys/{nome}/runtime.log

## Notas Tecnicas
    DT-001: Ponte Python->JS unidirecional. Modo --web funciona independente.
    Shadow: Ativo por padrao. Desativar so se causar conflito.
    Launcher C: Build <2s. Fallback automatico para .bat/.sh se gcc ausente.
    Auto-build DLL: Dispara silenciosamente durante faces build.
    Android: Escopo futuro. Arquitetura atual compativel com shell Android.

---

# DIRTY: doxoade gui faces CLI
**Data:** 2026-12-17 | **Branch:** feat/benzaiten-faces-cli | **Status:** T1-T4 + OBS concluidos

## Comandos Rapidos

### Ciclo Completo
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx
    doxoade gui faces run notepad_dx
    doxoade gui faces run notepad_dx --web

### Gerenciamento
    doxoade gui faces list
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx --standalone
    doxoade gui faces run notepad_dx --width 1200 --height 800 --web

### Self-Testes Diretos (ProDeNov SS3.1.9)
    python -m doxoade.tools.benzaiten_gui.faces_manager
    python -m doxoade.commands.gui_faces_cmd
    python -m doxoade.tools.benzaiten_gui.faces_diag

### Diagnostico e Observabilidade
    # Ver logs de runtime da face
    type .doxoade\faces\notepad_dx\runtime.log
    # Ver logs de erro da face
    type .doxoade\faces\notepad_dx\error.log
    # Verificar DLL e simbolos web
    doxoade gui diag
    # Auto-build manual da DLL
    doxoade gui build
    # Reset registry global
    python -c "from doxoade.tools.benzaiten_gui.faces_manager import _write_registry; _write_registry({})"

### Debug DT-001 (Ponte Unidirecional)
    # Rodar com verbose para ver logs HERMES detalhados
    set DXGUI_VERBOSE=1
    doxoade gui faces run notepad_dx
    # Verificar se eval_js esta executando no C++
    # No terminal, procure por: [HERMES] eval_js OK id=...
    # Se aparecer mas UI nao atualiza, problema e no JS __dx_receive__

## Troubleshooting

| Sintoma | Causa | Solucao |
|---------|-------|---------|
| DLL ausente | dxgui.dll nao existe | doxoade gui build |
| Compilador C nao encontrado | gcc fora do PATH | Instalar w64devkit ou --standalone |
| Face nao abre WebView2 | DT-001 ponte unidirecional | Usar --web como fallback |
| Nome invalido | Caracteres especiais | Usar [a-zA-Z0-9_] |
| Ping nao responde browser | Sem backend Python no browser | Esperado; use modo nativo para teste real |
| Registry corrompido | Write simultaneo | Deletar faces_registry.json |
| Shadow nao aparece | Template desatualizado | Recriar com --force |
| eval_js OK mas UI nao atualiza | DT-001: __dx_receive__ nao processa | Verificar console DevTools (F12) |
| Logs vazios em .doxoade/faces/ | Bridge JS nao conectada | Verificar [FacesDiag] no console JS |

## Estrutura Gerada por Face
    tools/faces/{nome}/
      frontend/index.html    (Shadow completo + Hermes bridge inline)
      frontend/style.css     (Tema escuro Benzaiten)
      frontend/script.js     (Ping via dx_send + feedback visual)
      backend/app.py         (HermesRouter + FacesDiagBridge + serve)
      face.json              (Metadados)
      {nome}.exe             (Launcher C apos build)

## Paths Importantes
    Templates:       doxoade/tools/benzaiten_gui/templates/web_app/
    Registry Global: %USERPROFILE%/.doxoade/benzaiten/faces_registry.json
    Faces Locais:    {project}/tools/faces/{nome}/
    DLL Benzaiten:   %USERPROFILE%/.doxoade/benzaiten/dxgui.dll
    Logs Runtime:    .doxoade/faces/{nome}/runtime.log
    Logs Erro:       .doxoade/faces/{nome}/error.log
    Modulo Diag:     doxoade/tools/benzaiten_gui/faces_diag.py

## Notas Tecnicas
    DT-001: Ponte Python->JS unidirecional. Modo --web funciona independente.
    Shadow: Ativo por padrao. Inclui console hijack, fetch tracker, input setter, trace helper.
    Launcher C: Build <2s. Fallback automatico para .bat/.sh se gcc ausente.
    Auto-build DLL: Dispara silenciosamente durante faces build. Encoding UTF-8 forcado.
    FacesDiagBridge: Recebe eventos shadow via HermesRouter action 'doxoade:diag'.
    Android: Escopo futuro. Arquitetura atual compativel com shell Android.

# DIRTY: doxoade gui faces CLI
**Data:** 2026-12-17 | **Branch:** feat/benzaiten-faces-cli | **Status:** T1-T4 + OBS concluídos

## Comandos Rápidos

### Ciclo Completo
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx
    doxoade gui faces run notepad_dx
    doxoade gui faces run notepad_dx --web

### Gerenciamento
    doxoade gui faces list
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx --standalone
    doxoade gui faces run notepad_dx --width 1200 --height 800 --web

### Self-Testes Diretos (ProDeNov §3.1.9)
    python -m doxoade.tools.benzaiten_gui.faces_manager
    python -m doxoade.commands.gui_faces_cmd
    python -m doxoade.tools.benzaiten_gui.faces_diag

### Diagnóstico e Observabilidade
    # Ver logs de runtime da face
    type .doxoade\faces\notepad_dx\runtime.log
    # Ver logs de erro da face
    type .doxoade\faces\notepad_dx\error.log
    # Verificar DLL e símbolos web
    doxoade gui diag
    # Auto-build manual da DLL
    doxoade gui build
    # Reset registry global
    python -c "from doxoade.tools.benzaiten_gui.faces_manager import _write_registry; _write_registry({})"

### Debug DT-001 (Ponte Unidirecional)
    # Rodar com verbose para ver logs HERMES detalhados
    set DXGUI_VERBOSE=1
    doxoade gui faces run notepad_dx
    # Verificar se eval_js está executando no C++
    # No terminal, procure por: [HERMES] eval_js OK id=...
    # Se aparecer mas UI não atualiza, problema é no JS __dx_receive__

## Troubleshooting

| Sintoma | Causa | Solução |
|---------|-------|---------|
| DLL ausente | dxgui.dll não existe | `doxoade gui build` |
| Compilador C não encontrado | gcc fora do PATH | Instalar w64devkit ou usar `--standalone` |
| Face não abre WebView2 | DT-001 ponte unidirecional | Usar `--web` como fallback |
| Nome inválido | Caracteres especiais | Usar apenas `[a-zA-Z0-9_]` |
| Ping não responde browser | Sem backend Python no browser | Esperado; use modo nativo para teste real |
| Registry corrompido | Write simultâneo | Deletar `faces_registry.json` |
| Shadow não aparece | Template desatualizado | Recriar face com `--force` |
| eval_js OK mas UI não atualiza | DT-001: `__dx_receive__` não processa | Verificar console DevTools (F12) |
| Logs vazios em `.doxoade/faces/` | Bridge JS não conectada | Verificar `[FacesDiag]` no console JS |

## Estrutura Gerada por Face
    tools/faces/{nome}/
      frontend/index.html    (Shadow completo + Hermes bridge inline)
      frontend/style.css     (Tema escuro Benzaiten)
      frontend/script.js     (Ping via dx_send + feedback visual)
      backend/app.py         (HermesRouter + FacesDiagBridge + serve)
      face.json              (Metadados)
      {nome}.exe             (Launcher C após build)

## Paths Importantes
    Templates:       doxoade/tools/benzaiten_gui/templates/web_app/
    Registry Global: %USERPROFILE%/.doxoade/benzaiten/faces_registry.json
    Faces Locais:    {project}/tools/faces/{nome}/
    DLL Benzaiten:   %USERPROFILE%/.doxoade/benzaiten/dxgui.dll
    Logs Runtime:    .doxoade/faces/{nome}/runtime.log
    Logs Erro:       .doxoade/faces/{nome}/error.log
    Módulo Diag:     doxoade/tools/benzaiten_gui/faces_diag.py

## Notas Técnicas
    DT-001: Ponte Python->JS unidirecional. Modo --web funciona independente.
    Shadow: Ativo por padrão. Inclui console hijack, fetch tracker, input setter, trace helper.
    Launcher C: Build <2s. Fallback automático para .bat/.sh se gcc ausente.
    Auto-build DLL: Dispara silenciosamente durante `faces build`. Encoding UTF-8 forçado.
    FacesDiagBridge: Recebe eventos shadow via HermesRouter action 'doxoade:diag'.
    Android: Escopo futuro. Arquitetura atual compatível com shell Android.

---

# DIRTY: doxoade gui faces CLI
**Data:** 2026-12-17 | **Branch:** feat/benzaiten-faces-cli | **Status:** T1-T4 + OBS concluídos

## Comandos Rápidos

### Ciclo Completo
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx
    doxoade gui faces run notepad_dx
    doxoade gui faces run notepad_dx --web

### Gerenciamento
    doxoade gui faces list
    doxoade gui faces add notepad_dx --force
    doxoade gui faces build notepad_dx --standalone
    doxoade gui faces run notepad_dx --width 1200 --height 800 --web

### Self-Testes Diretos (ProDeNov §3.1.9)
    python -m doxoade.tools.benzaiten_gui.faces_manager
    python -m doxoade.commands.gui_faces_cmd
    python -m doxoade.tools.benzaiten_gui.faces_diag

### Diagnóstico e Observabilidade
    # Ver logs de runtime da face
    type .doxoade\faces\notepad_dx\runtime.log
    # Ver logs de erro da face
    type .doxoade\faces\notepad_dx\error.log
    # Verificar DLL e símbolos web
    doxoade gui diag
    # Auto-build manual da DLL
    doxoade gui build
    # Reset registry global
    python -c "from doxoade.tools.benzaiten_gui.faces_manager import _write_registry; _write_registry({})"

### Debug DT-001 (Ponte Unidirecional)
    # Rodar com verbose para ver logs HERMES detalhados
    set DXGUI_VERBOSE=1
    doxoade gui faces run notepad_dx
    # Verificar se eval_js está executando no C++
    # No terminal, procure por: [HERMES] eval_js OK id=...
    # Se aparecer mas UI não atualiza, problema é no JS __dx_receive__

## Troubleshooting

| Sintoma | Causa | Solução |
|---------|-------|---------|
| DLL ausente | dxgui.dll não existe | `doxoade gui build` |
| Compilador C não encontrado | gcc fora do PATH | Instalar w64devkit ou usar `--standalone` |
| Face não abre WebView2 | DT-001 ponte unidirecional | Usar `--web` como fallback |
| Nome inválido | Caracteres especiais | Usar apenas `[a-zA-Z0-9_]` |
| Ping não responde browser | Sem backend Python no browser | Esperado; use modo nativo para teste real |
| Registry corrompido | Write simultâneo | Deletar `faces_registry.json` |
| Shadow não aparece | Template desatualizado | Recriar face com `--force` |
| eval_js OK mas UI não atualiza | DT-001: `__dx_receive__` não processa | Verificar console DevTools (F12) |
| Logs vazios em `.doxoade/faces/` | Bridge JS não conectada | Verificar `[FacesDiag]` no console JS |

## Estrutura Gerada por Face
    tools/faces/{nome}/
      frontend/index.html    (Shadow completo + Hermes bridge inline)
      frontend/style.css     (Tema escuro Benzaiten)
      frontend/script.js     (Ping via dx_send + feedback visual)
      backend/app.py         (HermesRouter + FacesDiagBridge + serve)
      face.json              (Metadados)
      {nome}.exe             (Launcher C após build)

## Paths Importantes
    Templates:       doxoade/tools/benzaiten_gui/templates/web_app/
    Registry Global: %USERPROFILE%/.doxoade/benzaiten/faces_registry.json
    Faces Locais:    {project}/tools/faces/{nome}/
    DLL Benzaiten:   %USERPROFILE%/.doxoade/benzaiten/dxgui.dll
    Logs Runtime:    .doxoade/faces/{nome}/runtime.log
    Logs Erro:       .doxoade/faces/{nome}/error.log
    Módulo Diag:     doxoade/tools/benzaiten_gui/faces_diag.py

## Notas Técnicas
    DT-001: Ponte Python->JS unidirecional. Modo --web funciona independente.
    Shadow: Ativo por padrão. Inclui console hijack, fetch tracker, input setter, trace helper.
    Launcher C: Build <2s. Fallback automático para .bat/.sh se gcc ausente.
    Auto-build DLL: Dispara silenciosamente durante `faces build`. Encoding UTF-8 forçado.
    FacesDiagBridge: Recebe eventos shadow via HermesRouter action 'doxoade:diag'.
    Android: Escopo futuro. Arquitetura atual compatível com shell Android.
