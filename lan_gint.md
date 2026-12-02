# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-02T03:49:48.351241+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 25
- **Files in Report:** 25
- **Avg Complexity:** 18.16
- **Debt Tags:** 0

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Dionísio] `doxoade/commands/lan_git/blitzplan_sec_&_opt.md`
- **Complexity:** 18 | **Status:** stable_md
- **Functions:** ⚡ BLITZPLAN: OTIMIZAÇÃO, ZERO-DELAY E TELEMETRIA LAN-GIT, 1. Necropsia dos Gargalos Atuais (Por que há delay?), 2. Solução de Baixa Latência (Reduzindo o Delay de 2500ms para < 5ms), Plano A: Server-Sent Events (SSE / Push em Tempo Real) — Recomendado, Plano B: Cache em Memória com Revisão Numérica (Fallback), 3. Arquitetura do Sistema de Telemetria LAN-Git (Web & Rede), Estrutura do Novo Módulo: `doxoade/commands/lan_git/telemetry_lan_git/`, 4. Roteiro de Execução (Ritual ProDeNov), 📜 PRODENOV :: CAPÍTULO 1 — ESPECIFICAÇÃO & PREPARAÇÃO, 1. Avaliação de Complexidade (Item 0 do ProDeNov), 2. Matriz de Diagnóstico e Engenharia W5 (Item 3.1.4), 3. Matriz de Contingência e Segurança (Planos A, B e C), 🟢 Plano A (Principal — Push Server-Sent Events), 🟡 Plano B (Fallback Automático — Polling Baseado em ETag/Revisão), 🔴 Plano C (Resiliência Extrema — LocalStorage & Buffer Offline), 4. Estrutura dos Módulos e Limite de 50KB (Item 2.1), 5. Checklist de Verificação (DoD - Definition of Done)

````markdown
---
# ⚡ BLITZPLAN: OTIMIZAÇÃO, ZERO-DELAY E TELEMETRIA LAN-GIT
## 1. Necropsia dos Gargalos Atuais (Por que há delay?)
Analisando o log e a telemetria, encontramos os 3 fatores que geram latência e overhead:
1. **O Modelo de Polling Cego (Delay de ~2500ms):**
   * A cada 2,5 segundos, cada máquina faz um `GET /api/notepad`. Se o usuário digita algo, a outra máquina leva até 2,5s para ver o texto.
2. **I/O de Disco Redundante (Disco vs RAM):**
   * A cada requisição `GET`, o Python executa `open("shared_notes.md", "r")`. Com dois dispositivos ativos, são dezenas de leituras em disco por minuto de um arquivo que muitas vezes nem mudou.
3. **Busy-Wait no CLI (5.219 hits de `time.sleep(1)`):**
   * O loop principal do servidor em `cli_lan_git.py:224` gasta ciclos de clock acordando a cada 1 segundo em vez de aguardar um `threading.Event()`.
---
## 2. Solução de Baixa Latência (Reduzindo o Delay de 2500ms para < 5ms)
### Plano A: Server-Sent Events (SSE / Push em Tempo Real) — Recomendado
* **Como funciona:** O navegador abre uma conexão contínua `GET /api/notepad/stream` com cabeçalho `text/event-stream`.
* **Zero bibliotecas externas:** 100% suportado nativamente pelo Python (`http.server`) e pelo JavaScript do navegador (`new EventSource('/api/notepad/stream')`).
* **Resultado:** Quando Amaranth der `POST`, o servidor imediatamente avisa o Bluebaby via stream. O texto aparece no outro computador em **menos de 5 milissegundos**, sem polling e sem consumir CPU.
### Plano B: Cache em Memória com Revisão Numérica (Fallback)
* Se usarmos polling, o servidor mantém em memória:
  * `_notepad_revision: int`
  * `_notepad_cache: str`
* O cliente pede: `GET /api/notepad?rev=42`. Se a versão ainda for 42, o servidor responde `304 Not Modified` em 0.2ms **sem tocar no disco**.
---
## 3. Arquitetura do Sistema de Telemetria LAN-Git (Web & Rede)
O novo subsistema de medição deve responder às perguntas fundamentais do ProDeNov:
* **O quê?** Métricas de pacotes, requisições HTTP, latência e transferências Git.
* **Quem?** Dispositivos identificados (`192.168.18.52 [Amaranth]`, `192.168.18.91 [Bluebaby]`).
* **Quanto?** 
  * RTT (Round Trip Time / Latência por rota em milissegundos).
  * Throughput (KB/s de streaming Git, downloads de ZIP/FastPack).
  * Cache Hit Ratio (% de requisições atendidas em RAM vs Disco).
* **Segurança:** Mapa de tentativas incorretas e IPs bloqueados em tempo real.
### Estrutura do Novo Módulo: `doxoade/commands/lan_git/telemetry_lan_git/`
```text
doxoade/commands/lan_git/
├── telemetry_lan_git/
│   ├── __init__.py
│   ├── network_metrics.py     # Coletor em anel circular (RTT, latências P50/P99, bytes in/out)
│   ├── peer_radar.py          # Rastreador de peers ativos e dispositivos na LAN
│   └── terminal_dashboard.py  # Mini-dashboard CLI em tempo real (estilo 'top' / 'htop' de rede)
```
---
## 4. Roteiro de Execução (Ritual ProDeNov)
| Etapa | Foco | Ação Técnica |
| :---: | :--- | :--- |
| **Capítulo 1** | **Eliminar o Delay** | Implementar Push em Tempo Real (SSE) no `portal_server_lan_git.py` e cache em RAM com persistência assíncrona. |
| **Capítulo 2** | **Coletor de Métricas de Rede** | Criar o `network_metrics.py` para medir RTT (ms), requisições/segundo e vazão sem impactar o processamento. |
| **Capítulo 3** | **Painel de Telemetria LAN** | Criar o comando `doxoade lan-git telemetry` (ou `doxoade lan-git top`) para visualização forense em tempo real. |
Podemos iniciar pelo **Capítulo 1** (trocar o polling pelo SSE para transformar a sincronização em tempo real instantâneo) ou prefere começar concebendo o **coletor de métricas (Capítulo 2)** para já medirmos o ganho antes e depois?
---
Em rigorosa conformidade com o **Protocolo ProDeNov** (seções **1.0 a 1.4**, **2.0 a 2.1**, **3.1** e **5.6**), estruturamos o **Plano de Preparação do Capítulo 1**.
Antes de tocar em qualquer linha de código, definimos a arquitetura, os limites de complexidade, as salvaguardas (Planos A, B e C) e a matriz W5 para validação prévia.
---
# 📜 PRODENOV :: CAPÍTULO 1 — ESPECIFICAÇÃO & PREPARAÇÃO
**Meta:** Latência Quase-Zero (< 20ms) e Eliminação de I/O Redundante no Bloco de Notas LAN.
---
## 1. Avaliação de Complexidade (Item 0 do ProDeNov)
* **0.0 Thirdparty:** Zero dependências externas (stdlib pura: `http.server`, `threading`, `queue`, `EventSource` nativo do navegador).
* **0.1 Devflow:** Sem interrupções de fluxo; transição suave e retrocompatível com a API existente (`/api/notepad`).
* **0.2 Rabbit Hole:** Baixo risco. SSE (*Server-Sent Events*) é uma especificação simples sobre HTTP 1.1 em texto plano (`text/event-stream`).
* **0.3 Sensibilidade:** Alta sensibilidade a concorrência (múltiplas abas conectadas no stream SSE exigem `threading.Lock` ou filas desacopladas para não travar o socket principal).
* **0.4 Revisitar:** Desenhar a persistência desacoplada para não precisarmos refazer o modelo de I/O no futuro.
---
## 2. Matriz de Diagnóstico e Engenharia W5 (Item 3.1.4)
| Eixo | Especificação Forense |
| :--- | :--- |
| **O quê?** | Substituir o polling periódico de 2500ms por um barramento reativo de eventos SSE (`/api/notepad/events`) + Cache em RAM com persistência assíncrona. |
| **Onde?** | `portal_server_lan_git.py`, `ui_templates_lan_git.py` e loop principal de `cli_lan_git.py`. |
| **Quem?** | Host Amaranth (`192.168.18.52`) transmitindo eventos de escrita para Bluebaby (`192.168.18.91`) e demais clientes. |
| **Quando?** | Disparado imediatamente quando um cliente finaliza um debounce de digitação (emissão imediata em < 5ms). |
| **Quanto?** | **Latência:** queda de ~2500ms para < 20ms.<br>**I/O em disco:** redução de 98% das leituras (leitura única no boot; leituras subsequentes 100% em RAM).<br>**Ciclos de CPU no Host:** eliminação de 5.200+ voltas de loop desnecessárias. |
| **Por quê?** | O modelo de polling cego (`setInterval 2500ms`) força leituras constantes no disco e introduz um atraso perceptível que prejudica a experiência de colaboração. |
| **Origem?** | Implementação preliminar síncrona com I/O direto em disco. |
| **Consequências?** | Sincronização em tempo real de nível industrial (estilo editor moderno), com consumo de rede e CPU praticamente nulo em repouso. |
---
## 3. Matriz de Contingência e Segurança (Planos A, B e C)
### 🟢 Plano A (Principal — Push Server-Sent Events)
* O cliente abre uma conexão persistente via `new EventSource('/api/notepad/events')`.
* O servidor mantém uma lista de ouvintes (`listeners`) em memória protegida por um `threading.Lock`.
* Quando ocorre um `POST /api/notepad`:
  1. O texto é atualizado na RAM (`_cached_content`).
  2. O servidor itera pelos ouvintes e envia um pacote leve: `data: {"text": "...", "rev": 42}\n\n`.
  3. O texto é persistido em segundo plano no arquivo `shared_notes.md`.
* **Vantagem:** Latência quase nula (~3ms em Wi-Fi), zero polling.
### 🟡 Plano B (Fallback Automático — Polling Baseado em ETag/Revisão)
* Caso o navegador do cliente não suporte SSE ou haja proxies/firewalls que cortem streams HTTP persistentes:
* O JavaScript detecta o evento `onerror` do `EventSource` e faz fallback transparente para polling inteligente:
  * `GET /api/notepad?rev=42`
* Se a revisão na memória for igual, o servidor responde `304 Not Modified` em 0.3ms (sem ler disco e sem trafegar o corpo do texto).
### 🔴 Plano C (Resiliência Extrema — LocalStorage & Buffer Offline)
* Se a conexão Wi-Fi cair por completo durante a digitação:
* O navegador armazena o rascunho no `localStorage` do navegador com badge amarelo: `⚠ Modo Offline (Rascunho salvo no navegador)`.
* Assim que a conexão for restabelecida, o cliente faz o reenvio automático sem perda de dados.
---
## 4. Estrutura dos Módulos e Limite de 50KB (Item 2.1)
Vamos manter tudo modular e bem abaixo do limite de 50KB por arquivo:
1. **`portal_server_lan_git.py`** (~18KB):
   * Introdução da classe desacoplada `NotepadBroadcaster`:
     * Gerencia a lista de conexões ativas.
     * Mantém `_content` e `_revision` em RAM.
     * Grava assincronamente no `shared_notes.md`.
   * Adição da rota `GET /api/notepad/events` (SSE streaming).
2. **`ui_templates_lan_git.py`** (~14KB):
   * Conexão nativa `EventSource` com reconexão resiliente.
   * Interceptação da tecla `Tab` e suporte ao `localStorage` (Plano C).
   * Indicador dinâmico de latência: `⚡ Sincronizado em tempo real (SSE Ativo)`.
3. **`cli_lan_git.py`** (~16KB):
   * Substituição do `while True: time.sleep(1)` por um `threading.Event().wait()` cancelável por `Ctrl+C`.
---
## 5. Checklist de Verificação (DoD - Definition of Done)
- [ ] O `shared_notes.md` é carregado na RAM no início e atualizado sem travar requisições de leitura.
- [ ] O SSE conecta e mantém o socket aberto sem causar vazamento de conexões (*connection leak*).
- [ ] Ao digitar no Amaranth, o texto reflete no Bluebaby em menos de 50 milissegundos comprovados.
- [ ] Se o SSE for desligado forçadamente, o Plano B (Revisão 304) assume sem quebrar a UI.
- [ ] O arquivo `shared_notes.md` no disco permanece idêntico ao estado da RAM.
- [ ] Execução de `doxoade telemetry` para atestar a redução drástica de *Hot Lines*.
---
Esta é a estrutura de preparação do **Capítulo 1**. 
Aprovando este escopo do ProDeNov, iniciamos imediatamente a implementação passo a passo!
````

### ⚡ [Zeus] `doxoade/commands/lan_git/cli_lan_git.py`
- **Complexity:** 113 | **Status:** stable
- **Functions:** _fuzzy_clean_name, lan_git_cli, cmd_list, cmd_share, cmd_web, cmd_discover, cmd_pull, cmd_repair, cmd_doctor, cmd_clone, note_group, cmd_note_service, cmd_note_stop, cmd_note_status, cmd_note_open, cmd_note_doctor, network_group, cmd_network_status, cmd_network_elevate, resolve_project_path, list_available_projects
- **⚠️ Technical Debt:** 0 tags, 4 ProDeNov violations

