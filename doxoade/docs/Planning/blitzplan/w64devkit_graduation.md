# doxoade/docs/planning/blitzplan/w64devkit_graduation.md
"""
Blitzplan: Graduação do Toolchain (w64devkit → GCC/Clang Universal)
Objetivo: Remover dependências hardcoded de w64devkit e estabelecer um sistema de detecção e provisionamento nativo multiplataforma.
Status: Em Planejamento
Data: 2026-09-21
Responsável: Doxoade Core Team
"""

## 1. Requisição e Contexto
- **O que**: Migrar o sistema de build nativo (NeoVulcan/Metalcraft) de uma dependência empacotada (`w64devkit`) para detecção e uso de toolchains nativas do sistema (GCC/MinGW/Clang).
- **Onde**: Módulos `doxoade.tools.metalcraft`, `doxoade.tools.vulcan`, `doxoade.tools.hermes_systems.native`, e listas de ignorados (`filesystem.py`, `backup_engine.py`).
- **Quem**: Desenvolvedores do Doxoade e usuários finais que desejam compilar módulos nativos.
- **Quando**: Fase atual de estabilização da arquitetura (Q3/Q4 2026).
- **Por que**: O `w64devkit` hardcoded limita a portabilidade, infla o repositório, quebra em ambientes com espaços no caminho e impede o uso de toolchains já otimizadas no sistema do usuário (ex: MSYS2, Homebrew, apt).
- **Origem**: Refatoração arquitetural solicitada para preparar o sistema para builds multi-plataforma robustos.
- **Consequências**: Maior portabilidade, redução de complexidade de provisionamento, alinhamento com práticas padrão da indústria. Risco controlado de regressão em builds nativos se a detecção falhar.

## 2. O Problema
1. **Hardcoding**: Caminhos como `C:/w64devkit/bin/gcc.exe` ou `thirdparty/w64devkit` estão espalhados em +15 arquivos.
2. **Blacklists Sujeiras**: `w64devkit` está em listas de ignorados soberanos, tratando-o como "lixo" em vez de dependência opcional.
3. **Falsa Segurança**: O provisionador atual baixa um zip específico, que pode falhar em redes corporativas ou ficar desatualizado, em vez de usar o gerenciador de pacotes do SO.
4. **Typos e Fragilidade**: Ex: `trirdparty` em `vulcan/compiler.py` (linha 52).

## 3. A Solução (Arquitetura)
Criar uma camada de abstração única (`doxoade/tools/toolchain.py`) que atua como "Ma'at" (invariante de detecção):
1. Varre `os.environ["PATH"]` (prioridade máxima).
2. Verifica caminhos padrão do sistema (ex: `C:\msys64\ucrt64\bin`, `/usr/bin`, `/opt/homebrew/bin`).
3. Retorna o caminho absoluto do compilador ou `None`.
4. Atualiza todos os builders (`build_auto.py`, `build_decoder.py`, etc.) para consumir essa única fonte da verdade.

## 4. Planos de Contingência (Segurança)
- **Plano A (Principal)**: Implementação completa do detector universal. O comando `doxoade metal setup-tools` apenas verifica a presença do GCC e exibe instruções de instalação nativas (ex: `scoop install mingw` ou `apt install build-essential`) se não encontrado.
- **Plano B (Fallback de Segurança)**: Se a detecção universal falhar em um ambiente específico, o sistema permite que o usuário defina uma variável de ambiente `DOXOADE_TOOLCHAIN_PATH` ou mantenha o `w64devkit` na pasta `thirdparty/` **apenas como opção manual**, sem que o código o busque hardcoded por padrão. O provisionador de download é arquivado, não deletado (movido para `doxoade/tools/metalcraft/_legacy_provisioner.py`).

## 5. Roteiro de Implementação e Testagem (RIT)
*Seguir estritamente esta ordem. Não pular etapas.*

### Capítulo 1: A Fundação (Detector Central)
- [ ] Criar `doxoade/tools/toolchain.py` com `detect_gcc()` e `get_toolchain_install_instructions()`.
- [ ] Criar teste unitário simples (script de probe) para validar a detecção no sistema atual.

### Capítulo 2: O Provisionador (Metalcraft)
- [ ] Refatorar `doxoade/tools/metalcraft/provisioner.py`: renomear `download_w64devkit` para `setup_system_toolchain`.
- [ ] Atualizar `doxoade/commands/metalcraft.py` (`metal_setup_tools`) para usar a nova lógica.
- [ ] Mover o código antigo de download para `_legacy_provisioner.py` (Preservação).

### Capítulo 3: Refatoração dos Builders Nativos (Hefesto)
- [ ] Atualizar `doxoade/tools/hermes_systems/native/build_auto.py` (usar `detect_gcc()`).
- [ ] Atualizar `doxoade/tools/hermes_systems/native/build_decoder.py` (ajustar busca por `lzma` para multiplataforma).
- [ ] Atualizar `doxoade/tools/hermes_systems/native/build_decoder_simd.py`.
- [ ] Atualizar `doxoade/tools/hermes_systems/native/build_logger.py`.
- [ ] Atualizar `doxoade/tools/vulcan/native/build_mercury.py` (remover caminho absoluto do usuário `olDox222`).
- [ ] Atualizar `doxoade/tools/vulcan/native/build_mercury_v2.py`.
- [ ] Corrigir typo e atualizar `doxoade/tools/vulcan/compiler.py` (linha 52: `trirdparty` → usar `toolchain.py`).
- [ ] Simplificar `doxoade/commands/vulcan_cmd_forge.py` (`_ensure_gcc_in_path`).

### Capítulo 4: Limpeza de Blacklists (Ma'at)
- [ ] Remover `"w64devkit"` de `doxoade/commands/backup_systems/backup_engine.py`.
- [ ] Remover `"w64devkit"` de `doxoade/tools/filesystem.py`.
- [ ] Remover `"w64devkit"` de `doxoade/commands/init.py` (se aplicável em generates).
- [ ] Remover `"w64devkit"` de `tests/probe_patterns.py`.
- [ ] Remover `"w64devkit"` dos templates Lua (`lite_xl_systems/template/`).

### Capítulo 5: Documentação e UX (Apolo)
- [ ] Atualizar mensagens de erro em `run_c_lang.py` e `python_diagnostics.py`.
- [ ] Atualizar comentários em `hermes_decoder.c`, `hermes_decoder_simd.c` e `SIMD_DECODER.md`.
- [ ] Atualizar `doxoade/docs/Protocols/ProDeNov.md` (seção NEOVULCAN) para refletir "GCC/MinGW/Clang" em vez de apenas "w64devkit".

### Capítulo 6: Validação e Teste de Fogo
- [ ] Executar `doxoade search "w64devkit" -c` e validar que restaram apenas referências inofensivas (legado ou docs).
- [ ] Executar `doxoade metal setup-tools` em um ambiente sem GCC (validar instruções).
- [ ] Executar `doxoade metal setup-tools` em um ambiente com GCC (validar detecção).
- [ ] Realizar um build de teste (`doxoade metal build` ou compilação de decoder Hermes).

## 6. Checklist de Segurança e Regressão
- [ ] **Dry-Run**: Nenhuma alteração destrutiva (deleção de arquivos) será feita sem backup ou renomeação para `_legacy`.
- [ ] **Portabilidade**: O código novo foi testado mentalmente ou literalmente para Windows (MSYS2) e Linux (apt)? Sim.
- [ ] **Rastreabilidade**: Cada commit seguirá o padrão: `refactor(toolchain): [descrição curta] #w64devkit_graduation`.
- [ ] **Diagnóstico**: Se o build falhar, o sistema agora aponta para `get_toolchain_install_instructions()` em vez de falhar silenciosamente ou com erro genérico de "arquivo não encontrado".

## 7. Notas Técnicas e Dívida Zero
- A função `find_lzma()` em `build_decoder.py` precisa ser robusta para procurar em `C:\msys64\ucrt64\lib` e `/usr/lib`, não apenas em caminhos do w64devkit.
- O typo `trirdparty` em `vulcan/compiler.py` é uma dívida técnica que será quitada neste blitz.
- Manter a compatibilidade com a flag `-march=westmere` ou `-msse4.2` nos builders, pois isso é independente do toolchain, mas depende do GCC/Clang estar presente.

---

# PLANO CAP 1 e 2
"""
Blitzplan — Capítulos 1 e 2: Fundação do Toolchain Universal
Objetivo: Criar o detector central de compiladores e refatorar o provisionador Metalcraft.
Status: Planejamento
Data: 2026-09-21
Prioridade: ALTA (bloqueia os capítulos subsequentes)
Prazo estimado: 1 sessão de desenvolvimento (~2h)
"""

## 0. Contexto e Justificativa
- **O que**: Criar uma camada de abstração única (`doxoade/tools/toolchain.py`) que detecta GCC/Clang em qualquer SO, e refatorar o provisionador do Metalcraft para usar essa camada.
- **Por que**: Atualmente, +15 arquivos duplicam lógica de detecção de `w64devkit` com caminhos hardcoded. Isso quebra em ambientes com espaços no PATH, impede portabilidade para Linux/macOS, e cria dívida técnica.
- **Origem**: Refatoração arquitetural solicitada para preparar o sistema para builds multi-plataforma.
- **Consequências**: Redução de ~200 linhas de código duplicado, portabilidade real, e base sólida para os capítulos 3-6.

## 1. Brainstorming e Análise de Viabilidade

### 1.1 Brainstorming
- **Ideia inicial**: Criar um módulo `toolchain.py` que usa `shutil.which('gcc')` como primeira estratégia, depois varre caminhos padrão do sistema (MSYS2, MinGW, Homebrew, apt).
- **Fallback**: Se nada for encontrado, retornar `None` e exibir instruções de instalação específicas do SO.
- **Integração**: O provisionador atual (`download_w64devkit`) será arquivado (não deletado) em `_legacy_provisioner.py` para preservação histórica.

### 1.2 Análise de Viabilidade
- **Viabilidade**: ALTA. `shutil.which` é stdlib, funciona em todos os SOs. Caminhos padrão do MSYS2/MinGW são bem documentados.
- **Manutenção**: BAIXA. Um único ponto de mudança para adicionar novos caminhos de toolchain no futuro.
- **Escalabilidade**: ALTA. O detector pode ser estendido para suportar Clang, MSVC, ou outros compiladores sem quebrar os consumers.
- **Risco**: MÉDIO. Se a detecção falhar em um ambiente exótico, o usuário receberá instruções claras em vez de um erro silencioso.

## 2. Tasklist e Checklist

### Capítulo 1: A Fundação (Detector Central)
- [ ] **1.1** Criar `doxoade/tools/toolchain.py` com placeholders (docstring, imports, esboço de funções).
- [ ] **1.2** Implementar `detect_gcc()`: varre PATH, depois caminhos padrão do SO, depois fallback para Clang.
- [ ] **1.3** Implementar `get_toolchain_install_instructions()`: retorna instruções específicas por SO.
- [ ] **1.4** Criar script de probe (`tests/probe_toolchain.py`) para validar a detecção.
- [ ] **1.5** Revisão de regressão: garantir que nenhum arquivo existente quebrou.

### Capítulo 2: O Provisionador (Metalcraft)
- [ ] **2.1** Mover `download_w64devkit` de `provisioner.py` para `_legacy_provisioner.py` (preservação).
- [ ] **2.2** Criar nova função `setup_system_toolchain()` em `provisioner.py` usando o detector do Cap. 1.
- [ ] **2.3** Atualizar `doxoade/commands/metalcraft.py` (`metal_setup_tools`) para chamar a nova função.
- [ ] **2.4** Revisão de regressão: testar `doxoade metal setup-tools` com e sem GCC no PATH.

## 3. Planos de Contingência (Segurança)

### Plano A (Principal)
- Implementação completa do detector universal. O provisionador apenas verifica a presença do GCC e exibe instruções de instalação nativas se não encontrado.
- **Critério de sucesso**: `detect_gcc()` retorna um caminho válido em ambientes com GCC instalado, e `None` + instruções claras em ambientes sem GCC.

### Plano B (Fallback de Segurança)
- Se a detecção universal falhar em um ambiente específico (ex: MSYS2 em caminho não padrão), o usuário pode definir a variável de ambiente `DOXOADE_TOOLCHAIN_PATH` para forçar o caminho do compilador.
- **Implementação**: Adicionar verificação de `os.environ.get('DOXOADE_TOOLCHAIN_PATH')` como primeira estratégia em `detect_gcc()`.

### Plano C (Preservação)
- Se o usuário quiser manter o comportamento antigo (download do w64devkit), o código legado estará disponível em `_legacy_provisioner.py` e pode ser chamado manualmente via `doxoade metal setup-tools --legacy`.
- **Implementação**: Adicionar flag `--legacy` ao comando `metal_setup_tools`.

## 4. Placeholders (Esboço de Código)

### 4.1 `doxoade/tools/toolchain.py`
```python
# doxoade/tools/toolchain.py
"""
Detector Central de Toolchain (Hefesto/Ma'at)
==============================================
Fonte única da verdade para detecção de compiladores (GCC/Clang).
Substitui a lógica duplicada espalhada em +15 arquivos.

Estratégia de detecção (em ordem):
1. Variável de ambiente DOXOADE_TOOLCHAIN_PATH (override manual)
2. shutil.which('gcc') — varre o PATH do sistema
3. Caminhos padrão do sistema (MSYS2, MinGW, Homebrew, apt)
4. Fallback para Clang (macOS/Linux)

Retorna o caminho absoluto do compilador ou None.
"""
import os
import shutil
import platform
from pathlib import Path

def detect_gcc() -> str | None:
    """
    Detecta o compilador GCC (ou Clang como fallback) no sistema.
    
    Returns:
        str: Caminho absoluto do compilador, ou None se não encontrado.
    
    Strategy:
        1. DOXOADE_TOOLCHAIN_PATH (override manual)
        2. PATH do sistema (shutil.which)
        3. Caminhos padrão (MSYS2, MinGW, Homebrew)
        4. Fallback para Clang
    """
    # Placeholder: implementar lógica de detecção
    pass

def get_toolchain_install_instructions() -> str:
    """
    Retorna instruções de instalação do GCC baseadas no sistema operacional.
    
    Returns:
        str: Instruções formatadas para o usuário.
    """
    # Placeholder: implementar instruções por SO
    pass
```

### 4.2 `tests/probe_toolchain.py`
```python
# tests/probe_toolchain.py
"""
Probe de validação do Detector Central de Toolchain.
Testa a detecção em diferentes cenários:
- GCC no PATH
- GCC em caminho padrão (MSYS2)
- Sem GCC (deve retornar None + instruções)
"""
import sys
from pathlib import Path

# Adiciona o root do projeto ao sys.path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions

def test_detect_gcc():
    """Testa a detecção do GCC."""
    gcc_path = detect_gcc()
    if gcc_path:
        print(f"✔ GCC detectado: {gcc_path}")
    else:
        print("✘ GCC não detectado")
        print(get_toolchain_install_instructions())

if __name__ == '__main__':
    test_detect_gcc()
```

### 4.3 `doxoade/tools/metalcraft/_legacy_provisioner.py`
```python
# doxoade/tools/metalcraft/_legacy_provisioner.py
"""
[LEGADO] Provisionador do w64devkit (arquivado em 2026-09-21).
Este código foi substituído pelo detector central em toolchain.py.
Mantido para preservação histórica e fallback manual.

Uso manual (se necessário):
    from doxoade.tools.metalcraft._legacy_provisioner import download_w64devkit
    download_w64devkit(target_path)
"""
import urllib.request
import zipfile
import shutil
from pathlib import Path

def download_w64devkit(target_path: Path):
    """[LEGADO] Baixa e extrai os binários do w64devkit (Release v1.21.0)."""
    # Placeholder: mover código original de provisioner.py
    pass
```

### 4.4 `doxoade/tools/metalcraft/provisioner.py` (refatorado)
```python
# doxoade/tools/metalcraft/provisioner.py
"""
Provisionador do Toolchain (Hefesto)
=====================================
Verifica a presença do GCC/Clang no sistema e orienta o usuário se necessário.
Substitui o download hardcoded do w64devkit.
"""
import click
from pathlib import Path
from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions

def setup_system_toolchain() -> bool:
    """
    Verifica a presença do GCC e orienta o usuário se necessário.
    
    Returns:
        bool: True se o toolchain está pronto, False se não.
    """
    # Placeholder: implementar lógica de verificação
    pass
```

### 4.5 `doxoade/commands/metalcraft.py` (refatorado)
```python
# Trecho de doxoade/commands/metalcraft.py (linha ~161)
@metal_group.command('setup-tools')
@click.option('--legacy', is_flag=True, help='Usa o provisionador legado (download do w64devkit).')
@click.pass_context
def metal_setup_tools(ctx, legacy):
    """🛠️  Provisionamento Automático: Verifica e orienta a instalação do GCC/Toolchain."""
    # Placeholder: implementar chamada ao novo provisionador
    pass
```

## 5. Roteiro de Implementação e Testagem (RIT)

### Fase 1: Implementação do Capítulo 1
1. Criar `doxoade/tools/toolchain.py` com os placeholders.
2. Implementar `detect_gcc()` com as 4 estratégias de detecção.
3. Implementar `get_toolchain_install_instructions()` com instruções para Windows, Linux e macOS.
4. Criar `tests/probe_toolchain.py` e executar para validar.

### Fase 2: Implementação do Capítulo 2
1. Mover `download_w64devkit` para `_legacy_provisioner.py`.
2. Criar `setup_system_toolchain()` em `provisioner.py`.
3. Atualizar `metal_setup_tools` em `metalcraft.py` para usar o novo provisionador.
4. Adicionar flag `--legacy` para fallback.

### Fase 3: Teste de Fogo
1. Executar `python tests/probe_toolchain.py` em um ambiente com GCC (deve detectar).
2. Executar `python tests/probe_toolchain.py` em um ambiente sem GCC (deve exibir instruções).
3. Executar `doxoade metal setup-tools` (deve funcionar com o novo provisionador).
4. Executar `doxoade metal setup-tools --legacy` (deve funcionar com o provisionador legado).

### Fase 4: Revisão de Regressão
1. Executar `doxoade search "w64devkit" -c` para confirmar que as referências ainda existem (serão removidas nos capítulos 3-6).
2. Verificar que nenhum arquivo existente quebrou (importar `doxoade.tools.metalcraft.provisioner` deve funcionar).
3. Commit com mensagem: `refactor(toolchain): add central detector and refactor provisioner #w64devkit_graduation`.

## 6. Checklist de Segurança e Regressão
- [ ] **Dry-Run**: Nenhum arquivo existente será deletado, apenas arquivado (`_legacy_provisioner.py`).
- [ ] **Portabilidade**: O código foi testado mentalmente para Windows (MSYS2), Linux (apt) e macOS (Homebrew)? Sim.
- [ ] **Rastreabilidade**: Cada commit seguirá o padrão: `refactor(toolchain): [descrição curta] #w64devkit_graduation`.
- [ ] **Diagnóstico**: Se a detecção falhar, o sistema exibe instruções claras em vez de um erro genérico.
- [ ] **Fallback**: A variável de ambiente `DOXOADE_TOOLCHAIN_PATH` permite override manual se necessário.

## 7. Notas Técnicas
- A função `detect_gcc()` deve ser **rápida** (<100ms) para não atrasar o startup do Doxoade.
- As instruções de instalação devem ser **específicas** (ex: `scoop install mingw` no Windows, não apenas "instale o GCC").
- O provisionador legado (`_legacy_provisioner.py`) deve ser marcado como `[DOX-UNUSED]` no topo do arquivo para evitar uso acidental.
- O typo `trirdparty` em `vulcan/compiler.py` (linha 52) será corrigido no Capítulo 3, não aqui (foco no escopo).

---

# RIT - Cap 1 e 2
"""
RIT — Roteiro de Implementação e Testagem
Capítulos 1 e 2: Fundação do Toolchain Universal
Status: Pronto para Execução
Data: 2026-09-21
Tempo estimado: 2 horas
"""

## 🎯 Objetivo do RIT
Este roteiro guia a implementação dos Capítulos 1 e 2 do blitzplan `w64devkit_graduation.md`.
Cada passo tem:
- **Ação**: O que fazer (código exato)
- **Arquivo**: Onde aplicar
- **Teste**: Como validar
- **Critério**: O que é sucesso
- **Fallback**: O que fazer se falhar

