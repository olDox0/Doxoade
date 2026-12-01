# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-11-29T07:14:14.600787+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 1
- **Files in Report:** 1
- **Avg Complexity:** 21.00
- **Debt Tags:** 0
- **Graph Edges:** 0 (Depth: 1)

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

### ⚡ [Anúbis] `doxoade/commands/intelligence_systems/recovery_engine.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** run_recovery_mission
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os, re, shutil
from datetime import datetime
def run_recovery_mission(project_dir: str, output_dir: str, limit_date: str = None, limit_time: str = None):
    project_path = os.path.abspath(project_dir)
    project_files = set()
    for root, dirs, files in os.walk(project_path):
        if any(x in root for x in ['.git', 'venv', 'recovery_zone', '__pycache__']):
            dirs[:] = []
            continue
        for f in files: project_files.add(f.lower())
    if limit_date:
        try:
            parts = re.split(r'[.\-]', limit_date)
            y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
            hh, mm = (int(limit_time[:2]), int(limit_time[2:])) if limit_time else (23, 59)
            target_limit = datetime(y, m, d, hh, mm, 0)
        except Exception: return (False, 'Formato inválido. Use -d YYYY.MM.DD -t HHMM')
    else: target_limit = datetime(2026, 2, 20, 0, 0, 0)
    search_locations = [project_path] 
    if os.name == 'nt':
        search_locations.append(os.path.expandvars(r'%APPDATA%\Notepad++\backup'))
        npp_custom = r'C:\Program Files\Notepad++\backup'
        if os.path.exists(npp_custom): search_locations.append(npp_custom)
    latest_matches = {}
    re_timestamp = re.compile(r'(.+?)(?:\.|@)(\d{4}-\d{2}-\d{2}_\d{6})(?:\.bak)?$')
    for loc in search_locations:
        if not os.path.exists(loc): continue
        for root, _, files in os.walk(loc):
            if 'recovery_zone' in root: continue
            for f in files:
                f_lower = f.lower()
                file_path = os.path.join(root, f)
                file_dt = None
                orig_name = None
                match = re_timestamp.match(f)
                if match:
                    orig_name = match.group(1)
                    try: file_dt = datetime.strptime(match.group(2), '%Y-%m-%d_%H%M%S')
                    except ValueError: pass
                if not file_dt and f_lower.endswith('.bak'):
                    orig_name = f[:-4] 
                    file_dt = datetime.fromtimestamp(os.path.getmtime(file_path))
                if orig_name:
                    clean_name = os.path.basename(orig_name).lower()
                    if clean_name in project_files:
                        if file_dt <= target_limit:
                            if clean_name not in latest_matches or file_dt > latest_matches[clean_name][0]: latest_matches[clean_name] = (file_dt, file_path)
    if not latest_matches: return (False, f'Nenhum backup de arquivos do projeto encontrado antes de {target_limit.strftime("%d/%m %H:%M")}.')
    os.makedirs(output_dir, exist_ok=True)
    for name_lower, (dt, path) in latest_matches.items():
        dest = os.path.join(output_dir, os.path.basename(path).split('.')[0] + os.path.splitext(os.path.basename(path).replace('.bak',''))[1])
        final_name = "recovered_file"
        for p_file in project_files:
            if p_file == name_lower:
                final_name = p_file
                break
        shutil.copy2(path, os.path.join(output_dir, final_name))
    return (True, f'Sucesso! {len(latest_matches)} arquivos resgatados em "{output_dir}".')
```