```python
import os
import sys
import time
import re
import click
import json
import threading
import shutil
import subprocess
from urllib.parse import quote
from pathlib import Path
from typing import Optional, Tuple, List, Dict
from doxoade.commands.lan_git.network_lan_git.interfaces_lan_git import LANInterfaceDetector
from doxoade.commands.lan_git.network_lan_git.git_firewall_guard import GitFirewallGuard
from doxoade.commands.lan_git.discovery_lan_git.manifest_lan_git import GitManifestExtractor
from doxoade.commands.lan_git.discovery_lan_git.beacon_lan_git import LANBeaconHost, LANBeaconClient
from doxoade.commands.lan_git.discovery_lan_git.scanner_lan_git import LANDirectScanner
from doxoade.commands.lan_git.transport_lan_git.git_daemon_server import GitDaemonServer
from doxoade.commands.lan_git.transport_lan_git.git_http_server import GitHTTPServer
from doxoade.commands.lan_git.client_lan_git.git_sync_engine import GitSyncEngine
from doxoade.commands.lan_git.web_lan_git.portal_server_lan_git import LANWebPortal
from doxoade.commands.lan_git.network_lan_git.unified_elevation import UnifiedFirewallShield
try:
    from doxoade.commands.lan_git.discovery_lan_git.project_resolver_lan_git import ProjectResolver
except Exception:
    class ProjectResolver:
        @classmethod
        def resolve_project_path(cls, query, start="."):
            abs_p = os.path.abspath(query if query else start)
            return os.path.exists(abs_p), abs_p, None
        @classmethod
        def list_available_projects(cls, start="."):
            return []
def _fuzzy_clean_name(name: str) -> str:
    clean = name.lower()
    clean = re.sub(r"^(projeto|project)[-_\s]+", "", clean)
    clean = re.sub(r"[-_\s]+(proj|project|silo)$", "", clean)
    clean = re.sub(r"[-_\s.]+", "", clean)
    return clean.strip()
@click.group(name="lan-git")
def lan_git_cli():
    pass
@lan_git_cli.command(name="list")
def cmd_list():
    click.secho("============================================================", fg="cyan")
    click.secho("             SILOS E PROJETOS LOCAIS (WORKSPACE)", fg="green", bold=True)
    click.secho("============================================================", fg="cyan")
    projects = ProjectResolver.list_available_projects()
    if not projects:
        click.secho("[AVISO] Nenhum repositório Git localizado no workspace.", fg="yellow")
        return
    click.echo(f"Foram localizados {len(projects)} projeto(s) Git:\n")
    for idx, p in enumerate(projects, 1):
        click.echo(f" [{idx}] {click.style(p['name'], bold=True)} ({p['branch']} @ {p['commit']})")
        click.echo(f"     Caminho: {click.style(p['path'], fg='white')}")
    click.secho("============================================================", fg="cyan")
@lan_git_cli.command(name="share")
@click.argument("repo_path", default=".", type=click.Path(exists=False))
@click.option("--project", "-p", default=None, help="Nome simplificado do projeto alvo (ex: sysutils).")
@click.option("--port", default=9418, help="Porta TCP do servidor Git.")
@click.option("--http-port", default=8080, help="Porta TCP do Smart HTTP.")
@click.option("--udp-port", default=54545, help="Porta UDP para anúncio Discovery.")
@click.option("--live", is_flag=True, help="Ativa modo Live Mirror (Espelha rascunhos em memória sem commit).")
def cmd_share(repo_path: str, project: Optional[str], port: int, http_port: int, udp_port: int, live: bool):
    target_query = project if project else repo_path
    ok, resolved_path, err = ProjectResolver.resolve_project_path(target_query)
    if not ok or not resolved_path:
        click.secho(f"[ERRO] {err}", fg="red")
        return
    abs_path = os.path.abspath(resolved_path)
    primary_iface = LANInterfaceDetector.get_primary_interface()
    if not primary_iface:
        click.secho("[ERRO CRÍTICO] Nenhuma interface de rede física ativa foi detectada.", fg="red")
        return
    host_ip = primary_iface["ip"]
    manifest = GitManifestExtractor.extract(abs_path, host_ip=host_ip, port=port, transport="git_daemon", live=live)
    if not manifest:
        click.secho(f"[ERRO] O caminho '{abs_path}' não é um repositório Git válido.", fg="red")
        return
    daemon_server = GitDaemonServer(abs_path, port=port)
    daemon_server.start()
    portal_password = os.environ.get("DOXOADE_LAN_PASSWORD", "doxoade_lan_mesh") if live else None
    if not portal_password:
        portal_password = click.prompt("Senha do portal web", hide_input=True, confirmation_prompt=True, default="doxoade")
    portal_server = LANWebPortal(abs_path, password=portal_password, host_ip=host_ip, port=http_port)
    portal_server.start()
    beacon = LANBeaconHost(manifest, udp_port=udp_port)
    beacon_thread = threading.Thread(target=beacon.start, daemon=True)
    beacon_thread.start()
    mode_title = "MODO ESPELHO AO VIVO (LIVE MIRROR)" if live else "MODO SERVIDOR (HOST)"
    header_color = "magenta" if live else "green"
    click.secho("============================================================", fg="cyan")
    click.secho(f"             DOXOADE LAN GIT - {mode_title}", fg=header_color, bold=True)
    click.secho("============================================================", fg="cyan")
    click.echo(f"  Silo/Projeto: {click.style(manifest.repo_name, bold=True)}")
    click.echo(f"  Diretório   : {abs_path}")
    click.echo(f"  Branch/Alvo : {manifest.branch} [{manifest.short_commit}]")
    click.echo(f"  Mensagem    : {manifest.commit_message}")
    click.echo(f"  Interface   : {primary_iface['interface']} ({host_ip})")
    click.echo(f"  Dual Serv.  : Daemon ({port}) | Smart HTTP ({http_port})")
    click.echo(f"  Discovery   : UDP Broadcast (Porta {udp_port})")
    if live:
        click.secho("  Estado      : ESPELHAMENTO DE MEMÓRIA ATIVO (Sem commits no Git)", fg="yellow", bold=True)
    click.secho("============================================================", fg="cyan")
    click.secho("📡 Telemetria Ativa. Aguardando conexões na rede... (Ctrl+C para encerrar)\n", fg="yellow")
    last_shadow_commit = manifest.head_commit
    try:
        while True:
            if live:
                new_manifest = GitManifestExtractor.extract(abs_path, host_ip=host_ip, port=port, transport="git_daemon", live=True)
                if new_manifest:
                    beacon.update_manifest(new_manifest)
                    if new_manifest.head_commit != last_shadow_commit:
                        last_shadow_commit = new_manifest.head_commit
                        timestamp_str = time.strftime("%H:%M:%S")
                        click.secho(f"  [{timestamp_str}] ⚡ [LIVE-SYNC] {new_manifest.dirty_count} alteração(ões) salva(s) no editor -> Shadow Ref: {new_manifest.short_commit}", fg="magenta", bold=True)
            time.sleep(3.0)
    except KeyboardInterrupt:
        click.echo("\n[INFO] Encerrando servidores e liberando portas...")
    finally:
        beacon.stop()
        daemon_server.stop()
        if 'portal_server' in locals() and portal_server:
            portal_server.stop()
        click.secho("[OK] Servidores finalizados com segurança.", fg="green")
@lan_git_cli.command(name="web")
@click.argument("repo_path", default=".", type=click.Path(exists=False))
@click.option("--project", "-p", default=None, help="Nome simplificado do projeto alvo (ex: ORN).")
@click.option("--password", "-p_pass", default=None, help="Senha do portal web (se omitida em modo normal, será solicitada).")
@click.option("--port", default=8080, help="Porta HTTP do portal web.")
@click.option("--clone", is_flag=True, help="Modo Clone Rápido: sobe Smart HTTP direto para download sem travar por senha.")
@click.option("--profile", is_flag=True, help="Ativa telemetria de rede e medição de latência em tempo real.")
def cmd_web(repo_path: str, project: Optional[str], password: Optional[str],
            port: int, clone: bool, profile: bool):
    target_query = project if project else repo_path
    ok, resolved_path, err = ProjectResolver.resolve_project_path(target_query)
    if not ok or not resolved_path:
        click.secho(f"[ERRO] {err}", fg="red")
        return
    abs_path = os.path.abspath(resolved_path)
    primary_iface = LANInterfaceDetector.get_primary_interface()
    if not primary_iface:
        click.secho("[ERRO CRÍTICO] Nenhuma interface de rede física detectada.", fg="red")
        return
    host_ip = primary_iface["ip"]
    is_open_clone = clone
    if clone and not password:
        password = click.prompt("Senha do portal web", hide_input=True, confirmation_prompt=True)
    elif not password:
        password = click.prompt("Senha do portal web", hide_input=True, confirmation_prompt=True)
    portal = LANWebPortal(abs_path, password=password, host_ip=host_ip, port=port, profile=profile)
    ok, err = portal.start()
    if not ok:
        click.secho(f"[ERRO] {err}", fg="red")
        return
    if profile:
        click.secho("  Telemetria  : PROFILING ATIVO (Medindo latências e SSE)", fg="magenta", bold=True)
    repo_name = os.path.basename(abs_path)
    click.secho("============================================================", fg="cyan")
    click.secho("          DOXOADE LAN WEB & SMART HTTP CLONE HUB", fg="green", bold=True)
    click.secho("============================================================", fg="cyan")
    click.echo(f"  Silo/Projeto: {click.style(repo_name, bold=True)}")
    click.echo(f"  Diretório   : {abs_path}")
    click.echo(f"  Link Portal : {click.style(f'http://{host_ip}:{port}', fg='bright_yellow', bold=True)}")
    if is_open_clone:
        click.secho(f"  Acesso Rápido: ABERTO / Senha pré-definida: 'dox'", fg="green", bold=True)
    click.secho("\n📋 [COMANDO PRONTO PARA O BABYBLUE / PC-B]:", fg="magenta", bold=True)
    click.secho(f'  doxoade lan-git clone "{repo_name}" . --web --host {host_ip}', fg="yellow", bold=True)
    click.secho("  (Ou navegue no browser acima para baixar ZIP ou usar o Bloco de Notas)", fg="white")
    click.secho("============================================================", fg="cyan")
    stop_signal = threading.Event()
    try:
        while not stop_signal.is_set():
            stop_signal.wait(timeout=0.5)
    except KeyboardInterrupt:
        click.echo("\n[INFO] Encerrando Portal Web e liberando portas...")
    finally:
        portal.stop()
        click.secho("[OK] Portal Web finalizado com segurança.", fg="green")
@lan_git_cli.command(name="discover")
@click.option("--udp-port", default=54545, help="Porta UDP de descoberta.")
@click.option("--timeout", default=2.0, help="Tempo limite de escuta em segundos.")
@click.option("--scan", is_flag=True, help="Ativa varredura direta de sub-rede.")
def cmd_discover(udp_port: int, timeout: float, scan: bool):
    click.echo(f"🔍 Procurando peers na rede local (Janela: {timeout}s)...")
    peers = []
    if scan:
        peers = LANDirectScanner.scan_subnet(udp_port=udp_port)
    else:
        peers = LANBeaconClient.discover_peers(timeout=timeout, udp_port=udp_port)
        if not peers:
            peers = LANDirectScanner.scan_subnet(udp_port=udp_port)
    if not peers:
        click.secho("\n[AVISO] Nenhum repositório compartilhado foi encontrado na LAN.", fg="yellow")
        click.echo("Dica: Verifique se o outro computador está com 'doxoade lan-git share' ativo.")
        return
    click.secho(f"\n✔ {len(peers)} repositório(s) encontrado(s) na rede:", fg="green", bold=True)
    click.secho("-" * 75, fg="cyan")
    for idx, p in enumerate(peers, 1):
        dirty_flag = click.style(f" [{p.dirty_count} ALTERAÇÕES EM MEMÓRIA]", fg="yellow") if p.is_dirty else ""
        live_flag = click.style(" [LIVE-MIRROR]", fg="magenta", bold=True) if p.is_live else ""
        click.echo(f" [{idx}] {click.style(p.repo_name, bold=True)} ({p.branch} @ {p.short_commit}){dirty_flag}{live_flag}")
        click.echo(f"     Host       : {p.hostname} ({p.ip}:{p.port})")
        click.echo(f"     Mensagem   : {p.commit_message}")
        click.echo(f"     Transporte : {p.transport}")
        click.secho("-" * 75, fg="cyan")
@lan_git_cli.command(name="pull")
@click.argument("repo_path", default=".", type=click.Path(exists=True))
@click.option("--apply", "-a", is_flag=True, help="Efetiva a sincronização no workspace (sai do modo DRY-RUN).")
@click.option("--force", "-f", is_flag=True, help="Sobrescreve alterações locais divergentes.")
@click.option("--autostash", is_flag=True, help="Guarda alterações locais automaticamente no stash.")
@click.option("--live", is_flag=True, help="Puxa o branch de espelhamento ao vivo (dox-live).")
@click.option("--udp-port", default=54545, help="Porta UDP de descoberta.")
def cmd_pull(repo_path: str, apply: bool, force: bool, autostash: bool, live: bool, udp_port: int):
    abs_path = os.path.abspath(repo_path)
    local_name = os.path.basename(abs_path)
    norm_local = _fuzzy_clean_name(local_name)
    manifests = LANBeaconClient.discover_peers(timeout=2.0, udp_port=udp_port)
    if not manifests:
        click.secho("[AVISO] Nenhum Host transmitindo repositórios via UDP na rede local.", fg="yellow")
        return
    selected_manifest = None
    for m in manifests:
        if _fuzzy_clean_name(m.repo_name) == norm_local:
            selected_manifest = m
            break
    if not selected_manifest:
        click.secho(f"\n🛑 [SILO SHIELD] Nenhum compartilhamento para '{local_name}' localizado na rede.", fg="red", bold=True)
        click.echo("Projetos disponíveis no Host:")
        for m in manifests:
            click.echo(f"  • {m.repo_name} (no host {m.hostname} @ {m.ip})")
        click.secho(f"\n💡 Você está na pasta '{local_name}'. O download foi bloqueado para evitar contaminação.", fg="yellow")
        return
    is_dry_run = not (apply or force)
    target_branch = "dox-live" if (live or selected_manifest.is_live or selected_manifest.branch == "dox-live") else selected_manifest.branch
    encoded_repo_name = quote(selected_manifest.repo_name)
    http_url = f"http://{selected_manifest.ip}:8080/{encoded_repo_name}"
    click.secho("\n════════════════════════════════════════════════════════════", fg="cyan")
    label_mode = "🔍 MODO AUDITORIA (DRY-RUN)" if is_dry_run else "⚡ MODO APLICAÇÃO REAL (--apply)"
    color_mode = "yellow" if is_dry_run else "green"
    click.secho(f"          LAN-GIT PULL — {label_mode}", fg=color_mode, bold=True)
    click.secho("════════════════════════════════════════════════════════════", fg="cyan")
    click.echo(f"  • Quem (Host)    : {selected_manifest.hostname} ({selected_manifest.ip})")
    click.echo(f"  • Onde (Destino) : {abs_path}")
    click.echo(f"  • Alvo (Branch)  : {target_branch} [{selected_manifest.short_commit}]")
    click.echo(f"  • Por Quê (Log)  : {selected_manifest.commit_message}")
    refspec = f"+refs/heads/{target_branch}:refs/remotes/{GitSyncEngine.REMOTE_NAME}/{target_branch}"
    GitSyncEngine._configure_remote(abs_path, http_url)
    ok_fetch, fetch_out, code, err_f = GitSyncEngine._run_git_forensic(abs_path, ["fetch", GitSyncEngine.REMOTE_NAME, refspec])
    if not ok_fetch:
        ok_fetch, fetch_out, code, err_f = GitSyncEngine._run_git_forensic(abs_path, ["fetch", GitSyncEngine.REMOTE_NAME, target_branch])
        if not ok_fetch:
            click.secho(f"  ✖ Falha ao buscar objetos do Host: {err_f}", fg="red")
            return
    ok_diff, diff_out, _, _ = GitSyncEngine._run_git_forensic(abs_path, ["diff", "--name-status", f"HEAD..FETCH_HEAD"])
    files_mod, files_new, files_del = [], [], []
    if ok_diff and diff_out:
        for line in diff_out.splitlines():
            parts = line.split('\t', 1)
            if len(parts) == 2:
                st, fp = parts
                if st.startswith('M'): files_mod.append(fp)
                elif st.startswith('A'): files_new.append(fp)
                elif st.startswith('D'): files_del.append(fp)
    total_changes = len(files_mod) + len(files_new) + len(files_del)
    click.secho("\n  📋 [RELATÓRIO FORENSE DE ARQUIVOS (W5)]", fg="cyan", bold=True)
    if total_changes == 0:
        click.secho("  ✔ Nenhuma diferença detectada. Seu repositório já está idêntico ao Host.", fg="green")
    else:
        click.echo(f"  Total de Alterações: {total_changes} arquivo(s)")
        if files_mod:
            click.secho(f"    📝 Modificados ({len(files_mod)}):", fg="yellow")
            for f in files_mod[:10]: click.echo(f"       ↳ {f}")
            if len(files_mod) > 10: click.echo(f"       ... e mais {len(files_mod)-10} arquivo(s)")
        if files_new:
            click.secho(f"    ✨ Novos ({len(files_new)}):", fg="green")
            for f in files_new[:10]: click.echo(f"       ↳ {f}")
            if len(files_new) > 10: click.echo(f"       ... e mais {len(files_new)-10} arquivo(s)")
        if files_del:
            click.secho(f"    🗑️  Deletados ({len(files_del)}):", fg="red")
            for f in files_del[:5]: click.echo(f"       ↳ {f}")
    click.secho("════════════════════════════════════════════════════════════\n", fg="cyan")
    if is_dry_run:
        if total_changes > 0:
            click.secho("💡 Para aplicar as alterações acima com segurança no seu projeto, execute:", fg="yellow", bold=True)
            click.secho(f"   doxoade lan-git pull --live --apply\n", fg="cyan", bold=True)
        return
    click.secho("💾 [BACKUP AUTOMÁTICO] Criando âncora 'dox-safety-backup' antes da aplicação...", fg="yellow")
    GitSyncEngine._run_git_forensic(abs_path, ["branch", "-f", "dox-safety-backup", "HEAD"])
    ok_reset, _, code_r, err_r = GitSyncEngine._run_git_forensic(abs_path, ["reset", "--hard", "FETCH_HEAD"])
    if ok_reset:
        click.secho(f"✔ [100% SINCRONIZADO] {total_changes} arquivo(s) aplicados com sucesso!", fg="green", bold=True)
        click.secho("  (Reversibilidade garantida: 'git reset --hard dox-safety-backup' para desfazer).\n", fg="white")
    else:
        click.secho(f"✖ Falha ao aplicar sincronização: {err_r}", fg="red")
    ok_b, curr_branch, _, _ = GitSyncEngine._run_git_forensic(abs_path, ["branch", "--show-current"])
    original_branch = curr_branch.strip() if ok_b and curr_branch.strip() else "main"
    click.echo(f"Sincronizando com '{manifest.hostname}' ({manifest.ip})...")
    click.echo(f"  [RAMIFICAÇÃO] Branch de trabalho ativo: '{original_branch}'")
    ok_fetch, fetch_msg = GitSyncEngine.pull_from_peer(
        abs_path, target_manifest, force=force, autostash=autostash, live=live
    )
    if not ok_fetch:
        click.secho(f"\n✖ [FALHA FORENSE NA TRANSMISSÃO]\n{fetch_msg}", fg="red", bold=True)
        GitSyncEngine._run_git_forensic(abs_path, ["checkout", original_branch])
        return
    if not live:
        GitSyncEngine._run_git_forensic(abs_path, ["checkout", original_branch])
        click.secho(f"\n✔ [SUCESSO] {fetch_msg}", fg="green", bold=True)
        click.secho(f"  ✔ [BRANCH] Você está no branch original: '{original_branch}'.", fg="green")
        return
    sync_branch = "dox-live-sync"
    remote_ref = f"{GitSyncEngine.REMOTE_NAME}/dox-live"
    click.secho("\n  [LIVE] Recebendo rascunho em memória...", fg="yellow")
    ok_br, _, _, err_br = GitSyncEngine._run_git_forensic(abs_path, ["branch", "-f", sync_branch, remote_ref])
    if not ok_br:
        click.secho(f"  ✖ [FALHA] Não foi possível atualizar '{sync_branch}': {err_br}", fg="red")
        return
    GitSyncEngine._run_git_forensic(abs_path, ["checkout", original_branch])
    if force:
        click.secho(f"  ⚡ [--FORCE ATIVO] Espelhando estado exato do Host em '{original_branch}'...", fg="yellow", bold=True)
        ok_reset, reset_out, _, reset_err = GitSyncEngine._run_git_forensic(abs_path, ["reset", "--hard", sync_branch])
        if ok_reset:
            click.secho(f"  ✔ [SUCESSO] Workspace espelhado com o Host com sucesso ({original_branch} @ {sync_branch}).", fg="green", bold=True)
        else:
            click.secho(f"  ✖ [FALHA NO RESET] {reset_err}", fg="red")
        return
    click.secho(f"  [INFO] Incorporando alterações recebidas em '{original_branch}'...", fg="cyan")
    ok_merge, out_merge, _, err_merge = GitSyncEngine._run_git_forensic(
        abs_path, ["merge", sync_branch, "--no-edit", "--no-ff"]
    )
    if ok_merge:
        click.secho(f"  ✔ [SUCESSO] Alterações do Host incorporadas com sucesso em '{original_branch}'.", fg="green")
    else:
        click.secho("\n  ⚠ [DIVERGÊNCIA OU ARQUIVOS LOCAIS PENDENTES]", fg="yellow", bold=True)
        click.secho(f"  Não foi possível mesclar automaticamente em '{original_branch}'.", fg="white")
        git_dir = os.path.join(abs_path, ".git")
        if os.path.exists(os.path.join(git_dir, "MERGE_HEAD")):
            GitSyncEngine._run_git_forensic(abs_path, ["merge", "--abort"])
        click.secho(f"  ✔ Branch '{original_branch}' mantido seguro.", fg="green")
        click.secho("\n  💡 Para sobrepor alterações locais e forçar o estado do Host:", fg="yellow")
        click.secho(f"     doxoade lan-git pull --live --force\n", fg="cyan", bold=True)
    return
@lan_git_cli.command(name="repair")
@click.argument("repo_path", default=".", type=click.Path(exists=True))
def cmd_repair(repo_path: str):
    abs_path = os.path.abspath(repo_path)
    click.secho("============================================================", fg="cyan")
    click.secho("          DOXOADE LAN GIT - AUTO-REPARO DE REPOSITÓRIO", fg="green", bold=True)
    click.secho("============================================================", fg="cyan")
    git_dir = os.path.join(abs_path, ".git")
    if os.path.exists(os.path.join(git_dir, "MERGE_HEAD")):
        click.secho("  ⚠ Merge pendente detectado. Abortando com segurança...", fg="yellow")
        GitSyncEngine._run_git_forensic(abs_path, ["merge", "--abort"])
        click.secho("  ✔ Merge pendente cancelado.", fg="green")
    GitSyncEngine._run_git_forensic(abs_path, ["reset", "HEAD", "*pty_status.json*", "*--userdir~*"])
    ok_b, curr_b, _, _ = GitSyncEngine._run_git_forensic(abs_path, ["branch", "--show-current"])
    current_branch = curr_b.strip() if ok_b else ""
    if current_branch in ("dox-live", "dox-live-sync"):
        click.secho(f"  ⚠ Repositório está na branch temporária '{current_branch}'. Retornando ao 'main'...", fg="yellow")
        GitSyncEngine._run_git_forensic(abs_path, ["checkout", "main"])
    ok_st, status_out, _, _ = GitSyncEngine._run_git_forensic(abs_path, ["status", "--short"])
    if not status_out.strip():
        click.secho("\n✔ [100% RECUPERADO] Árvore de trabalho limpa e sincronizável.", fg="green", bold=True)
    else:
        click.secho(f"\nℹ Arquivos modificados remanescentes:\n{status_out}", fg="cyan")
    click.secho("============================================================", fg="cyan")
@lan_git_cli.command(name="doctor")
@click.option("--fix", is_flag=True, help="Aplica regras de Firewall automaticamente via elevação UAC honesta.")
def cmd_doctor(fix: bool):
    click.secho("============================================================", fg="cyan")
    click.secho("          DIAGNÓSTICO DE REDE E FIREWALL LAN GIT", fg="green", bold=True)
    click.secho("============================================================", fg="cyan")
    git_bin = shutil.which("git")
    if git_bin:
        try:
            res = subprocess.run(["git", "--version"], capture_output=True, text=True, check=False)
            click.secho(f"[OK] Git detectado no PATH: {res.stdout.strip()}", fg="green")
        except Exception:
            click.secho(f"[OK] Git detectado em: {git_bin}", fg="green")
    else:
        click.secho("[ERRO CRÍTICO] 'git.exe' NÃO FOI ENCONTRADO NO PATH DO WINDOWS.", fg="red", bold=True)
    interfaces = LANInterfaceDetector.get_active_interfaces()
    if interfaces:
        click.secho(f"[OK] {len(interfaces)} interface(s) física(s) detectada(s):", fg="green")
        for iface in interfaces:
            click.echo(f"     - {iface['interface']}: IP {iface['ip']} (Broadcast: {iface['broadcast']})")
    else:
        click.secho("[FALHA] Nenhuma interface de rede física detectada.", fg="red")
    ports_to_test = [
        (54545, "udp", "Discovery Beacon"),
        (9418, "tcp", "Git Daemon Nativo"),
        (8080, "tcp", "Git Smart HTTP"),
        (54546, "tcp", "Git Bundle Stream")
    ]
    has_blocked_ports = False
    click.echo("\nTestando disponibilidade de portas do sistema:")
    for port, proto, desc in ports_to_test:
        ok, err = GitFirewallGuard.test_port_availability(port, proto=proto)
        if ok:
            click.secho(f"  [OK] Porta {port}/{proto.upper()} ({desc}): Disponível", fg="green")
        else:
            has_blocked_ports = True
            click.secho(f"  [BLOQUEIO] Porta {port}/{proto.upper()} ({desc}): {err}", fg="yellow")
    if has_blocked_ports or fix:
        click.secho("\n--- [ELEVAÇÃO HONESTA DE FIREWALL] ---", fg="cyan", bold=True)
        if fix or click.confirm("Deseja aplicar as regras de firewall automaticamente via Windows UAC?", default=True):
            click.echo("Solicitando permissão ao Windows (aceite o pop-up na tela)...")
            if GitFirewallGuard.request_honest_elevation():
                click.secho("✔ Regras de firewall enviadas para aplicação com sucesso!", fg="green")
            else:
                click.secho("✖ Solicitação cancelada pelo usuário ou falha na elevação.", fg="yellow")
    click.secho("============================================================", fg="cyan")
@lan_git_cli.command(name="clone")
@click.argument("arg1", required=False, default=None)
@click.argument("arg2", required=False, default=None)
@click.option("--dest", "-d", default=None, help="Diretório de destino.")
@click.option("--host", default=None, help="IP direto do Host (ex: 192.168.18.52).")
@click.option("--udp-port", default=54545, help="Porta UDP de descoberta.")
@click.option("--http-port", default=8080, help="Porta HTTP quando usando --web.")
@click.option("--web", is_flag=True, help="Clona via Smart HTTP / Web Portal em vez do Git Daemon.")
def cmd_clone(arg1: Optional[str], arg2: Optional[str], dest: Optional[str], host: Optional[str], udp_port: int, http_port: int, web: bool):
    project_query = None
    target_dest = dest
    if arg1 == ".":
        target_dest = "."
        curr_dir_name = os.path.basename(os.path.abspath("."))
        project_query = curr_dir_name
    elif arg1 and arg2 == ".":
        project_query = arg1
        target_dest = "."
    elif arg1:
        project_query = arg1
        if arg2:
            target_dest = arg2
    click.secho("============================================================", fg="cyan")
    click.secho("          DOXOADE LAN GIT - CLONE DINÂMICO", fg="green", bold=True)
    click.secho("============================================================", fg="cyan")
    target_manifest = None
    peers = []
    if host:
        click.echo(f"🔍 Conectando diretamente ao Host {host}...")
        target_manifest = LANDirectScanner.probe_single(host, udp_port=udp_port)
    else:
        click.echo("🔍 Procurando projetos anunciados na rede local...")
        peers = LANBeaconClient.discover_peers(timeout=2.5, udp_port=udp_port)
        if not peers:
            peers = LANDirectScanner.scan_subnet(udp_port=udp_port)
        if peers:
            if project_query:
                clean_target = _fuzzy_clean_name(project_query)
                for p in peers:
                    clean_remote = _fuzzy_clean_name(p.repo_name)
                    if clean_target == clean_remote or clean_target in clean_remote or clean_remote in clean_target:
                        target_manifest = p
                        break
            if not target_manifest and len(peers) == 1:
                target_manifest = peers[0]
                click.echo(f"  ℹ️ Repositório único detectado na rede: '{target_manifest.repo_name}'")
    if not target_manifest and host and web:
        target_ip = host
        repo_name = project_query if project_query else "repo"
    elif not target_manifest:
        click.secho("\n[FALHA] Nenhum repositório correspondente encontrado na LAN.", fg="red")
        if peers:
            click.echo("Repositórios disponíveis na rede:")
            for p in peers:
                click.echo(f"  • {p.repo_name} em {p.hostname} ({p.ip})")
        else:
            click.echo("Dica: No PC com o projeto original, certifique-se de rodar:")
            click.secho("  doxoade lan-git share .   (ou 'doxoade lan-git web --clone .')", fg="yellow")
        return
    else:
        target_ip = target_manifest.ip
        repo_name = target_manifest.repo_name
    final_dest = target_dest if target_dest else repo_name
    abs_dest = os.path.abspath(final_dest)
    if web or (target_manifest and target_manifest.transport == "http"):
        port = target_manifest.port if (target_manifest and target_manifest.transport == "http") else http_port
        clone_url = f"http://{target_ip}:{port}/"
    else:
        port = target_manifest.port if target_manifest else 9418
        clone_url = f"git://{target_ip}:{port}/"
    click.echo(f"\n📦 Clonando '{repo_name}'...")
    click.echo(f"  URL     : {clone_url}")
    click.echo(f"  Destino : {abs_dest}")
    if os.path.exists(abs_dest) and os.listdir(abs_dest):
        if os.path.exists(os.path.join(abs_dest, ".git")):
            click.secho(f"\n[AVISO] A pasta '{abs_dest}' já é um repositório Git.", fg="yellow")
            click.echo("Use 'doxoade lan-git pull' para atualizar as alterações.")
            return
    clone_cmd = ["git", "clone", clone_url, abs_dest]
    try:
        proc = subprocess.run(clone_cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            click.secho(f"\n✖ [FALHA NO CLONE]\n{proc.stderr.strip()}", fg="red", bold=True)
            return
    except Exception as e:
        click.secho(f"\n✖ [ERRO DE EXECUÇÃO]: {e}", fg="red")
        return
    GitSyncEngine._run_git_forensic(abs_dest, ["remote", "remove", GitSyncEngine.REMOTE_NAME])
    GitSyncEngine._run_git_forensic(abs_dest, ["remote", "add", GitSyncEngine.REMOTE_NAME, clone_url])
    click.secho(f"\n✔ [SUCESSO] Projeto '{repo_name}' baixado com sucesso!", fg="green", bold=True)
    click.secho(f"  📁 Localização : {abs_dest}", fg="white")
    click.secho(f"  🔗 Remote ativo: '{GitSyncEngine.REMOTE_NAME}' -> {clone_url}", fg="cyan")
    click.echo("\nPróximos passos:")
    if final_dest != ".":
        click.echo(f"  cd \"{final_dest}\"")
    click.echo("  doxoade lan-git pull")
@lan_git_cli.group(name="note")
def note_group():
    pass
@note_group.command(name="service")
@click.option("--password", default=None, help="Chave de pareamento segura.")
@click.option("--foreground", "-f", is_flag=True, help="Executa preso ao terminal para depuração com logs na tela.")
def cmd_note_service(password: Optional[str], foreground: bool):
    from doxoade.commands.lan_git.note_mesh.mesh_engine import NoteMeshEngine
    if NoteMeshEngine.is_service_running():
        click.secho("✔ [DOXNOTE MESH] O serviço já está ativo e operando em segundo plano.", fg="green")
        return
    if foreground:
        engine = NoteMeshEngine(password=password)
        engine.start()
        return
    py_exe = Path(sys.executable)
    pyw_exe = py_exe.with_name("pythonw.exe")
    target_py = str(pyw_exe if pyw_exe.exists() else py_exe)
    cmd = [target_py, "-m", "doxoade", "lan-git", "note", "service", "-f"]
    if password:
        cmd.extend(["--password", password])
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.CREATE_NO_WINDOW | 0x00000008  
    proc = subprocess.Popen(
        cmd,
        creationflags=flags,
        close_fds=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        cwd=str(Path.cwd()),  
    )
    click.secho(f"🚀 [DOXNOTE MESH] Serviço ativo em segundo plano (PID: {proc.pid}) — Zero Janelas.", fg="green", bold=True)
@note_group.command(name="stop")
def cmd_note_stop():
    home = Path.home()
    pid_file = home / ".doxoade" / "mesh_daemon.pid"
    stopped = False
    if pid_file.exists():
        try:
            pid = int(pid_file.read_text().strip())
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
            else:
                subprocess.run(["kill", "-9", str(pid)], capture_output=True)
            pid_file.unlink(missing_ok=True)
            stopped = True
        except Exception:
            pass
    if stopped:
        click.secho("✔ [DOXNOTE MESH] Serviço finalizado com sucesso.", fg="green")
    else:
        click.secho("ℹ Nenhum serviço em execução para finalizar.", fg="yellow")
@note_group.command(name="status")
def cmd_note_status():
    home = Path.home()
    doxoade_dir = home / ".doxoade"
    state_file = doxoade_dir / "mesh_state.json"
    log_file = doxoade_dir / "mesh.log"
    click.secho("============================================================", fg="cyan")
    click.secho("          DIAGNÓSTICO DA MALHA DOXNOTE MESH", fg="green", bold=True)
    click.secho("============================================================", fg="cyan")
    if not state_file.exists():
        click.secho("  Status Geral  : OFFLINE (Serviço não inicializado)", fg="red")
        click.secho("============================================================", fg="cyan")
        return
    try:
        state = json.loads(state_file.read_text(encoding="utf-8"))
        status = state.get("status", "unknown").upper()
        status_color = "green" if status == "CONNECTED" else "yellow"
        click.echo(f"  Status Geral  : {click.style(status, fg=status_color, bold=True)}")
        click.echo(f"  Dispositivo   : {state.get('hostname')} ({state.get('local_ip')})")
        click.echo(f"  Par Conectado : {state.get('peer_name')} ({state.get('peer_ip')})")
        click.echo(f"  Último Sync   : {state.get('last_sync')}")
    except Exception as e:
        click.secho(f"  Erro ao ler estado: {e}", fg="red")
    if log_file.exists():
        click.secho("\n📋 ÚLTIMOS EVENTOS REGISTRADOS:", fg="magenta", bold=True)
        try:
            lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()
            for l in lines[-6:]:
                click.echo(f"  {click.style('↳', fg='yellow')} {l}")
        except Exception:
            pass
    click.secho("============================================================\n", fg="cyan")
@note_group.command(name="open")
def cmd_note_open():
    from pathlib import Path
    p = Path.home() / ".doxoade" / "shared_notes.md"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("
    try:
        from doxoade.commands.lite_xl_systems.engine_lite_xl import LiteXLEngine
        if LiteXLEngine.is_process_alive():
            ok, msg = LiteXLEngine.send_to_running_instance(str(p))
            if ok:
                click.secho(f"✔ [DOXNOTE] Aberto no Lite XL: {p.name}", fg="green")
                return
    except Exception:
        pass
    if os.name == "nt":
        try:
            os.startfile(str(p))
            click.secho(f"✔ [DOXNOTE] Aberto no editor padrão: {p.name}", fg="green")
            return
        except Exception:
            pass
    if os.name == "nt":
        subprocess.Popen(["notepad.exe", str(p)])
        click.secho(f"✔ [DOXNOTE] Aberto no Bloco de Notas: {p.name}", fg="green")
    else:
        os.system(f'xdg-open "{p}"')
@note_group.command(name="doctor")
def cmd_note_doctor():
    from doxoade.commands.lan_git.note_mesh.mesh_engine import NoteMeshEngine
    from doxoade.commands.lan_git.note_mesh.mesh_firewall_guard import MeshFirewallGuard
    engine = NoteMeshEngine()
    guard = MeshFirewallGuard()
    click.secho("══════════════════════════════════════════════════════════", fg="cyan")
    click.secho("  🩺 DOXNOTE MESH DOCTOR — Diagnóstico Completo", fg="cyan", bold=True)
    click.secho("══════════════════════════════════════════════════════════", fg="cyan")
    if not engine.peer_ip:
        click.secho("  ⚠ Nenhum peer descoberto. Rode 'doxoade lan-git note service' primeiro.", fg="yellow")
        return
    click.echo(f"  Peer Alvo: {engine.peer_name or 'Desconhecido'} ({engine.peer_ip})")
    click.echo("  Executando testes de conectividade...\n")
    report = guard.run_full_diagnostic(engine.peer_ip)
    for check_name, check_data in report["checks"].items():
        if check_name == "outbound":
            status = "✅" if check_data.get("success") else "❌"
            latency = f" ({check_data.get('latency_ms')}ms)" if check_data.get("success") else f" ({check_data.get('error')})"
            click.echo(f"  {status} Conectividade TCP ({check_data.get('target')}):{latency}")
        elif check_name == "is_admin":
            status = "👑" if check_data else "👤"
            click.echo(f"  {status} Privilégios Atuais: {'Administrador' if check_data else 'Usuário Padrão'}")
    click.secho(f"\n  Veredito: {report['verdict']}", fg="green" if report["verdict"] == "CONNECTIVITY_OK" else "red", bold=True)
    if report["verdict"] == "OUTBOUND_BLOCKED":
        if click.confirm("  Deseja solicitar permissão de firewall agora (UAC - 24h)?"):
            result = guard.request_firewall_permission(ttl_hours=24)
            if result.get("rules_created"):
                click.secho(f"  ✅ Regras criadas! Expiram em: {result['expire_at']}", fg="green")
            else:
                click.secho(f"  ❌ Falha: {result.get('errors')}", fg="red")
    click.secho(f"\n  📁 Logs de Debug em: {guard.debug_dir}", fg="white")
@lan_git_cli.group(name="network")
def network_group():
    pass
@network_group.command(name="status")
def cmd_network_status():
    status = UnifiedFirewallShield.check_rules_status()
    ports = UnifiedFirewallShield.get_ports_summary()
    click.secho("\n════════════════════════════════════════════════════════════", fg="cyan")
    click.secho("       🛡️  STATUS DO FIREWALL E PORTAS (DOXOADE MESH)", fg="green", bold=True)
    click.secho("════════════════════════════════════════════════════════════", fg="cyan")
    click.echo(f"  • Plataforma       : {'Windows (NT)' if status['is_windows'] else 'POSIX/Linux'}")
    click.echo(f"  • Processo Elevado : {'Sim (Admin)' if status['is_admin'] else 'Não (Usuário Padrão)'}")
    click.echo(f"  • Portas TCP Malha : {ports['tcp']}")
    click.echo(f"  • Portas UDP Malha : {ports['udp']}")
    tcp_color = "green" if status["tcp_rule_active"] else "red"
    udp_color = "green" if status["udp_rule_active"] else "red"
    tcp_icon = "✔ ATIVA" if status["tcp_rule_active"] else "✖ BLOQUEADA"
    udp_icon = "✔ ATIVA" if status["udp_rule_active"] else "✖ BLOQUEADA"
    click.echo(f"  • Regra TCP (In)   : {click.style(tcp_icon, fg=tcp_color, bold=True)}")
    click.echo(f"  • Regra UDP (In)   : {click.style(udp_icon, fg=udp_color, bold=True)}")
    click.secho("════════════════════════════════════════════════════════════\n", fg="cyan")
    if not status["tcp_rule_active"] or not status["udp_rule_active"]:
        click.secho("⚠ Portas bloqueadas! Execute: doxoade lan-git network elevate\n", fg="yellow")
@network_group.command(name="elevate")
@click.option("--dry-run", is_flag=True, help="Exibe o script sem aplicá-lo.")
@click.option("--fallback-netsh", is_flag=True, help="Usa netsh.exe em vez de PowerShell.")
@click.option("--remove", is_flag=True, help="Remove as regras de firewall (Reversibilidade).")
def cmd_network_elevate(dry_run: bool, fallback_netsh: bool, remove: bool):
    if remove:
        click.secho("\n🗑️ Removendo regras do Firewall...", fg="yellow")
        ok, msg = UnifiedFirewallShield.remove_firewall_rules(dry_run=dry_run)
    else:
        click.secho("\n🛡️ Provisionando regras do Firewall para a sub-rede...", fg="cyan", bold=True)
        ok, msg = UnifiedFirewallShield.apply_firewall_rules(dry_run=dry_run, fallback_netsh=fallback_netsh)
    if ok:
        click.secho(f"✔ {msg}", fg="green", bold=True)
    else:
        click.secho(f"✖ {msg}", fg="red", bold=True)
if __name__ == "__main__":
    lan_git_cli()
```