---

## 📋 Fase 0: Preparação (10 minutos)

### Passo 0.1: Backup do Estado Atual
**Ação**: Criar snapshot do estado atual antes de qualquer mudança.
```bash
# No terminal, na raiz do projeto doxoade
git status
git add -A
git commit -m "chore: snapshot before toolchain graduation #w64devkit_graduation"
```

**Teste**: 
```bash
git log --oneline -1
```

**Critério de Sucesso**: Último commit é "chore: snapshot before toolchain graduation".

**Fallback**: Se `git status` mostrar mudanças não commitadas, resolva antes de continuar.

---

### Passo 0.2: Verificar Ambiente de Desenvolvimento
**Ação**: Confirmar que o Python do venv está ativo e funcional.
```bash
python --version
which python  # Linux/macOS
where python  # Windows
```

**Teste**:
```bash
python -c "import sys; print(sys.executable)"
```

**Critério de Sucesso**: O caminho do Python aponta para o venv do projeto (ex: `.../doxoade/venv/Scripts/python.exe`).

**Fallback**: Se apontar para Python global, ative o venv:
```bash
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

---

## 🔨 Fase 1: Implementação do Capítulo 1 — Detector Central (45 minutos)

### Passo 1.1: Criar Placeholder do toolchain.py
**Ação**: Criar o arquivo com estrutura básica.

**Arquivo**: `doxoade/tools/toolchain.py`

**Código**:
```python
# doxoade/tools/toolchain.py
"""
Detector Central de Toolchain (Hefesto/Ma'at)
==============================================
Fonte única da verdade para detecção de compiladores (GCC/Clang).
Substitui a lógica duplicada espalhada em +15 arquivos.

Estratégia de detecção (em ordem):
1. Variável de ambiente DOXOADE_TOOLCHAIN_PATH (override manual)
2. shutil.which('gcc') — varre o PATH do sistema
3. Caminhos padrão do sistema (MSYS2, MinGW, Homebrew, apt)
4. Fallback para Clang (macOS/Linux)

Retorna o caminho absoluto do compilador ou None.
"""
import os
import shutil
import platform
from pathlib import Path


def detect_gcc() -> str | None:
    """
    Detecta o compilador GCC (ou Clang como fallback) no sistema.
    
    Returns:
        str: Caminho absoluto do compilador, ou None se não encontrado.
    
    Strategy:
        1. DOXOADE_TOOLCHAIN_PATH (override manual)
        2. PATH do sistema (shutil.which)
        3. Caminhos padrão (MSYS2, MinGW, Homebrew)
        4. Fallback para Clang
    """
    # Placeholder: implementar lógica de detecção
    pass


def get_toolchain_install_instructions() -> str:
    """
    Retorna instruções de instalação do GCC baseadas no sistema operacional.
    
    Returns:
        str: Instruções formatadas para o usuário.
    """
    # Placeholder: implementar instruções por SO
    pass
```

**Teste**:
```bash
python -c "from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions; print('✔ Import OK')"
```

**Critério de Sucesso**: Mensagem "✔ Import OK" sem erros.

**Fallback**: Se falhar com `ModuleNotFoundError`, verifique se está no diretório raiz do projeto e se o venv está ativo.

---

### Passo 1.2: Implementar detect_gcc()
**Ação**: Substituir o placeholder da função `detect_gcc()` pela implementação completa.

**Arquivo**: `doxoade/tools/toolchain.py`

**Código** (substituir a função `detect_gcc`):
```python
def detect_gcc() -> str | None:
    """
    Detecta o compilador GCC (ou Clang como fallback) no sistema.
    
    Returns:
        str: Caminho absoluto do compilador, ou None se não encontrado.
    
    Strategy:
        1. DOXOADE_TOOLCHAIN_PATH (override manual)
        2. PATH do sistema (shutil.which)
        3. Caminhos padrão (MSYS2, MinGW, Homebrew)
        4. Fallback para Clang
    """
    # 1. Override manual via variável de ambiente
    env_path = os.environ.get('DOXOADE_TOOLCHAIN_PATH')
    if env_path:
        gcc_path = Path(env_path)
        if gcc_path.exists() and gcc_path.is_file():
            return str(gcc_path)
    
    # 2. PATH do sistema (shutil.which)
    gcc_path = shutil.which('gcc')
    if gcc_path:
        return gcc_path
    
    # 3. Caminhos padrão do sistema (Windows: MSYS2, MinGW)
    if os.name == 'nt':
        common_mingw_paths = [
            Path(r"C:\msys64\ucrt64\bin\gcc.exe"),
            Path(r"C:\msys64\mingw64\bin\gcc.exe"),
            Path(r"C:\mingw64\bin\gcc.exe"),
            Path(r"C:\MinGW\bin\gcc.exe"),
            Path(r"C:\Program Files\mingw-w64\x86_64-8.1.0-posix-seh-rt_v6-rev0\mingw64\bin\gcc.exe"),
        ]
        for path in common_mingw_paths:
            if path.exists():
                return str(path)
    
    # 4. Fallback para Clang (macOS/Linux)
    clang_path = shutil.which('clang')
    if clang_path:
        return clang_path
    
    # 5. Caminhos padrão (Linux/macOS)
    if os.name != 'nt':
        common_unix_paths = [
            Path("/usr/bin/gcc"),
            Path("/usr/local/bin/gcc"),
            Path("/opt/homebrew/bin/gcc"),  # macOS Apple Silicon
        ]
        for path in common_unix_paths:
            if path.exists():
                return str(path)
    
    return None
```

**Teste**:
```bash
python -c "from doxoade.tools.toolchain import detect_gcc; gcc = detect_gcc(); print(f'GCC: {gcc}' if gcc else 'GCC não encontrado')"
```

**Critério de Sucesso**: 
- Se GCC está instalado: mostra caminho absoluto (ex: `GCC: C:\msys64\ucrt64\bin\gcc.exe`)
- Se GCC não está instalado: mostra `GCC não encontrado`

**Fallback**: Se retornar `None` mas você sabe que GCC está instalado, verifique:
1. Se o PATH do sistema inclui o diretório do GCC
2. Se pode definir `DOXOADE_TOOLCHAIN_PATH` manualmente para testar

---

### Passo 1.3: Implementar get_toolchain_install_instructions()
**Ação**: Substituir o placeholder da função `get_toolchain_install_instructions()` pela implementação completa.

**Arquivo**: `doxoade/tools/toolchain.py`

**Código** (substituir a função `get_toolchain_install_instructions`):
```python
def get_toolchain_install_instructions() -> str:
    """
    Retorna instruções de instalação do GCC baseadas no sistema operacional.
    
    Returns:
        str: Instruções formatadas para o usuário.
    """
    system = platform.system()
    
    if system == "Windows":
        return (
            "🔧 GCC não encontrado no Windows.\n"
            "   Opção 1 (Recomendada): Instale o MSYS2 (https://www.msys2.org/) e execute:\n"
            "      pacman -S mingw-w64-ucrt-x86_64-gcc\n"
            "   Opção 2: Instale via Scoop:\n"
            "      scoop install mingw\n"
            "   Opção 3: Instale via Chocolatey:\n"
            "      choco install mingw\n"
            "   ⚠️  Após a instalação, adicione o diretório `bin` ao PATH do sistema ou reinicie o terminal."
        )
    elif system == "Linux":
        return (
            "🔧 GCC não encontrado no Linux.\n"
            "   Execute:\n"
            "      sudo apt update && sudo apt install build-essential  (Debian/Ubuntu)\n"
            "   Ou:\n"
            "      sudo dnf install gcc gcc-c++ make  (Fedora/RHEL)\n"
            "   Ou:\n"
            "      sudo pacman -S base-devel  (Arch Linux)"
        )
    elif system == "Darwin":
        return (
            "🔧 Compilador não encontrado no macOS.\n"
            "   Execute:\n"
            "      xcode-select --install\n"
            "   Isso instalará as Command Line Tools (inclui Clang compatível com GCC)."
        )
    
    return (
        "🔧 Compilador não encontrado.\n"
        "   Instale o GCC ou Clang através do gerenciador de pacotes do seu sistema."
    )
```

**Teste**:
```bash
python -c "from doxoade.tools.toolchain import get_toolchain_install_instructions; print(get_toolchain_install_instructions())"
```

**Critério de Sucesso**: Mostra instruções de instalação específicas para o SO atual (Windows/Linux/macOS).

**Fallback**: Se mostrar mensagem genérica, verifique se `platform.system()` retorna valor esperado (`Windows`, `Linux`, `Darwin`).

---

### Passo 1.4: Criar Script de Probe para Validação
**Ação**: Criar script de teste para validar o detector em diferentes cenários.

**Arquivo**: `tests/probe_toolchain.py`

**Código**:
```python
#!/usr/bin/env python3
# tests/probe_toolchain.py
"""
Probe de validação do Detector Central de Toolchain.
Testa a detecção em diferentes cenários:
- GCC no PATH
- GCC em caminho padrão (MSYS2)
- Sem GCC (deve retornar None + instruções)
"""
import sys
import os
from pathlib import Path

# Adiciona o root do projeto ao sys.path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions


def test_detect_gcc():
    """Testa a detecção do GCC."""
    print("=" * 80)
    print("🔍 TESTE: Detecção de GCC")
    print("=" * 80)
    
    gcc_path = detect_gcc()
    
    if gcc_path:
        print(f"✔ GCC detectado: {gcc_path}")
        
        # Valida se o arquivo existe
        if Path(gcc_path).exists():
            print(f"✔ Arquivo existe: {gcc_path}")
        else:
            print(f"✘ Arquivo NÃO existe: {gcc_path}")
            return False
        
        # Valida se é executável
        if os.access(gcc_path, os.X_OK):
            print(f"✔ Arquivo é executável")
        else:
            print(f"✘ Arquivo NÃO é executável")
            return False
        
        # Testa versão
        import subprocess
        try:
            result = subprocess.run([gcc_path, '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version_line = result.stdout.splitlines()[0]
                print(f"✔ Versão: {version_line}")
            else:
                print(f"✘ Falha ao obter versão")
                return False
        except Exception as e:
            print(f"✘ Erro ao executar gcc: {e}")
            return False
        
        return True
    else:
        print("✘ GCC não detectado")
        print("\n📋 Instruções de instalação:")
        print(get_toolchain_install_instructions())
        return False


def test_override_manual():
    """Testa o override manual via DOXOADE_TOOLCHAIN_PATH."""
    print("\n" + "=" * 80)
    print("🔍 TESTE: Override Manual (DOXOADE_TOOLCHAIN_PATH)")
    print("=" * 80)
    
    # Salva estado original
    original = os.environ.get('DOXOADE_TOOLCHAIN_PATH')
    
    # Testa com caminho inválido
    os.environ['DOXOADE_TOOLCHAIN_PATH'] = '/caminho/invalido/gcc.exe'
    gcc = detect_gcc()
    if gcc is None:
        print("✔ Override com caminho inválido retorna None (correto)")
    else:
        print(f"✘ Override com caminho inválido retornou: {gcc}")
        return False
    
    # Restaura estado original
    if original:
        os.environ['DOXOADE_TOOLCHAIN_PATH'] = original
    else:
        os.environ.pop('DOXOADE_TOOLCHAIN_PATH', None)
    
    return True


if __name__ == '__main__':
    print("\n🚀 Iniciando Probe do Detector de Toolchain\n")
    
    test1_ok = test_detect_gcc()
    test2_ok = test_override_manual()
    
    print("\n" + "=" * 80)
    print("📊 RESULTADO FINAL")
    print("=" * 80)
    print(f"Teste 1 (Detecção): {'✔ PASSOU' if test1_ok else '✘ FALHOU'}")
    print(f"Teste 2 (Override): {'✔ PASSOU' if test2_ok else '✘ FALHOU'}")
    
    if test1_ok and test2_ok:
        print("\n✔ Todos os testes passaram!")
        sys.exit(0)
    else:
        print("\n✘ Alguns testes falharam")
        sys.exit(1)
```

**Teste**:
```bash
python tests/probe_toolchain.py
```

**Critério de Sucesso**: 
- Se GCC está instalado: "✔ Todos os testes passaram!"
- Se GCC não está instalado: "✘ Alguns testes falharam" (mas o Teste 2 deve passar)

**Fallback**: Se o Teste 2 falhar, verifique se a lógica de override manual está correta em `detect_gcc()`.

---

## 🔨 Fase 2: Implementação do Capítulo 2 — Provisionador (45 minutos)

### Passo 2.1: Arquivar Código Legado
**Ação**: Mover o código de download do w64devkit para arquivo legado.

**Arquivo**: `doxoade/tools/metalcraft/_legacy_provisioner.py`

**Código**:
```python
# doxoade/tools/metalcraft/_legacy_provisioner.py
"""
[DOX-UNUSED] Provisionador Legado do w64devkit
===============================================
Arquivado em 2026-09-21 durante a graduação do toolchain.
Este código foi substituído pelo detector central em toolchain.py.

Mantido para preservação histórica e fallback manual.

Uso manual (se necessário):
    from doxoade.tools.metalcraft._legacy_provisioner import download_w64devkit
    download_w64devkit(target_path)
"""
import os
import urllib.request
import zipfile
import shutil
from pathlib import Path
from doxoade.tools.telemetry_tools.logger import chief_heartbeat


def download_w64devkit(target_path: Path):
    """[LEGADO] Baixa e extrai os binários do w64devkit (Release v1.21.0)."""
    url = "https://github.com/skeeto/w64devkit/releases/download/v1.21.0/w64devkit-1.21.0.zip"
    zip_tmp = target_path / "devkit.zip"
    
    chief_heartbeat("INFRA", "PROVISION_START", {"url": url, "target": str(target_path)})
    print("   📥 Baixando Toolchain Industrial v1.21.0 (85MB)...")
    
    try:
        opener = urllib.request.build_opener()
        opener.addheaders = [('User-agent', 'Mozilla/5.0')]
        urllib.request.install_opener(opener)
        urllib.request.urlretrieve(url, zip_tmp)
        
        print(f"   📦 Extraindo binários em {target_path.name}...")
        with zipfile.ZipFile(zip_tmp, 'r') as zip_ref:
            zip_ref.extractall(target_path)
        
        extracted_folder = target_path / "w64devkit"
        if extracted_folder.exists():
            for item in extracted_folder.iterdir():
                dest = target_path / item.name
                if dest.exists():
                    if dest.is_dir():
                        shutil.rmtree(dest)
                    else:
                        dest.unlink()
                shutil.move(str(item), str(target_path))
            shutil.rmtree(extracted_folder)
        
        zip_tmp.unlink()
        chief_heartbeat("INFRA", "PROVISION_SUCCESS", {"status": "Compiler Ready"})
        return True
    
    except Exception as e:
        chief_heartbeat("INFRA", "PROVISION_FAILED", {"error": str(e)})
        print(f"   ❌ Falha no provisionamento: {e}")
        return False
```

**Teste**:
```bash
python -c "from doxoade.tools.metalcraft._legacy_provisioner import download_w64devkit; print('✔ Import legado OK')"
```

**Critério de Sucesso**: Mensagem "✔ Import legado OK" sem erros.

**Fallback**: Se falhar, verifique se o arquivo foi criado no caminho correto.

---

### Passo 2.2: Refatorar provisioner.py
**Ação**: Substituir o conteúdo de `provisioner.py` pelo novo provisionador que usa o detector central.

**Arquivo**: `doxoade/tools/metalcraft/provisioner.py`

**Código** (substituir TODO o conteúdo):
```python
# -*- coding: utf-8 -*-
# doxoade/tools/metalcraft/provisioner.py
"""
Provisionador do Toolchain (Hefesto)
=====================================
Verifica a presença do GCC/Clang no sistema e orienta o usuário se necessário.
Substitui o download hardcoded do w64devkit.
"""
import click
from pathlib import Path
from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions


def setup_system_toolchain() -> bool:
    """
    Verifica a presença do GCC e orienta o usuário se necessário.
    
    Returns:
        bool: True se o toolchain está pronto, False se não.
    """
    gcc_path = detect_gcc()
    
    if gcc_path:
        click.secho(f"\n✅ Toolchain encontrado e pronto para uso!", fg="green", bold=True)
        click.echo(f"   Compilador: {gcc_path}")
        
        # Testa se funciona
        import subprocess
        try:
            result = subprocess.run([gcc_path, '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version_line = result.stdout.splitlines()[0]
                click.echo(f"   Versão: {version_line}")
                return True
            else:
                click.secho(f"   ⚠️  Compilador encontrado mas não executa corretamente", fg="yellow")
                return False
        except Exception as e:
            click.secho(f"   ⚠️  Erro ao testar compilador: {e}", fg="yellow")
            return False
    else:
        click.secho("\n⚠️  Compilador (GCC/Clang) não detectado no sistema.", fg="yellow", bold=True)
        click.echo(get_toolchain_install_instructions())
        return False
```

**Teste**:
```bash
python -c "from doxoade.tools.metalcraft.provisioner import setup_system_toolchain; print('✔ Import provisioner OK')"
```

**Critério de Sucesso**: Mensagem "✔ Import provisioner OK" sem erros.

**Fallback**: Se falhar, verifique se `toolchain.py` está no caminho correto e se os imports estão corretos.

---

### Passo 2.3: Atualizar Comando CLI metal_setup_tools
**Ação**: Refatorar o comando `metal_setup_tools` em `metalcraft.py` para usar o novo provisionador.

**Arquivo**: `doxoade/commands/metalcraft.py`

**Código** (substituir a função `metal_setup_tools`, linhas ~161-176):
```python
@metal_group.command('setup-tools')
@click.option('--legacy', is_flag=True, help='Usa o provisionador legado (download do w64devkit).')
@click.pass_context
def metal_setup_tools(ctx, legacy):
    """🛠️  Provisionamento Automático: Verifica e orienta a instalação do GCC/Toolchain."""
    from pathlib import Path
    
    if legacy:
        # Modo legado: download do w64devkit
        from doxoade.tools.metalcraft._legacy_provisioner import download_w64devkit
        
        core_root = Path(__file__).resolve().parents[2]
        target_dir = core_root / "thirdparty" / "w64devkit"
        target_dir.mkdir(parents=True, exist_ok=True)
        
        click.echo(f"{Fore.CYAN}⚒️  Doxoade Metalcraft: Modo Legado (w64devkit){Style.RESET_ALL}")
        
        if (target_dir / "bin" / "gcc.exe").exists():
            if not click.confirm(f"   {Fore.YELLOW}Compilador já detectado. Deseja reinstalar?{Style.RESET_ALL}"):
                return
        
        if download_w64devkit(target_dir):
            click.secho("\n✅ Toolchain pronto! GCC, Make e BusyBox instalados.", fg="green", bold=True)
            click.echo(f"   Local: {target_dir}")
        else:
            click.secho("\n❌ Erro ao configurar ambiente.", fg="red", bold=True)
    else:
        # Modo novo: detecção universal
        from doxoade.tools.metalcraft.provisioner import setup_system_toolchain
        
        click.echo(f"{Fore.CYAN}⚒️  Doxoade Metalcraft: Configuração de Toolchain Universal{Style.RESET_ALL}")
        
        if setup_system_toolchain():
            click.secho("   O sistema está pronto para compilações nativas.", fg="cyan")
        else:
            click.secho("   ⚠️  Siga as instruções acima para instalar o toolchain.", fg="yellow")
```

**Teste**:
```bash
python -c "from doxoade.commands.metalcraft import metal_setup_tools; print('✔ Import CLI OK')"
```

**Critério de Sucesso**: Mensagem "✔ Import CLI OK" sem erros.

**Fallback**: Se falhar, verifique se a flag `--legacy` foi adicionada corretamente e se os imports estão corretos.

---

### Passo 2.4: Teste do Comando CLI
**Ação**: Testar o comando `doxoade metal setup-tools` em ambos os modos.

**Teste 1** (modo novo):
```bash
doxoade metal setup-tools
```

**Critério de Sucesso**:
- Se GCC está instalado: mostra "✅ Toolchain encontrado e pronto para uso!"
- Se GCC não está instalado: mostra "⚠️  Compilador (GCC/Clang) não detectado" + instruções

**Fallback**: Se o comando falhar, verifique se o CLI do doxoade está instalado corretamente (`pip install -e .`).

**Teste 2** (modo legado):
```bash
doxoade metal setup-tools --legacy
```

**Critério de Sucesso**: Mostra "⚒️  Doxoade Metalcraft: Modo Legado (w64devkit)" e inicia download (se confirmado).

**Fallback**: Se falhar, verifique se o arquivo `_legacy_provisioner.py` está no caminho correto.

---

## 🔥 Fase 3: Validação Integrada (20 minutos)

### Passo 3.1: Teste de Regressão — Busca por w64devkit
**Ação**: Verificar que as referências a w64devkit ainda existem (serão removidas nos Caps. 3-6).

**Teste**:
```bash
doxoade search "w64devkit" -c
```

**Critério de Sucesso**: Mostra múltiplas ocorrências (esperado, pois ainda não refatoramos os builders).

**Fallback**: Se não mostrar nada, verifique se o comando `search` está funcionando.

---

### Passo 3.2: Teste de Import de Todos os Módulos
**Ação**: Validar que nenhum módulo existente quebrou.

**Teste**:
```bash
python -c "
from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions
from doxoade.tools.metalcraft.provisioner import setup_system_toolchain
from doxoade.tools.metalcraft._legacy_provisioner import download_w64devkit
from doxoade.commands.metalcraft import metal_setup_tools
print('✔ Todos os imports OK')
"
```

**Critério de Sucesso**: Mensagem "✔ Todos os imports OK" sem erros.

**Fallback**: Se algum import falhar, identifique qual e corrija o erro específico.

---

### Passo 3.3: Teste Funcional do Detector
**Ação**: Executar o probe completo.

**Teste**:
```bash
python tests/probe_toolchain.py
```

**Critério de Sucesso**: "✔ Todos os testes passaram!" (se GCC instalado) ou "✘ Alguns testes falharam" (se não instalado, mas Teste 2 deve passar).

**Fallback**: Se o Teste 1 falhar mas GCC está instalado, verifique se o PATH está correto.

---

## 📝 Fase 4: Commit e Documentação (10 minutos)

### Passo 4.1: Commit das Mudanças
**Ação**: Commitar as mudanças seguindo o padrão de rastreabilidade.

**Teste**:
```bash
git status
git add doxoade/tools/toolchain.py
git add doxoade/tools/metalcraft/provisioner.py
git add doxoade/tools/metalcraft/_legacy_provisioner.py
git add doxoade/commands/metalcraft.py
git add tests/probe_toolchain.py
git status
```

**Critério de Sucesso**: `git status` mostra os 5 arquivos staged.

**Fallback**: Se algum arquivo não aparecer, verifique o caminho.

---

### Passo 4.2: Commit Final
**Ação**: Commitar com mensagem padronizada.

**Teste**:
```bash
git commit -m "refactor(toolchain): add central detector and refactor provisioner #w64devkit_graduation"
```

**Critério de Sucesso**: Commit criado com sucesso.

**Fallback**: Se falhar, resolva conflitos ou erros de git.

---

## ✅ Checklist Final do RIT

Após completar todas as fases, valide:

- [ ] **Fase 0**: Backup criado, ambiente verificado
- [ ] **Fase 1**: `toolchain.py` criado, `detect_gcc()` funciona, `get_toolchain_install_instructions()` funciona, probe passa
- [ ] **Fase 2**: `_legacy_provisioner.py` criado, `provisioner.py` refatorado, `metal_setup_tools` atualizado, CLI funciona
- [ ] **Fase 3**: Busca por w64devkit mostra ocorrências, todos os imports funcionam, probe passa
- [ ] **Fase 4**: Commit criado com mensagem padronizada

---

## 🚨 Fallbacks Gerais

Se qualquer passo falhar:

1. **Verifique o ambiente**: Python correto? Venv ativo? Dependências instaladas?
2. **Leia a mensagem de erro**: Geralmente indica o problema exato.
3. **Consulte o blitzplan**: `cap_1_2_toolchain_foundation.md` tem detalhes de implementação.
4. **Reverta se necessário**: `git reset --hard HEAD~1` para voltar ao estado anterior.
5. **Peça ajuda**: Se o problema persistir, documente o erro e consulte o time.

---

---

# PLANO CAP. 3 e 4
"""
Blitzplan — Capítulos 3 e 4: Hefesto (Builders) + Ma'at (Blacklists)
Objetivo: Refatorar todos os builders nativos para usar o detector central, e limpar as blacklists soberanas.
Status: Planejamento
Data: 2026-09-21
Prioridade: ALTA (consolida a fundação do Cap. 1-2)
Prazo estimado: 2 sessões de desenvolvimento (~4h)
Dependências: Capítulos 1 e 2 concluídos.
"""

## 0. Contexto e Justificativa
- **O que**: Substituir a lógica duplicada de detecção de GCC em ~11 arquivos por chamadas ao `detect_gcc()` do `toolchain.py` (Cap. 1), e remover `"w64devkit"` de ~9 listas de ignorados.
- **Por que**: Atualmente, cada builder tem sua própria versão de `_detect_gcc()` com caminhos hardcoded (`thirdparty/w64devkit/bin/gcc.exe`). Isso quebra em ambientes sem w64devkit, duplica ~200 linhas de código, e cria dívida técnica. As blacklists tratam `w64devkit` como "lixo" quando deveria ser opcional.
- **Consequências**: Código mais limpo, portabilidade real, e base sólida para os capítulos 5-6.

## 1. Brainstorming e Análise de Viabilidade

### 1.1 Brainstorming
- **Ideia central**: Todos os builders devem importar `detect_gcc` de `doxoade.tools.toolchain` e usar como única fonte da verdade.
- **Padrão de refatoração**:
  - **Antes**: `def _detect_gcc(self): ... candidate = project_root / 'thirdparty' / 'w64devkit' / 'bin' / 'gcc.exe' ...`
  - **Depois**: `from doxoade.tools.toolchain import detect_gcc; gcc = detect_gcc()`
- **Caso especial**: `build_decoder.py` tem `find_lzma()` com caminhos hardcoded — precisa ser multiplataforma.
- **Caso especial**: `vulcan/compiler.py` tem typo `trirdparty` — será corrigido.
- **Caso especial**: `vulcan_cmd_forge.py` tem `_ensure_gcc_in_path()` que injeta no PATH — será simplificado.
- **Blacklists**: Remover `"w64devkit"` não quebra nada, pois o detector central já cuida da descoberta.

### 1.2 Análise de Viabilidade
- **Viabilidade**: ALTA. Substituição mecânica de chamadas, sem mudança de lógica de build.
- **Manutenção**: ALTA. Um único ponto de mudança futuro (em `toolchain.py`).
- **Escalabilidade**: ALTA. Novos builders usarão o mesmo padrão.
- **Risco**: MÉDIO. Se `detect_gcc()` falhar em um ambiente exótico, o build falhará — mas agora com mensagem clara (Cap. 1).

## 2. Tasklist e Checklist

### Capítulo 3: Refatoração dos Builders Nativos (Hefesto)
- [ ] **3.1** Refatorar `doxoade/tools/hermes_systems/native/build_auto.py` (remover `_detect_gcc` local).
- [ ] **3.2** Refatorar `doxoade/tools/hermes_systems/native/build_decoder.py` (ajustar `find_lzma` multiplataforma).
- [ ] **3.3** Refatorar `doxoade/tools/hermes_systems/native/build_decoder_simd.py` (remover busca hardcoded).
- [ ] **3.4** Refatorar `doxoade/tools/hermes_systems/native/build_logger.py` (remover `find_gcc` local).
- [ ] **3.5** Refatorar `doxoade/tools/vulcan/native/build_auto.py` (remover `_detect_gcc` local).
- [ ] **3.6** Refatorar `doxoade/tools/vulcan/native/build_mercury.py` (remover caminho absoluto do usuário).
- [ ] **3.7** Refatorar `doxoade/tools/vulcan/native/build_mercury_v2.py` (remover `find_gcc` local).
- [ ] **3.8** Corrigir typo e refatorar `doxoade/tools/vulcan/compiler.py` (`trirdparty` → `toolchain.py`).
- [ ] **3.9** Simplificar `doxoade/commands/vulcan_cmd_forge.py` (`_ensure_gcc_in_path`).
- [ ] **3.10** Refatorar `doxoade/tools/metalcraft/metal_toolchain.py` (`NexusToolchain`).
- [ ] **3.11** Refatorar `doxoade/tools/vulcan/diagnostic/__init__.py` (`_check_compiler`).
- [ ] **3.12** Revisão de regressão: testar build de decoder Hermes em ambiente com e sem w64devkit.

### Capítulo 4: Limpeza de Blacklists (Ma'at)
- [ ] **4.1** Remover `"w64devkit/"` de `doxoade/commands/backup_systems/backup_engine.py` (`HARDCODED_IGNORE`).
- [ ] **4.2** Remover `'w64devkit'` de `doxoade/tools/filesystem.py` (`SYSTEM_IGNORES`).
- [ ] **4.3** Remover `"w64devkit/"` de `doxoade/commands/init.py` (lista de ignorados, linha ~762).
- [ ] **4.4** Remover `'w64devkit'` de `doxoade/commands/refactor_systems/refactor_crlf.py` (`SKIP_DIRS`).
- [ ] **4.5** Remover `"w64devkit"` de `tests/probe_patterns.py` (`IGNORE_DIRS`).
- [ ] **4.6** Remover `"w64devkit/"` de `doxoade/commands/lite_xl_systems/template/02_blacklist.lua`.
- [ ] **4.7** Remover `["^w64devkit$"]` de `doxoade/commands/lite_xl_systems/template/06_tree_manager.lua`.
- [ ] **4.8** Remover `["^w64devkit$"]` de `doxoade/commands/lite_xl_systems/template/07_keymaps_and_help.lua` (2 ocorrências).
- [ ] **4.9** Revisão de regressão: executar `doxoade search "w64devkit" -c` e validar que restaram apenas referências inofensivas.

## 3. Planos de Contingência (Segurança)

### Plano A (Principal)
- Substituição direta de todas as chamadas locais de `_detect_gcc()` por `detect_gcc()` do `toolchain.py`.
- Para `find_lzma()`, expandir a busca para caminhos multiplataforma (MSYS2, Homebrew, apt).
- **Critério de sucesso**: Todos os builders funcionam com GCC no PATH ou em caminhos padrão do sistema.

### Plano B (Fallback de Segurança)
- Se `detect_gcc()` falhar em um ambiente específico, o usuário pode definir `DOXOADE_TOOLCHAIN_PATH` (já implementado no Cap. 1).
- Para `find_lzma()`, se não encontrar a biblioteca, exibir mensagem clara: "LZMA não encontrada. Instale via `pacman -S mingw-w64-ucrt-x86_64-xz` (MSYS2) ou `apt install liblzma-dev` (Linux)."
- **Implementação**: Adicionar verificação de `os.environ.get('DOXOADE_LZMA_PATH')` como override manual.

### Plano C (Preservação)
- Antes de deletar as funções locais `_detect_gcc()`, criar backups em `_legacy_builders.py` (um único arquivo) para referência histórica.
- **Implementação**: Mover código antigo para `doxoade/tools/hermes_systems/native/_legacy_builders.py` com docstring `[DOX-UNUSED]`.

## 4. Placeholders (Esboço de Código)

### 4.1 Padrão de Refatoração (aplicar em todos os builders)
```python
# ANTES (exemplo de build_auto.py):
def _detect_gcc(self) -> str:
    """Detecta GCC via NexusToolchain ou fallback."""
    try:
        from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain
        tc = NexusToolchain()
        if tc.detect():
            return tc.compiler_path
    except Exception:
        pass
    import shutil
    gcc = shutil.which('gcc')
    if gcc:
        return gcc
    return None

# DEPOIS:
from doxoade.tools.toolchain import detect_gcc

def build_with_gcc(self) -> bool:
    gcc = detect_gcc()
    if not gcc:
        from doxoade.tools.toolchain import get_toolchain_install_instructions
        print(f"  ✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")
        return False
    # ... resto do build
```

### 4.2 `doxoade/tools/hermes_systems/native/build_decoder.py` (find_lzma multiplataforma)
```python
def find_lzma():
    """Encontra a biblioteca LZMA no sistema (multiplataforma)."""
    import os
    from pathlib import Path
    
    search_paths = []
    if os.name == 'nt':
        search_paths.extend([
            Path(r"C:\msys64\ucrt64\lib"),
            Path(r"C:\msys64\mingw64\lib"),
            Path(r"C:\mingw64\lib"),
            Path(r"C:\MinGW\lib"),
        ])
    search_paths.extend([
        Path("/usr/lib"),
        Path("/usr/local/lib"),
        Path("/opt/homebrew/lib"),  # macOS Apple Silicon
        Path("/usr/lib/x86_64-linux-gnu"),  # Debian/Ubuntu
    ])
    
    # Override manual via variável de ambiente
    env_path = os.environ.get('DOXOADE_LZMA_PATH')
    if env_path:
        search_paths.insert(0, Path(env_path))
    
    for p in search_paths:
        if p.exists():
            for lib_file in p.glob("*lzma*"):
                if lib_file.suffix in ['.a', '.lib', '.so', '.dll.a']:
                    return str(p)
    
    print("⚠️  LZMA não encontrada. Instale via:")
    print("   Windows (MSYS2): pacman -S mingw-w64-ucrt-x86_64-xz")
    print("   Linux: sudo apt install liblzma-dev")
    print("   macOS: brew install xz")
    return None
```

### 4.3 `doxoade/tools/vulcan/compiler.py` (correção de typo)
```python
# ANTES (linha 52):
gcc_exe = core_root / 'trirdparty' / 'w64devkit' / 'bin' / 'gcc.exe'

# DEPOIS:
from doxoade.tools.toolchain import detect_gcc
gcc_exe_path = detect_gcc()
if gcc_exe_path:
    gcc_exe = Path(gcc_exe_path)
    bin_dir = str(gcc_exe.parent)
    env['PATH'] = bin_dir + os.pathsep + env.get('PATH', '')
```

### 4.4 `doxoade/commands/vulcan_cmd_forge.py` (simplificação)
```python
# ANTES:
def _ensure_gcc_in_path() -> 'str | None':
    # ~30 linhas de lógica hardcoded
    ...

# DEPOIS:
def _ensure_gcc_in_path() -> 'str | None':
    """Garante que gcc está no PATH para compilação."""
    from doxoade.tools.toolchain import detect_gcc
    gcc_path = detect_gcc()
    if gcc_path:
        gcc_dir = str(Path(gcc_path).parent)
        if gcc_dir not in os.environ.get('PATH', ''):
            os.environ['PATH'] = gcc_dir + os.pathsep + os.environ.get('PATH', '')
            return gcc_dir
    return None
```

### 4.5 `doxoade/tools/metalcraft/metal_toolchain.py` (refatoração)
```python
# ANTES:
class NexusToolchain:
    def detect(self):
        gcc = shutil.which("gcc")
        if gcc:
            self.compiler_path = gcc
            return True
        core_root = Path(__file__).resolve().parents[3]
        internal_gcc = core_root / "thirdparty" / "w64devkit" / "bin" / "gcc.exe"
        if internal_gcc.exists():
            self.compiler_path = str(internal_gcc)
            os.environ["PATH"] = str(internal_gcc.parent) + os.pathsep + os.environ.get("PATH", "")
            return True
        return False

# DEPOIS:
from doxoade.tools.toolchain import detect_gcc

class NexusToolchain:
    """Especialista em detecção de compiladores e SDKs (delegado ao toolchain.py)."""
    def __init__(self):
        self.compiler_path = None
        self.type = None
    
    def detect(self):
        gcc = detect_gcc()
        if gcc:
            self.compiler_path = gcc
            return True
        return False
    
    def get_version(self):
        import subprocess
        if not self.compiler_path: return "N/A"
        res = subprocess.run([self.compiler_path, "--version"], capture_output=True, text=True)
        return res.stdout.splitlines()[0]
```

### 4.6 Limpeza de Blacklists (exemplo)
```python
# ANTES (backup_engine.py):
HARDCODED_IGNORE = [
    ...
    ".doxoade_cache/",
    "w64devkit/",  # ← REMOVER
    "nppBackup/",
    ...
]

# DEPOIS:
HARDCODED_IGNORE = [
    ...
    ".doxoade_cache/",
    "nppBackup/",
    ...
]
```

## 5. Roteiro de Implementação e Testagem (RIT)

### Fase 1: Refatoração dos Builders (Cap. 3)
1. **Ordem de execução** (do menos crítico ao mais crítico):
   - `build_logger.py` → `build_mercury_v2.py` → `build_mercury.py` → `build_decoder_simd.py` → `build_decoder.py` → `build_auto.py` (hermes) → `build_auto.py` (vulcan) → `compiler.py` → `vulcan_cmd_forge.py` → `metal_toolchain.py` → `diagnostic/__init__.py`.
2. **Para cada arquivo**:
   - Importar `detect_gcc` de `doxoade.tools.toolchain`.
   - Remover função local `_detect_gcc()` ou `find_gcc()`.
   - Substituir chamadas por `detect_gcc()`.
   - Atualizar mensagens de erro para usar `get_toolchain_install_instructions()`.
3. **Teste incremental**: Após cada arquivo, executar `python -c "from doxoade.tools.hermes_systems.native import build_auto"` para validar imports.

### Fase 2: Limpeza de Blacklists (Cap. 4)
1. **Ordem de execução**:
   - Python: `backup_engine.py` → `filesystem.py` → `init.py` → `refactor_crlf.py` → `probe_patterns.py`.
   - Lua: `02_blacklist.lua` → `06_tree_manager.lua` → `07_keymaps_and_help.lua`.
2. **Para cada arquivo**:
   - Localizar a string `"w64devkit"` ou `"w64devkit/"`.
   - Remover a linha inteira (ou o elemento da lista).
   - Validar sintaxe (Python: `python -m py_compile`; Lua: `luac -p`).

### Fase 3: Teste de Fogo
1. Executar `doxoade search "w64devkit" -c` — deve restar apenas:
   - Comentários em `hermes_decoder.c`, `hermes_decoder_simd.c` (Cap. 5).
   - Documentação em `SIMD_DECODER.md`, `ProDeNov.md` (Cap. 5).
   - README em `thirdparty/w64devkit/README.md` (pode ser deletado manualmente).
2. Executar `python doxoade/tools/hermes_systems/native/build_auto.py` — deve compilar o decoder com sucesso.
3. Executar `doxoade metal setup-tools` — deve detectar o GCC e exibir instruções se não encontrado.
4. Executar `doxoade backup create` — deve funcionar sem ignorar `w64devkit/` (se existir).

### Fase 4: Revisão de Regressão
1. Executar `doxoade check` — deve passar sem erros relacionados a toolchain.
2. Validar que nenhum arquivo existente quebrou (importar todos os módulos refatorados).
3. Commit com mensagem: `refactor(toolchain): replace hardcoded gcc detection with central detector #w64devkit_graduation`.

## 6. Checklist de Segurança e Regressão
- [ ] **Dry-Run**: Nenhum arquivo será deletado, apenas refatorado. Código antigo será preservado em `_legacy_builders.py`.
- [ ] **Portabilidade**: O código foi testado mentalmente para Windows (MSYS2), Linux (apt) e macOS (Homebrew)? Sim.
- [ ] **Rastreabilidade**: Cada commit seguirá o padrão: `refactor(toolchain): [descrição curta] #w64devkit_graduation`.
- [ ] **Diagnóstico**: Se a detecção falhar, o sistema exibe instruções claras (via `get_toolchain_install_instructions()`).
- [ ] **Fallback**: A variável de ambiente `DOXOADE_TOOLCHAIN_PATH` permite override manual se necessário.
- [ ] **Blacklists**: Remover `w64devkit` não quebra backups, pois o detector central já cuida da descoberta.

## 7. Notas Técnicas
- **Typo `trirdparty`**: Será corrigido no `compiler.py` (linha 52). Isso é uma dívida técnica que será quitada neste capítulo.
- **Caminho absoluto do usuário**: `build_mercury.py` tem `C:/Users/olDox222/...` hardcoded — será removido e substituído por `detect_gcc()`.
- **`find_lzma()`**: A busca multiplataforma é crítica para o decoder Hermes funcionar em Linux/macOS.
- **Templates Lua**: As blacklists do Lite XL são geradas a partir de templates — se o usuário já tem uma instalação, precisará rodar `doxoade deploy` novamente para atualizar.
- **Ordem de execução**: Começar pelos builders menos críticos (`build_logger.py`) e terminar pelos mais críticos (`compiler.py`, `vulcan_cmd_forge.py`).

## 8. Métricas de Sucesso
- **Linhas de código removidas**: ~200 linhas de lógica duplicada.
- **Arquivos refatorados**: 11 builders + 9 blacklists = 20 arquivos.
- **Tempo estimado**: 4 horas (2 sessões de 2h).
- **Risco de regressão**: BAIXO (substituição mecânica, sem mudança de lógica de build).

---

# RIT cap. 3 e 4
"""
RIT — Roteiro de Implementação e Testagem
Capítulos 3 e 4: Hefesto (Builders) + Ma'at (Blacklists)
Status: Pronto para Execução
Data: 2026-09-21
Tempo estimado: 4 horas (2 sessões de 2h)
Dependências: RIT Cap 1-2 concluído e commitado.
"""

## 🎯 Objetivo do RIT
Este roteiro guia a implementação dos Capítulos 3 e 4 do blitzplan `w64devkit_graduation.md`.
- **Cap 3 (Hefesto)**: Refatorar 11 builders para usar `detect_gcc()` do `toolchain.py`.
- **Cap 4 (Ma'at)**: Remover `"w64devkit"` de 9 listas de ignorados.

Cada passo tem:
- **Ação**: O que fazer (código exato)
- **Arquivo**: Onde aplicar
- **Teste**: Como validar
- **Critério**: O que é sucesso
- **Fallback**: O que fazer se falhar

---

## 📋 Fase 0: Preparação (10 minutos)

### Passo 0.1: Snapshot do Estado Atual
**Ação**: Garantir que os Caps 1-2 estão commitados e o ambiente está limpo.
```bash
git status
git log --oneline -3
```

**Critério de Sucesso**: Último commit é `refactor(toolchain): add central detector and refactor provisioner #w64devkit_graduation`.

**Fallback**: Se houver mudanças não commitadas, commit ou stash antes de continuar.

---

### Passo 0.2: Verificar que o Detector Central Funciona
**Ação**: Validar que `detect_gcc()` está operacional antes de refatorar os builders.
```bash
python -c "from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions; gcc = detect_gcc(); print(f'GCC: {gcc}' if gcc else get_toolchain_install_instructions())"
```

**Critério de Sucesso**: Retorna caminho do GCC OU instruções de instalação (não `None` silencioso).

**Fallback**: Se falhar, volte ao RIT Cap 1-2 e resolva antes de continuar.

---

## 🔨 Fase 1: Refatoração dos Builders — Lote 1 (45 minutos)
*Ordem: do menos crítico ao mais crítico. Começamos com builders auxiliares.*

### Passo 1.1: Refatorar `build_logger.py`
**Arquivo**: `doxoade/tools/hermes_systems/native/build_logger.py`

**Ação**: Substituir a função `find_gcc()` local por import do detector central.

**Código** (substituir a função `find_gcc` inteira):
```python
# ANTES (linhas 14-22):
def find_gcc() -> str:
    """Detecta GCC via w64devkit no PATH ou thirdparty."""
    project_root = Path(__file__).resolve().parents[4]
    candidate = project_root / 'thirdparty' / 'w64devkit' / 'bin' / 'gcc.exe'
    if candidate.exists():
        return str(candidate)
    for p in os.environ.get('PATH', '').split(os.pathsep):
        candidate = Path(p.strip('"')) / 'gcc.exe'
        if candidate.exists():
            return str(candidate)
    return None

# DEPOIS:
from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions

def find_gcc() -> str:
    """Detecta GCC via detector central (toolchain.py)."""
    return detect_gcc()
```

**Também atualizar a mensagem de erro** (linha ~43):
```python
# ANTES:
print("✘ GCC não encontrado. Instale w64devkit ou adicione gcc ao PATH.")

# DEPOIS:
print(f"✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")
```

**Também atualizar a docstring** (linha 15):
```python
# ANTES:
"""Detecta GCC via w64devkit no PATH ou thirdparty."""

# DEPOIS:
"""Detecta GCC via detector central (toolchain.py)."""
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_logger import find_gcc; print(find_gcc())"
```

**Critério de Sucesso**: Retorna caminho do GCC ou `None`.

---

### Passo 1.2: Refatorar `build_mercury_v2.py`
**Arquivo**: `doxoade/tools/vulcan/native/build_mercury_v2.py`

**Ação**: Mesma lógica do Passo 1.1.

**Código** (substituir a função `find_gcc`):
```python
# ANTES (linhas 21-28):
def find_gcc() -> str | None:
    """Detecta GCC via w64devkit no PATH ou thirdparty."""
    project_root = Path(__file__).resolve().parents[4]
    candidate = project_root / 'thirdparty' / 'w64devkit' / 'bin' / 'gcc.exe'
    if candidate.exists():
        return str(candidate)
    for p in os.environ.get('PATH', '').split(os.pathsep):
        candidate = Path(p.strip('"')) / 'gcc.exe'
        if candidate.exists():
            return str(candidate)
    return None

# DEPOIS:
from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions

def find_gcc() -> str | None:
    """Detecta GCC via detector central (toolchain.py)."""
    return detect_gcc()
```

**Atualizar mensagem de erro** (linha ~50):
```python
# ANTES:
print("✘ GCC não encontrado. Instale w64devkit ou adicione gcc ao PATH.")

# DEPOIS:
print(f"✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")
```

**Atualizar docstring do módulo** (linha ~10):
```python
# ANTES:
  - Funciona com w64devkit (MinGW) sem precisar do python312.lib

# DEPOIS:
  - Funciona com GCC/MinGW/Clang sem precisar do python312.lib
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.native.build_mercury_v2 import find_gcc; print(find_gcc())"
```

**Critério de Sucesso**: Retorna caminho do GCC ou `None`.

---

### Passo 1.3: Refatorar `build_mercury.py` (CRÍTICO — caminho absoluto do usuário)
**Arquivo**: `doxoade/tools/vulcan/native/build_mercury.py`

**Ação**: Remover o caminho absoluto hardcoded do usuário `olDox222` e usar o detector central.

**Código** (substituir linhas ~16-18):
```python
# ANTES:
gcc = "C:/Users/olDox222/Documents/A20251122/DOSSIER/Altonomo/Projetos_E_Programas/Projeto OADE/doxoade/thirdparty/w64devkit/bin/gcc.exe"
if not Path(gcc).exists():
    gcc = "gcc"

# DEPOIS:
from doxoade.tools.toolchain import detect_gcc
gcc = detect_gcc() or "gcc"
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.native.build_mercury import build_mercury; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona sem erro.

**Fallback**: Se falhar, verifique se o `from doxoade.tools.toolchain import detect_gcc` está correto.

---

### Passo 1.4: Refatorar `build_decoder_simd.py`
**Arquivo**: `doxoade/tools/hermes_systems/native/build_decoder_simd.py`

**Ação**: Substituir a lógica de detecção hardcoded (linhas ~23-32).

**Código** (substituir o bloco de detecção):
```python
# ANTES (linhas 23-32):
gcc = None
project_root = Path(__file__).resolve().parents[4]
candidate = project_root / 'thirdparty' / 'w64devkit' / 'bin' / 'gcc.exe'
if candidate.exists():
    gcc = str(candidate)
else:
    for p in os.environ.get('PATH', '').split(os.pathsep):
        candidate = Path(p.strip('"')) / 'gcc.exe'
        if candidate.exists():
            gcc = str(candidate)
            break

# DEPOIS:
from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions
gcc = detect_gcc()
```

**Atualizar mensagem de erro** (linha ~35):
```python
# ANTES:
if not gcc:
    print("✘ GCC não encontrado.")
    return False

# DEPOIS:
if not gcc:
    print(f"✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")
    return False
```

**Atualizar comentário** (linha ~23):
```python
# ANTES:
# Caça o w64devkit no PATH ou thirdparty

# DEPOIS:
# Detecta GCC via detector central
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_decoder_simd import build_decoder_simd; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.5: Refatorar `build_decoder.py` (CRÍTICO — find_lzma multiplataforma)
**Arquivo**: `doxoade/tools/hermes_systems/native/build_decoder.py`

**Ação 1**: Atualizar docstring do módulo (linha ~6):
```python
# ANTES:
Usa o Metalcraft (w64devkit/GCC) para compilar o decoder C

# DEPOIS:
Usa GCC/MinGW/Clang via detector central para compilar o decoder C
```

**Ação 2**: Refatorar `find_lzma()` para ser multiplataforma (linhas ~28-38):
```python
# ANTES:
def find_lzma():
    """Encontra a biblioteca LZMA"""
    # No Windows com w64devkit, geralmente está em /lib ou /usr/lib
    search_paths = [
        Path("C:/w64devkit/lib"),
        Path("C:/w64devkit/x86_64-w64-mingw32/lib"),
        Path("/usr/lib"),
        Path("/usr/local/lib"),
    ]
    for path in search_paths:
        if path.exists():
            for lib_file in path.glob("*lzma*"):
                if lib_file.suffix in ['.a', '.lib']:
                    return path
    return None

# DEPOIS:
def find_lzma():
    """Encontra a biblioteca LZMA no sistema (multiplataforma)."""
    import os
    
    search_paths = []
    
    # Override manual via variável de ambiente
    env_path = os.environ.get('DOXOADE_LZMA_PATH')
    if env_path:
        search_paths.append(Path(env_path))
    
    # Windows: MSYS2, MinGW
    if os.name == 'nt':
        search_paths.extend([
            Path(r"C:\msys64\ucrt64\lib"),
            Path(r"C:\msys64\mingw64\lib"),
            Path(r"C:\mingw64\lib"),
            Path(r"C:\MinGW\lib"),
        ])
    
    # Linux/macOS
    search_paths.extend([
        Path("/usr/lib"),
        Path("/usr/local/lib"),
        Path("/opt/homebrew/lib"),  # macOS Apple Silicon
        Path("/usr/lib/x86_64-linux-gnu"),  # Debian/Ubuntu
    ])
    
    for path in search_paths:
        if path.exists():
            for lib_file in path.glob("*lzma*"):
                if lib_file.suffix in ['.a', '.lib', '.so', '.dll.a']:
                    return path
    
    print("⚠️  LZMA não encontrada. Instale via:")
    print("   Windows (MSYS2): pacman -S mingw-w64-ucrt-x86_64-xz")
    print("   Linux: sudo apt install liblzma-dev")
    print("   macOS: brew install xz")
    return None
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_decoder import find_lzma; print(find_lzma())"
```

**Critério de Sucesso**: Retorna caminho da lib LZMA ou `None` com instruções.

---

## 🔨 Fase 2: Refatoração dos Builders — Lote 2 (60 minutos)
*Agora os builders principais e classes.*

### Passo 2.1: Refatorar `build_auto.py` (hermes_systems)
**Arquivo**: `doxoade/tools/hermes_systems/native/build_auto.py`

**Ação 1**: Atualizar docstring do módulo (linha ~5):
```python
# ANTES:
Integra com w64devkit (MinGW-w64) via NexusToolchain.

# DEPOIS:
Integra com GCC/MinGW/Clang via detector central (toolchain.py).
```

**Ação 2**: Atualizar docstring da classe (linha ~17):
```python
# ANTES:
"""Builder automático do decoder C nativo via w64devkit."""

# DEPOIS:
"""Builder automático do decoder C nativo via GCC/Clang."""
```

**Ação 3**: Substituir o método `_detect_gcc` (linhas ~60-72):
```python
# ANTES:
def _detect_gcc(self) -> str:
    """Detecta GCC via NexusToolchain ou fallback."""
    try:
        from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain
        tc = NexusToolchain()
        if tc.detect():
            return tc.compiler_path
    except Exception:
        pass
    import shutil
    gcc = shutil.which('gcc')
    if gcc:
        return gcc
    return None

# DEPOIS:
def _detect_gcc(self) -> str:
    """Detecta GCC via detector central (toolchain.py)."""
    from doxoade.tools.toolchain import detect_gcc
    return detect_gcc()
```

**Ação 4**: Atualizar mensagens de erro (linhas ~167, 177, 180):
```python
# ANTES (linha 167):
"""Build principal via GCC direto (w64devkit)."""

# DEPOIS:
"""Build principal via GCC/Clang direto."""

# ANTES (linha 177):
print(f"  ✘ GCC não encontrado. Instale w64devkit.")

# DEPOIS:
from doxoade.tools.toolchain import get_toolchain_install_instructions
print(f"  ✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")

# ANTES (linha 180):
print(f"  🔨 [Native] Compilando via w64devkit (N2808 baseline)...")

# DEPOIS:
print(f"  🔨 [Native] Compilando via GCC/Clang (N2808 baseline)...")
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_auto import HermesNativeBuilder; b = HermesNativeBuilder('.'); print(b._detect_gcc())"
```

**Critério de Sucesso**: Retorna caminho do GCC ou `None`.

---

### Passo 2.2: Refatorar `build_auto.py` (vulcan/native)
**Arquivo**: `doxoade/tools/vulcan/native/build_auto.py`

**Ação**: Mesma lógica do Passo 2.1, mas neste arquivo específico.

**Atualizações**:
- Linha 5: docstring do módulo
- Linha 19: docstring da classe
- Linhas ~40-52: método `_detect_gcc`
- Linhas 101, 105, 112, 115: mensagens e docstrings

**Padrão de substituição**: idêntico ao Passo 2.1.

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.native.build_auto import HermesNativeBuilder; b = HermesNativeBuilder('.'); print(b._detect_gcc())"
```

**Critério de Sucesso**: Retorna caminho do GCC ou `None`.

---

### Passo 2.3: Refatorar `compiler.py` (CRÍTICO — typo `trirdparty`)
**Arquivo**: `doxoade/tools/vulcan/compiler.py`

**Ação**: Corrigir o typo `trirdparty` e usar o detector central (linhas ~50-58).

**Código** (substituir o método `_prepare_pitstop_env`):
```python
# ANTES (linhas 50-58):
def _prepare_pitstop_env(self):
    """Prepara o toolkit GCC apenas uma vez (Hefesto)."""
    if VulcanCompiler._cached_env is not None:
        return VulcanCompiler._cached_env
    core_root = Path(__file__).resolve().parents[3]
    gcc_exe = core_root / 'trirdparty' / 'w64devkit' / 'bin' / 'gcc.exe'
    env = os.environ.copy()
    if gcc_exe.exists():
        bin_dir = str(gcc_exe.parent)
        env['PATH'] = bin_dir + os.pathsep + env.get('PATH', '')
        env['CC'] = 'gcc'
        env['CXX'] = 'g++'
        env['DISTUTILS_USE_SDK'] = '1'
        env['PY_VULCAN_PITSTOP'] = '1'
    VulcanCompiler._cached_env = env
    return env

# DEPOIS:
def _prepare_pitstop_env(self):
    """Prepara o toolkit GCC apenas uma vez (Hefesto)."""
    if VulcanCompiler._cached_env is not None:
        return VulcanCompiler._cached_env
    
    from doxoade.tools.toolchain import detect_gcc
    env = os.environ.copy()
    
    gcc_path = detect_gcc()
    if gcc_path:
        bin_dir = str(Path(gcc_path).parent)
        env['PATH'] = bin_dir + os.pathsep + env.get('PATH', '')
        env['CC'] = 'gcc'
        env['CXX'] = 'g++'
        env['DISTUTILS_USE_SDK'] = '1'
        env['PY_VULCAN_PITSTOP'] = '1'
    
    VulcanCompiler._cached_env = env
    return env
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.compiler import VulcanCompiler; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona. O typo `trirdparty` foi eliminado.

---

### Passo 2.4: Refatorar `metal_toolchain.py` (NexusToolchain)
**Arquivo**: `doxoade/tools/metalcraft/metal_toolchain.py`

**Ação**: Simplificar a classe para delegar ao detector central.

**Código** (substituir TODO o conteúdo):
```python
# -*- coding: utf-8 -*-
# doxoade/tools/metalcraft/metal_toolchain.py
"""
NexusToolchain — Especialista em detecção de compiladores.
Delega a detecção real ao detector central (toolchain.py).
"""
import subprocess
from doxoade.tools.toolchain import detect_gcc


class NexusToolchain:
    """Especialista em detecção de compiladores e SDKs (delegado ao toolchain.py)."""
    
    def __init__(self):
        self.compiler_path = None
        self.type = None
    
    def detect(self):
        """Detecta o compilador via detector central."""
        gcc = detect_gcc()
        if gcc:
            self.compiler_path = gcc
            return True
        return False
    
    def get_version(self):
        """Retorna a versão do compilador detectado."""
        if not self.compiler_path:
            return "N/A"
        try:
            res = subprocess.run(
                [self.compiler_path, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return res.stdout.splitlines()[0]
        except Exception:
            return "N/A"
```

**Teste**:
```bash
python -c "from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain; tc = NexusToolchain(); print(tc.detect(), tc.compiler_path)"
```

**Critério de Sucesso**: `True` + caminho do GCC, ou `False` + `None`.

---

### Passo 2.5: Refatorar `vulcan_cmd_forge.py` (simplificar `_ensure_gcc_in_path`)
**Arquivo**: `doxoade/commands/vulcan_cmd_forge.py`

**Ação**: Simplificar a função `_ensure_gcc_in_path` (linhas ~87-113).

**Código** (substituir a função inteira):
```python
# ANTES (~30 linhas de lógica hardcoded):
def _ensure_gcc_in_path() -> 'str | None':
    """
    Garante que gcc está no PATH para compilação com --compiler=mingw32.
    Estratégia:
    1. Varre os.environ["PATH"] entrada por entrada procurando gcc.exe
    ...
    """
    # ... 30 linhas de código ...

# DEPOIS:
def _ensure_gcc_in_path() -> 'str | None':
    """
    Garante que gcc está no PATH para compilação.
    Delega a detecção ao detector central (toolchain.py).
    Retorna o diretório injetado (para log) ou None se já estava no PATH.
    """
    from doxoade.tools.toolchain import detect_gcc
    from pathlib import Path as _P
    
    gcc_path = detect_gcc()
    if not gcc_path:
        return None
    
    gcc_dir = str(_P(gcc_path).parent)
    current_path = os.environ.get('PATH', '')
    
    if gcc_dir in current_path:
        return None  # Já estava no PATH
    
    os.environ['PATH'] = gcc_dir + os.pathsep + current_path
    return gcc_dir
```

**Também atualizar o comentário** (linha ~122):
```python
# ANTES:
   2. gcc: varre os.environ["PATH"] manualmente (robusto a caminhos com espaços)
      e injeta w64devkit se necessário.

# DEPOIS:
   2. gcc: usa detector central (toolchain.py) e injeta no PATH se necessário.
```

**Teste**:
```bash
python -c "from doxoade.commands.vulcan_cmd_forge import _ensure_gcc_in_path; print(_ensure_gcc_in_path())"
```

**Critério de Sucesso**: Retorna diretório do GCC ou `None`.

---

### Passo 2.6: Refatorar `diagnostic/__init__.py` (VulcanDiagnostic)
**Arquivo**: `doxoade/tools/vulcan/diagnostic/__init__.py`

**Ação**: Atualizar o método `_check_compiler` (linhas ~33-44).

**Código** (substituir o método):
```python
# ANTES (linhas 33-44):
def _check_compiler(self):
    """Busca compilador no PATH ou na pasta 'opt' do Doxoade."""
    if shutil.which('gcc') or shutil.which('cl.exe'):
        return True
    internal_gcc = self.core_dir / 'thirdparty' / 'w64devkit' / 'bin' / 'gcc.exe'
    if internal_gcc.exists():
        bin_path = str(internal_gcc.parent)
        if bin_path not in os.environ['PATH']:
            os.environ['PATH'] = bin_path + os.pathsep + os.environ['PATH']
        return True
    self.issues.append(f"Compilador não encontrado. Instale o w64devkit em: {self.core_dir / 'thirdparty'}")
    return False

# DEPOIS:
def _check_compiler(self):
    """Busca compilador via detector central (toolchain.py)."""
    from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions
    
    gcc_path = detect_gcc()
    if gcc_path:
        bin_path = str(Path(gcc_path).parent)
        if bin_path not in os.environ.get('PATH', ''):
            os.environ['PATH'] = bin_path + os.pathsep + os.environ.get('PATH', '')
        return True
    
    self.issues.append(f"Compilador não encontrado.\n{get_toolchain_install_instructions()}")
    return False
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.diagnostic import VulcanDiagnostic; d = VulcanDiagnostic('.'); print(d._check_compiler())"
```

**Critério de Sucesso**: Retorna `True` ou `False` com mensagem clara.

---

## 🔨 Fase 3: Limpeza das Blacklists — Ma'at (30 minutos)
*Agora removemos `"w64devkit"` das listas de ignorados.*

### Passo 3.1: Remover de `backup_engine.py`
**Arquivo**: `doxoade/commands/backup_systems/backup_engine.py`

**Ação**: Remover a linha `"w64devkit/",` da lista `HARDCODED_IGNORE` (linha ~107).

**Código**:
```python
# ANTES (linhas ~105-109):
    ".doxoade/",
    ".doxoade_cache/",
    "w64devkit/",  # ← REMOVER ESTA LINHA
    "nppBackup/",
    "recovery_zone/",

# DEPOIS:
    ".doxoade/",
    ".doxoade_cache/",
    "nppBackup/",
    "recovery_zone/",
```

**Teste**:
```bash
python -c "from doxoade.commands.backup_systems.backup_engine import HARDCODED_IGNORE; print('w64devkit/' not in HARDCODED_IGNORE)"
```

**Critério de Sucesso**: `True` (w64devkit não está mais na lista).

---

### Passo 3.2: Remover de `filesystem.py`
**Arquivo**: `doxoade/tools/filesystem.py`

**Ação**: Remover `'w64devkit'` do set `SYSTEM_IGNORES` (linha ~13).

**Código**:
```python
# ANTES (linhas ~11-14):
SYSTEM_IGNORES = {
    '__init__.py', '.gitignore', 'pyproject.toml', 'README.md', 'LICENSE',
    'venv', '.git', '__pycache__', 'build', 'dist', '.doxoade', '.doxoade_cache',
    'node_modules', '.vscode', '.idea', 'pytest_temp_dir', '.dox_agent_workspace',
    'thirdparty', 'w64devkit', 'tests', 'regression_tests',  # ← REMOVER 'w64devkit'
}

# DEPOIS:
SYSTEM_IGNORES = {
    '__init__.py', '.gitignore', 'pyproject.toml', 'README.md', 'LICENSE',
    'venv', '.git', '__pycache__', 'build', 'dist', '.doxoade', '.doxoade_cache',
    'node_modules', '.vscode', '.idea', 'pytest_temp_dir', '.dox_agent_workspace',
    'thirdparty', 'tests', 'regression_tests',
}
```

**Teste**:
```bash
python -c "from doxoade.tools.filesystem import SYSTEM_IGNORES; print('w64devkit' not in SYSTEM_IGNORES)"
```

**Critério de Sucesso**: `True`.

---

### Passo 3.3: Remover de `refactor_crlf.py`
**Arquivo**: `doxoade/commands/refactor_systems/refactor_crlf.py`

**Ação**: Remover `'w64devkit'` do set `SKIP_DIRS` (linha ~14).

**Código**:
```python
# ANTES (linhas ~12-14):
SKIP_DIRS = {'venv', '.venv', '.git', '__pycache__', 'build', 'dist', '.doxoade',
             '.doxoade_cache', 'node_modules', 'nppbackup', 'pytest_temp_dir',
             'tests', 'regression_tests', 'thirdparty', 'w64devkit', 'recovery_zone'}

# DEPOIS:
SKIP_DIRS = {'venv', '.venv', '.git', '__pycache__', 'build', 'dist', '.doxoade',
             '.doxoade_cache', 'node_modules', 'nppbackup', 'pytest_temp_dir',
             'tests', 'regression_tests', 'thirdparty', 'recovery_zone'}
```

**Teste**:
```bash
python -c "from doxoade.commands.refactor_systems.refactor_crlf import SKIP_DIRS; print('w64devkit' not in SKIP_DIRS)"
```

**Critério de Sucesso**: `True`.

---

### Passo 3.4: Remover de `probe_patterns.py`
**Arquivo**: `tests/probe_patterns.py`

**Ação**: Remover `"w64devkit"` do set `IGNORE_DIRS` (linha ~32).

**Código**:
```python
# ANTES (linhas ~30-34):
IGNORE_DIRS = {
    ".git", "venv", ".venv", "__pycache__", ".doxoade", ".doxoade_cache",
    "build", "dist", "node_modules", "w64devkit", "tests",
    "regression_tests", "pytest_temp_dir", "recovery_zone", "nppBackup",
}

# DEPOIS:
IGNORE_DIRS = {
    ".git", "venv", ".venv", "__pycache__", ".doxoade", ".doxoade_cache",
    "build", "dist", "node_modules", "tests",
    "regression_tests", "pytest_temp_dir", "recovery_zone", "nppBackup",
}
```

**Teste**:
```bash
python -c "import sys; sys.path.insert(0, 'tests'); from probe_patterns import IGNORE_DIRS; print('w64devkit' not in IGNORE_DIRS)"
```

**Critério de Sucesso**: `True`.

---

### Passo 3.5: Remover dos Templates Lua (3 arquivos)
**Arquivos**:
- `doxoade/commands/lite_xl_systems/template/02_blacklist.lua` (linha 19)
- `doxoade/commands/lite_xl_systems/template/06_tree_manager.lua` (linha 88)
- `doxoade/commands/lite_xl_systems/template/07_keymaps_and_help.lua` (linhas 425 e 658)

**Ação**: Remover as linhas com `"w64devkit/"` ou `["^w64devkit$"]`.

**Exemplo** (02_blacklist.lua):
```lua
-- ANTES (linha 19):
  "%.doxoade_cache$",
  "w64devkit/",  -- ← REMOVER
  "%.tar%.gz$",

-- DEPOIS:
  "%.doxoade_cache$",
  "%.tar%.gz$",
```

**Exemplo** (06_tree_manager.lua):
```lua
-- ANTES (linha 88):
  ["^%.idea$"] = true, ["^%.vscode$"] = true, ["^%.doxoade_cache$"] = true, ["^w64devkit$"] = true,

-- DEPOIS:
  ["^%.idea$"] = true, ["^%.vscode$"] = true, ["^%.doxoade_cache$"] = true,
```

**Teste**:
```bash
python -c "
content = open('doxoade/commands/lite_xl_systems/template/02_blacklist.lua').read()
print('w64devkit' not in content)
"
```

**Critério de Sucesso**: `True` para todos os 3 arquivos.

---

## 🔥 Fase 4: Validação Integrada (30 minutos)

### Passo 4.1: Busca Residual de w64devkit
**Ação**: Executar busca para ver o que restou.
```bash
doxoade search "w64devkit" -c
```

**Critério de Sucesso**: Restaram apenas:
- Comentários em `hermes_decoder.c`, `hermes_decoder_simd.c` (Cap 5)
- Documentação em `SIMD_DECODER.md`, `ProDeNov.md` (Cap 5)
- README em `thirdparty/w64devkit/README.md` (inofensivo)
- `_legacy_provisioner.py` (arquivado intencionalmente)

**Fallback**: Se houver referências em builders ou blacklists, volte e corrija.

---

### Passo 4.2: Teste de Imports de Todos os Builders
**Ação**: Validar que nenhum builder quebrou.
```bash
python -c "
from doxoade.tools.hermes_systems.native.build_auto import HermesNativeBuilder
from doxoade.tools.hermes_systems.native.build_decoder import build_decoder
from doxoade.tools.hermes_systems.native.build_decoder_simd import build_decoder_simd
from doxoade.tools.hermes_systems.native.build_logger import build_logger
from doxoade.tools.vulcan.native.build_auto import HermesNativeBuilder as VHB
from doxoade.tools.vulcan.native.build_mercury import build_mercury
from doxoade.tools.vulcan.native.build_mercury_v2 import build_mercury as build_mercury_v2
from doxoade.tools.vulcan.compiler import VulcanCompiler
from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain
from doxoade.tools.vulcan.diagnostic import VulcanDiagnostic
from doxoade.commands.vulcan_cmd_forge import _ensure_gcc_in_path
print('✔ Todos os imports OK')
"
```

**Critério de Sucesso**: "✔ Todos os imports OK" sem erros.

**Fallback**: Identifique qual import falhou e corrija.

---

### Passo 4.3: Teste Funcional do Detector em Cada Builder
**Ação**: Validar que cada builder detecta o GCC corretamente.
```bash
python -c "
from doxoade.tools.hermes_systems.native.build_auto import HermesNativeBuilder
b = HermesNativeBuilder('.')
print('build_auto (hermes):', b._detect_gcc())

from doxoade.tools.vulcan.native.build_auto import HermesNativeBuilder as VHB
vb = VHB('.')
print('build_auto (vulcan):', vb._detect_gcc())

from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain
tc = NexusToolchain()
print('NexusToolchain:', tc.detect(), tc.compiler_path)

from doxoade.commands.vulcan_cmd_forge import _ensure_gcc_in_path
print('_ensure_gcc_in_path:', _ensure_gcc_in_path())
"
```

**Critério de Sucesso**: Todos retornam caminho do GCC (ou `None` se não instalado).

---

### Passo 4.4: Teste de Blacklists
**Ação**: Validar que `w64devkit` não está mais nas blacklists.
```bash
python -c "
from doxoade.commands.backup_systems.backup_engine import HARDCODED_IGNORE
from doxoade.tools.filesystem import SYSTEM_IGNORES
from doxoade.commands.refactor_systems.refactor_crlf import SKIP_DIRS

assert 'w64devkit/' not in HARDCODED_IGNORE, 'backup_engine ainda tem w64devkit'
assert 'w64devkit' not in SYSTEM_IGNORES, 'filesystem ainda tem w64devkit'
assert 'w64devkit' not in SKIP_DIRS, 'refactor_crlf ainda tem w64devkit'
print('✔ Todas as blacklists limpas')
"
```

**Critério de Sucesso**: "✔ Todas as blacklists limpas".

---

## 📝 Fase 5: Commit Final (10 minutos)

### Passo 5.1: Stage e Commit
**Ação**: Commitar todas as mudanças.
```bash
git status
git add -A
git status
git commit -m "refactor(toolchain): replace hardcoded gcc detection in builders and clean blacklists #w64devkit_graduation"
```

**Critério de Sucesso**: Commit criado com sucesso.

---

## ✅ Checklist Final do RIT

Após completar todas as fases, valide:

- [ ] **Fase 0**: Snapshot criado, detector central funcionando
- [ ] **Fase 1**: 5 builders auxiliares refatorados (build_logger, build_mercury_v2, build_mercury, build_decoder_simd, build_decoder)
- [ ] **Fase 2**: 6 builders principais refatorados (build_auto x2, compiler, metal_toolchain, vulcan_cmd_forge, diagnostic/__init__)
- [ ] **Fase 3**: 8 blacklists limpas (backup_engine, filesystem, refactor_crlf, probe_patterns, 3 templates Lua)
- [ ] **Fase 4**: Busca residual OK, todos os imports OK, detector funcional em todos os builders, blacklists limpas
- [ ] **Fase 5**: Commit criado com mensagem padronizada

---

## 🚨 Fallbacks Gerais

Se qualquer passo falhar:

1. **ImportError**: Verifique se `doxoade/tools/toolchain.py` existe e está no `sys.path`.
2. **AttributeError**: Verifique se a função/método foi substituído corretamente.
3. **Build falha**: Verifique se o GCC está no PATH ou defina `DOXOADE_TOOLCHAIN_PATH`.
4. **Blacklist ainda tem w64devkit**: Use `grep -r "w64devkit" doxoade/` para encontrar ocorrências residuais.
5. **Reverta se necessário**: `git reset --hard HEAD~1` para voltar ao estado anterior.

---

# CAPITULO 5 e 6
"""
Blitzplan — Capítulos 5 e 6: Apolo (UX/Docs) + Validação Final
Objetivo: Atualizar todas as mensagens visíveis, comentários e documentação para refletir a nova realidade multiplataforma, e validar que o sistema está coeso.
Status: Planejamento
Data: 2026-09-21
Prioridade: MÉDIA (consolida a refatoração)
Prazo estimado: 1 sessão de desenvolvimento (~1.5h)
Dependências: Capítulos 1-4 concluídos.
"""

## 0. Contexto e Justificativa
- **O que**: Atualizar ~15 arquivos com referências textuais a "w64devkit" (mensagens de erro, docstrings, comentários em C, documentação markdown), e executar validação final do sistema.
- **Por que**: Mesmo após a refatoração funcional (Caps. 1-4), o sistema ainda exibe mensagens como "Instale o w64devkit" ou "Toolchain: w64devkit", o que confunde usuários em Linux/macOS e cria inconsistência documental.
- **Consequências**: UX consistente multiplataforma, documentação alinhada com a realidade do código, e base sólida para releases futuros.

## 1. Brainstorming e Análise de Viabilidade

### 1.1 Brainstorming
- **Ideia central**: Substituir todas as menções textuais de "w64devkit" por termos genéricos como "GCC/MinGW/Clang" ou "Toolchain nativo".
- **Padrão de substituição**:
  - **Mensagens de erro**: "Instale o w64devkit" → "Instale o GCC/MinGW e adicione ao PATH"
  - **Docstrings**: "Integra com w64devkit (MinGW-w64)" → "Integra com GCC/MinGW/Clang via detector central"
  - **Comentários em C**: "Toolchain: w64devkit (MinGW-w64 GCC)" → "Toolchain: GCC/MinGW/Clang"
  - **Documentação**: "principal tridparty usado é o gcc/w64devkit" → "principal toolchain usado é GCC/MinGW/Clang"
- **Caso especial**: `pyproject.toml` e listas de ignorados — se ainda houver `"w64devkit/"` (verificar se foi removido no Cap. 4).
- **Caso especial**: Templates Lua do Lite XL — se o usuário já tem uma instalação, precisará rodar `doxoade deploy` novamente para atualizar.

### 1.2 Análise de Viabilidade
- **Viabilidade**: ALTA. Substituição textual mecânica, sem mudança de lógica.
- **Manutenção**: ALTA. Documentação alinhada com o código.
- **Escalabilidade**: ALTA. Novos desenvolvedores entenderão que o sistema é multiplataforma.
- **Risco**: BAIXO. Apenas mudanças textuais, sem impacto funcional.

## 2. Tasklist e Checklist

### Capítulo 5: Documentação e UX (Apolo)
- [ ] **5.1** Atualizar mensagem de erro em `doxoade/commands/run_systems/run_c_lang.py` (linha 37).
- [ ] **5.2** Atualizar mensagem de erro em `doxoade/tools/vulcan/diagnostic/soteria/python_diagnostics.py` (linha 59).
- [ ] **5.3** Atualizar comentário em `doxoade/tools/hermes_systems/native/hermes_decoder.c` (linha 5).
- [ ] **5.4** Atualizar comentário em `doxoade/tools/hermes_systems/native/hermes_decoder_simd.c` (linha 13).
- [ ] **5.5** Atualizar documentação em `doxoade/tools/hermes_systems/native/SIMD_DECODER.md` (linha 98).
- [ ] **5.6** Atualizar docstring em `doxoade/tools/hermes_systems/native/__init__.py` (linha 5).
- [ ] **5.7** Atualizar docstrings e mensagens em `doxoade/tools/hermes_systems/native/build_auto.py` (linhas 5, 17, 167, 177, 180).
- [ ] **5.8** Atualizar docstrings e comentários em `doxoade/tools/hermes_systems/native/build_decoder.py` (linhas 6, 30).
- [ ] **5.9** Atualizar comentário em `doxoade/tools/hermes_systems/native/build_decoder_simd.py` (linha 23).
- [ ] **5.10** Atualizar docstring em `doxoade/tools/hermes_systems/native/build_logger.py` (linha 15).
- [ ] **5.11** Atualizar docstrings e mensagens em `doxoade/tools/vulcan/native/build_auto.py` (linhas 5, 19, 101, 105, 112, 115).
- [ ] **5.12** Atualizar docstrings e comentários em `doxoade/tools/vulcan/native/build_mercury_v2.py` (linhas 10, 22).
- [ ] **5.13** Atualizar comentário em `doxoade/tools/vulcan/simd_detector.py` (linha 311).
- [ ] **5.14** Atualizar documentação em `doxoade/docs/Protocols/ProDeNov.md` (linha 77, seção NEOVULCAN).
- [ ] **5.15** Verificar e remover `"w64devkit/"` de `pyproject.toml` (linha 74) se ainda existir.
- [ ] **5.16** Verificar e remover `"w64devkit/"` de `doxoade/commands/init.py` (linha 762) se ainda existir.
- [ ] **5.17** Verificar e remover `'w64devkit'` de `doxoade/commands/refactor_systems/refactor_crlf.py` (linha 14, SKIP_DIRS) se ainda existir.
- [ ] **5.18** Verificar e remover `"w64devkit"` de `tests/probe_patterns.py` (linha 32, IGNORE_DIRS) se ainda existir.
- [ ] **5.19** Verificar e remover `"w64devkit/"` de `doxoade/commands/lite_xl_systems/template/02_blacklist.lua` (linha 19) se ainda existir.
- [ ] **5.20** Verificar e remover `["^w64devkit$"]` de `doxoade/commands/lite_xl_systems/template/06_tree_manager.lua` (linha 88) se ainda existir.
- [ ] **5.21** Verificar e remover `["^w64devkit$"]` de `doxoade/commands/lite_xl_systems/template/07_keymaps_and_help.lua` (linhas 425 e 658) se ainda existir.
- [ ] **5.22** Revisão de regressão: executar `doxoade search "w64devkit" -c` e validar que restaram apenas referências inofensivas (README do thirdparty, histórico).

### Capítulo 6: Validação e Teste de Fogo
- [ ] **6.1** Executar `doxoade search "w64devkit" -c` e validar que restaram apenas referências inofensivas.
- [ ] **6.2** Executar `doxoade metal setup-tools` em ambiente **sem GCC** — deve exibir instruções de instalação claras.
- [ ] **6.3** Executar `doxoade metal setup-tools` em ambiente **com GCC** — deve detectar e exibir caminho do compilador.
- [ ] **6.4** Executar build de teste do decoder Hermes: `python doxoade/tools/hermes_systems/native/build_auto.py` — deve compilar com sucesso.
- [ ] **6.5** Executar build de teste do decoder SIMD: `python doxoade/tools/hermes_systems/native/build_decoder_simd.py` — deve compilar com sucesso (se CPU suportar SSE 4.2).
- [ ] **6.6** Executar build de teste do Mercury: `python doxoade/tools/vulcan/native/build_mercury.py` — deve compilar com sucesso.
- [ ] **6.7** Executar `doxoade backup create` — deve funcionar sem ignorar `w64devkit/` (se existir).
- [ ] **6.8** Executar `doxoade check` — deve passar sem erros relacionados a toolchain.
- [ ] **6.9** Validar que nenhum arquivo existente quebrou (importar todos os módulos refatorados).
- [ ] **6.10** Commit final com mensagem: `refactor(toolchain): complete graduation from w64devkit to universal GCC/Clang detection #w64devkit_graduation`.

## 3. Planos de Contingência (Segurança)

### Plano A (Principal)
- Substituição textual completa de todas as menções a "w64devkit" por termos genéricos.
- Validação funcional via builds de teste e comandos CLI.
- **Critério de sucesso**: `doxoade search "w64devkit" -c` retorna apenas referências inofensivas (README, histórico).

### Plano B (Fallback de Segurança)
- Se alguma mensagem de erro ainda mencionar "w64devkit" após a substituição, criar um script de busca automatizado (`grep -r "w64devkit" doxoade/`) para identificar ocorrências residuais.
- Se algum build falhar, reverter o commit anterior e investigar o erro específico (provavelmente relacionado a caminhos de biblioteca LZMA ou Python.h).
- **Implementação**: Criar script `tools/search_residual_w64devkit.py` para busca automatizada.

### Plano C (Preservação)
- Antes de deletar a pasta `thirdparty/w64devkit/` (se existir), criar um backup em `thirdparty/_legacy_w64devkit/` para referência histórica.
- **Implementação**: `mv thirdparty/w64devkit thirdparty/_legacy_w64devkit` (após validação completa).

## 4. Placeholders (Esboço de Código)

### 4.1 Padrão de Substituição Textual (aplicar em todos os arquivos)
```python
# ANTES (exemplo de run_c_lang.py):
raise click.ClickException(f"Compilador '{compiler_name}' não encontrado no PATH. Instale o w64devkit ou ajuste o PATH.")

# DEPOIS:
raise click.ClickException(f"Compilador '{compiler_name}' não encontrado. Instale o GCC/MinGW e adicione ao PATH.")
```

### 4.2 `doxoade/tools/hermes_systems/native/hermes_decoder.c` (linha 5)
```c
// ANTES:
 * Toolchain: w64devkit (MinGW-w64 GCC)

// DEPOIS:
 * Toolchain: GCC/MinGW/Clang (detector central)
```

### 4.3 `doxoade/tools/hermes_systems/native/__init__.py` (linha 5)
```python
# ANTES:
Integra com w64devkit (MinGW-w64) via NexusToolchain.

# DEPOIS:
Integra com GCC/MinGW/Clang via detector central (toolchain.py).
```

### 4.4 `doxoade/tools/hermes_systems/native/build_auto.py` (linhas 5, 17, 167, 177, 180)
```python
# ANTES (linha 5):
Integra com w64devkit (MinGW-w64) via NexusToolchain.

# DEPOIS:
Integra com GCC/MinGW/Clang via detector central (toolchain.py).

# ANTES (linha 17):
"""Builder automático do decoder C nativo via w64devkit."""

# DEPOIS:
"""Builder automático do decoder C nativo via GCC/Clang."""

# ANTES (linha 167):
"""Build principal via GCC direto (w64devkit)."""

# DEPOIS:
"""Build principal via GCC/Clang direto."""

# ANTES (linha 177):
print(f"  ✘ GCC não encontrado. Instale w64devkit.")

# DEPOIS:
from doxoade.tools.toolchain import get_toolchain_install_instructions
print(f"  ✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")

# ANTES (linha 180):
print(f"  🔨 [Native] Compilando via w64devkit (N2808 baseline)...")

# DEPOIS:
print(f"  🔨 [Native] Compilando via GCC/Clang (N2808 baseline)...")
```

### 4.5 `doxoade/docs/Protocols/ProDeNov.md` (linha 77)
```markdown
# ANTES:
 * *Build*: Sistema de build C multi-sistema, faz orquestração para build em diferentes sistema. o principal é 64-86x. principal tridparty usado é o gcc/w64devkit para windows 10 e 11. RISC é usado o clang

# DEPOIS:
 * *Build*: Sistema de build C multi-sistema, faz orquestração para build em diferentes sistemas. O principal é x86-64. Principal toolchain usado é GCC/MinGW para Windows 10/11, Clang para RISC/ARM. Detecção automática via detector central (toolchain.py).
```

### 4.6 Script de Busca Residual (Plano B)
```python
# tools/search_residual_w64devkit.py
"""
Script de busca automatizada para identificar ocorrências residuais de 'w64devkit'.
Usado no Plano B de contingência do Capítulo 5.
"""
import os
import re
from pathlib import Path

def search_residual(project_root: str):
    """Busca ocorrências de 'w64devkit' em arquivos Python, C e Markdown."""
    root = Path(project_root).resolve()
    extensions = {'.py', '.c', '.cpp', '.h', '.hpp', '.md', '.toml', '.lua'}
    ignore_dirs = {'venv', '.git', '__pycache__', 'thirdparty', '_legacy'}
    
    results = []
    for file_path in root.rglob('*'):
        if file_path.suffix not in extensions:
            continue
        if any(part in ignore_dirs for part in file_path.parts):
            continue
        
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            for i, line in enumerate(content.splitlines(), 1):
                if re.search(r'w64devkit', line, re.IGNORECASE):
                    results.append({
                        'file': str(file_path.relative_to(root)),
                        'line': i,
                        'text': line.strip()
                    })
        except Exception:
            pass
    
    return results

if __name__ == '__main__':
    project_root = Path(__file__).resolve().parents[2]
    results = search_residual(str(project_root))
    
    if results:
        print(f"⚠️  Encontradas {len(results)} ocorrências residuais de 'w64devkit':")
        for r in results:
            print(f"  {r['file']}:{r['line']}: {r['text']}")
    else:
        print("✔ Nenhuma ocorrência residual de 'w64devkit' encontrada.")
```

### 4.7 Validação de Build (Capítulo 6)
```bash
# Script de validação automatizada (executar manualmente)
echo "🔍 Validando refatoração do toolchain..."

echo "1. Buscando ocorrências residuais..."
doxoade search "w64devkit" -c

echo "2. Testando setup-tools sem GCC..."
# (Simular ambiente sem GCC removendo gcc do PATH temporariamente)

echo "3. Testando setup-tools com GCC..."
doxoade metal setup-tools

echo "4. Testando build do decoder Hermes..."
python doxoade/tools/hermes_systems/native/build_auto.py

echo "5. Testando build do decoder SIMD..."
python doxoade/tools/hermes_systems/native/build_decoder_simd.py

echo "6. Testando build do Mercury..."
python doxoade/tools/vulcan/native/build_mercury.py

echo "7. Testando backup..."
doxoade backup create

echo "8. Testando check..."
doxoade check

echo "✔ Validação concluída!"
```

## 5. Roteiro de Implementação e Testagem (RIT)

### Fase 1: Substituição Textual (Cap. 5)
1. **Ordem de execução** (do mais crítico ao menos):
   - Mensagens de erro visíveis ao usuário: `run_c_lang.py`, `python_diagnostics.py`, `build_auto.py` (hermes e vulcan), `build_decoder.py`, `build_decoder_simd.py`, `build_logger.py`, `build_mercury_v2.py`.
   - Docstrings: `__init__.py`, `build_auto.py`, `build_decoder.py`, `build_logger.py`, `build_mercury_v2.py`.
   - Comentários em C: `hermes_decoder.c`, `hermes_decoder_simd.c`, `simd_detector.py`.
   - Documentação: `SIMD_DECODER.md`, `ProDeNov.md`.
   - Listas de ignorados (verificação): `pyproject.toml`, `init.py`, `refactor_crlf.py`, `probe_patterns.py`, templates Lua.

2. **Para cada arquivo**:
   - Localizar a string "w64devkit" (case-insensitive).
   - Substituir por termo genérico apropriado (GCC/MinGW/Clang, Toolchain, detector central).
   - Validar sintaxe (Python: `python -m py_compile`; C: compilar com gcc; Lua: `luac -p`).

3. **Teste incremental**: Após cada grupo de arquivos, executar `doxoade search "w64devkit" -c` para validar que as ocorrências caíram.

### Fase 2: Validação Final (Cap. 6)
1. **Executar script de busca residual** (Plano B): `python tools/search_residual_w64devkit.py`.
2. **Executar validação de build** (script bash acima).
3. **Validar comandos CLI**:
   - `doxoade metal setup-tools` (com e sem GCC).
   - `doxoade backup create`.
   - `doxoade check`.
4. **Validar imports**: `python -c "from doxoade.tools.hermes_systems.native import build_auto; from doxoade.tools.vulcan.native import build_mercury"`.
5. **Commit final**: `refactor(toolchain): complete graduation from w64devkit to universal GCC/Clang detection #w64devkit_graduation`.

### Fase 3: Limpeza Final (Opcional)
1. **Backup da pasta thirdparty/w64devkit/**: `mv thirdparty/w64devkit thirdparty/_legacy_w64devkit`.
2. **Deletar README residual**: `rm thirdparty/w64devkit/README.md` (se existir).
3. **Executar `doxoade search "w64devkit" -c`** — deve retornar zero ocorrências (ou apenas histórico).

## 6. Checklist de Segurança e Regressão
- [ ] **Dry-Run**: Nenhuma mudança funcional, apenas textual. Builds devem continuar funcionando.
- [ ] **Portabilidade**: As mensagens de erro agora são genéricas e funcionam em Windows, Linux e macOS.
- [ ] **Rastreabilidade**: Cada commit seguirá o padrão: `refactor(toolchain): [descrição curta] #w64devkit_graduation`.
- [ ] **Diagnóstico**: Se algum build falhar, o sistema exibe instruções claras (via `get_toolchain_install_instructions()`).
- [ ] **Fallback**: A variável de ambiente `DOXOADE_TOOLCHAIN_PATH` permite override manual se necessário.
- [ ] **Preservação**: A pasta `thirdparty/w64devkit/` será movida para `_legacy_w64devkit/` antes de qualquer deleção.

## 7. Notas Técnicas
- **Templates Lua**: Se o usuário já tem uma instalação do Lite XL com Doxoade, precisará rodar `doxoade deploy` novamente para atualizar as blacklists.
- **pyproject.toml**: A lista de ignorados em `[tool.doxoade].ignore` pode ser gerenciada pelo usuário — não forçamos a remoção de `w64devkit/` se o usuário quiser mantê-la.
- **README residual**: O arquivo `thirdparty/w64devkit/README.md` é inofensivo, mas pode ser deletado manualmente se o usuário quiser limpar o diretório.
- **Script de busca residual**: O script `tools/search_residual_w64devkit.py` é uma ferramenta de diagnóstico útil para futuras refatorações similares.

## 8. Métricas de Sucesso
- **Arquivos atualizados**: ~15 arquivos com substituições textuais.
- **Ocorrências residuais**: 0 (após validação final).
- **Builds validados**: 3 (decoder base, decoder SIMD, Mercury).
- **Comandos CLI validados**: 3 (setup-tools, backup, check).
- **Tempo estimado**: 1.5 horas (1 sessão).
- **Risco de regressão**: BAIXO (apenas mudanças textuais).

## 9. Critérios de Aceitação
- [ ] `doxoade search "w64devkit" -c` retorna apenas referências inofensivas (README, histórico).
- [ ] `doxoade metal setup-tools` funciona com e sem GCC no PATH.
- [ ] Todos os builds de teste compilam com sucesso.
- [ ] Nenhum arquivo existente quebrou (imports funcionam).
- [ ] Documentação alinhada com a realidade do código.

---

# RIT cap 5 e 6
"""
RIT — Roteiro de Implementação e Testagem
Capítulos 5 e 6: Apolo (UX/Docs) + Validação Final
Status: Pronto para Execução
Data: 2026-09-21
Tempo estimado: 1.5 horas
Dependências: RIT Cap 3-4 concluído e commitado.
"""

## 🎯 Objetivo do RIT
Este roteiro guia a implementação dos Capítulos 5 e 6 do blitzplan `w64devkit_graduation.md`.
- **Cap 5 (Apolo)**: Atualizar ~15 arquivos com referências textuais a "w64devkit".
- **Cap 6 (Validação)**: Executar validação final do sistema com builds de teste.

Cada passo tem:
- **Ação**: O que fazer (código exato)
- **Arquivo**: Onde aplicar
- **Teste**: Como validar
- **Critério**: O que é sucesso
- **Fallback**: O que fazer se falhar

---

## 📋 Fase 0: Preparação (5 minutos)

### Passo 0.1: Snapshot do Estado Atual
**Ação**: Garantir que os Caps 3-4 estão commitados.
```bash
git status
git log --oneline -3
```

**Critério de Sucesso**: Último commit é `refactor(toolchain): replace hardcoded gcc detection in builders and clean blacklists #w64devkit_graduation`.

**Fallback**: Se houver mudanças não commitadas, commit ou stash antes de continuar.

---

### Passo 0.2: Busca Inicial de w64devkit
**Ação**: Verificar quantas ocorrências restam antes de começar.
```bash
doxoade search "w64devkit" -c
```

**Critério de Sucesso**: Mostra múltiplas ocorrências (esperado, pois ainda não refatoramos textos/docs).

**Fallback**: Se não mostrar nada, verifique se o comando `search` está funcionando.

---

## 🔨 Fase 1: Atualização de Mensagens de Erro e Docstrings (30 minutos)
*Ordem: do mais visível ao menos (mensagens de erro → docstrings → comentários).*

### Passo 1.1: Atualizar `run_c_lang.py` (mensagem de erro visível)
**Arquivo**: `doxoade/commands/run_systems/run_c_lang.py`

**Ação**: Substituir mensagem de erro (linha ~37).
```python
# ANTES:
raise click.ClickException(f"Compilador '{compiler_name}' não encontrado no PATH. Instale o w64devkit ou ajuste o PATH.")

# DEPOIS:
raise click.ClickException(f"Compilador '{compiler_name}' não encontrado. Instale o GCC/MinGW e adicione ao PATH.")
```

**Teste**:
```bash
python -c "from doxoade.commands.run_systems.run_c_lang import _resolve_toolchain; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona sem erro.

---

### Passo 1.2: Atualizar `python_diagnostics.py` (mensagem de erro)
**Arquivo**: `doxoade/tools/vulcan/diagnostic/soteria/python_diagnostics.py`

**Ação**: Substituir mensagem de recomendação (linha ~59).
```python
# ANTES:
return "RECOMENDAÇÃO: O binário nativo exige o Runtime do Visual C++ ou MinGW. Verifique se o w64devkit está no PATH."

# DEPOIS:
return "RECOMENDAÇÃO: O binário nativo exige o Runtime do Visual C++ ou MinGW. Verifique se o GCC/MinGW está instalado e no PATH."
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.diagnostic.soteria.python_diagnostics import get_tactical_advice; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.3: Atualizar `hermes_systems/native/__init__.py` (docstring)
**Arquivo**: `doxoade/tools/hermes_systems/native/__init__.py`

**Ação**: Substituir docstring do módulo (linha ~5).
```python
# ANTES:
"""
Hermes Native Decoder — Auto-Build System com SIMD
Integra com w64devkit (MinGW-w64) via NexusToolchain.
Suporta múltiplos decoders:
- hermes_decoder.pyd: Decoder base (sem SIMD)
- hermes_decoder_simd.pyd: Decoder SIMD (SSE 4.2)
"""

# DEPOIS:
"""
Hermes Native Decoder — Auto-Build System com SIMD
Integra com GCC/MinGW/Clang via detector central (toolchain.py).
Suporta múltiplos decoders:
- hermes_decoder.pyd: Decoder base (sem SIMD)
- hermes_decoder_simd.pyd: Decoder SIMD (SSE 4.2)
"""
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native import decode; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.4: Atualizar `build_auto.py` (hermes_systems) — múltiplas linhas
**Arquivo**: `doxoade/tools/hermes_systems/native/build_auto.py`

**Ação**: Substituir 5 ocorrências (linhas 5, 17, 167, 177, 180).
```python
# ANTES (linha 5):
Integra com w64devkit (MinGW-w64) via NexusToolchain.

# DEPOIS:
Integra com GCC/MinGW/Clang via detector central (toolchain.py).

# ANTES (linha 17):
"""Builder automático do decoder C nativo via w64devkit."""

# DEPOIS:
"""Builder automático do decoder C nativo via GCC/Clang."""

# ANTES (linha 167):
"""Build principal via GCC direto (w64devkit)."""

# DEPOIS:
"""Build principal via GCC/Clang direto."""

# ANTES (linha 177):
print(f"  ✘ GCC não encontrado. Instale w64devkit.")

# DEPOIS:
from doxoade.tools.toolchain import get_toolchain_install_instructions
print(f"  ✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")

# ANTES (linha 180):
print(f"  🔨 [Native] Compilando via w64devkit (N2808 baseline)...")

# DEPOIS:
print(f"  🔨 [Native] Compilando via GCC/Clang (N2808 baseline)...")
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_auto import HermesNativeBuilder; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.5: Atualizar `build_decoder.py` (docstring e comentário)
**Arquivo**: `doxoade/tools/hermes_systems/native/build_decoder.py`

**Ação**: Substituir 2 ocorrências (linhas 6, 30).
```python
# ANTES (linha 6):
Usa o Metalcraft (w64devkit/GCC) para compilar o decoder C

# DEPOIS:
Usa GCC/MinGW/Clang via detector central para compilar o decoder C

# ANTES (linha 30):
# No Windows com w64devkit, geralmente está em /lib ou /usr/lib

# DEPOIS:
# No Windows com MSYS2/MinGW, geralmente está em /lib ou /usr/lib
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_decoder import build_decoder; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.6: Atualizar `build_decoder_simd.py` (comentário)
**Arquivo**: `doxoade/tools/hermes_systems/native/build_decoder_simd.py`

**Ação**: Substituir comentário (linha ~23).
```python
# ANTES:
# Caça o w64devkit no PATH ou thirdparty

# DEPOIS:
# Detecta GCC via detector central
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_decoder_simd import build_decoder_simd; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.7: Atualizar `build_logger.py` (docstring)
**Arquivo**: `doxoade/tools/hermes_systems/native/build_logger.py`

**Ação**: Substituir docstring (linha ~15).
```python
# ANTES:
"""Detecta GCC via w64devkit no PATH ou thirdparty."""

# DEPOIS:
"""Detecta GCC via detector central (toolchain.py)."""
```

**Teste**:
```bash
python -c "from doxoade.tools.hermes_systems.native.build_logger import build_logger; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.8: Atualizar `build_auto.py` (vulcan/native) — múltiplas linhas
**Arquivo**: `doxoade/tools/vulcan/native/build_auto.py`

**Ação**: Substituir 6 ocorrências (linhas 5, 19, 101, 105, 112, 115).
```python
# ANTES (linha 5):
Integra com w64devkit (MinGW-w64) via NexusToolchain.

# DEPOIS:
Integra com GCC/MinGW/Clang via detector central (toolchain.py).

# ANTES (linha 19):
"""Builder automático do decoder C nativo via w64devkit."""

# DEPOIS:
"""Builder automático do decoder C nativo via GCC/Clang."""

# ANTES (linha 101):
"""Build principal via GCC direto (w64devkit)."""

# DEPOIS:
"""Build principal via GCC/Clang direto."""

# ANTES (linha 105):
"""Compila diretamente com GCC do w64devkit."""

# DEPOIS:
"""Compila diretamente com GCC/Clang."""

# ANTES (linha 112):
print(f"  ✘ GCC não encontrado. Instale w64devkit.")

# DEPOIS:
from doxoade.tools.toolchain import get_toolchain_install_instructions
print(f"  ✘ GCC não encontrado.\n{get_toolchain_install_instructions()}")

# ANTES (linha 115):
print(f"  🔨 [Native] Compilando via w64devkit (N2808 baseline)...")

# DEPOIS:
print(f"  🔨 [Native] Compilando via GCC/Clang (N2808 baseline)...")
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.native.build_auto import HermesNativeBuilder; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.9: Atualizar `build_mercury_v2.py` (docstrings)
**Arquivo**: `doxoade/tools/vulcan/native/build_mercury_v2.py`

**Ação**: Substituir 2 ocorrências (linhas 10, 22).
```python
# ANTES (linha 10):
  - Funciona com w64devkit (MinGW) sem precisar do python312.lib

# DEPOIS:
  - Funciona com GCC/MinGW/Clang sem precisar do python312.lib

# ANTES (linha 22):
"""Detecta GCC via w64devkit no PATH ou thirdparty."""

# DEPOIS:
"""Detecta GCC via detector central (toolchain.py)."""
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.native.build_mercury_v2 import build_mercury; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

### Passo 1.10: Atualizar `simd_detector.py` (comentário)
**Arquivo**: `doxoade/tools/vulcan/simd_detector.py`

**Ação**: Substituir comentário (linha ~311).
```python
# ANTES:
    Usa inline assembly GCC (funciona com w64devkit/MinGW sem cpuid.h)

# DEPOIS:
    Usa inline assembly GCC (funciona com MinGW/MSYS2 sem cpuid.h)
```

**Teste**:
```bash
python -c "from doxoade.tools.vulcan.simd_detector import detect; print('✔ Import OK')"
```

**Critério de Sucesso**: Import funciona.

---

## 🔨 Fase 2: Atualização de Comentários em C (15 minutos)

### Passo 2.1: Atualizar `hermes_decoder.c` (comentário)
**Arquivo**: `doxoade/tools/hermes_systems/native/hermes_decoder.c`

**Ação**: Substituir comentário (linha ~5).
```c
// ANTES:
 * Toolchain: w64devkit (MinGW-w64 GCC)

// DEPOIS:
 * Toolchain: GCC/MinGW/Clang (detector central)
```

**Teste**:
```bash
python -c "print('✔ Arquivo C atualizado (validação manual necessária)')"
```

**Critério de Sucesso**: Arquivo salvo com sucesso.

---

### Passo 2.2: Atualizar `hermes_decoder_simd.c` (comentário)
**Arquivo**: `doxoade/tools/hermes_systems/native/hermes_decoder_simd.c`

**Ação**: Substituir comentário (linha ~13).
```c
// ANTES:
 * Toolchain: w64devkit (MinGW-w64 GCC)

// DEPOIS:
 * Toolchain: GCC/MinGW/Clang (detector central)
```

**Teste**:
```bash
python -c "print('✔ Arquivo C atualizado (validação manual necessária)')"
```

**Critério de Sucesso**: Arquivo salvo com sucesso.

---

## 🔨 Fase 3: Atualização de Documentação (15 minutos)

### Passo 3.1: Atualizar `SIMD_DECODER.md` (documentação)
**Arquivo**: `doxoade/tools/hermes_systems/native/SIMD_DECODER.md`

**Ação**: Substituir referência (linha ~98).
```markdown
# ANTES:
- **Toolchain:** w64devkit (MinGW-w64 GCC)

# DEPOIS:
- **Toolchain:** GCC/MinGW/Clang (detector central)
```

**Teste**:
```bash
python -c "print('✔ Documentação atualizada')"
```

**Critério de Sucesso**: Arquivo salvo com sucesso.

---

### Passo 3.2: Atualizar `ProDeNov.md` (documentação)
**Arquivo**: `doxoade/docs/Protocols/ProDeNov.md`

**Ação**: Substituir seção NEOVULCAN (linha ~77).
```markdown
# ANTES:
 * *Build*: Sistema de build C multi-sistema, faz orquestração para build em diferentes sistema. o principal é 64-86x. principal tridparty usado é o gcc/w64devkit para windows 10 e 11. RISC é usado o clang

# DEPOIS:
 * *Build*: Sistema de build C multi-sistema, faz orquestração para build em diferentes sistemas. O principal é x86-64. Principal toolchain usado é GCC/MinGW para Windows 10/11, Clang para RISC/ARM. Detecção automática via detector central (toolchain.py).
```

**Teste**:
```bash
python -c "print('✔ Documentação atualizada')"
```

**Critério de Sucesso**: Arquivo salvo com sucesso.

---

## 🔨 Fase 4: Verificação de Blacklists Residuais (10 minutos)

### Passo 4.1: Verificar `pyproject.toml`
**Arquivo**: `pyproject.toml`

**Ação**: Verificar se `"w64devkit/"` ainda existe na lista de ignorados (linha ~74).
```bash
python -c "
import tomllib
with open('pyproject.toml', 'rb') as f:
    data = tomllib.load(f)
ignore = data.get('tool', {}).get('doxoade', {}).get('ignore', [])
if 'w64devkit/' in ignore:
    print('✘ w64devkit/ ainda está em pyproject.toml')
else:
    print('✔ w64devkit/ não está em pyproject.toml')
"
```

**Critério de Sucesso**: "✔ w64devkit/ não está em pyproject.toml".

**Fallback**: Se ainda estiver, remova manualmente da lista `[tool.doxoade].ignore`.

---

### Passo 4.2: Verificar `init.py`
**Arquivo**: `doxoade/commands/init.py`

**Ação**: Verificar se `"w64devkit/"` ainda existe (linha ~762).
```bash
python -c "
content = open('doxoade/commands/init.py', encoding='utf-8').read()
if 'w64devkit' in content:
    print('✘ w64devkit ainda está em init.py')
else:
    print('✔ w64devkit não está em init.py')
"
```

**Critério de Sucesso**: "✔ w64devkit não está em init.py".

**Fallback**: Se ainda estiver, remova manualmente da lista de ignorados.

---

### Passo 4.3: Verificar `refactor_crlf.py`
**Arquivo**: `doxoade/commands/refactor_systems/refactor_crlf.py`

**Ação**: Verificar se `'w64devkit'` ainda está em `SKIP_DIRS` (linha ~14).
```bash
python -c "
from doxoade.commands.refactor_systems.refactor_crlf import SKIP_DIRS
if 'w64devkit' in SKIP_DIRS:
    print('✘ w64devkit ainda está em refactor_crlf.py')
else:
    print('✔ w64devkit não está em refactor_crlf.py')
"
```

**Critério de Sucesso**: "✔ w64devkit não está em refactor_crlf.py".

**Fallback**: Se ainda estiver, remova do set `SKIP_DIRS`.

---

### Passo 4.4: Verificar `probe_patterns.py`
**Arquivo**: `tests/probe_patterns.py`

**Ação**: Verificar se `"w64devkit"` ainda está em `IGNORE_DIRS` (linha ~32).
```bash
python -c "
import sys
sys.path.insert(0, 'tests')
from probe_patterns import IGNORE_DIRS
if 'w64devkit' in IGNORE_DIRS:
    print('✘ w64devkit ainda está em probe_patterns.py')
else:
    print('✔ w64devkit não está em probe_patterns.py')
"
```

**Critério de Sucesso**: "✔ w64devkit não está em probe_patterns.py".

**Fallback**: Se ainda estiver, remova do set `IGNORE_DIRS`.

---

### Passo 4.5: Verificar Templates Lua (3 arquivos)
**Arquivos**:
- `doxoade/commands/lite_xl_systems/template/02_blacklist.lua`
- `doxoade/commands/lite_xl_systems/template/06_tree_manager.lua`
- `doxoade/commands/lite_xl_systems/template/07_keymaps_and_help.lua`

**Ação**: Verificar se `"w64devkit"` ainda existe.
```bash
python -c "
files = [
    'doxoade/commands/lite_xl_systems/template/02_blacklist.lua',
    'doxoade/commands/lite_xl_systems/template/06_tree_manager.lua',
    'doxoade/commands/lite_xl_systems/template/07_keymaps_and_help.lua',
]
for f in files:
    content = open(f, encoding='utf-8').read()
    if 'w64devkit' in content:
        print(f'✘ w64devkit ainda está em {f}')
    else:
        print(f'✔ w64devkit não está em {f}')
"
```

**Critério de Sucesso**: Todos os 3 arquivos mostram "✔ w64devkit não está".

**Fallback**: Se algum ainda tiver, remova manualmente as linhas com `"w64devkit/"` ou `["^w64devkit$"]`.

---

## 🔥 Fase 5: Validação Final (30 minutos)

### Passo 5.1: Busca Residual de w64devkit
**Ação**: Executar busca final para ver o que restou.
```bash
doxoade search "w64devkit" -c
```

**Critério de Sucesso**: Restaram apenas:
- `_legacy_provisioner.py` (arquivado intencionalmente)
- `thirdparty/w64devkit/README.md` (inofensivo, pode ser deletado manualmente)
- `.github/workflows/build.yml` (do w64devkit, inofensivo)

**Fallback**: Se houver referências em builders, blacklists ou mensagens, volte e corrija.

---

### Passo 5.2: Teste de Import de Todos os Módulos
**Ação**: Validar que nenhum módulo quebrou.
```bash
python -c "
from doxoade.tools.toolchain import detect_gcc, get_toolchain_install_instructions
from doxoade.tools.metalcraft.provisioner import setup_system_toolchain
from doxoade.tools.metalcraft._legacy_provisioner import download_w64devkit
from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain
from doxoade.tools.hermes_systems.native import decode
from doxoade.tools.hermes_systems.native.build_auto import HermesNativeBuilder
from doxoade.tools.hermes_systems.native.build_decoder import build_decoder
from doxoade.tools.hermes_systems.native.build_decoder_simd import build_decoder_simd
from doxoade.tools.hermes_systems.native.build_logger import build_logger
from doxoade.tools.vulcan.native.build_auto import HermesNativeBuilder as VHB
from doxoade.tools.vulcan.native.build_mercury import build_mercury
from doxoade.tools.vulcan.native.build_mercury_v2 import build_mercury as build_mercury_v2
from doxoade.tools.vulcan.compiler import VulcanCompiler
from doxoade.tools.vulcan.diagnostic import VulcanDiagnostic
from doxoade.tools.vulcan.simd_detector import detect
from doxoade.commands.metalcraft import metal_setup_tools
from doxoade.commands.vulcan_cmd_forge import _ensure_gcc_in_path
from doxoade.commands.run_systems.run_c_lang import _resolve_toolchain
from doxoade.commands.backup_systems.backup_engine import HARDCODED_IGNORE
from doxoade.tools.filesystem import SYSTEM_IGNORES
print('✔ Todos os imports OK')
"
```

**Critério de Sucesso**: "✔ Todos os imports OK" sem erros.

**Fallback**: Identifique qual import falhou e corrija.

---

### Passo 5.3: Teste do Comando `metal setup-tools`
**Ação**: Testar o comando em ambos os modos.

**Teste 1** (modo novo):
```bash
doxoade metal setup-tools
```

**Critério de Sucesso**:
- Se GCC está instalado: mostra "✅ Toolchain encontrado e pronto para uso!"
- Se GCC não está instalado: mostra "⚠️  Compilador (GCC/Clang) não detectado" + instruções

**Fallback**: Se o comando falhar, verifique se o CLI do doxoade está instalado corretamente.

**Teste 2** (modo legado):
```bash
doxoade metal setup-tools --legacy
```

**Critério de Sucesso**: Mostra "⚒️  Doxoade Metalcraft: Modo Legado (w64devkit)" e inicia download (se confirmado).

**Fallback**: Se falhar, verifique se o arquivo `_legacy_provisioner.py` está no caminho correto.

---

### Passo 5.4: Teste de Build do Decoder Hermes
**Ação**: Executar build de teste.
```bash
python doxoade/tools/hermes_systems/native/build_auto.py
```

**Critério de Sucesso**:
- Se GCC está instalado: "✔ Decoder C compilado com sucesso"
- Se GCC não está instalado: "✘ GCC não encontrado" + instruções de instalação

**Fallback**: Se falhar com erro de compilação, verifique se o GCC está no PATH ou defina `DOXOADE_TOOLCHAIN_PATH`.

---

### Passo 5.5: Teste de Build do Decoder SIMD
**Ação**: Executar build de teste (se CPU suportar SSE 4.2).
```bash
python doxoade/tools/hermes_systems/native/build_decoder_simd.py
```

**Critério de Sucesso**:
- Se CPU suporta SSE 4.2: "✔ Sucesso! Decoder SIMD gerado"
- Se CPU não suporta: falha esperada (não é regressão)

**Fallback**: Se falhar com erro de compilação, verifique se o GCC está no PATH.

---

### Passo 5.6: Teste de Build do Mercury
**Ação**: Executar build de teste.
```bash
python doxoade/tools/vulcan/native/build_mercury.py
```

**Critério de Sucesso**:
- Se GCC está instalado: "✔ Compilação bem-sucedida!"
- Se GCC não está instalado: "✘ GCC não encontrado" + instruções

**Fallback**: Se falhar com erro de compilação, verifique se o GCC está no PATH.

---

### Passo 5.7: Teste de Blacklists
**Ação**: Validar que `w64devkit` não está mais nas blacklists.
```bash
python -c "
from doxoade.commands.backup_systems.backup_engine import HARDCODED_IGNORE
from doxoade.tools.filesystem import SYSTEM_IGNORES
from doxoade.commands.refactor_systems.refactor_crlf import SKIP_DIRS

assert 'w64devkit/' not in HARDCODED_IGNORE, 'backup_engine ainda tem w64devkit'
assert 'w64devkit' not in SYSTEM_IGNORES, 'filesystem ainda tem w64devkit'
assert 'w64devkit' not in SKIP_DIRS, 'refactor_crlf ainda tem w64devkit'
print('✔ Todas as blacklists limpas')
"
```

**Critério de Sucesso**: "✔ Todas as blacklists limpas".

**Fallback**: Se alguma blacklist ainda tiver `w64devkit`, volte ao Cap 4 e corrija.

---

### Passo 5.8: Teste de Backup
**Ação**: Executar backup de teste.
```bash
doxoade backup create --dry-run
```

**Critério de Sucesso**: Backup funciona sem ignorar `w64devkit/` (se existir).

**Fallback**: Se falhar, verifique se o backup engine está funcionando.

---

### Passo 5.9: Teste de Check
**Ação**: Executar check de teste.
```bash
doxoade check --fast
```

**Critério de Sucesso**: Check passa sem erros relacionados a toolchain.

**Fallback**: Se falhar com erro de toolchain, verifique se o GCC está no PATH.

---

## 📝 Fase 6: Commit Final (5 minutos)

### Passo 6.1: Stage e Commit
**Ação**: Commitar todas as mudanças.
```bash
git status
git add -A
git status
git commit -m "refactor(toolchain): update docs, messages and comments to reflect universal GCC/Clang detection #w64devkit_graduation"
```

**Critério de Sucesso**: Commit criado com sucesso.

---

## ✅ Checklist Final do RIT

Após completar todas as fases, valide:

- [ ] **Fase 0**: Snapshot criado, busca inicial executada
- [ ] **Fase 1**: 10 arquivos de mensagens/docstrings atualizados (run_c_lang, python_diagnostics, __init__, build_auto x2, build_decoder, build_decoder_simd, build_logger, build_mercury_v2, simd_detector)
- [ ] **Fase 2**: 2 arquivos C atualizados (hermes_decoder.c, hermes_decoder_simd.c)
- [ ] **Fase 3**: 2 documentações atualizadas (SIMD_DECODER.md, ProDeNov.md)
- [ ] **Fase 4**: 8 blacklists verificadas (pyproject.toml, init.py, refactor_crlf.py, probe_patterns.py, 3 templates Lua)
- [ ] **Fase 5**: Busca residual OK, todos os imports OK, comandos CLI funcionam, builds de teste passam, blacklists limpas
- [ ] **Fase 6**: Commit criado com mensagem padronizada

---

## 🚨 Fallbacks Gerais

Se qualquer passo falhar:

1. **ImportError**: Verifique se o arquivo foi salvo corretamente e se a sintaxe está válida.
2. **Build falha**: Verifique se o GCC está no PATH ou defina `DOXOADE_TOOLCHAIN_PATH`.
3. **Blacklist ainda tem w64devkit**: Use `grep -r "w64devkit" doxoade/` para encontrar ocorrências residuais.
4. **Mensagem de erro ainda menciona w64devkit**: Use `grep -r "w64devkit" doxoade/` para encontrar ocorrências textuais.
5. **Reverta se necessário**: `git reset --hard HEAD~1` para voltar ao estado anterior.

---

## 📊 Métricas de Sucesso

- **Arquivos atualizados**: ~15 arquivos com substituições textuais
- **Ocorrências residuais**: 0 (após validação final, exceto legado)
- **Builds validados**: 3 (decoder base, decoder SIMD, Mercury)
- **Comandos CLI validados**: 3 (setup-tools, backup, check)
- **Tempo total**: 1.5 horas
- **Risco de regressão**: BAIXO (apenas mudanças textuais)

---

## 🎯 Critérios de Aceitação

- [ ] `doxoade search "w64devkit" -c` retorna apenas referências inofensivas (legado, README)
- [ ] `doxoade metal setup-tools` funciona com e sem GCC no PATH
- [ ] Todos os builds de teste compilam com sucesso (ou mostram instruções claras se GCC não instalado)
- [ ] Nenhum arquivo existente quebrou (todos os imports funcionam)
- [ ] Documentação alinhada com a realidade do código
- [ ] Mensagens de erro são genéricas e funcionam em Windows, Linux e macOS

---

# Avaliação
### 1. O ponto mais forte do plano

O problema real não é o tamanho do `w64devkit` isoladamente. É o fato de o Doxoade estar assumindo que existe uma distribuição específica de ferramentas.

Hoje você tem algo conceitualmente assim:

```text
Doxoade
   ↓
w64devkit
   ├── gcc
   ├── g++
   ├── as
   ├── ld
   ├── ar
   ├── objcopy
   ├── make
   └── outras coisas
```

O plano propõe:

```text
Doxoade
   ↓
Toolchain abstraction
   ├── GCC
   ├── Clang
   ├── assembler
   ├── linker
   ├── archiver
   └── ferramentas auxiliares
```

Isso é muito melhor.

O próprio documento já aponta que a abstração pode posteriormente suportar GCC, Clang, MSVC e outros compiladores. 

Eu só iria um passo além: **não faça `detect_gcc()` ser a API principal.**

Faça algo como:

```python
detect_toolchain()
detect_compiler()
detect_assembler()
detect_linker()
detect_archiver()
```

ou, melhor ainda, uma estrutura:

```python
Toolchain(
    compiler=...,
    cxx_compiler=...,
    assembler=...,
    linker=...,
    archiver=...,
    objcopy=...,
    ranlib=...
)
```

Assim você não terá que refatorar novamente quando começar a trabalhar seriamente com Assembly.

### 2. Há uma questão importante no seu plano atual

O documento diz:

> `detect_gcc()` → GCC → fallback para Clang.

Isso é perigoso conceitualmente.

Clang não deveria ser tratado simplesmente como “GCC que apareceu quando o GCC não estava disponível”.

No Windows, por exemplo:

```text
gcc.exe
g++.exe
as.exe
ld.exe
```

e

```text
clang.exe
clang++.exe
clang-cl.exe
lld.exe
llvm-as.exe
```

formam ecossistemas diferentes.

Além disso, o MSYS2 atualmente mantém ambientes separados para GCC e LLVM/Clang; o ambiente UCRT64 usa GCC, enquanto CLANG64 usa LLVM/Clang e libc++. ([MSYS2][1])

Portanto, eu faria:

```text
detect_toolchain()

    ├── GCC/MinGW
    ├── LLVM/Clang
    ├── MSVC
    └── custom
```

e não:

```text
detect_gcc()
    └── se falhar → clang
```

Isso vai economizar uma segunda refatoração no futuro.

### 3. GCC/MinGW continua sendo uma escolha muito boa para o Windows

Para o seu caso específico, eu manteria **GCC + MinGW-w64/UCRT64 como primeira opção Windows**.

Há uma razão prática: ele cobre C e C++ e já vem acompanhado do ecossistema GNU necessário para gerar executáveis Windows.

O pacote atual do GCC UCRT64 do MSYS2 é o GCC 16.2.0 e inclui C/C++/OpenMP; o pacote sozinho tem cerca de 46 MB comprimido e 181 MB instalado, embora tenha várias dependências. ([MSYS2 Packages][2])

O grupo completo `mingw-w64-ucrt-x86_64-toolchain` atualmente reúne 15 pacotes, incluindo GCC, binutils, GDB, headers, CRT, Make etc. ([MSYS2 Packages][3])

Isso é importante para o seu projeto:

**não confundir “GCC” com “toolchain completa”.**

Você pode ter:

```text
gcc
g++
binutils
CRT
headers
libstdc++
make
gdb
...
```

mas o Doxoade provavelmente só precisa de uma fração disso.

Então há uma oportunidade interessante:

```text
Doxoade minimal toolchain requirements
```

em vez de instalar o pacote inteiro.

### 4. E aqui entra o seu problema de tamanho

O `w64devkit` foi interessante porque entregava tudo em um pacote portátil.

Mas isso também significa que o Doxoade acaba carregando uma infraestrutura que talvez não seja necessária para todos os usuários.

A arquitetura que eu usaria seria:

```text
Doxoade
│
├── Python
├── toolchain.py
│
├── C compiler
│   ├── gcc
│   └── clang
│
├── C++ compiler
│   ├── g++
│   └── clang++
│
├── assembler
│   ├── GNU as
│   ├── llvm-as
│   └── NASM
│
├── linker
│   ├── ld
│   └── lld
│
└── optional tools
    ├── objcopy
    ├── ar
    ├── ranlib
    ├── gdb
    └── make
```

E cada componente seria detectado separadamente.

Isso combina muito melhor com a filosofia de footprint pequeno que você está adotando no Doxoade.

### 5. Para Assembly, eu não escolheria “LLVM IR” como assembler

Aqui existe uma distinção importante.

Você citou:

> assembler, LLVM IR e GNU assembly.

Eu separaria três coisas:

```text
Assembly
   ↓
GNU AS / NASM / MASM / LLVM assembler

LLVM IR
   ↓
IR intermediário do LLVM
```

LLVM IR **não é Assembly**.

É uma representação intermediária.

Você pode ter:

```text
C
 ↓
Clang
 ↓
LLVM IR
 ↓
LLVM backend
 ↓
machine code
```

ou:

```text
Assembly
 ↓
assembler
 ↓
object file
```

São caminhos diferentes.

Para o Doxoade, eu acho muito mais interessante suportar os dois:

```text
C/C++
   ↓
GCC / Clang
   ↓
object
```

e

```text
Assembly
   ↓
GNU as / NASM
   ↓
object
```

e futuramente:

```text
C/C++
   ↓
Clang
   ↓
LLVM IR
   ↓
análise/transformação
   ↓
object
```

Isso abriria uma possibilidade muito interessante para o Metalcraft/Vulcan.

### 6. Minha escolha preliminar para Assembly

Para Assembly x86/x86-64 no Windows, eu colocaria:

**GNU `as` como assembler principal do ecossistema GCC.**

E manteria **NASM como segundo backend**, não como substituto.

Porque:

```text
GCC
 ↓
GNU as
 ↓
GNU ld
```

forma um pipeline extremamente natural.

Já:

```text
NASM
 ↓
COFF
 ↓
linker
```

é excelente quando você quer Assembly x86 explícito e uma sintaxe própria.

Então eu não tentaria escolher um único assembler para tudo.

Faria o Doxoade reconhecer:

```text
AssemblerBackend.GNU_AS
AssemblerBackend.NASM
AssemblerBackend.LLVM_AS
```

com seleção automática.

### 7. Isso muda um pouco o desenho do `toolchain.py`

Eu modificaria a arquitetura proposta no documento.

Em vez de:

```python
detect_gcc()
```

eu faria algo próximo de:

```python
detect_toolchain()
```

retornando:

```python
ToolchainInfo(
    family="gcc",
    cc="...",
    cxx="...",
    assembler="...",
    linker="...",
    archiver="...",
)
```

Por exemplo:

```text
GCC/MinGW
├── cc      → gcc.exe
├── cxx     → g++.exe
├── as      → as.exe
├── ld      → ld.exe
├── ar      → ar.exe
└── objcopy → objcopy.exe
```

ou:

```text
LLVM
├── cc      → clang.exe
├── cxx     → clang++.exe
├── as      → llvm-as.exe
├── linker  → lld.exe
└── ...
```

Isso também resolve uma fragilidade que aparece no plano atual: `find_lzma()` ainda está pensando em caminhos físicos específicos, enquanto o restante está migrando para abstração. 

### 8. Uma coisa que eu mudaria imediatamente no plano

O `DOXOADE_TOOLCHAIN_PATH` deveria representar **diretório**, não o executável GCC.

Atualmente o documento o utiliza como se fosse:

```text
DOXOADE_TOOLCHAIN_PATH=C:\...\gcc.exe
```

Eu faria:

```text
DOXOADE_TOOLCHAIN_PATH=C:\...\bin
```

e então:

```python
bin_dir / "gcc.exe"
bin_dir / "g++.exe"
bin_dir / "as.exe"
bin_dir / "ld.exe"
```

Isso é muito mais coerente.

E permitiria:

```text
DOXOADE_TOOLCHAIN_PATH=C:\msys64\ucrt64\bin
```

ou:

```text
DOXOADE_TOOLCHAIN_PATH=C:\LLVM\bin
```

sem criar cinco variáveis diferentes.

### 9. Avaliação geral do plano

Eu dividiria assim:

| Área                               | Avaliação            |
| ---------------------------------- | -------------------- |
| Remover hardcoding                 | Muito boa            |
| Abstração central                  | Muito boa            |
| Fallback legado                    | Boa                  |
| Portabilidade                      | Boa                  |
| Estratégia de testes               | Boa                  |
| GCC como primeira opção            | Boa                  |
| Tratamento atual de Clang          | Precisa melhorar     |
| Tratamento de Assembly             | Ainda insuficiente   |
| Modelo de `DOXOADE_TOOLCHAIN_PATH` | Melhorável           |
| Controle de footprint              | Muito promissor      |
| Preparação para Vulcan/Metalcraft  | Boa                  |
| Preparação para Assembly/LLVM      | Precisa ser ampliada |

A parte mais importante é que **eu não considero necessário manter o w64devkit como dependência para conseguir um sistema pequeno**. O próprio pacote GCC UCRT64 individual já mostra que é possível trabalhar de forma muito mais granular, e o MSYS2 separa explicitamente os componentes e ambientes. ([MSYS2 Packages][2])

Portanto, eu seguiria com a graduação, mas faria uma pequena alteração conceitual antes do Capítulo 1:

```text
w64devkit graduation
        ↓
Toolchain abstraction
        ↓
┌──────────────┬──────────────┬──────────────┐
│ C/C++        │ Assembly     │ Linker       │
├──────────────┼──────────────┼──────────────┤
│ GCC          │ GNU as       │ GNU ld       │
│ Clang        │ NASM         │ LLD          │
│ MSVC*        │ LLVM as      │ link.exe*    │
└──────────────┴──────────────┴──────────────┘
```

---

# PLANO REVISADO

**Versão:** 0.2
**Objetivo:** substituir a dependência estrutural do w64devkit por uma camada de abstração de toolchains, permitindo que o Doxoade utilize diferentes compiladores, assemblers e ferramentas de construção sem depender de uma instalação específica.

---

# Capítulo 1 — Arquitetura de Toolchain

## 1.1. Objetivo

O Doxoade atualmente possui dependências diretas de ferramentas fornecidas pelo w64devkit, principalmente através de caminhos fixos como:

```text
C:\w64devkit\bin\gcc.exe
```

Essa abordagem funcionou como solução inicial para disponibilizar uma cadeia de compilação C/C++, porém cria uma dependência estrutural desnecessária.

O objetivo desta etapa não é simplesmente trocar o w64devkit por outro pacote.

O objetivo é fazer com que o Doxoade deixe de depender de uma distribuição específica de ferramentas.

A partir desta arquitetura, o Doxoade deverá procurar e utilizar uma toolchain disponível no sistema, independentemente de sua origem.

A estrutura deverá permitir futuramente utilizar, por exemplo:

```text
GCC / MinGW-w64
Clang / LLVM
GNU Binutils
NASM
ou outras toolchains compatíveis
```

sem que os módulos internos precisem conhecer diretamente seus caminhos de instalação.

---

## 1.2. Princípio fundamental

A regra principal será:

> O Doxoade deve conhecer as capacidades de uma toolchain, e não a localização ou distribuição específica que fornece essas ferramentas.

Portanto, módulos como Vulcan e Metalcraft não deverão executar diretamente:

```python
subprocess.run(["C:\\w64devkit\\bin\\gcc.exe", ...])
```

nem depender de:

```python
GCC_PATH = "C:\\w64devkit\\bin\\gcc.exe"
```

Em vez disso, deverão solicitar à camada de toolchain uma ferramenta:

```python
toolchain.compiler
toolchain.cxx_compiler
toolchain.assembler
toolchain.linker
```

A camada de abstração será responsável por localizar e validar os executáveis.

---

## 1.3. Toolchain como abstração

A primeira versão da arquitetura deverá representar uma toolchain aproximadamente desta forma:

```text
Toolchain
│
├── C compiler
├── C++ compiler
├── assembler
├── linker
├── archiver
└── binary utilities
```

Exemplo:

```text
GCC / MinGW-w64
│
├── gcc
├── g++
├── as
├── ld
├── ar
└── objcopy
```

Uma toolchain LLVM poderá ser representada como:

```text
LLVM / Clang
│
├── clang
├── clang++
├── assembler/backend
├── lld
├── llvm-ar
└── llvm-objcopy
```

O objetivo inicial não é obrigar todas as toolchains a possuírem exatamente os mesmos componentes.

A camada deverá representar somente aquilo que foi efetivamente encontrado.

---

## 1.4. Componentes mínimos

A primeira implementação deverá trabalhar com os seguintes componentes:

```text
cc          → compilador C
cxx         → compilador C++
as          → assembler
ld          → linker
ar          → archiver
objcopy     → manipulação de objetos/binários
```

Componentes adicionais poderão ser incorporados posteriormente:

```text
gdb
make
pkg-config
llvm-*
nasm
strip
ranlib
readelf
objdump
```

Isso evita que o Doxoade carregue uma quantidade desnecessária de ferramentas apenas para executar uma compilação simples.

---

## 1.5. Primeira toolchain de referência

Para Windows, a primeira referência deverá ser:

```text
GCC + MinGW-w64 + UCRT
```

preferencialmente através de uma instalação UCRT64.

Essa escolha mantém compatibilidade com o ecossistema GNU já utilizado pelo Doxoade e permite utilizar GCC, GNU Binutils e GNU Assembly dentro de uma mesma cadeia.

O w64devkit continuará funcionando como compatibilidade legada, mas deixará de ser considerado a toolchain padrão estrutural do projeto.

A documentação atual do MSYS2 distingue explicitamente os ambientes GCC/UCRT64 e LLVM/Clang/CLANG64, permitindo que essa arquitetura seja tratada como famílias de toolchain diferentes.

---

## 1.6. GCC não deve ser tratado como sinônimo de toolchain

Um erro a ser evitado na implementação é criar uma abstração chamada simplesmente:

```python
detect_gcc()
```

e utilizá-la como base de todo o sistema.

GCC é apenas o compilador.

Uma cadeia de construção envolve também:

```text
compiler
assembler
linker
archiver
binary utilities
runtime
headers
```

Portanto, a camada principal deverá ser algo semelhante a:

```python
detect_toolchain()
```

e não:

```python
detect_gcc()
```

Poderão existir funções específicas posteriormente:

```python
detect_compiler()
detect_assembler()
detect_linker()
```

mas estas deverão fazer parte da abstração maior.

---

## 1.7. Localização das ferramentas

A ordem inicial de descoberta será:

```text
1. PATH
2. DOXOADE_TOOLCHAIN_PATH
3. caminhos conhecidos de toolchains
4. w64devkit legado
```

A variável:

```text
DOXOADE_TOOLCHAIN_PATH
```

deverá preferencialmente representar um diretório de toolchain/binário, e não um executável individual.

Exemplo:

```text
DOXOADE_TOOLCHAIN_PATH=C:\toolchains\mingw64\bin
```

O sistema poderá então procurar:

```text
gcc.exe
g++.exe
as.exe
ld.exe
ar.exe
objcopy.exe
```

Isso permite trocar a toolchain sem alterar código do Doxoade.

---

## 1.8. Compatibilidade com o w64devkit

O w64devkit não será removido imediatamente.

Durante a transição, ele funcionará como backend legado:

```text
Nova arquitetura
      │
      ├── GCC/MinGW-w64
      ├── Clang/LLVM
      └── w64devkit (legacy)
```

Quando uma toolchain moderna estiver disponível, ela deverá possuir prioridade.

O w64devkit somente deverá ser utilizado quando nenhuma alternativa válida tiver sido encontrada ou quando explicitamente solicitado.

Assim, sua remoção física poderá ocorrer posteriormente sem exigir nova alteração arquitetural.

---

# Capítulo 2 — Toolchains C/C++ e Assembly

## 2.1. Objetivo

A segunda etapa define quais famílias de ferramentas serão suportadas pelo Doxoade.

O objetivo não é instalar todas elas.

O objetivo é criar uma arquitetura capaz de trabalhar com diferentes backends e escolher uma instalação mínima adequada para cada ambiente.

---

## 2.2. C/C++ no Windows

A primeira opção de referência será:

```text
GCC + MinGW-w64 + UCRT
```

O GCC UCRT64 do MSYS2 possui atualmente aproximadamente 46 MB em pacote comprimido e aproximadamente 181 MB instalado para o pacote GCC isolado, antes de considerar suas dependências.

Isso é importante para o Doxoade porque o tamanho real de uma toolchain funcional não deve ser medido apenas pelo tamanho de `gcc.exe`.

Uma instalação funcional precisa também de elementos como:

```text
binutils
CRT
headers
runtime
libstdc++
winpthreads
bibliotecas auxiliares
```

Portanto, o objetivo não deverá ser simplesmente procurar o menor `gcc.exe`, mas encontrar a menor cadeia de ferramentas que forneça uma compilação C/C++ funcional.

---

## 2.3. GCC como backend principal inicial

O GCC possui uma vantagem arquitetural para o estágio atual do Doxoade:

```text
gcc
g++
as
ld
ar
objcopy
```

podem ser utilizados dentro de uma mesma família de ferramentas.

Isso reduz a quantidade de componentes diferentes que precisam ser integrados inicialmente.

O GCC também mantém compatibilidade natural com o fluxo já utilizado pelo Vulcan:

```text
Python
   ↓
Cython
   ↓
C
   ↓
GCC
   ↓
objeto/binário
```

A utilização do GCC não deverá, entretanto, ser codificada diretamente nos módulos do Doxoade.

---

## 2.4. Clang/LLVM como segundo backend

Clang/LLVM deverá ser tratado como uma família independente:

```text
LLVM / Clang
```

e não simplesmente como:

```text
GCC alternativo
```

A arquitetura deverá permitir futuramente:

```text
GCC backend
        ou
LLVM backend
```

sem modificar Vulcan ou outros consumidores da toolchain.

O MSYS2 também possui uma família CLANG64 baseada em LLVM, separada do ambiente GCC/UCRT64.

Isso reforça a necessidade de tratar GCC e LLVM como backends distintos.

A integração completa do LLVM ficará como etapa posterior, especialmente para o Metalcraft.

---

## 2.5. Assembly

O Assembly deverá ser tratado separadamente do compilador C/C++.

A primeira opção será:

```text
GNU Assembly (GNU as)
```

principalmente porque o GNU `as` já faz parte do ecossistema GNU Binutils utilizado junto ao GCC.

A estrutura inicial será:

```text
GCC
 │
 ├── gcc
 ├── g++
 ├── as
 ├── ld
 ├── ar
 └── objcopy
```

Isso permite que o Doxoade tenha suporte inicial a Assembly sem necessariamente instalar uma segunda ferramenta exclusivamente para essa finalidade.

---

## 2.6. NASM como backend adicional

O NASM poderá ser adicionado posteriormente como assembler independente:

```text
NASM
```

A vantagem é possuir uma linguagem Assembly própria, muito utilizada em desenvolvimento x86/x86-64 e independente da cadeia GCC.

A arquitetura deverá permitir:

```text
assembler = GNU as
```

ou:

```text
assembler = NASM
```

sem alterar o restante do sistema.

O NASM deverá ser tratado como uma ferramenta opcional, e não como dependência obrigatória do Doxoade.

---

## 2.7. LLVM Assembly não deve ser confundido com LLVM IR

Uma distinção importante para a arquitetura:

```text
LLVM IR
```

não é Assembly de CPU.

LLVM IR é uma representação intermediária utilizada pelo LLVM.

Por exemplo:

```text
C/C++
  ↓
Clang
  ↓
LLVM IR
  ↓
otimizações
  ↓
backend
  ↓
código de máquina
```

Já ferramentas como `llvm-mc` estão relacionadas à montagem/desmontagem de Assembly de máquina.

O `llvm-as`, por outro lado, trabalha com LLVM IR textual e produz LLVM bitcode.

Portanto, no Doxoade deverão ser consideradas três coisas diferentes:

```text
GNU as / NASM
    ↓
Assembly de CPU

LLVM IR
    ↓
Representação intermediária

LLVM backend / llvm-mc
    ↓
Geração ou montagem relacionada ao código de máquina
```

Essa distinção será importante para o desenvolvimento futuro do Metalcraft.

---

## 2.8. Estrutura prevista

A camada de toolchain deverá permitir uma estrutura semelhante a:

```text
Doxoade
│
└── Toolchain
    │
    ├── GCC / MinGW-w64
    │   ├── gcc
    │   ├── g++
    │   ├── as
    │   ├── ld
    │   ├── ar
    │   └── objcopy
    │
    ├── LLVM / Clang
    │   ├── clang
    │   ├── clang++
    │   ├── lld
    │   ├── llvm-ar
    │   └── llvm-objcopy
    │
    ├── NASM
    │   └── nasm
    │
    └── Legacy
        └── w64devkit
```

A descoberta deverá identificar a família e os componentes disponíveis.

Exemplo conceitual:

```python
ToolchainInfo(
    family="gcc",
    cc="...",
    cxx="...",
    assembler="...",
    linker="...",
    archiver="...",
    objcopy="..."
)
```

---

## 2.9. Regra de instalação

O Doxoade não deverá assumir que precisa distribuir uma toolchain completa.

A preferência será:

```text
Doxoade
   ↓
detecta toolchain existente
   ↓
utiliza a instalação do usuário
```

Caso nenhuma toolchain seja encontrada:

```text
Doxoade
   ↓
informa ferramenta ausente
   ↓
usuário instala uma toolchain compatível
```

Uma distribuição mínima própria poderá ser considerada posteriormente.

Isso é importante para evitar que o próprio Doxoade carregue centenas de megabytes de ferramentas que o usuário talvez já possua.

---

## 2.10. Objetivo desta fase

Ao final dos capítulos 1 e 2, o Doxoade deverá ter uma arquitetura capaz de:

```text
1. Detectar toolchains.

2. Identificar GCC/MinGW-w64.

3. Identificar Clang/LLVM futuramente.

4. Identificar GNU Assembly.

5. Permitir NASM como backend opcional.

6. Identificar individualmente:
   - C compiler
   - C++ compiler
   - assembler
   - linker
   - archiver
   - binary utilities

7. Manter w64devkit como compatibilidade legada.

8. Remover caminhos fixos como:
   C:\w64devkit\bin\gcc.exe

9. Permitir que Vulcan e Metalcraft utilizem a mesma camada.

10. Evitar que Doxoade fique acoplado a uma distribuição específica.
```

A próxima etapa será transformar essa arquitetura em implementação concreta dentro de:

```text
doxoade/tools/toolchain.py
```

começando pelo contrato mínimo de descoberta e validação.

A principal mudança em relação ao documento original é que o “Capítulo 1” agora define a abstração antes de escolher o compilador. Isso evita que o Doxoade saia de uma dependência rígida de `w64devkit` para uma dependência igualmente rígida de GCC.

Para o estágio atual, a combinação fica conceitualmente:

**Windows:** GCC + MinGW-w64/UCRT → principal
**Assembly:** GNU `as` → principal
**Assembly x86 independente:** NASM → opcional
**LLVM:** segundo backend, especialmente para Metalcraft
**LLVM IR:** camada intermediária, não assembler
**w64devkit:** legado/compatibilidade

Isso também deixa espaço para posteriormente fazer uma comparação objetiva do tamanho mínimo de cada instalação e decidir se vale a pena o Doxoade distribuir uma micro-toolchain própria ou apenas detectar as existentes.

---

doxoade intelligence -s -ai -nc -ns doxoade\commands\backup_systems\backup_engine.py doxoade\commands\check_systems\check_engine.py doxoade\commands\init.py doxoade\commands\metalcraft.py doxoade\commands\run_systems\run_c_lang.py doxoade\commands\vulcan_cmd_forge.py doxoade\tools\filesystem.py doxoade\tools\hermes_systems\native\__init__.py doxoade\tools\hermes_systems\native\build_auto.py doxoade\tools\hermes_systems\native\build_decoder.py doxoade\tools\hermes_systems\native\build_decoder_simd.py doxoade\tools\hermes_systems\native\build_logger.py doxoade\tools\hermes_systems\native\hermes_decoder.c doxoade\tools\hermes_systems\native\hermes_decoder_simd.c doxoade\tools\hermes_systems\native\SIMD_DECODER.md doxoade\tools\metalcraft\metal_toolchain.py doxoade\tools\metalcraft\provisioner.py doxoade\tools\vulcan\compiler.py doxoade\tools\vulcan\diagnostic\__init__.py doxoade\tools\vulcan\diagnostic\soteria\python_diagnostics.py doxoade\tools\vulcan\native\build_auto.py doxoade\tools\vulcan\native\build_mercury.py doxoade\tools\vulcan\native\build_mercury_v2.py doxoade\tools\vulcan\simd_detector.py