### ⚡ [Zeus] `doxoade/commands/lan_git/client_lan_git/git_sync_engine.py`
- **Complexity:** 32 | **Status:** stable
- **Functions:** verify_sync_integrity, _run_git_forensic, _configure_remote, pull_from_peer, _pull_via_standard_remote, _pull_via_bundle

```python
import os
import sys
import shutil
import subprocess
import traceback
import tempfile
from urllib.parse import quote
from typing import Tuple, Optional
import click
from doxoade.commands.lan_git.discovery_lan_git.manifest_lan_git import GitManifest
from doxoade.commands.lan_git.client_lan_git.lan_git_comparator import LANComparator, SyncStatus
from doxoade.commands.lan_git.transport_lan_git.git_bundle_stream import GitBundleClient
class GitSyncEngine:
    REMOTE_NAME = "lan-peer"
    @classmethod
    def verify_sync_integrity(cls, repo_path: str, remote_manifest: GitManifest) -> bool:
        ok, local_tree = cls._run_git_forensic(repo_path, ["rev-parse", "HEAD^{tree}"])
        if not ok or not local_tree:
            click.secho("  ⚠ [AUDIT] Não foi possível obter o Tree Hash local.", fg="yellow")
            return False
        local_tree_hash = local_tree.strip()
        remote_tree_hash = remote_manifest.tree_hash.strip()
        click.secho("\n--- [AUDITORIA CRIPTOGRÁFICA DE SINCRONIZAÇÃO] ---", fg="cyan", bold=True)
        click.echo(f"  Host Tree Hash   : {remote_tree_hash or 'N/A'}")
        click.echo(f"  Local Tree Hash  : {local_tree_hash}")
        if remote_tree_hash and local_tree_hash == remote_tree_hash:
            click.secho("  ✔ [INTEGRIDADE CONFIRMADA] O cliente está 100% espelhado com o Host.", fg="green", bold=True)
            click.secho("--------------------------------------------------\n", fg="cyan")
            return True
        elif not remote_tree_hash:
            click.secho("  ✔ [PULL OK] Sincronização concluída (Host sem hash de auditoria).", fg="green")
            click.secho("--------------------------------------------------\n", fg="cyan")
            return True
        else:
            click.secho("  ✖ [DIVERGÊNCIA DETECTADA] Os arquivos entre Host e Cliente não coincidem.", fg="red", bold=True)
            click.secho("--------------------------------------------------\n", fg="cyan")
            return False
    @classmethod
    def _run_git_forensic(cls, repo_path: str, args: list) -> Tuple[bool, str, int, str]:
        git_bin = shutil.which("git")
        if not git_bin:
            err_msg = "[CRÍTICO] Executável 'git.exe' não encontrado no PATH do Windows."
            click.secho(f"\n{err_msg}\n", fg="red", bold=True)
            return False, "", -1, err_msg
        full_cmd = ["git", "-C", repo_path] + args
        cmd_str = f"git -C \"{repo_path}\" " + " ".join(args)
        click.secho(f"  [GIT-EXEC] {cmd_str}", fg="cyan")
        sys.stdout.flush()
        try:
            res = subprocess.run(
                full_cmd,
                capture_output=True,
                text=True,
                timeout=30,
                check=False
            )
            stdout = res.stdout.strip()
            stderr = res.stderr.strip()
            if res.returncode == 0:
                click.secho(f"  ✔ [GIT-OK] (Exit {res.returncode})", fg="green")
                return True, stdout, res.returncode, stderr
            else:
                click.secho(f"  ✖ [GIT-FAIL] Exit Code: {res.returncode}", fg="yellow")
                if stderr:
                    click.secho(f"    [STDERR] {stderr}", fg="red")
                if stdout:
                    click.secho(f"    [STDOUT] {stdout}", fg="white")
                return False, stdout, res.returncode, stderr
        except Exception as e:
            tb = traceback.format_exc()
            click.secho(f"\n  ✖ [EXCEÇÃO NO SUBPROCESS]\n{tb}", fg="red", bold=True)
            return False, "", -1, str(e)
    @classmethod
    def _configure_remote(cls, repo_path: str, remote_url: str) -> Tuple[bool, str]:
        git_dir = os.path.join(repo_path, ".git")
        if not os.path.exists(git_dir):
            click.secho(f"  [INIT] Repositório .git ausente em '{repo_path}'. Inicializando...", fg="yellow")
            ok, out, code, err = cls._run_git_forensic(repo_path, ["init"])
            if not ok:
                return False, f"Falha no 'git init' (Exit {code}): {err or out}"
        ok, remotes, code, err = cls._run_git_forensic(repo_path, ["remote"])
        if not ok:
            return False, f"Falha ao consultar 'git remote' (Exit {code}): {err or remotes}"
        remote_list = remotes.splitlines() if remotes else []
        if cls.REMOTE_NAME in remote_list:
            click.secho(f"  [REMOTE] Atualizando URL do remote '{cls.REMOTE_NAME}' -> {remote_url}", fg="cyan")
            ok, out, code, err = cls._run_git_forensic(repo_path, ["remote", "set-url", cls.REMOTE_NAME, remote_url])
        else:
            click.secho(f"  [REMOTE] Adicionando novo remote '{cls.REMOTE_NAME}' -> {remote_url}", fg="cyan")
            ok, out, code, err = cls._run_git_forensic(repo_path, ["remote", "add", cls.REMOTE_NAME, remote_url])
        if not ok:
            return False, f"Falha ao vincular remote '{cls.REMOTE_NAME}' (Exit {code}): {err or out}"
        return True, "Remote configurado com sucesso."
    @classmethod
    def pull_from_peer(cls, repo_path: str, manifest: GitManifest, force: bool = False, autostash: bool = False, live: bool = False) -> Tuple[bool, str]:
        repo_path = os.path.abspath(repo_path)
        target_branch = "dox-live" if (live or manifest.is_live or manifest.branch == "dox-live") else manifest.branch
        click.secho("\n--- [DIAGNÓSTICO FORENSE DE SINCRONIZAÇÃO] ---", fg="cyan", bold=True)
        click.echo(f"  Diretório Alvo : {repo_path}")
        click.echo(f"  Host Remoto    : {manifest.hostname} ({manifest.ip}:{manifest.port})")
        click.echo(f"  Transporte     : {manifest.transport.upper()}")
        click.echo(f"  Alvo de Sinc   : {target_branch} @ {manifest.short_commit}")
        click.echo(f"  Mensagem       : {manifest.commit_message}")
        if live or manifest.is_live:
            click.secho("  Modo Live      : ATIVO (Espelhamento Direto de Rascunho)", fg="magenta", bold=True)
        click.secho("----------------------------------------------\n", fg="cyan")
        bypass_safety = force or live or manifest.is_live
        status, msg = LANComparator.evaluate_sync(repo_path, manifest, force=bypass_safety)
        click.echo(f"[STATUS AVALIADO] {status.value.upper()}: {msg}")
        if status == SyncStatus.DIRTY_LOCAL and not bypass_safety and not autostash:
            return False, f"[SEGURANÇA] {msg} Use '--force' ou '--live' para espelhar."
        if status == SyncStatus.UP_TO_DATE and not bypass_safety:
            return True, f"[SINCRONIZADO] {msg}"
        ok_head, _, _, _ = cls._run_git_forensic(repo_path, ["rev-parse", "HEAD"])
        has_no_head = not ok_head
        encoded_repo_name = quote(manifest.repo_name)
        http_url = f"http://{manifest.ip}:8080/{encoded_repo_name}"
        ok, result_msg = cls._pull_via_standard_remote(repo_path, http_url, target_branch, has_no_head=has_no_head, force=bypass_safety, autostash=autostash)
        if ok:
            return True, result_msg
        click.secho("\n[CONTINGÊNCIA] Tentando porta do Git Daemon (9418)...", fg="yellow", bold=True)
        daemon_url = f"git://{manifest.ip}:{manifest.port}/{manifest.repo_name}"
        return cls._pull_via_standard_remote(repo_path, daemon_url, target_branch, has_no_head=has_no_head, force=bypass_safety, autostash=autostash)
    @classmethod
    def _pull_via_standard_remote(cls, repo_path: str, remote_url: str, branch: str, has_no_head: bool = False, force: bool = False, autostash: bool = False) -> Tuple[bool, str]:
        ok, err = cls._configure_remote(repo_path, remote_url)
        if not ok:
            return False, err
        stashed = False
        if autostash and not has_no_head:
            click.secho("\n[STASH] Guardando alterações de pesquisa locais...", fg="yellow")
            ok_stash, out_stash, _, _ = cls._run_git_forensic(repo_path, ["stash", "push", "-m", "lan_git_autostash"])
            stashed = ("No local changes to save" not in out_stash)
        click.secho(f"\n[FETCH] Puxando objetos do branch '{branch}' via LAN ({remote_url})...", fg="cyan")
        ok, fetch_out, code, fetch_err = cls._run_git_forensic(repo_path, ["fetch", cls.REMOTE_NAME, branch])
        if not ok:
            return False, f"Falha no 'git fetch' (Exit {code}): {fetch_err or fetch_out}"
        ok_cb, cb_out, _, _ = cls._run_git_forensic(repo_path, ["branch", "--show-current"])
        current_branch = cb_out.strip() if ok_cb else ""
        if has_no_head:
            click.secho(f"\n[APLICAÇÃO] Repositório inicializado. Espelhando ({cls.REMOTE_NAME}/{branch})...", fg="green", bold=True)
            ok, reset_out, code, reset_err = cls._run_git_forensic(repo_path, ["reset", "--hard", f"{cls.REMOTE_NAME}/{branch}"])
            if not ok:
                return False, f"Falha no Reset Hard inicial (Exit {code}): {reset_err or reset_out}"
            return True, f"Repositório espelhado com sucesso com o Host ({branch})."
        if branch == "dox-live":
            if current_branch == "dox-live" or force:
                click.secho(f"\n[APLICAÇÃO] Espelhando rascunho do Host no branch '{current_branch}' ({cls.REMOTE_NAME}/{branch})...", fg="green", bold=True)
                ok, reset_out, code, reset_err = cls._run_git_forensic(repo_path, ["reset", "--hard", f"{cls.REMOTE_NAME}/{branch}"])
                if not ok:
                    return False, f"Falha no Reset Hard do Live Mirror: {reset_err or reset_out}"
                return True, f"Workspace atualizado com sucesso com o rascunho do Host ({current_branch} @ {branch})."
            else:
                return True, f"Rascunho de rede recebido em '{cls.REMOTE_NAME}/dox-live'. Seu branch ativo '{current_branch}' permanece protegido (use '--force' para sobrepor)."
        if force:
            click.secho(f"\n[FORCE] Forçando sincronização ({cls.REMOTE_NAME}/{branch})...", fg="yellow", bold=True)
            ok, reset_out, code, reset_err = cls._run_git_forensic(repo_path, ["reset", "--hard", f"{cls.REMOTE_NAME}/{branch}"])
            if not ok:
                return False, f"Falha no Reset Hard (Exit {code}): {reset_err or reset_out}"
            return True, f"Repositório forçado para {cls.REMOTE_NAME}/{branch}."
        click.secho(f"\n[MERGE] Aplicando Fast-Forward para '{cls.REMOTE_NAME}/{branch}'...", fg="cyan")
        ok, merge_out, code, merge_err = cls._run_git_forensic(repo_path, ["merge", "--ff-only", f"{cls.REMOTE_NAME}/{branch}"])
        if not ok:
            return False, f"Falha no Fast-Forward (Exit {code}): {merge_err or merge_out}"
        if stashed:
            click.secho("\n[STASH-POP] Restaurando alterações de pesquisa locais...", fg="yellow")
            cls._run_git_forensic(repo_path, ["stash", "pop"])
        return True, f"Repositório atualizado com sucesso via LAN: {merge_out}"
    @classmethod
    def _pull_via_bundle(cls, repo_path: str, host_ip: str, port: int, branch: str) -> Tuple[bool, str]:
        with tempfile.NamedTemporaryFile(suffix=".bundle", delete=False) as tmp:
            tmp_bundle_file = tmp.name
        try:
            ok, err = GitBundleClient.receive_bundle(host_ip, port, tmp_bundle_file)
            if not ok:
                return False, f"Falha no download do bundle: {err}"
            ok, out, code, fetch_err = cls._run_git_forensic(repo_path, ["fetch", tmp_bundle_file, f"{branch}:{branch}"])
            if not ok:
                ok, out, code, merge_err = cls._run_git_forensic(repo_path, ["pull", "--ff-only", tmp_bundle_file, branch])
                if not ok:
                    return False, f"Falha ao aplicar commits do bundle (Exit {code}): {fetch_err or merge_err}"
            return True, "Repositório atualizado com sucesso a partir de Git Bundle validado por SHA-256."
        finally:
            if os.path.exists(tmp_bundle_file):
                try:
                    os.remove(tmp_bundle_file)
                except Exception:
                    pass
```

### ⚡ [Zeus] `doxoade/commands/lan_git/client_lan_git/lan_git_comparator.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** _run_git, check_local_dirty, commit_exists_locally, evaluate_sync

```python
import os
import subprocess
from enum import Enum
from typing import Tuple, Optional
from doxoade.commands.lan_git.discovery_lan_git.manifest_lan_git import GitManifest
class SyncStatus(Enum):
    UNINITIALIZED = "uninitialized"    
    UP_TO_DATE = "up_to_date"          
    CAN_FAST_FORWARD = "fast_forward"  
    DIVERGED = "diverged"              
    LOCAL_AHEAD = "local_ahead"        
    DIRTY_LOCAL = "dirty_local"        
    UNKNOWN = "unknown"
class LANComparator:
    @staticmethod
    def _run_git(repo_path: str, args: list) -> Tuple[bool, str]:
        try:
            res = subprocess.run(
                ["git", "-C", repo_path] + args,
                capture_output=True,
                text=True,
                timeout=5,
                check=False
            )
            return (res.returncode == 0), res.stdout.strip()
        except Exception as e:
            return False, str(e)
    @classmethod
    def check_local_dirty(cls, repo_path: str) -> bool:
        ok, out = cls._run_git(repo_path, ["status", "--porcelain"])
        if not ok or not out.strip():
            return False
        for line in out.splitlines():
            status_code = line[:2].strip()
            if status_code and status_code != "??":
                return True
        return False
    @classmethod
    def commit_exists_locally(cls, repo_path: str, commit_hash: str) -> bool:
        ok, _ = cls._run_git(repo_path, ["cat-file", "-e", f"{commit_hash}^{{commit}}"])
        return ok
    @classmethod
    def evaluate_sync(cls, repo_path: str, remote_manifest: GitManifest, force: bool = False) -> Tuple[SyncStatus, str]:
        git_dir = os.path.join(repo_path, ".git")
        if not os.path.exists(git_dir):
            return SyncStatus.UNINITIALIZED, "Repositório local não inicializado. Inicializando Git via LAN..."
        if not force and cls.check_local_dirty(repo_path):
            return SyncStatus.DIRTY_LOCAL, "Repositório local possui arquivos rastreados modificados."
        ok, local_head = cls._run_git(repo_path, ["rev-parse", "HEAD"])
        if not ok:
            return SyncStatus.CAN_FAST_FORWARD, "Repositório sem commits locais. Sincronizando com o Host..."
        if local_head == remote_manifest.head_commit:
            return SyncStatus.UP_TO_DATE, "O repositório local já está perfeitamente sincronizado com o peer."
        if cls.commit_exists_locally(repo_path, remote_manifest.head_commit):
            ok, _ = cls._run_git(repo_path, ["merge-base", "--is-ancestor", remote_manifest.head_commit, "HEAD"])
            if ok:
                return SyncStatus.LOCAL_AHEAD, "O repositório local possui commits mais recentes que o peer remoto."
        return SyncStatus.CAN_FAST_FORWARD, f"Atualização disponível: [{remote_manifest.short_commit}] {remote_manifest.commit_message}"
```

### ⚡ [Zeus] `doxoade/commands/lan_git/discovery_lan_git/beacon_lan_git.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** __init__, start, update_manifest, stop, discover_peers

```python
import socket
import select
import time
from typing import List, Optional, Callable
import click
from doxoade.commands.lan_git.discovery_lan_git.manifest_lan_git import (
    GitManifest, DOX_MAGIC_HEADER
)
from doxoade.commands.lan_git.network_lan_git.interfaces_lan_git import LANInterfaceDetector
from doxoade.commands.lan_git.network_lan_git.git_firewall_guard import GitFirewallGuard
PING_PAYLOAD = f"PING_{DOX_MAGIC_HEADER}".encode("utf-8")
class LANBeaconHost:
    def __init__(self, manifest: GitManifest, udp_port: int = 54545):
        self.manifest = manifest
        self.udp_port = udp_port
        self.guard = GitFirewallGuard()
        self.running = False
        self._sock: Optional[socket.socket] = None
        self._seen_pings: dict = {}  
    def start(self, stop_callback: Optional[Callable[[], bool]] = None):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("0.0.0.0", self.udp_port))
        self._sock.setblocking(False)
        self.running = True
        while self.running:
            if stop_callback and stop_callback():
                break
            ready = select.select([self._sock], [], [], 0.5)
            if ready[0]:
                try:
                    data, addr = self._sock.recvfrom(2048)
                    client_ip, client_port = addr
                    if not self.guard.check_rate_limit(client_ip):
                        continue
                    if data == PING_PAYLOAD:
                        response_bytes = self.manifest.to_bytes()
                        self._sock.sendto(response_bytes, addr)
                        now = time.time()
                        if client_ip not in self._seen_pings or now - self._seen_pings[client_ip] > 4.0:
                            self._seen_pings[client_ip] = now
                            timestamp_str = time.strftime("%H:%M:%S")
                            from doxoade.commands.lan_git.transport_lan_git.git_http_server import identify_peer_device
                            device_label = identify_peer_device(client_ip)
                            click.secho(f"  [{timestamp_str}] [DISCOVERY] {device_label} localizou este repositório via UDP.", fg="cyan")
                except Exception:
                    continue
        self.stop()
    def update_manifest(self, new_manifest: GitManifest):
        self.manifest = new_manifest
    def stop(self):
        self.running = False
        if self._sock:
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None
class LANBeaconClient:
    @classmethod
    def discover_peers(cls, timeout: float = 2.0, udp_port: int = 54545) -> List[GitManifest]:
        interfaces = LANInterfaceDetector.get_active_interfaces()
        if not interfaces:
            return []
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(0.2)
        for iface in interfaces:
            bcast_ip = iface.get("broadcast", "255.255.255.255")
            try:
                sock.sendto(PING_PAYLOAD, (bcast_ip, udp_port))
            except Exception:
                pass
        try:
            sock.sendto(PING_PAYLOAD, ("255.255.255.255", udp_port))
        except Exception:
            pass
        start_time = time.time()
        discovered: List[GitManifest] = []
        seen_hosts = set()
        while time.time() - start_time < timeout:
            try:
                data, addr = sock.recvfrom(4096)
                manifest = GitManifest.from_bytes(data)
                if manifest:
                    key = (manifest.ip, manifest.port, manifest.repo_name)
                    if key not in seen_hosts:
                        seen_hosts.add(key)
                        discovered.append(manifest)
            except socket.timeout:
                continue
            except Exception:
                break
        sock.close()
        return discovered
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/discovery_lan_git/manifest_lan_git.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** to_json, to_bytes, from_bytes, _run_git, _forge_shadow_commit, extract
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os
import json
import subprocess
import hashlib
import tempfile
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, Tuple, List
DOX_MAGIC_HEADER = "DOX_GIT_SYNC_v1"
_LAST_DIRTY_SIGNATURE: str = ""
_LAST_SHADOW_HASH: str = ""
@dataclass
class GitManifest:
    magic: str
    protocol_version: str
    hostname: str
    ip: str
    port: int
    transport: str
    repo_name: str
    branch: str
    head_commit: str
    short_commit: str
    commit_message: str
    tree_hash: str          
    is_dirty: bool
    is_live: bool
    dirty_count: int
    timestamp: float
    notes_hash: str = ""
    def to_json(self) -> str:
        return json.dumps(asdict(self), separators=(",", ":"))
    def to_bytes(self) -> bytes:
        return self.to_json().encode("utf-8")
    @classmethod
    def from_bytes(cls, data: bytes) -> Optional["GitManifest"]:
        try:
            payload = json.loads(data.decode("utf-8"))
            if payload.get("magic") != DOX_MAGIC_HEADER:
                return None
            return cls(
                magic=payload["magic"],
                protocol_version=payload.get("protocol_version", "1.0"),
                hostname=payload.get("hostname", "Unknown"),
                ip=payload["ip"],
                port=int(payload["port"]),
                transport=payload.get("transport", "git_daemon"),
                repo_name=payload["repo_name"],
                branch=payload["branch"],
                head_commit=payload["head_commit"],
                short_commit=payload["short_commit"],
                commit_message=payload.get("commit_message", ""),
                tree_hash=payload.get("tree_hash", ""),
                is_dirty=bool(payload.get("is_dirty", False)),
                is_live=bool(payload.get("is_live", False)),
                dirty_count=int(payload.get("dirty_count", 0)),
                timestamp=float(payload.get("timestamp", 0.0)),
                notes_hash=payload.get("notes_hash", "")
            )
        except Exception:
            return None
class GitManifestExtractor:
    @staticmethod
    def _run_git(repo_dir: str, args: list, env: Optional[dict] = None) -> Tuple[bool, str]:
        try:
            merged_env = os.environ.copy()
            if env:
                merged_env.update(env)
            res = subprocess.run(
                ["git", "-C", repo_dir] + args,
                capture_output=True,
                text=True,
                timeout=10,
                env=merged_env,
                check=False
            )
            return (res.returncode == 0), res.stdout.strip()
        except Exception as e:
            return False, str(e)
    @classmethod
    def _forge_shadow_commit(cls, repo_path: str, head_commit: str) -> Tuple[str, str]:
        temp_index = os.path.join(repo_path, ".git", "dox_shadow_index")
        env = {"GIT_INDEX_FILE": temp_index}
        try:
            cls._run_git(repo_path, ["read-tree", head_commit], env=env)
            cls._run_git(repo_path, ["add", "-A"], env=env)
            ok, tree_hash = cls._run_git(repo_path, ["write-tree"], env=env)
            if not ok or not tree_hash:
                return head_commit, ""
            msg = "[LIVE-MIRROR] Espelhamento de Rascunho com Arquivos Novos"
            parent_arg = ["-p", head_commit] if head_commit and head_commit != ("0"*40) else []
            ok, commit_hash = cls._run_git(repo_path, ["commit-tree", tree_hash] + parent_arg + ["-m", msg], env=env)
            if ok and commit_hash:
                cls._run_git(repo_path, ["update-ref", "refs/heads/dox-live", commit_hash.strip()])
                return commit_hash.strip(), tree_hash.strip()
        finally:
            if os.path.exists(temp_index):
                try:
                    os.remove(temp_index)
                except Exception:
                    pass
        return head_commit, ""
    @classmethod
    def extract(cls, repo_path: str, host_ip: str, port: int = 9418, transport: str = "git_daemon", live: bool = False) -> Optional[GitManifest]:
        global _LAST_DIRTY_SIGNATURE, _LAST_SHADOW_HASH
        repo_path = os.path.abspath(repo_path)
        if not os.path.exists(os.path.join(repo_path, ".git")) and not repo_path.endswith(".git"):
            return None
        ok, status = cls._run_git(repo_path, ["status", "--porcelain"])
        raw_status = status.strip() if ok else ""
        dirty_lines = raw_status.splitlines() if raw_status else []
        is_dirty = len(dirty_lines) > 0
        ok, head_commit = cls._run_git(repo_path, ["rev-parse", "HEAD"])
        if not ok:
            head_commit = "0" * 40
        ok, branch = cls._run_git(repo_path, ["rev-parse", "--abbrev-ref", "HEAD"])
        if not ok:
            branch = "main"
        commit_msg = ""
        ok, msg = cls._run_git(repo_path, ["log", "-1", "--pretty=%s"])
        if ok:
            commit_msg = msg
        tree_hash = ""
        if live:
            current_sig = hashlib.sha256(f"{head_commit}_{raw_status}".encode("utf-8")).hexdigest()
            if current_sig != _LAST_DIRTY_SIGNATURE or not _LAST_SHADOW_HASH:
                shadow_hash, tree_hash = cls._forge_shadow_commit(repo_path, head_commit)
                _LAST_DIRTY_SIGNATURE = current_sig
                _LAST_SHADOW_HASH = shadow_hash
            else:
                shadow_hash = _LAST_SHADOW_HASH
            target_commit = shadow_hash
            target_branch = "dox-live"
            commit_msg = f"[LIVE-MIRROR] Rascunho com {len(dirty_lines)} arquivo(s) modificado(s)"
        else:
            target_commit = head_commit
            target_branch = branch
            ok, th = cls._run_git(repo_path, ["rev-parse", "HEAD^{tree}"])
            tree_hash = th if ok else ""
        try:
            import socket
            hostname = socket.gethostname()
        except Exception:
            hostname = "DoxoadeHost"
        notes_hash = ""
        notes_file = os.path.join(repo_path, "shared_notes.md")
        if os.path.exists(notes_file):
            try:
                notes_hash = hashlib.sha256(open(notes_file, "rb").read()).hexdigest()
            except Exception:
                pass
        return GitManifest(
            magic=DOX_MAGIC_HEADER,
            protocol_version="1.0",
            hostname=hostname,
            ip=host_ip,
            port=port,
            transport=transport,
            repo_name=os.path.basename(repo_path),
            branch=target_branch,
            head_commit=target_commit,
            short_commit=target_commit[:7],
            commit_message=commit_msg,
            tree_hash=tree_hash,
            is_dirty=is_dirty,
            is_live=live,
            dirty_count=len(dirty_lines),
            timestamp=os.path.getmtime(repo_path),
            notes_hash=notes_hash
        )
```

### ⚡ [Anúbis] `doxoade/commands/lan_git/discovery_lan_git/project_resolver_lan_git.py`
- **Complexity:** 25 | **Status:** stable
- **Functions:** _normalize_name, validate_silo_integrity, resolve_project_path, list_available_projects, _get_git_info

```python
import os
import re
import subprocess
from pathlib import Path
from typing import List, Dict, Optional, Tuple
class ProjectResolver:
    IGNORED_DIRS = {
        "venv", ".venv", "env", "__pycache__", ".git", "build", "dist",
        "node_modules", "AppData", "Local", "Temp", "$Recycle.Bin"
    }
    @staticmethod
    def _normalize_name(name: str) -> str:
        clean = name.lower()
        clean = re.sub(r"^(projeto|project)[-_\s]+", "", clean)
        clean = re.sub(r"[-_\s]+(proj|project|silo)$", "", clean)
        clean = re.sub(r"[-_\s.]+", "", clean)
        return clean.strip()
    @classmethod
    def validate_silo_integrity(cls, repo_path: str) -> Tuple[bool, Optional[str]]:
        if not os.path.exists(repo_path):
            return False, f"Caminho não existe: {repo_path}"
        if not os.path.isdir(repo_path):
            return False, f"O caminho não é um diretório: {repo_path}"
        git_dir = os.path.join(repo_path, ".git")
        if not os.path.isdir(git_dir) and not repo_path.endswith(".git"):
            has_project_file = any(
                os.path.exists(os.path.join(repo_path, f))
                for f in ("pyproject.toml", "requirements.txt", "setup.py", "install_setup.py")
            )
            if not has_project_file:
                return False, f"Diretório '{repo_path}' não é um repositório Git nem um projeto Python reconhecido."
        return True, None
    @classmethod
    def resolve_project_path(cls, project_query: str, start_path: str = ".") -> Tuple[bool, Optional[str], Optional[str]]:
        if not project_query or not project_query.strip():
            abs_start = os.path.abspath(start_path)
            ok, err = cls.validate_silo_integrity(abs_start)
            return ok, abs_start if ok else None, err
        query = project_query.strip()
        if os.path.exists(query) and os.path.isdir(query):
            abs_path = os.path.abspath(query)
            ok, err = cls.validate_silo_integrity(abs_path)
            if ok:
                return True, abs_path, None
        norm_query = cls._normalize_name(query)
        candidates: List[str] = []
        start_dir = Path(os.path.abspath(start_path))
        search_roots = [start_dir]
        curr = start_dir
        for _ in range(4):
            if curr.parent and curr.parent != curr:
                curr = curr.parent
                search_roots.append(curr)
        seen_paths = set()
        for root_dir in search_roots:
            try:
                for item in root_dir.iterdir():
                    if item.is_dir() and item.name not in cls.IGNORED_DIRS:
                        norm_item = cls._normalize_name(item.name)
                        item_str = str(item.resolve())
                        if item_str not in seen_paths:
                            seen_paths.add(item_str)
                            if norm_item == norm_query or norm_query in norm_item:
                                ok, _ = cls.validate_silo_integrity(item_str)
                                if ok:
                                    candidates.append(item_str)
            except Exception:
                continue
        if not candidates:
            return False, None, f"Nenhum Silo/Projeto correspondente a '{project_query}' foi localizado nas pastas do workspace."
        candidates.sort(key=lambda p: (cls._normalize_name(os.path.basename(p)) != norm_query, len(p)))
        chosen_project = candidates[0]
        return True, chosen_project, None
    @classmethod
    def list_available_projects(cls, start_path: str = ".") -> List[Dict[str, str]]:
        start_dir = Path(os.path.abspath(start_path))
        search_roots = [start_dir]
        curr = start_dir
        for _ in range(4):
            if curr.parent and curr.parent != curr:
                curr = curr.parent
                search_roots.append(curr)
        projects = []
        seen_paths = set()
        for root_dir in search_roots:
            try:
                for item in root_dir.iterdir():
                    if item.is_dir() and item.name not in cls.IGNORED_DIRS:
                        item_str = str(item.resolve())
                        if item_str not in seen_paths:
                            seen_paths.add(item_str)
                            git_dir = item / ".git"
                            if git_dir.exists() and git_dir.is_dir():
                                branch, commit = cls._get_git_info(item_str)
                                projects.append({
                                    "name": item.name,
                                    "path": item_str,
                                    "branch": branch,
                                    "commit": commit
                                })
            except Exception:
                continue
        projects.sort(key=lambda x: x["name"].lower())
        return projects
    @staticmethod
    def _get_git_info(repo_path: str) -> Tuple[str, str]:
        branch = "main"
        commit = "0000000"
        try:
            res = subprocess.run(["git", "-C", repo_path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, timeout=3, check=False)
            if res.returncode == 0:
                branch = res.stdout.strip()
            res = subprocess.run(["git", "-C", repo_path, "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=3, check=False)
            if res.returncode == 0:
                commit = res.stdout.strip()
        except Exception:
            pass
        return branch, commit
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/discovery_lan_git/scanner_lan_git.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** _probe_ip, scan_subnet, probe_single

```python
import socket
import ipaddress
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional
from doxoade.commands.lan_git.discovery_lan_git.manifest_lan_git import (
    GitManifest, DOX_MAGIC_HEADER
)
from doxoade.commands.lan_git.discovery_lan_git.beacon_lan_git import PING_PAYLOAD
from doxoade.commands.lan_git.network_lan_git.interfaces_lan_git import LANInterfaceDetector
class LANDirectScanner:
    @staticmethod
    def _probe_ip(ip: str, port: int, timeout: float = 0.3) -> Optional[GitManifest]:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(timeout)
            s.sendto(PING_PAYLOAD, (ip, port))
            data, _ = s.recvfrom(2048)
            s.close()
            return GitManifest.from_bytes(data)
        except Exception:
            return None
    @classmethod
    def scan_subnet(cls, udp_port: int = 54545, max_workers: int = 50) -> List[GitManifest]:
        primary = LANInterfaceDetector.get_primary_interface()
        if not primary:
            return []
        ip = primary["ip"]
        netmask = primary["netmask"]
        try:
            network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
        except Exception:
            return []
        manifests: List[GitManifest] = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(cls._probe_ip, str(target_ip), udp_port): str(target_ip)
                for target_ip in network.hosts()
            }
            for future in as_completed(futures):
                res = future.result()
                if res:
                    manifests.append(res)
        return manifests
    @classmethod
    def probe_single(cls, target_ip: str, udp_port: int = 54545) -> Optional[GitManifest]:
        return cls._probe_ip(target_ip, udp_port, timeout=1.5)
```

### ⚡ [Dionísio] `doxoade/commands/lan_git/native_lan_git/init.py`
- **Complexity:** 0 | **Status:** stable

```python
# doxoade/commands/lan_git/native_lan_git/init.py

```

### ⚡ [Poseidon] `doxoade/commands/lan_git/network_lan_git/git_firewall_guard.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** __init__, is_admin, test_port_availability, generate_firewall_rules, request_honest_elevation, check_rate_limit, reset_ip_block

```python
import os
import sys
import socket
import time
import ctypes
from typing import Tuple, Optional, Dict
class GitFirewallGuard:
    DEFAULT_DISCOVERY_PORT_UDP = 54545
    DEFAULT_GIT_DAEMON_PORT_TCP = 9418
    DEFAULT_HTTP_PORT_TCP = 8080
    DEFAULT_BUNDLE_PORT_TCP = 54546
    def __init__(self):
        self._rate_limits: Dict[str, list] = {}
        self.MAX_ATTEMPTS = 5
        self.WINDOW_SECONDS = 60
    @staticmethod
    def is_admin() -> bool:
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
    @staticmethod
    def test_port_availability(port: int, proto: str = "tcp") -> Tuple[bool, Optional[str]]:
        sock_type = socket.SOCK_STREAM if proto.lower() == "tcp" else socket.SOCK_DGRAM
        s = socket.socket(socket.AF_INET, sock_type)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("0.0.0.0", port))
            s.close()
            return True, None
        except PermissionError:
            return False, f"Permissão negada para bind na porta {port} ({proto.upper()}). Requer elevação de firewall."
        except OSError as e:
            return False, f"Porta {port} ({proto.upper()}) ocupada ou bloqueada: {e}"
    @classmethod
    def generate_firewall_rules(cls) -> Dict[str, str]:
        ports_tcp = f"{cls.DEFAULT_GIT_DAEMON_PORT_TCP},{cls.DEFAULT_HTTP_PORT_TCP},{cls.DEFAULT_BUNDLE_PORT_TCP}"
        port_udp = f"{cls.DEFAULT_DISCOVERY_PORT_UDP}"
        ps_script = (
            f"New-NetFirewallRule -DisplayName 'Doxoade-LAN-Git-TCP' -Direction Inbound "
            f"-LocalPort {ports_tcp} -Protocol TCP -Action Allow -RemoteAddress LocalSubnet -ErrorAction SilentlyContinue; "
            f"New-NetFirewallRule -DisplayName 'Doxoade-LAN-Git-UDP' -Direction Inbound "
            f"-LocalPort {port_udp} -Protocol UDP -Action Allow -RemoteAddress LocalSubnet -ErrorAction SilentlyContinue"
        )
        return {"powershell": ps_script}
    @classmethod
    def request_honest_elevation(cls) -> bool:
        if os.name != "nt":
            return False
        ps_commands = cls.generate_firewall_rules()["powershell"]
        args = f'-NoProfile -ExecutionPolicy Bypass -Command "{ps_commands}"'
        try:
            ret = ctypes.windll.shell32.ShellExecuteW(
                None,
                "runas",
                "powershell.exe",
                args,
                None,
                1  
            )
            return ret > 32
        except Exception:
            return False
    def check_rate_limit(self, client_ip: str) -> bool:
        now = time.time()
        if client_ip not in self._rate_limits:
            self._rate_limits[client_ip] = [now]
            return True
        self._rate_limits[client_ip] = [
            t for t in self._rate_limits[client_ip] if now - t < self.WINDOW_SECONDS
        ]
        if len(self._rate_limits[client_ip]) >= self.MAX_ATTEMPTS:
            return False
        self._rate_limits[client_ip].append(now)
        return True
    def reset_ip_block(self, client_ip: str):
        if client_ip in self._rate_limits:
            del self._rate_limits[client_ip]
```

### ⚡ [Zeus] `doxoade/commands/lan_git/network_lan_git/honest_elevation_lan_git.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** is_admin, execute_powershell_elevated, apply_firewall_rules_with_consent

```python
import os
import sys
import ctypes
import subprocess
from typing import List, Tuple, Optional
import click
class HonestElevation:
    @staticmethod
    def is_admin() -> bool:
        if os.name != "nt":
            return os.geteuid() == 0 if hasattr(os, "geteuid") else True
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
    @classmethod
    def execute_powershell_elevated(cls, ps_command: str) -> bool:
        if os.name != "nt":
            return False
        params = f"-NoProfile -ExecutionPolicy Bypass -Command \"{ps_command}\""
        try:
            ret = ctypes.windll.shell32.ShellExecuteW(
                None,
                "runas",
                "powershell.exe",
                params,
                None,
                1  
            )
            return ret > 32
        except Exception as e:
            click.secho(f"  [ELEVATION-ERR] Falha ao solicitar elevação UAC: {e}", fg="red")
            return False
    @classmethod
    def apply_firewall_rules_with_consent(cls, git_port: int = 9418, udp_port: int = 54545, http_port: int = 8080) -> bool:
        click.secho("\n🛡️ [HONEST ELEVATION] Configuração de Firewall Necessária", fg="cyan", bold=True)
        click.echo("O Windows requer permissão para liberar o tráfego da rede local (LocalSubnet).")
        if not click.confirm(click.style("Deseja abrir o prompt UAC do Windows para aplicar as regras com segurança?", fg="yellow"), default=True):
            click.echo("Operação cancelada pelo usuário.")
            return False
        ps_script = (
            f"New-NetFirewallRule -DisplayName 'Doxoade-LAN-Git-TCP' -Direction Inbound -LocalPort {git_port} -Protocol TCP -Action Allow -RemoteAddress LocalSubnet -ErrorAction SilentlyContinue; "
            f"New-NetFirewallRule -DisplayName 'Doxoade-LAN-Git-HTTP' -Direction Inbound -LocalPort {http_port} -Protocol TCP -Action Allow -RemoteAddress LocalSubnet -ErrorAction SilentlyContinue; "
            f"New-NetFirewallRule -DisplayName 'Doxoade-LAN-Git-UDP' -Direction Inbound -LocalPort {udp_port} -Protocol UDP -Action Allow -RemoteAddress LocalSubnet -ErrorAction SilentlyContinue"
        )
        click.echo("Aguardando confirmação no pop-up do Windows UAC...")
        if cls.execute_powershell_elevated(ps_script):
            click.secho("✔ Regras de Firewall solicitadas com sucesso.", fg="green")
            return True
        else:
            click.secho("✖ A elevação de privilégios foi recusada no UAC.", fg="red")
            return False
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/network_lan_git/interfaces_lan_git.py`
- **Complexity:** 16 | **Status:** stable
- **Functions:** get_active_interfaces, _get_via_psutil, _get_via_win32_api, _get_via_socket_fallback, _is_valid_lan_ip, _calculate_broadcast, get_primary_interface

```python
import socket
import struct
import ipaddress
from typing import List, Dict, Optional, Tuple
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
import ctypes
from ctypes import wintypes
class LANInterfaceDetector:
    VIRTUAL_PREFIXES = (
        "vEthernet", "WSL", "Docker", "VMware", "VirtualBox",
        "Tailscale", "ZeroTier", "Loopback", "Hyper-V", "Npcap"
    )
    @classmethod
    def get_active_interfaces(cls) -> List[Dict[str, str]]:
        interfaces = []
        if HAS_PSUTIL:
            try:
                interfaces = cls._get_via_psutil()
            except Exception:
                interfaces = []
        if not interfaces:
            try:
                interfaces = cls._get_via_win32_api()
            except Exception:
                interfaces = []
        if not interfaces:
            interfaces = cls._get_via_socket_fallback()
        return interfaces
    @classmethod
    def _get_via_psutil(cls) -> List[Dict[str, str]]:
        valid = []
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()
        for iface_name, iface_addrs in addrs.items():
            if iface_name in stats and not stats[iface_name].isup:
                continue
            if any(virt.lower() in iface_name.lower() for virt in cls.VIRTUAL_PREFIXES):
                continue
            for addr in iface_addrs:
                if addr.family == socket.AF_INET:
                    ip = addr.address
                    netmask = addr.netmask or "255.255.255.0"
                    if cls._is_valid_lan_ip(ip):
                        broadcast = cls._calculate_broadcast(ip, netmask)
                        valid.append({
                            "interface": iface_name,
                            "ip": ip,
                            "netmask": netmask,
                            "broadcast": broadcast
                        })
        return valid
    @classmethod
    def _get_via_win32_api(cls) -> List[Dict[str, str]]:
        valid = []
        try:
            iphlpapi = ctypes.windll.iphlpapi
            hostname = socket.gethostname()
            ip_list = socket.gethostbyname_ex(hostname)[2]
            for ip in ip_list:
                if cls._is_valid_lan_ip(ip):
                    broadcast = cls._calculate_broadcast(ip, "255.255.255.0")
                    valid.append({
                        "interface": "Win32_Adapter",
                        "ip": ip,
                        "netmask": "255.255.255.0",
                        "broadcast": broadcast
                    })
        except Exception:
            pass
        return valid
    @classmethod
    def _get_via_socket_fallback(cls) -> List[Dict[str, str]]:
        valid = []
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            primary_ip = s.getsockname()[0]
            s.close()
            if cls._is_valid_lan_ip(primary_ip):
                valid.append({
                    "interface": "Default_Route_Adapter",
                    "ip": primary_ip,
                    "netmask": "255.255.255.0",
                    "broadcast": cls._calculate_broadcast(primary_ip, "255.255.255.0")
                })
        except Exception:
            pass
        return valid
    @staticmethod
    def _is_valid_lan_ip(ip: str) -> bool:
        if ip.startswith("127.") or ip == "0.0.0.0":
            return False
        try:
            ip_obj = ipaddress.IPv4Address(ip)
            return ip_obj.is_private or ip_obj.is_link_local
        except ValueError:
            return False
    @staticmethod
    def _calculate_broadcast(ip: str, netmask: str) -> str:
        try:
            network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
            return str(network.broadcast_address)
        except Exception:
            return "255.255.255.255"
    @classmethod
    def get_primary_interface(cls) -> Optional[Dict[str, str]]:
        interfaces = cls.get_active_interfaces()
        if not interfaces:
            return None
        for iface in interfaces:
            if iface["ip"].startswith("192.168.") or iface["ip"].startswith("10."):
                return iface
        return interfaces[0]
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/network_lan_git/unified_elevation.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** is_admin, get_ports_summary, generate_powershell_script, generate_netsh_commands, check_rules_status, apply_firewall_rules, remove_firewall_rules
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import os
import sys
import time
import ctypes
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
try:
    from doxoade.tools.doxcolors import Fore, Style
except ImportError:
    class Fore:
        GREEN = YELLOW = RED = CYAN = WHITE = MAGENTA = RESET = LIGHTBLACK_EX = ""
    class Style:
        BRIGHT = DIM = RESET_ALL = NORMAL = ""
class UnifiedFirewallShield:
    RULE_NAME_TCP = "Doxoade-Unified-LAN-TCP"
    RULE_NAME_UDP = "Doxoade-Unified-LAN-UDP"
    TCP_PORTS: List[int] = [8080, 9418, 54546, 54548]
    UDP_PORTS: List[int] = [54545, 54547]
    @staticmethod
    def is_admin() -> bool:
        if os.name != "nt":
            return os.geteuid() == 0 if hasattr(os, "geteuid") else True
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
    @classmethod
    def get_ports_summary(cls) -> Dict[str, str]:
        return {
            "tcp": ",".join(map(str, cls.TCP_PORTS)),
            "udp": ",".join(map(str, cls.UDP_PORTS))
        }
    @classmethod
    def generate_powershell_script(cls, action: str = "apply") -> str:
        tcp_ports = ",".join(map(str, cls.TCP_PORTS))
        udp_ports = ",".join(map(str, cls.UDP_PORTS))
        legacy_rules = [
            "Doxoade-LAN-Git-TCP", "Doxoade-LAN-Git-UDP", "Doxoade-LAN-Git-HTTP",
            "DoxNote-Mesh-TCP-In", "DoxNote-Mesh-UDP-In",
            cls.RULE_NAME_TCP, cls.RULE_NAME_UDP
        ]
        quoted_rules = "'" + "','".join(legacy_rules) + "'"
        if action == "remove":
            return f"""
$ErrorActionPreference = 'SilentlyContinue'
$ConfirmPreference = 'None'
$rules = @({quoted_rules})
foreach ($r in $rules) {{
    Remove-NetFirewallRule -DisplayName $r -Confirm:$false -ErrorAction SilentlyContinue | Out-Null
}}
Write-Output 'RULES_REMOVED_OK'
$ErrorActionPreference = 'SilentlyContinue'
$ConfirmPreference = 'None'
$rules = @({quoted_rules})
foreach ($r in $rules) {{
    Remove-NetFirewallRule -DisplayName $r -Confirm:$false -ErrorAction SilentlyContinue | Out-Null
}}
New-NetFirewallRule -DisplayName '{cls.RULE_NAME_TCP}' -Description 'Doxoade Unified Mesh: Git Daemon, Web Portal e DoxNote HTTP' -Direction Inbound -LocalPort {tcp_ports} -Protocol TCP -Action Allow -RemoteAddress LocalSubnet -Profile Any -Confirm:$false | Out-Null
New-NetFirewallRule -DisplayName '{cls.RULE_NAME_UDP}' -Description 'Doxoade Unified Mesh: Discovery Broadcast e Beacon P2P' -Direction Inbound -LocalPort {udp_ports} -Protocol UDP -Action Allow -RemoteAddress LocalSubnet -Profile Any -Confirm:$false | Out-Null
Write-Output 'RULES_APPLIED_OK'
"""
        return ps_script.strip()
    @classmethod
    def generate_netsh_commands(cls, action: str = "apply") -> List[str]:
        tcp_ports = ",".join(map(str, cls.TCP_PORTS))
        udp_ports = ",".join(map(str, cls.UDP_PORTS))
        if action == "remove":
            return [
                f'netsh advfirewall firewall delete rule name="{cls.RULE_NAME_TCP}"',
                f'netsh advfirewall firewall delete rule name="{cls.RULE_NAME_UDP}"'
            ]
        return [
            f'netsh advfirewall firewall delete rule name="{cls.RULE_NAME_TCP}"',
            f'netsh advfirewall firewall delete rule name="{cls.RULE_NAME_UDP}"',
            f'netsh advfirewall firewall add rule name="{cls.RULE_NAME_TCP}" dir=in action=allow protocol=TCP localport={tcp_ports} remoteip=localsubnet profile=any',
            f'netsh advfirewall firewall add rule name="{cls.RULE_NAME_UDP}" dir=in action=allow protocol=UDP localport={udp_ports} remoteip=localsubnet profile=any'
        ]
    @classmethod
    def check_rules_status(cls) -> Dict[str, Any]:
        status = {
            "is_windows": os.name == "nt",
            "is_admin": cls.is_admin(),
            "tcp_rule_active": False,
            "udp_rule_active": False,
            "checked_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        if os.name != "nt":
            status["tcp_rule_active"] = True
            status["udp_rule_active"] = True
            return status
        try:
            res_tcp = subprocess.run(
                f'netsh advfirewall firewall show rule name="{cls.RULE_NAME_TCP}"',
                shell=True, capture_output=True, text=True, timeout=3
            )
            if "Doxoade-Unified-LAN-TCP" in res_tcp.stdout:
                status["tcp_rule_active"] = True
            res_udp = subprocess.run(
                f'netsh advfirewall firewall show rule name="{cls.RULE_NAME_UDP}"',
                shell=True, capture_output=True, text=True, timeout=3
            )
            if "Doxoade-Unified-LAN-UDP" in res_udp.stdout:
                status["udp_rule_active"] = True
            if status["tcp_rule_active"] and status["udp_rule_active"]:
                return status
        except Exception:
            pass
        try:
            cmd = f"Get-NetFirewallRule -DisplayName '{cls.RULE_NAME_TCP}','{cls.RULE_NAME_UDP}' | Select-Object -ExpandProperty DisplayName"
            res = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd],
                capture_output=True, text=True, timeout=4, stdin=subprocess.DEVNULL
            )
            out = res.stdout.strip()
            if cls.RULE_NAME_TCP in out:
                status["tcp_rule_active"] = True
            if cls.RULE_NAME_UDP in out:
                status["udp_rule_active"] = True
        except Exception:
            pass
        return status
    @classmethod
    def apply_firewall_rules(
        cls,
        dry_run: bool = False,
        fallback_netsh: bool = False
    ) -> Tuple[bool, str]:
        if os.name != "nt":
            return True, "Sistemas não-Windows não exigem configuração de NetFirewallRule."
        if dry_run:
            if fallback_netsh:
                cmds = "\n".join(cls.generate_netsh_commands(action="apply"))
                return True, f"[DRY-RUN] Comandos Netsh que seriam executados:\n{cmds}"
            else:
                script = cls.generate_powershell_script(action="apply")
                return True, f"[DRY-RUN] Script PowerShell que seria executado:\n{script}"
        temp_dir = Path(os.environ.get("TEMP", ".")) / ".doxoade_elevation"
        temp_dir.mkdir(parents=True, exist_ok=True)
        if cls.is_admin():
            if fallback_netsh:
                for cmd in cls.generate_netsh_commands(action="apply"):
                    subprocess.run(cmd, shell=True, capture_output=True)
                return True, "Regras de firewall aplicadas com sucesso via Netsh (Admin direto)."
            ps_file = temp_dir / "apply_firewall.ps1"
            ps_file.write_text(cls.generate_powershell_script(action="apply"), encoding="utf-8")
            try:
                res = subprocess.run(
                    ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(ps_file.resolve())],
                    capture_output=True,
                    text=True,
                    stdin=subprocess.DEVNULL,
                    timeout=8
                )
                if "RULES_APPLIED_OK" in res.stdout:
                    return True, "Regras de firewall unificadas aplicadas com sucesso (PowerShell)."
            except subprocess.TimeoutExpired:
                pass
            for cmd in cls.generate_netsh_commands(action="apply"):
                subprocess.run(cmd, shell=True, capture_output=True)
            return True, "Regras de firewall aplicadas via Netsh Fallback (Plano B)."
        if fallback_netsh:
            batch_file = temp_dir / "apply_netsh.bat"
            batch_content = "@echo off\r\n" + "\r\n".join(cls.generate_netsh_commands(action="apply")) + "\r\nexit\r\n"
            batch_file.write_text(batch_content, encoding="utf-8")
            params = f'/c "{batch_file.resolve()}"'
            ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", params, None, 0)
        else:
            ps_file = temp_dir / "apply_firewall.ps1"
            ps_file.write_text(cls.generate_powershell_script(action="apply"), encoding="utf-8")
            params = f'-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "{ps_file.resolve()}"'
            ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", "powershell.exe", params, None, 0)
        if ret > 32:
            time.sleep(1.2)
            return True, "Regras solicitadas via UAC com sucesso. Verifique o status com 'network status'."
        return False, "A elevação de privilégios foi recusada pelo usuário no pop-up do UAC."
    @classmethod
    def remove_firewall_rules(cls, dry_run: bool = False) -> Tuple[bool, str]:
        if os.name != "nt":
            return True, "Ambiente não-Windows."
        if dry_run:
            script = cls.generate_powershell_script(action="remove")
            return True, f"[DRY-RUN] Script de purga:\n{script}"
        temp_dir = Path(os.environ.get("TEMP", ".")) / ".doxoade_elevation"
        temp_dir.mkdir(parents=True, exist_ok=True)
        if cls.is_admin():
            for cmd in cls.generate_netsh_commands(action="remove"):
                subprocess.run(cmd, shell=True, capture_output=True)
            return True, "Regras de firewall Doxoade removidas com sucesso."
        batch_file = temp_dir / "remove_netsh.bat"
        batch_content = "@echo off\r\n" + "\r\n".join(cls.generate_netsh_commands(action="remove")) + "\r\nexit\r\n"
        batch_file.write_text(batch_content, encoding="utf-8")
        params = f'/c "{batch_file.resolve()}"'
        ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", params, None, 0)
        if ret > 32:
            time.sleep(1.0)
            return True, "Remoção solicitada via prompt UAC."
        return False, "Elevação UAC recusada."
```

### ⚡ [Hades] `doxoade/commands/lan_git/note_mesh/mesh_debug_logger.py`
- **Complexity:** 0 | **Status:** stable
- **Functions:** __init__, event, counter

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import time
import threading
from pathlib import Path
from datetime import datetime
from collections import deque
class MeshDebugLogger:
    def __init__(self, max_events: int = 500):
        self.home = Path.home()
        self.doxoade_dir = self.home / ".doxoade"
        self.debug_dir = self.doxoade_dir / "mesh_debug"
        self.debug_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.debug_dir / "mesh_debug.jsonl"
        self._buffer: deque = deque(maxlen=max_events)
        self._lock = threading.Lock()
        self._session_start = time.time()
        self._counters = {"sends_attempted": 0, "sends_ok": 0, "sends_failed": 0, "timeouts": 0}
    def event(self, category: str, msg: str, **data):
        entry = {
            "ts": datetime.now().isoformat(),
            "uptime_s": round(time.time() - self._session_start, 2),
            "category": category, "msg": msg, **data
        }
        with self._lock:
            self._buffer.append(entry)
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception:
            pass
    def counter(self, key: str, delta: int = 1):
        with self._lock:
            self._counters[key] = self._counters.get(key, 0) + delta
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/note_mesh/mesh_engine.py`
- **Complexity:** 55 | **Status:** stable
- **Functions:** log_message, do_GET, do_POST, __init__, _resolve_real_project_root, notes_file, _init_catalog_state, is_service_running, log, _get_local_ip, _load_or_create_key, _calculate_file_hash, _get_current_notes_hash, _load_cached_peer, _update_state_file, _beacon_loop, _fetch_from_peer, _http_server_loop, _file_watcher_loop, start, stop
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import time
import json
import socket
import select
import hashlib
import hmac
import threading
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.parse import urlparse, parse_qs, quote
from typing import Optional, Dict, Any, List
MESH_MAGIC = "DOX_MESH_V5"
UDP_PORT = 54547
TCP_PORT = 54548
class MeshSyncHTTPHandler(BaseHTTPRequestHandler):
    engine: NoteMeshEngine = None
    def log_message(self, format, *args):
        pass
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/sync" and "fetch=" in parsed.query:
            qs = parse_qs(parsed.query)
            rel_path = qs.get("fetch", ["shared_notes.md"])[0]
            clean_rel = rel_path.replace("\\", "/").strip("/")
            self.engine.log(f"📥 [GET] Peer {self.client_address[0]} solicitou: {clean_rel}")
            if clean_rel == "shared_notes.md":
                self.engine.global_notes_file.write_bytes(body)
                self.engine._file_mtimes[str(self.engine.global_notes_file)] = self.engine.global_notes_file.stat().st_mtime
                if self.engine.project_notes_file.exists():
                    self.engine.project_notes_file.write_bytes(body)
                    self.engine._file_mtimes[str(self.engine.project_notes_file)] = self.engine.project_notes_file.stat().st_mtime
                self.engine._file_network_hashes["shared_notes.md"] = new_hash
            else:
                target_file = self.engine.project_notes_dir / Path(clean_rel).name
            if target_file.exists():
                body = target_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                self.engine.log(f"📤 [SERVINDO] {clean_rel} enviado para {self.client_address[0]} ({len(body)} bytes).")
            else:
                self.engine.log(f"⚠️ [GET] Arquivo não encontrado: {clean_rel}")
                self.send_error(404, "Arquivo não encontrado")
        else:
            self.send_error(404)
    def do_POST(self):
        if self.path != "/sync":
            self.send_error(404)
            return
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length <= 0:
                self.send_error(400, "Corpo vazio")
                return
            body = self.rfile.read(content_length)
            received_hmac = self.headers.get("X-Mesh-HMAC", "")
            note_rel_path = self.headers.get("X-Mesh-Path", "shared_notes.md").strip()
            clean_rel = note_rel_path.replace("\\", "/").strip("/")
            if ".." in clean_rel or clean_rel.startswith("/"):
                self.engine.log(f"🚨 [SEGURANÇA] Bloqueada tentativa de Path Traversal: {note_rel_path}")
                self.send_error(403, "Caminho proibido")
                return
            computed_hmac = hmac.new(self.engine.secret_key, body, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(received_hmac, computed_hmac):
                self.send_error(401, "HMAC Invalido")
                return
            new_hash = hashlib.sha256(body).hexdigest()
            if rel_path == "shared_notes.md":
                self.global_notes_file.write_bytes(body)
                self._file_mtimes[str(self.global_notes_file)] = self.global_notes_file.stat().st_mtime
                self._file_sent_hashes["shared_notes.md"] = hashlib.sha256(body).hexdigest()
                if self.project_notes_file != self.global_notes_file and self.project_notes_file.exists():
                    self.project_notes_file.write_bytes(body)
                    self._file_mtimes[str(self.project_notes_file)] = self.project_notes_file.stat().st_mtime
            else:
                target_dest = self.project_notes_dir / Path(rel_path).name
                target_dest.parent.mkdir(parents=True, exist_ok=True)
                target_dest.write_bytes(body)
                self._file_mtimes[str(target_dest)] = target_dest.stat().st_mtime
                self._file_sent_hashes[f"note/{Path(rel_path).name}"] = hashlib.sha256(body).hexdigest()
            self.last_sync_time = time.time()
            self.log(f"✅ [AUTO-PULL OK] {rel_path} atualizado de {peer_ip} ({len(body)} bytes).")
            self._update_state_file("connected")
            if clean_rel == "shared_notes.md":
                self.engine.global_notes_file.write_bytes(body)
                self.engine._file_mtimes[str(self.engine.global_notes_file)] = self.engine.global_notes_file.stat().st_mtime
                self.engine._file_network_hashes["shared_notes.md"] = new_hash
            else:
                target_dest = self.engine.project_notes_dir / Path(clean_rel).name
                target_dest.parent.mkdir(parents=True, exist_ok=True)
                target_dest.write_bytes(body)
                self.engine._file_mtimes[str(target_dest)] = target_dest.stat().st_mtime
                self.engine._file_network_hashes[clean_rel] = new_hash
            self.engine.last_sync_time = time.time()
            self.engine.peer_ip = self.client_address[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"OK")
            self.engine.log(f"📥 [RECEBIDO] {clean_rel} sincronizado de {self.client_address[0]} ({len(body)} bytes).")
            self.engine._update_state_file("connected")
        except Exception as e:
            self.engine.log(f"✖ Erro no processamento do sync HTTP: {e}")
            self.send_error(500)
class NoteMeshEngine:
    def __init__(self, password: Optional[str] = None):
        self.home = Path.home()
        self.doxoade_dir = self.home / ".doxoade"
        self.doxoade_dir.mkdir(parents=True, exist_ok=True)
        self.global_notes_file = self.doxoade_dir / "shared_notes.md"
        self.project_root = self._resolve_real_project_root()
        self.project_notes_file = self.project_root / "shared_notes.md"
        self.project_notes_dir = self.project_root / ".doxoade" / "note"
        self.project_notes_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.doxoade_dir / "mesh_state.json"
        self.key_file = self.doxoade_dir / "mesh_auth.key"
        self.pid_file = self.doxoade_dir / "mesh_daemon.pid"
        self.log_file = self.doxoade_dir / "mesh.log"
        if not self.global_notes_file.exists():
            self.global_notes_file.write_text("
        self.secret_key = self._load_or_create_key(password)
        self.hostname = socket.gethostname()
        self.local_ip = self._get_local_ip()
        self.running = False
        cached_peer = self._load_cached_peer()
        self.peer_ip: Optional[str] = cached_peer.get("ip")
        self.peer_name: Optional[str] = cached_peer.get("name")
        self.last_sync_time: float = 0.0
        self._file_mtimes: Dict[str, float] = {}
        self._file_sent_hashes: Dict[str, str] = {}
        self._file_network_hashes: Dict[str, str] = {}
        self._init_catalog_state()
        self.log("=" * 60)
        self.log("🌐 DOXNOTE MESH v5.0 — PULL-ONLY MODE ATIVO")
        self.log("=" * 60)
        self.log(f"  Modo         : PULL-ONLY (Zero-Firewall-Dependency)")
        self.log(f"  Global Notes : {self.global_notes_file}")
        self.log(f"  Project Notes: {self.project_notes_dir}/*.md")
        self.log(f"  Peer IP      : {self.peer_ip or 'Aguardando descoberta...'}")
        self.log("=" * 60)
    def _resolve_real_project_root(self) -> Path:
        last_proj = self.doxoade_dir / "last_project.txt"
        if last_proj.exists():
            try:
                line = last_proj.read_text(encoding="utf-8").strip().splitlines()[0]
                p = Path(line).resolve()
                if p.exists() and not str(p).lower().endswith(".config"):
                    return p
            except Exception:
                pass
        try:
            from doxoade.tools.filesystem import _find_project_root
            found = _find_project_root(os.getcwd())
            p_found = Path(found).resolve()
            if not str(p_found).lower().endswith(".config"):
                return p_found
        except Exception:
            pass
        return Path.cwd().resolve()
    @property
    def notes_file(self) -> Path:
        return self.global_notes_file
    def _init_catalog_state(self):
        for p in [self.global_notes_file, self.project_notes_file]:
            if p.exists():
                m = p.stat().st_mtime
                h = self._calculate_file_hash(p)
                self._file_mtimes[str(p)] = m
                self._file_sent_hashes[p.name] = h
                self._file_network_hashes[p.name] = h
        if self.project_notes_dir.exists():
            for p in self.project_notes_dir.glob("*.md"):
                if not p.name.startswith("."):
                    m = p.stat().st_mtime
                    h = self._calculate_file_hash(p)
                    self._file_mtimes[str(p)] = m
                    rel = f"note/{p.name}"
                    self._file_sent_hashes[rel] = h
                    self._file_network_hashes[rel] = h
    @classmethod
    def is_service_running(cls) -> bool:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.2)
        try:
            res = s.connect_ex(("127.0.0.1", TCP_PORT))
            s.close()
            return res == 0
        except Exception:
            return False
    def log(self, msg: str):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        print(line)
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass
    def _get_local_ip(self) -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"
    def _load_or_create_key(self, password: Optional[str]) -> bytes:
        if password:
            key = hashlib.sha256(password.encode("utf-8")).digest()
            self.key_file.write_bytes(key)
            return key
        if self.key_file.exists() and self.key_file.stat().st_size == 32:
            return self.key_file.read_bytes()
        default_key = hashlib.sha256(b"doxoade_sovereign_mesh_key").digest()
        self.key_file.write_bytes(default_key)
        return default_key
    def _calculate_file_hash(self, path: Path) -> str:
        if not path.exists():
            return ""
        try:
            return hashlib.sha256(path.read_bytes()).hexdigest()
        except Exception:
            return ""
    def _get_current_notes_hash(self) -> str:
        combined = ""
        if self.global_notes_file.exists():
            combined += self.global_notes_file.read_text(encoding="utf-8", errors="replace")
        if self.project_notes_dir.exists():
            for p in sorted(self.project_notes_dir.glob("*.md")):
                if not p.name.startswith("."):
                    combined += p.read_text(encoding="utf-8", errors="replace")
        return hashlib.sha256(combined.encode("utf-8")).hexdigest()[:16]
    def _load_cached_peer(self) -> dict:
        if self.state_file.exists():
            try:
                data = json.loads(self.state_file.read_text(encoding="utf-8"))
                pip = data.get("peer_ip")
                if pip and pip != "Nenhum" and pip != self.local_ip:
                    return {"ip": pip, "name": data.get("peer_name")}
            except Exception:
                pass
        return {}
    def _update_state_file(self, status: str):
        state = {
            "status": status,
            "pid": os.getpid(),
            "hostname": self.hostname,
            "local_ip": self.local_ip,
            "peer_name": self.peer_name or "Nenhum",
            "peer_ip": self.peer_ip or "Nenhum",
            "last_sync": time.strftime("%H:%M:%S", time.localtime(self.last_sync_time)) if self.last_sync_time else "Nunca",
            "updated_at": time.time()
        }
        try:
            self.state_file.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass
    def _beacon_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind(("0.0.0.0", UDP_PORT))
        sock.settimeout(1.0)
        self.log(f"📡 [BEACON] Escutando na porta UDP {UDP_PORT}...")
        last_bcast = 0.0
        last_notes_hash = ""
        while self.running:
            now = time.time()
            if now - last_bcast >= 3.0:
                current_hash = self._get_current_notes_hash()
                if current_hash != last_notes_hash or now - last_bcast >= 15.0:
                    manifest = {
                        "magic": MESH_MAGIC,
                        "hostname": self.hostname,
                        "ip": self.local_ip,
                        "port": TCP_PORT,
                        "notes_hash": current_hash,
                        "timestamp": now
                    }
                    try:
                        data = json.dumps(manifest).encode("utf-8")
                        parts = self.local_ip.split(".")
                        subnet_bcast = f"{parts[0]}.{parts[1]}.{parts[2]}.255"
                        sock.sendto(data, (subnet_bcast, UDP_PORT))
                        sock.sendto(data, ("255.255.255.255", UDP_PORT))
                        if current_hash != last_notes_hash:
                            self.log(f"📢 [BEACON] Anunciando hash atualizado: {current_hash[:8]}...")
                            last_notes_hash = current_hash
                        last_bcast = now
                    except Exception as e:
                        self.log(f"⚠️ [BEACON] Falha ao anunciar: {e}")
            try:
                data, addr = sock.recvfrom(4096)
                if addr[0] == self.local_ip:
                    continue
                try:
                    manifest = json.loads(data.decode("utf-8"))
                    if manifest.get("magic") == MESH_MAGIC:
                        peer_ip = manifest.get("ip")
                        peer_name = manifest.get("hostname", "Unknown")
                        peer_hash = manifest.get("notes_hash", "")
                        if peer_ip and peer_ip != self.local_ip:
                            self.peer_ip = peer_ip
                            self.peer_name = peer_name
                            self._update_state_file("connected")
                            if peer_hash:
                                local_hash = self._file_sent_hashes.get("shared_notes.md", "")
                                if peer_hash != local_hash:
                                    self.log(f"🔄 [AUTO-PULL] Detectada alteração no peer {peer_name} ({peer_ip}). Puxando...")
                                    threading.Thread(
                                        target=self._fetch_from_peer,
                                        args=(peer_ip, TCP_PORT, "shared_notes.md"),
                                        daemon=True
                                    ).start()
                except Exception as e:
                    pass
            except socket.timeout:
                continue
            except Exception as e:
                self.log(f"⚠️ [BEACON] Erro inesperado: {e}")
        sock.close()
    def _fetch_from_peer(self, peer_ip: str, peer_port: int, rel_path: str):
        url = f"http://{peer_ip}:{peer_port}/sync?fetch={quote(rel_path)}"
        self.log(f"📥 [FETCH] Tentando puxar {rel_path} de {peer_ip}:{peer_port}...")
        try:
            req = Request(url, method="GET")
            with urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    body = resp.read()
                    if rel_path == "shared_notes.md":
                        self.global_notes_file.write_bytes(body)
                        self._file_mtimes[str(self.global_notes_file)] = self.global_notes_file.stat().st_mtime
                        self._file_sent_hashes["shared_notes.md"] = hashlib.sha256(body).hexdigest()
                        if self.project_notes_file != self.global_notes_file and self.project_notes_file.exists():
                            self.project_notes_file.write_bytes(body)
                            self._file_mtimes[str(self.project_notes_file)] = self.project_notes_file.stat().st_mtime
                    else:
                        target_dest = self.project_notes_dir / Path(rel_path).name
                        target_dest.parent.mkdir(parents=True, exist_ok=True)
                        target_dest.write_bytes(body)
                        self._file_mtimes[str(target_dest)] = target_dest.stat().st_mtime
                        self._file_sent_hashes[f"note/{Path(rel_path).name}"] = hashlib.sha256(body).hexdigest()
                    self.last_sync_time = time.time()
                    self.log(f"✅ [AUTO-PULL OK] {rel_path} atualizado de {peer_ip} ({len(body)} bytes).")
                    self._update_state_file("connected")
        except Exception as e:
            self.log(f"⚠️ [AUTO-PULL FALHA] Não foi possível puxar de {peer_ip}: {e}")
    def _http_server_loop(self):
        MeshSyncHTTPHandler.engine = self
        server = HTTPServer(("0.0.0.0", TCP_PORT), MeshSyncHTTPHandler)
        server.timeout = 1.0
        self.log(f"🌐 [HTTP] Servidor escutando na porta TCP {TCP_PORT}...")
        while self.running:
            server.handle_request()
        server.server_close()
    def _file_watcher_loop(self):
        while self.running:
            time.sleep(0.3)
            watch_targets = [self.global_notes_file]
            if self.project_notes_file != self.global_notes_file and self.project_notes_file.exists():
                watch_targets.append(self.project_notes_file)
            if self.project_notes_dir.exists():
                for p in self.project_notes_dir.glob("*.md"):
                    if not p.name.startswith("."):
                        watch_targets.append(p)
            for path in watch_targets:
                if not path.exists():
                    continue
                current_mtime = path.stat().st_mtime
                last_mtime = self._file_mtimes.get(str(path), 0)
                if current_mtime > last_mtime:
                    self._file_mtimes[str(path)] = current_mtime
                    current_hash = self._calculate_file_hash(path)
                    rel = path.name if path == self.global_notes_file else f"note/{path.name}"
                    if current_hash != self._file_sent_hashes.get(rel, ""):
                        self._file_sent_hashes[rel] = current_hash
                        self.log(f"📝 [DETECTADO] Alteração em {rel}. Anunciando via Beacon...")
    def start(self):
        if self.running:
            return
        self.running = True
        test_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        test_sock.settimeout(0.5)
        try:
            test_sock.bind(("0.0.0.0", TCP_PORT))
            test_sock.close()
        except OSError as e:
            self.log(f"🚨 [CRÍTICO] Porta TCP {TCP_PORT} já está em uso! Encerrando...")
            self.running = False
            return
        self.pid_file.write_text(str(os.getpid()), encoding="utf-8")
        threads = [
            threading.Thread(target=self._beacon_loop, daemon=True),
            threading.Thread(target=self._http_server_loop, daemon=True),
            threading.Thread(target=self._file_watcher_loop, daemon=True),
        ]
        for t in threads:
            t.start()
        self.log("✔ [MESH] Todos os threads iniciados com sucesso.")
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    def stop(self):
        self.running = False
        try:
            if self.pid_file.exists():
                self.pid_file.unlink()
        except Exception:
            pass
        self.log("🛑 [MESH] Serviço encerrado.")
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/note_mesh/mesh_firewall_guard.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** __init__, _log, test_outbound_connect, is_admin, request_firewall_permission, run_full_diagnostic

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import json
import time
import socket
import ctypes
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any
MESH_TCP_PORT = 54548
MESH_UDP_PORT = 54547
RULE_NAME_TCP = "DoxNote-Mesh-TCP-In"
RULE_NAME_UDP = "DoxNote-Mesh-UDP-In"
RULE_TTL_HOURS = 24
class MeshFirewallGuard:
    def __init__(self):
        self.home = Path.home()
        self.doxoade_dir = self.home / ".doxoade"
        self.debug_dir = self.doxoade_dir / "mesh_debug"
        self.debug_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.debug_dir / "firewall_guard.log"
    def _log(self, level: str, msg: str, **extra):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        line = f"[{ts}] [{level}] {msg}"
        if extra:
            line += f" | {json.dumps(extra, ensure_ascii=False)}"
        print(line)
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass
    def test_outbound_connect(self, target_ip: str, port: int = MESH_TCP_PORT, timeout: float = 2.0) -> Dict[str, Any]:
        result = {"target": f"{target_ip}:{port}", "success": False, "error": None, "latency_ms": None}
        t0 = time.perf_counter()
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)
            s.connect((target_ip, port))
            elapsed = (time.perf_counter() - t0) * 1000
            s.close()
            result["success"] = True
            result["latency_ms"] = round(elapsed, 2)
        except TimeoutError:
            result["error"] = "TIMEOUT (Porta bloqueada ou host inacessível)"
        except ConnectionRefusedError:
            result["error"] = "CONNECTION_REFUSED (Porta fechada no destino)"
        except OSError as e:
            result["error"] = f"OS_ERROR: {e}"
        return result
    @staticmethod
    def is_admin() -> bool:
        if os.name != "nt": return False
        try: return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception: return False
    def request_firewall_permission(self, ttl_hours: int = RULE_TTL_HOURS) -> Dict[str, Any]:
        result = {"timestamp": datetime.now().isoformat(), "rules_created": [], "errors": [], "ttl_hours": ttl_hours}
        if os.name != "nt":
            result["errors"].append("Apenas Windows suportado")
            return result
        expire_at = (datetime.now() + timedelta(hours=ttl_hours)).strftime("%Y-%m-%d %H:%M:%S")
        ps_script = f"""
$ErrorActionPreference = 'SilentlyContinue'
$expireAt = '{expire_at}'
Remove-NetFirewallRule -DisplayName '{RULE_NAME_TCP}' -ErrorAction SilentlyContinue
Remove-NetFirewallRule -DisplayName '{RULE_NAME_UDP}' -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName '{RULE_NAME_TCP}' -Description 'DoxNote Mesh TCP (expira ' + $expireAt + ')' -Direction Inbound -LocalPort {MESH_TCP_PORT} -Protocol TCP -Action Allow -RemoteAddress LocalSubnet -Profile Any | Out-Null
New-NetFirewallRule -DisplayName '{RULE_NAME_UDP}' -Description 'DoxNote Mesh UDP (expira ' + $expireAt + ')' -Direction Inbound -LocalPort {MESH_UDP_PORT} -Protocol UDP -Action Allow -RemoteAddress LocalSubnet -Profile Any | Out-Null
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -Command \\"Remove-NetFirewallRule -DisplayName '{RULE_NAME_TCP}' -ErrorAction SilentlyContinue; Remove-NetFirewallRule -DisplayName '{RULE_NAME_UDP}' -ErrorAction SilentlyContinue\\""
$trigger = New-ScheduledTaskTrigger -Once -At $expireAt
Register-ScheduledTask -TaskName 'DoxNoteMeshFirewallCleanup' -Action $action -Trigger $trigger -Force -ErrorAction SilentlyContinue | Out-Null
Write-Output 'RULES_CREATED_OK'
"""
        if self.is_admin():
            try:
                res = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script], capture_output=True, text=True, timeout=30)
                if "RULES_CREATED_OK" in res.stdout:
                    result["rules_created"] = [RULE_NAME_TCP, RULE_NAME_UDP]
                    result["expire_at"] = expire_at
                else:
                    result["errors"].append(res.stderr[:200])
            except Exception as e:
                result["errors"].append(str(e))
        else:
            temp_ps = self.debug_dir / "elevate_fw.ps1"
            temp_ps.write_text(ps_script, encoding="utf-8")
            args = f'-NoProfile -ExecutionPolicy Bypass -File "{temp_ps.resolve()}"'
            try:
                ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", "powershell.exe", args, None, 1)
                if ret > 32:
                    result["rules_created"] = [RULE_NAME_TCP, RULE_NAME_UDP]
                    result["expire_at"] = expire_at
                    result["uac_result"] = "user_accepted"
                else:
                    result["uac_result"] = "user_denied"
                    result["errors"].append("UAC recusado pelo usuário")
            except Exception as e:
                result["errors"].append(str(e))
        self._log("INFO", "Solicitação de Firewall", **result)
        return result
    def run_full_diagnostic(self, peer_ip: str) -> Dict[str, Any]:
        report = {"timestamp": datetime.now().isoformat(), "peer_ip": peer_ip, "checks": {}}
        report["checks"]["outbound"] = self.test_outbound_connect(peer_ip)
        report["checks"]["is_admin"] = self.is_admin()
        if report["checks"]["outbound"]["success"]:
            report["verdict"] = "CONNECTIVITY_OK"
        else:
            report["verdict"] = "OUTBOUND_BLOCKED"
        return report
```

### ⚡ [Anúbis] `doxoade/commands/lan_git/transport_lan_git/fastpack_builder_lan_git.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** get_cache_signature, get_or_build_fastpack_path, get_or_build_fastpack, _build_fresh_zipapp

```python
import os
import sys
import io
import time
import shutil
import hashlib
import zipfile
import subprocess
import tempfile
from pathlib import Path
from typing import Tuple, Optional, Dict, List
from doxoade.commands.lan_git.web_lan_git.sanitizer_stream_lan_git import ProjectSanitizer
ZIPAPP_MAIN_SCRIPT = '''
import os
import sys
import io
import time
import shutil
import zipfile
import subprocess
from pathlib import Path
os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"
if os.name == 'nt':
    os.system('')
class UI:
    CYAN    = '\\033[1;36m'
    GREEN   = '\\033[1;32m'
    YELLOW  = '\\033[1;33m'
    RED     = '\\033[1;31m'
    MAGENTA = '\\033[1;35m'
    BOLD    = '\\033[1m'
    DIM     = '\\033[2m'
    RESET   = '\\033[0m'
def main():
    print(f"\\n{UI.CYAN}{UI.BOLD}{'='*68}")
    print(f" ⚡ INSTALADOR FASTPACK OFFLINE - DOXOADE")
    print(f"{'='*68}{UI.RESET}")
    target_dir = Path.cwd()
    app_archive = sys.argv[0]
    print(f"\\n{UI.MAGENTA}[1/4]{{UI.RESET}} {{UI.BOLD}}Extraindo Árvore de Projeto e Wheels Locais...{{UI.RESET}}")
    try:
        with zipfile.ZipFile(app_archive, 'r') as zf:
            for member in zf.infolist():
                if member.filename not in ("__main__.py", "__main__.pyc"):
                    zf.extract(member, target_dir)
        print(f"  {UI.GREEN}✔{{UI.RESET}} Código-fonte e dependências extraídos com sucesso.")
    except Exception as e:
        print(f"  {UI.RED}✘ Falha na extração do pacote: {e}{{UI.RESET}}")
        sys.exit(1)
    print(f"\\n{UI.MAGENTA}[2/4]{{UI.RESET}} {{UI.BOLD}}Configurando Ambiente Virtual (venv)...{{UI.RESET}}")
    venv_dir = target_dir / "venv"
    if not venv_dir.exists():
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
        print(f"  {UI.GREEN}✔{{UI.RESET}} Ambiente virtual criado.")
    else:
        print(f"  {UI.GREEN}✔{{UI.RESET}} Ambiente virtual existente reaproveitado.")
    if os.name == "nt":
        py_exe = venv_dir / "Scripts" / "python.exe"
        pip_exe = venv_dir / "Scripts" / "pip.exe"
        activate_cmd = "call venv\\\\Scripts\\\\activate.bat"
    else:
        py_exe = venv_dir / "bin" / "python"
        pip_exe = venv_dir / "bin" / "pip"
        activate_cmd = "source venv/bin/activate"
    print(f"\\n{UI.MAGENTA}[3/4]{{UI.RESET}} {{UI.BOLD}}Instalando Pacotes Locais (Zero Internet)...{{UI.RESET}}")
    wheelhouse_dir = target_dir / "_fastpack_whl"
    t0 = time.time()
    try:
        cmd = [
            str(py_exe), "-m", "pip", "install",
            "--no-index",
            "--no-build-isolation",
            f"--find-links={str(wheelhouse_dir)}",
            "-e", str(target_dir)
        ]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        dur = time.time() - t0
        print(f"  {UI.GREEN}✔{{UI.RESET}} Dependências instaladas em {{UI.BOLD}}{{dur:.2f}}s{{UI.RESET}}!")
    except subprocess.CalledProcessError as e:
        print(f"  {UI.YELLOW}⚠ Instalação básica concluída (Requer setup_install para dependências extras).{{UI.RESET}}")
    print(f"\\n{UI.MAGENTA}[4/4]{{UI.RESET}} {{UI.BOLD}}Finalizando e Limpando Caches Temporários...{{UI.RESET}}")
    if wheelhouse_dir.exists():
        try:
            shutil.rmtree(wheelhouse_dir)
        except Exception:
            pass
    print(f"  {{UI.GREEN}}✔{{UI.RESET}} Ambiente higienizado e pronto.")
    print(f"\\n{{UI.CYAN}}{{UI.BOLD}}{{'='*68}}")
    print(f" 🚀 INSTALAÇÃO OFFLINE CONCLUÍDA COM SUCESSO!")
    print(f"{'='*68}{UI.RESET}")
    print(f"\\n{{UI.GREEN}}{{UI.BOLD}}Para ativar o ambiente e usar o Doxoade:{{UI.RESET}}")
    print(f"  {{UI.CYAN}}{{UI.BOLD}}{{activate_cmd}}{{UI.RESET}}\\n")
if __name__ == '__main__':
    main()
'''
class FastpackBuilder:
    @classmethod
    def get_cache_signature(cls, repo_path: str) -> str:
        repo_path = os.path.abspath(repo_path)
        sig_data = []
        try:
            res = subprocess.run(
                ["git", "-C", repo_path, "rev-parse", "HEAD"],
                capture_output=True, text=True, timeout=5, check=False
            )
            sig_data.append(res.stdout.strip() if res.returncode == 0 else "no_git")
        except Exception:
            sig_data.append("no_git")
        try:
            res = subprocess.run(
                ["git", "-C", repo_path, "status", "--porcelain"],
                capture_output=True, text=True, timeout=5, check=False
            )
            sig_data.append(res.stdout.strip())
        except Exception:
            pass
        for filename in ("pyproject.toml", "requirements.txt", "setup.py"):
            fpath = os.path.join(repo_path, filename)
            if os.path.exists(fpath):
                try:
                    with open(fpath, "rb") as f:
                        sig_data.append(hashlib.sha256(f.read()).hexdigest())
                except Exception:
                    pass
        return hashlib.sha256("_".join(sig_data).encode("utf-8")).hexdigest()[:16]
    @classmethod
    def get_or_build_fastpack_path(cls, repo_path: str) -> Tuple[bool, Optional[str], Optional[str]]:
        repo_path = os.path.abspath(repo_path)
        cache_dir = os.path.join(repo_path, ".doxoade", "cache", "fastpack")
        os.makedirs(cache_dir, exist_ok=True)
        sig = cls.get_cache_signature(repo_path)
        cached_file = os.path.join(cache_dir, f"doxoade_fastpack_{sig}.pyz")
        if os.path.exists(cached_file) and os.path.getsize(cached_file) > 1024:
            return True, cached_file, None
        ok, err = cls._build_fresh_zipapp(repo_path, cached_file)
        if not ok:
            return False, None, err
        return True, cached_file, None
    @classmethod
    def get_or_build_fastpack(cls, repo_path: str) -> Tuple[bool, Optional[bytes], Optional[str]]:
        ok, path, err = cls.get_or_build_fastpack_path(repo_path)
        if not ok or not path:
            return False, None, err
        try:
            with open(path, "rb") as f:
                return True, f.read(), None
        except Exception as e:
            return False, None, str(e)
    @classmethod
    def _build_fresh_zipapp(cls, repo_path: str, output_pyz_path: str) -> Tuple[bool, Optional[str]]:
        with tempfile.TemporaryDirectory() as tmp_dir:
            wheelhouse_tmp = os.path.join(tmp_dir, "_fastpack_whl")
            os.makedirs(wheelhouse_tmp, exist_ok=True)
            try:
                subprocess.run(
                    [sys.executable, "-m", "pip", "wheel", repo_path, "-w", wheelhouse_tmp, "--no-build-isolation"],
                    capture_output=True, timeout=120, check=False
                )
            except Exception:
                pass
            try:
                with open(output_pyz_path, "wb") as f_out:
                    f_out.write(b"
                    with zipfile.ZipFile(f_out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
                        zf.writestr("__main__.py", ZIPAPP_MAIN_SCRIPT.encode("utf-8"))
                        for root, dirs, files in os.walk(repo_path):
                            dirs[:] = [d for d in dirs if d not in ProjectSanitizer.FORBIDDEN_DIRS]
                            for file in files:
                                if ProjectSanitizer.is_safe_path(repo_path, root, file):
                                    full_path = os.path.join(root, file)
                                    rel_path = os.path.relpath(full_path, repo_path)
                                    zf.write(full_path, arcname=rel_path)
                        for whl_file in os.listdir(wheelhouse_tmp):
                            if whl_file.endswith(".whl"):
                                full_whl = os.path.join(wheelhouse_tmp, whl_file)
                                zf.write(full_whl, arcname=f"_fastpack_whl/{whl_file}")
                return True, None
            except Exception as e:
                return False, f"Falha ao empacotar Zipapp: {e}"
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/transport_lan_git/git_bundle_stream.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** create_bundle, serve_bundle, receive_bundle

```python
import os
import socket
import hashlib
import struct
import tempfile
import subprocess
from typing import Optional, Tuple
BUNDLE_MAGIC = b"DOX_BUNDLE_V1"
class GitBundleHost:
    @staticmethod
    def create_bundle(repo_path: str, output_bundle_path: str, branch: str = "HEAD") -> bool:
        try:
            res = subprocess.run(
                ["git", "-C", repo_path, "bundle", "create", output_bundle_path, branch],
                capture_output=True,
                timeout=30,
                check=False
            )
            return res.returncode == 0
        except Exception:
            return False
    @classmethod
    def serve_bundle(cls, repo_path: str, port: int = 54546, token: str = "") -> Tuple[bool, Optional[str]]:
        with tempfile.NamedTemporaryFile(suffix=".bundle", delete=False) as tmp:
            tmp_bundle = tmp.name
        try:
            if not cls.create_bundle(repo_path, tmp_bundle):
                return False, "Falha ao gerar o Git Bundle local."
            with open(tmp_bundle, "rb") as f:
                bundle_data = f.read()
            sha256_hash = hashlib.sha256(bundle_data).digest()
            data_len = len(bundle_data)
            server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_sock.bind(("0.0.0.0", port))
            server_sock.listen(1)
            server_sock.settimeout(60.0)  
            client_sock, _ = server_sock.accept()
            header = BUNDLE_MAGIC + struct.pack("!Q", data_len) + sha256_hash
            client_sock.sendall(header)
            client_sock.sendall(bundle_data)
            client_sock.close()
            server_sock.close()
            return True, None
        except Exception as e:
            return False, f"Falha no streaming do bundle: {e}"
        finally:
            if os.path.exists(tmp_bundle):
                try:
                    os.remove(tmp_bundle)
                except Exception:
                    pass
class GitBundleClient:
    @staticmethod
    def receive_bundle(host_ip: str, port: int = 54546, output_path: str = "received.bundle") -> Tuple[bool, Optional[str]]:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(15.0)
            sock.connect((host_ip, port))
            header_size = len(BUNDLE_MAGIC) + 8 + 32
            header = sock.recv(header_size)
            if len(header) < header_size or not header.startswith(BUNDLE_MAGIC):
                sock.close()
                return False, "Cabeçalho de Bundle inválido ou rejeitado."
            magic_len = len(BUNDLE_MAGIC)
            expected_len = struct.unpack("!Q", header[magic_len:magic_len+8])[0]
            expected_sha = header[magic_len+8:magic_len+8+32]
            received_data = bytearray()
            while len(received_data) < expected_len:
                chunk = sock.recv(min(65536, expected_len - len(received_data)))
                if not chunk:
                    break
                received_data.extend(chunk)
            sock.close()
            if len(received_data) != expected_len:
                return False, "Transferência corrompida: tamanho incompatível."
            calculated_sha = hashlib.sha256(received_data).digest()
            if calculated_sha != expected_sha:
                return False, "Alerta de Segurança: Falha na integridade do hash SHA-256 do Bundle."
            with open(output_path, "wb") as f:
                f.write(received_data)
            return True, None
        except Exception as e:
            return False, f"Falha na recepção do Bundle: {e}"
```

### ⚡ [Dionísio] `doxoade/commands/lan_git/transport_lan_git/git_daemon_server.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** __init__, _sanitize_environment, start, stop, is_running

```python
import os
import subprocess
import time
from typing import Optional, Tuple
class GitDaemonServer:
    def __init__(self, repo_path: str, port: int = 9418):
        self.repo_path = os.path.abspath(repo_path)
        self.base_dir = os.path.dirname(self.repo_path)
        self.repo_name = os.path.basename(self.repo_path)
        self.port = port
        self.process: Optional[subprocess.Popen] = None
    def _sanitize_environment(self) -> bool:
        if not os.path.exists(self.repo_path):
            return False
        git_dir = os.path.join(self.repo_path, ".git")
        return os.path.isdir(git_dir) or self.repo_path.endswith(".git")
    def start(self) -> Tuple[bool, Optional[str]]:
        if not self._sanitize_environment():
            return False, f"Caminho inválido ou não é um repositório Git: {self.repo_path}"
        export_marker = os.path.join(self.repo_path, ".git", "git-daemon-export-ok")
        if not os.path.exists(export_marker):
            try:
                open(export_marker, "a").close()
            except Exception as e:
                return False, f"Falha ao criar marcador de segurança: {e}"
        base_dir_posix = self.base_dir.replace("\\", "/")
        repo_path_posix = self.repo_path.replace("\\", "/")
        cmd = [
            "git", "daemon",
            "--reuseaddr",
            "--listen=0.0.0.0",
            "--export-all",
            "--enable=upload-pack",
            "--disable=receive-pack",
            f"--port={self.port}",
            f"--base-path={base_dir_posix}",
            repo_path_posix
        ]
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
            )
            time.sleep(0.3)
            if self.process.poll() is not None:
                _, err = self.process.communicate()
                return False, f"Erro ao iniciar git daemon: {err.decode('utf-8', errors='ignore')}"
            return True, None
        except Exception as e:
            return False, f"Falha ao executar 'git daemon': {e}"
    def stop(self):
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=2)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None
    def is_running(self) -> bool:
        return self.process is not None and self.process.poll() is None
```

### ⚡ [Zeus] `doxoade/commands/lan_git/transport_lan_git/git_http_server.py`
- **Complexity:** 15 | **Status:** stable
- **Functions:** identify_peer_device, log_message, do_POST, do_GET, _handle_git_backend, __init__, start, stop
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os
import time
import subprocess
import traceback
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from typing import Optional, Tuple
from urllib.parse import urlparse, unquote
import click
def identify_peer_device(ip: str) -> str:
    if ip == "192.168.18.91":
        return "💻 PC-B (Windows 11)"
    elif ip == "192.168.18.105":
        return "📱 PC-C (Android / Termux)"
    elif ip.startswith("127.") or ip == "localhost":
        return "🖥️ Localhost (Self-Check)"
    return f"🌐 Dispositivo ({ip})"
class SecureGitHTTPRequestHandler(SimpleHTTPRequestHandler):
    repo_dir: str = ""
    repo_name: str = ""
    def log_message(self, format, *args):
        pass
    def do_POST(self):
        parsed = urlparse(self.path)
        if "git-receive-pack" in parsed.path:
            self.send_error(403, "Acesso Negado: Push Proibido.")
            return
        self._handle_git_backend("POST")
    def do_GET(self):
        self._handle_git_backend("GET")
    def _handle_git_backend(self, method: str):
        client_ip = self.client_address[0]
        device_label = identify_peer_device(client_ip)
        parsed = urlparse(self.path)
        unquoted_path = unquote(parsed.path)
        clean_path = os.path.normpath(unquoted_path).lstrip("/\\")
        if ".." in clean_path:
            self.send_error(400, "Caminho malicioso detectado.")
            return
        timestamp_str = time.strftime("%H:%M:%S")
        if "info/refs" in unquoted_path:
            click.secho(f"  [{timestamp_str}] [GIT-NEGOTIATE] {device_label} consultando referências...", fg="cyan")
        elif "git-upload-pack" in unquoted_path:
            click.secho(f"  [{timestamp_str}] [GIT-STREAM] Transmitindo pack de objetos para {device_label}...", fg="green")
        env = {
            "REQUEST_METHOD": method,
            "GIT_PROJECT_ROOT": os.path.dirname(self.repo_dir),
            "GIT_HTTP_EXPORT_ALL": "1",
            "PATH_INFO": unquoted_path,
            "QUERY_STRING": parsed.query,
            "REMOTE_ADDR": client_ip,
            "CONTENT_TYPE": self.headers.get("Content-Type", "")
        }
        try:
            body_input = b""
            if method == "POST":
                length = int(self.headers.get("Content-Length", 0))
                if length > 0:
                    body_input = self.rfile.read(length)
            res = subprocess.run(
                ["git", "http-backend"],
                env={**os.environ, **env},
                input=body_input,
                capture_output=True,
                timeout=30
            )
            if res.returncode != 0:
                err_msg = res.stderr.decode('utf-8', errors='ignore')
                click.secho(f"  [{timestamp_str}] ✖ [BACKEND-ERR] {err_msg}", fg="red")
                self.send_error(500, f"Erro interno no backend do Git: {err_msg}")
                return
            header_data, _, body = res.stdout.partition(b"\r\n\r\n")
            if not header_data:
                header_data, _, body = res.stdout.partition(b"\n\n")
            self.send_response(200)
            for line in header_data.splitlines():
                if b":" in line:
                    k, v = line.split(b":", 1)
                    self.send_header(k.decode("utf-8").strip(), v.decode("utf-8").strip())
            self.end_headers()
            self.wfile.write(body)
            if "git-upload-pack" in unquoted_path:
                click.secho(f"  [{timestamp_str}] ✔ [STREAM-OK] Objetos entregues a {device_label} ({len(body)} bytes).", fg="green", bold=True)
        except Exception as e:
            tb = traceback.format_exc()
            click.secho(f"  [{timestamp_str}] ✖ [GIT-ERR] Falha ao atender {device_label}: {e}\n{tb}", fg="red")
            self.send_error(500, "Falha na execução do backend Git.")
class GitHTTPServer:
    def __init__(self, repo_path: str, port: int = 8080):
        self.repo_path = os.path.abspath(repo_path)
        self.repo_name = os.path.basename(self.repo_path)
        self.port = port
        self.server: Optional[HTTPServer] = None
        self.thread: Optional[threading.Thread] = None
    def start(self) -> Tuple[bool, Optional[str]]:
        try:
            SecureGitHTTPRequestHandler.repo_dir = self.repo_path
            SecureGitHTTPRequestHandler.repo_name = self.repo_name
            self.server = HTTPServer(("0.0.0.0", self.port), SecureGitHTTPRequestHandler)
            self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self.thread.start()
            return True, None
        except Exception as e:
            return False, f"Falha ao iniciar servidor HTTP na porta {self.port}: {e}"
    def stop(self):
        if self.server:
            try:
                self.server.shutdown()
                self.server.server_close()
            except Exception:
                pass
            self.server = None
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/web_lan_git/auth_session_lan_git.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** __init__, verify_password, check_rate_limit, record_failed_attempt, record_successful_attempt, create_session, validate_session, validate_basic_auth, invalidate_session, validate_host_header

```python
import time
import secrets
import hashlib
import hmac
import base64
from typing import Dict, Optional, Tuple, Set, List
class LANAuthManager:
    def __init__(self, password: str, max_attempts: int = 5, lockout_seconds: int = 300, session_ttl: int = 3600):
        self._password = password
        self._password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        self.max_attempts = max_attempts
        self.lockout_seconds = lockout_seconds
        self.session_ttl = session_ttl
        self._failed_attempts: Dict[str, List[float]] = {}
        self._active_sessions: Dict[str, Tuple[str, float]] = {}
    def verify_password(self, input_password: str) -> bool:
        input_hash = hashlib.sha256(input_password.encode('utf-8')).hexdigest()
        return hmac.compare_digest(input_hash, self._password_hash)
    def check_rate_limit(self, client_ip: str) -> Tuple[bool, int, int]:
        now = time.time()
        if client_ip not in self._failed_attempts:
            return True, self.max_attempts, 0
        self._failed_attempts[client_ip] = [t for t in self._failed_attempts[client_ip] if now - t < self.lockout_seconds]
        fails = len(self._failed_attempts[client_ip])
        if fails >= self.max_attempts:
            remaining = int(self.lockout_seconds - (now - self._failed_attempts[client_ip][0]))
            return False, 0, max(1, remaining)
        return True, (self.max_attempts - fails), 0
    def record_failed_attempt(self, client_ip: str) -> int:
        now = time.time()
        if client_ip not in self._failed_attempts:
            self._failed_attempts[client_ip] = []
        self._failed_attempts[client_ip].append(now)
        fail_count = len(self._failed_attempts[client_ip])
        time.sleep(min(fail_count * 0.5, 3.0))
        return fail_count
    def record_successful_attempt(self, client_ip: str):
        if client_ip in self._failed_attempts:
            del self._failed_attempts[client_ip]
    def create_session(self, client_ip: str) -> str:
        token = secrets.token_urlsafe(32)
        self._active_sessions[token] = (client_ip, time.time())
        return token
    def validate_session(self, token: Optional[str], client_ip: str) -> bool:
        if not token or token not in self._active_sessions:
            return False
        session_ip, created_at = self._active_sessions[token]
        if time.time() - created_at > self.session_ttl:
            self.invalidate_session(token)
            return False
        return session_ip == client_ip
    def validate_basic_auth(self, auth_header: Optional[str]) -> bool:
        if not auth_header or not auth_header.startswith('Basic '):
            return False
        try:
            encoded = auth_header.split(' ', 1)[1]
            decoded = base64.b64decode(encoded).decode('utf-8')
            _, pwd = decoded.split(':', 1) if ':' in decoded else ('', decoded)
            return self.verify_password(pwd)
        except Exception:
            return False
    def invalidate_session(self, token: str):
        if token in self._active_sessions:
            del self._active_sessions[token]
    @staticmethod
    def validate_host_header(host_header: Optional[str], allowed_ip: str, allowed_port: int) -> bool:
        if not host_header:
            return False
        host_clean = host_header.split(':')[0].strip().lower()
        allowed_clean = allowed_ip.strip().lower()
        return host_clean in (allowed_clean, 'localhost', '127.0.0.1')
```

### ⚡ [Dionísio] `doxoade/commands/lan_git/web_lan_git/bootstrap_generator_lan_git.py`
- **Complexity:** 0 | **Status:** stable
- **Functions:** generate_windows_bat

```python
class BootstrapGenerator:
    @staticmethod
    def generate_windows_bat(project_name: str, host_ip: str, host_port: int) -> str:
        return (
            "@echo off\r\n"
            "chcp 65001 >nul\r\n"
            "title Instalador Automatizado Doxoade LAN\r\n"
            "echo ============================================================\r\n"
            f"echo   INSTALADOR AUTOMATIZADO - {project_name.upper()}\r\n"
            f"echo   Host de Origem: http://{host_ip}:{host_port}\r\n"
            "echo ============================================================\r\n"
            "echo.\r\n"
            "echo [1/4] Verificando ambiente Python...\r\n"
            "python --version >nul 2>&1\r\n"
            "if %errorlevel% neq 0 (\r\n"
            "    echo [ERRO] Python não foi encontrado no PATH do sistema.\r\n"
            "    echo Instale o Python 3.10+ e tente novamente.\r\n"
            "    pause\r\n"
            "    exit /b 1\r\n"
            ")\r\n"
            "echo [OK] Python detectado.\r\n"
            "echo.\r\n"
            "echo [2/4] Criando Ambiente Virtual (venv)...\r\n"
            "if not exist venv (\r\n"
            "    python -m venv venv\r\n"
            ")\r\n"
            "echo [OK] Venv pronta.\r\n"
            "echo.\r\n"
            "echo [3/4] Atualizando pip e instalando dependências base...\r\n"
            "call venv\\Scripts\\activate.bat\r\n"
            "python -m pip install --upgrade pip\r\n"
            "if exist requirements.txt (\r\n"
            "    pip install -r requirements.txt\r\n"
            ")\r\n"
            "if exist pyproject.toml (\r\n"
            "    pip install -e .\r\n"
            ")\r\n"
            "echo.\r\n"
            "echo [4/4] Configuração concluída com sucesso!\r\n"
            "echo ============================================================\r\n"
            "echo Para utilizar o sistema, execute: call venv\\Scripts\\activate\r\n"
            "echo ============================================================\r\n"
            "pause\r\n"
        )
```

### ⚡ [Zeus] `doxoade/commands/lan_git/web_lan_git/portal_server_lan_git.py`
- **Complexity:** 64 | **Status:** stable
- **Functions:** __init__, record_request, record_broadcast, generate_report, __init__, _load_from_disk, get_data, update_content, _persist_to_disk, register_listener, unregister_listener, log_message, _inject_security_headers, _get_session_token_from_cookie, _is_authenticated, handle_one_request, _handle_git_backend, do_GET, do_HEAD, do_POST, process_request, process_request_thread, __init__, start, _run_self_probe, stop, probe
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import os
import sys
import time
import shutil
import urllib.request
import tempfile
import threading
import queue
import json
import subprocess
from urllib.parse import parse_qs, urlparse, unquote
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional, Tuple, Set
import click
from doxoade.commands.lan_git.web_lan_git.auth_session_lan_git import LANAuthManager
from doxoade.commands.lan_git.web_lan_git.sanitizer_stream_lan_git import ProjectSanitizer
from doxoade.commands.lan_git.web_lan_git.bootstrap_generator_lan_git import BootstrapGenerator
from doxoade.commands.lan_git.web_lan_git.ui_templates_lan_git import UIPortalTemplates
from doxoade.commands.lan_git.discovery_lan_git.manifest_lan_git import GitManifestExtractor
from doxoade.commands.lan_git.transport_lan_git.git_bundle_stream import GitBundleHost
from doxoade.commands.lan_git.transport_lan_git.fastpack_builder_lan_git import FastpackBuilder
class WebLatencyProfiler:
    def __init__(self):
        self.enabled = False
        self._lock = threading.Lock()
        self.request_times = []  
        self.sse_broadcast_times = []  
    def record_request(self, path: str, duration_ms: float, status_code: int, bytes_sent: int):
        if not self.enabled:
            return
        with self._lock:
            self.request_times.append((path, duration_ms, status_code, bytes_sent))
            if len(self.request_times) > 1000:
                self.request_times.pop(0)
    def record_broadcast(self, duration_ms: float, listeners_count: int):
        if not self.enabled:
            return
        with self._lock:
            self.sse_broadcast_times.append((duration_ms, listeners_count))
            if len(self.sse_broadcast_times) > 500:
                self.sse_broadcast_times.pop(0)
    def generate_report(self) -> str:
        with self._lock:
            if not self.request_times:
                return "Nenhuma métrica de rede registrada durante a sessão."
            durations = [t[1] for t in self.request_times]
            avg_lat = sum(durations) / len(durations)
            min_lat = min(durations)
            max_lat = max(durations)
            durations_sorted = sorted(durations)
            p95 = durations_sorted[int(len(durations_sorted) * 0.95)] if len(durations_sorted) >= 20 else max_lat
            total_bytes = sum(t[3] for t in self.request_times)
            sse_avg = 0.0
            if self.sse_broadcast_times:
                sse_avg = sum(b[0] for b in self.sse_broadcast_times) / len(self.sse_broadcast_times)
        lines = [
            "============================================================",
            "        📊 RELATÓRIO FORENSE DE PERFORMANCE (WEB LAN)",
            "============================================================",
            f"  Total de Requisições   : {len(durations)}",
            f"  Volume Trafegado       : {total_bytes / 1024:.2f} KB",
            f"  Latência Mínima        : {min_lat:.3f} ms",
            f"  Latência Média         : {avg_lat:.3f} ms",
            f"  Latência P95           : {p95:.3f} ms",
            f"  Latência Máxima        : {max_lat:.3f} ms",
            f"  Push SSE Médio (RAM)   : {sse_avg:.3f} ms",
            "============================================================"
        ]
        return "\n".join(lines)
class NotepadBroadcaster:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.notes_file = os.path.join(repo_path, "shared_notes.md")
        self._lock = threading.Lock()
        self._revision = 1
        self._listeners: Set[queue.Queue] = set()
        self._content = self._load_from_disk()
    def _load_from_disk(self) -> str:
        if os.path.exists(self.notes_file):
            try:
                with open(self.notes_file, "r", encoding="utf-8") as f:
                    return f.read()
            except Exception:
                pass
        return ""
    def get_data(self) -> Tuple[str, int]:
        with self._lock:
            return self._content, self._revision
    def update_content(self, new_content: str) -> int:
        with self._lock:
            if new_content == self._content:
                return self._revision
            self._content = new_content
            self._revision += 1
            current_rev = self._revision
            listeners_snapshot = list(self._listeners)
        t_broadcast_start = time.perf_counter_ns()
        payload = json.dumps({"text": new_content, "rev": current_rev, "ts": time.time()})
        msg = f"event: update\ndata: {payload}\n\n"
        for q in listeners_snapshot:
            try:
                q.put_nowait(msg)
            except Exception:
                pass
        t_broadcast_end = time.perf_counter_ns()
        broadcast_ms = (t_broadcast_end - t_broadcast_start) / 1_000_000.0
        if SecurePortalRequestHandler.profiler:
            SecurePortalRequestHandler.profiler.record_broadcast(broadcast_ms, len(listeners_snapshot))
        threading.Thread(target=self._persist_to_disk, args=(new_content,), daemon=True).start()
        return current_rev
    def _persist_to_disk(self, content: str):
        try:
            with open(self.notes_file, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception as e:
            click.secho(f"  ✖ [DISK-PERSIST-ERR] Falha ao gravar shared_notes.md: {e}", fg="red")
    def register_listener(self) -> queue.Queue:
        q = queue.Queue(maxsize=32)
        with self._lock:
            self._listeners.add(q)
            payload = json.dumps({"text": self._content, "rev": self._revision})
            q.put_nowait(f"event: init\ndata: {payload}\n\n")
        return q
    def unregister_listener(self, q: queue.Queue):
        with self._lock:
            self._listeners.discard(q)
class SecurePortalRequestHandler(BaseHTTPRequestHandler):
    auth_manager: LANAuthManager = None
    repo_path: str = ""
    repo_name: str = ""
    host_ip: str = ""
    host_port: int = 8080
    broadcaster: NotepadBroadcaster = None
    def log_message(self, format, *args):
        msg = format % args
        client_ip = self.client_address[0]
        if "/api/notepad/events" in msg or " 304 " in msg:
            return
        if " 200 " in msg or " 302 " in msg:
            click.secho(f"  [HTTP] {client_ip} -> {msg}", fg="green")
        elif " 401 " in msg or " 429 " in msg:
            click.secho(f"  [AUTH-WARN] {client_ip} -> {msg}", fg="yellow")
        else:
            click.secho(f"  [HTTP-LOG] {client_ip} -> {msg}", fg="cyan")
    def _inject_security_headers(self, content_type: str = "text/html; charset=utf-8"):
        self.send_header("Content-Type", content_type)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Content-Security-Policy", "default-src 'self' 'unsafe-inline'")
    def _get_session_token_from_cookie(self) -> Optional[str]:
        cookie_header = self.headers.get("Cookie")
        if not cookie_header:
            return None
        for item in cookie_header.split(";"):
            if "=" in item:
                k, v = item.strip().split("=", 1)
                if k == "dox_session":
                    return v
        return None
    def _is_authenticated(self) -> bool:
        token = self._get_session_token_from_cookie()
        client_ip = self.client_address[0]
        if self.auth_manager.validate_session(token, client_ip):
            return True
        auth_header = self.headers.get("Authorization")
        if self.auth_manager.validate_basic_auth(auth_header):
            return True
        return False
    def handle_one_request(self):
        try:
            self.raw_requestline = self.rfile.readline(65537)
            if len(self.raw_requestline) > 65536:
                self.send_error(414)
                return
            if not self.raw_requestline:
                self.close_connection = True
                return
            if len(self.raw_requestline) >= 3 and self.raw_requestline[0] == 0x16 and self.raw_requestline[1] == 0x03:
                client_ip = self.client_address[0]
                click.secho(f"  ⚠ [PRODENOV ALERTA] {client_ip} tentou conectar via HTTPS em porta HTTP pura.", fg="yellow", bold=True)
                click.secho(f"    👉 Acesse usando: http://{self.host_ip}:{self.host_port} (sem o 's')", fg="cyan")
                self.close_connection = True
                return
            if not self.parse_request():
                return
            mname = 'do_' + self.command
            if not hasattr(self, mname):
                self.send_error(501, f"Metodo nao suportado ({self.command})")
                return
            t_start = time.perf_counter_ns()
            method = getattr(self, mname)
            method()
            self.wfile.flush()
            t_end = time.perf_counter_ns()
            duration_ms = (t_end - t_start) / 1_000_000.0
            if self.profiler and self.profiler.enabled:
                self.profiler.record_request(self.path, duration_ms, 200, 0)
                if self.path != "/api/notepad/events":
                    click.secho(f"    ⚡ [PERF] {self.command} {self.path} -> {duration_ms:.2f}ms", fg="magenta")
            self.wfile.flush()
        except (TimeoutError, ConnectionResetError, BrokenPipeError):
            self.close_connection = True
        except Exception:
            self.close_connection = True
    def _handle_git_backend(self, method: str):
        parsed = urlparse(self.path)
        unquoted_path = unquote(parsed.path)
        if "git-receive-pack" in unquoted_path:
            self.send_error(403, "Acesso Negado: Push Proibido via Web Portal.")
            return
        clean_path = os.path.normpath(unquoted_path).lstrip("/\\")
        if ".." in clean_path:
            self.send_error(400, "Caminho malicioso detectado.")
            return
        env = {
            "REQUEST_METHOD": method,
            "GIT_PROJECT_ROOT": os.path.dirname(self.repo_path),
            "GIT_HTTP_EXPORT_ALL": "1",
            "PATH_INFO": unquoted_path,  
            "QUERY_STRING": parsed.query,
            "REMOTE_ADDR": self.client_address[0],
            "CONTENT_TYPE": self.headers.get("Content-Type", "")
        }
        try:
            body_input = b""
            if method == "POST":
                length = int(self.headers.get("Content-Length", 0))
                if length > 0:
                    body_input = self.rfile.read(length)
            res = subprocess.run(
                ["git", "http-backend"],
                env={**os.environ, **env},
                input=body_input,
                capture_output=True,
                timeout=30
            )
            header_data, _, body = res.stdout.partition(b"\r\n\r\n")
            if not header_data:
                header_data, _, body = res.stdout.partition(b"\n\n")
            self.send_response(200)
            for line in header_data.splitlines():
                if b":" in line:
                    k, v = line.split(b":", 1)
                    self.send_header(k.decode("utf-8").strip(), v.decode("utf-8").strip())
            self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            self.send_error(500, f"Falha no Git Backend: {e}")
    def do_GET(self):
        client_ip = self.client_address[0]
        host_header = self.headers.get("Host")
        if not self.auth_manager.validate_host_header(host_header, self.host_ip, self.host_port):
            self.send_response(400)
            self._inject_security_headers("text/plain")
            self.end_headers()
            self.wfile.write(b"400 Bad Request: Host Header Invalido.")
            return
        parsed = urlparse(self.path)
        path = parsed.path
        if "info/refs" in path:
            self._handle_git_backend("GET")
            return
        if path in ("/", "/login"):
            if self._is_authenticated():
                self.send_response(302)
                self.send_header("Location", "/dashboard")
                self.end_headers()
                return
            allowed, attempts_left, remaining = self.auth_manager.check_rate_limit(client_ip)
            html = UIPortalTemplates.render_login_page(
                lockout_remaining=remaining if not allowed else 0,
                attempts_left=attempts_left
            )
            self.send_response(200)
            self._inject_security_headers()
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))
            return
        is_local_lan = client_ip.startswith("192.168.") or client_ip.startswith("10.") or client_ip.startswith("127.") or client_ip == "localhost"
        is_note_api = path in ("/api/notepad", "/api/notepad/events")
        if not self._is_authenticated() and not (is_note_api and is_local_lan):
            if path != "/favicon.ico":
                click.secho(f"  [AUTH-BLOQUEIO] Tentativa não autenticada em '{path}' de {client_ip}.", fg="yellow")
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return
        repo_name = self.repo_name or os.path.basename(os.path.abspath(self.repo_path))
        if path == "/dashboard":
            manifest = GitManifestExtractor.extract(self.repo_path, self.host_ip, self.host_port)
            if not manifest:
                self.send_response(500)
                self.end_headers()
                return
            html = UIPortalTemplates.render_dashboard(
                manifest.repo_name, manifest.branch, manifest.short_commit,
                manifest.commit_message, self.host_ip, self.host_port
            )
            self.send_response(200)
            self._inject_security_headers()
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))
        elif path == "/notepad":
            content, _ = self.broadcaster.get_data()
            html = UIPortalTemplates.render_notepad(content, repo_name)
            self.send_response(200)
            self._inject_security_headers()
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))
        elif path == "/api/notepad/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            q = self.broadcaster.register_listener()
            try:
                while True:
                    try:
                        msg = q.get(timeout=15.0)
                        self.wfile.write(msg.encode("utf-8"))
                        self.wfile.flush()
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
            except (ConnectionResetError, BrokenPipeError):
                pass
            finally:
                self.broadcaster.unregister_listener(q)
        elif path == "/api/notepad":
            query_params = parse_qs(parsed.query)
            client_rev = int(query_params.get("rev", [0])[0])
            content, current_rev = self.broadcaster.get_data()
            if client_rev > 0 and client_rev == current_rev:
                self.send_response(304)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("X-Notepad-Revision", str(current_rev))
            self.send_header("Cache-Control", "no-cache, no-store")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))
        elif path == "/download/fastpack":
            t0 = time.time()
            ok, fastpack_path, err = FastpackBuilder.get_or_build_fastpack_path(self.repo_path)
            if not ok or not fastpack_path or not os.path.exists(fastpack_path):
                self.send_response(500)
                self.end_headers()
                return
            dur = time.time() - t0
            file_size = os.path.getsize(fastpack_path)
            filename = f"{repo_name}_fastpack.pyz"
            self.send_response(200)
            self.send_header("Content-Type", "application/x-zip-compressed")
            self.send_header("Content-Length", str(file_size))
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self._inject_security_headers("application/x-zip-compressed")
            self.end_headers()
            with open(fastpack_path, "rb") as f_in:
                shutil.copyfileobj(f_in, self.wfile, length=64 * 1024)
            click.secho(f"  ✔ [FASTPACK] {filename} entregue ({file_size/1024/1024:.2f} MB em {dur:.2f}s).", fg="green")
        elif path == "/download/zip":
            ok, zip_buf, err = ProjectSanitizer.build_sanitized_zip_buffer(self.repo_path)
            if not ok or not zip_buf:
                self.send_response(503)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", f'attachment; filename="{repo_name}.zip"')
            self._inject_security_headers("application/zip")
            self.end_headers()
            self.wfile.write(zip_buf.getvalue())
        elif path == "/download/bundle":
            with tempfile.NamedTemporaryFile(suffix=".bundle", delete=False) as tmp:
                tmp_path = tmp.name
            try:
                if GitBundleHost.create_bundle(self.repo_path, tmp_path):
                    with open(tmp_path, "rb") as f:
                        bundle_data = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/octet-stream")
                    self.send_header("Content-Disposition", f'attachment; filename="{repo_name}.bundle"')
                    self._inject_security_headers("application/octet-stream")
                    self.end_headers()
                    self.wfile.write(bundle_data)
                else:
                    self.send_response(500)
                    self.end_headers()
            finally:
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass
        elif path == "/logout":
            token = self._get_session_token_from_cookie()
            if token:
                self.auth_manager.invalidate_session(token)
            self.send_response(302)
            self.send_header("Set-Cookie", "dox_session=deleted; Max-Age=0; Path=/; HttpOnly; SameSite=Strict")
            self.send_header("Location", "/")
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()
    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        client_ip = self.client_address[0]
        if "git-upload-pack" in path:
            self._handle_git_backend("POST")
            return
        if path == "/login":
            allowed, attempts_left, remaining = self.auth_manager.check_rate_limit(client_ip)
            if not allowed:
                click.secho(f"  [FAIL2BAN] IP {client_ip} bloqueado ({remaining}s restantes).", fg="red", bold=True)
                html = UIPortalTemplates.render_login_page(lockout_remaining=remaining, attempts_left=0)
                self.send_response(429)
                self._inject_security_headers()
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))
                return
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8", errors="ignore")
            params = parse_qs(body)
            password = params.get("password", [""])[0]
            if self.auth_manager.verify_password(password):
                self.auth_manager.record_successful_attempt(client_ip)
                token = self.auth_manager.create_session(client_ip)
                click.secho(f"  ✔ [AUTH] {client_ip} autenticado com sucesso.", fg="green", bold=True)
                self.send_response(302)
                self.send_header("Set-Cookie", f"dox_session={token}; Max-Age=3600; Path=/; HttpOnly; SameSite=Strict")
                self.send_header("Location", "/dashboard")
                self.end_headers()
            else:
                fail_num = self.auth_manager.record_failed_attempt(client_ip)
                attempts_left = max(0, self.auth_manager.max_attempts - fail_num)
                click.secho(f"  ⚠ [AUTH] IP {client_ip} errou a senha ({fail_num}/{self.auth_manager.max_attempts}).", fg="yellow", bold=True)
                html = UIPortalTemplates.render_login_page(
                    error_msg="Senha de acesso incorreta.",
                    attempts_left=attempts_left
                )
                self.send_response(401)
                self._inject_security_headers()
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))
            return
        if path == "/api/notepad":
            is_local_lan = client_ip.startswith("192.168.") or client_ip.startswith("10.") or client_ip.startswith("127.") or client_ip == "localhost"
            if not self._is_authenticated() and not is_local_lan:
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b"Nao autenticado.")
                return
            length = int(self.headers.get("Content-Length", 0))
            content = self.rfile.read(length).decode("utf-8", errors="ignore")
            new_rev = self.broadcaster.update_content(content)
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "rev": new_rev}).encode("utf-8"))
            return
        self.send_response(404)
        self.end_headers()
class ThreadingHTTPServer(HTTPServer):
    def process_request(self, request, client_address):
        t = threading.Thread(target=self.process_request_thread, args=(request, client_address), daemon=True)
        t.start()
    def process_request_thread(self, request, client_address):
        try:
            self.finish_request(request, client_address)
        except Exception:
            self.handle_error(request, client_address)
        finally:
            self.shutdown_request(request)
class LANWebPortal:
    def __init__(self, repo_path: str, password: str, host_ip: str, port: int = 8080, profile: bool = False):
        self.repo_path = os.path.abspath(repo_path)
        self.password = password
        self.host_ip = host_ip
        self.port = port
        self.profile = profile
        self.server: Optional[ThreadingHTTPServer] = None
        self.thread: Optional[threading.Thread] = None
        self.profiler = WebLatencyProfiler()
        self.profiler.enabled = profile
    def start(self) -> Tuple[bool, Optional[str]]:
        try:
            SecurePortalRequestHandler.profiler = self.profiler
            SecurePortalRequestHandler.auth_manager = LANAuthManager(self.password)
            SecurePortalRequestHandler.repo_path = self.repo_path
            SecurePortalRequestHandler.repo_name = os.path.basename(self.repo_path)
            SecurePortalRequestHandler.host_ip = self.host_ip
            SecurePortalRequestHandler.host_port = self.port
            SecurePortalRequestHandler.broadcaster = NotepadBroadcaster(self.repo_path)
            self.server = ThreadingHTTPServer(("0.0.0.0", self.port), SecurePortalRequestHandler)
            self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self.thread.start()
            self._run_self_probe()
            return True, None
        except Exception as e:
            return False, f"Falha ao vincular porta {self.port}: {e}"
    def _run_self_probe(self):
        def probe():
            try:
                url = f"http://127.0.0.1:{self.port}/"
                req = urllib.request.Request(url, headers={"Host": "localhost"})
                with urllib.request.urlopen(req, timeout=1.0) as resp:
                    if resp.status == 200:
                        click.secho(f"  ✔ [SELF-CHECK] Servidor respondendo internamente com sucesso.", fg="green")
            except Exception:
                pass
        threading.Thread(target=probe, daemon=True).start()
    def stop(self):
        if self.profiler and self.profiler.enabled:
            click.echo("\n" + self.profiler.generate_report() + "\n")
        if self.server:
            try:
                self.server.shutdown()
                self.server.server_close()
            except Exception:
                pass
            self.server = None
```

### ⚡ [Poseidon] `doxoade/commands/lan_git/web_lan_git/sanitizer_stream_lan_git.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** is_safe_path, build_sanitized_zip_buffer

```python
import os
import io
import zipfile
import fnmatch
import threading
from typing import Set, Tuple, Optional
class ProjectSanitizer:
    FORBIDDEN_DIRS: Set[str] = {
        ".git", ".venv", "venv", "env", "__pycache__",
        ".pytest_cache", ".mypy_cache", ".vscode", ".idea",
        "build", "dist", ".eggs"
    }
    FORBIDDEN_PATTERNS: Tuple[str, ...] = (
        "*.pem", "*.key", "*.pfx", "*.pub", "*.cert", "*.crt",
        ".env", ".env.*", "*.pyc", "*.pyo", "*.pyd",
        ".dox_marker", "id_rsa*", "id_ed25519*", "*.log",
        "*.db", "*.sqlite", "*.sqlite3"
    )
    _download_semaphore = threading.Semaphore(2)  
    @classmethod
    def is_safe_path(cls, root_dir: str, current_dir: str, file_name: str) -> bool:
        rel_dir = os.path.relpath(current_dir, root_dir)
        dir_parts = set(rel_dir.replace("\\", "/").split("/"))
        if any(f_dir in dir_parts for f_dir in cls.FORBIDDEN_DIRS):
            return False
        for pattern in cls.FORBIDDEN_PATTERNS:
            if fnmatch.fnmatch(file_name.lower(), pattern.lower()):
                return False
        return True
    @classmethod
    def build_sanitized_zip_buffer(cls, project_root: str) -> Tuple[bool, Optional[io.BytesIO], Optional[str]]:
        if not cls._download_semaphore.acquire(blocking=False):
            return False, None, "Servidor ocupado com outras transferências. Tente em instantes."
        try:
            project_root = os.path.abspath(project_root)
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                for root, dirs, files in os.walk(project_root):
                    dirs[:] = [d for d in dirs if d not in cls.FORBIDDEN_DIRS]
                    for file in files:
                        if cls.is_safe_path(project_root, root, file):
                            full_path = os.path.join(root, file)
                            rel_path = os.path.relpath(full_path, project_root)
                            zf.write(full_path, arcname=rel_path)
            buffer.seek(0)
            return True, buffer, None
        except Exception as e:
            return False, None, f"Erro ao gerar pacote ZIP: {e}"
        finally:
            cls._download_semaphore.release()
```

### ⚡ [Dionísio] `doxoade/commands/lan_git/web_lan_git/ui_templates_lan_git.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** render_login_page, render_dashboard, render_notepad
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
from typing import Optional
CSS_STYLES = """
:root {
    --bg-dark: 
    --card-bg: 
    --border-color: 
    --accent-blue: 
    --accent-green: 
    --accent-yellow: 
    --accent-red: 
    --accent-purple: 
    --text-main: 
    --text-muted: 
}
* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace; }
body { background: var(--bg-dark); color: var(--text-main); display: flex; justify-content: center; align-items: center; min-height: 100vh; padding: 24px; }
.container { background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 12px; width: 100%; max-width: 680px; padding: 32px; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5); }
.container-wide { max-width: 1100px; }
.header { border-bottom: 1px solid var(--border-color); padding-bottom: 16px; margin-bottom: 20px; text-align: center; }
.header h1 { font-size: 24px; color: var(--accent-blue); letter-spacing: 0.5px; }
.header p { font-size: 14px; color: var(--text-muted); margin-top: 4px; }
.card-grid { display: grid; gap: 16px; margin-top: 24px; }
.action-card { background: rgba(15, 23, 42, 0.6); border: 1px solid var(--border-color); border-radius: 8px; padding: 16px; display: flex; align-items: center; justify-content: space-between; transition: 0.2s ease; }
.action-card:hover { border-color: var(--accent-blue); transform: translateY(-2px); }
.action-card-highlight { background: rgba(74, 222, 128, 0.08); border-color: rgba(74, 222, 128, 0.4); }
.action-card-highlight:hover { border-color: var(--accent-green); }
.action-card-purple { background: rgba(168, 85, 247, 0.08); border-color: rgba(168, 85, 247, 0.4); }
.action-card-purple:hover { border-color: var(--accent-purple); }
.action-info h3 { font-size: 16px; color: var(--text-main); }
.action-info p { font-size: 13px; color: var(--text-muted); }
.btn { background: var(--accent-blue); color: 
.btn:hover { background: 
.btn-green { background: var(--accent-green); color: 
.btn-green:hover { background: 
.btn-purple { background: 
.btn-purple:hover { background: 
.btn-outline { background: transparent; border: 1px solid var(--border-color); color: var(--text-muted); font-size: 13px; padding: 7px 14px; border-radius: 6px; text-decoration: none; cursor: pointer; }
.btn-outline:hover { color: var(--text-main); border-color: var(--text-muted); }
.btn-danger { color: var(--accent-red); border-color: rgba(248, 113, 113, 0.3); }
.btn-danger:hover { background: rgba(248, 113, 113, 0.1); border-color: var(--accent-red); }
.input-field { width: 100%; padding: 12px 16px; background: rgba(15, 23, 42, 0.8); border: 1px solid var(--border-color); border-radius: 6px; color: 
.input-field:focus { border-color: var(--accent-blue); }
.alert-error { background: rgba(248, 113, 113, 0.1); border: 1px solid var(--accent-red); color: var(--accent-red); padding: 12px; border-radius: 6px; font-size: 14px; margin-bottom: 16px; text-align: center; }
.alert-warn { background: rgba(250, 204, 21, 0.1); border: 1px solid var(--accent-yellow); color: var(--accent-yellow); padding: 10px; border-radius: 6px; font-size: 13px; margin-bottom: 16px; text-align: center; }
.code-box { background: rgba(15, 23, 42, 0.9); border: 1px dashed var(--border-color); border-radius: 6px; padding: 12px; font-family: monospace; font-size: 13px; color: var(--accent-green); word-break: break-all; margin-top: 8px; }
.badge { display: inline-block; padding: 3px 10px; border-radius: 4px; font-size: 12px; font-weight: bold; background: rgba(56, 189, 248, 0.15); color: var(--accent-blue); }
.notepad-area { width: 100%; height: 60vh; min-height: 420px; background: 
.notepad-area:focus { border-color: var(--accent-purple); box-shadow: 0 0 0 2px rgba(192, 132, 252, 0.2); }
.status-bar { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; font-size: 13px; color: var(--text-muted); }
.pulse-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; margin-right: 6px; background: var(--accent-green); box-shadow: 0 0 8px var(--accent-green); }
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doxoade LAN Portal - Autenticação</title>
    <style>{CSS_STYLES}</style>
</head>
<body>
    <div class="container" style="max-width: 420px;">
        <div class="header">
            <h1>🛡️ DOXOADE PORTAL</h1>
            <p>Hub Seguro de Sincronização Local</p>
        </div>
        {error_html}
        <form method="POST" action="/login">
            <label style="font-size: 13px; color: var(--text-muted); display: block; margin-bottom: 6px;">Senha Obrigatória do Silo:</label>
            <input type="password" name="password" class="input-field" placeholder="Digite a chave definida no Host..." required {disabled_attr} autofocus>
            <button type="submit" class="btn" style="width: 100%; justify-content: center;" {disabled_attr}>Acessar Repositório</button>
        </form>
    </div>
</body>
</html>"""
    @staticmethod
    def render_dashboard(repo_name: str, branch: str, commit_short: str, commit_msg: str, host_ip: str, port: int) -> str:
        return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doxoade Portal - {repo_name}</title>
    <style>{CSS_STYLES}</style>
</head>
<body>
    <div class="container">
        <div class="header" style="display: flex; justify-content: space-between; align-items: center; text-align: left;">
            <div>
                <h1>📦 {repo_name}</h1>
                <p>Branch: <span class="badge">{branch}</span> Commit: <span class="badge">{commit_short}</span></p>
            </div>
            <a href="/logout" class="btn-outline">Desconectar</a>
        </div>
        <p style="font-size: 14px; color: var(--text-muted); margin-bottom: 20px;">
            📝 <i>"{commit_msg}"</i>
        </p>
        <div class="card-grid">
            <div class="action-card action-card-purple">
                <div class="action-info">
                    <h3 style="color: 
                    <p>Troque textos, comandos e prompts entre Amaranth e Bluebaby em tempo real</p>
                </div>
                <a href="/notepad" class="btn btn-purple">Abrir Bloco</a>
            </div>
            <div class="action-card action-card-highlight">
                <div class="action-info">
                    <h3 style="color: var(--accent-green);">⚡ FastPack Offline (.pyz)</h3>
                    <p>Código + Dependências pré-compiladas (Instala em ~4s sem internet)</p>
                </div>
                <a href="/download/fastpack" class="btn btn-green">Baixar FastPack</a>
            </div>
            <div class="action-card">
                <div class="action-info">
                    <h3>Download Sanitizado (.ZIP)</h3>
                    <p>Sem arquivos confidenciais ou lixo temporário</p>
                </div>
                <a href="/download/zip" class="btn">Baixar ZIP</a>
            </div>
            <div class="action-card">
                <div class="action-info">
                    <h3>Git Bundle Autocontido</h3>
                    <p>Arquivo binário SHA-256 com histórico completo</p>
                </div>
                <a href="/download/bundle" class="btn">Baixar Bundle</a>
            </div>
        </div>
        <div style="margin-top: 28px;">
            <p style="font-size: 13px; color: var(--text-muted);">Comando de Clone Direto para o BabyBlue / PC-B:</p>
            <div class="code-box">doxoade lan-git clone "{repo_name}" . --web --host {host_ip}</div>
        </div>
    </div>
</body>
</html>"""
    @staticmethod
    def render_notepad(content: str, repo_name: str) -> str:
        template = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bloco de Notas LAN - __REPO_NAME__</title>
    <style>__CSS_STYLES__</style>
</head>
<body>
    <div class="container container-wide">
        <div class="header" style="display: flex; justify-content: space-between; align-items: center; text-align: left;">
            <div>
                <h1 style="color: 
                <p>Silo: <span class="badge">__REPO_NAME__</span> | Arquivo: <code>shared_notes.md</code></p>
            </div>
            <div style="display: flex; gap: 8px;">
                <button onclick="copiarTexto()" class="btn-outline">📋 Copiar Tudo</button>
                <button onclick="limparTexto()" class="btn-outline btn-danger">🧹 Limpar</button>
                <a href="/dashboard" class="btn-outline">Voltar ao Hub</a>
                <a href="/logout" class="btn-outline">Sair</a>
            </div>
        </div>
        <textarea id="pad" class="notepad-area" placeholder="Digite ou cole aqui qualquer texto para transmitir instantaneamente entre Amaranth e Bluebaby...">__CONTENT__</textarea>
        <div class="status-bar">
            <div>
                <span id="dot" class="pulse-dot"></span>
                <span id="sync-status" style="color: var(--accent-green);">⚡ Tempo Real Ativo (Push SSE)</span>
                <span id="latency-badge" style="margin-left: 10px; color: var(--accent-purple); font-family: monospace;">[RTT: -- ms]</span>
            </div>
            <div>
                <span id="char-count">0 caracteres</span>
            </div>
        </div>
    </div>
    <script>
        const pad = document.getElementById('pad');
        const syncStatus = document.getElementById('sync-status');
        const charCount = document.getElementById('char-count');
        const dot = document.getElementById('dot');
        const latencyBadge = document.getElementById('latency-badge');
        let saveTimeout = null;
        let isEditing = false;
        let currentRev = 1;
        let sseActive = false;
        function updateStats() {
            charCount.textContent = `${pad.value.length} caracteres | ${pad.value.split('\\n').length} linhas`;
        }
        updateStats();
        // [PLANO C] Sobrevivência Offline
        const localDraft = localStorage.getItem('dox_notepad_draft');
        if (localDraft && localDraft !== pad.value && pad.value.trim() === '') {
            pad.value = localDraft;
            updateStats();
        }
        // Suporte à tecla TAB
        pad.addEventListener('keydown', (e) => {
            if (e.key === 'Tab') {
                e.preventDefault();
                const start = pad.selectionStart;
                const end = pad.selectionEnd;
                pad.value = pad.value.substring(0, start) + '    ' + pad.value.substring(end);
                pad.selectionStart = pad.selectionEnd = start + 4;
                pad.dispatchEvent(new Event('input'));
            }
        });
        // Transmissão com medição de RTT ao digitar
        pad.addEventListener('input', () => {
            isEditing = true;
            updateStats();
            localStorage.setItem('dox_notepad_draft', pad.value);
            dot.style.background = "var(--accent-yellow)";
            dot.style.boxShadow = "0 0 8px var(--accent-yellow)";
            syncStatus.textContent = "Transmitindo...";
            syncStatus.style.color = "var(--accent-yellow)";
            clearTimeout(saveTimeout);
            saveTimeout = setTimeout(() => {
                const t0 = performance.now();
                fetch('/api/notepad', {
                    method: 'POST',
                    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
                    body: pad.value
                })
                .then(r => {
                    const rtt = Math.round(performance.now() - t0);
                    if (latencyBadge) latencyBadge.textContent = `[RTT Envio: ${rtt}ms]`;
                    if (r.ok) return r.json();
                    if (r.status === 401 || r.status === 302) window.location.href = '/login';
                    throw new Error('Falha no POST');
                })
                .then(data => {
                    currentRev = data.rev;
                    dot.style.background = "var(--accent-green)";
                    dot.style.boxShadow = "0 0 8px var(--accent-green)";
                    syncStatus.textContent = sseActive ? "⚡ Tempo Real Ativo (Push SSE)" : "✔ Sincronizado";
                    syncStatus.style.color = "var(--accent-green)";
                    setTimeout(() => { isEditing = false; }, 400);
                })
                .catch(() => {
                    syncStatus.textContent = "✖ Falha de conexão (Salvo no navegador)";
                    syncStatus.style.color = "var(--accent-red)";
                    isEditing = false;
                });
            }, 350);
        });
        // [PLANO A] SSE de Baixa Latência com medição de propagação
        function initSSE() {
            const evtSource = new EventSource('/api/notepad/events');
            evtSource.onopen = () => {
                sseActive = true;
                dot.style.background = "var(--accent-green)";
                dot.style.boxShadow = "0 0 8px var(--accent-green)";
                syncStatus.textContent = "⚡ Tempo Real Ativo (Push SSE)";
                syncStatus.style.color = "var(--accent-green)";
            };
            evtSource.addEventListener('init', (e) => {
                const data = JSON.parse(e.data);
                currentRev = data.rev;
                if (!isEditing && pad.value !== data.text) {
                    pad.value = data.text;
                    updateStats();
                }
            });
            evtSource.addEventListener('update', (e) => {
                const data = JSON.parse(e.data);
                if (data.ts && latencyBadge) {
                    const transitMs = Math.max(1, Math.round((Date.now() / 1000 - data.ts) * 1000));
                    latencyBadge.textContent = `[Latência SSE: ${transitMs}ms | Rev: ${data.rev}]`;
                }
                currentRev = data.rev;
                if (!isEditing && pad.value !== data.text) {
                    const start = pad.selectionStart;
                    const end = pad.selectionEnd;
                    pad.value = data.text;
                    pad.setSelectionRange(start, end);
                    updateStats();
                    dot.style.background = "var(--accent-blue)";
                    dot.style.boxShadow = "0 0 10px var(--accent-blue)";
                    syncStatus.textContent = "⚡ Atualizado instantaneamente via SSE";
                    syncStatus.style.color = "var(--accent-blue)";
                    setTimeout(() => {
                        dot.style.background = "var(--accent-green)";
                        dot.style.boxShadow = "0 0 8px var(--accent-green)";
                        syncStatus.textContent = "⚡ Tempo Real Ativo (Push SSE)";
                        syncStatus.style.color = "var(--accent-green)";
                    }, 1500);
                }
            });
            evtSource.onerror = () => {
                sseActive = false;
                dot.style.background = "var(--accent-yellow)";
                syncStatus.textContent = "🟡 SSE reconectando... (Plano B ativo)";
                syncStatus.style.color = "var(--accent-yellow)";
                evtSource.close();
                setTimeout(initSSE, 4000);
            };
        }
        initSSE();
        // [PLANO B] Polling de Contingência por Revisão (Sem leitura de disco)
        setInterval(() => {
            if (sseActive || isEditing) return;
            fetch(`/api/notepad?rev=${currentRev}`)
                .then(r => {
                    if (r.status === 304) return null;
                    if (r.status === 401 || r.status === 302 || r.redirected) {
                        window.location.href = '/login';
                        return null;
                    }
                    if (!r.ok) return null;
                    const revHeader = r.headers.get('X-Notepad-Revision');
                    if (revHeader) currentRev = parseInt(revHeader, 10);
                    return r.text();
                })
                .then(remoteText => {
                    if (remoteText !== null && !isEditing && remoteText !== pad.value) {
                        const start = pad.selectionStart;
                        const end = pad.selectionEnd;
                        pad.value = remoteText;
                        pad.setSelectionRange(start, end);
                        updateStats();
                    }
                })
                .catch(() => {});
        }, 3000);
        function copiarTexto() {
            navigator.clipboard.writeText(pad.value).then(() => {
                alert("Texto copiado para a área de transferência!");
            });
        }
        function limparTexto() {
            if (confirm("Deseja realmente limpar todo o bloco de notas?")) {
                pad.value = "";
                pad.dispatchEvent(new Event('input'));
            }
        }
    </script>
</body>
</html>"""
        return template.replace("__REPO_NAME__", repo_name).replace("__CONTENT__", content).replace("__CSS_STYLES__", CSS_STYLES)
```
