# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-11-29T06:41:51.237035+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 29
- **Files in Report:** 29
- **Avg Complexity:** 36.38
- **Debt Tags:** 1
- **Graph Edges:** 12 (Depth: 1)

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

### ⚡ [Anúbis] `doxoade/commands/moddify_sys/blitz_noaux.md`
- **Complexity:** 0 | **Status:** corrupt

````markdown
## 1. Diagnóstico — por que os 3 blocos falharam
| Bloco | Classificado como | Deveria ser | Causa |
|---|---|---|---|
| `dominators.c` | `fragment` | `function` | `_FUNC_HEAD` exige `(` na mesma linha do `{`. Sua função tem assinatura em **2 linhas** e `{` na terceira |
| `dominators.h` | `function` | `prototype` | `_PROTO_HEAD` exige `;` na mesma linha. Seu prototype tem `,` no fim + `);` na linha seguinte |
| `main.c` | `fragment` ✓ | `OP_MOD_BODY` | Correto na classificação, mas sem função-alvo |
**Causa raiz única**: `_classify` só olha as **primeiras 3 linhas** e não faz *continuation scanning*. Todos os 3 casos têm assinatura multilinha — o parser desiste antes de ver o `{` ou `;` terminador.
**Segunda causa**: mesmo classificando certo, `_find_insertion_point` **não consulta o conteúdo do arquivo-alvo** para decidir onde ir. Sempre vai para "append após última função" — o que é errado para `main.c`, onde o bloco deve ir **dentro de uma função existente**.
---
## 2. Taxonomia de operações
O `--noaux` não é 1 operação. É **7** (cada uma com pré-condição e pós-condição diferentes):
| Op | Trigger (assinatura) | Alvo natural | Ação | Idempotência |
|---|---|---|---|---|
| `OP_ADD_IMPL` | `ret name(args) { ... }` (function def completa) | `.c` | Inserir nova função | Nome já existe? |
| `OP_ADD_PROTO` | `ret name(args);` (function decl) | `.h` | Inserir prototype | Nome já existe? |
| `OP_ADD_TYPE` | `typedef` / `struct name { ... }` / `enum` | `.h` | Inserir tipo | Tag já existe? |
| `OP_ADD_INCLUDE` | `#include <...>` ou `#include "..."` | `.c`/`.h` | Inserir após último include | Path já está? |
| `OP_ADD_MACRO` | `#define X Y` | `.c`/`.h` | Inserir após último `#define` | `X` já definido? |
| `OP_MOD_BODY` | fragmento (`{ ... }` sem head) | `.c` | Inserir em função existente | Bloco verbatim já existe? |
| `OP_MOD_BRANCH` | fragmento + referência a `mode == N` ou similar | `.c` | Inserir em cadeia `if/else if` | `mode == N` já existe? |
**Regra geral**: a mesma string `int foo(...) { }` em `.h` vira `OP_ADD_TYPE` (erro, avisar) ou `OP_ADD_PROTO` (raro). Em `.c` vira `OP_ADD_IMPL`. **O target file decide a interpretação**, não a string.
---
## 3. Algoritmo de detecção (multilinha)
```
def classify_block(block_code, target_ext):
    lines = strip_blank_and_comments(block_code)
    # 1. Scan forward — junta linhas até encontrar ';' ou '{'
    signature = ""
    terminator = None
    for ln in lines[:10]:                  # limite: 10 linhas de assinatura
        signature += " " + ln.strip()
        if ';' in ln:
            terminator = ';'; break
        if '{' in ln:
            terminator = '{'; break
    # 2. Classificação primária
    if signature.startswith('#include'):
        return "OP_ADD_INCLUDE"
    if signature.startswith('#define'):
        return "OP_ADD_MACRO"
    if 'typedef' in signature or re.match(r'struct\s+\w+\s*\{', signature):
        return "OP_ADD_TYPE"
    # 3. Função vs prototype
    if terminator == ';':
        return "OP_ADD_PROTO"      # target .h idealmente
    if terminator == '{':
        return "OP_ADD_IMPL"       # target .c idealmente
    # 4. Fragmento (sem head identificável)
    if '{' in block_code and '}' in block_code:
        return "OP_MOD_BODY"       # precisa fuzzy match
    return "UNKNOWN"
```
**Nome extraído para idempotência** (via regex sobre `signature`):
- `OP_ADD_IMPL`/`OP_ADD_PROTO` → `ret (\w+)\s*\(` → `name`
- `OP_ADD_TYPE` → `struct (\w+)` ou `typedef ... (\w+);`
- `OP_ADD_MACRO` → `#define (\w+)`
---
## 4. Fuzzy matching para `OP_MOD_BODY` (o núcleo)
O `difflib.get_close_matches` que você testou **não serve** para código por 3 motivos:
1. Funciona em **linhas inteiras**, e o fragmento raramente tem linhas idênticas a uma função existente
2. `cutoff` baixo traz resultados aleatórios (seu teste `0.3` trouxe `out->rpo[count - 1 - i] = tmp;`)
3. Não entende estrutura (mesmo `CFG cfg = {0};` em 2 lugares é 100% similar)
### Algoritmo proposto: **token-Jaccard em função-alvo**
```
def find_target_function(fragment, target_file):
    # 1. Parse target em funções completas
    functions = parse_c_functions(target_file)
    # função = {name, start, end, body_lines}
    # 2. Extrair tokens do fragmento
    frag_tokens = extract_tokens(fragment)
    # tokens = identificadores >= 4 chars + chamadas + control keywords
    # ignorando: {, }, ;, (, ), tipos básicos (int, char, void, ...)
    # preservando: CFG, cfg_build, dom_compute, FunctionList, fl, insns
    # 3. Score cada função
    for fn in functions:
        fn_tokens = extract_tokens(fn.body_lines)
        score = jaccard(frag_tokens, fn_tokens)
        # jaccard = |A ∩ B| / |A ∪ B|
    # 4. Retorna top-3 com score > 0.15
    # Se nenhum > 0.15 → ANCHOR_REQUIRED (fragmento não localizável)
```
### Pontos de inserção dentro da função
Depois de achar a função-alvo (`test_dominators` no seu exemplo), achar onde **dentro** do corpo:
```
def find_insertion_point(fragment, function_body):
    # 1. Se o fragmento começa com declaração `Type var = ...;`
    #    → inserir após a última declaração desse tipo
    # 2. Se começa com `if (...)` ou `for (...)`
    #    → inserir após último bloco `if/for` de nível similar
    # 3. Se começa com chamada `func(...)`
    #    → inserir após chamada semelhante (mesmo prefixo)
    # 4. Fallback: após a última declaração de variável da função
```
Para o seu `main.c`:
- Fragmento começa com `CFG cfg = {0};`
- `test_dominators()` **já tem** `CFG cfg = {0};` — mas o fragmento é **sobre** `test_dominators`? Não, é sobre **extrair sub-CFG** e rodar dominators nele
- O fragmento compartilha `cfg_build`, `functions_build` — que aparecem em `test_dominators`
- **Decisão**: se `test_dominators` é o alvo, o fragmento adiciona análise sobre `fl.entries[0]` após `dom_compute(&cfg, &dt, ...)`. Isso faz sentido semântico: extrair sub-CFG da primeira função, rodar dominators **no sub-CFG**, comparar com o global.
Mas isso exige **raciocínio semântico**. O `--noaux` não vai fazer isso sozinho — vai **propor top-3** e o usuário escolhe. Ou, se houver `mode == 6` no target, **prioriza `OP_MOD_BRANCH`**.
### Estratégia para `OP_MOD_BRANCH`
Se o target tem padrão `if (mode == N) {` com N existente, **e** o fragmento não tem `mode ==` mas tem estrutura de "bloco de análise":
- Encontra a cadeia `if/else if (mode == ...)`
- Determina próximo N livre
- Propõe inserir como `else if (mode == N+1) { <fragment> }`
- **Mostra ao usuário antes de aplicar**
---
## 5. Matriz de teste — 3 amostras
| Amostra | Detectado | Op esperado | Insert esperado | O que testa |
|---|---|---|---|---|
| `dominators.c` | function | `OP_ADD_IMPL` | Após `dom_compute` (fuzzy nome) | Multiline sig + ID de duplicata |
| `dominators.h` | prototype | `OP_ADD_PROTO` | Após último prototype | Multiline prototype |
| `main.c` | fragment | `OP_MOD_BODY` ou `OP_MOD_BRANCH` | Dentro de `test_dominators` ou novo branch | Fuzzy semantic |
**Critérios de aceitação**:
- `dominators.c`: idempotente se `dom_extract_function` já existe no arquivo
- `dominators.h`: idempotente se `dom_extract_function` já declarado
- `main.c`: se fuzzy score < 0.15 → `ANCHOR_REQUIRED` com sugestão `# ANCHOR: <func_name>` ou `# ANCHOR_BRANCH: <N>`
---
## 6. Cadeia de fallback
Cada operação tenta em ordem; aborta com motivo explícito se todas falham:
```
OP_ADD_IMPL:
  1. Nome já existe no arquivo? → IDEMPOTENT
  2. Funções com prefixo igual (dom_*)? → inserir após a última
  3. Função chamadora no mesmo arquivo (`dom_compute` chamado em `dom_extract_function`)? → inserir após ela
  4. Fallback: append após última função
  5. Não é .c? → OP_ADD_PROTO (transição suave)
OP_ADD_PROTO:
  1. Nome já declarado? → IDEMPOTENT
  2. Seção `/* API */` ou `/* Public */` existe? → inserir nela
  3. Fallback: após último prototype (antes de 1ª função)
  4. Não é .h? → OP_ADD_IMPL
OP_ADD_TYPE:
  1. Tag já existe? → IDEMPOTENT
  2. Tipos relacionados por prefixo? → inserir após
  3. Fallback: antes do primeiro prototype (tipo antes de uso)
OP_MOD_BODY:
  1. Bloco verbatim existe? → IDEMPOTENT
  2. Fuzzy match função (score > 0.15)? → propor top-3
  3. Top-3 com # ANCHOR hint? → usar hint
  4. Nenhum? → ANCHOR_REQUIRED
OP_MOD_BRANCH:
  1. Padrão `mode == N` já existe? → IDEMPOTENT
  2. Cadeia `if/else if` encontrada? → propor N+1
  3. Sem cadeia? → degradar para OP_MOD_BODY
```
---
## 7. Rollout em 3 fases
### Fase 1 — `c_add_new` (revisão 1)
**Implementa**: `OP_ADD_IMPL` + `OP_ADD_TYPE` + `OP_ADD_INCLUDE` + `OP_ADD_MACRO`
- Multiline signature detection
- Idempotência por nome
- Prefix-based insertion
- Fallback: append
**Testa**: `dominators.c` (impl), 2-3 fixtures sintéticas para include/type/macro
**Fora de escopo**: `.h`, fragmentos
### Fase 2 — `c_declare` (revisão 2)
**Implementa**: `OP_ADD_PROTO`
- `.h` target detection
- Multiline prototype
- Seção `/* API */` awareness
- Fallback para `OP_ADD_IMPL` se target é `.c`
**Testa**: `dominators.h` (prototype), fixtures com/sem seção API
**Fora de escopo**: fragmentos
### Fase 3 — `c_mod_func` (revisão 3)
**Implementa**: `OP_MOD_BODY` + `OP_MOD_BRANCH`
- Fuzzy token-Jaccard matching
- Top-3 candidates + preview
- Insertion point dentro de função
- `# ANCHOR` e `# ANCHOR_BRANCH` hints
- `--dry-run` obrigatório antes de `--apply` para essa op
**Testa**: `main.c` (fragment + branch), fixtures adversariais (fragment ambíguo, fragment órfão)
**Cobertura final**: 3 amostras + ~10 fixtures
---
## 8. Flags do CLI
| Flag | Efeito |
|---|---|
| `--noaux` | Ativa parser raw-code |
| `--op=OP_ADD_IMPL` | Força uma operação (para casos onde detecção falha) |
| `--preview` | Mostra top-3 do fuzzy match (só OP_MOD_*) |
| `--shadow` | Já existe — escreve em `.doxoade/mody_patch/` |
| `--apply` | Efetiva |
| `--ANCHOR=hint` | Override do `# ANCHOR:` inline |
---
## 9. Não-objetivos (escopo negativo)
O `--noaux` **não vai**:
- Reordenar funções existentes
- Apagar código
- Modificar semântica (só inserir)
- Adivinhar `mode == 6` sem confirmação (OP_MOD_BRANCH pede aprovação)
- Substituir `mody replace` para edits pontuais
Para casos de "modificar código existente", use `mody replace` ou `mody patch` (diff). `--noaux` é **só inserção**.
---
## 10. Aprovação necessária
Antes de começar Fase 1, preciso confirmar:
1. **Taxonomia de 7 ops** está correta? Falta alguma (`static inline`, `extern`, `__attribute__`)?
2. **Fuzzy threshold 0.15** é razoável, ou prefere top-N sem threshold (sempre mostrar)?
3. **`OP_MOD_BRANCH`** deve sugerir `else if (mode == N+1) {` **automaticamente**, ou só inserir o bloco e deixar o usuário adicionar o wrapper?
4. **`--op=` override** deve ser global (substitui detecção) ou por-bloco (só se detecção falhar)?
5. **`OP_ADD_TYPE`** em `.c` — aceita (raro mas válido para tipos file-local) ou rejeita com aviso?
---
````

### ⚡ [Hades] `doxoade/commands/moddify_sys/mody_code_view.py`
- **Complexity:** 22 | **Status:** stable
- **Functions:** infer_rule_trace, build_hunk_view, render_console, serialize_report
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any
try:
    from doxoade.tools.doxcolors import Fore, Style
except Exception:
    class Fore:
        GREEN = '\x1b[92m'; RED = '\x1b[91m'; YELLOW = '\x1b[93m'
        CYAN = '\x1b[96m'; MAGENTA = '\x1b[95m'; DIM = '\x1b[2m'
        WHITE = '\x1b[97m'; BLUE = '\x1b[94m'; RESET = '\x1b[0m'
    class Style:
        BRIGHT = '\x1b[1m'; RESET_ALL = '\x1b[0m'
@dataclass
class RuleTrace:
    rule_id: str
    phase: str                
    inputs: Dict[str, Any] = field(default_factory=dict)
    output: str = ""          
    detail: str = ""
    candidates: List = field(default_factory=list)
@dataclass
class HunkView:
    file: str
    hunk_idx: int
    old_start: int
    status: str                       
    match_type: str = ""
    loc: Optional[int] = None
    offset: int = 0
    patch_before: List[str] = field(default_factory=list)
    patch_removals: List[str] = field(default_factory=list)
    patch_additions: List[str] = field(default_factory=list)
    patch_after: List[str] = field(default_factory=list)
    file_snippet: List[Tuple[int, str]] = field(default_factory=list)
    file_snippet_range: Tuple[int, int] = (0, 0)
    rule_trace: List[RuleTrace] = field(default_factory=list)
    rejection_reason: str = ""
    suggestions: List[str] = field(default_factory=list)
    semantic_verdict: str = "UNKNOWN"
    semantic_confidence: float = 0.0
    semantic_hint: str = ""
class CodeView:
    @staticmethod
    def infer_rule_trace(match_type: str, status: str, detail: Dict,
                          hunk, file_lines: List[str]) -> List[RuleTrace]:
        traces: List[RuleTrace] = []
        status_up = status.upper()
        mt = (match_type or "").upper()
        idem = ('IDEMPOTENT' in status_up or 'JÁ APLICADO' in status_up
                or 'IDEMPOTENT' in mt)
        traces.append(RuleTrace(
            rule_id="R01_IDEMPOTENCE_CHECK",
            phase="idempotence",
            inputs={
                "removals_count": sum(1 for pl in hunk.lines if pl.kind == '-'),
                "additions_count": sum(1 for pl in hunk.lines if pl.kind == '+'),
                "has_context": any(pl.kind == ' ' for pl in hunk.lines),
            },
            output="PASS" if idem else "FAIL",
            detail=detail.get("reason", "")[:120] if idem else "not idempotent",
        ))
        if idem:
            return traces
        if mt == "EXACT":
            traces.append(RuleTrace(
                "R02_EXACT_REMOVAL", "match", {}, "PASS",
                f"unique block at loc={detail.get('loc')}"))
        elif mt == "EXACT_MULTI":
            cands = detail.get("candidates", [])
            traces.append(RuleTrace(
                "R03_EXACT_REMOVAL_MULTI", "match",
                {"n_candidates": len(cands)}, "PASS",
                f"chose nearest of old_start",
                candidates=cands))
        elif mt == "PARTIAL":
            traces.append(RuleTrace(
                "R04_PARTIAL_STREAK", "match",
                {"contig_len": detail.get("contig_len")}, "PASS",
                f"{detail.get('contig_len')} contiguous"))
        elif mt.startswith("ADD_ONLY"):
            sub = mt.replace("ADD_ONLY_", "") or "FALLBACK"
            rid = {
                "PRE_HEADER":       "R05_ADD_PRE_HEADER",
                "POST_HEADER":      "R06_ADD_POST_HEADER",
                "BOTH_ANCHORS":     "R07_ADD_BOTH_ANCHORS",
                "CTX_DESCONC":      "R08_ADD_CTX_DESCONC",
                "FALLBACK":         "R09_ADD_FALLBACK",
                "CORRECTED":        "R07_ADD_BOTH_ANCHORS",
            }.get(sub, "R09_ADD_FALLBACK")
            traces.append(RuleTrace(rid, "match", {}, "PASS", mt))
        elif mt == "NONE":
            traces.append(RuleTrace(
                "R02_EXACT_REMOVAL", "match", {}, "FAIL", "no contiguous block"))
            traces.append(RuleTrace(
                "R03_EXACT_REMOVAL_MULTI", "match", {}, "SKIP", "n/a"))
            traces.append(RuleTrace(
                "R04_PARTIAL_STREAK", "match", {}, "FAIL",
                f"streak {detail.get('contig_len', 0)} below threshold"))
            traces.append(RuleTrace(
                "R11_REJECT", "decision", {}, "FAIL",
                "no strategy succeeded"))
        loc = detail.get("loc")
        if isinstance(loc, int) and mt.startswith("ADD_ONLY") and loc < len(file_lines):
            target = file_lines[loc] if loc < len(file_lines) else ""
            if target[:1] == ' ':
                traces.append(RuleTrace(
                    "R99_SUSPICIOUS_INDENTED_ADD", "validate",
                    {"loc": loc + 1}, "WARN",
                    f"insertion into indented line: {target.strip()[:50]!r}"))
        if abs(detail.get("offset", 0)) > 5:
            traces.append(RuleTrace(
                "R99_LARGE_OFFSET", "validate",
                {"offset": detail.get("offset")}, "WARN",
                "large offset — verify anchor"))
        _sv = detail.get("semantic_verdict")
        if _sv and _sv != "UNKNOWN":
            _vconf = detail.get("semantic_confidence", 0.0)
            _vhint = detail.get("semantic_hint", "")
            _vout = "WARN" if _sv in (
                "REFACTORED", "SUPERSEDED", "RELOCATED"
            ) else "FAIL"
            traces.append(RuleTrace(
                "R12_SEMANTIC_CLASSIFY", "validate",
                {"verdict": _sv, "confidence": _vconf},
                _vout, _vhint,
            ))
        return traces
    @staticmethod
    def build_hunk_view(file_path: Path, file_lines: List[str], hunk,
                        detail: Dict, status: str) -> HunkView:
        before, removals, additions, after = [], [], [], []
        seen_change = False
        for pl in hunk.lines:
            if pl.kind == '+':
                additions.append(pl.text); seen_change = True
            elif pl.kind == '-':
                removals.append(pl.text); seen_change = True
            elif not seen_change:
                before.append(pl.text)
            else:
                after.append(pl.text)
        target_idx = max(0, hunk.old_start - 1)
        lo = max(0, target_idx - 5)
        hi = min(len(file_lines), target_idx + 15)
        snippet = [(i + 1, file_lines[i].rstrip()) for i in range(lo, hi)]
        trace = CodeView.infer_rule_trace(
            detail.get("match_type", ""), status, detail, hunk, file_lines)
        return HunkView(
            file=str(file_path), hunk_idx=detail.get("hunk", 0),
            old_start=hunk.old_start, status=status,
            match_type=detail.get("match_type", ""),
            loc=detail.get("loc"), offset=detail.get("offset", 0),
            patch_before=before, patch_removals=removals,
            patch_additions=additions, patch_after=after,
            file_snippet=snippet, file_snippet_range=(lo + 1, hi),
            rule_trace=trace,
            rejection_reason=detail.get("reason", ""),
            suggestions=detail.get("suggestions", []),
            semantic_verdict=detail.get("semantic_verdict", "UNKNOWN"),
            semantic_confidence=detail.get("semantic_confidence", 0.0),
            semantic_hint=detail.get("semantic_hint", ""),
        )
    @staticmethod
    def render_console(v: HunkView) -> str:
        out = []
        sc = {"APPLICABLE": Fore.GREEN, "IDEMPOTENT": Fore.GREEN,
              "AMBIGUOUS": Fore.YELLOW, "REJECTED": Fore.RED}.get(v.status, Fore.WHITE)
        out.append(f"   {Fore.CYAN}┌─ code view · Hunk 
                   f"(old_start={v.old_start}, match={v.match_type or '—'}, "
                   f"status={sc}{v.status}{Fore.CYAN}){Style.RESET_ALL}")
        out.append(f"   {Fore.CYAN}│{Fore.MAGENTA} PATCH:{Style.RESET_ALL}")
        for ln in v.patch_before:
            out.append(f"   {Fore.CYAN}│{Fore.RESET}   {ln}")
        for ln in v.patch_removals:
            out.append(f"   {Fore.CYAN}│{Fore.RED} - {ln}{Style.RESET_ALL}")
        for ln in v.patch_additions:
            out.append(f"   {Fore.CYAN}│{Fore.GREEN} + {ln}{Style.RESET_ALL}")
        for ln in v.patch_after:
            out.append(f"   {Fore.CYAN}│{Fore.RESET}   {ln}")
        lo, hi = v.file_snippet_range
        out.append(f"   {Fore.CYAN}│{Fore.BLUE} ARQUIVO (L{lo}-{hi}):{Style.RESET_ALL}")
        for num, text in v.file_snippet:
            out.append(f"   {Fore.CYAN}│{Fore.BLUE}{num:5d}{Fore.RESET} │ {text}")
        if v.rule_trace:
            out.append(f"   {Fore.CYAN}│{Fore.YELLOW} RULE TRACE:{Style.RESET_ALL}")
            for rt in v.rule_trace:
                color = {"PASS": Fore.GREEN, "FAIL": Fore.RED,
                         "WARN": Fore.YELLOW, "SKIP": Fore.DIM}.get(rt.output, Fore.WHITE)
                out.append(f"   {Fore.CYAN}│{Fore.RESET}   "
                           f"{color}[{rt.output}]{Fore.RESET} "
                           f"{Fore.CYAN}{rt.rule_id}{Fore.RESET} "
                           f"{Fore.DIM}· {rt.detail}{Style.RESET_ALL}")
        out.append(f"   {Fore.CYAN}└─{Style.RESET_ALL}")
        return "\n".join(out)
    @staticmethod
    def serialize_report(views: List[HunkView], output_path: Path,
                         patch_file: str, parser_name: str,
                         parser_confidence: float) -> None:
        by_file: Dict[str, List[HunkView]] = {}
        for v in views:
            by_file.setdefault(v.file, []).append(v)
        report = {
            "schema_version": "1.0",
            "generated_at": datetime.now().isoformat(),
            "patch_file": patch_file,
            "parser": {"name": parser_name, "confidence": parser_confidence},
            "run_summary": {
                "total_files": len(by_file),
                "total_hunks": len(views),
                "applicable": sum(1 for v in views if v.status == "APPLICABLE"),
                "idempotent": sum(1 for v in views if v.status == "IDEMPOTENT"),
                "rejected": sum(1 for v in views if v.status == "REJECTED"),
                "ambiguous": sum(1 for v in views if v.status == "AMBIGUOUS"),
            },
            "files": [{
                "path": fp,
                "hunks": [{
                    "hunk_idx": v.hunk_idx, "old_start": v.old_start,
                    "status": v.status, "match_type": v.match_type,
                    "loc": v.loc, "offset": v.offset,
                    "patch": {"before": v.patch_before,
                              "removals": v.patch_removals,
                              "additions": v.patch_additions,
                              "after": v.patch_after},
                    "file_snippet": {
                        "range": list(v.file_snippet_range),
                        "lines": [{"num": n, "text": t} for n, t in v.file_snippet]},
                    "rule_trace": [asdict(rt) for rt in v.rule_trace],
                    "rejection_reason": v.rejection_reason,
                    "suggestions": v.suggestions,
                    "semantic_verdict": v.semantic_verdict,
                    "semantic_confidence": v.semantic_confidence,
                    "semantic_hint": v.semantic_hint,
                } for v in hv]
            } for fp, hv in by_file.items()],
        }
        output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False),
                               encoding='utf-8')
```

### ⚡ [Anúbis] `doxoade/commands/moddify_sys/mody_freestyle.py`
- **Complexity:** 20 | **Status:** stable
- **Functions:** looks_like_freestyle, parse, _flush_hunk_buffer, _flush_patch
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from pathlib import Path
from typing import List, Optional, Tuple
from doxoade.commands.moddify_sys.mody_patch import (
    PatchLine, Hunk, FilePatch,
)
RE_HUNK_HINT = re.compile(
    r'^\s*Mudan(?:[çc]|├º|Г§|Ã§)as\s+perto\s+da\s+linha\s+(\d+)\s*$',
    re.IGNORECASE,
)
RE_CHANGE  = re.compile(r'^\s*([-+])\s*\|\s?(.*)$')
RE_CONTEXT = re.compile(r'^\s+\|\s?(.*)$')
RE_FILE_A = re.compile(r'(?:^|\s)a/(\S+)')
RE_FILE_B = re.compile(r'(?:^|\s)b/(\S+)')
def looks_like_freestyle(text: str) -> bool:
    if not RE_HUNK_HINT.search(text):
        return False
    n_pipe = 0
    for ln in text.splitlines():
        if RE_CHANGE.match(ln) or RE_CONTEXT.match(ln):
            n_pipe += 1
            if n_pipe >= 3:
                return True
    return False
class FreestyleDiffParser:
    @classmethod
    def parse(cls, text: str, project_root: Path) -> List[FilePatch]:
        patches: List[FilePatch] = []
        current_patch: Optional[FilePatch] = None
        hunk_raw: List[Tuple[Optional[int], List[PatchLine]]] = []
        last_hint: Optional[int] = None
        def _flush_hunk_buffer():
            nonlocal hunk_raw
            if current_patch is None:
                hunk_raw = []
                return
            for hint, lines in hunk_raw:
                if not lines:
                    continue
                old_count = sum(1 for pl in lines if pl.kind in (' ', '-'))
                new_count = sum(1 for pl in lines if pl.kind in (' ', '+'))
                base = hint if hint else 1
                current_patch.hunks.append(Hunk(
                    old_start=base,
                    old_count=old_count,
                    new_start=base,
                    new_count=new_count,
                    header_ctx=(f"freestyle hint L{hint}"
                                if hint else "freestyle"),
                    lines=list(lines),
                ))
            hunk_raw = []
        def _flush_patch():
            nonlocal current_patch
            if current_patch is None:
                return
            _flush_hunk_buffer()
            patches.append(current_patch)
            current_patch = None
        for raw in text.splitlines():
            hm = RE_HUNK_HINT.match(raw)
            if hm:
                last_hint = int(hm.group(1))
                hunk_raw.append((last_hint, []))
                continue
            cm = RE_CHANGE.match(raw)
            if cm:
                marker, content = cm.group(1), cm.group(2)
                if marker == '-':
                    fm = RE_FILE_A.search(content)
                    if fm:
                        _flush_patch()
                        rel = fm.group(1)
                        current_patch = FilePatch(
                            raw_old_path=f"a/{rel}",
                            raw_new_path=f"b/{rel}",
                            target_path=(project_root / rel).resolve(),
                            is_new_file=False,
                        )
                        last_hint = None
                        continue
                elif marker == '+':
                    fm = RE_FILE_B.search(content)
                    if fm:
                        if current_patch is None:
                            rel = fm.group(1)
                            current_patch = FilePatch(
                                raw_old_path=f"a/{rel}",
                                raw_new_path=f"b/{rel}",
                                target_path=(project_root / rel).resolve(),
                                is_new_file=False,
                            )
                        last_hint = None
                        continue
                if current_patch is not None:
                    if not hunk_raw:
                        hunk_raw.append((last_hint, []))
                    hunk_raw[-1][1].append(
                        PatchLine(kind=marker, text=content)
                    )
                continue
            ctxm = RE_CONTEXT.match(raw)
            if ctxm and current_patch is not None:
                if not hunk_raw:
                    hunk_raw.append((last_hint, []))
                hunk_raw[-1][1].append(
                    PatchLine(kind=' ', text=ctxm.group(1))
                )
                continue
        _flush_patch()
        return patches
```

### ⚡ [Anúbis] `doxoade/commands/moddify_sys/mody_fuzzy.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** jaccard_score, coverage_score, find_target_functions, find_insertion_point_in_function
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from typing import List, Dict, Any, Tuple
from doxoade.commands.moddify_sys.mody_semantic import (
    parse_c_functions, _extract_tokens, _C_KEYWORDS, FunctionInfo
)
def jaccard_score(set_a: set, set_b: set) -> float:
    if not set_a or not set_b: 
        return 0.0
    inter = len(set_a & set_b)
    union = len(set_a | set_b)
    return inter / union if union > 0 else 0.0
def coverage_score(set_a: set, set_b: set) -> float:
    if not set_a:
        return 0.0
    inter = len(set_a & set_b)
    return inter / len(set_a)
def find_target_functions(
    fragment_lines: List[str],
    file_lines: List[str],
    top_n: int = 3,
    threshold: float = 0.10
) -> List[Dict[str, Any]]:
    funcs = parse_c_functions(file_lines)
    if not funcs: 
        return []
    frag_tokens = _extract_tokens(fragment_lines)
    if not frag_tokens: 
        return []
    scored = []
    for fn in funcs:
        fn_tokens = _extract_tokens(fn.body_lines)
        jac = jaccard_score(frag_tokens, fn_tokens)
        cov = coverage_score(frag_tokens, fn_tokens)
        score = max(jac, cov * 0.6)
        if score >= threshold:
            scored.append({
                "name": fn.name,
                "score": score,
                "start_line": fn.start_line,
                "end_line": fn.end_line,
                "signature": fn.signature,
            })
    scored.sort(key=lambda x: -x["score"])
    return scored[:top_n]
def find_insertion_point_in_function(
    fragment_lines: List[str], 
    function_body: List[str]
) -> Tuple[int, str]:
    if not fragment_lines or not function_body:
        return (len(function_body), "fallback: append no fim da função")
    first_line = fragment_lines[0].strip()
    decl_re = re.compile(r'^\s*[A-Za-z_]\w*\s+\*?\s*[A-Za-z_]\w*\s*(=|;|,|\[)')
    ctrl_re = re.compile(r'^\s*(if|for|while|switch|return|do)\b')
    stmt_re = re.compile(r'^\s*[A-Za-z_]\w*\s*\(.*\)\s*;')
    assign_re = re.compile(r'^\s*[A-Za-z_][\w\->.]*\s*=[^=]')
    is_decl = decl_re.match(first_line)
    if is_decl:
        last_decl_idx = -1
        first_stmt_idx = len(function_body)
        for i, ln in enumerate(function_body):
            if not ln.strip() or ln.strip().startswith(('/*', '//', '*')):
                continue
            if decl_re.match(ln):
                last_decl_idx = i
            elif ctrl_re.match(ln) or stmt_re.match(ln) or assign_re.match(ln):
                first_stmt_idx = i
                break
        if last_decl_idx >= 0 and last_decl_idx < first_stmt_idx:
            return (last_decl_idx + 1, f"após bloco inicial de declarações (L{last_decl_idx+1})")
        elif last_decl_idx >= 0:
            return (last_decl_idx + 1, f"após última declaração (L{last_decl_idx+1})")
        else:
            return (0, "início da função (nenhuma declaração prévia)")
    if ctrl_re.match(first_line):
        indent = len(first_line) - len(first_line.lstrip())
        last_ctrl = -1
        for i, ln in enumerate(function_body):
            if not ln.strip(): continue
            ln_indent = len(ln) - len(ln.lstrip())
            if ln_indent == indent and ctrl_re.match(ln):
                last_ctrl = i
        if last_ctrl >= 0:
            return (last_ctrl + 1, f"após último bloco de controle de nível similar (L{last_ctrl+1})")
    frag_norm = re.sub(r'\s+', ' ', first_line).strip()
    for i, ln in enumerate(function_body):
        if re.sub(r'\s+', ' ', ln).strip() == frag_norm:
            return (i + 1, "linha idêntica já existe (possível duplicata)")
    return (len(function_body), "fallback: append no fim da função")
```

### ⚡ [Anúbis] `doxoade/commands/moddify_sys/mody_noaux.py`
- **Complexity:** 114 | **Status:** stable
- **Functions:** _normalize_code, _hash_code, _scan_signature, _looks_like_declaration, _looks_like_function_head, classify_block_multiline, _parse_anchor_hint, parse_noaux, _find_code_in_file, _find_name_in_file, _find_insertion_point_for_op, _resolve_target, _write, _strip_instruction_lines, _apply_mod_body, apply_raw_block
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple
from doxoade.commands.moddify_sys.mody_fuzzy import find_target_functions, find_insertion_point_in_function
@dataclass
class RawBlock:
    path: str
    code: str
    code_hash: str = ""
    op: str = "UNKNOWN"
    name: str = ""
    sig_first_line: str = ""
    phase: int = 0
    kind: str = ""
    signature: str = ""
    anchor: Optional[str] = None
@dataclass
class RawPatch:
    blocks: List[RawBlock] = field(default_factory=list)
    parse_errors: List[str] = field(default_factory=list)
_SEPARATOR = re.compile(r'^\s*---\s*$', re.MULTILINE)
_PATH_RE = re.compile(
    r'^[\w./\\:-]+\.(c|h|py|cpp|hpp|cc|cxx|txt|md|toml|json|yaml|yml)$'
)
def _normalize_code(code: str) -> str:
    lines = [ln.rstrip() for ln in code.splitlines()]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return '\n'.join(lines)
def _hash_code(code: str) -> str:
    return hashlib.sha256(_normalize_code(code).encode('utf-8')).hexdigest()[:16]
_SIG_TERMINATOR_RE = re.compile(r'[;{]')
_FUNC_NAME_RE = re.compile(r'([A-Za-z_]\w*)\s*\(')
_INCLUDE_PATH_RE = re.compile(r'[<"]([^>"]+)[>"]')
_DEFINE_NAME_RE = re.compile(r'
_STRUCT_TAG_RE = re.compile(r'\b(?:struct|union|enum)\s+(\w+)\s*\{')
_TYPEDEF_NAME_RE = re.compile(r'\}\s*(\w+)\s*;')
_C_KEYWORDS = frozenset({
    'if', 'else', 'while', 'for', 'switch', 'do', 'return',
    'case', 'break', 'continue', 'goto', 'default', 'sizeof',
    'typedef', 'struct', 'union', 'enum',
    'static', 'extern', 'inline', 'const', 'volatile',
    'void', 'char', 'short', 'int', 'long', 'float', 'double',
    'unsigned', 'signed',
})
def _scan_signature(code: str, max_lines: int = 10) -> Tuple[str, str, Optional[str]]:
    lines = code.split('\n')
    while lines and not lines[0].strip(): lines.pop(0)
    if not lines: return ("", "", None)
    sig_parts = []
    sig_first = ""
    terminator = None
    for ln in lines[:max_lines]:
        stripped = ln.strip()
        if not stripped or stripped.startswith(('/*', '//', '*')): continue
        if not sig_first: sig_first = ln.rstrip()
        sig_parts.append(stripped)
        brace_pos = stripped.find('{')
        if brace_pos >= 0:
            before_brace = stripped[:brace_pos]
            full_before = ' '.join(sig_parts[:-1]) + ' ' + before_brace
            if '=' not in full_before:
                terminator = '{'
                break
        if ';' in stripped:
            terminator = ';'
            break
    return (' '.join(sig_parts), sig_first, terminator)
def _looks_like_declaration(sig_join: str) -> bool:
    first_paren = sig_join.find('(')
    first_eq = sig_join.find('=')
    if first_eq >= 0 and (first_paren < 0 or first_eq < first_paren): return True
    return False
def _looks_like_function_head(sig_join: str) -> bool:
    if '(' not in sig_join: return False
    if _looks_like_declaration(sig_join): return False
    m = _FUNC_NAME_RE.search(sig_join)
    if not m: return False
    name = m.group(1)
    if name in _C_KEYWORDS: return False
    return True
def classify_block_multiline(
    code: str, target_ext: str = ""
) -> Tuple[str, str, str, int]:
    sig_join, sig_first, terminator = _scan_signature(code)
    if not sig_join: return ("UNKNOWN", "", "", 0)
    if sig_join.startswith('
        m = _INCLUDE_PATH_RE.search(sig_join)
        return ("OP_ADD_INCLUDE", m.group(1) if m else "", sig_first, 1)
    if sig_join.startswith('
        m = _DEFINE_NAME_RE.search(sig_join)
        return ("OP_ADD_MACRO", m.group(1) if m else "", sig_first, 1)
    if 'typedef' in sig_join or _STRUCT_TAG_RE.search(sig_join):
        m_tag = _STRUCT_TAG_RE.search(sig_join)
        if m_tag: return ("OP_ADD_TYPE", m_tag.group(1), sig_first, 1)
        m_td = _TYPEDEF_NAME_RE.search(code)
        return ("OP_ADD_TYPE", m_td.group(1) if m_td else "", sig_first, 1)
    if terminator == ';':
        if not _looks_like_declaration(sig_join):
            m = _FUNC_NAME_RE.search(sig_join)
            if m and m.group(1) not in _C_KEYWORDS: return ("OP_ADD_PROTO", m.group(1), sig_first, 2)
    if terminator == '{':
        if _looks_like_function_head(sig_join):
            m = _FUNC_NAME_RE.search(sig_join)
            return ("OP_ADD_IMPL", m.group(1), sig_first, 1)
    if '{' in code and '}' in code: return ("OP_MOD_BODY", "", sig_first, 3)
    return ("UNKNOWN", "", sig_first, 0)
def _parse_anchor_hint(code: str) -> Tuple[Optional[str], str]:
    lines = code.split('\n')
    if lines and lines[0].strip().startswith('
        return (lines[0].split(':', 1)[1].strip(), '\n'.join(lines[1:]))
    return (None, code)
def parse_noaux(text: str, project_root: Path) -> RawPatch:
    patch = RawPatch()
    for chunk in _SEPARATOR.split(text):
        chunk = chunk.strip('\n\r')
        if not chunk.strip():
            continue
        lines = chunk.split('\n')
        path = lines[0].strip()
        if not _PATH_RE.match(path):
            patch.parse_errors.append(f"path inválido: {path[:60]}")
            continue
        rest = 1
        while rest < len(lines) and not lines[rest].strip():
            rest += 1
        if rest >= len(lines):
            patch.parse_errors.append(f"sem código: {path[:60]}")
            continue
        code = '\n'.join(lines[rest:])
        if not code.strip():
            continue
        code = _strip_instruction_lines(code)
        anchor, code_clean = _parse_anchor_hint(code)
        ext = Path(path).suffix.lower()
        op, name, sig_first, phase = classify_block_multiline(code_clean, ext)
        patch.blocks.append(RawBlock(
            path=path, code=code_clean,
            code_hash=_hash_code(code_clean),
            op=op, name=name, sig_first_line=sig_first,
            phase=phase, kind=op.lower(), anchor=anchor,
        ))
    return patch
def _find_code_in_file(code: str, file_lines: List[str]) -> Optional[int]:
    norm = _normalize_code(code)
    if not norm:
        return None
    needle = norm.split('\n')
    hay = [ln.rstrip() for ln in file_lines]
    n = len(needle)
    for i in range(len(hay) - n + 1):
        if hay[i:i + n] == needle:
            return i
    return None
def _find_name_in_file(op: str, name: str, file_lines: List[str]) -> Optional[int]:
    if not name:
        return None
    text = '\n'.join(file_lines)
    pat = None
    if op in ("OP_ADD_IMPL", "OP_ADD_PROTO"):
        pat = re.compile(r'\b' + re.escape(name) + r'\s*\(')
    elif op == "OP_ADD_TYPE":
        pat = re.compile(
            r'\b(?:struct|union|enum)\s+' + re.escape(name) + r'\b'
            r'|\}\s*' + re.escape(name) + r'\s*;'
        )
    elif op == "OP_ADD_INCLUDE":
        pat = re.compile(r'
    elif op == "OP_ADD_MACRO":
        pat = re.compile(r'
    if pat is None:
        return None
    m = pat.search(text)
    if m:
        return text[:m.start()].count('\n') + 1
    return None
def _find_insertion_point_for_op(
    op: str, name: str, file_lines: List[str]
) -> Tuple[int, str]:
    if op == "OP_ADD_INCLUDE":
        last = 0
        for i, ln in enumerate(file_lines):
            if re.match(r'
                last = i + 1
        return (last, "após último 
    if op == "OP_ADD_MACRO":
        last = 0
        for i, ln in enumerate(file_lines):
            if re.match(r'
                last = i + 1
        if last == 0:
            for i, ln in enumerate(file_lines):
                if re.match(r'
                    last = i + 1
        return (last, "após último 
    if op == "OP_ADD_TYPE":
        for i, ln in enumerate(file_lines):
            if re.search(r'\w+\s*\([^;]*\)\s*[;{]', ln):
                return (i, f"antes de 1ª função/prototype em L{i+1}")
        return (len(file_lines), "append")
    if op == "OP_ADD_PROTO":
        for i, ln in enumerate(file_lines):
            if re.search(r'/\*\s*(?:API|Public|Exports|Prototypes)\s*\*/', ln, re.IGNORECASE):
                return (i + 1, f"após seção {ln.strip()}")
        last_proto = -1
        for i, ln in enumerate(file_lines):
            if re.search(r'\w+\s*\([^;]*\)\s*;', ln):
                last_proto = i
        if last_proto >= 0:
            return (last_proto + 1, f"após último prototype (L{last_proto+1})")
        for i, ln in enumerate(file_lines):
            if re.search(r'\w+\s*\([^;]*\)\s*\{', ln) or re.search(r'\b(?:struct|union|enum)\s+\w+\s*\{', ln):
                return (i, f"antes de 1ª definição (L{i+1})")
        return (len(file_lines), "append no fim do .h")
    if op == "OP_ADD_IMPL":
        if name and '_' in name:
            prefix = name.split('_')[0] + '_'
            func_re = re.compile(r'\b(' + re.escape(prefix) + r'\w+)\s*\(')
            last_match = -1
            for i, ln in enumerate(file_lines):
                if func_re.search(ln):
                    last_match = i
            if last_match >= 0:
                depth = 0
                end = last_match
                for i in range(last_match, len(file_lines)):
                    depth += file_lines[i].count('{') - file_lines[i].count('}')
                    if depth == 0 and i > last_match:
                        end = i + 1
                        break
                return (end, f"após {prefix}* (último em L{last_match+1})")
        last_func_end = 0
        depth = 0
        in_func = False
        for i, ln in enumerate(file_lines):
            if re.search(r'\w+\s*\([^;]*\)\s*\{', ln):
                in_func = True
                depth = ln.count('{') - ln.count('}')
            elif in_func:
                depth += ln.count('{') - ln.count('}')
                if depth <= 0:
                    last_func_end = i + 1
                    in_func = False
        return (last_func_end, "append após última função")
    return (-1, f"op {op} não implementada nesta fase")
def _resolve_target(block_path: str, root: Path) -> Tuple[Optional[Path], str]:
    direct = (root / block_path.replace('\\', '/')).resolve()
    if direct.exists():
        return (direct, "")
    basename = Path(block_path).name
    candidates = [
        c for c in root.rglob(basename)
        if '.doxoade' not in str(c) and '.git' not in str(c)
    ]
    if len(candidates) == 1:
        return (candidates[0], f"resolvido → {candidates[0].relative_to(root)}")
    if len(candidates) > 1:
        rels = [str(c.relative_to(root)) for c in candidates[:5]]
        return (None, f"múltiplos: {', '.join(rels)}")
    return (None, f"não encontrado: {basename}")
def _write(
    target: Path, content: str, apply: bool,
    shadow_dir: Optional[Path], root: Path, report: dict
) -> bool:
    write_to = target
    if shadow_dir:
        try:
            rel = target.relative_to(root)
        except ValueError:
            rel = Path(target.name)
        write_to = shadow_dir / rel
        write_to.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(write_to, 'w', encoding='utf-8') as f:
            f.write(content)
        report["saved"] = not shadow_dir
        report["shadow_saved"] = bool(shadow_dir)
        return True
    except Exception as e:
        report["errors"].append(f"write: {e}")
        return False
def _strip_instruction_lines(code: str) -> str:
    _INSTRUCTION_WORDS = frozenset({
        'adicionar', 'atualizar', 'declarar', 'remover', 'modificar',
        'inserir', 'criar', 'substituir', 'alterar', 'implementar',
        'aplicar', 'usar', 'incluir', 'excluir', 'mover', 'copiar',
        'renomear', 'refatorar', 'corrigir', 'definir', 'escrever',
        'colocar', 'trocar', 'atualize', 'adicione', 'declare', 'remova',
        'insira', 'crie', 'altere', 'implemente', 'troque', 'substitua',
        'add', 'update', 'declare', 'remove', 'modify', 'insert', 'create',
        'replace', 'change', 'implement', 'apply', 'use', 'include',
        'delete', 'move', 'copy', 'rename', 'refactor', 'fix', 'write',
        'put', 'set', 'define', 'edit', 'patch', 'append', 'prepend',
        'nova', 'novo', 'novas', 'novos', 'função', 'funcao', 'funções',
        'funcoes', 'arquivo', 'arquivos', 'linha', 'linhas', 'bloco',
        'blocos', 'código', 'codigo', 'protótipo', 'prototipo',
        'declaração', 'declaracao', 'definição', 'definicao', 'trecho',
        'seção', 'secao', 'parte', 'final', 'inicio', 'início',
        'new', 'file', 'files', 'line', 'lines', 'block', 'blocks',
        'code', 'prototype', 'declaration', 'definition', 'function',
        'functions', 'section', 'part', 'end', 'beginning', 'top',
        'bottom', 'after', 'before', 'inside', 'outside', 'between',
    })
    lines = code.split('\n')
    filtered = []
    for ln in lines:
        stripped = ln.strip()
        if not stripped:
            filtered.append(ln)
            continue
        m = re.match(r'[A-Za-z\u00C0-\u00FF]+', stripped)
        if m and m.group(0).lower() in _INSTRUCTION_WORDS:
            continue  
        has_c_syntax = any(c in stripped for c in (';', '{', '}', '(', ')', '
        c_starters = ('int', 'char', 'void', 'float', 'double', 'long', 'short',
                      'unsigned', 'signed', 'const', 'static', 'extern', 'inline',
                      'struct', 'union', 'enum', 'typedef', 'if', 'else', 'for',
                      'while', 'do', 'switch', 'case', 'return', 'break', 'continue',
                      'goto', 'sizeof', '
                      '
        starts_c = any(stripped.startswith(kw) for kw in c_starters)
        if has_c_syntax or starts_c:
            filtered.append(ln)
    return '\n'.join(filtered)
def _apply_mod_body(
    block: RawBlock, root: Path, target: Path,
    apply: bool = False, shadow_dir: Optional[Path] = None,
) -> dict:
    report = {
        "path": block.path, "op": block.op, "name": block.name,
        "sig_first": block.sig_first_line, "hash": block.code_hash,
        "status": "UNKNOWN", "insert_at": None, "reason": "",
        "errors": [], "saved": False, "shadow_saved": False,
        "preview": "", "target": str(target), "candidates": [],
    }
    try:
        file_lines = target.read_text(encoding='utf-8', errors='ignore').splitlines()
    except Exception as e:
        report["errors"].append(f"read: {e}")
        return report
    pos = _find_code_in_file(block.code, file_lines)
    if pos is not None:
        report["status"] = "IDEMPOTENT"
        report["insert_at"] = pos + 1
        report["reason"] = f"bloco verbatim em L{pos + 1}"
        return report
    code_lines_idem = _normalize_code(block.code).split('\n')
    code_lines_idem = [ln.strip() for ln in code_lines_idem if ln.strip()]
    if code_lines_idem:
        file_stripped = {ln.strip() for ln in file_lines if ln.strip()}
        found_count = sum(1 for cl in code_lines_idem if cl in file_stripped)
        if found_count == len(code_lines_idem):
            report["status"] = "IDEMPOTENT"
            report["reason"] = f"todas as {len(code_lines_idem)} linhas já existem no arquivo (fuzzy)"
            return report
    code_lines = _normalize_code(_strip_instruction_lines(block.code)).split('\n')
    if block.anchor:
        from doxoade.commands.moddify_sys.mody_semantic import parse_c_functions
        funcs = parse_c_functions(file_lines)
        candidates = [
            {"name": f.name, "score": 1.0, "start_line": f.start_line,
             "end_line": f.end_line, "signature": f.signature}
            for f in funcs if f.name == block.anchor
        ]
        if not candidates:
            report["status"] = "ANCHOR_REQUIRED"
            report["errors"].append(
                f"Função '{block.anchor}' não encontrada. "
                f"Verifique o nome no 
            )
            return report
    else:
        candidates = find_target_functions(
            code_lines, file_lines, top_n=3, threshold=0.08
        )
    if not candidates:
        report["status"] = "ANCHOR_REQUIRED"
        report["errors"].append(
            "Nenhuma função-alvo encontrada (score < 0.15). "
            "Use '
        )
        return report
    report["candidates"] = [
        {"name": c["name"], "score": round(c["score"], 3)}
        for c in candidates
    ]
    best = candidates[0]
    from doxoade.commands.moddify_sys.mody_semantic import parse_c_functions
    funcs = parse_c_functions(file_lines)
    target_func = None
    for f in funcs:
        if f.name == best["name"]:
            target_func = f
            break
    if target_func is None:
        report["status"] = "ANCHOR_REQUIRED"
        report["errors"].append(
            f"Função '{best['name']}' não localizada no parse estrutural."
        )
        return report
    func_body = target_func.body_lines
    rel_idx, why = find_insertion_point_in_function(code_lines, func_body)
    func_start_0 = target_func.start_line - 1
    brace_line_in_body = 0
    for _bi, _bl in enumerate(func_body):
        if '{' in _bl:
            brace_line_in_body = _bi
            break
    effective_rel = max(rel_idx, brace_line_in_body + 1)
    abs_insert = func_start_0 + effective_rel
    report["insert_at"] = abs_insert + 1
    report["reason"] = (
        f"em '{best['name']}' (score={best['score']:.3f}) — {why}"
    )
    sep = ['']
    new_lines = (
        file_lines[:abs_insert] + sep + code_lines + [''] +
        file_lines[abs_insert:]
    )
    new_content = '\n'.join(new_lines).rstrip() + '\n'
    ps = max(0, abs_insert - 2)
    pe = min(len(new_lines), abs_insert + len(code_lines) + 3)
    report["preview"] = '\n'.join(
        f"  {i+1:4d} | {new_lines[i]}" for i in range(ps, pe)
    )
    if target.suffix.lower() in ('.c', '.h', '.cpp', '.hpp', '.cc', '.cxx'):
        try:
            from doxoade.commands.moddify_sys.mody_patch import PatchSurgeon
            err = PatchSurgeon._validate_brace_balance(new_content, target)
            if err:
                report["status"] = "BRACE_FAIL"
                report["errors"].append(err)
                return report
        except Exception:
            pass
    if apply or shadow_dir:
        if _write(target, new_content, apply, shadow_dir, root, report):
            report["status"] = "APPLIED" if apply else "APPLICABLE"
    else:
        report["status"] = "APPLICABLE"
    return report
def apply_raw_block(
    block: RawBlock, root: Path,
    apply: bool = False,
    shadow_dir: Optional[Path] = None,
) -> dict:
    report = {
        "path": block.path,
        "op": block.op,
        "name": block.name,
        "sig_first": block.sig_first_line,
        "hash": block.code_hash,
        "status": "UNKNOWN",
        "insert_at": None,
        "reason": "",
        "errors": [],
        "saved": False,
        "shadow_saved": False,
        "preview": "",
        "target": "",
    }
    if block.phase == 3:
        target, msg = _resolve_target(block.path, root)
        if target is None:
            report["status"] = "PATH_FAIL"
            report["errors"].append(msg)
            return report
        report["target"] = str(target)
        if msg: report["reason"] = msg
        if not target.exists():
            report["status"] = "PATH_FAIL"
            report["errors"].append(f"arquivo não existe: {block.path}")
            return report
        return _apply_mod_body(block, root, target, apply=apply, shadow_dir=shadow_dir)
    if block.phase == 0:
        report["status"] = "UNKNOWN_OP"
        report["errors"].append("classifier não reconheceu o bloco")
        return report
    target, msg = _resolve_target(block.path, root)
    if target is None:
        report["status"] = "PATH_FAIL"
        report["errors"].append(msg)
        return report
    report["target"] = str(target)
    if msg:
        report["reason"] = msg
    if not target.exists():
        report["status"] = "NOVO_ARQUIVO"
        content = _normalize_code(block.code) + '\n'
        if apply or shadow_dir:
            _write(target, content, apply, shadow_dir, root, report)
        return report
    try:
        file_lines = target.read_text(encoding='utf-8', errors='ignore').splitlines()
    except Exception as e:
        report["errors"].append(f"read: {e}")
        return report
    pos = _find_code_in_file(block.code, file_lines)
    if pos is not None:
        report["status"] = "IDEMPOTENT"
        report["insert_at"] = pos + 1
        report["reason"] = f"bloco verbatim em L{pos + 1}"
        return report
    name_pos = _find_name_in_file(block.op, block.name, file_lines)
    if name_pos is not None:
        report["status"] = "IDEMPOTENT"
        report["insert_at"] = name_pos
        report["reason"] = f"nome '{block.name}' já em L{name_pos}"
        return report
    insert_at, why = _find_insertion_point_for_op(
        block.op, block.name, file_lines
    )
    report["reason"] = why
    if insert_at < 0:
        report["status"] = "ANCHOR_REQUIRED"
        report["errors"].append(why)
        return report
    report["insert_at"] = insert_at + 1
    code_lines = _normalize_code(block.code).split('\n')
    sep = ['', ''] if block.op == "OP_ADD_IMPL" and insert_at > 0 else ['']
    if insert_at == 0:
        sep = []
    new_lines = (
        file_lines[:insert_at] + sep + code_lines + [''] +
        file_lines[insert_at:]
    )
    new_content = '\n'.join(new_lines).rstrip() + '\n'
    ps = max(0, insert_at - 2)
    pe = min(len(new_lines), insert_at + len(code_lines) + 3)
    report["preview"] = '\n'.join(
        f"  {i+1:4d} | {new_lines[i]}" for i in range(ps, pe)
    )
    if target.suffix.lower() in ('.c', '.h', '.cpp', '.hpp', '.cc', '.cxx'):
        try:
            from doxoade.commands.moddify_sys.mody_patch import PatchSurgeon
            err = PatchSurgeon._validate_brace_balance(new_content, target)
            if err:
                report["status"] = "BRACE_FAIL"
                report["errors"].append(err)
                return report
        except Exception:
            pass
    if apply or shadow_dir:
        if _write(target, new_content, apply, shadow_dir, root, report):
            report["status"] = "APPLIED" if apply else "APPLICABLE"
    else:
        report["status"] = "APPLICABLE"
    return report
```

### ⚡ [Anúbis] `doxoade/commands/moddify_sys/mody_normalize.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** _fix_mojibake, normalize_diff_text

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
ANSI_RE = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')
BOM = '\ufeff'
_MOJIBAKE = {
    '\u251c\u00ba': '\u00e7',   
    '\u251c\u00fa': '\u00e3',   
    '\u251c\u00ed': '\u00ed',   
    '\u251c\u00b7': '\u00f3',   
    '\u251c\u2310': '\u00e9',   
    '\u251c\u00e0': '\u00e0',   
    '\u251c\u00ea': '\u00ea',   
    '\u251c\u00f4': '\u00f4',   
    '\u251c\u00f5': '\u00f5',   
    '\u251c\u00fc': '\u00fc',   
    '\u0413\u00a7': '\u00e7',   
    '\u0413\u0403': '\u00e3',   
    '\u0413\u00a9': '\u00e9',   
    '\u0413\u0406': '\u00ed',   
    '\u0413\u0407': '\u00f3',   
    '\u00c3\u00a7': '\u00e7',   
    '\u00c3\u00a3': '\u00e3',   
    '\u00c3\u00a9': '\u00e9',   
    '\u0432\u201d\u2013': '\u2500',   
    '\u0432\u201d\u2014': '\u2500',   
    '\u0432\u2013': '\u2502',         
    '\u0440\u04b9': ' ',
}
_BAD_MARKERS = (
    '\u251c', '\u2510', '\u250c', '\u2514', '\u2518',
    '\u252c', '\u2534', '\u253c',
    '\u0413', '\u0496',
    '\u0432\u201d',
)
def _fix_mojibake(t: str) -> str:
    if not t:
        return t
    for bad in sorted(_MOJIBAKE, key=len, reverse=True):
        if bad in t:
            t = t.replace(bad, _MOJIBAKE[bad])
    if not any(m in t for m in _BAD_MARKERS):
        return t
    for enc in ('cp1251', 'cp437', 'cp850', 'cp1252', 'latin-1'):
        try:
            cand = t.encode(enc).decode('utf-8')
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
        cand_bad = sum(1 for m in _BAD_MARKERS if m in cand)
        t_bad = sum(1 for m in _BAD_MARKERS if m in t)
        if cand_bad < t_bad:
            return cand
    return t
def normalize_diff_text(raw: str) -> str:
    t = raw.lstrip(BOM)
    t = ANSI_RE.sub('', t)
    t = _fix_mojibake(t)
    t = t.replace('\r\n', '\n').replace('\r', '\n')
    return t
```

### ⚡ [Anúbis] `doxoade/commands/moddify_sys/mody_parsers.py`
- **Complexity:** 13 | **Status:** stable
- **Functions:** register, detect_and_parse, confidence, parse, confidence, parse, confidence, parse, confidence, parse, confidence, parse, confidence, parse
- **⚠️ Technical Debt:** 1 tags, 0 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from pathlib import Path
from typing import List, Optional, Protocol, Tuple, Type, runtime_checkable
@runtime_checkable
class Parser(Protocol):
    name: str
    def confidence(self, text: str) -> float: ...
    def parse(self, text: str, root: Path) -> list: ...
_REGISTRY: List[Type] = []
def register(cls):
    _REGISTRY.append(cls)
    return cls
@register
class UnifiedParser:
    name = "unified"
    def confidence(self, text: str) -> float:
        if re.search(r'^diff --git ', text, re.M): return 1.0
        if re.search(r'^--- [ab]/', text, re.M) and \
           re.search(r'^\+\+\+ [ab]/', text, re.M):
            return 0.95
        if re.search(r'^--- \S', text, re.M) and \
           re.search(r'^\+\+\+ \S', text, re.M):
            return 0.8
        return 0.0
    def parse(self, text: str, root: Path):
        from doxoade.commands.moddify_sys.mody_patch import UnifiedDiffParser
        return UnifiedDiffParser.parse(text, root)
@register
class DecoratedPipeParser:
    name = "decorated-pipe"
    def confidence(self, text: str) -> float:
        pipes = len(re.findall(r'^\s*[-+]\s*\|\s', text, re.M))
        if pipes >= 2: return 0.85
        hints = len(re.findall(r'Mudan[çc]as perto da linha', text, re.I))
        if hints >= 1: return 0.75
        return 0.0
    def parse(self, text: str, root: Path):
        from doxoade.commands.moddify_sys.mody_freestyle import (
            FreestyleDiffParser,
        )
        return FreestyleDiffParser.parse(text, root)
@register
class MarkdownFenceParser:
    name = "markdown-fence"
    def confidence(self, text: str) -> float:
        return 0.7 if re.search(r'```(?:diff|patch)\n', text) else 0.0
    def parse(self, text: str, root: Path):
        out = []
        for block in re.findall(r'```(?:diff|patch)\n(.*?)```', text, re.S):
            out.extend(UnifiedParser().parse(block, root))
        return out
@register
class NumberedPaddingParser:
    name = "numbered-padding"
    def confidence(self, text: str) -> float:
        hits = len(re.findall(r'^\s*\d+\s*[|:]\s*[-+ ]', text, re.M))
        return 0.7 if hits >= 2 else 0.0
    def parse(self, text: str, root: Path):
        stripped = re.sub(r'^\s*\d+\s*[|:]\s?', '', text, flags=re.M)
        return UnifiedParser().parse(stripped, root)
@register
class LoosePairsParser:
    name = "loose-pairs"
    def confidence(self, text: str) -> float:
        hits = len(re.findall(r'^\s*(?:DE|PARA|OLD|NEW):', text, re.M))
        return 0.5 if hits >= 2 else 0.0
    def parse(self, text: str, root: Path):
        return []  
def detect_and_parse(
    raw: str, root: Path, force: Optional[str] = None
) -> Tuple[list, str, float]:
    from doxoade.commands.moddify_sys.mody_normalize import normalize_diff_text
    text = normalize_diff_text(raw)
    cands = []
    for cls in _REGISTRY:
        p = cls()
        if force and p.name != force:
            continue
        c = p.confidence(text)
        if c > 0:
            cands.append((c, p))
    cands.sort(key=lambda t: -t[0])
    for conf, parser in cands:
        try:
            patches = parser.parse(text, root)
        except Exception:
            continue
        if any(getattr(p, "hunks", None) for p in patches):
            return patches, parser.name, conf
    for conf, parser in cands:
        try:
            patches = parser.parse(text, root)
        except Exception:
            continue
        if patches:
            return patches, parser.name, conf
    return [], "none", 0.0
````

### ⚡ [Zeus] `doxoade/commands/moddify_sys/mody_patch.py`
- **Complexity:** 303 | **Status:** stable
- **Functions:** mod_patch, mod_replace, clean_target_path, parse, _normalize_line, _is_idempotent_hunk, _desconcatenate_line, _desconcatenate_context, _desconcatenate_context, _triangulate_addition, _would_create_duplicate, _validate_partial_syntax, _find_removal_anchor, find_hunk_location, _validate_brace_balance, _validate_module_compile, _preflight_analysis, _find_post_anchor, _apply_single_hunk, simulate_or_apply, _collect_headers, _run_phase, _hash_file, _count_lines_file, _try_compile_shadow, _distance
- **⚠️ Technical Debt:** 0 tags, 7 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import shutil
import subprocess
import compileall as _compileall
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
import click
try:
    from doxoade.tools.doxcolors import Fore, Style
except Exception:
    class Fore:
        GREEN = '\033[92m'; RED = '\033[91m'; YELLOW = '\033[93m'; CYAN = '\033[96m'; MAGENTA = '\033[95m'; DIM = '\033[2m'; RESET = '\033[0m'
    class Style:
        BRIGHT = '\033[1m'; RESET_ALL = '\033[0m'
try:
    from doxoade.chronos import chronos_recorder
except Exception:
    chronos_recorder = None
from doxoade.commands.moddify_sys import mody_triangulation
@dataclass
class PatchLine:
    kind: str       
    text: str
@dataclass
class Hunk:
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    header_ctx: str
    lines: List[PatchLine] = field(default_factory=list)
@dataclass
class FilePatch:
    raw_old_path: str
    raw_new_path: str
    target_path: Optional[Path] = None
    is_new_file: bool = False          
    hunks: List[Hunk] = field(default_factory=list)
    parse_errors: List[str] = field(default_factory=list)
class UnifiedDiffParser:
    RE_HUNK_HEADER = re.compile(r'^@@\s+-(\d+)(?:,(\d+))?\s+\+(\d+)(?:,(\d+))?\s+@@(.*)$')
    @classmethod
    def clean_target_path(cls, raw: str) -> str:
        p = raw.strip().strip('"\'')
        p = p.split('\t')[0].strip()
        p = p.replace('\\', '/')
        if p.startswith(('a/', 'b/')):
            p = p[2:]
        return p
    @classmethod
    def parse(cls, diff_text: str, project_root: Path) -> List[FilePatch]:
        patches: List[FilePatch] = []
        current_patch: Optional[FilePatch] = None
        current_hunk: Optional[Hunk] = None
        lines = diff_text.splitlines()
        i = 0
        n = len(lines)
        while i < n:
            line = lines[i]
            if not line.startswith(('diff --git', 'index ', 'similarity ', 'new file mode', 'deleted file mode')):
                if line.startswith('--- ') and i + 1 < n and lines[i + 1].startswith('+++ '):
                    old_raw = line[4:].strip()
                    new_raw = lines[i + 1][4:].strip()
                    is_new_file = (old_raw == '/dev/null')
                    target_str = cls.clean_target_path(new_raw if new_raw != '/dev/null' else old_raw)
                    resolved = (project_root / target_str).resolve()
                    current_patch = FilePatch(
                        raw_old_path=old_raw,
                        raw_new_path=new_raw,
                        target_path=resolved,
                        is_new_file=is_new_file,   
                    )
                    patches.append(current_patch)
                    current_hunk = None
                    i += 2
                    continue
                m = cls.RE_HUNK_HEADER.match(line)
                if m and current_patch is not None:
                    try:
                        current_hunk = Hunk(
                            old_start=int(m.group(1)),
                            old_count=int(m.group(2)) if m.group(2) else 1,
                            new_start=int(m.group(3)),
                            new_count=int(m.group(4)) if m.group(4) else 1,
                            header_ctx=m.group(5).strip()
                        )
                        current_patch.hunks.append(current_hunk)
                    except (ValueError, TypeError):
                        current_patch.parse_errors.append(
                            f"Hunk com cabecalho invalido (nao numerico): {line[:60]}"
                        )
                        current_hunk = None
                    i += 1
                    continue
                if current_hunk is not None:
                    if line.startswith(('+', '-', ' ')):
                        current_hunk.lines.append(PatchLine(kind=line[0], text=line[1:]))
                    elif line == '':
                        current_hunk.lines.append(PatchLine(kind=' ', text=''))
                    elif line.startswith('\\ No newline at end of file'):
                        pass
                    else:
                        if not line.startswith(('diff --git', 'index ', 'similarity ', 'new file mode', 'deleted file mode')):
                            current_patch.parse_errors.append(f"Linha ignorada no diff: {line[:60]}")
            i += 1
        return patches
class PatchSurgeon:
    _checkshot_args: Optional[List[str]] = None
    _checkshot_keep: bool = False
    @staticmethod
    def _normalize_line(line: str) -> str:
        line = line.rstrip('\r\n').rstrip()
        line = re.sub(r'\s*(?:
        return re.sub(r'\s+', ' ', line).strip()
    @classmethod
    def _is_idempotent_hunk(cls, file_lines, hunk) -> Tuple[bool, str]:
        norm_file = [cls._normalize_line(l) for l in file_lines]
        file_set = set(norm_file)
        plus  = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind == '+']
        minus = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind == '-']
        has_ctx = any(pl.kind == ' ' for pl in hunk.lines)
        plus_n  = [p for p in plus if p]
        minus_n = [m for m in minus if m]
        if minus_n and not plus and not has_ctx:
            if all(m not in file_set for m in minus_n):
                return True, "Deleção pura: linhas ausentes do arquivo."
        if plus_n and not minus and not has_ctx:
            if all(p in file_set for p in plus_n):
                return True, "Adição pura: linhas já presentes no arquivo."
        if plus_n and minus_n:
            add_ok = all(p in file_set for p in plus_n)
            rem_ok = all(m not in file_set for m in minus_n)
            if add_ok and rem_ok:
                return True, "Misto: '-' ausentes e '+' presentes."
        if plus_n:
            block = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind in (' ', '+')]
            if len(block) >= 2:
                n = len(block)
                for cand in range(len(norm_file) - n + 1):
                    if norm_file[cand:cand + n] == block:
                        return True, "Bloco completo já presente no arquivo."
        if minus_n and not plus_n and has_ctx:
            if all(m not in file_set for m in minus_n if m):
                ctx_norms = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind == ' ']
                ctx_norms = [c for c in ctx_norms if c]
                if ctx_norms and any(c in file_set for c in ctx_norms):
                    return True, "Remoção pura com contexto: removals ausentes."
        return False, ""
    @classmethod
    def _desconcatenate_line(cls, line: str, indent_unit: str = "    ") -> List[str]:
        stripped = line.strip()
        if not stripped:
            return [line]
        m = re.match(r'^(\s*)([^:]+:)\s*(.+)$', line)
        if not m:
            return [line]
        indent = m.group(1)
        header = m.group(2).strip()
        body = m.group(3).strip()
        if (header.endswith('{') or header.endswith('[') or 
            '=' in header or 
            (':' in body and '{' in body)):
            return [line]
        valid_headers = ('def ', 'class ', 'if ', 'elif ', 'else', 'for ', 'while ', 
                        'with ', 'try', 'except ', 'finally')
        if not any(header.startswith(kw) for kw in valid_headers):
            return [line]
        return [
            f"{indent}{header}",
            f"{indent}{indent_unit}{body}",
        ]
    @classmethod
    def _desconcatenate_context(cls, hunk: Hunk, indent_unit: str = "    ") -> List[str]:
        result = []
        for pl in hunk.lines:
            if pl.kind == ' ':
                expanded = cls._desconcatenate_line(pl.text, indent_unit)
                result.extend(expanded)
            else:
                result.append(pl.text)
        return result
    @classmethod
    def _desconcatenate_context(cls, hunk: Hunk, indent_unit: str = "    ") -> List[str]:
        result = []
        for pl in hunk.lines:
            if pl.kind == ' ':
                expanded = cls._desconcatenate_line(pl.text, indent_unit)
                result.extend(expanded)
            else:
                result.append(pl.text)
        return result
    @classmethod
    def _triangulate_addition(
        cls, file_lines: List[str], hunk: Hunk, target_idx: int, max_offset: int = 200
    ) -> Tuple[Optional[int], int, str, int, List[int]]:
        norm_file = [cls._normalize_line(l) for l in file_lines]
        total_file = len(file_lines)
        context_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == ' ']
        plus_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == '+']
        if not context_indices:
            return (target_idx, 0, 'ADD_ONLY', 0, [target_idx])
        first_plus = plus_indices[0]
        pre_context_indices = [i for i in context_indices if i < first_plus]
        post_context_indices = [i for i in context_indices if i > first_plus]
        def _collect_headers(indices):
            headers = []
            for i in indices:
                expanded = cls._desconcatenate_line(hunk.lines[i].text)
                for l in expanded:
                    norm = cls._normalize_line(l)
                    if not norm:
                        continue
                    if not l.startswith('    '):
                        headers.append(norm)
            return headers
        pre_headers = _collect_headers(pre_context_indices)
        post_headers = _collect_headers(post_context_indices)
        if pre_headers:
            pre_matches = []
            for cand in range(total_file - len(pre_headers) + 1):
                if norm_file[cand:cand + len(pre_headers)] == pre_headers:
                    pre_matches.append(cand)
            if pre_matches:
                pre_matches.sort(key=lambda c: abs(c - target_idx))
                pre_loc = pre_matches[0]
                pre_end = pre_loc + len(pre_headers)
                post_loc_found = None
                if post_headers:
                    for cand in range(pre_end, total_file - len(post_headers) + 1):
                        if norm_file[cand:cand + len(post_headers)] == post_headers:
                            post_loc_found = cand
                            break
                if post_loc_found is not None and post_loc_found >= pre_end:
                    return (
                        post_loc_found, post_loc_found - target_idx,
                        'ADD_ONLY_BOTH_ANCHORS', 0, [post_loc_found]
                    )
                best = pre_end
                body_indent = None
                if best < total_file:
                    raw_line = file_lines[best]
                    if raw_line.strip():
                        indent_len = len(raw_line) - len(raw_line.lstrip())
                        if indent_len > 0:
                            body_indent = ' ' * indent_len
                if body_indent:
                    while best < total_file and file_lines[best].startswith(body_indent):
                        best += 1
                while best < total_file and not norm_file[best]:
                    best += 1
                if post_loc_found is not None and best > post_loc_found:
                    best = post_loc_found
                return (best, best - target_idx, 'ADD_ONLY_PRE_HEADER', 0, pre_matches[:5])
        if post_headers:
            post_matches = []
            for cand in range(total_file - len(post_headers) + 1):
                if norm_file[cand:cand + len(post_headers)] == post_headers:
                    post_matches.append(cand)
            if post_matches:
                post_matches.sort(key=lambda c: abs(c - target_idx))
                best = post_matches[0]
                return (best, best - target_idx, 'ADD_ONLY_POST_HEADER', 0, post_matches[:5])
        desconcatenated_full = []
        for i in context_indices:
            expanded = cls._desconcatenate_line(hunk.lines[i].text)
            desconcatenated_full.extend([cls._normalize_line(l) for l in expanded])
        all_matches = []
        for cand in range(total_file - len(desconcatenated_full) + 1):
            if norm_file[cand:cand + len(desconcatenated_full)] == desconcatenated_full:
                all_matches.append(cand)
        if all_matches:
            all_matches.sort(key=lambda c: abs(c - target_idx))
            best = all_matches[0]
            insert_offset = 0
            for i in context_indices:
                if i < first_plus:
                    expanded = cls._desconcatenate_line(hunk.lines[i].text)
                    insert_offset += len(expanded)
            insert_loc = best + insert_offset
            return (insert_loc, insert_loc - target_idx, 'ADD_ONLY_CTX_DESCONC', 0, all_matches[:5])
        if context_indices and len(context_indices) >= 2:
            return (None, 0, 'NONE', 0, [])
        return (target_idx, 0, 'ADD_ONLY_FALLBACK', 0, [target_idx])
    @classmethod
    def _would_create_duplicate(
        cls,
        file_lines: List[str],
        loc: int,
        replacement: List[str],
    ) -> bool:
        norm_repl = [cls._normalize_line(l) for l in replacement]
        if len(norm_repl) < 2:
            return False
        total = len(file_lines)
        n = len(norm_repl)
        if n > total:
            return False
        for cand in range(0, total - n + 1):
            if cand <= loc < cand + n:
                continue
            block = [cls._normalize_line(file_lines[cand + i]) for i in range(n)]
            if block == norm_repl:
                return True
        return False
    @classmethod
    def _validate_partial_syntax(
        cls, new_content: str, target_path: Path
    ) -> Optional[str]:
        if not target_path or target_path.suffix.lower() != ".py":
            return None
        try:
            compile(new_content, str(target_path), "exec")
            return None
        except SyntaxError as e_full:
            if e_full.lineno:
                try:
                    prefix = "\n".join(new_content.splitlines()[: e_full.lineno - 1])
                    if prefix.strip():
                        compile(prefix, str(target_path), "exec")
                        return None
                except SyntaxError:
                    pass
                except Exception:
                    pass
            return f"SyntaxError em L{e_full.lineno}: {e_full.msg}"
        except Exception as e:
            return f"Erro inesperado ao validar sintaxe: {e}"
    @classmethod
    def _find_removal_anchor(
        cls, file_lines: List[str], hunk: Hunk, max_offset: int = 200
    ) -> Tuple[Optional[int], int, str, int, List[int]]:
        removals = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind == '-']
        total_file = len(file_lines)
        norm_file = [cls._normalize_line(l) for l in file_lines]
        target_idx = max(0, hunk.old_start - 1)
        if not removals:
            return mody_triangulation.find_addition_location(
                file_lines, hunk, target_idx, max_offset
            )
        removal_len = len(removals)
        if removal_len > total_file:
            return (None, 0, 'NONE', 0, [])
        all_matches: List[int] = []
        for cand in range(total_file - removal_len + 1):
            if norm_file[cand : cand + removal_len] == removals:
                all_matches.append(cand)
        if len(all_matches) == 1:
            loc = all_matches[0]
            return (loc, loc - target_idx, 'EXACT', removal_len, [loc])
        if len(all_matches) > 1:
            def _distance(cand: int) -> int:
                return abs(cand - target_idx)
            all_matches.sort(key=_distance)
            best = all_matches[0]
            if _distance(best) <= max_offset:
                return (
                    best, best - target_idx, 'EXACT_MULTI', removal_len,
                    all_matches[:5],   
                )
            return (
                best, best - target_idx, 'EXACT_MULTI', removal_len,
                all_matches[:5],
            )
        best_len = 0
        best_loc: Optional[int] = None
        for cand in range(total_file):
            streak = 0
            for i in range(removal_len):
                if cand + i < total_file and norm_file[cand + i] == removals[i]:
                    streak += 1
                else:
                    break
            if streak > best_len:
                best_len = streak
                best_loc = cand
                if best_len == removal_len:
                    break
        threshold = max(2, int(removal_len * 0.5))
        if best_len >= threshold and best_loc is not None:
            return (best_loc, best_loc - target_idx, 'PARTIAL', best_len, [best_loc])
        return (None, 0, 'NONE', best_len if best_len > 0 else 0, [])
    @classmethod
    def find_hunk_location(
        cls, file_lines: List[str], hunk: Hunk, max_offset: int = 200
    ) -> Tuple[Optional[int], int, str, int, List[int]]:
        return cls._find_removal_anchor(file_lines, hunk, max_offset=max_offset)
    @classmethod
    def _validate_brace_balance(cls, content: str, target_path: Path) -> Optional[str]:
        if not target_path:
            return None
        if target_path.suffix.lower() not in ('.c', '.h', '.cpp', '.hpp', '.cc', '.cxx'):
            return None
        import re as _re
        s = _re.sub(r'/\*.*?\*/', '', content, flags=_re.DOTALL)
        s = _re.sub(r'//[^\n]*', '', s)
        s = _re.sub(r'"(?:\\.|[^"\\])*"', '""', s)
        s = _re.sub(r"'(?:\\.|[^'\\])*'", "''", s)
        opens = s.count('{')
        closes = s.count('}')
        if opens != closes:
            return f"Brace mismatch: {opens} '{{' vs {closes} '}}' (delta {opens - closes:+d})"
        return None
    @classmethod
    def _validate_module_compile(cls, content: str, target_path: Path) -> Optional[str]:
        if not target_path or target_path.suffix.lower() != ".py":
            return None
        import py_compile, tempfile
        try:
            with tempfile.NamedTemporaryFile(suffix='.py', delete=False, mode='w', encoding='utf-8') as tf:
                tf.write(content)
                tf_path = tf.name
            py_compile.compile(tf_path, doraise=True, cfile=None)
            Path(tf_path).unlink(missing_ok=True)
            return None
        except py_compile.PyCompileError as e:
            return f"PyCompileError: {e.msg}"
        except Exception as e:
            return f"compile falhou: {e}"
    @classmethod
    def _preflight_analysis(
        cls, file_lines: List[str], patch: FilePatch
    ) -> Dict:
        result = {
            "hunks": [],
            "will_corrupt": False,
            "safe_to_apply": True,
        }
        applied_ranges: List[Tuple[int, int, int]] = []
        hunks_sorted = sorted(enumerate(patch.hunks, start=1), key=lambda x: x[1].old_start, reverse=True)
        for idx, hunk in hunks_sorted:
            classification = {"idx": idx, "status": "UNKNOWN", "loc": None,
                            "reason": "", "partial_dup_score": 0.0}
            replacement_block = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind in (' ', '+')]
            already_applied = False
            if len(replacement_block) >= 2:
                for cand in range(len(file_lines) - len(replacement_block) + 1):
                    block = [cls._normalize_line(file_lines[cand + i]) for i in range(len(replacement_block))]
                    if block == replacement_block:
                        already_applied = True
                        classification["loc"] = cand
                        break
            if already_applied:
                classification["status"] = "ALREADY_APPLIED"
                classification["reason"] = "Bloco já presente no arquivo."
                result["hunks"].append(classification)
                continue
            loc, offset, match_type, contig_len, candidates = cls.find_hunk_location(file_lines, hunk)
            if match_type == 'NONE':
                classification["status"] = "WILL_CONFLICT"
                classification["reason"] = f"Contexto insuficiente ({contig_len} linhas)."
                result["will_corrupt"] = True
                result["safe_to_apply"] = False
                result["hunks"].append(classification)
                continue
            classification["loc"] = loc
            new_start = loc
            new_end = loc + sum(1 for pl in hunk.lines if pl.kind in (' ', '-'))
            overlap = None
            for prev_start, prev_end, prev_idx in applied_ranges:
                if new_start < prev_end and new_end > prev_start:
                    overlap = (prev_start, prev_end, prev_idx)
                    break
            if overlap is not None:
                classification["status"] = "WILL_CONFLICT"
                classification["reason"] = (
                    f"Sobreposição com hunk 
                    f"(L{overlap[0]+1}-L{overlap[1]})."
                )
                result["will_corrupt"] = True
                result["safe_to_apply"] = False
                result["hunks"].append(classification)
                continue
            plus_lines = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind == '+']
            if plus_lines:
                expected_old_len = sum(1 for pl in hunk.lines if pl.kind in (' ', '-'))
                hunk_range = set(range(loc, loc + expected_old_len))
                already_in_file = 0
                for plus in plus_lines:
                    if len(plus) < 5:
                        continue
                    for i, line in enumerate(file_lines):
                        if i in hunk_range:
                            continue
                        if cls._normalize_line(line) == plus:
                            already_in_file += 1
                            break
                dup_score = already_in_file / max(1, len(plus_lines))
                classification["partial_dup_score"] = dup_score
                if dup_score >= 0.5:
                    classification["status"] = "WILL_DUPLICATE"
                    classification["reason"] = (
                        f"{already_in_file}/{len(plus_lines)} linhas de adição "
                        f"já existem no arquivo (fix parcialmente aplicado)."
                    )
                    result["will_corrupt"] = True
                    result["safe_to_apply"] = False
                    result["hunks"].append(classification)
                    continue
            classification["status"] = "WILL_APPLY"
            classification["reason"] = f"Contexto {match_type} em L{loc+1}."
            applied_ranges.append((new_start, new_end, idx))
            result["hunks"].append(classification)
        return result
    @classmethod
    def _find_post_anchor(
        cls, file_lines: List[str], hunk: Hunk, loc: int
    ) -> Optional[int]:
        context_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == ' ']
        plus_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == '+']
        if not plus_indices:
            return None
        first_plus = plus_indices[0]
        post_context_indices = [i for i in context_indices if i > first_plus]
        if not post_context_indices:
            return None
        post_headers = []
        for i in post_context_indices:
            expanded = cls._desconcatenate_line(hunk.lines[i].text)
            for l in expanded:
                norm = cls._normalize_line(l)
                if not norm:
                    continue
                if not l.startswith('    '):
                    post_headers.append(norm)
        if not post_headers:
            return None
        norm_file = [cls._normalize_line(l) for l in file_lines]
        total_file = len(file_lines)
        for cand in range(loc, total_file - len(post_headers) + 1):
            if norm_file[cand:cand + len(post_headers)] == post_headers:
                return cand
        return None
    @classmethod
    def _apply_single_hunk(
        cls,
        modified_lines: List[str],
        hunk: Hunk,
        loc: int,
        match_type: str,
        contig_len: int,
        replacement: List[str],
    ) -> Tuple[List[str], int]:
        expected_old_len = sum(1 for pl in hunk.lines if pl.kind in (' ', '-'))
        if match_type == 'PARTIAL':
            effective_old_len = contig_len
        elif match_type.startswith('ADD_ONLY'):
            effective_old_len = 0
        else:
            effective_old_len = expected_old_len
        modified_lines[loc:loc + effective_old_len] = replacement
        return modified_lines, effective_old_len
    @classmethod
    def simulate_or_apply(
        cls,
        patch: FilePatch,
        apply: bool = False,
        root: Path = None,
        run_checkshot: bool = True,
        force: bool = False,
        shadow_dir: Optional[Path] = None,   
    ) -> Dict:
        report = {
            "target": str(patch.target_path),
            "hunks_total": len(patch.hunks),
            "hunks_applied": 0,
            "hunks_failed": 0,
            "errors": list(patch.parse_errors),
            "details": [],
            "syntax_ok": True,
            "check_analysis": "",
            "checkshot": None,
        }
        _rel_name = (
            str(patch.target_path.relative_to(root))
            if (patch.target_path and root and patch.target_path.is_relative_to(root))
            else (str(patch.target_path) if patch.target_path else "unknown")
        )
        if patch.is_new_file:
            new_lines = []
            for hunk in patch.hunks:
                for pl in hunk.lines:
                    if pl.kind in (' ', '+'):
                        new_lines.append(pl.text + '\n')
            new_content = ''.join(new_lines)
            if patch.target_path.parent and not patch.target_path.parent.exists():
                patch.target_path.parent.mkdir(parents=True, exist_ok=True)
            write_target = patch.target_path
            if shadow_dir:
                try: rel = patch.target_path.relative_to(root)
                except (ValueError, AttributeError): rel = Path(patch.target_path.name)
                write_target = shadow_dir / rel
                write_target.parent.mkdir(parents=True, exist_ok=True)
            if apply or shadow_dir:
                with open(write_target, 'w', encoding='utf-8') as f: f.write(new_content)
                if apply and not shadow_dir: report["saved"] = True
                else: report["shadow_saved"] = True; report["shadow_path"] = str(write_target)
            report["details"].append({
                "hunk": 0, "status": "ARQUIVO CRIADO",
                "reason": f"{len(new_lines)} linhas escritas",
            })
            report["hunks_applied"] = 1   
            return report
        if not patch.target_path or not patch.target_path.exists():
            report["errors"].append(f"Arquivo alvo não encontrado: {patch.target_path}")
            return report
        try:
            with open(patch.target_path, 'r', encoding='utf-8', errors='ignore') as f:
                working_lines = f.readlines()
        except Exception as e:
            report["errors"].append(f"Falha ao ler arquivo: {e}")
            return report
        original_content = "".join(working_lines)
        modified_lines = list(working_lines)
        applied_ranges = []
        for idx, hunk in enumerate(patch.hunks, start=1):
            last_minus_idx = -1
            for _i, _pl in enumerate(hunk.lines):
                if _pl.kind == '-':
                    last_minus_idx = _i
            if last_minus_idx == -1:
                replacement = []
                for pl in hunk.lines:
                    if pl.kind == '+':
                        expanded = cls._desconcatenate_line(pl.text)
                        for l in expanded:
                            replacement.append(l + '\n')
            else:
                replacement = []
                for _i, pl in enumerate(hunk.lines):
                    if _i > last_minus_idx and pl.kind in (' ', '+'):
                        if pl.kind == '+':
                            expanded = cls._desconcatenate_line(pl.text)
                            for l in expanded:
                                replacement.append(l + '\n')
                        else:
                            replacement.append(pl.text + '\n')
            expected_replacement_block = [
                cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind in (' ', '+')
            ]
            if expected_replacement_block and len(expected_replacement_block) >= 2:
                already_applied = False
                for cand in range(len(modified_lines) - len(expected_replacement_block) + 1):
                    block = [
                        cls._normalize_line(modified_lines[cand + i])
                        for i in range(len(expected_replacement_block))
                    ]
                    if block == expected_replacement_block:
                        already_applied = True
                        break
                if already_applied:
                    report["details"].append({
                        "hunk": idx, "status": "IDEMPOTENTE",
                        "reason": "Hunk já aplicado anteriormente. Pulando.",
                        "match_type": "IDEMPOTENT"
                    })
                    report["hunks_applied"] += 1
                    continue
            if len(replacement) >= 2:
                if cls._would_create_duplicate(modified_lines, hunk.old_start - 1, replacement):
                    report["details"].append({
                        "hunk": idx,
                        "status": "JÁ APLICADO (idempotente)",
                        "reason": "Bloco já presente no arquivo. Pulando para evitar duplicação.",
                        "match_type": "IDEMPOTENT",
                    })
                    report["hunks_applied"] += 1
                    continue
            removal_norms = [
                cls._normalize_line(pl.text)
                for pl in hunk.lines if pl.kind == '-'
            ]
            has_addition = any(pl.kind == '+' for pl in hunk.lines)
            has_context  = any(pl.kind == ' ' for pl in hunk.lines)
            if removal_norms and not has_addition and not has_context:
                file_norms = {cls._normalize_line(l) for l in modified_lines}
                if not any(r in file_norms for r in removal_norms if r):
                    report["details"].append({
                        "hunk": idx,
                        "status": "JÁ APLICADO (idempotente)",
                        "reason": "Deleção pura: nenhuma das linhas "
                                  "removidas existe mais no arquivo.",
                        "match_type": "IDEMPOTENT_DELETION",
                    })
                    report["hunks_applied"] += 1
                    continue
            is_idem, why = cls._is_idempotent_hunk(modified_lines, hunk)
            if is_idem:
                report["details"].append({
                    "hunk": idx, "status": "JÁ APLICADO (idempotente)",
                    "reason": why, "match_type": "IDEMPOTENT",
                })
                report["hunks_applied"] += 1
                continue
            loc, offset, match_type, contig_len, candidates = cls.find_hunk_location(modified_lines, hunk)
            if match_type.startswith('ADD_ONLY') and loc is not None:
                post_loc = mody_triangulation.find_post_anchor(modified_lines, hunk, loc)
                if post_loc is not None and loc > post_loc:
                    report["details"].append({
                        "hunk": idx,
                        "status": "AVISO (ultrapassou)",
                        "warning": (
                            f"loc={loc+1} ultrapassou post_loc={post_loc+1}. "
                            f"Corrigindo para L{post_loc+1}."
                        ),
                        "match_type": "OVERSHOOT_CORRECTED",
                    })
                    loc = post_loc
                    offset = loc - (hunk.old_start - 1)
                    match_type = 'ADD_ONLY_CORRECTED'
            if match_type == 'EXACT_MULTI' and len(candidates) > 1:
                report["details"].append({
                    "hunk": idx,
                    "status": "AMBÍGUO",
                    "reason": (
                        f"Linha(s) de remoção aparecem em {len(candidates)} lugar(es): "
                        f"{', '.join(f'L{c+1}' for c in candidates)}. "
                        f"Usando o mais próximo de old_start (L{loc+1})."
                    ),
                    "match_type": "EXACT_MULTI",
                    "candidates": [c + 1 for c in candidates],
                    "loc": loc + 1,
                })
            if match_type == 'NONE':
                removals = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind == '-']
                expected_old = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind in (' ', '-')]
                added_lines = [cls._normalize_line(pl.text) for pl in hunk.lines if pl.kind == '+']
                already_there = any(al in "".join(working_lines) for al in added_lines if len(al) > 5)
                suspicious_lines = []
                if already_there:
                    for al in added_lines:
                        if len(al) < 5:
                            continue
                        for i, line in enumerate(working_lines):
                            if cls._normalize_line(line) == al:
                                suspicious_lines.append((i + 1, line.rstrip()))
                                break
                divergence_lines = []
                for rem in removals:
                    if len(rem) < 5:
                        continue
                    for i, line in enumerate(working_lines):
                        norm_line = cls._normalize_line(line)
                        if norm_line == rem:
                            continue
                        if (rem in norm_line) or (norm_line in rem):
                            divergence_lines.append({
                                "line": i + 1,
                                "patch_expected": rem,
                                "file_actual": line.rstrip(),
                            })
                            break
                file_lines_for_ctx = working_lines
                target_idx = max(0, hunk.old_start - 1)
                ctx_start = max(0, target_idx - 5)
                ctx_end = min(len(file_lines_for_ctx), target_idx + 15)
                actual_context = [
                    f"{i+1:4d} | {file_lines_for_ctx[i].rstrip()}"
                    for i in range(ctx_start, ctx_end)
                ]
                expected_display = [
                    f"{pl.kind} {hunk.old_start + i:4d} | {pl.text.rstrip()}"
                    for i, pl in enumerate(hunk.lines) if pl.kind in (' ', '-')
                ]
                reason_msg = (
                    f"Contexto insuficiente: {contig_len} de {len(expected_old)} linhas contíguas.\n"
                    f"      Arquivo: {_rel_name}\n"                   
                    f"      Hunk 
                    f"      Esperado (linhas ' ' e '-'):\n"
                    + "\n".join(f"        {l}" for l in expected_display[:8])
                    + f"\n      Encontrado (linhas {ctx_start+1}-{ctx_end} do arquivo):\n"
                    + "\n".join(f"        {l}" for l in actual_context[:15])
                )
                if already_there:
                    reason_msg += (
                        f"\n      ⚠ Linhas de adição já existem no arquivo (fix provavelmente aplicado)."
                    )
                if suspicious_lines:
                    reason_msg += f"\n      🔍 Linhas suspeitas (já presentes no arquivo):\n"
                    for ln, txt in suspicious_lines[:5]:
                        reason_msg += f"        L{ln}: {txt}\n"
                if divergence_lines:
                    reason_msg += f"\n      🔶 Linhas com divergência (patch esperava vs. arquivo tem):\n"
                    for d in divergence_lines[:5]:
                        reason_msg += f"        L{d['line']}: arquivo='{d['file_actual']}' | patch='{d['patch_expected']}'\n"
                suggestions = [
                    f"doxoade mody show {_rel_name} --part {ctx_start+1}-{ctx_end}",  
                ]
                if already_there:
                    suggestions.append(f"
                else:
                    first_removal = next((pl for pl in hunk.lines if pl.kind == '-'), None)
                    if first_removal:
                        suggestions.append(
                            f"doxoade mody replace {_rel_name} "            
                            f"\"{first_removal.text.strip()}\" \"<novo>\""
                        )
                reason_msg += "\n      Sugestões:\n" + "\n".join(
                    f"        • {s}" for s in suggestions
                )
                report["details"].append({
                    "hunk": idx, "status": "REJEITADO",
                    "reason": reason_msg,
                    "match_type": "NONE", "loc": hunk.old_start,
                })
                report["hunks_failed"] += 1
            else:
                report["hunks_applied"] += 1
                _mlen = len(modified_lines)
                start_preview = max(0, loc - 2)
                preview_snippet = []
                for i in range(start_preview, min(loc, _mlen)):
                    preview_snippet.append(f"  {i+1:4d} | {modified_lines[i].rstrip()}")
                first_change_idx = next(
                    (i for i, pl in enumerate(hunk.lines) if pl.kind in ('-', '+')),
                    len(hunk.lines)
                )
                first_change_idx = next(
                    (i for i, pl in enumerate(hunk.lines) if pl.kind in ('-', '+')),
                    len(hunk.lines)
                )
                for i, pl in enumerate(hunk.lines):
                    if pl.kind == '-':
                        line_num = loc + 1 + i - first_change_idx
                        preview_snippet.append(f"{Fore.RED}-{line_num:4d} | {pl.text.rstrip()}{Fore.RESET}")
                    elif pl.kind == '+':
                        line_num = loc + 1 + i - first_change_idx
                        preview_snippet.append(f"{Fore.GREEN}+{line_num:4d} | {pl.text.rstrip()}{Fore.RESET}")
                    else:
                        if loc + i < _mlen:
                            preview_snippet.append(f"  {loc + i + 1:4d} | {modified_lines[loc + i].rstrip()}")
                        else:
                            preview_snippet.append(f"  {loc + i + 1:4d} | {pl.text.rstrip()}")
                after_start = min(loc + len(replacement), _mlen)
                after_end = min(_mlen, after_start + 2)
                after_preview_lines = [
                    f"  {i+1:4d} | {modified_lines[i].rstrip()}"
                    for i in range(after_start, after_end)
                ]
                preview_snippet.extend(after_preview_lines)
                status_text = "APLICÁVEL" if match_type == 'EXACT' else "APLICÁVEL (Contexto Recuperado)"
                report["details"].append({
                    "hunk": idx,
                    "status": status_text,
                    "match_type": match_type,
                    "loc": loc + 1,
                    "offset": offset,
                    "contig_len": contig_len,
                    "preview_snippet": "\n".join(preview_snippet)
                })
                expected_old_len = sum(1 for pl in hunk.lines if pl.kind in (' ', '-'))
                if match_type == 'PARTIAL':
                    effective_old_len = contig_len
                elif match_type.startswith('ADD_ONLY'):
                    effective_old_len = 0
                else:
                    effective_old_len = expected_old_len
                hunk_range = set(range(loc, loc + expected_old_len))
                if match_type == 'PARTIAL' and contig_len < expected_old_len:
                    report["details"].append({
                        "hunk": idx,
                        "status": "AVISO (PARTIAL)",
                        "warning": (
                            f"Corpo pedia {expected_old_len} linhas, "
                            f"mas só {contig_len} casaram. "
                            f"Removendo {contig_len} linhas (do contig_len)."
                        ),
                        "match_type": "PARTIAL_WARN",
                    })
                new_start = loc
                new_end = loc + effective_old_len
                if effective_old_len > 0:
                    overlap = None
                    for prev_start, prev_end, prev_idx in applied_ranges:
                        if new_start < prev_end and new_end > prev_start:
                            overlap = (prev_start, prev_end, prev_idx)
                            break
                    if overlap is not None:
                        prev_start, prev_end, prev_idx = overlap
                        report["details"].append({
                            "hunk": idx,
                            "status": "CONFLITO (overlap)",
                            "reason": (
                                f"Sobreposição com hunk 
                                f"(range anterior: L{prev_start+1}-L{prev_end}, "
                                f"range novo: L{new_start+1}-L{new_end})."
                            ),
                            "match_type": "OVERLAP",
                        })
                        report["hunks_failed"] += 1
                        report["hunks_applied"] -= 1  
                        continue
                applied_ranges.append((new_start, new_end, idx))
                modified_lines[loc:loc + effective_old_len] = replacement
                if patch.target_path.suffix.lower() == '.py':
                    _probe = "".join(modified_lines)
                    _err = cls._validate_partial_syntax(_probe, patch.target_path)
                    if _err is not None:
                        _ctx_start = max(0, loc - 5)
                        _ctx_end = min(len(modified_lines), loc + 10)
                        _ctx = [
                            f"  {i+1:4d} | {modified_lines[i].rstrip()}"
                            for i in range(_ctx_start, _ctx_end)
                        ]
                        _reason = (
                            f"VIOLAÇÃO MA'AT (hunk 
                            f"  Erro: {_err}\n"
                            f"  Hunk inseriu {len(replacement)} linha(s) em L{loc+1}.\n"
                            f"  Contexto APÓS o patch (L{_ctx_start+1}-L{_ctx_end}):\n"
                            + "\n".join(f"    {l}" for l in _ctx)
                            + f"\n  Sugestões:\n"
                            f"    • doxoade mody show {_rel_name} --part {_ctx_start+1}-{_ctx_end}\n"
                            f"    • Verifique se o patch foi gerado contra o estado atual do arquivo.\n"
                        )
                        report["syntax_ok"] = False
                        report["errors"].append(_reason)
                        modified_lines = list(working_lines)
                        if match_type == 'NONE':
                            from doxoade.commands.moddify_sys.mody_semantic import classify_rejection
                            verdict, conf, hint = classify_rejection(hunk.lines, working_lines)
                            report["details"].append({
                                "hunk": idx,
                                "semantic_verdict": verdict,       
                                "semantic_confidence": conf,       
                                "semantic_hint": hint,             
                            })
                        report["hunks_failed"] += 1
                        break
        new_content = "".join(modified_lines)
        report["syntax_pre"] = None    
        report["syntax_post"] = None
        report["syntax_regression"] = False
        report["syntax_fix"] = False
        if patch.target_path.suffix.lower() == '.py':
            try:
                compile(original_content, str(patch.target_path), 'exec')
            except SyntaxError as e:
                report["syntax_pre"] = f"L{e.lineno}: {e.msg}"
            try:
                compile(new_content, str(patch.target_path), 'exec')
            except SyntaxError as e:
                report["syntax_post"] = f"L{e.lineno}: {e.msg}"
            if report["syntax_pre"] and not report["syntax_post"]:
                report["syntax_fix"] = True  
            elif not report["syntax_pre"] and report["syntax_post"]:
                report["syntax_regression"] = True  
            elif report["syntax_pre"] and report["syntax_post"]:
                pass
        if patch.target_path.suffix.lower() == '.py':
            try:
                compile(new_content, str(patch.target_path), 'exec')
            except SyntaxError as e:
                report["syntax_ok"] = False
                report["errors"].append(f"Violação Ma'at: SyntaxError em Python (L{e.lineno}: {e.msg})")
        if run_checkshot and not apply and report["hunks_failed"] == 0 and report["syntax_ok"]:
            if patch.target_path.suffix.lower() != '.py':
                pass  
            else:
                click.echo(
                    f"   {Fore.CYAN}🔬 [CHECKSHOT] Analisando o resultado da cirurgia..."
                    f"{Style.RESET_ALL}"
                )
                try:
                    from doxoade.commands.check_systems.checkshot import CheckShot
                    rel_path = (
                        patch.target_path.relative_to(root).as_posix()
                        if patch.target_path and root and patch.target_path.is_relative_to(root)
                        else (patch.target_path.name if patch.target_path else "unknown.py")
                    )
                    shot = CheckShot(root, keep=cls._checkshot_keep)
                    shot_result = shot.analyze(
                        new_content,
                        rel_path,
                        extra_args=cls._checkshot_args,
                    )
                    report["checkshot"] = shot_result.to_dict()
                    if shot_result.error:
                        report["check_analysis"] = (
                            f"{Fore.RED}  ↳ CheckShot falhou: "
                            f"{shot_result.error}{Style.RESET_ALL}"
                        )
                    elif not shot_result.findings:
                        report["check_analysis"] = (
                            f"{Fore.GREEN}  ↳ ✔ Estado de Ouro: nenhum finding no "
                            f"arquivo patcheado.{Style.RESET_ALL}"
                        )
                    else:
                        report["check_analysis"] = (
                            f"{Fore.YELLOW}  ↳ {shot_result.total_findings} finding(s) "
                            f"({shot_result.critical_count} crítico(s)){Style.RESET_ALL}"
                        )
                except Exception as e:
                    report["check_analysis"] = (
                        f"{Fore.RED}  ↳ CheckShot indisponível: {e}{Style.RESET_ALL}"
                    )
        if apply:
            if report["hunks_failed"] > 0:
                report["errors"].append("Cirurgia cancelada: Hunks com conflito rejeitados.")
            elif not report["syntax_ok"]:
                report["errors"].append("Cirurgia cancelada: Rejeitado pela auditoria de sintaxe.")
            else:
                write_target = patch.target_path
                is_shadow = shadow_dir is not None
                if is_shadow:
                    try:
                        rel = patch.target_path.relative_to(root)
                    except (ValueError, AttributeError):
                        rel = Path(patch.target_path.name)
                    write_target = shadow_dir / rel
                try:
                    write_target.parent.mkdir(parents=True, exist_ok=True)
                    if not is_shadow:
                        bak_file = patch.target_path.with_suffix(
                            patch.target_path.suffix + '.bak')
                        shutil.copy2(patch.target_path, bak_file)
                    with open(write_target, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    if not is_shadow:
                        if chronos_recorder and hasattr(chronos_recorder, 'log_file_change'):
                            chronos_recorder.log_file_change(
                                str(patch.target_path), original_content, new_content,
                                operation='PATCH'
                            )
                        report["saved"] = True
                    else:
                        report["shadow_saved"] = True
                        report["shadow_path"] = str(write_target)
                except Exception as e:
                    report["errors"].append(f"Falha na gravação em disco: {e}")
        return report
@click.command('patch')
@click.argument('patch_file', required=False, type=click.Path(dir_okay=False))
@click.option('--apply', '-a', is_flag=True, help="Efetiva as alterações em disco (sai do modo Dry-Run).")
@click.option('--archive', is_flag=True, help="Renomeia o arquivo diff para .applied após aplicação bem-sucedida.")
@click.option('--generate', '-g', is_flag=True, help="Gera um arquivo de patch a partir do 'git diff' atual e o utiliza.")
@click.option('--checkshot/--no-checkshot', default=True, show_default=True,
              help="🔬 Roda `doxoade check` em sandbox isolado (default: on no dry-run).")
@click.option('--checkshot-arg', '-ca', multiple=True,
              help="Args extras p/ o check (ex: -ca=-s security, -ca=-sr structural).")
@click.option('--keep-snapshot', is_flag=True,
              help="Mantém o snapshot em .doxoade/checkshot/ para inspeção manual.")
@click.option('--report-pre-broken/--no-report-pre-broken', default=True, show_default=True,
              help="Compara sintaxe antes/depois do patch (detecta regressões).")
@click.option('--force', is_flag=True,
              help="Aplica mesmo se o patch introduzir novo erro de sintaxe.")
@click.option('--freestyle/--no-freestyle', default=None,
              help="Ativa parser tolerante para formatos decorados "
                   "('- | ', '+ | ', 'Mudanças perto da linha N'). "
                   "Auto-detectado se omitido.")
@click.option('--verbose', '-v', is_flag=True,
              help="Mostra parser escolhido, confidence e match_type por hunk.")
@click.option('--report', '-r', type=click.Path(dir_okay=False),
              help="Grava relatório JSON estruturado (para debugging/CI).")
@click.option('--parser', 'parser_name', default=None,
              help="Força um parser específico: unified, decorated-pipe, "
                   "markdown-fence, numbered-padding, loose-pairs.")
@click.option('--noaux', is_flag=True,
              help='Modo raw-code: blocos path+código separados por --- (sem diff).')
@click.option('--shadow', is_flag=True,
              help='Simula --apply em .doxoade/mody_patch/ (não toca nos reais).')
@click.option('--shadow-dir', default='.doxoade/mody_patch',
              help='Diretório do sandbox para --shadow.')
@click.option('--code', is_flag=True,
              help='Mostra o código original vs. o patch por hunk (console).')
@click.pass_context
def mod_patch(ctx, patch_file, apply, archive, generate, checkshot,
              checkshot_arg, keep_snapshot, report_pre_broken, force,
              freestyle, verbose, report, parser_name, code,
              shadow, shadow_dir, noaux):
    root = Path.cwd().resolve()
    if shadow and apply:
        click.secho("✘ --shadow e --apply são mutuamente exclusivos.", fg='red')
        ctx.exit(1)
    shadow_path = None
    if shadow:
        shadow_path = Path(shadow_dir).resolve()
        if shadow_path.exists():
            import shutil as _sh
            _sh.rmtree(shadow_path)
        shadow_path.mkdir(parents=True, exist_ok=True)
        (shadow_path / ".gitignore").write_text("*\\n!.gitignore\\n", encoding='utf-8')
    if generate:
        if patch_file:
            click.secho("⚠️ Aviso: O argumento PATCH_FILE é ignorado quando --generate é usado.", fg='yellow')
        click.echo(f"\n{Fore.CYAN}⚙️  Gerando patch a partir das alterações do Git...{Style.RESET_ALL}")
        phases = [
            ("Verificando repositório Git", 0.15),
            ("Coletando diff (git diff)", 0.55),
            ("Analisando arquivos modificados", 0.80),
            ("Salvando patch em disco", 1.00),
        ]
        def _run_phase(label: str, target_pct: float, current_pct: float) -> float:
            with click.progressbar(
                length=100,
                label=Fore.YELLOW + label,
                show_eta=False,
                show_percent=False,
                fill_char='█',
                empty_char='░',
                width=40,
            ) as bar:
                for _ in range(int((target_pct - current_pct) * 100)):
                    bar.update(1)
            return target_pct
        try:
            pct = 0.0
            pct = _run_phase("Verificando repositório Git", 0.15, pct)
            diff_process = subprocess.run(
                ['git', 'diff', '--no-color'],
                capture_output=True, text=True, check=True, encoding='utf-8', cwd=root
            )
            pct = _run_phase("Coletando diff (git diff)", 0.55, pct)
            if not diff_process.stdout:
                click.secho("✘ Nenhuma alteração detectada pelo Git para gerar o patch.", fg='red')
                ctx.exit(1)
            changed_files = sum(1 for ln in diff_process.stdout.splitlines() if ln.startswith('+++ b/'))
            pct = _run_phase(f"Analisando {changed_files} arquivo(s) modificado(s)", 0.80, pct)
            target_diff = root / "mody_patch_diff.patch"
            target_diff.write_text(diff_process.stdout, encoding='utf-8')
            pct = _run_phase("Salvando patch em disco", 1.00, pct)
            click.echo()
            click.secho(f"✅ Patch gerado e salvo em: {Fore.YELLOW}{target_diff.name}{Style.RESET_ALL}", fg='green')
            click.echo(f"   📊 {changed_files} arquivo(s) · {len(diff_process.stdout) // 1024} KB · {diff_process.stdout.count(chr(10))} linhas")
        except subprocess.CalledProcessError as e:
            click.secho(f"✘ Falha ao executar 'git diff': {e}", fg='red')
            ctx.exit(1)
        except FileNotFoundError:
            click.secho("✘ Comando 'git' não encontrado. Certifique-se de que o Git está instalado e no PATH.", fg='red')
            ctx.exit(1)
    else:
        target_diff = Path(patch_file) if patch_file else (root / "patch_diff.patch")
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🩹 [MODY PATCH v6.4.2] Cirurgia Atômica de Diff{Style.RESET_ALL}")
    click.echo(f"  • Arquivo de Entrada: {Fore.YELLOW}{target_diff.name}{Style.RESET_ALL}")
    click.echo(f"  • Modo de Operação:   {Fore.GREEN if apply else Fore.YELLOW}{'EFETIVAÇÃO (--apply)' if apply else 'SIMULAÇÃO (DRY-RUN)'}{Style.RESET_ALL}")
    click.echo(f"  • CheckShot:          {Fore.GREEN + 'ON' if checkshot and not apply else Fore.DIM + 'OFF'}{Style.RESET_ALL}\n")
    if not target_diff.exists():
        click.secho(f"✘ Arquivo de patch não encontrado: {target_diff}", fg='red', bold=True)
        ctx.exit(1)
    try:
        raw_text = target_diff.read_text(encoding='utf-8', errors='replace')
    except Exception as e:
        click.secho(f"✘ Falha ao ler patch: {e}", fg='red')
        ctx.exit(1)
    if noaux:
        from doxoade.commands.moddify_sys.mody_noaux import (
            parse_noaux, apply_raw_block,
        )
        _raw = parse_noaux(raw_text, root)
        if not _raw.blocks:
            click.secho("✘ Nenhum bloco raw (esperado: path\\n\\n<code>\\n---).", fg='red')
            for _e in _raw.parse_errors[:5]:
                click.secho(f"  · {_e}", fg='yellow')
            ctx.exit(1)
        click.echo(f"  • Modo:               {Fore.MAGENTA}NOAUX (raw-code){Style.RESET_ALL}")
        click.echo(f"  • Blocos detectados:  {len(_raw.blocks)}")
        click.echo("─" * 75)
        _applied = _idem = _fail = _pending = 0
        for _blk in _raw.blocks:
            click.echo(f"📄 {Fore.WHITE}{Style.BRIGHT}{_blk.path}{Style.RESET_ALL}")
            click.echo(f"   kind={Fore.CYAN}{_blk.kind}{Style.RESET_ALL}  "
                       f"hash={Fore.DIM}{_blk.code_hash}{Style.RESET_ALL}"
                       + (f"  anchor={Fore.YELLOW}{_blk.anchor[:40]}{Style.RESET_ALL}" if _blk.anchor else ""))
            _res = apply_raw_block(
                _blk, root,
                apply=apply or bool(shadow_path),
                shadow_dir=shadow_path,
            )
            _st = _res["status"]
            if _st == "IDEMPOTENT":
                click.echo(f"   {Fore.GREEN}✔ IDEMPOTENTE{Style.RESET_ALL} em L{_res['insert_at']} — {_res['reason'][:60]}")
                _idem += 1
            elif _st == "APPLICABLE":
                click.echo(f"   {Fore.GREEN}✔ APLICÁVEL{Style.RESET_ALL} em L{_res['insert_at']} — {_res['reason'][:60]}")
                if _res.get("preview"):
                    click.echo(f"   {Fore.CYAN}Preview:{Style.RESET_ALL}")
                    for _pl in _res["preview"].split('\n'):
                        click.echo(f"     {_pl}")
                _applied += 1
            elif _st == "APPLIED":
                click.echo(f"   {Fore.GREEN}✔ APLICADO{Style.RESET_ALL} em L{_res['insert_at']} — {_res['reason'][:60]}")
                _applied += 1
            elif _st == "ANCHOR_REQUIRED":
                click.echo(f"   {Fore.RED}✘ ANCORAGEM NECESSÁRIA{Style.RESET_ALL}")
                for _e in _res["errors"]:
                    click.echo(f"     {_e}")
                _fail += 1
            elif _st == "BRACE_FAIL":
                click.echo(f"   {Fore.RED}✘ BRACE FAIL{Style.RESET_ALL}")
                for _e in _res["errors"]:
                    click.echo(f"     {_e}")
                _fail += 1
            elif _st == "PHASE_PENDING":
                click.echo(f"   {Fore.YELLOW}⏳ FASE PENDENTE{Style.RESET_ALL} — {_res['errors'][0] if _res['errors'] else 'Implementação futura'}")
                _pending += 1
            else:
                click.echo(f"   {Fore.RED}✘ {_st}{Style.RESET_ALL}")
                for _e in _res["errors"]:
                    click.echo(f"     {_e}")
                _fail += 1
            click.echo()
        click.echo("─" * 75)
        click.echo(
            f"📊 Resumo NOAUX: "
            f"{Fore.GREEN}{_applied} aplicados{Style.RESET_ALL} | "
            f"{Fore.YELLOW}{_idem} idempotentes{Style.RESET_ALL} | "
            f"{Fore.CYAN}{_pending} pendentes{Style.RESET_ALL} | "
            f"{Fore.RED if _fail > 0 else Fore.DIM}{_fail} falhas{Style.RESET_ALL}"
        )
        if apply and _fail == 0:
            click.secho("\n✅ Todos os blocos aplicados com sucesso!", fg='green', bold=True)
        elif shadow_path:
            click.secho(f"\n🔍 Shadow em {shadow_path}", fg='magenta', bold=True)
        else:
            click.secho("\n⚖ Simulação. Use --apply para efetivar.", fg='green', bold=True)
        ctx.exit(0 if _fail == 0 else 1)
    from doxoade.commands.moddify_sys.mody_freestyle import (
        FreestyleDiffParser, looks_like_freestyle,
    )
    use_freestyle = (
        freestyle if freestyle is not None
        else looks_like_freestyle(raw_text)
    )
    from doxoade.commands.moddify_sys.mody_parsers import detect_and_parse, _REGISTRY
    patches, chosen_parser, confidence = detect_and_parse(
        raw_text, root, force=parser_name or (
            "unified" if freestyle is False else
            "decorated-pipe" if freestyle is True else
            None
        )
    )
    if verbose:
        click.echo(f"   🧪 Parser: {Fore.CYAN}{chosen_parser}{Style.RESET_ALL} "
                f"(confidence {confidence:.2f})")
    if not patches:
        click.secho("✘ Nenhum formato de diff reconhecido.", fg='red')
        click.echo(f"  {Fore.DIM}Parsers tentados: "
                f"{', '.join(c.name for c in _REGISTRY)}{Style.RESET_ALL}")
        click.echo(f"  {Fore.DIM}Use --report para inspecionar o texto normalizado."
                f"{Style.RESET_ALL}")
        ctx.exit(1)
    if not patches:
        patches = UnifiedDiffParser.parse(raw_text, root)
        if not patches and not use_freestyle:
            patches = FreestyleDiffParser.parse(raw_text, root)
    if not patches:
        click.secho(
            "✘ Nenhuma assinatura válida de diff encontrada.",
            fg='red',
        )
        click.echo(
            f"  {Fore.DIM}Dica: se o arquivo usa o formato decorado "
            f"('- | ', '+ | ', 'Mudanças perto da linha N'), "
            f"use '--freestyle'.{Style.RESET_ALL}"
        )
        ctx.exit(1)
    from collections import OrderedDict
    grouped = OrderedDict()
    for p in patches:
        key = str(p.target_path)
        if key not in grouped:
            grouped[key] = p
        else:
            grouped[key].hunks.extend(p.hunks)
    patches = list(grouped.values())
    PatchSurgeon._checkshot_args = list(checkshot_arg) if checkshot_arg else None
    PatchSurgeon._checkshot_keep = keep_snapshot
    total_files = len(patches)
    successful_files = 0
    total_hunks_applied = 0
    total_hunks_failed = 0
    total_critical_shots = 0
    click.echo("─" * 75)
    for p in patches:
        rel_name = (
            p.target_path.relative_to(root)
            if p.target_path and p.target_path.is_relative_to(root)
            else p.raw_new_path
        )
        click.echo(f"📄 {Fore.WHITE}{Style.BRIGHT}{rel_name}{Style.RESET_ALL}")
        _call_apply = apply or bool(shadow_path)
        res = PatchSurgeon.simulate_or_apply(
            p,
            apply=_call_apply,
            root=root,
            run_checkshot=bool(checkshot) and not _call_apply,
            force=force,
            shadow_dir=shadow_path,
        )
        for det in res["details"]:
            if det["status"] == "ARQUIVO CRIADO":
                click.echo(
                    f"   {Fore.GREEN}✔ {det['status']}: "
                    f"{det['reason']}{Style.RESET_ALL}"
                )
                continue 
            is_ok = (
                "APLICÁVEL" in det["status"]
                or "IDEMPOTENTE" in det["status"]
                or "JÁ APLICADO" in det["status"]
                or "AMBÍGUO" in det["status"]
            )
            status_color = Fore.GREEN if is_ok else Fore.RED
            if "AMBÍGUO" in det["status"]:
                status_color = Fore.YELLOW
            icon = "✔" if is_ok else "✘"
            badges = ""
            if det.get('offset', 0) != 0:
                badges += f" {Fore.DIM}[Offset: {det['offset']:+d}]{Style.RESET_ALL}"
            if det.get('match_type') == 'PARTIAL':
                badges += f" {Fore.YELLOW}⚠️ [Recuperado: {det['contig_len']} linhas contíguas]{Style.RESET_ALL}"
            if det.get('match_type') == 'EXACT_MULTI':
                cands = det.get('candidates', [])
                badges += f" {Fore.MAGENTA}⚡ [Ambíguo: {len(cands)} matches — {', '.join(f'L{c}' for c in cands)}]{Style.RESET_ALL}"
            click.echo(f"   {status_color}{icon} Hunk 
            if "reason" in det:
                reason_text = det['reason']
                import re as _re
                lines = reason_text.split('\n')
                for ln in lines:
                    if '🔍 Linhas suspeitas' in ln or '🔶 Linhas com divergência' in ln:
                        click.echo(f"     {Fore.YELLOW}{ln}{Style.RESET_ALL}")
                    elif '🧠 Semântica' in ln:
                        click.echo(f"     {Fore.MAGENTA}{ln}{Style.RESET_ALL}")
                    elif ln.strip().startswith('L') and (':' in ln or '|' in ln):
                        click.echo(f"     {Fore.YELLOW}  {ln.strip()}{Style.RESET_ALL}")
                    else:
                        click.echo(f"     {Fore.RED}{ln}{Style.RESET_ALL}")
            if "warning" in det:
                click.echo(f"     {Fore.YELLOW}↳ Aviso: {det['warning']}{Style.RESET_ALL}")
            if "preview_snippet" in det and not apply:
                click.echo(f"     {Fore.CYAN}↳ 🔍 Pré-visualização da Cirurgia:{Style.RESET_ALL}")
                for line in det["preview_snippet"].split('\n'):
                    click.echo(f"       {line}")
        if code or report:
            from doxoade.commands.moddify_sys.mody_code_view import CodeView
            _file_lines = []
            try:
                with open(p.target_path, "r", encoding="utf-8", errors="ignore") as _f:
                    _file_lines = _f.readlines()
            except Exception:
                _file_lines = []
            for _det in res["details"]:
                _idx = _det.get("hunk", 0) - 1
                if not (0 <= _idx < len(p.hunks)):
                    continue
                _st = "APPLICABLE"
                _s = _det.get("status", "")
                if "IDEMPOTENT" in _s or "JÁ APLICADO" in _s:
                    _st = "IDEMPOTENT"
                elif "REJEITADO" in _s or "CONFLITO" in _s:
                    _st = "REJECTED"
                elif "AMBÍGUO" in _s:
                    _st = "AMBIGUOUS"
                _v = CodeView.build_hunk_view(
                    p.target_path, _file_lines, p.hunks[_idx], _det, _st)
                if code:
                    click.echo(CodeView.render_console(_v))
                if report:
                    all_views.append(_v)
        if res.get("check_analysis"):
            click.echo(f"   {Fore.CYAN}🔬 Análise do Doxoade Check:{Style.RESET_ALL}")
            for line in res["check_analysis"].strip().split('\n'):
                click.echo(f"     {line}")
            shot = res.get("checkshot") or {}
            shot_findings = shot.get("findings") or []
            if shot_findings:
                sev_color = {
                    "CRITICAL": Fore.RED,
                    "ERROR": Fore.RED,
                    "WARNING": Fore.YELLOW,
                    "INFO": Fore.CYAN,
                }
                for f in shot_findings[:15]:
                    sev = str(f.get("severity", "INFO")).upper()
                    color = sev_color.get(sev, Fore.WHITE)
                    line_no = f.get("line", 0)
                    cat = f.get("category", "—")
                    msg = f.get("message", "")
                    click.echo(
                        f"     {color}■ [{sev:<8}] L{line_no:<4} "
                        f"({cat}) {msg}{Style.RESET_ALL}"
                    )
                if len(shot_findings) > 15:
                    click.echo(
                        f"     {Fore.DIM}... e mais "
                        f"{len(shot_findings) - 15} finding(s).{Style.RESET_ALL}"
                    )
        if res.get("syntax_regression"):
            click.echo(
                f"   {Fore.RED}🔴 REGRESSÃO: patch introduz novo erro de sintaxe "
                f"({res['syntax_post']}).{Style.RESET_ALL}"
            )
        elif res.get("syntax_fix"):
            click.echo(
                f"   {Fore.GREEN}✅ FIX: patch corrige erro pré-existente "
                f"(antes: {res['syntax_pre']}).{Style.RESET_ALL}"
            )
        elif res.get("syntax_pre") and not res.get("syntax_post"):
            pass  
        elif res.get("syntax_pre") and res.get("syntax_post"):
            click.echo(
                f"   {Fore.YELLOW}⚠️  Arquivo já estava quebrado ({res['syntax_pre']}) "
                f"e continua quebrado ({res['syntax_post']}).{Style.RESET_ALL}"
            )
        if res["errors"]:
            for err in res["errors"]:
                click.echo(f"   {Fore.RED}↳ ERRO: {err}{Style.RESET_ALL}")
        if res["hunks_failed"] == 0 and res["syntax_ok"] and not res["errors"]:
            successful_files += 1
            if apply and not shadow_path:
                click.echo(
                    f"   {Fore.GREEN}✔ Cirurgia consolidada em disco "
                    f"(Backup: {rel_name}.bak){Style.RESET_ALL}"
                )
            if res.get("shadow_saved"):
                click.echo(
                    f"   {Fore.MAGENTA}✔ Shadow: {res['shadow_path']}"
                    f"{Style.RESET_ALL}"
                )
        total_hunks_applied += res["hunks_applied"]
        total_hunks_failed += res["hunks_failed"]
        total_critical_shots += (res.get("checkshot") or {}).get("critical_count", 0)
        click.echo()
    click.echo("─" * 75)
    if shadow_path:
        from difflib import unified_diff
        import hashlib
        import subprocess as _sp
        import shutil as _sh_util
        def _hash_file(p):
            h = hashlib.sha256()
            h.update(p.read_bytes())
            return h.hexdigest()[:16]
        def _count_lines_file(p):
            try:
                return len(p.read_text(encoding='utf-8', errors='ignore').splitlines())
            except Exception:
                return 0
        def _try_compile_shadow(path, ext):
            if ext == '.py':
                try:
                    import py_compile, tempfile
                    with tempfile.NamedTemporaryFile(suffix='.py', delete=False, mode='w', encoding='utf-8') as tf:
                        tf.write(path.read_text(encoding='utf-8', errors='ignore'))
                        tf_p = tf.name
                    py_compile.compile(tf_p, doraise=True, cfile=None)
                    Path(tf_p).unlink(missing_ok=True)
                    return True, "py_compile OK"
                except Exception as e:
                    return False, "py_compile: " + str(e)[:100]
            elif ext in ('.c', '.h', '.cpp', '.hpp', '.cc', '.cxx'):
                try:
                    cands = [
                        _sh_util.which('gcc'), _sh_util.which('gcc.exe'),
                        _sh_util.which('clang'), _sh_util.which('clang.exe'),
                        _sh_util.which('cc'), _sh_util.which('cc.exe'),
                    ]
                    try:
                        _wk = root / "thirdparty" / "w64devkit" / "bin" / "gcc.exe"
                        if _wk.exists():
                            cands.insert(0, str(_wk))
                    except Exception:
                        pass
                    gcc = next((g for g in cands if g), None)
                    if not gcc:
                        return True, "compiler indisponivel (skip)"
                    r = _sp.run(
                        [gcc, '-fsyntax-only', str(path)],
                        capture_output=True, text=True, timeout=20,
                    )
                    compiler = Path(gcc).stem
                    if r.returncode == 0:
                        return True, compiler + " -fsyntax-only OK"
                    return False, compiler + ": " + (r.stderr or '')[:200]
                except Exception as e:
                    return True, "compile skip: " + str(e)[:80]
            return True, "skip"
        click.echo()
        click.echo(Fore.MAGENTA + "=" * 75 + Style.RESET_ALL)
        click.echo(Fore.MAGENTA + "[SHADOW] DIFF v2 (real -> shadow)" + Style.RESET_ALL)
        click.echo(Fore.DIM + "   Sandbox: " + str(shadow_path) + Style.RESET_ALL)
        click.echo(Fore.MAGENTA + "=" * 75 + Style.RESET_ALL)
        _shadow_summary = []
        for p in patches:
            try:
                _rel = p.target_path.relative_to(root)
            except (ValueError, AttributeError):
                _rel = Path(p.target_path.name)
            _sf = shadow_path / _rel
            if not _sf.exists():
                click.echo("  " + Fore.RED + "[FAIL] " + str(_rel) + Style.RESET_ALL + " -- shadow NAO escrito")
                _shadow_summary.append((str(_rel), "BLOQUEADO", ""))
                continue
            _real_exists = p.target_path.exists()
            _real_size = p.target_path.stat().st_size if _real_exists else 0
            _sh_size = _sf.stat().st_size
            _real_hash = _hash_file(p.target_path) if _real_exists else "MISSING"
            _sh_hash = _hash_file(_sf)
            _real_lines = _count_lines_file(p.target_path) if _real_exists else 0
            _sh_lines = _count_lines_file(_sf)
            _identical = (_real_hash == _sh_hash)
            click.echo()
            click.echo("  " + Fore.CYAN + "[FILE] " + str(_rel) + Style.RESET_ALL)
            click.echo("     real  : hash=" + Fore.DIM + _real_hash + Style.RESET_ALL + "  size=" + str(_real_size) + "B  lines=" + str(_real_lines))
            click.echo("     shadow: hash=" + Fore.DIM + _sh_hash + Style.RESET_ALL + "  size=" + str(_sh_size) + "B  lines=" + str(_sh_lines))
            if _identical:
                click.echo("     " + Fore.GREEN + "[OK] IDENTICO (idempotente)" + Style.RESET_ALL)
                _shadow_summary.append((str(_rel), "IDENTICO", ""))
                continue
            _ok, _msg = _try_compile_shadow(_sf, p.target_path.suffix.lower())
            _cc_color = Fore.GREEN if _ok else Fore.RED
            _cc_icon = "[OK]" if _ok else "[FAIL]"
            click.echo("     " + _cc_color + _cc_icon + " compile: " + _msg + Style.RESET_ALL)
            try:
                _real_text = p.target_path.read_text(encoding='utf-8', errors='ignore') if _real_exists else ""
                _sh_text = _sf.read_text(encoding='utf-8', errors='ignore')
            except Exception as _e:
                click.echo("     " + Fore.RED + "erro de leitura: " + str(_e) + Style.RESET_ALL)
                _shadow_summary.append((str(_rel), "ERRO_LEITURA", ""))
                continue
            _diff = list(unified_diff(
                _real_text.splitlines(keepends=True),
                _sh_text.splitlines(keepends=True),
                fromfile="real/" + str(_rel), tofile="shadow/" + str(_rel), n=3,
            ))
            _added = sum(1 for l in _diff if l.startswith('+') and not l.startswith('+++'))
            _removed = sum(1 for l in _diff if l.startswith('-') and not l.startswith('---'))
            click.echo("     " + Fore.GREEN + "+" + str(_added) + Style.RESET_ALL + " " + Fore.RED + "-" + str(_removed) + Style.RESET_ALL + " linha(s)")
            click.echo("     " + Fore.DIM + "-" * 60 + Style.RESET_ALL)
            for _ln in _diff:
                _ln = _ln.rstrip('\n')
                if _ln.startswith('+++') or _ln.startswith('---') or _ln.startswith('@@'):
                    click.echo("     " + Fore.CYAN + _ln + Style.RESET_ALL)
                elif _ln.startswith('+'):
                    click.echo("     " + Fore.GREEN + _ln + Style.RESET_ALL)
                elif _ln.startswith('-'):
                    click.echo("     " + Fore.RED + _ln + Style.RESET_ALL)
                else:
                    click.echo("     " + _ln)
            _status = "COMPILA" if _ok else "FALHA_COMPILE"
            _shadow_summary.append((str(_rel), _status, ""))
        click.echo()
        click.echo(Fore.MAGENTA + "=" * 75 + Style.RESET_ALL)
        click.echo(Fore.MAGENTA + "[SUMMARY] SHADOW" + Style.RESET_ALL)
        click.echo(Fore.MAGENTA + "=" * 75 + Style.RESET_ALL)
        for _rel, _st, _ in _shadow_summary:
            _c = {"IDENTICO": Fore.GREEN, "COMPILA": Fore.CYAN, "BLOQUEADO": Fore.RED}.get(_st, Fore.YELLOW)
            click.echo("  " + _c + _st.ljust(15) + Style.RESET_ALL + "  " + str(_rel))
        click.echo()
    click.echo(
        f"📊 Resumo: {Fore.GREEN}{total_hunks_applied} hunks válidos{Style.RESET_ALL} | "
        f"{Fore.RED if total_hunks_failed > 0 else Fore.DIM}{total_hunks_failed} falhas{Style.RESET_ALL}"
    )
    if not apply:
        if total_hunks_failed == 0 and successful_files == total_files:
            if total_critical_shots > 0:
                click.secho(
                    f"\n⚠️ [MA'AT] Simulação estruturalmente OK, mas CheckShot apontou "
                    f"{total_critical_shots} finding(s) crítico(s). Revise antes de --apply.",
                    fg='yellow', bold=True
                )
            else:
                click.secho(
                    "\n⚖ [MA'AT] Simulação 100% aprovada. Execute com '--apply' para efetivar.",
                    fg='green', bold=True
                )
        else:
            click.secho(
                "\n⚠️ [MA'AT] A simulação detectou rejeições. "
                "O patcher bloqueou alterações inseguras.",
                fg='yellow', bold=True
            )
    else:
        if successful_files == total_files and total_hunks_failed == 0:
            click.secho("\n✅ Todas as alterações foram aplicadas com sucesso e validadas!", fg='green', bold=True)
            if archive:
                applied_name = target_diff.with_suffix(target_diff.suffix + '.applied')
                target_diff.rename(applied_name)
                click.echo(f"📦 Patch arquivado como: {applied_name.name}")
        else:
            click.secho("\n❌ Operação parcial ou abortada em arquivos com conflito.", fg='red', bold=True)
            ctx.exit(1)
@click.command('replace')
@click.argument('file_path', type=click.Path(exists=True, dir_okay=False))
@click.argument('pairs', nargs=-1, required=True)
@click.option('--line', '-l', default=None,
              help="Aplica apenas nas linhas especificadas (ex: '10' ou '10-20').")
def mod_replace(file_path, pairs, line):
    for i, arg in enumerate(pairs):
        if '@@' in arg:
            click.secho(
                f"✘ Erro: o argumento 
                f"   O comando `replace` faz substituição LITERAL de string.\n"
                f"   '@@' é o delimitador do `mody add` (multi-linha), não do `replace`.\n"
                f"\n"
                f"   Se você quer inserir múltiplas linhas:\n"
                f"     doxoade mody add {file_path} \"linha1@@linha2@@linha3\" --line N\n"
                f"\n"
                f"   Se você quer substituir uma única linha por múltiplas:\n"
                f"     doxoade mody remove {file_path} --line N\n"
                f"     doxoade mody add {file_path} \"linha1@@linha2@@linha3\" --line N\n"
                f"\n"
                f"   Argumento problemático: {arg!r}",
                fg='red', err=True,
            )
            raise click.exceptions.Exit(1)
    if len(pairs) % 2 != 0:
        click.secho(
            f"✘ Erro: número ímpar de argumentos ({len(pairs)}).\n"
            f"   Esperado: pares OLD NEW [OLD NEW ...]\n"
            f"   Exemplo: doxoade mody replace arq.patch \"velho\" \"novo\"",
            fg='red', err=True,
        )
        raise click.exceptions.Exit(1)
    from pathlib import Path
    fp = Path(file_path)
    try:
        content = fp.read_text(encoding='utf-8')
    except Exception as e:
        click.secho(f"✘ Erro ao ler {file_path}: {e}", fg='red', err=True)
        raise click.exceptions.Exit(1)
    line_start = None
    line_end = None
    if line is not None:
        try:
            if '-' in line:
                ls, le = line.split('-', 1)
                line_start, line_end = int(ls), int(le)
            else:
                line_start = line_end = int(line)
            if line_start < 1 or line_end < line_start:
                raise ValueError
        except (ValueError, TypeError):
            click.secho(
                f"✘ Erro: --line inválido ({line!r}). Use 'N' ou 'N-M'.",
                fg='red', err=True,
            )
            raise click.exceptions.Exit(1)
    total = 0
    pairs_list = list(pairs)
    original_content = content
    lines_list = None
    if line_start is not None:
        lines_list = content.splitlines(keepends=True)
        if line_end > len(lines_list):
            click.secho(
                f"✘ Erro: range L{line_start}-L{line_end} excede o arquivo "
                f"({len(lines_list)} linhas).",
                fg='red', err=True,
            )
            raise click.exceptions.Exit(1)
        for i in range(0, len(pairs_list), 2):
            old = pairs_list[i]
            new = pairs_list[i+1]
            found = 0
            for ln_idx in range(line_start - 1, line_end):
                if old in lines_list[ln_idx]:
                    lines_list[ln_idx] = lines_list[ln_idx].replace(old, new)
                    found += 1
            if found == 0:
                click.secho(
                    f"⚠ Aviso: pattern não encontrado em L{line_start}-L{line_end}:\n"
                    f"   {old!r}",
                    fg='yellow',
                )
            else:
                total += found
        content = ''.join(lines_list)
    else:
        for i in range(0, len(pairs_list), 2):
            old = pairs_list[i]
            new = pairs_list[i+1]
            count = content.count(old)
            if count == 0:
                click.secho(
                    f"⚠ Aviso: pattern não encontrado:\n"
                    f"   {old!r}",
                    fg='yellow',
                )
                old_stripped = old.strip()
                similar = []
                for ln_idx, ln in enumerate(content.splitlines(), 1):
                    ln_stripped = ln.strip()
                    if (old_stripped[:30] and old_stripped[:30] in ln_stripped) or \
                       (ln_stripped[:30] and ln_stripped[:30] in old_stripped):
                        similar.append((ln_idx, ln_stripped[:80]))
                        if len(similar) >= 3:
                            break
                if similar:
                    click.secho(f"   Linhas parecidas no arquivo:", fg='yellow')
                    for ln_no, ln_text in similar:
                        click.secho(f"     L{ln_no:4d} | {ln_text}", fg='yellow')
                click.secho(
                    f"   Sugestão: doxoade mody show {file_path} --search \"{old_stripped[:30]}\"",
                    fg='cyan',
                )
            else:
                content = content.replace(old, new)
                total += count
    if total > 0:
        try:
            bak = fp.with_suffix(fp.suffix + '.bak')
            bak.write_text(original_content, encoding='utf-8')
            fp.write_text(content, encoding='utf-8')
            click.echo(
                f"[MODDIFY] Realizadas {total} substituições em {file_path} "
                f"(backup: {bak.name})."
            )
        except Exception as e:
            click.secho(f"✘ Erro ao gravar {file_path}: {e}", fg='red', err=True)
            raise click.exceptions.Exit(1)
    else:
        click.secho(
            f"[MODDIFY] Nenhuma substituição realizada em {file_path}.",
            fg='yellow',
        )
```

### ⚡ [Anúbis] `doxoade/commands/moddify_sys/mody_semantic.py`
- **Complexity:** 29 | **Status:** stable
- **Functions:** _strip_c_comments, parse_c_functions, _extract_tokens, _token_in_text, _intent_tokens, _find_block, classify_rejection
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Iterable, List, Tuple, TYPE_CHECKING
if TYPE_CHECKING:
    from doxoade.commands.moddify_sys.mody_patch import Hunk
_C_KEYWORDS = frozenset({
    'return', 'else', 'break', 'continue', 'while', 'for', 'do',
    'true', 'false', 'null', 'NULL', 'sizeof', 'void',
    'int', 'char', 'short', 'long', 'unsigned', 'signed',
    'float', 'double', 'struct', 'union', 'enum', 'typedef',
    'static', 'extern', 'inline', 'const', 'volatile',
    'if', 'switch', 'case', 'default', 'goto',
    'this', 'new', 'delete',
})
_C_CONTROL = frozenset({'if', 'for', 'while', 'switch', 'return', 'sizeof'})
def _strip_c_comments(lines: List[str]) -> List[str]:
    result = []
    in_block = False
    for line in lines:
        out = []
        i = 0
        n = len(line)
        while i < n:
            if in_block:
                end = line.find('*/', i)
                if end < 0:
                    i = n
                    break
                in_block = False
                i = end + 2
            else:
                bc = line.find('/*', i)
                lc = line.find('//', i)
                if bc < 0 and lc < 0:
                    out.append(line[i:])
                    break
                if lc >= 0 and (bc < 0 or lc < bc):
                    out.append(line[i:lc])
                    break
                out.append(line[i:bc])
                in_block = True
                i = bc + 2
        result.append(''.join(out))
    return result
@dataclass
class FunctionInfo:
    name: str
    start_line: int
    end_line: int
    signature: str
    body_lines: List[str]
_C_FUNC_START = re.compile(
    r'^(?P<indent>[ \t]{0,8})'
    r'(?:static\s+|extern\s+|inline\s+|const\s+|__cdecl\s+|__stdcall\s+)*'
    r'(?:[A-Za-z_]\w*(?:\s*\*)?\s+)+'
    r'(?P<name>[A-Za-z_]\w*)\s*\('
)
def parse_c_functions(lines: List[str]) -> List[FunctionInfo]:
    stripped = _strip_c_comments(lines)
    funcs: List[FunctionInfo] = []
    i = 0
    while i < len(stripped):
        m = _C_FUNC_START.match(stripped[i])
        if not m:
            i += 1
            continue
        name = m.group('name')
        if name in _C_CONTROL or name.lower() in _C_KEYWORDS:
            i += 1
            continue
        j = i
        depth = 0
        found = False
        while j < len(stripped) and j < i + 15:
            depth += stripped[j].count('{') - stripped[j].count('}')
            if '{' in stripped[j]:
                found = True
                break
            j += 1
        if not found:
            i += 1
            continue
        body = list(lines[i:j + 1])
        k = j + 1
        while k < len(stripped) and depth > 0:
            depth += stripped[k].count('{') - stripped[k].count('}')
            body.append(lines[k])
            k += 1
        funcs.append(FunctionInfo(
            name=name, start_line=i + 1, end_line=k,
            signature=lines[i].strip(), body_lines=body,
        ))
        i = k
    return funcs
def _extract_tokens(lines: Iterable[str]) -> set:
    tokens = set()
    for line in lines:
        for m in re.finditer(r'\b([A-Za-z_][A-Za-z0-9_]{3,})\b', line):
            t = m.group(1)
            if t.lower() not in _C_KEYWORDS:
                tokens.add(('ident', t))
        for m in re.finditer(r'"([^"\\]{2,})"', line):
            tokens.add(('str', m.group(1)))
    return tokens
def _token_in_text(token: Tuple[str, str], text: str) -> bool:
    kind, val = token
    if kind == 'str':
        return val in text
    return re.search(r'\b' + re.escape(val) + r'\b', text) is not None
def _intent_tokens(additions: List[str], removals: List[str]) -> set:
    add_t = _extract_tokens(additions)
    rem_t = _extract_tokens(removals)
    return {t for t in add_t if t not in rem_t}
def _find_block(needle: List[str], haystack: List[str]) -> List[int]:
    if not needle or not haystack:
        return []
    n, m = len(haystack), len(needle)
    if m > n:
        return []
    return [i for i in range(n - m + 1) if haystack[i:i + m] == needle]
def classify_rejection(
    hunk: "Hunk",
    file_lines: List[str],
) -> Tuple[str, float, str]:
    additions = [pl.text for pl in hunk.lines if pl.kind == '+']
    removals = [pl.text for pl in hunk.lines if pl.kind == '-']
    context = [pl.text for pl in hunk.lines if pl.kind == ' ']
    hunk_text = '\n'.join(additions + removals + context)
    if not additions and not removals:
        return ("UNKNOWN", 0.3, "Hunk vazio (sem + ou -).")
    funcs = parse_c_functions(file_lines)
    func_names = {f.name for f in funcs}
    mentioned = set(re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]{2,})\s*\(', hunk_text))
    mentioned_funcs = mentioned & func_names
    intent = _intent_tokens(additions, removals)
    file_stripped = _strip_c_comments(file_lines)
    file_text = '\n'.join(file_stripped)
    if intent:
        found = [t for t in intent if _token_in_text(t, file_text)]
        if len(found) == len(intent) and len(intent) >= 1:
            examples = sorted({v for k, v in found if k == 'ident'})[:3]
            if not examples:
                examples = sorted({v for k, v in found if k == 'str'})[:3]
            return (
                "SUPERSEDED", 0.85,
                f"Intenção já aplicada — tokens {examples} existem "
                f"no arquivo (fix em outra forma)."
            )
    if removals:
        norm_file = [' '.join(l.split()) for l in file_stripped]
        norm_rem = [' '.join(r.split()) for r in removals if r.strip()]
        hits = _find_block(norm_rem, norm_file)
        if hits:
            loc = hits[0] + 1
            return ("RELOCATED", 0.75,
                    f"Bloco removido existe em L{loc} (contexto mudou).")
    if mentioned_funcs:
        fname = sorted(mentioned_funcs)[0]
        f = next(f for f in funcs if f.name == fname)
        return (
            "REFACTORED", 0.75,
            f"Função '{fname}' existe (L{f.start_line}-L{f.end_line}) "
            f"mas corpo mudou (patch stale)."
        )
    if mentioned:
        missing = sorted(mentioned - func_names)[:3]
        return ("OBSOLETE", 0.70,
                f"Funções mencionadas não existem: {missing}.")
    return ("UNKNOWN", 0.4, "Não classificável por heurística.")
```

### ⚡ [Poseidon] `doxoade/commands/moddify_sys/mody_triangulation.py`
- **Complexity:** 58 | **Status:** stable
- **Functions:** _is_significant_line, desconcatenate_line, desconcatenate_context, collect_headers, is_indented, normalize_line, find_anchor_in_file, find_addition_location, normalize_file_slice, detect_body_indent, find_post_anchor
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from typing import List, Optional, Tuple, TYPE_CHECKING
if TYPE_CHECKING:
    from doxoade.commands.moddify_sys.mody_patch import Hunk
INDENT_UNIT = "    "  
BODY_INDENT_THRESHOLD = 2  
_GENERIC_HEADERS = frozenset({
    '}', '{', '};', ');', ')', '(', ']', '[',
    'break;', 'break', 'continue;', 'continue',
    'return;', 'else', 'else {', 'do {',
    'default:', 'case',
})
def _is_significant_line(norm: str) -> bool:
    if not norm or norm in _GENERIC_HEADERS:
        return False
    if len(norm) < 6:
        return False
    return any(c.isalpha() for c in norm)
def desconcatenate_line(line: str, indent_unit: str = INDENT_UNIT) -> List[str]:
    stripped = line.strip()
    if not stripped:
        return [line]
    m = re.match(r'^(\s*)([^:]+:)\s*(.+)$', line)
    if not m:
        return [line]
    indent = m.group(1)
    header = m.group(2).strip()
    body = m.group(3).strip()
    if (header.endswith('{') or header.endswith('[') or 
        '=' in header or 
        (':' in body and '{' in body)):
        return [line]
    valid_headers = ('def ', 'class ', 'if ', 'elif ', 'else', 'for ', 'while ', 
                    'with ', 'try', 'except ', 'finally')
    if not any(header.startswith(kw) for kw in valid_headers):
        return [line]
    return [
        f"{indent}{header}",
        f"{indent}{indent_unit}{body}",
    ]
def desconcatenate_context(hunk: "Hunk", indent_unit: str = INDENT_UNIT) -> List[str]:
    result = []
    for pl in hunk.lines:
        if pl.kind == ' ':
            expanded = desconcatenate_line(pl.text, indent_unit)
            result.extend(expanded)
        else:
            result.append(pl.text)
    return result
def collect_headers(hunk: "Hunk", indices: List[int], indent_unit: str = INDENT_UNIT) -> List[str]:
    headers = []
    for i in indices:
        expanded = desconcatenate_line(hunk.lines[i].text, indent_unit)
        for l in expanded:
            norm = normalize_line(l)
            if not norm:
                continue
            if norm in _GENERIC_HEADERS:
                continue  
            if not is_indented(l):
                headers.append(norm)
    return headers
def is_indented(line: str, threshold: int = BODY_INDENT_THRESHOLD) -> bool:
    return len(line) - len(line.lstrip()) >= threshold
def normalize_line(line: str) -> str:
    line = line.rstrip('\r\n').rstrip()
    line = re.sub(r'\s*(?:
    return re.sub(r'\s+', ' ', line).strip()
def find_anchor_in_file(
    file_lines: List[str], 
    headers: List[str], 
    start: int = 0
) -> Optional[int]:
    if not headers:
        return None
    norm_file = [normalize_line(l) for l in file_lines]
    total = len(norm_file)
    if len(headers) > total:
        return None
    for cand in range(start, total - len(headers) + 1):
        if norm_file[cand:cand + len(headers)] == headers:
            return cand
    return None
def find_addition_location(
    file_lines: List[str],
    hunk: "Hunk",
    target_idx: int,
    max_offset: int = 200,
) -> Tuple[Optional[int], int, str, int, List[int]]:
    context_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == ' ']
    plus_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == '+']
    if not context_indices:
        return (target_idx, 0, 'ADD_ONLY', 0, [target_idx])
    first_plus = plus_indices[0]
    pre_context_indices = [i for i in context_indices if i < first_plus]
    post_context_indices = [i for i in context_indices if i > first_plus]
    pre_headers = collect_headers(hunk, pre_context_indices)
    post_headers = collect_headers(hunk, post_context_indices)
    pre_matches = []
    if pre_headers:
        for cand in range(len(file_lines) - len(pre_headers) + 1):
            if normalize_file_slice(file_lines, cand, len(pre_headers)) == pre_headers:
                pre_matches.append(cand)
        if pre_matches:
            pre_matches.sort(key=lambda c: abs(c - target_idx))
            pre_loc = pre_matches[0]
            pre_end = pre_loc + len(pre_headers)
            post_loc = find_anchor_in_file(file_lines, post_headers, start=pre_end)
            if post_loc is not None and post_loc >= pre_end:
                return (
                    post_loc, post_loc - target_idx,
                    'ADD_ONLY_BOTH_ANCHORS', 0, [post_loc]
                )
            best = pre_end
            body_indent = detect_body_indent(file_lines, best)
            if body_indent:
                while best < len(file_lines) and file_lines[best].startswith(body_indent):
                    best += 1
            while best < len(file_lines) and not normalize_line(file_lines[best]):
                best += 1
            if post_loc is not None and best > post_loc:
                best = post_loc
            return (best, best - target_idx, 'ADD_ONLY_PRE_HEADER', 0, pre_matches[:5])
    if post_headers and len(post_headers) >= 2:
        post_matches = []
        for cand in range(len(file_lines) - len(post_headers) + 1):
            if normalize_file_slice(file_lines, cand, len(post_headers)) == post_headers: post_matches.append(cand)
        if post_matches:
            pre_matches.sort(key=lambda c: abs(c - target_idx))
            best = post_matches[0]
            return (best, best - target_idx, 'ADD_ONLY_POST_HEADER', 0, post_matches[:5])
    post_sig = [normalize_line(hunk.lines[i].text) for i in post_context_indices if _is_significant_line(normalize_line(hunk.lines[i].text))]
    if post_sig:
        target_norm = post_sig[0]
        matches = [i for i, ln in enumerate(file_lines) if normalize_line(ln) == target_norm]
        if len(matches) == 1 or (matches and abs(matches[0] - target_idx) <= max_offset):
            matches.sort(key=lambda c: abs(c - target_idx))
            hit = matches[0]
            insert_loc = hit
            while insert_loc > 0 and normalize_line(file_lines[insert_loc - 1]) in _GENERIC_HEADERS:
                insert_loc -= 1
            while insert_loc > 0 and not normalize_line(file_lines[insert_loc - 1]):
                insert_loc -= 1
            return (insert_loc, insert_loc - target_idx, 'ADD_ONLY_POST_SIGNIFICANT', 1, matches[:5])
    for i in context_indices:
        expanded = desconcatenate_line(hunk.lines[i].text)
        full_context.extend([normalize_line(l) for l in expanded])
    all_matches = []
    for cand in range(len(file_lines) - len(full_context) + 1):
        if normalize_file_slice(file_lines, cand, len(full_context)) == full_context:
            all_matches.append(cand)
    if all_matches:
        all_matches.sort(key=lambda c: abs(c - target_idx))
        best = all_matches[0]
        insert_offset = 0
        for i in context_indices:
            if i < first_plus:
                expanded = desconcatenate_line(hunk.lines[i].text)
                insert_offset += len(expanded)
        insert_loc = best + insert_offset
        return (insert_loc, insert_loc - target_idx, 'ADD_ONLY_CTX_DESCONC', 0, all_matches[:5])
    clean_ctx = [normalize_line(hunk.lines[i].text) for i in context_indices if normalize_line(hunk.lines[i].text)]
    if len(clean_ctx) >= 3:
        for cand in range(len(file_lines)):
            matched = 0
            fi = cand
            while fi < len(file_lines) and matched < len(clean_ctx):
                fnorm = normalize_line(file_lines[fi])
                if not fnorm:
                    fi += 1
                    continue
                if fnorm == clean_ctx[matched]:
                    matched += 1
                    fi += 1
                else:
                    break
            if matched == len(clean_ctx):
                pre_cnt = sum(1 for i in context_indices if i < first_plus and normalize_line(hunk.lines[i].text))
                c_idx = cand
                seen = 0
                while c_idx < len(file_lines) and seen < pre_cnt:
                    if normalize_line(file_lines[c_idx]):
                        seen += 1
                    c_idx += 1
                while c_idx < len(file_lines) and not normalize_line(file_lines[c_idx]):
                    c_idx += 1
                return (c_idx, c_idx - target_idx, 'ADD_ONLY_BLANK_TOLERANT', matched, [cand])
    if context_indices and len(context_indices) >= 2:
        return (None, 0, 'NONE', 0, [])
    return (target_idx, 0, 'ADD_ONLY_FALLBACK', 0, [target_idx])
def normalize_file_slice(file_lines: List[str], start: int, length: int) -> List[str]:
    return [normalize_line(file_lines[start + i]) for i in range(length)]
def detect_body_indent(file_lines: List[str], start: int) -> Optional[str]:
    if start >= len(file_lines):
        return None
    raw = file_lines[start]
    if not raw.strip():
        return None
    indent_len = len(raw) - len(raw.lstrip())
    if indent_len < BODY_INDENT_THRESHOLD:
        return None
    return ' ' * indent_len
def find_post_anchor(
    file_lines: List[str], hunk: "Hunk", loc: int
) -> Optional[int]:
    context_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == ' ']
    plus_indices = [i for i, pl in enumerate(hunk.lines) if pl.kind == '+']
    if not plus_indices:
        return None
    first_plus = plus_indices[0]
    post_context_indices = [i for i in context_indices if i > first_plus]
    if not post_context_indices:
        return None
    post_headers = collect_headers(hunk, post_context_indices)
    if not post_headers:
        return None
    return find_anchor_in_file(file_lines, post_headers, start=loc)
```

### ⚡ [Hades] `metalcraft.toml`
- **Complexity:** 4 | **Status:** stable_toml
- **Functions:** targets
- **Graph Neighbors:**
  - `doxoade/commands/engine_cmd.py`
  - `doxoade/commands/init_systems/init_cmd.py`
  - `doxoade/commands/intelligence_systems/blitz_updates.md`
  - `doxoade/commands/janus_cmd/metalcraft.py`
  - `doxoade/commands/lua_cmd/lua_commands.py`
  - `doxoade/commands/macrothon_systems/macrothon_builder.py`
  - `doxoade/commands/macrothon_systems/macrothon_executor.py`
  - `doxoade/tools/metalcraft/metal_engine.py`
  - `doxoade/tools/rev_eng/studys/rev_eng/00_plano.md`
  - `doxoade/tools/rev_eng/taskier_reveng.md`
  - `intelligence.toml`
  - `mody.md`

```toml
# Nexus Metalcraft Configuration
[project]
name = "doxoade"
version = "1.0.0"
type = "executable"
[compiler]
engine = "gcc"
std = "c11"
opt = "O2"
shield = true
incremental = true
[paths]
sources = ["src/*.c", "tests/memory_chaos_v4.c"]
headers = [
    "include/",
    "doxoade/tools/vulcan/diagnostic/soteria/include"
]
output = "bin/"
# -- Targets de TESTE (com Sotria) ------------------------------
[[targets]]
name = "gordian_test"
sources = ["doxoade/experiments/soteria_lab/gordian_lab.c"]
output = "bin/gordian_test.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
[[targets]]
name = "stress_test"
sources = ["doxoade/experiments/soteria_lab/stress_native.c"]
output = "bin/stress_native.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
[[targets]]
name = "final_strike"
sources = ["tests/final_strike.c"]
output = "bin/final_strike.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
[[targets]]
name = "memory_chaos"
sources = ["tests/memory_chaos_v4.c"]
output = "bin/memory_chaos_v4.exe"
opt = "O0"
# -- Targets de INFRAESTRUTURA (SEM Sotria) ---------------------
[[targets]]
name = "soteria_scribe_advance"
sources = ["doxoade/tools/vulcan/native/soteria_scribe_advance.c"]
output = "doxoade/tools/vulcan/native/soteria_scribe_advance.dll"
flags = ["-shared"]
opt = "O3"
soteria = false
[[targets]]
name = "vls_scanner"
sources = ["doxoade/tools/vulcan/native/vls_scanner.c"]
output = "doxoade/tools/vulcan/native/vls_scanner.dll"
flags = ["-shared"]
opt = "O3"
soteria = false
[[targets]]
name = "hermes_async_log"
sources = ["doxoade/tools/hermes_systems/native/hermes_async_log.c"]
output = "doxoade/tools/hermes_systems/native/hermes_async_log.dll"
opt = "O3"
flags = ["-shared", "-lws2_32"] # <--- ADICIONE "-lws2_32"
soteria = false
[[targets]]
name = "async_log"
sources = ["doxoade/tools/async_log_systems/native/async_log.c"]
output = "doxoade/tools/async_log_systems/native/async_log.dll"
opt = "O3"
flags = ["-shared"]
soteria = false
[[targets]]
name = "hermes_bridge_soteria"
sources = [
    "doxoade/tools/hermes_systems/native/hermes_py_utils.c",
    "doxoade/tools/hermes_systems/native/hermes_cache.c",
    "doxoade/tools/hermes_systems/native/hermes_hbc5_parser.c",
    "doxoade/tools/hermes_systems/native/hermes_hbc6_patches.c",
    "doxoade/tools/hermes_systems/native/hermes_async_log.c",
    "doxoade/tools/hermes_systems/native/lz4.c"
]
output = "doxoade/tools/hermes_systems/native/hermes_bridge_soteria.pyd"
opt = "O3"
flags = ["-shared", "-msse4.2", "-mpopcnt", "-DSOTERIA_NO_ALLOC_HOOKS", "-lws2_32"] # <--- ADICIONE "-lws2_32"
soteria = false
# -- Targets de RE (doxreveng) ---------------------------------
[[targets]]
name = "doxreveng"
sources = [
    "doxoade/tools/rev_eng/src/main.c",
    "doxoade/tools/rev_eng/src/file_reader.c",
    "doxoade/tools/rev_eng/src/pe_parser.c",
    "doxoade/tools/rev_eng/src/hex_dump.c",
    "doxoade/tools/rev_eng/src/string_scan.c",
    "doxoade/tools/rev_eng/src/pre_ir.c",
    "doxoade/tools/rev_eng/src/decoder.c",
    "doxoade/tools/rev_eng/src/disasm.c",
    "doxoade/tools/rev_eng/src/cfg.c",
    "doxoade/tools/rev_eng/src/decoder_backend.c",
    "doxoade/tools/rev_eng/src/doctor.c",
    "doxoade/tools/rev_eng/src/functions.c",
    "doxoade/tools/rev_eng/src/patterns.c",
    "doxoade/tools/rev_eng/src/xref.c",
    "doxoade/tools/rev_eng/src/dominators.c",
    "doxoade/tools/rev_eng/src/defaultier.c",
    "doxoade/tools/rev_eng/src/structure.c", 
    "doxoade/tools/rev_eng/src/varname.c"
]
output = "doxoade/tools/rev_eng/bin/doxreveng.exe"
flags = [
    "-Idoxoade/tools/rev_eng/include",
    "-Ithirdparty/capstone-src/install/include",
    "-DHAVE_CAPSTONE",
    "-Lthirdparty/capstone-src/install/lib",
    "-lcapstone",
]
opt = "O2"
soteria = false
# -- Degrau 0: alvos de teste (gabarito) -----------------------
[[targets]]
name = "degrau0_O0_g"
sources = ["doxoade/tools/rev_eng/exp/fixtures/degrau0.c"]
output = "doxoade/tools/rev_eng/tests/fixtures/degrau0_O0_g.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "degrau0_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/degrau0.c"]
output = "doxoade/tools/rev_eng/tests/fixtures/degrau0_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
# -- Fixtures de Padrão: pattern_if ---------------------------
[[targets]]
name = "pattern_if_O0"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if_O0.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "pattern_if_O2"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if_O2.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
[[targets]]
name = "pattern_if_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
# -- Fixtures de Padrão: pattern_while ------------------------
[[targets]]
name = "pattern_while_O0"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while_O0.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "pattern_while_O2"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while_O2.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
[[targets]]
name = "pattern_while_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
# -- Fixtures de Padrão: pattern_for --------------------------
[[targets]]
name = "pattern_for_O0"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for_O0.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "pattern_for_O2"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for_O2.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
[[targets]]
name = "pattern_for_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
# -- Fixtures de Padrão: pattern_if ---------------------------
[[targets]]
name = "pattern_if_O0"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if_O0.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "pattern_if_O2"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if_O2.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
[[targets]]
name = "pattern_if_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_if_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
# -- Fixtures de Padrão: pattern_while ------------------------
[[targets]]
name = "pattern_while_O0"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while_O0.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "pattern_while_O2"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while_O2.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
[[targets]]
name = "pattern_while_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_while_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
# -- Fixtures de Padrão: pattern_for --------------------------
[[targets]]
name = "pattern_for_O0"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for_O0.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "pattern_for_O2"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for_O2.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
[[targets]]
name = "pattern_for_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
# -- Fixtures de Padrão: pattern_switch -----------------------
[[targets]]
name = "pattern_switch_O0"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_switch.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_switch_O0.exe"
flags = ["-g", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O0"
soteria = false
[[targets]]
name = "pattern_switch_O2"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_switch.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_switch_O2.exe"
flags = ["-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
[[targets]]
name = "pattern_switch_O2_s"
sources = ["doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_switch.c"]
output = "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_switch_O2_s.exe"
flags = ["-s", "-fno-stack-protector", "-fno-asynchronous-unwind-tables"]
opt = "O2"
soteria = false
```

### ⚡ [Zeus] `doxoade/commands/moddify.py`
- **Complexity:** 22 | **Status:** stable
- **Functions:** _backup_file, _read_lines, _write_lines, _parse_line_range, moddify, mod_show, mod_replace, mod_remove, mod_add

```python
import click
import shutil
from doxoade.tools.doxcolors import Fore
from ..chronos import chronos_recorder
def _backup_file(file_path):
    shutil.copy2(file_path, f'{file_path}.bak')
def _read_lines(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.readlines()
def _write_lines(file_path, lines):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            old_content = f.read()
    except FileNotFoundError:
        old_content = ''
    new_content = ''.join(lines)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    if hasattr(chronos_recorder, 'log_file_change'):
        chronos_recorder.log_file_change(file_path, old_content, new_content, operation='MODIFY')
def _parse_line_range(range_str, max_lines):
    lines = set()
    parts = range_str.split(',')
    for part in parts:
        if '-' in part:
            start, end = part.split('-')
            start, end = (int(start), int(end))
            lines.update(range(start, end + 1))
        else:
            lines.add(int(part))
    return {l for l in lines if 1 <= l <= max_lines}
@click.group('moddify')
def moddify():
    pass
try:
    from doxoade.commands.moddify_sys.mody_patch import mod_patch
    moddify.add_command(mod_patch, 'patch')
except ImportError as e:
    from doxoade.tools.error_info import handle_error
    handle_error(e, context="Comando Patch", debug=True)
@moddify.command('show')
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--search', '-s', help='Filtra linhas contendo este texto.')
@click.option('--part', '-p', help="Exibe intervalo de linhas (ex: '10-20').")
def mod_show(file_path, search, part):
    lines = _read_lines(file_path)
    target_lines = set()
    if part:
        target_lines = _parse_line_range(part, len(lines))
    else:
        target_lines = set(range(1, len(lines) + 1))
    click.echo(Fore.CYAN + f'--- {file_path} ---')
    for i, line in enumerate(lines):
        line_num = i + 1
        if line_num not in target_lines:
            continue
        if search and search not in line:
            continue
        display_line = line.rstrip()
        if search:
            display_line = display_line.replace(search, Fore.RED + search + Fore.WHITE)
        click.echo(f'{Fore.BLUE}{line_num:4}:{Fore.WHITE} {display_line}')
@moddify.command('replace')
@click.argument('file_path', type=click.Path(exists=True))
@click.argument('pairs', nargs=-1)
@click.option('--line', '-l', help="Aplica apenas nas linhas especificadas (ex: '10' ou '10-20').")
def mod_replace(file_path, pairs, line):
    if len(pairs) % 2 != 0:
        click.echo(Fore.RED + 'Erro: O número de argumentos de substituição deve ser par (velho novo).')
        return
    _backup_file(file_path)
    lines = _read_lines(file_path)
    target_lines = None
    if line:
        target_lines = _parse_line_range(line, len(lines))
    replacements = []
    for i in range(0, len(pairs), 2):
        replacements.append((pairs[i], pairs[i + 1]))
    new_lines = []
    count = 0
    for i, content in enumerate(lines):
        line_num = i + 1
        if target_lines and line_num not in target_lines:
            new_lines.append(content)
            continue
        current_line = content
        for old, new in replacements:
            if old in current_line:
                current_line = current_line.replace(old, new)
                count += 1
        new_lines.append(current_line)
    _write_lines(file_path, new_lines)
    click.echo(Fore.GREEN + f'[MODDIFY] Realizadas {count} substituições em {file_path}.')
@moddify.command('remove')
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--line', '-l', help="Linhas para remover (ex: '10', '1-5', '1,3').")
@click.option('--content', '-c', help='Conteúdo exato da linha para remover.')
def mod_remove(file_path, line, content):
    _backup_file(file_path)
    lines = _read_lines(file_path)
    lines_to_remove = set()
    if line:
        lines_to_remove.update(_parse_line_range(line, len(lines)))
    new_lines = []
    removed_count = 0
    for i, l in enumerate(lines):
        line_num = i + 1
        if line_num in lines_to_remove:
            removed_count += 1
            continue
        if content and content.strip() == l.strip():
            removed_count += 1
            continue
        new_lines.append(l)
    _write_lines(file_path, new_lines)
    click.echo(Fore.GREEN + f'[MODDIFY] Removidas {removed_count} linha(s).')
@moddify.command('add')
@click.argument('file_path', type=click.Path(exists=True))
@click.argument('content')
@click.option('--line', '-l', type=int, help='Número da linha onde inserir.')
@click.option('--delimiter', '-d', default='@@', help='Delimitador de nova linha (padrão: @@).')
def mod_add(file_path, content, line, delimiter):
    _backup_file(file_path)
    lines = _read_lines(file_path)
    content_lines = content.split(delimiter)
    new_lines_to_insert = [l + '\n' for l in content_lines]
    if line:
        if line < 1:
            line = 1
        insert_idx = line - 1
        if insert_idx > len(lines):
            lines.extend(new_lines_to_insert)
        else:
            lines[insert_idx:insert_idx] = new_lines_to_insert
        loc_msg = f'na linha {line}'
    else:
        lines.extend(new_lines_to_insert)
        loc_msg = 'ao final'
    _write_lines(file_path, lines)
    count = len(new_lines_to_insert)
    click.echo(Fore.GREEN + f'[MODDIFY] Adicionado {count} linha(s) em {file_path} ({loc_msg}).')
```

### ⚡ [Hades] `doxoade/chronos.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** __init__, _scan_tree, run, stop, get_stats, _check_memory_safety, __init__, run, stop, get_hot_lines, __init__, start_command, _atexit_flush, end_command, check_vulcan_efficiency
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import uuid
import time
import threading
import sys
import pstats
import platform
import os
import json
import io
import cProfile
import collections
import atexit
from datetime import datetime, timezone
from doxoade.tools.doxcolors import Fore
from doxoade.core_database import get_db_connection
from doxoade.tools.alexandria.engine import alexandria_write
from doxoade.commands.git_systems.git_workflow import release
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
class ResourceMonitor(threading.Thread):
    def __init__(self, pid):
        super().__init__()
        self.pid = pid
        self.running = True
        self.daemon = True
        self.peaks = {'cpu_percent': 0.0, 'memory_mb': 0.0, 'io_read_start': 0, 'io_write_start': 0, 'io_read_max': 0, 'io_write_max': 0}
    def _scan_tree(self, parent_proc):
        cpu_total = 0.0
        mem_total = 0.0
        r_total = 0
        w_total = 0
        try:
            children = parent_proc.children(recursive=False)
            procs = [parent_proc] + children if children else [parent_proc]
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            procs = [parent_proc]
        for p in procs:
            try:
                cpu_total += p.cpu_percent(interval=None)
                mem_total += p.memory_info().rss
                io_c = p.io_counters()
                r_total += io_c.read_bytes
                w_total += io_c.write_bytes
            except (psutil.NoSuchProcess, psutil.AccessDenied, AttributeError):
                continue
        return (cpu_total, mem_total / (1024 * 1024), r_total, w_total)
    def run(self):
        if not HAS_PSUTIL:
            return
        try:
            parent = psutil.Process(self.pid)
            parent.cpu_percent(interval=None)
            try:
                io_init = parent.io_counters()
                self.peaks['io_read_start'] = io_init.read_bytes
                self.peaks['io_write_start'] = io_init.write_bytes
            except Exception:
                pass
            while self.running:
                cpu, mem, r_tree, w_tree = self._scan_tree(parent)
                if cpu > self.peaks['cpu_percent']:
                    self.peaks['cpu_percent'] = cpu
                if mem > self.peaks['memory_mb']:
                    self.peaks['memory_mb'] = mem
                if r_tree > self.peaks['io_read_max']:
                    self.peaks['io_read_max'] = r_tree
                if w_tree > self.peaks['io_write_max']:
                    self.peaks['io_write_max'] = w_tree
                time.sleep(0.25)
            _, _, r_end, w_end = self._scan_tree(parent)
            self.peaks['io_read_end'] = r_end
            self.peaks['io_write_end'] = w_end
        except (psutil.NoSuchProcess, Exception):
            pass
    def stop(self):
        self.running = False
    def get_stats(self):
        read_bytes = max(0, self.peaks['io_read_max'] - self.peaks['io_read_start'])
        write_bytes = max(0, self.peaks['io_write_max'] - self.peaks['io_write_start'])
        return {'cpu': round(self.peaks['cpu_percent'], 1), 'ram': round(self.peaks['memory_mb'], 1), 'read': round(read_bytes / (1024 * 1024), 3), 'write': round(write_bytes / (1024 * 1024), 3)}
    def _check_memory_safety(self, mem_mb):
        RAM_SAFETY_THRESHOLD = 1024.0
        if mem_mb > RAM_SAFETY_THRESHOLD:
            print(f'\n🚨 {Fore.RED}[AEGIS MEMORY GUARD]{Fore.RESET} Doxoade excedeu limite de segurança (1GB).')
            print('   > Abortando tarefa para evitar instabilidade no Windows.')
            os._exit(1)
class CodeSampler(threading.Thread):
    _NOISE_SUFFIXES = frozenset({'<frozen', 'chronos.py', 'threading.py', 'shadow_matrix.py'})
    def __init__(self, interval=0.025):  
        super().__init__(daemon=True)
        self.interval = interval
        self.running = True
        self.samples = collections.defaultdict(int)
        self.main_thread_id = threading.main_thread().ident
        self.target_thread_id = getattr(chronos_recorder, 'main_thread_id', None) or threading.main_thread().ident
    def run(self):
        lib_path = os.path.dirname(os.__file__).lower().replace('\\', '/')
        noise_check = self._NOISE_SUFFIXES
        while self.running:
            time.sleep(self.interval)
            try:
                frame = sys._current_frames().get(self.main_thread_id)
                while frame:
                    filename = frame.f_code.co_filename
                    norm_file = filename.lower().replace('\\', '/')
                    if any((x in norm_file for x in noise_check)) or norm_file.startswith(lib_path):
                        frame = frame.f_back
                        continue
                    self.samples[os.path.abspath(filename), frame.f_lineno] += 1
                    break
            except Exception:
                import sys as dox_exc_sys
                _, exc_obj, exc_tb = dox_exc_sys.exc_info()
                fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                line_number = exc_tb.tb_lineno
                print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
    def stop(self):
        self.running = False
    def get_hot_lines(self, limit=10):
        return sorted(self.samples.items(), key=lambda item: item[1], reverse=True)[:limit]
class ChronosRecorder:
    def __init__(self):
        self.session_uuid = str(uuid.uuid4())
        self.monitor = None
        self.profiler = None
        self.sampler = None
        self.system_context = {}
        self._ended = False
        self._perf_start = None
    def start_command(self, ctx):
        if ctx.invoked_subcommand:
            self.cmd_name = ctx.invoked_subcommand
        else:
            self.cmd_name = ctx.command.name if ctx else 'unknown'
        self.system_context = {'os': platform.system(), 'release': platform.release(), 'arch': platform.machine(), 'python': platform.python_version(), 'processor': platform.processor(), 'cores': psutil.cpu_count() if HAS_PSUTIL else 1}
        self.monitor = ResourceMonitor(os.getpid())
        self.monitor.start()
        self.profiler = cProfile.Profile()
        try:
            self.profiler.enable()
        except ValueError:
            self.profiler = None
            import sys as _sys
            _sys.stderr.write(" \x1b[90m[CHRONOS] Profiler passivo (Flow Ativo).\x1b[0m\n")
        self.sampler = CodeSampler(interval=0.01)
        self.sampler.start()
        self.start_timestamp = datetime.now(timezone.utc).isoformat()
        self.full_cmd = ' '.join(sys.argv)
        self.work_dir = os.getcwd()
        self._perf_start = time.perf_counter()
        self._ended = False
        atexit.register(self._atexit_flush)
    def _atexit_flush(self):
        if self._ended or self._perf_start is None:
            return
        duration_ms = (time.perf_counter() - self._perf_start) * 1000
        exc_type, exc_val, _ = sys.exc_info()
        inferred_code = 0
        if exc_type is not None:
            if issubclass(exc_type, SystemExit):
                inferred_code = exc_val.code if isinstance(exc_val.code, int) else 1 if exc_val.code else 0
            else:
                inferred_code = 1 
        self.end_command(exit_code=inferred_code, duration_ms=duration_ms)
    def end_command(self, exit_code, duration_ms):
        from doxoade.tools.alexandria.engine import alexandria_write
        if self._ended:
            return
        self._ended = True
        if not self.monitor:
            return
        self.monitor.stop()
        self.sampler.stop()
        resources = self.monitor.get_stats()
        hot_lines = self.sampler.get_hot_lines()
        profile_text = ""
        if self.profiler is not None:
            try:
                self.profiler.disable()
                s = io.StringIO()
                ps = pstats.Stats(self.profiler, stream=s).sort_stats('cumulative')
                ps.print_stats(15)
                profile_text = s.getvalue()
            except Exception:
                pass
        top_funcs = []
        for line in profile_text.splitlines():
            if '(' in line and ')' in line and (os.getcwd() in line):
                top_funcs.append(line.strip())
        line_profile_data = []
        for (fname, lineno), hits in hot_lines:
            line_profile_data.append({'file': fname.replace('\\', '/'), 'line': lineno, 'hits': hits})
        if hasattr(self, 'vulcan_stats'):
            self.system_context['vulcan_stats'] = self.vulcan_stats
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='command_history'")
            if not cursor.fetchone():
                conn.close()
                return
            alexandria_write('''
                INSERT INTO command_history 
                (session_uuid, timestamp, command_name, full_command_line, working_dir,
                 exit_code, duration_ms, cpu_percent, peak_memory_mb,
                 io_read_mb, io_write_mb, line_profile_data, system_info)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.session_uuid, self.start_timestamp, self.cmd_name, self.full_cmd, self.work_dir,
                exit_code, duration_ms, resources['cpu'], resources['ram'],
                resources['read'], resources['write'], 
                json.dumps(line_profile_data), json.dumps(self.system_context)
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            from traceback import print_tb as exc_trace
            import sys as dox_exc_sys
            dox_exc_sys.stderr.write(f"\n\x1b[31m[CHRONOS ERROR] Falha ao persistir telemetria: {e}\x1b[0m\n")
            _, exc_obj, exc_tb = dox_exc_sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_number = exc_tb.tb_lineno
            print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
            exc_trace(exc_tb)
    def check_vulcan_efficiency(self, func_name, py_time, native_time):
        gain = py_time / native_time
        if gain < 1.1:
            pass
chronos_recorder = ChronosRecorder()
```

### ⚡ [Hades] `doxoade/commands/check_systems/checkshot.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** to_dict, total_findings, critical_count, __init__, _create_snapshot, _cleanup, analyze, _extract_json
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import shutil
import subprocess
import sys
import uuid
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional
@dataclass
class CheckShotResult:
    success: bool
    exit_code: int
    summary: Dict[str, int] = field(default_factory=dict)
    findings: List[Dict[str, Any]] = field(default_factory=list)
    raw_stdout: str = ""
    raw_stderr: str = ""
    snapshot_dir: Optional[str] = None
    error: Optional[str] = None
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    @property
    def total_findings(self) -> int:
        return len(self.findings)
    @property
    def critical_count(self) -> int:
        return sum(
            1 for f in self.findings
            if str(f.get("severity", "")).upper() in ("CRITICAL", "ERROR")
        )
class CheckShot:
    DEFAULT_TIMEOUT = 60
    def __init__(self, project_root: Path, keep: bool = False):
        self.project_root = Path(project_root).resolve()
        self.keep = keep
        self._snapshot_dir: Optional[Path] = None
        self._session_id: Optional[str] = None
    def _create_snapshot(self, rel_path: str) -> Path:
        self._session_id = uuid.uuid4().hex[:12]
        base = self.project_root / ".doxoade" / "checkshot" / self._session_id
        base.mkdir(parents=True, exist_ok=True)
        (base / "pyproject.toml").write_text(
            '[project]\nname = "checkshot"\nversion = "0.0.0"\n'
            '[tool.doxoade]\nsource_dir = "."\nignore = []\n',
            encoding="utf-8",
        )
        target = base / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        self._snapshot_dir = base
        return target
    def _cleanup(self) -> None:
        if self.keep or not self._snapshot_dir:
            return
        try:
            shutil.rmtree(self._snapshot_dir, ignore_errors=True)
        except Exception:
            pass
    def analyze(
        self,
        modified_content: str,
        rel_path: str,
        extra_args: Optional[List[str]] = None,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> CheckShotResult:
        rel_path = rel_path.replace("\\", "/").lstrip("/")
        if not rel_path:
            return CheckShotResult(
                success=False, exit_code=-1,
                error="rel_path vazio",
            )
        try:
            target = self._create_snapshot(rel_path)
            target.write_text(modified_content, encoding="utf-8")
        except Exception as e:
            self._cleanup()
            return CheckShotResult(
                success=False, exit_code=-1,
                error=f"Falha ao criar snapshot: {e}",
            )
        cmd = [
            sys.executable, "-m", "doxoade", "check",
            str(target),
            "--format", "json",
            "--no-cache",
            "--fast",
        ]
        if extra_args:
            cmd.extend(extra_args)
        env = os.environ.copy()
        env["DOXOADE_MODE"] = "direct"
        env["DOXOADE_RESCUE"] = "0"
        result = CheckShotResult(success=False, exit_code=-1,
                                 snapshot_dir=str(self._snapshot_dir))
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(self._snapshot_dir),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                env=env,
            )
            result.exit_code = proc.returncode
            result.raw_stdout = proc.stdout or ""
            result.raw_stderr = proc.stderr or ""
            payload = self._extract_json(result.raw_stdout)
            if payload is None:
                if proc.returncode == 0:
                    result.success = True
                else:
                    result.error = (
                        result.raw_stderr.strip().splitlines()[-1]
                        if result.raw_stderr.strip() else
                        f"check saiu com código {proc.returncode} sem JSON"
                    )
            else:
                result.success = True
                result.summary = payload.get("summary", {}) or {}
                result.findings = payload.get("findings", []) or []
        except subprocess.TimeoutExpired:
            result.error = f"check excedeu {timeout}s"
        except FileNotFoundError:
            result.error = "Python/doxoade não encontrado no PATH"
        except Exception as e:
            result.error = f"Erro ao invocar check: {e}"
        finally:
            self._cleanup()
        return result
    @staticmethod
    def _extract_json(stdout: str) -> Optional[Dict[str, Any]]:
        if not stdout:
            return None
        idx = stdout.find("{")
        if idx < 0:
            return None
        try:
            decoder = json.JSONDecoder()
            data, _ = decoder.raw_decode(stdout[idx:])
            if isinstance(data, dict):
                return data
        except Exception:
            return None
        return None
```

### ⚡ [Zeus] `doxoade/commands/engine_cmd.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** engine_group, engine_status, engine_enable, engine_disable, engine_reset

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from doxoade.tools.filesystem import _find_project_root
from doxoade.boot import (
    load_engine_config,
    save_engine_config,
    DEFAULT_ENGINES,
    get_engine_config_path
)
@click.group('engine')
def engine_group():
    pass
@engine_group.command('status')
def engine_status():
    root = _find_project_root(os.getcwd())
    cfg = load_engine_config(root)
    console = Console()
    table = Table(
        title="⚙️  PAINEL DE MOTORES DE BACKGROUND (DOXOADE BOOT)",
        header_style="bold cyan",
        border_style="dim cyan"
    )
    table.add_column("Motor ID", style="bold white", width=18)
    table.add_column("Status", width=12)
    table.add_column("Finalidade / Papel", style="dim white")
    descriptions = {
        "hermes_init": "Bootstrap nativo C de módulos críticos",
        "metalcraft": "Compilação de alvos C (metalcraft.toml)",
        "hermes_diag": "Diagnostic Hooks e Logger Assíncrono",
        "abi_gate": "Auditor de arquitetura de binários .pyd/.so",
        "vulcan_meta": "Interceptador Tier 1 de imports nativos",
        "shadow_runtime": "Vigilância NSR e injeção de vacinas AST",
        "horus": "Observabilidade de incepção",
        "lazarus": "Escudo de resgate global (sys.excepthook)",
        "hermes_bridge": "Bridge C SSE 4.2 compilado",
        "hbc6": "Carregador de bytecode comprimido HBC6",
    }
    for engine_id, is_active in cfg.items():
        status_badge = "[bold green]🟢 ATIVO[/bold green]" if is_active else "[bold red]🔴 DESLIGADO[/bold red]"
        desc = descriptions.get(engine_id, "Subsistema interno")
        table.add_row(engine_id, status_badge, desc)
    console.print("\n")
    console.print(table)
    console.print("[bold yellow]Topologia sys.meta_path ativa:[/bold yellow]")
    for i, finder in enumerate(sys.meta_path):
        name = getattr(finder, '__name__', type(finder).__name__)
        name = finder.__name__ if hasattr(finder, '__name__') else type(finder).__name__
        console.print(f"  {i}. [cyan]{name}[/cyan]")
    conf_path = get_engine_config_path(root)
    console.print(f"\n[dim]Arquivo de configuração: {conf_path}[/dim]\n")
@engine_group.command('enable')
@click.argument('engine_name')
def engine_enable(engine_name: str):
    root = _find_project_root(os.getcwd())
    cfg = load_engine_config(root)
    key = engine_name.lower().strip()
    if key not in DEFAULT_ENGINES:
        click.secho(f"Motor '{key}' não reconhecido.", fg="red")
        click.echo(f"Opções válidas: {', '.join(DEFAULT_ENGINES.keys())}")
        return
    cfg[key] = True
    save_engine_config(root, cfg)
    click.secho(f"✔ Motor '{key}' ATIVADO com sucesso.", fg="green", bold=True)
@engine_group.command('disable')
@click.argument('engine_name')
def engine_disable(engine_name: str):
    root = _find_project_root(os.getcwd())
    cfg = load_engine_config(root)
    key = engine_name.lower().strip()
    if key not in DEFAULT_ENGINES:
        click.secho(f"Motor '{key}' não reconhecido.", fg="red")
        click.echo(f"Opções válidas: {', '.join(DEFAULT_ENGINES.keys())}")
        return
    cfg[key] = False
    save_engine_config(root, cfg)
    click.secho(f"✔ Motor '{key}' DESATIVADO.", fg="yellow", bold=True)
@engine_group.command('reset')
def engine_reset():
    root = _find_project_root(os.getcwd())
    save_engine_config(root, DEFAULT_ENGINES)
    click.secho("✔ Todos os motores de boot foram restaurados para a configuração padrão.", fg="green", bold=True)
```

### ⚡ [Zeus] `doxoade/commands/init_systems/init_cmd.py`
- **Complexity:** 131 | **Status:** stable
- **Functions:** _inject_metalcraft_existing, _resolve_command_spec, _list_doxoade_commands, _load_port_manifest, _save_port_manifest, _render_json_snippet, _port_doxoade_commands, _render_snippet_diff, _validate_dna_content, _atomic_write_text, _read_text_safe, _rollback_entries, _verify_written_entries, _sha256_text, _relative_source, _expected_dna_content, _collect_dna_statuses, _print_dna_diff, _save_dna_manifest, _update_dna, generate_silo_header, _refactor_to_silo, _generate_pyproject_toml, _generate_intelligence_toml, _generate_main_py, _generate_cli_py, _generate_setup_py, _generate_metalcraft_toml, _generate_main_c, _generate_gitignore, _forge_docs, _generate_pyproject_toml_v2, _forge_admin_venv, _validate_project_name, _resolve_project_path, _forge_foundation, _forge_python_package, _forge_contracts, _inject_dna, _forge_venv, _forge_macrothon, _generate_metalcraft_embark_doc, _forge_metalcraft, _forge_architecture, _consecrate_git, _awaken_up, init
- **⚠️ Technical Debt:** 0 tags, 9 ProDeNov violations

````python
import os
import sys
import re
import json
import click
import ast
import difflib
import shutil
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.commands.init_systems.init_setup import inject_setup_existing
from doxoade.commands.init_systems.init_setup import inject_lan_git_silo
DOXOADE_ROOT = Path(__file__).resolve().parents[2]
CORE_TOOLS = {
    'doxcolors.py':     DOXOADE_ROOT / 'doxoade' / 'tools' / 'doxcolors.py',
    'error_info.py':    DOXOADE_ROOT / 'doxoade' / 'tools' / 'error_info.py',
    'rescue.py':        DOXOADE_ROOT / 'doxoade' / 'rescue.py',
    'telemetry.py':     DOXOADE_ROOT / 'doxoade' / 'tools' / 'telemetry_tools' / 'logger.py',
    'db_utils.py':      DOXOADE_ROOT / 'doxoade' / 'tools' / 'db_utils.py',
    'core_database.py': DOXOADE_ROOT / 'doxoade' / 'core_database.py',
    'nexus_db.py':      DOXOADE_ROOT / 'doxoade' / 'tools' / 'aegis' / 'nexus_db.py',
    'aegis_core.py':    DOXOADE_ROOT / 'doxoade' / 'tools' / 'aegis' / 'aegis_core.py',
    'warden.py':        DOXOADE_ROOT / 'doxoade' / 'tools' / 'aegis' / 'warden.py',
    'nexus.py':         DOXOADE_ROOT / 'doxoade' / 'tools' / 'templates' / 'embedded' / 'nexus.py',
    'runtime.py':       DOXOADE_ROOT / 'doxoade' / 'tools' / 'vulcan' / 'runtime.py',
    'meta_finder.py':   DOXOADE_ROOT / 'doxoade' / 'tools' / 'vulcan' / 'meta_finder.py',
    'opt_cache.py':     DOXOADE_ROOT / 'doxoade' / 'tools' / 'vulcan' / 'opt_cache.py',
    'lib_optimizer.py': DOXOADE_ROOT / 'doxoade' / 'tools' / 'vulcan' / 'lib_optimizer.py',
    'safe_loader.py':   DOXOADE_ROOT / 'doxoade' / 'tools' / 'vulcan' / 'vulcan_safe_loader.py',
}
DNA_MANIFEST_REL = Path(".doxoade") / "dna_manifest.json"
DOX_BRIDGE_TEMPLATE = '''
import importlib
import click
_CANDIDATES = (
    ("doxoade.cli.main", "cli"),
    ("doxoade.cli", "cli"),
    ("doxoade", "cli"),
)
def _load_doxoade_cli():
    errors = []
    for module_name, attr_name in _CANDIDATES:
        try:
            module = importlib.import_module(module_name)
            return getattr(module, attr_name)
        except Exception as e:
            errors.append(f"{module_name}:{attr_name} -> {type(e).__name__}: {e}")
    @click.group()
    def _fallback():
        click.secho("[DOX BRIDGE] CLI do Doxoade não disponível.", fg="red", bold=True)
        for err in errors:
            click.echo(err)
    return _fallback
def load_command(name: str):
    base_cli = _load_doxoade_cli()
    try:
        ctx = click.Context(base_cli, info_name="doxoade")
        cmd = base_cli.get_command(ctx, name)
    except Exception:
        cmd = None
    if cmd is None:
        @click.command(name=name)
        def _missing():
            click.secho(
                f"[DOX BRIDGE] Comando '{name}' não encontrado no Doxoade.",
                fg="red",
                bold=True
            )
        return _missing
    return cmd
import sys
import os
def main():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from {project_name}.cli import main as cli_main
    cli_main()
if __name__ == '__main__':
    main()
import sys
import os
import json
import click
import subprocess
from pathlib import Path
from importlib import import_module
try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, _): return ''
    Fore = _NoColor()
    Style = _NoColor()
class {class_name}(click.Group):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cache_path = Path(".doxoade/help_cache.json")
        self._help_cache = self._load_cache()
        self._local_commands = {{
            'main': '{project_name}.main:main',
        }}
        self._doxoade_commands = {{
            'check': 'doxoade.commands.check:check',
            'flow': 'doxoade.commands.run:flow_command',
            'horus': 'doxoade.commands.horus_cmd:horus_group',
            'save': 'doxoade.commands.git_systems.save:save',
            'sync': 'doxoade.commands.git_systems.git_workflow:sync',
            'mk': 'doxoade.commands.utils:mk',
            'intelligence': 'doxoade.commands.intelligence_systems.intelligence:intelligence',
            'doctor': 'doxoade.commands.vulcan_cmd.vulcan_command:doctor',
'venv': 'doxoade.commands.terminal_sys.venv_cmd:venv_cmd',
        }}
        self._lazy_map = {{**self._local_commands, **self._doxoade_commands}}
    def _load_cache(self):
        if self._cache_path.exists():
            try:
                return json.loads(self._cache_path.read_text())
            except Exception:
                return {{}}
        return {{}}
    def _rebuild_cache(self):
        self._help_cache = {{}}
        for name, path in self._lazy_map.items():
            try:
                mod_path, attr = path.split(':')
                mod = import_module(mod_path)
                cmd = getattr(mod, attr, None)
                if cmd:
                    doc = cmd.__doc__ or ""
                    self._help_cache[name] = doc.strip().split('\\n')[0][:80]
            except Exception:
                self._help_cache[name] = ""
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._cache_path.write_text(json.dumps(self._help_cache, indent=2))
        except Exception:
            pass
    def list_commands(self, ctx):
        return sorted(self._lazy_map.keys())
    def get_command(self, ctx, name):
        if name not in self._lazy_map:
            return None
        if name in self._doxoade_commands:
            return self._create_doxoade_proxy(name)
        try:
            module_path, attr_name = self._lazy_map[name].split(':')
            mod = import_module(module_path)
            cmd = getattr(mod, attr_name)
            return cmd
        except Exception as e:
            click.echo(f"{{Fore.RED}}✘ Erro ao carregar comando '{{name}}': {{e}}{{Style.RESET_ALL}}")
            return None
    def _create_doxoade_proxy(self, cmd_name):
        @click.command(name=cmd_name, context_settings=dict(ignore_unknown_options=True, allow_extra_args=True))
        @click.pass_context
        def proxy(ctx):
            dox_python = self._find_doxoade_venv()
            if not dox_python:
                click.echo(f"{{Fore.RED}}❌ Doxoade não encontrado.{{Style.RESET_ALL}}")
                ctx.exit(1)
            cmd = [dox_python, "-m", "doxoade", cmd_name] + ctx.args
            result = subprocess.run(cmd, cwd=os.getcwd())
            ctx.exit(result.returncode)
        return proxy
    def _find_doxoade_venv(self):
        manifest_path = Path.home() / ".doxoade" / "core_manifest.json"
        if manifest_path.exists():
            try:
                with open(manifest_path, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
                core_root = Path(manifest.get("core_root", ""))
                if core_root.exists():
                    venv_python = core_root / "venv" / "Scripts" / "python.exe" if os.name == 'nt' else core_root / "venv" / "bin" / "python"
                    if venv_python.exists():
                        return str(venv_python)
            except Exception:
                pass
        return None
@click.group(cls={class_name}, invoke_without_command=True)
@click.option('--version', '-v', is_flag=True, help='Mostra versão')
@click.pass_context
def cli(ctx, version):
    if version:
        click.echo(f"{{Fore.GREEN}}{project_name} v1.0{{Style.RESET_ALL}}")
        return
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())
def main():
    try:
        cli(obj={{}})
    except KeyboardInterrupt:
        click.echo(f"\\n{{Fore.YELLOW}}[!] Operação cancelada.{{Style.RESET_ALL}}")
        sys.exit(130)
    except Exception as e:
        click.echo(f"{{Fore.RED}}✘ Erro: {{e}}{{Style.RESET_ALL}}")
        sys.exit(1)
if __name__ == '__main__':
    main()
from setuptools import setup, find_packages
setup(
    name="{project_name}",
    version="1.0",
    packages=find_packages(),
    entry_points={{
        "console_scripts": [
            "{project_name} = {project_name}.__main__:main",
        ],
    }},
    install_requires=[
        "click>=8.1.0",
    ],
    python_requires=">=3.12",
)
Documento de embarque da forja C/C++ no Silo `{project_name}`, gerado por
`doxoade init --metalcraft`.
| Caminho | Papel |
| :--- | :--- |
| `metalcraft.toml` | Contrato da forja (compilador, flags, targets) |
| `src/native/main.c` | Entrypoint nativo de exemplo |
| `bin/` | Artefatos compilados (não versionar) |
| `.doxoade/metalcraft/` | Cache de builds + fontes instrumentados (Sotéria) |
```bash
doxoade metal setup-tools   
doxoade metal build         
doxoade metal run           
doxoade metal audit-bin     
```
Se o Silo embarcou `--lua`, funções C podem ser expostas via
`lua_sys/scripts/bridge.lua`. Contrato em `metalcraft.toml` → `[targets]`.
'''
def _forge_metalcraft(project_path: Path, project_name: str) -> list[str]:
    toml_path = project_path / 'metalcraft.toml'
    toml_path.write_text(_generate_metalcraft_toml(project_name), encoding='utf-8')
    main_c = project_path / 'src' / 'native' / 'main.c'
    main_c.parent.mkdir(parents=True, exist_ok=True)
    main_c.write_text(_generate_main_c(project_name), encoding='utf-8')
    docs_dir = project_path / "docs"
    docs_dir.mkdir(exist_ok=True)
    doc_path = docs_dir / "doxoade_metalcraft.md"
    doc_path.write_text(_generate_metalcraft_embark_doc(project_name), encoding="utf-8")
    click.echo(f"   {Fore.GREEN}✔{Style.RESET_ALL} metalcraft.toml, main.c e docs/doxoade_metalcraft.md forjados.")
    return [str(toml_path), str(main_c), str(doc_path)]
def _forge_architecture(project_path: Path, architecture: str) -> list[str]:
    from doxoade.commands.mk_systems.mk_engine import MkEngine
    engine = MkEngine(base_path=str(project_path))
    for path, kind in engine.parse_architecture_file(architecture):
        color = Fore.YELLOW if kind == 'Movido' else (Fore.BLUE if kind == 'Mantido' else Fore.GREEN)
        click.echo(f"   {color}[{kind.upper():<10}]{Style.RESET_ALL}: {path}")
    click.echo(f"   {Fore.GREEN}✔{Style.RESET_ALL} Topologia '{Path(architecture).name}' erguida.")
    return engine.affected_files
def _consecrate_git(project_path: Path, no_git: bool = False) -> list[str]:
    if no_git:
        return []
    try:
        subprocess.run(['git', 'init', '-b', 'main'], cwd=str(project_path), capture_output=True, check=True)
        marker = project_path / ".git" / "git-daemon-export-ok"
        marker.touch()
        click.echo(f"   {Fore.GREEN}✔{Style.RESET_ALL} Repositório Git inicializado com marcador LAN Git.")
        return [str(project_path / '.git')]
    except Exception:
        click.echo(f"   {Fore.YELLOW}⚠{Style.RESET_ALL} Git não encontrado ou falha ao inicializar.")
        return []
def _awaken_up(affected_files: list[str]) -> None:
    from doxoade.commands.mk_systems.mk_utils import open_in_notepadpp
    files_to_open = [f for f in affected_files if os.path.isfile(f)]
    if files_to_open:
        from doxoade.tools.editor_dispatch import EditorDispatcher
        ok, editor_name = EditorDispatcher.open_files(files_to_open)
        badge_color = Fore.GREEN if ok else Fore.YELLOW
        click.echo(f"\n{Fore.CYAN}--- [UP] Abrindo {len(files_to_open)} arquivo(s) via {badge_color}{editor_name}{Fore.CYAN} ---{Style.RESET_ALL}")
@click.command('init')
@click.argument('project_name', required=False)
@click.option('--remote', help="URL para publicação automática no GitHub.")
@click.option('--metalcraft', '-mc', is_flag=True, help="Embarca a Forja C (Metalcraft) no Silo.")
@click.option('--lua', '-lua', is_flag=True, help="Embarca runtime Lua (lua_sys/) com docs de embarque.")
@click.option('--macrothon', '-mt', is_flag=True, help="Prepara o Silo para orquestração Macrothon (Houses).")
@click.option('--house', '-h', is_flag=True, help="Transforma o Silo em uma House Macrothon.")
@click.option('--architecture', '-a', type=click.Path(exists=True), help="Blueprint de topologia.")
@click.option('--no-venv', '-nv', is_flag=True, help="Pula a criação do venv.")
@click.option('--no-git', is_flag=True, help="Pula git init.")
@click.option('--up', is_flag=True, help="Abre arquivos no Notepad++.")
@click.option('--desc', '-d', default=None, help="Descrição do projeto")
@click.option('--deps', default=None, help="Dependências extras (ex: 'rich,httpx'). Click é obrigatório.")
@click.option('--alias', '-al', multiple=True, help="Aliases para o comando CLI")
@click.option('--no-global', is_flag=True, help="Não instala o comando globalmente (apenas no venv).")
@click.option('--force', is_flag=True, help="Sobrescrever se existir.")
@click.option('--diff', 'dna_diff', is_flag=True, help="Compara o DNA injetado em utils/ com o Doxoade atual.")
@click.option('--update', 'dna_update', is_flag=True, help="Atualiza o DNA injetado em utils/ para o Doxoade atual.")
@click.option('--dry-run', 'force_dry_run', is_flag=True, hidden=True, help="Força dry-run.")
@click.option('--apply', 'apply_changes', is_flag=True, help="Aplica as mudanças (sai do modo Dry-Run).")
@click.option('--snippets/--no-snippets', 'show_snippets', default=True, help="Mostra trechos ORIGINAL/ALTERADO.")
@click.option('--setup', 'setup_flag', is_flag=True, help="Injeta o instalador soberano 'install_setup.py' no projeto atual.")
@click.option('--lan-git', '-lg', 'lan_git_flag', is_flag=True, help="Injeta o DNA LAN Git e install_setup.py V4 no Silo.")
@click.option('--commands', 'port_commands', is_flag=False, flag_value='all', default=None, help="Porta comandos Doxoade para o Silo.")
@click.option('--prefix', 'cmd_prefix', default=None, help="Prefixo para todos os comandos portados.")
@click.pass_context
def init(ctx, project_name, desc, deps, alias, remote, metalcraft, macrothon, house, 
         architecture, no_venv, no_git, no_global, force, up, dna_diff, dna_update,
         port_commands, show_snippets, apply_changes, force_dry_run, cmd_prefix,
         setup_flag, lan_git_flag, lua):
    if lan_git_flag and not project_name:
        target_root = Path.cwd().resolve()
        inject_lan_git_silo(target_root, apply_changes=apply_changes)
        return
    if metalcraft and not project_name:
        target_root = Path.cwd().resolve()
        _inject_metalcraft_existing(target_root, apply_changes=apply_changes)
        return
    if dna_diff or dna_update:
        target_root = Path(project_name).resolve() if project_name else Path.cwd().resolve()
        if dna_diff:
            _print_dna_diff(target_root)
        if dna_update:
            _update_dna(target_root, apply_changes, force=force, backup=True, snippets=show_snippets)
        return
    if port_commands is not None:
        target_root = Path(project_name).resolve() if project_name else Path.cwd().resolve()
        apply_now = apply_changes and not force_dry_run
        resolved = _resolve_command_spec(port_commands, prefix=cmd_prefix)
        _port_doxoade_commands(target_root, resolved, apply_changes=apply_now, show_snippets=show_snippets)
        return
    if setup_flag:
        inject_setup_existing(Path.cwd(), apply_changes=apply_changes)
        return
    if not project_name:
        project_name = click.prompt('Nome do novo projeto')
    _validate_project_name(project_name)
    project_path = _resolve_project_path(project_name)
    project_path.mkdir(parents=True, exist_ok=True)
    inject_setup_existing(project_path, apply_changes=True)
    if desc is None:
        desc = click.prompt(f"{Fore.CYAN}Descrição{Style.RESET_ALL}", default=f"Silo {project_name}")
    dependencies = ['click>=8.1.0']
    if deps:
        dependencies += [d.strip() for d in deps.split(',') if d.strip() and d.strip() != 'click']
    aliases = list(alias) if alias else []
    affected_files = []
    with ExecutionLogger('init', '.', ctx.params) as _:
        click.echo(f"{Fore.CYAN}{Style.BRIGHT}--- [NEXUS PROJECT GENESIS v3.0] ---{Style.RESET_ALL}")
        click.echo(f"[*] Forjando Silo: {Fore.YELLOW}{project_name}{Style.RESET_ALL}")
        package_dir = project_path / project_name
        affected_files += _forge_foundation(project_path, package_dir, metalcraft, macrothon, house)
        affected_files += _forge_python_package(package_dir, project_name, desc)
        pyproject_path = project_path / 'pyproject.toml'
        affected_files += _forge_contracts(project_path, project_name, desc, dependencies, aliases)
        setup_path = project_path / 'setup.py'
        setup_path.write_text(_generate_setup_py(project_name), encoding='utf-8')
        affected_files.append(str(setup_path))
        affected_files += _inject_dna(project_path, project_name)
        affected_files += _forge_docs(project_path, project_name, desc)
        if not no_venv:
            affected_files += _forge_venv(project_path, install_editable=True, install_global=not no_global)
            _forge_admin_venv(project_path, project_name)
        else:
            click.echo(f"[*] {Fore.DIM}Venv pulado (modo --no-venv).{Style.RESET_ALL}")
        if house or macrothon:
            affected_files += _forge_macrothon(project_path, pyproject_path, project_name)
        if metalcraft:
            affected_files += _forge_metalcraft(project_path, project_name)
        if lua:
            from doxoade.commands.lua_cmd.lua_commands import forge_lua_system
            affected_files += forge_lua_system(project_path, project_name)
        if architecture:
            affected_files += _forge_architecture(project_path, architecture)
        affected_files += _consecrate_git(project_path, no_git)
        if up:
            _awaken_up(affected_files)
        click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✅ Silo '{project_name}' forjado com sucesso!{Style.RESET_ALL}")
        click.echo(f"   🚀 Entre no Silo: {Fore.YELLOW}cd {project_name}{Style.RESET_ALL}")
        if lua:
            click.echo(f"   🐍 Runtime Lua: {Fore.YELLOW}python -m {project_name}.lua_sys.runner --install{Style.RESET_ALL}")
            click.echo(f"      Docs: {Fore.CYAN}docs/doxoade_lua.md{Style.RESET_ALL}")
        if metalcraft:
            click.echo(f"   ⚒️  Forja C:  {Fore.YELLOW}doxoade metal build{Style.RESET_ALL}")
            click.echo(f"      Docs: {Fore.CYAN}docs/doxoade_metalcraft.md{Style.RESET_ALL}")
````

### ⚡ [Anúbis] `doxoade/commands/intelligence_systems/blitz_updates.md`
- **Complexity:** 0 | **Status:** corrupt

````markdown
## 📌 Alinhamento Consolidado
### O que o `intelligence` **é** (papel canônico)
- **Relatório de sistema para LLMs.** Ele apresenta o Doxoade (e o projeto alvo) para um modelo de linguagem.
- **Análise técnica é secundária.** O valor está em: metadados, estrutura, glossário, visão geral, source quando pedido.
- **Heurística simples é aceitável.** O `god_assignment` é protocolo interno, não precisa ser "correto" semanticamente — precisa ser **consistente** e **explicado ao modelo**.
- **Não deve ignorar arquivos essenciais.** Binários (`.dll`, `.exe`) entram como metadados (existe/não existe, tamanho, hash). `.pyd`/`.so` são ignorados por ora. C/C++ fica como está (regex, sem AST). `tree-sitter` é futuro.
### O que **motivou** o aprimoramento (foco real)
1. **Explicar o Doxoade para o modelo.** O glossário de deuses existe, mas o modelo não sabe o que é o Doxoade, o ProDeNov, o Strap, o Typhon, o MPoT (defasado), o God protocol. Isso precisa ir no dossiê.
2. **Notificar funções sem `except` explicativo.** Detectar `try` sem `except` com mensagem útil, ou funções que fazem IO/parse sem tratamento. Isso é **débito técnico acionável** e pedagógico.
3. **Não ignorar arquivos essenciais.** Garantir que o pipeline não descarte arquivos que importam (build files, configs, etc.).
4. **Não ter dor de cabeça depois** quando for discutir o Tianzun (C++).
### O que **não** é escopo agora
- Parser C++ real / tree-sitter.
- Reuso de `check`/`security`/`deepcheck` (eles permanecem desacoplados).
- Grafo multi-linguagem.
- Paralelismo via multiprocessing — **mas** o Strap é a arquitetura canônica para streaming assíncrono, e o `intelligence` pode ser um **consumidor** dela no futuro. Por ora, sequencial e determinístico.
- Truncation verification mais robusta (a atual basta).
- Novos formatos de saída (XML é a escolha; markdown fica como possível futuro).
### MPoT
- **Defasado.** Não formalizar. O ProDeNov substitui.
- **Decisão:** manter o campo `mpot_violations` no XML por **compatibilidade** (não quebrar consumidores), mas **renomear semanticamente** no glossário para "débito legado (MPoT, substituído por ProDeNov)". Ou remover? — **pergunta abaixo**.
---
## ❓ Dúvidas remanescentes (curtas)
Antes de escrever o plano, preciso confirmar 4 pontos:
**D1. Remover ou manter `mpot_violations`?**
- (a) Manter o campo (compatibilidade), mas documentar no glossário como "legado MPoT".
- (b) Remover do XML.
- (c) Manter, mas **substituir a métrica** por uma aderente ao ProDeNov (ex: `prodenov_violations` contando: função >60 linhas, ausência de `except` explicativo, ausência de plano B em capítulo crítico).
**D2. "Função sem except explicativo" — qual o critério exato?**
Proponho 3 heurísticas combinadas (todas via AST, Python only por ora):
- **H1:** Função contém `try` cujo `except` tem corpo vazio, `pass`, ou só `raise` sem mensagem (`raise` nu, `raise e`, `raise Exception()`).
- **H2:** Função chama APIs de IO/parse reconhecidas (`open`, `json.load`, `ast.parse`, `subprocess.run`, `requests.*`, `os.*`, `sqlite3.*`) **fora** de qualquer `try`.
- **H3:** Função tem `except Exception` genérico **sem** `logger`/`print`/`raise` com contexto (ex: `except Exception: pass`).
Pergunta: **H1+H2+H3** é o critério? Ou só H1? Ou outro?
**D3. O glossário do Doxoade — o que incluir?**
Proponho uma seção `<doxoade_context>` no XML com:
- O que é o Doxoade (1 parágrafo).
- O que é o ProDeNov (1 parágrafo + link para o `.md`).
- Conceitos: Blitz, Strap, Typhon, God Protocol, Blacklist, DNA, Silo, Metalcraft, Vulcan.
- O que o `intelligence` **faz** e **não faz** (para o modelo não alucinar).
Pergunta: **isso é o suficiente?** Falta algum sistema que o modelo **precisa** saber para entender o dossiê?
**D4. "Não ignorar arquivos essenciais" — como garantir?**
Hoje o `intelligence` usa `get_ignore_spec` (respeita `.gitignore`, `intelligence.toml`, `pyproject.toml`). O risco é: um arquivo essencial (ex: `metalcraft.toml`, `Makefile`, `CMakeLists.txt`, `pyproject.toml`, `.env.example`) ser ignorado por regra genérica.
Proponho:
- **Whitelist de nomes essenciais** (nunca ignorar): `pyproject.toml`, `metalcraft.toml`, `intelligence.toml`, `Makefile`, `CMakeLists.txt`, `requirements*.txt`, `setup.py`, `Dockerfile`, `.env.example`, `README*`, `LICENSE*`, `*.dox`.
- **Auditoria de cobertura** já existe (`--analyze`), mas só reporta. Poderia **falhar** (exit≠0) se um arquivo essencial foi ignorado.
Pergunta: **whitelist fixa** é o caminho, ou você prefere que seja **configurável** em `intelligence.toml` (com um default sensato)?
---
## 🗺️ Plano de Aprimoramento (pré-aprovação, sujeito às respostas)
Seguindo ProDeNov (§1 planejamento, §2 placeholders, §5.6 roteiro):
### Capítulo 1 — Contexto Doxoade no XML (`<doxoade_context>`)
- **Objetivo:** o modelo entende o que é o Doxoade, o ProDeNov, o Strap, o God Protocol, e o papel do `intelligence`.
- **Arquivo:** `intelligence_utils.py` (nova função `get_doxoade_context()`), `intelligence.py` (`_save_llm_report` e `_save_qwen_report` incluem a seção).
- **Plano A:** seção fixa hardcoded (dict em `intelligence_utils.py`).
- **Plano B:** carregar de `doxoade/docs/Protocols/ProDeNov.md` (resumo + link) — se o arquivo existir no `CORE_ROOT`.
- **Validação:** XML gerado contém `<doxoade_context>` com ≥5 conceitos; modelo consegue responder "o que é o Strap?" lendo o dossiê.
### Capítulo 2 — Detecção de "except não explicativo" (Python)
- **Objetivo:** reportar funções com tratamento de exceção frágil (H1/H2/H3, conforme D2).
- **Arquivo:** `intelligence_utils.py` (`ChiefInsightVisitor` ganha `_analyze_except`), `intelligence_engine.py` (popula `data["error_handling_findings"]`), `intelligence.py` (serializa no XML).
- **Plano A:** AST-based (preciso, Python only).
- **Plano B:** regex fallback (se `ast.parse` falhar, não reporta — evita falso positivo).
- **Validação:** rodar no próprio Doxoade e no Tianzun; comparar contagem manual em 3 arquivos.
### Capítulo 3 — Garantia de cobertura (whitelist essencial)
- **Objetivo:** nenhum arquivo essencial é ignorado silenciosamente.
- **Arquivo:** `intelligence_utils.py` (`get_ignore_spec` ganha whitelist), `intelligence.py` (`_run_analyze_coverage` reporta "essenciais ignorados").
- **Plano A:** whitelist fixa + warn no `--analyze`.
- **Plano B:** whitelist configurável em `intelligence.toml` (`essential_files = [...]`).
- **Validação:** rodar `--analyze` no Tianzun; confirmar que `metalcraft.toml`, `pyproject.toml`, `requirements.txt` aparecem como "target" (não "ignored").
### Capítulo 4 — Correção do bug de CDATA
- **Objetivo:** corrigir `]]]]><![CDATA[></source_code>` → `]]></source_code>` (e o `safe_src.replace` correspondente).
- **Arquivo:** `intelligence.py` (`_save_llm_report`).
- **Plano A:** corrigir direto.
- **Plano B:** se houver motivo oculto (algum consumidor depende do formato atual), manter e documentar.
- **Validação:** `xmllint --noout` no XML gerado; parse com `xml.etree` sem erro.
### Capítulo 5 — `mpot_violations` (decisão D1)
- **Objetivo:** alinhar com ProDeNov.
- **Arquivo:** `intelligence.py` (serialização), `intelligence_utils.py` (glossário).
- **Plano A/B/C:** conforme D1.
---
## 📋 Alinhamento Consolidado (D1–D4)
| Item | Decisão |
|:---|:---|
| **D1** | Manter `mpot_violations` no XML (compatibilidade), mas **substituir a métrica** por `prodenov_violations` (opção **c**). O glossário documenta MPoT como "legado". |
| **D2** | Critério de "except não explicativo" = **H1** (função com `try` cujo `except` tem corpo vazio/`pass`/`raise` nu). H2 e H3 ficam para futuro. |
| **D3** | Sim, incluir `<doxoade_context>` com ProDeNov, Strap, Typhon, God Protocol, **Metalcraft** (relevante ao Tianzun), Vulcan, Silo, DNA. Fonte: `doxoade/docs/Protocols/ProDeNov.md` + `--help` do CLI. |
| **D4** | Whitelist fixa de arquivos essenciais (`pyproject.toml`, `metalcraft.toml`, `intelligence.toml`, `Makefile`, `CMakeLists.txt`, `requirements*.txt`, `setup.py`, `Dockerfile`, `.env.example`, `README*`, `LICENSE*`, `*.dox`). Configurável em `intelligence.toml` (opção `essential_files = [...]`). |
---
# 📜 BLITZPLAN — INTELIGÊNCIA v96 (Contexto Doxoade + Contratos)
**Documento:** `doxoade/docs/Blitzplans/blitzplan_intelligence_v96.md`  
**Protocolo:** ProDeNov v2.0 (§1.0–1.4, §2.1, §5.6)  
**Subsistemas:** Zeus (CLI) / Thoth (extração AST) / Atena (estratégia) / Hades (persistência de dossiê)  
**Foco:** Explicar o Doxoade ao LLM, notificar exceções frágeis (H1), garantir cobertura de arquivos essenciais.  
**Status:** Planejamento (nenhuma linha de código será escrita antes da aprovação).
---
## 1. Avaliação de Complexidade (ProDeNov §0)
* **0.0 Thirdparty:** Zero dependências novas. Tudo em stdlib (`ast`, `pathlib`, `json`, `tomllib`).
* **0.1 Devflow:** Baixo impacto. As mudanças são **aditivas** ao XML existente (novas tags), preservando compatibilidade com consumidores atuais.
* **0.2 Rabbit Hole:** Baixo. O parser Python já existe (`ast`); a extração de `--help` do CLI é via `subprocess` com timeout.
* **0.3 Sensibilidade:** Média. A geração de `<doxoade_context>` a partir do `--help` deve ser **cacheada** (o `--help` é estável, mas não deve rodar a cada arquivo).
* **0.4 Revisitar:** A estrutura `<doxoade_context>` deve ser extensível (novas chaves no TOML `doxoade_context`). A métrica `prodenov_violations` deve aceitar novos critérios no futuro (H2, H3) sem quebrar o schema.
* **0.5 Particularidade:** Nenhuma.
---
## 2. Matriz W5+2H (Diagnóstico)
| Eixo | Especificação |
|:---|:---|
| **O quê?** | Aprimorar o `intelligence` em 3 frentes: (1) `<doxoade_context>` no XML, (2) detecção H1 de `except` vazio (`prodenov_violations`), (3) whitelist de arquivos essenciais + auditoria em `--analyze`. |
| **Quem?** | Desenvolvedores e LLMs consumindo o dossiê. Zeus (CLI) orquestra, Thoth (AST) extrai, Atena (heurísticas) decide, Hades (XML) persiste. |
| **Onde?** | `doxoade/commands/intelligence_systems/intelligence.py` (CLI, XML), `intelligence_utils.py` (AST, glossário, whitelist), `intelligence_engine.py` (chamada), `intelligence.toml` (config). |
| **Quando?** | Em todo `doxoade intelligence .` e `doxoade intelligence --analyze`. |
| **Quanto?** | Impacto estimado: +5–10% no tempo de geração do XML (dado que o `<doxoade_context>` é gerado 1× e cacheado em memória). `--analyze` terá +3 verificações de cobertura. |
| **Por quê?** | O LLM não sabe o que é o Doxoade. O `except: pass` é um débito silencioso. Arquivos essenciais (ex.: `metalcraft.toml`) desaparecem do dossiê sem aviso. |
| **Origem** | Feedback do usuário após rodar `doxoade intelligence .` no projeto Tianzun e no Doxoade. |
| **Consequências** | Dossiê XML mais rico e autoexplicativo; XML ~5–15% maior; descoberta silenciosa de arquivos essenciais ignorados; melhor aderência ao ProDeNov. |
---
## 3. Planos de Contingência (ProDeNov §1.2.1)
### 🟢 Plano A (Principal — Aditivo + Cache + Config)
* `<doxoade_context>` montado a partir de um dict hardcoded (`get_doxoade_context()`) + override via `intelligence.toml` (seção `[doxoade_context]`).
* `prodenov_violations` = contagem H1 por arquivo, agregada no `<technical_debt>` (substituindo `mpot_violations`, mas mantendo `mpot_violations="0"` para compatibilidade).
* Whitelist de essenciais em `get_ignore_spec()` (nunca ignorados) + auditoria em `--analyze` (reporta "essenciais ignorados" e sai com código ≠ 0 se houver).
### 🟡 Plano B (Fallback — Config-Driven)
* Se `intelligence.toml` não existir ou estiver corrompido, o `<doxoade_context>` usa apenas o dict hardcoded.
* Se o `--help` do CLI falhar (timeout/erro), o `<doxoade_context>` omite a seção `<cli_commands>` e loga um `warning` no dossiê (sem quebrar a geração).
* Se a whitelist for removida do TOML, o default sensato (hardcoded) entra em vigor.
### 🔴 Plano C (Kill Switch)
* Variável de ambiente `DOXOADE_INTELLIGENCE_NO_CONTEXT=1` desativa a geração do `<doxoade_context>` (retorno ao comportamento v95.6).
* Variável `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` desativa a whitelist (retorno ao comportamento estrito do `.gitignore`).
---
## 4. Estrutura de Arquivos (ProDeNov §2.1 — limite 50KB)
Nenhum arquivo novo. Apenas 4 arquivos existentes serão tocados:
| Arquivo | Tamanho est. após | Limite |
|:---|:---:|:---:|
| `intelligence_utils.py` | ~42 KB | < 50 KB ✅ |
| `intelligence.py` | ~38 KB | < 50 KB ✅ |
| `intelligence_engine.py` | ~18 KB | < 50 KB ✅ |
| `intelligence.toml` | ~3 KB | < 50 KB ✅ |
---
# 📖 CAPÍTULOS (Tasklist + Checklist + DoD)
## CAPÍTULO 1 — `<doxoade_context>` no XML
**Objetivo:** Explicar ao LLM o que é o Doxoade, o ProDeNov, o Strap, o Typhon, o Metalcraft, o Vulcan, o God Protocol, o Silo/DNA. Incluir o `--help` do CLI como `<cli_commands>`.
**Arquivos:** `intelligence_utils.py` (nova função `get_doxoade_context()`, `get_cli_help()`), `intelligence.py` (`_save_llm_report` insere a seção), `intelligence.toml` (seção `[doxoade_context]` opcional).
**Plano A:** dict hardcoded + override TOML + `--help` via `subprocess` cacheado.
**Plano B:** se o TOML existir mas estiver corrompido → dict hardcoded + warning no XML.
**Checklist:**
- [ ] `get_doxoade_context()` retorna dict com `what_is_doxoade`, `prodenov`, `strap`, `typhon`, `metalcraft`, `vulcan`, `god_protocol`, `silo_dna`, `cli_commands`.
- [ ] `--help` do CLI é extraído 1× e cacheado em memória (via `functools.lru_cache`).
- [ ] `<doxoade_context>` é emitido **antes** de `<god_glossary>` no XML (após `<focus_applied>`).
- [ ] Override via `intelligence.toml` (`[doxoade_context]`) funciona.
- [ ] `DOXOADE_INTELLIGENCE_NO_CONTEXT=1` desativa a seção.
**DoD:**
- Rodar `doxoade intelligence . --ai-export` e inspecionar `chief_dossier_llm.xml`.
- Verificar que `<doxoade_context>` contém as 9 chaves e que `<cli_commands>` lista ≥ 50 comandos do `--help`.
- Rodar com `intelligence.toml` modificado e confirmar override.
- Rodar com env var e confirmar ausência da seção.
- LLM (teste manual): "O que é o Metalcraft?" → resposta baseada no XML.
---
## CAPÍTULO 2 — Detecção de `except` Vazio (H1) → `prodenov_violations`
**Objetivo:** Detectar funções Python que têm `try/except` com `except` vazio (`pass`), `raise` nu, ou `raise Exception()` sem contexto. Reportar como `prodenov_violations`.
**Arquivos:** `intelligence_utils.py` (`ChiefInsightVisitor._analyze_except`), `intelligence_engine.py` (popula `data["prodenov_violations"]`), `intelligence.py` (XML).
**Plano A:** AST-based (preciso). Só Python.
**Plano B:** se `ast.parse` falhar (truncamento), não reportar (sem falso positivo).
**Checklist:**
- [ ] `_analyze_except(node)` em `ChiefInsightVisitor` detecta 3 padrões:
  - `except:` com `pass` (qualquer tipo).
  - `except Exception:` com `pass`.
  - `except Exception as e:` com `raise` nu (`raise`, `raise e`, `raise Exception()`).
- [ ] Cada ocorrência vira `{"line": N, "func": "<nome>", "pattern": "empty_pass|bare_raise|generic_raise"}`.
- [ ] `data["prodenov_violations"] = len(occurrences)`.
- [ ] XML: `<technical_debt tags="0" mpot_violations="0" prodenov_violations="N" />`.
- [ ] Glossário atualizado: MPoT = "legado (substituído por ProDeNov)".
**DoD:**
- Criar arquivo de teste `tests/fixtures/except_vazio.py` com 5 funções (2 vazias, 1 `raise` nu, 1 `raise Exception()`, 1 OK).
- Rodar `doxoade intelligence . --ai-export` e verificar `prodenov_violations="3"` para esse arquivo.
- Rodar no código do Doxoade e comparar contagem manual (esperado: dezenas de ocorrências, todas legítimas).
- Rodar no Tianzun (C++) e confirmar `prodenov_violations="0"` (não se aplica).
---
## CAPÍTULO 3 — Whitelist de Arquivos Essenciais + Auditoria `--analyze`
**Objetivo:** Nunca ignorar arquivos essenciais. Auditar via `--analyze` e reportar "essenciais ignorados".
**Arquivos:** `intelligence_utils.py` (`get_ignore_spec` ganha whitelist), `intelligence.py` (`_run_analyze_coverage` reporta).
**Plano A:** whitelist fixa hardcoded + configurável via `intelligence.toml` (`essential_files = [...]`).
**Plano B:** se TOML corrompido, usa whitelist hardcoded.
**Whitelist default:**
```
pyproject.toml, metalcraft.toml, intelligence.toml, Makefile, CMakeLists.txt,
requirements*.txt, setup.py, Dockerfile, .env.example, README*, LICENSE*, *.dox
```
**Checklist:**
- [ ] `get_ignore_spec(root, extra_patterns, essential_files)` retorna PathSpec **e** whitelist.
- [ ] Nenhum arquivo da whitelist é descartado por `ignore_spec.match_file()`.
- [ ] `_run_analyze_coverage` reporta "essenciais ignorados" (se algum foi ignorado por regra do `.gitignore`, warn; se foi ignorado por regra do próprio `intelligence.toml`, warn explícito).
- [ ] `--analyze` sai com código 1 se houver essencial ignorado.
- [ ] `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` desativa a whitelist.
**DoD:**
- Rodar `doxoade intelligence . --analyze` no Tianzun e confirmar que `metalcraft.toml`, `pyproject.toml`, `requirements.txt` aparecem como "target" (não "ignored").
- Rodar no Doxoade e confirmar que `pyproject.toml`, `intelligence.toml`, `metalcraft.toml` não são ignorados.
- Adicionar `pyproject.toml` ao `intelligence.toml` (`ignore = ["pyproject.toml"]`) e confirmar que `--analyze` warn (essencial ignorado) e sai com código 1.
- Confirmar que `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` restaura comportamento antigo.
---
## CAPÍTULO 4 — Correção do Bug de CDATA
**Objetivo:** Corrigir `]]]]><![CDATA[></source_code>` → `]]></source_code>` (bug visível no dossiê do Tianzun).
**Arquivos:** `intelligence.py` (`_save_llm_report`).
**Plano A:** corrigir direto.
**Plano B:** se algum consumidor depender do formato atual, manter e documentar (a confirmar).
**Checklist:**
- [ ] `safe_src.replace(']]]]><![CDATA[>', ']]]]]]><![CDATA[><![CDATA[>')` removido (era o bug).
- [ ] `lines.append('      ]]]]><![CDATA[></source_code>')` corrigido para `lines.append(']]></source_code>')` (com os espaços corretos).
- [ ] `xmllint --noout chief_dossier_llm.xml` roda sem erro.
- [ ] `python -c "import xml.etree.ElementTree as ET; ET.parse('chief_dossier_llm.xml')"` roda sem erro.
**DoD:**
- Rodar `doxoade intelligence . --ai-export`.
- Verificar com `xmllint` ou `ET.parse`.
- Comparar tamanho do XML antes/depois (esperado: ligeiramente menor, pois o bug adicionava bytes extras).
---
## CAPÍTULO 5 — `mpot_violations` → `prodenov_violations` (D1)
**Objetivo:** Substituir a métrica legada MPoT pela métrica ProDeNov. Manter `mpot_violations="0"` por compatibilidade.
**Arquivos:** `intelligence.py` (serialização), `intelligence_utils.py` (glossário).
**Checklist:**
- [ ] `<technical_debt tags="N" mpot_violations="0" prodenov_violations="M" />` (M = H1 do Capítulo 2).
- [ ] Glossário: adicionar nota "MPoT = legado (substituído por ProDeNov; mantido por compatibilidade)".
- [ ] `get_god_glossary()` ganha entrada `"prodenov"` com a descrição.
**DoD:**
- Confirmar que consumidores antigos (que leem `mpot_violations`) continuam funcionando (valor 0).
- Confirmar que `prodenov_violations` reflete a contagem real H1.
---
## 5. Roteiro de Implementação (RIT — ProDeNov §5.6)
**Ordem sugerida (do menor risco ao maior):**
```
Cap 4 (CDATA)  →  Cap 5 (mpot → prodenov)  →  Cap 3 (whitelist)  →  Cap 2 (H1)  →  Cap 1 (context)
```
**Por quê?**
- **Cap 4** é correção de bug isolada (5 min, baixo risco).
- **Cap 5** é mecânico (renomeação + glossário).
- **Cap 3** (whitelist) é independente e testável via `--analyze`.
- **Cap 2** (H1) depende de `ast` e alimenta o Cap 5.
- **Cap 1** (contexto) é o mais extenso (dict + TOML + CLI + cache) e beneficia-se dos outros prontos.
**Loop por capítulo (ProDeNov §5.6.2):**
1. Discussão (o que será feito, plano A/B).
2. Implementação (código + testes manuais).
3. Teste (rodar no Doxoade + Tianzun + fixtures).
4. Discussão/revisão (diff, regressões, manutenibilidade).
**Após Cap 1:** rodar `doxoade regret` (se existir) e `doxoade check .` no Doxoade para garantir que nada regrediu.
---
## 6. Checklist Final de Homologação (ProDeNov §5.6.4)
- [ ] `doxoade intelligence .` no **Doxoade** gera XML válido (xmllint) com `<doxoade_context>`, `prodenov_violations`, whitelist aplicada, CDATA correto.
- [ ] `doxoade intelligence .` no **Tianzun** gera XML válido com `<doxoade_context>` (incluindo Metalcraft) e `prodenov_violations="0"` (C++).
- [ ] `doxoade intelligence . --analyze` no **Tianzun** reporta que `metalcraft.toml`, `pyproject.toml`, `requirements.txt` são targets.
- [ ] `doxoade intelligence . --analyze` no **Doxoade** confirma que `pyproject.toml`, `intelligence.toml`, `metalcraft.toml` não são ignorados.
- [ ] `DOXOADE_INTELLIGENCE_NO_CONTEXT=1` restaura comportamento v95.6.
- [ ] `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` restaura comportamento estrito.
- [ ] `doxoade check .` no Doxoade sem novas regressões.
- [ ] Diff revisado (ProDeNov §5.5).
---
````

### ⚡ [Zeus] `doxoade/commands/janus_cmd/metalcraft.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** metal_group, metal_build, metal_run, metal_init, metal_embedded, metal_audit_bin, metal_setup_tools

```python
import click
import os
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.commands.git_systems.git_workflow import release
@click.group('metal') 
def metal_group():
    pass
@metal_group.command('build')
@click.option('--target', '-t', help="Foca a forja em um alvo específico do metalcraft.toml.") 
@click.option('--release', is_flag=True, help="Build de alta performance.")
@click.option('--soteria/--no-soteria', default=True, help="Ativa/Desativa o escudo de resgate.")
@click.option('--force', '-f', is_flag=True, help="Força a re-compilação.")
@click.pass_context
def metal_build(ctx, target, release, soteria, force): 
    success = False
    with ExecutionLogger('metal_build', os.getcwd(), ctx.params) as logger:
        from doxoade.tools.metalcraft.metal_engine import NexusMetalEngine
        engine = NexusMetalEngine(os.getcwd())
        success = engine.build(target=target, release=release, use_soteria=soteria, force=force)
        if success:
            click.secho("\n✔ Fundição concluída com sucesso!", fg="green", bold=True)
        else:
            click.secho("\n✘ Falha na fundição.", fg="red", bold=True)
            ctx.exit(1)
    return success
@metal_group.command('run', context_settings=dict(ignore_unknown_options=True))
@click.argument('target', required=False)
@click.argument('args', nargs=-1, type=click.UNPROCESSED)
@click.pass_context
def metal_run(ctx, target, args):
    build_ok = ctx.invoke(metal_build, target=target)
    if build_ok:
        from doxoade.tools.metalcraft.metal_engine import NexusMetalEngine
        engine = NexusMetalEngine(os.getcwd())
        engine.run_binary(target_name=target, extra_args=list(args))
    else:
        click.secho("\n[!] Execução cancelada: O build falhou.", fg="yellow")
@metal_group.command('init')
@click.argument('name', required=False)
def metal_init(name):
    project_name = name or os.path.basename(os.getcwd())
    click.echo(f"⚒️  Iniciando Projeto Metalcraft: {project_name}")
    dirs = ['src', 'include', 'bin', 'lib', '.doxoade/metalcraft/obj']
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    toml_content = f"""
[project]
name = "{project_name}"
version = "1.0.0"
type = "executable"
[compiler]
engine = "gcc"
std = "c11"
opt = "O2"
shield = true         
incremental = true    
[paths]
sources = ["src/*.c"]
headers = ["include/"]
output  = "bin/"
// Macros Sotéria (O Scribe cuidará disso no build)
int main(int argc, char** argv) {
    printf("Olá, Nexus! Sistema operacional e protegido.\\n");
    return 0;
}
"""
    with open("src/main.c", "w") as f: f.write(main_c)
    click.secho("✅ Fundição pronta! Tente: doxoade metal build", fg="green")
    click.secho("✅ Estrutura de metalurgia pronta.", fg="green")
@metal_group.command('embedded')
@click.argument('target_path', type=click.Path(exists=True, file_okay=False))
@click.option('--soteria/--no-soteria', default=True, help="Embarca o escudo nativo.")
def metal_embedded(target_path, soteria):
    from doxoade.tools.metalcraft.metal_engine import NexusMetalEngine
    engine = NexusMetalEngine(target_path) 
    click.echo(f"{Fore.CYAN}{Style.BRIGHT}🚢 [EMBARQUE] Iniciando transplante...{Style.RESET_ALL}")
    if engine.deploy_embedded(target_path, use_soteria=soteria):
        click.echo(f"\n   {Fore.GREEN}✔ DNA Nexus embarcado em: {target_path}{Style.RESET_ALL}")
    else:
        click.echo(f"\n   {Fore.RED}❌ Falha no transplante logístico.{Style.RESET_ALL}")
@metal_group.command('audit-bin')
@click.argument('target_exe', required=False)
def metal_audit_bin(target_exe):
    import shutil
    import subprocess
    exe_name = target_exe or "gordian_test.exe"
    candidates = [
        os.path.join("bin", exe_name),
        os.path.join(".doxoade", "metalcraft", "bin", exe_name)
    ]
    exe_path = next((c for c in candidates if os.path.exists(c)), None)
    if not exe_path:
        click.secho(f"   [!] Erro: Binário '{exe_name}' não localizado.", fg="red")
        return
    click.echo(f"{Fore.CYAN}🔬 [NECROPSIA] Analisando DNA de: {exe_name}{Style.RESET_ALL}")
    nm = shutil.which("nm") or shutil.which("nm.exe")
    if not nm:
        click.secho("   [!] Erro: nm.exe não encontrado no PATH.", fg="red")
        return
    try:
        res = subprocess.run([nm, exe_path], capture_output=True, text=True)
        symbols = res.stdout
        dna = {
            "CORE": "soteria_init", 
            "VACCINE": "soteria_mark_var", 
            "ASM_ENGINE": "soteria_dump_hardware_state"
        }
        for label, sym in dna.items():
            status = f"{Fore.GREEN}✅" if sym in symbols else f"{Fore.RED}❌"
            click.echo(f"   • {label:<12}: {status} {sym}{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"   [!] Falha na necropsia: {e}")
@metal_group.command('setup-tools')
@click.pass_context
def metal_setup_tools(ctx):
    from doxoade.tools.janus_systems import Janus
    click.echo(f"{Fore.CYAN}⚒️  Doxoade Metalcraft: Verificando Toolchain C/C++...{Style.RESET_ALL}")
    info = Janus.get_info()
    if info:
        click.secho(f"\n✅ Compilador pronto e ativo: {info.compiler_path} ({info.version})", fg="green", bold=True)
        if not click.confirm(f"   {Fore.YELLOW}Compilador já detectado. Deseja re-escanear?{Style.RESET_ALL}"):
            return
        Janus.get_info(force_scan=True)
        click.secho("✔ Varredura concluída.", fg="green")
        return
    from doxoade.tools.metalcraft.provisioner import download_w64devkit
    from pathlib import Path
    core_root = Path(__file__).resolve().parents[2]
    target_dir = core_root / "thirdparty" / "w64devkit"
    target_dir.mkdir(parents=True, exist_ok=True)
    if download_w64devkit(target_dir):
        Janus.get_info(force_scan=True)
        click.secho("\n✅ Toolchain provisionado com sucesso via Janus!", fg="green", bold=True)
    else:
        click.secho("\n❌ Erro ao configurar ambiente.", fg="red", bold=True)
```

### ⚡ [Zeus] `doxoade/commands/lua_cmd/lua_commands.py`
- **Complexity:** 34 | **Status:** stable
- **Functions:** _generate_lua_sys_toml, _generate_lua_init, _generate_lua_main, _generate_lua_runner, _generate_lua_gitignore, _generate_lua_sys_readme, forge_lua_system, _generate_lua_embark_doc, lua_group, cmd_install, cmd_uninstall, cmd_doctor, cmd_run, cmd_sys_init, cmd_check
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import subprocess
from pathlib import Path
from typing import List, Optional
import click
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.lua_systems.lua_installer import LuaInstaller
from doxoade.tools.lua_systems.lua_manager import LuaRuntimeManager
def _generate_lua_sys_toml(project_name: str) -> str:
    return f'''
[silo]
name = "{project_name}"
runtime_version = "5.4.8"
auto_install = true          
sandbox = true               
[paths]
scripts_dir = "scripts"
cache_dir   = ".cache"
logs_dir    = "logs"
[scripts]
entrypoint = "scripts/main.lua"
bootstrap  = "scripts/init.lua"
[runtime]
strict_globals = true        
enable_jit     = false       
-- lua_sys/scripts/init.lua
-- Bootstrap do runtime Lua do Silo {project_name}.
-- Carregado ANTES de qualquer script de usuário (se o runner achar este arquivo).
--
-- Regras:
--   • Apenas declare globais com _G.__explicit = true (ver lua_sys.toml strict_globals)
--   • Use silo_log() para log padronizado
--   • Não toque em io/os diretamente em sandbox=true
SILO_NAME = "{project_name}"
SILO_ROOT = os.getenv("DOXOADE_SILO_ROOT") or "."
-- Utilitário de log padronizado (vai para stderr)
function silo_log(msg)
    io.stderr:write(string.format("[{project_name}:lua] %s\\n", tostring(msg)))
end
-- Polyfill mínimo de utilidades comuns
function silo_join_path(...)
    local parts = {{...}}
    return table.concat(parts, package.config:sub(1, 1))
end
-- lua_sys/scripts/main.lua
-- Script principal do runtime Lua embarcado no Silo {project_name}.
--
-- Executar com:
--   python -m {project_name}.lua_sys.runner scripts/main.lua
--   OU
--   doxoade lua run scripts/main.lua
--
-- Este arquivo é um exemplo funcional. Substitua pelo seu entrypoint real.
local function greet(name)
    return string.format(
        "Olá, %s! Lua %s rodando no Silo {project_name}.",
        name, _VERSION
    )
end
print(greet("mundo"))
return {{ status = "ok", silo = "{project_name}" }}
import os
import sys
import shutil
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"
CACHE = ROOT / ".cache"
CACHE.mkdir(parents=True, exist_ok=True)
def _ensure_runtime() -> Path:
    try:
        from doxoade.tools.lua_systems.lua_manager import LuaRuntimeManager
        runtime = LuaRuntimeManager.find_lua_runtime()
        if runtime:
            return Path(runtime[0])
    except Exception:
        pass
    try:
        from doxoade.tools.lua_systems.lua_installer import LuaInstaller
        exe = LuaInstaller.install_lua("5.4.8")
        if exe:
            return Path(exe)
    except Exception:
        pass
    for name in ("lua54", "lua5.4", "lua"):
        p = shutil.which(name)
        if p:
            return Path(p)
    raise RuntimeError(
        "Runtime Lua não disponível.\\n"
        "  • Se você tem o Doxoade: doxoade lua install\\n"
        "  • Se não tem: instale Lua 5.4.8 manualmente e re-execute."
    )
def _run_health() -> int:
    try:
        exe = _ensure_runtime()
        r = subprocess.run([str(exe), "-v"], capture_output=True, text=True, timeout=5)
        banner = (r.stdout or r.stderr).strip()
        print(f"✔ Runtime Lua OK: {{exe}}")
        print(f"  {{banner}}")
        return 0
    except Exception as e:
        print(f"✘ Runtime quebrado: {{e}}")
        return 1
def _run_install() -> int:
    try:
        exe = _ensure_runtime()
        print(f"✔ Runtime Lua instalado: {{exe}}")
        return 0
    except Exception as e:
        print(f"✘ Falha na instalação: {{e}}")
        return 1
def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if args[0] == "--health":
        return _run_health()
    if args[0] == "--install":
        return _run_install()
    script = Path(args[0])
    if not script.is_absolute():
        script = SCRIPTS / script
    if not script.exists():
        print(f"✘ Script não encontrado: {{script}}")
        return 1
    exe = _ensure_runtime()
    init_lua = SCRIPTS / "init.lua"
    if init_lua.exists():
        bootstrap = f'dofile([[{{init_lua.as_posix()}}]])'
        cmd = [str(exe), "-e", bootstrap, str(script)] + args[1:]
    else:
        cmd = [str(exe), str(script)] + args[1:]
    return subprocess.run(cmd).returncode
if __name__ == "__main__":
    sys.exit(main())
Este diretório contém o runtime Lua soberano do seu Silo, forjado por
`doxoade init --lua` ou `doxoade lua sys-init`.
📖 **Documentação de embarque completa:** [`docs/doxoade_lua.md`](../docs/doxoade_lua.md)
```
lua_sys/
├── README.md              ← este arquivo (resumo)
├── lua_sys.toml           ← contrato de configuração do runtime
├── runner.py              ← orquestrador Python (invoca o binário Lua)
├── scripts/
│   ├── init.lua           ← bootstrap carregado antes de qualquer script
│   └── main.lua           ← ponto de entrada padrão
├── .cache/                ← runtime Lua baixado (não versionar)
├── logs/                  ← logs de execução
└── .gitignore             ← ignora cache/binários locais
```
```bash
python -m {project_name}.lua_sys.runner --install
python -m {project_name}.lua_sys.runner --health
python -m {project_name}.lua_sys.runner scripts/main.lua
```
Ou via Doxoade (se instalado):
```bash
doxoade lua run scripts/main.lua
doxoade lua doctor
```
- **Sandbox:** scripts rodam sem acesso a `io.open` fora de `scripts_dir`/`logs_dir`.
- **Strict Globals:** variáveis não declaradas como `local` disparam erro.
- **Runtime versionado:** binário Lua fica em `.cache/` e **não é versionado no Git**.
Se o Silo também embarcou `--metalcraft`, o Lua pode chamar funções C
exportadas via `lua_sys/scripts/bridge.lua` (forjado sob demanda).
Contrato em `metalcraft.toml` → seção `[targets]`.
Documento de embarque do runtime Lua no Silo `{project_name}`, gerado por
`doxoade init --lua` (ou `doxoade lua sys-init`).
---
| Caminho | Papel |
| :--- | :--- |
| `lua_sys/runner.py` | Orquestrador Python (resolve runtime + executa script) |
| `lua_sys/scripts/init.lua` | Bootstrap carregado antes de qualquer script |
| `lua_sys/scripts/main.lua` | Entrypoint de exemplo (substitua pelo real) |
| `lua_sys/lua_sys.toml` | Contrato de configuração (versão, sandbox, strict_globals) |
| `lua_sys/.cache/` | Runtime Lua baixado (não versionado) |
| `lua_sys/logs/` | Logs de execução |
| `docs/doxoade_lua.md` | Este documento |
---
O `runner.py` resolve o binário Lua em 3 camadas:
1. **Plano A** — `LuaRuntimeManager` do Doxoade core (se `doxoade` está no
   `PYTHONPATH` do ambiente).
2. **Plano B** — `LuaInstaller.install_lua("5.4.8")` (baixa sob demanda;
   requer rede apenas na 1ª execução).
3. **Plano C** — `shutil.which("lua54"/"lua5.4"/"lua")` do sistema.
Se nenhuma funcionar, o runner aborta com instrução de instalação.
---
```bash
python -m {project_name}.lua_sys.runner --install
python -m {project_name}.lua_sys.runner scripts/main.lua arg1 arg2
```
```bash
doxoade lua install
doxoade lua doctor
doxoade lua run scripts/main.lua
doxoade lua check scripts/main.lua --apply
```
```bash
python -m {project_name} lua run scripts/main.lua
```
---
- **Sandbox (`sandbox = true`):** bloqueia `io.open` fora de `scripts_dir`/`logs_dir`.
- **Strict Globals (`strict_globals = true`):** variáveis globais sem `local`
  disparam erro em tempo de compilação.
- **Runtime versionado:** o binário fica em `.cache/` e **não é versionado**.
- **--dry-run por padrão:** `doxoade lua sys-init` e `doxoade lua check` são
  dry-run por default (ProDeNov §5.3); use `--apply` para efetivar.
---
Se o Silo embarcou `--metalcraft`, você pode expor funções C ao Lua:
```lua
-- lua_sys/scripts/bridge.lua
local ffi = require("ffi")  -- requer LuaJIT; em Lua 5.4 use ctypes via runner
```
Em Lua 5.4 puro, a ponte é feita via `runner.py` (Python faz `ctypes.CDLL`
e expõe os símbolos ao ambiente Lua via `subprocess`). Contrato em
`metalcraft.toml` → seção `[targets]`.
---
- [Lua 5.4 Manual](https://www.lua.org/manual/5.4/)
- [ProDeNov](../docs/Protocols/ProDeNov.md) — protocolo de desenvolvimento
- [Doxoade Lite XL Systems](../../doxoade/commands/lite_xl_systems/) — referência de runtime
'''
@click.group("lua", help="🐍 Runtime Lua embarcado (install, run, doctor, sys-init, check).")
def lua_group():
    pass
@lua_group.command("install", help="Instala o runtime Lua (5.4.8 por padrão).")
@click.option("--version", "-v", default="5.4.8", show_default=True,
              help="Versão do Lua a instalar.")
@click.option("--force", "-f", is_flag=True,
              help="Força reinstalação mesmo se já existir.")
def cmd_install(version: str, force: bool):
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🐍 LUA INSTALL — v{version}{Style.RESET_ALL}\n")
    exe_path = LuaInstaller.install_lua(version, force=force)
    if exe_path:
        click.echo(f"  {Fore.GREEN}✔ Runtime instalado:{Style.RESET_ALL} {exe_path}")
        try:
            v_out = subprocess.run([str(exe_path), "-v"], capture_output=True, text=True, timeout=5)
            banner = (v_out.stdout or v_out.stderr).strip()
            if banner:
                click.echo(f"  {Fore.LIGHTBLACK_EX}{banner}{Style.RESET_ALL}")
        except Exception:
            pass
        click.echo()
    else:
        click.echo(f"  {Fore.RED}✖ Falha na instalação.{Style.RESET_ALL}")
        sys.exit(1)
@lua_group.command("uninstall", help="Remove o runtime Lua gerenciado.")
def cmd_uninstall():
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🐍 LUA UNINSTALL{Style.RESET_ALL}\n")
    ok = LuaInstaller.uninstall_lua()
    if ok:
        click.echo(f"  {Fore.GREEN}✔ Runtime removido.{Style.RESET_ALL}\n")
    else:
        click.echo(f"  {Fore.YELLOW}⚠ Nenhuma instalação gerenciada encontrada.{Style.RESET_ALL}\n")
@lua_group.command("doctor", help="Diagnóstico do runtime Lua (versão, path, sandbox).")
def cmd_doctor():
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🩺 LUA DOCTOR — Diagnóstico do Runtime{Style.RESET_ALL}\n")
    runtime = LuaRuntimeManager.find_lua_runtime()
    if runtime:
        exe_path, version = runtime
        click.echo(f"  {Fore.GREEN}✔ Runtime ativo:{Style.RESET_ALL}")
        click.echo(f"    Versão : {version}")
        click.echo(f"    Caminho: {exe_path}")
    else:
        click.echo(f"  {Fore.YELLOW}⚠ Nenhum runtime ativo encontrado.{Style.RESET_ALL}")
        click.echo(f"  {Fore.WHITE}Execute: doxoade lua install{Style.RESET_ALL}")
    installed = LuaRuntimeManager.list_installed_versions()
    if installed:
        click.echo(f"\n  {Fore.CYAN}Versões gerenciadas:{Style.RESET_ALL}")
        for exe_path, version in installed:
            click.echo(f"    • {version} → {exe_path}")
    lua_sys = Path.cwd() / "lua_sys"
    if lua_sys.exists():
        click.echo(f"\n  {Fore.CYAN}lua_sys/ local detectado:{Style.RESET_ALL} {lua_sys}")
        for expected in ("runner.py", "lua_sys.toml", "scripts/main.lua", "scripts/init.lua"):
            fp = lua_sys / expected
            icon = f"{Fore.GREEN}✔{Style.RESET_ALL}" if fp.exists() else f"{Fore.RED}✖{Style.RESET_ALL}"
            click.echo(f"    {icon} {expected}")
    else:
        click.echo(f"\n  {Fore.LIGHTBLACK_EX}Nenhum lua_sys/ no cwd (não é um silo com --lua).{Style.RESET_ALL}")
    click.echo()
@lua_group.command("run", help="Executa um script Lua via lua_sys/runner.py (ou direto).")
@click.argument("script", type=click.Path(exists=True))
@click.argument("args", nargs=-1, type=click.UNPROCESSED)
def cmd_run(script: str, args: tuple):
    script_path = Path(script).resolve()
    if not script_path.exists():
       click.echo(f"{Fore.RED}✖ Script não encontrado: {script_path}{Style.RESET_ALL}")
       if not (Path.cwd() / "lua_sys").exists():
          click.echo(f"  {Fore.YELLOW}💡 Você está em {Path.cwd()}{Style.RESET_ALL}")
          click.echo(f"  {Fore.YELLOW}   Nenhum lua_sys/ aqui. Rode 'doxoade lua sys-init --apply' primeiro.{Style.RESET_ALL}")
       sys.exit(1)
    runner = Path.cwd() / "lua_sys" / "runner.py"
    if runner.exists():
        project_name = Path.cwd().name
        pkg = None
        for candidate in Path.cwd().iterdir():
            if candidate.is_dir() and (candidate / "__init__.py").exists():
                pkg = candidate.name
                break
        if pkg:
            module = f"{pkg}.lua_sys.runner"
            click.echo(f"  {Fore.CYAN}→ runner embarcado:{Style.RESET_ALL} {module}")
            cmd = [sys.executable, "-m", module, str(script_path)] + list(args)
        else:
            click.echo(f"  {Fore.CYAN}→ runner embarcado:{Style.RESET_ALL} {runner}")
            cmd = [sys.executable, str(runner), str(script_path)] + list(args)
        returncode = subprocess.run(cmd).returncode
        sys.exit(returncode)
    runtime = LuaRuntimeManager.find_lua_runtime()
    if not runtime:
        click.echo(f"{Fore.RED}✖ Runtime Lua não encontrado.{Style.RESET_ALL}")
        click.echo(f"  {Fore.WHITE}Execute 'doxoade lua install' ou crie um lua_sys/ com 'doxoade lua sys-init'.{Style.RESET_ALL}")
        sys.exit(1)
    exe_path, version = runtime
    click.echo(f"  {Fore.CYAN}→ runtime direto:{Style.RESET_ALL} {exe_path} ({version})")
    cmd = [str(exe_path), str(script_path)] + list(args)
    returncode = subprocess.run(cmd).returncode
    sys.exit(returncode)
@lua_group.command("sys-init", help="Forja o subsistema lua_sys/ no projeto atual.")
@click.option("--force", "-f", is_flag=True,
              help="Sobrescreve arquivos de usuário (runner.py, main.lua, init.lua).")
@click.option("--apply", "-a", is_flag=True,
              help="Aplica as mudanças (sai do dry-run). ProDeNov §5.3.")
def cmd_sys_init(force: bool, apply: bool):
    project_path = Path.cwd().resolve()
    project_name = project_path.name
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🐍 LUA SYS-INIT — {project_name}{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Alvo:{Style.RESET_ALL} {project_path}\n")
    if not apply:
        click.echo(f"  {Fore.YELLOW}🔍 DRY-RUN (nenhuma alteração gravada){Style.RESET_ALL}")
        click.echo(f"  {Fore.WHITE}Arquivos que serão forjados:{Style.RESET_ALL}")
        fixed = [
            "lua_sys/lua_sys.toml", "lua_sys/README.md", "lua_sys/.gitignore",
            "lua_sys/runner.py", "lua_sys/scripts/init.lua",
            "lua_sys/scripts/main.lua", "docs/doxoade_lua.md",
        ]
        for rel in fixed:
            fp = project_path / rel
            status = f"{Fore.LIGHTBLACK_EX}(existe){Style.RESET_ALL}" if fp.exists() else f"{Fore.GREEN}(novo){Style.RESET_ALL}"
            click.echo(f"    • {rel} {status}")
        pyproject = project_path / "pyproject.toml"
        if pyproject.exists():
            content = pyproject.read_text(encoding="utf-8")
            if "[tool.doxoade.lua]" in content:
                click.echo(f"    • pyproject.toml {Fore.LIGHTBLACK_EX}(seção [tool.doxoade.lua] já presente — não altera){Style.RESET_ALL}")
            else:
                click.echo(f"    • pyproject.toml {Fore.GREEN}(anexa [tool.doxoade.lua]){Style.RESET_ALL}")
        else:
            click.echo(f"    • pyproject.toml {Fore.LIGHTBLACK_EX}(ausente — não cria){Style.RESET_ALL}")
        click.echo(f"\n  {Fore.YELLOW}💡 Use --apply para efetivar.{Style.RESET_ALL}\n")
        return
    if force:
        runner = project_path / "lua_sys" / "runner.py"
        main_lua = project_path / "lua_sys" / "scripts" / "main.lua"
        init_lua = project_path / "lua_sys" / "scripts" / "init.lua"
        for fp in (runner, main_lua, init_lua):
            if fp.exists():
                fp.unlink()
    affected = forge_lua_system(project_path, project_name)
    click.echo(f"\n  {Fore.GREEN}✔ {len(affected)} arquivo(s) forjado(s).{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Próximo passo:{Style.RESET_ALL} doxoade lua run lua_sys/scripts/main.lua\n")
@lua_group.command("check", help="Compila-check de .lua (dry-run; --apply grava correções).")
@click.argument("path", type=click.Path(exists=True))
@click.option("--apply", "-a", is_flag=True,
              help="Grava as correções automáticas (senão é apenas relatório).")
def cmd_check(path: str, apply: bool):
    target = Path(path).resolve()
    if target.is_dir():
        targets = sorted(target.rglob("*.lua"))
    else:
        targets = [target]
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🔍 LUA CHECK — {len(targets)} arquivo(s){Style.RESET_ALL}\n")
    runtime = LuaRuntimeManager.find_lua_runtime()
    if not runtime:
        click.echo(f"  {Fore.RED}✖ Runtime Lua não disponível. Execute 'doxoade lua install'.{Style.RESET_ALL}\n")
        sys.exit(1)
    total_ok = 0
    total_fail = 0
    for f in targets:
        err = LuaRuntimeManager.compile_check(f)
        if err is None:
            click.echo(f"  {Fore.GREEN}[PASS]{Style.RESET_ALL} {f}")
            total_ok += 1
        else:
            click.echo(f"  {Fore.RED}[FAIL]{Style.RESET_ALL} {f}")
            click.echo(f"      {Fore.YELLOW}{err}{Style.RESET_ALL}")
            total_fail += 1
    click.echo(f"\n  {Fore.GREEN}✔ {total_ok} PASS{Style.RESET_ALL} | {Fore.RED}✖ {total_fail} FAIL{Style.RESET_ALL}")
    if apply and total_fail:
        click.echo(f"  {Fore.YELLOW}⚠ --apply aceito, mas auto-correção real está delegada ao lite-xl check-templates.{Style.RESET_ALL}")
    click.echo()
    if total_fail:
        sys.exit(1)
````

### ⚡ [Zeus] `doxoade/commands/macrothon_systems/macrothon_builder.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** macrothon_group, macrothon_build, _generate_pyproject_toml, _generate_blueprint, macrothon_run, macrothon_list, run_sync_logic, macrothon_sync, macrothon_harvest, macrothon_sync, __init__, setup_environment, _generate_metal_toml, _generate_empty_template

```python
# -*- coding: utf-8 -*-
import os
import click
from pathlib import Path
from datetime import datetime
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from .uroboros_engine import UroborosEngine
from doxoade.commands.git_systems.git_workflow import sync
class MacrothonHouseEngine:
    def __init__(self, name):
        self.raw_name = name.replace("_house", "")
        self.house_name = f"{self.raw_name}_house"
        self.base_path = Path(os.getcwd()) / self.house_name
    def setup_environment(self):
        click.secho(f"[*] Construindo House Industrial: {Fore.CYAN}{self.house_name}{Style.RESET_ALL}...", fg="cyan")
        for folder in ["bricks", "data", "logs", "output"]:
            (self.base_path / folder).mkdir(parents=True, exist_ok=True)
        blueprint_name = f"{self.raw_name}.macrothon"
        blueprint_content = self._generate_empty_template(blueprint_name)
        (self.base_path / blueprint_name).write_text(blueprint_content, encoding='utf-8')
        self._generate_metal_toml()
        click.secho(f"\n✅ House '{self.house_name}' pronta!", fg="green", bold=True)
        click.echo(f"   🏠 Arquitetura: {blueprint_name}")
        click.echo(f"   ⚒️  Metalurgia : {self.raw_name}_metalcraft.toml")
    def _generate_metal_toml(house_name: str) -> str:
        return f"""
[project]
name = "{house_name}"
version = "1.0.0"
type = "shared_lib"
[compiler]
engine = "gcc"
std = "c11"
opt = "O3"
shield = true
incremental = true
[paths]
sources = ["src/native/*.c"]
headers = ["src/native/include/"]
output  = "bin/"
IMPORT {{
    from doxoade.tools.doxcolors import Fore
}}
TREE {{
    data/
    bricks/
}}
print(Fore.CYAN + ">>> Maquinário {self.raw_name} iniciado.")
[tool.doxoade.macrothon]
is_house = true
house_name = "{house_name}"
auto_sync = true
requires = [] 
[project]
name = "{project_name}"
version = "0.1.0"
description = "Silo Soberano forjado pelo Doxoade."
requires-python = ">=3.10"
dependencies = [
    "click",
    "libzim>=3.9.0",
    "zstandard",
]
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"
[tool.setuptools.packages.find]
where = ["."]
include = ["src*", "utils*"]
[tool.doxoade]
ignore = ["venv/", ".git/", "__pycache__/", ".doxoade/", "build/", "dist/"]
source_dir = "."
IMPORT {{
    from utils.doxcolors import Fore, Style
}}
TREE {{
    data/
    docs/
    src/
    tests/
}}
print(Fore.CYAN + f">>> Maquinário {house_name} iniciado." + Style.RESET_ALL)
"""
@macrothon_group.command('run')
@click.argument('house_name')
def macrothon_run(house_name):
    from .macrothon_executor import MacrothonRuntime
    target_path = Path(os.getcwd()) / (house_name if "_house" in house_name else f"{house_name}_house")
    if not target_path.exists():
        click.secho(f"✘ Erro: House '{house_name}' não localizada.", fg="red")
        return
    runtime = MacrothonRuntime(target_path)
    runtime.run()
@macrothon_group.command('list')
def macrothon_list():
    root = Path(os.getcwd())
    houses = []
    for pyproj in root.rglob('pyproject.toml'):
        try:
            content = pyproj.read_text(encoding='utf-8')
            if '[tool.doxoade.macrothon]' in content:
                houses.append(pyproj.parent)
        except Exception:
            continue
    if not houses:
        click.echo(f"{Fore.YELLOW}[-] Nenhuma House Macrothon localizada neste diretório.{Style.RESET_ALL}")
        return
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}--- 🏘️  INVENTÁRIO DE HOUSES ({len(houses)}) ---{Style.RESET_ALL}")
    for house in houses:
        blueprint = house / f"{house.name}.macrothon"
        status = "✅ Ativa" if blueprint.exists() else "⚪ Sem Blueprint"
        click.echo(f"\n{Fore.GREEN}🏠 {house.name}{Style.RESET_ALL}")
        click.echo(f"   {Fore.WHITE}Caminho : {Style.RESET_ALL}{house}")
        click.echo(f"   {Fore.WHITE}Status  : {Style.RESET_ALL}{status}")
    click.echo("")
def run_sync_logic(project_root):
    import hashlib
    from doxoade.tools.filesystem import _get_project_config
    from doxoade.core_database import get_db_connection
    config = _get_project_config(start_path=project_root)
    bricks_to_sync = config.get('bricks', {}) 
    if not bricks_to_sync:
        click.echo("[-] Nenhum brick vinculado neste projeto.")
        return
    conn = get_db_connection()
    for name, local_path in bricks_to_sync.items():
        row = conn.execute("SELECT filename FROM moduloid_acervo WHERE name=?", (name,)).fetchone()
        if not row:
            click.echo(f"  [!] Brick '{name}' não encontrado no Acervo.")
            continue
        from doxoade.commands.moduloid_systems.moduloid_acervo import BRICKS_DIR
        source_path = BRICKS_DIR / row[0]
        if os.path.exists(local_path):
            with open(local_path, 'rb') as f:
                local_hash = hashlib.md5(f.read()).hexdigest()
            with open(source_path, 'rb') as f:
                remote_hash = hashlib.md5(f.read()).hexdigest()
            if local_hash == remote_hash:
                continue 
        click.secho(f"   [SYNC] Atualizando {name} -> {local_path}", fg='cyan')
        shutil.copy2(source_path, local_path)
    conn.close()
@macrothon_group.command('sync')
@click.option('--dry-run', is_flag=True)
def macrothon_sync(dry_run):
    from .macrothon_sync import run_silent_sync
    click.secho("[*] Verificando DNA dos Bricks no Acervo...", fg="cyan")
    changes = run_silent_sync(os.getcwd(), dry_run=True)
    if not changes:
        click.secho("   [OK] Todos os Bricks estão em conformidade e estáveis.", fg='green')
        return
    click.echo(f"\n{'BRICK':<15} | {'QUALIDADE ESTÁTICA':<25} | {'DESTINO'}")
    click.echo("-" * 75)
    for c in changes:
        q_color = "green" if "ESTÁVEL" in c['quality'] else "red" if "CRÍTICO" in c['quality'] else "yellow"
        click.echo(f"{Fore.WHITE}{c['brick']:<15} | {click.style(c['quality'], fg=q_color):<34} | {c['path']}")
    if dry_run:
        click.secho("\n[MODO AUDITORIA] Nenhuma alteração foi feita.", fg='yellow', bold=True)
    else:
        if click.confirm("\nDeseja aplicar as atualizações nos Bricks estáveis?"):
            run_silent_sync(os.getcwd(), dry_run=False)
            click.secho("✅ Sincronia concluída.", fg='green', bold=True)
@macrothon_group.command('harvest')
@click.pass_context
def macrothon_harvest(ctx):
    from .uroboros_engine import UroborosEngine
    with ExecutionLogger('macrothon_harvest', os.getcwd(), ctx.params) as _:
        try:
            engine = UroborosEngine(os.getcwd())
            engine.harvest()
        except FileNotFoundError as e:
            click.secho(f"✘ Erro: {e}. Este projeto não é uma House Macrothon.", fg="red")
        except Exception as e:
            click.secho(f"✘ Falha na colheita: {e}", fg="red")
@macrothon_group.command('sync')
@click.pass_context
def macrothon_sync(ctx):
    from .uroboros_engine import UroborosEngine
    with ExecutionLogger('macrothon_sync', os.getcwd(), ctx.params) as _:
        try:
            engine = UroborosEngine(os.getcwd())
            engine.sync()
        except FileNotFoundError as e:
            click.secho(f"✘ Erro: {e}. Este projeto não é uma House Macrothon.", fg="red")
        except Exception as e:
            click.secho(f"✘ Falha na sincronização: {e}", fg="red")
```

### ⚡ [Zeus] `doxoade/commands/macrothon_systems/macrothon_executor.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** __init__, _init_sandbox_context, _sync_infra, _provision_brick, _bind_brick, run, _check_metalcraft_sync, exec_module, smart_call

```python
# -*- coding: utf-8 -*-
import os, re, time, click, shutil, asyncio, inspect, builtins, importlib.util
from pathlib import Path
from doxoade.core_database import get_db_connection
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.aegis.aegis_utils import restricted_safe_exec
from doxoade.tools.telemetry_tools.logger import ExecutionLogger, chief_heartbeat
from .macrothon_translator import MacrothonTranslator
from doxoade.tools.aegis.aegis_utils import restricted_safe_exec
from doxoade.commands.init_systems.init_cmd import _refactor_to_silo
_MACRO_LOOP = asyncio.new_event_loop()
class MacrothonRuntime:
    def __init__(self, house_path):
        self.house_path = Path(house_path).resolve()
        self.loaded_bricks = {}
        self.context = self._init_sandbox_context()
    def _init_sandbox_context(self):
        def smart_call(func, *args):
            actual = args[0] if len(args) == 1 and isinstance(args[0], tuple) else args
            if inspect.iscoroutinefunction(func): 
                return _MACRO_LOOP.run_until_complete(func(*actual))
            return func(*actual)
        return {
            'print': print, 'str': str, 'list': list, 'len': len, 'range': range,
            'Fore': Fore, 'Style': Style, 'time': time, 'inspect': inspect,
            '__builtins__': builtins.__dict__, '_MACRO_METRICS': [], '_CALL': smart_call
        }
    def _sync_infra(self, raw_content):
        tree_match = re.search(r"TREE\s*\{(.*?)\}", raw_content, re.DOTALL)
        if tree_match:
            for ln in tree_match.group(1).strip().splitlines():
                ln = ln.split('
                if not ln: continue
                if ln.endswith('/'): (Path(ln.rstrip('/'))).mkdir(parents=True, exist_ok=True)
                else: self._provision_brick(ln, Path("bricks"))
        import_match = re.search(r"IMPORT\s*\{(.*?)\}", raw_content, re.DOTALL)
        if import_match:
            for ln in import_match.group(1).splitlines():
                ln = ln.split('
                if not ln: continue
                if ln.startswith(("import ", "from ")):
                    try: 
                        restricted_safe_exec(ln, self.context, allow_imports=True)
                    except Exception as e:
                        import sys as _dox_sys, os as _dox_os
                        from traceback import print_tb as exc_trace
                        exc_type, exc_obj, exc_tb = _dox_sys.exc_info() 
                        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                        line_n = exc_tb.tb_lineno
                        exc_trace(exc_tb)
                        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _sync_infra\033[0m")
                        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
                    continue
                m = re.match(r"acervo\s+([\w\d_]+)\s*:\s*([\w\d_]+)\s+as\s+([\w\d_]+)", ln)
                if m:
                    mod, func, alias = m.groups()
                    self._bind_brick(mod, func, alias)
    def _provision_brick(self, name, target_dir):
        conn = get_db_connection()
        row = conn.execute("SELECT filename FROM moduloid_acervo WHERE name=?", (name,)).fetchone()
        conn.close()
        if row:
            target_dir.mkdir(parents=True, exist_ok=True)
            dst = target_dir / f"{name}.py"
            from doxoade.commands.moduloid_systems.moduloid_acervo import BRICKS_DIR
            shutil.copy2(BRICKS_DIR / row[0], dst)
            dst.write_text(_refactor_to_silo(dst.read_text(encoding='utf-8', errors='ignore')), encoding='utf-8')
            return dst
        return None
    def _bind_brick(self, mod_name, func_name, alias):
        if mod_name not in self.loaded_bricks:
            files = list(Path(".").rglob(f"{mod_name}.py"))
            target = files[0] if files else self._provision_brick(mod_name, Path("bricks"))
            if target:
                spec = importlib.util.spec_from_file_location(mod_name, str(target))
                m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
                self.loaded_bricks[mod_name] = m
        if mod_name in self.loaded_bricks:
            self.context[alias] = getattr(self.loaded_bricks[mod_name], func_name)
            click.echo(f"   {Fore.GREEN}●{Style.RESET_ALL} Função '{alias}' vinculada.")
    def run(self):
        abs_root = str(self.house_path).replace("\\", "/")
        old_cwd = os.getcwd()
        os.chdir(abs_root)
        import sys
        if abs_root not in sys.path:
            sys.path.insert(0, abs_root)
        blueprint_file = Path(f"{self.house_path.name.replace('_house', '')}.macrothon")
        if not blueprint_file.exists(): blueprint_file = Path("main.macrothon")
        raw_content = blueprint_file.read_text(encoding='utf-8', errors='ignore')
        self._sync_infra(raw_content)
        translator = MacrothonTranslator(raw_content)
        code_final = translator.translate(self.context.keys())
        if translator.orphaned_blocks:
            from doxoade.rescue import activate_protocol
            report = [f"{Fore.RED}✘ [ERRO DE ARQUITETURA MACROTHON]{Style.RESET_ALL}"]
            for name, line in translator.orphaned_blocks:
                report.append(f"  • Bloco '{Fore.YELLOW}{name}:{Fore.RESET}' na linha {line} não possui vínculo.")
            report.append(f"\n{Fore.CYAN}💡 SOLUÇÃO:{Style.RESET_ALL}")
            report.append("  1. Verifique se o nome está correto (Case-Sensitive).")
            report.append("  2. Certifique-se de que o Brick está no bloco IMPORT { ... }.")
            activate_protocol("\n".join(report))
            return
        self._check_metalcraft_sync()
        (Path("logs") / "shadow_exec.py").write_text(code_final, encoding='utf-8')
        try:
            header = f"import os, sys; os.chdir(r'{abs_root}'); print(f'   {{Fore.GREEN}}✔ Maquinário Ancorado em: {{os.getcwd()}}{{Style.RESET_ALL}}'); sys.stdout.flush()\n"
            with ExecutionLogger('macrothon-run', abs_root, {"house": self.house_path.name}) as logger:
                restricted_safe_exec(header + code_final, self.context, allow_imports=True)
                perf = self.context.get('_MACRO_METRICS', [])
                chief_heartbeat("MACROTHON", "HOUSE_FINISHED", {"house": self.house_path.name, "blocks": perf})
            click.secho("✔ House concluída.", fg="green")
        except Exception:
            from doxoade.rescue import activate_protocol
            import traceback; activate_protocol(traceback.format_exc())
        finally: os.chdir(old_cwd)
    def _check_metalcraft_sync(self):
        prefix = self.house_path.name.replace("_house", "")
        toml_path = Path(f"{prefix}_metalcraft.toml")
        if not toml_path.exists(): return
        import toml
        config = toml.load(open(toml_path, 'r', encoding='utf-8', errors='ignore'))
        for src_rel in config.get('build', {}).get('targets', []):
            src = Path(src_rel)
            bin_p = src.with_suffix(".dll" if os.name == 'nt' else ".so")
            if not bin_p.exists() or src.stat().st_mtime > bin_p.stat().st_mtime:
                click.secho(f"   ⚒️  [METALCRAFT] Re-forjando {src.name}...", fg="yellow")
                cmd = f"gcc -shared -O3 -o \"{bin_p}\" \"{src}\""
                res = __import__('subprocess').run(cmd, shell=True, capture_output=True, text=True)
                if res.returncode != 0: click.secho(f"      ✘ Falha: {res.stderr}", fg="red")
    def exec_module(self, module):
        from doxoade.tools.aegis.aegis_core import nexus_exec
        origin = self.spec.origin
        if not origin or not os.path.exists(origin): return
        if module.__name__ in HORUS_FORBIDDEN or "aegis" in module.__name__:
            with open(origin, 'r', encoding='utf-8', errors='ignore') as f:
                nexus_exec(f.read(), module.__dict__)
            return
        try:
            with open(origin, 'r', encoding='utf-8', errors='ignore') as f:
                source = f.read()
            from doxoade.tools.telemetry_tools.logger import chief_heartbeat
            module.__dict__['chief_heartbeat'] = chief_heartbeat
            module.__dict__['__file__'] = origin
            try:
                tree = ast.parse(source)
                from doxoade.tools.vulcan.shadow_scribe import NexusShadowScribe
                vax = NexusShadowScribe(os.path.basename(origin))
                vax.visit(tree)
                ast.fix_missing_locations(tree)
                code = compile(tree, origin, 'exec')
                nexus_exec(code, module.__dict__)
            except Exception:
                nexus_exec(source, module.__dict__)
        except Exception as e:
            print(f"\x1b[33m [!] Horus Scribe Bypass ({module.__name__}): {e}\x1b[0m")
```

### ⚡ [Zeus] `doxoade/commands/venvkeeper_systems/cli.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** cli, process_result, main, __init__, list_commands, get_command, _print_fatal_import
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import os
import time
import click
import traceback
from importlib import import_module
if sys.stdout.encoding != 'utf-8':
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception as e:
        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_number = exc_tb.tb_lineno
        print(f"\033[31m ■ Archibe: {fname} - line: {line_number}  \n ■ Exception type: {e} . . .\n  ■ Exception value: {chr(10).join([''] + str(exc_obj).split(chr(39)))}\n")
        exc_trace(exc_tb)
class DoxoadeLazyGroup(click.Group):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lazy_map = {
            'android': 'doxoade.commands.android:android_group',
            'apicheck': 'doxoade.commands.apicheck:apicheck',
            'audit': 'doxoade.commands.audit_cmd:audit',
            'auto': 'doxoade.commands.auto:auto',
            'branch': 'doxoade.commands.git_systems.git_branch:branch',
            'canonize': 'doxoade.commands.canonize:canonize',
            'check': 'doxoade.commands.check:check',
            'clean': 'doxoade.commands.clean:clean',
            'config': 'doxoade.commands.config:config_group',
            'create-pipeline': 'doxoade.commands.utils:create_pipeline',
            'dashboard': 'doxoade.commands.dashboard:dashboard',
            'db-query': 'doxoade.commands.db_query:db_query',
            'debug': 'doxoade.commands.debug:debug',
            'deepcheck': 'doxoade.commands.deepcheck:deepcheck',
            'diagnose': 'doxoade.commands.diagnose:diagnose',
            'diff': 'doxoade.commands.diff:diff',
            'doctor': 'doxoade.commands.vulcan_cmd.vulcan_command:doctor',
            'encoding': 'doxoade.commands.encoding:encoding',
            'fix': 'doxoade.commands.fix:fix',
            'flow': 'doxoade.commands.run:flow_command',
            'git-clean': 'doxoade.commands.git_systems.git_clean:git_clean',
            'git-new': 'doxoade.commands.git_systems.git_new:git_new',
            'global-health': 'doxoade.commands.global_health:global_health',
            'guicheck': 'doxoade.commands.guicheck:guicheck',
            'hack': 'doxoade.commands.hacking:hack',
            'health': 'doxoade.commands.health:health',
            'history': 'doxoade.commands.history:history',
            'ide': 'doxoade.commands.mobile_ide:ide',
            'impact-analysis': 'doxoade.commands.impact_analysis:impact_analysis',
            'init': 'doxoade.commands.init_systems.init_cmd:init',
            'install': 'doxoade.commands.install:install',
            'intelligence': 'doxoade.commands.intelligence:intelligence',
            'kvcheck': 'doxoade.commands.kvcheck:kvcheck',
            'log': 'doxoade.commands.utils:log',
            'maestro': 'doxoade.commands.maestro:maestro',
            'merge': 'doxoade.commands.git_systems.git_merge:merge',
            'migrate-colors': 'doxoade.commands.doxcolors_systems.colors_command:migrate_colors',
            'migrate-db': 'doxoade.commands.migrate_db:migrate_db',
            'mirror': 'doxoade.commands.mirror:mirror',
            'mk': 'doxoade.commands.utils:mk',
            'moddify': 'doxoade.commands.moddify:moddify',
            'pedia': 'doxoade.commands.pedia:pedia',
            'purge-history': 'doxoade.commands.purge_history:purge_history',
            'pr': 'doxoade.commands.git_systems.git_pr:pr',
            'python': 'doxoade.commands.python:python',
            'rebuild': 'doxoade.commands.rebuild:rebuild',
            'regression-test': 'doxoade.commands.regression_test:regression_test',
            'release': 'doxoade.commands.git_systems.git_workflow:release',
            'rescue': 'doxoade.commands.rescue_cmd:rescue',
            'rewind': 'doxoade.commands.backup_systems.rewind:rewind',
            'risk': 'doxoade.commands.risk:risk',
            'run': 'doxoade.commands.run:run',
            'save': 'doxoade.commands.git_systems.save:save',
            'scaffold': 'doxoade.commands.scaffold:scaffold',
            'search': 'doxoade.commands.search:search',
            'security': 'doxoade.commands.security_systems.security_cmd:security',
            'self-test': 'doxoade.commands.self_test:self_test',
            'setup-health': 'doxoade.commands.utils:setup_health_cmd',
            'show-trace': 'doxoade.commands.utils:show_trace',
            'style': 'doxoade.commands.style:style',
            'sync': 'doxoade.commands.git_systems.git_workflow:sync',
            'telemetry': 'doxoade.commands.telemetry_systems.telemetry:telemetry',
            'termux-config': 'doxoade.commands.termux_command:termux_config',
            'test': 'doxoade.commands.test:test',
            'timeline': 'doxoade.commands.timeline:timeline',
            'venvkeeper': 'doxoade.commands.venvkeeper_systems.venvkeeper:venvkeeper',
'venv-up': 'doxoade.commands.terminal_sys.venv_up:venv_up',
            'verilog': 'doxoade.commands.verilog:verilog',
            'vulcan': 'doxoade.commands.vulcan_cmd.vulcan_command:vulcan_group',
            'webcheck': 'doxoade.commands.webcheck:webcheck',
        }
    def list_commands(self, ctx):
        return sorted(self._lazy_map.keys())
    def get_command(self, ctx, name):
        if name not in self._lazy_map: return None
        module_path, attr_name = self._lazy_map[name].split(':')
        try:
            mod = import_module(module_path)
            return getattr(mod, attr_name)
        except Exception as e:
            import sys as exc_sys
            from traceback import print_tb as exc_trace
            _, exc_obj, exc_tb = exc_sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_number = exc_tb.tb_lineno
            print(f"\033[31m ■ Archibe: {fname} - line: {line_number}  \n ■ Exception type: {e} . . .\n  ■ Exception value: {chr(10).join([''] + str(exc_obj).split(chr(39)))}\n")
            exc_trace(exc_tb)
            self._print_fatal_import(name, e)
            return None
    def _print_fatal_import(self, cmd_name, e):
        print(f"\033[31m\n[ FATAL ] Erro ao carregar comando '{cmd_name}'")
        print(f"   ■ Causa: {e}\033[0m")
        if '--debug' in sys.argv: traceback.print_exc()
@click.group(cls=DoxoadeLazyGroup, invoke_without_command=True)
@click.option('--guard', is_flag=True, help="Verificação de integridade Aegis.")
@click.pass_context
def cli(ctx, guard):
    ctx.ensure_object(dict)
    from doxoade.tools.db_utils import start_persistence_worker
    start_persistence_worker()
    from doxoade.core_database import init_db
    try: init_db()
    except Exception as e:
        click.secho(f"Falha na integridade da base: {e}", fg='red')
        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_number = exc_tb.tb_lineno
        print(f"\033[31m ■ Archibe: {fname} - line: {line_number}  \n ■ Exception type: {e} . . .\n  ■ Exception value: {chr(10).join([''] + str(exc_obj).split(chr(39)))}\n")
        exc_trace(exc_tb)
        sys.exit(1)
    if ctx.invoked_subcommand:
        from doxoade.chronos import chronos_recorder
        ctx.obj['start_time'] = time.perf_counter()
        chronos_recorder.start_command(ctx)
    else:
        click.echo(ctx.get_help())
@cli.result_callback()
def process_result(result, **kwargs):
    ctx = click.get_current_context()
    if ctx.obj and 'start_time' in ctx.obj:
        duration_ms = (time.perf_counter() - ctx.obj['start_time']) * 1000
        exit_code   = 0 if sys.exc_info()[0] is None else 1
        from doxoade.chronos import chronos_recorder
        try:
            chronos_recorder.end_command(exit_code, duration_ms)
        except Exception as e:
            import sys as exc_sys
            from traceback import print_tb as exc_trace
            _, exc_obj, exc_tb = exc_sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_number = exc_tb.tb_lineno
            print(f"\033[31m ■ Archibe: {fname} - line: {line_number}  \n ■ Exception type: {e} . . .\n  ■ Exception value: {chr(10).join([''] + str(exc_obj).split(chr(39)))}\n")
            exc_trace(exc_tb)
def main():
    project_root = os.getcwd()
    vulcan_bin   = os.path.join(project_root, ".doxoade", "vulcan", "bin")
    if os.path.exists(vulcan_bin) and vulcan_bin not in sys.path:
        sys.path.insert(0, vulcan_bin)
    _exit_code = 0
    try:
        cli(obj={})
    except KeyboardInterrupt:
        click.secho("\n[!] Operação cancelada pelo usuário.", fg='yellow')
        _exit_code = 130
    except SystemExit as se:
        _exit_code = se.code if isinstance(se.code, int) else (1 if se.code else 0)
        if _exit_code not in (0, 130):
            raise
    except Exception as e:
        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        fname       = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_number = exc_tb.tb_lineno
        print(f"\033[31m ■ Archibe: {fname} - line: {line_number}  \n ■ Exception type: {e} . . .\n  ■ Exception value: {chr(10).join([''] + str(exc_obj).split(chr(39)))}\n")
        exc_trace(exc_tb)
        _exit_code = 1
    finally:
        from doxoade.tools.db_utils import stop_persistence_worker
        stop_persistence_worker()
if __name__ == "__main__":
    main()
```

### ⚡ [Anúbis] `doxoade/tools/doxcolors.py`
- **Complexity:** 41 | **Status:** stable
- **Functions:** _force_reset, _ansi_enabled, _ansi_enabled, rgb, hex_to_ansi, safe_print, init, __new__, __new__, gradient_text, decode_effect, pulse, play_animation, apply_tags, load_animation, loader, __init__, step, finish, __init__, update, __init__, _animate, _cleanup_display, start, stop, print, __enter__, __exit__

```python
import os
import sys
import builtins
import time
import threading
import atexit
if not hasattr(builtins, '_doxoade_original_print'):
    builtins._doxoade_original_print = builtins.print
_original_print = builtins._doxoade_original_print
def _force_reset():
    try:
        if os.name == 'nt':
            os.system('')
        sys.stdout.write('\033[0m')
        sys.stdout.flush()
        sys.stderr.write('\033[0m')
        sys.stderr.flush()
    except KeyboardInterrupt:
        pass
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
        return True
    if os.name != 'nt':
        return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception:
        pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not _ansi_enabled():
            return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
        return True
    if os.name != 'nt':
        return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception:
        pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not ANSI_ENABLED: return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
class Back: 
    BLACK   = AnsiCode('40')
    BLUE    = AnsiCode('44')
    CYAN    = AnsiCode('46')
    GREEN   = AnsiCode('42')
    MAGENTA = AnsiCode('45')
    RED     = AnsiCode('41')
    RESET   = AnsiCode('49')
    WHITE   = AnsiCode('47')
    YELLOW  = AnsiCode('43')
class Fore:
    BLACK   = AnsiCode('30')
    BLUE    = AnsiCode('34')
    CYAN    = AnsiCode('36')
    DIM     = AnsiCode('2') 
    GREEN   = AnsiCode('32')
    MAGENTA = AnsiCode('35')
    RED     = AnsiCode('31')
    RESET   = AnsiCode('0')
    WHITE   = AnsiCode('37')
    YELLOW  = AnsiCode('33')
    LIGHTBLUE_EX    = AnsiCode('94')
    LIGHTCYAN_EX    = AnsiCode('96')
    LIGHTBLACK_EX   = AnsiCode('90')
    LIGHTRED_EX     = AnsiCode('91')
    LIGHTGREEN_EX   = AnsiCode('92')
    LIGHTYELLOW_EX  = AnsiCode('93')
    LIGHTMAGENTA_EX = AnsiCode('95')
    LIGHTWHITE_EX   = AnsiCode('97')
    ORANGE      = AnsiCode('38;2;255;100;0')   
    LIGHTYELLOW = AnsiCode('38;2;255;255;100')   
    EMERALD     = AnsiCode('38;2;38;188;95')   
    GREY        = AnsiCode('38;2;100;100;100')   
    PRIMARY     = AnsiCode('38;2;0;108;255')   
    SUCCESS     = AnsiCode('38;2;38;188;95')   
    ERROR       = AnsiCode('38;2;255;103;0')   
    WARNING     = AnsiCode('38;2;232;170;0')   
    STABLE      = AnsiCode('38;2;176;176;176') 
    VOLATILE    = AnsiCode('38;2;255;0;255')   
    XYZ         = AnsiCode('38;2;255;155;0')   
class Style:
    DIM       = AnsiCode('2')
    NORMAL    = AnsiCode('22')
    BOLD      = AnsiCode('1')
    BRIGHT    = AnsiCode('1')
    RESET_ALL = AnsiCode('0')
    BLINK     = AnsiCode('5')
    ITALIC    = AnsiCode('3')
    HIDDEN    = AnsiCode('?25l')
    SHOW      = AnsiCode('?25h')
def rgb(r, g, b): return AnsiCode(f'38;2;{r};{g};{b}')
def hex_to_ansi(hex_code: str):
    h = hex_code.lstrip('
    return rgb(*(int(h[i:i+2], 16) for i in (0, 2, 4)))
class NexusUI:
    @staticmethod
    def gradient_text(text, start_hex="
        if not ANSI_ENABLED: return text
        h1, h2 = start_hex.lstrip('
        r1, g1, b1 = (int(h1[i:i+2], 16) for i in (0, 2, 4))
        r2, g2, b2 = (int(h2[i:i+2], 16) for i in (0, 2, 4))
        result = ""
        steps = len(text)
        for i, char in enumerate(text):
            r = int(r1 + (r2 - r1) * (i / max(1, steps-1)))
            g = int(g1 + (g2 - g1) * (i / max(1, steps-1)))
            b = int(b1 + (b2 - b1) * (i / max(1, steps-1)))
            result += f"\x1b[38;2;{r};{g};{b}m{char}"
        return result + "\x1b[0m"
    @staticmethod
    def decode_effect(target_text, duration=1.0):
        import string
        import random
        chars = string.ascii_letters + string.digits + "!@
        start_time = time.time()
        while time.time() - start_time < duration:
            current = "".join(random.choice(chars) for _ in range(len(target_text)))
            sys.stdout.write(f"\r{Fore.PRIMARY}{current}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.05)
        sys.stdout.write(f"\r{NexusUI.gradient_text(target_text)}\n")
    @staticmethod
    def pulse(text, hex_color="
        pass 
    @staticmethod
    def play_animation(frames, interval=0.1, loops=2):
        if not ANSI_ENABLED: return
        sys.stdout.write("\x1b[?25l") 
        try:
            for loop in range(loops):
                for frame in frames:
                    lines = frame.strip('\n').split('\n')
                    num_lines = len(lines)
                    for line in lines:
                        sys.stdout.write("\r\x1b[2K" + line + "\n")
                    sys.stdout.flush()
                    time.sleep(interval)
                    sys.stdout.write(f"\x1b[{num_lines}A")
            sys.stdout.write(f"\x1b[{num_lines}B\n")
        finally:
            sys.stdout.write("\x1b[?25h") 
            sys.stdout.flush()
    @staticmethod
    def apply_tags(text: str) -> str:
        if not text or not isinstance(text, str):
            return ""
        try:
            return rendered_text
        except Exception:
            return text
    @staticmethod
    def load_animation(file_path, separator="===FRAME==="):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            content = NexusUI.apply_tags(content)
            import re
            raw_parts = re.split(re.escape(separator), content)
            return [p.strip('\r\n') for p in raw_parts if p.strip()]
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] load_animation: {e}")
            return []
    @staticmethod
    def loader(file_path, interval=0.1, debug=False, ping_pong=False, color=""):
        frames = NexusUI.load_animation(file_path)
        return AsyncAnimation(frames, interval, debug=debug, ping_pong=ping_pong, base_color=color)
class Spinner:
    frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    def __init__(self, message="Processando"):
        self.message = message
        self.idx = 0
    def step(self):
        frame = self.frames[self.idx % len(self.frames)]
        sys.stdout.write(f"\r{Fore.CYAN}{frame}{Fore.RESET} {self.message}...")
        sys.stdout.flush()
        self.idx += 1
    def finish(self, success=True):
        symbol = f"{Fore.SUCCESS}✔" if success else f"{Fore.ERROR}✘"
        sys.stdout.write(f"\r{symbol}{Fore.RESET} {self.message} Finalizado.\n")
class ProgressBar:
    def __init__(self, total, label="Progresso", width=30):
        self.total = total
        self.label = label
        self.width = width
    def update(self, current):
        perc = min(100, int((current / self.total) * 100))
        filled = int((self.width * current) // self.total)
        bar = "█" * filled + "░" * (self.width - filled)
        color = Fore.SUCCESS if perc == 100 else Fore.PRIMARY
        sys.stdout.write(f"\r{self.label} {color}[{bar}] {perc}%{Fore.RESET}")
        sys.stdout.flush()
class AsyncAnimation:
    def __init__(self, frames, interval=0.1, debug=False, ping_pong=False, base_color=""):
        import shutil
        self.interval = interval
        self.running = threading.Event()
        self.lock = threading.Lock()
        self.ping_pong = ping_pong
        self.debug = debug
        self.base_color = base_color
        self.canvas_height = 0
        self.atomic_frames = [] 
        self._force_redraw = False
        if frames:
            term_width = shutil.get_terminal_size().columns
            self.canvas_height = max(len(f.split('\n')) for f in frames)
            for f in frames:
                lines = f.split('\n')
                while len(lines) < self.canvas_height:
                    lines.append("")
                frame_buffer = ""
                for i, line in enumerate(lines):
                    clean_line = line.rstrip()
                    safe_line = clean_line[:term_width - 15]
                    prefix = f"\x1b[90m{i+1:02} |\x1b[0m " if self.debug else ""
                    frame_buffer += f"\r{prefix}{self.base_color}{safe_line}\x1b[0m\x1b[K"
                    if i < self.canvas_height - 1:
                        frame_buffer += "\n"
                self.atomic_frames.append(frame_buffer)
    def _animate(self):
        if hasattr(sys, '_doxoade_current_tracer'):
            sys.settrace(sys._doxoade_current_tracer)
        sys.stdout.write("\x1b[?25l")
        sys.stdout.flush()
        idx = 0
        step = 1
        count = len(self.atomic_frames)
        is_first_draw = True
        up_cmd = f"\x1b[{self.canvas_height - 1}A" if self.canvas_height > 1 else ""
        while self.running.is_set():
            frame_data = self.atomic_frames[idx]
            t_start = time.perf_counter()
            try:
                with self.lock:
                    if not is_first_draw and not self._force_redraw:
                        sys.stdout.write(up_cmd)
                    sys.stdout.write(frame_data)
                    sys.stdout.flush()
                    is_first_draw = False
                    self._force_redraw = False
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _animate: {e}")
                break
            if self.ping_pong and count > 1:
                idx += step
                if idx >= count - 1 or idx <= 0: step *= -1
            else:
                idx = (idx + 1) % count
            t_elapsed = time.perf_counter() - t_start
            time.sleep(max(0, self.interval - t_elapsed))
        self._cleanup_display()
    def _cleanup_display(self):
        with self.lock:
            try:
                if self.canvas_height > 0:
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                    for i in range(self.canvas_height):
                        sys.stdout.write("\x1b[2K")
                        if i < self.canvas_height - 1:
                            sys.stdout.write("\n")
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                sys.stdout.write("\x1b[?25h") 
                sys.stdout.flush()
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _cleanup_display: {e}")
    def start(self):
        if not self.atomic_frames: return
        self.running.set()
        self._thread = threading.Thread(target=self._animate)
        self._thread.start()
    def stop(self):
        if self.running.is_set():
            self.running.clear()
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=1.0)
    def print(self, text):
        from .doxcolors import NexusUI
        formatted = NexusUI.apply_tags(text)
        with self.lock:
            if self.canvas_height > 0:
                sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                for _ in range(self.canvas_height):
                    sys.stdout.write("\x1b[2K\x1b[B")
                sys.stdout.write(f"\r\x1b[{self.canvas_height}A")
            sys.stdout.write(f"{formatted}\n")
            sys.stdout.flush()
            self._force_redraw = True
    def __enter__(self):
        self.start()
        return self
    def __exit__(self, *args):
        self.stop()
def safe_print(*args, **kwargs):
    try:
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
        _original_print(*args, **kwargs)
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
    except RecursionError:
        builtins._doxoade_original_print(*args, **kwargs)
    except Exception:
        try:
            builtins._doxoade_original_print(*args, **kwargs)
        except:
            pass  
builtins.print = safe_print
class DoxColors:
    Fore = Fore; Back = Back; Style = Style; UI = NexusUI
    rgb = staticmethod(rgb); hex = staticmethod(hex_to_ansi)
    AsyncAnimation = AsyncAnimation
colors = DoxColors
def init(autoreset=True):
    if os.name == 'nt' and ANSI_ENABLED:
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception as e:
            pass
    if autoreset:
        atexit.register(_force_reset)
```

### ⚡ [Dionísio] `doxoade/tools/error_info.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** handle_error, _extract_function_signatures, validate_command_bridge, print_forensic_exception, formated_traceback

```python
def handle_error(err: Exception, context: str='', silent: bool=False, debug: bool=False):
    if silent:
        return
    err_type = type(err).__name__
    msg = str(err)
    prefix = '⚠️ [DOXOADE ERROR]'
    if context:
        print(f'{prefix} ({context}) -> {err_type}: {msg}')
    else:
        print(f'{prefix} {err_type}: {msg}')
    from traceback import print_exc
    if debug:
        print('---- TRACEBACK ----')
        print_exc()
def _extract_function_signatures(content: str) -> dict:
    if not content:
        return {}
    import ast
    try:
        tree = ast.parse(content)
        functions = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = [arg.arg for arg in node.args.args]
                functions[node.name] = {'args': args, 'is_async': isinstance(node, ast.AsyncFunctionDef)}
        return functions
    except SyntaxError:
        return {}
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context='analysis._extract_function_signatures', silent=True)
        return {}
def validate_command_bridge(ctx):
    if ctx.parent and ctx.parent.command.name == 'flow':
        import os
        os.environ['PYTHONUNBUFFERED'] = '1'
def print_forensic_exception():
    import sys
    import os
    from traceback import print_tb
    exc_type, exc_obj, exc_tb = sys.exc_info()
    if not exc_tb:
        return
    curr_tb = exc_tb
    while curr_tb.tb_next:
        curr_tb = curr_tb.tb_next
    fname = os.path.split(curr_tb.tb_frame.f_code.co_filename)[1]
    line_n = curr_tb.tb_lineno
    print("\n\x1b[41;1m 🔥 CRASH FORENSE \x1b[0m")
    print(f"\x1b[31m ■ Local : {fname}:{line_n}")
    print(f" ■ Tipo  : {exc_type.__name__}")
    print(f" ■ Valor : {str(exc_obj)}\x1b[0m")
    print("\x1b[90m--- CADEIA DE EVENTOS ---")
    print_tb(exc_tb)
    print("-------------------------\x1b[0m")
def formated_traceback(e, title="Error"):
    import sys as _sys, os as _os
    from traceback import print_tb as _print_tb
    _, exc_obj, exc_tb = _sys.exc_info()
    fname = _os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
    line_no = exc_tb.tb_lineno
    exc_val = str(exc_obj).replace("'", "")
    print(f"\033[31m ■ {title}")
    print(f" ■ Archive: {fname} - line: {line_no}")
    print(f" ■ Exception type: {type(e).__name__}")
    print(f" ■ Exception value: {exc_val}\033[0m")
    _print_tb(exc_tb)
```

### ⚡ [Hades] `doxoade/tools/metalcraft/metal_engine.py`
- **Complexity:** 73 | **Status:** stable
- **Functions:** __init__, scribe, _load_config, _get_bundle_hash, _is_stale, _update_cache, _run_static_safety_audit, _validate_soteria_dna, _get_target, _resolve_compiler, build, run_binary, ensure_targets, build_single_file, deploy_embedded
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import subprocess
import hashlib
import json
import re
import time
import shutil
from pathlib import Path
from glob import glob
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.telemetry_tools.logger import chief_heartbeat
from .metal_toolchain import NexusToolchain
from doxoade.tools.soteria_systems.soteria_engine import SoteriaForensic
class NexusMetalEngine:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.RST = Style.RESET_ALL
        self.toolchain = NexusToolchain()
        self._scribe = None
        self.cache_path = self.root / ".doxoade" / "metalcraft" / "build_cache.json"
        self.config = self._load_config()
    @property
    def scribe(self):
        if self._scribe is None:
            from doxoade.tools.vulcan.diagnostic.soteria.scribe import SoteriaScribe
            self._scribe = SoteriaScribe()
        return self._scribe
    def _load_config(self):
        conf_path = self.root / "metalcraft.toml"
        if not conf_path.exists():
            return None
        try:
            raw_bytes = conf_path.read_bytes()
        except Exception:
            return None
        try:
            content = raw_bytes.decode('utf-8')
        except UnicodeDecodeError:
            try:
                content = raw_bytes.decode('cp1252')
            except Exception:
                content = raw_bytes.decode('utf-8', errors='replace')
        try:
            import tomllib
            return tomllib.loads(content)
        except ImportError:
            try:
                import toml
                return toml.loads(content)
            except Exception as e:
                print(f"   {Fore.RED}✘ Erro no metalcraft.toml: {e}{self.RST}")
                return None
        except Exception as e:
            print(f"   {Fore.RED}✘ Erro de sintaxe TOML: {e}{self.RST}")
            return None
    def _get_bundle_hash(self, sources):
        hasher = hashlib.sha256()
        for src in sorted(sources):
            if src.exists():
                hasher.update(src.read_bytes())
        return hasher.hexdigest()
    def _is_stale(self, target_name, sources, output_path):
        if not output_path.exists():
            return True
        cache = {}
        if self.cache_path.exists():
            try:
                with open(self.cache_path, 'r', encoding='utf-8') as f:
                    cache = json.load(f)
            except Exception:
                return True
        return cache.get(target_name) != self._get_bundle_hash(sources)
    def _update_cache(self, target_name, sources):
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache = {}
        if self.cache_path.exists():
            try:
                with open(self.cache_path, 'r') as f:
                    cache = json.load(f)
            except Exception:
                pass
        cache[target_name] = self._get_bundle_hash(sources)
        with open(self.cache_path, 'w') as f:
            json.dump(cache, f, indent=2)
    def _run_static_safety_audit(self, sources):
        CRITICAL_VULNS = {
            r'\bgets\s*\(': "BLOQUEIO: gets() causa buffer overflow.",
            r'\bstrcpy\s*\(': "AVISO: strcpy() detectado. Use strncpy().",
            r'\bscanf\s*\(\s*".*%s"': "VULN: scanf() sem limite de buffer.",
            r'\bmalloc\s*\(': "ADVISORY: Verifique retorno de malloc()."
        }
        print(f"   🛡️  [SOTÉRIA] Auditando {len(sources)} fontes...")
        passed = True
        for src in sources:
            content = src.read_text(encoding='utf-8', errors='ignore')
            for pattern, msg in CRITICAL_VULNS.items():
                if re.search(pattern, content):
                    print(f"      {Fore.RED}✘ {src.name}: {msg}{self.RST}")
                    if "gets" in pattern:
                        passed = False
        return passed
    def _validate_soteria_dna(self, bin_path: Path) -> bool:
        nm = shutil.which("nm") or shutil.which("nm.exe")
        if not nm:
            return True
        try:
            res = subprocess.run([nm, str(bin_path)], capture_output=True, text=True, timeout=10)
            symbols = res.stdout
            critical = ["soteria_init", "soteria_dispatch", "soteria_dump_leaks"]
            missing = [s for s in critical if s not in symbols]
            if missing:
                print(f"      {Fore.YELLOW}⚠ Sotéria parcial. Ausentes: {', '.join(missing)}{self.RST}")
                return False
            print(f"      {Fore.GREEN}✔ Sotéria integrada: {len(critical)} símbolos validados{self.RST}")
            return True
        except Exception:
            return True
    def _get_target(self, name):
        if self.config is None:
            return None
        targets = self.config.get('targets', [])
        if not targets:
            return {
                'name': self.config['project'].get('name', 'app'),
                'output': os.path.join(
                    self.config['paths'].get('output', 'bin'),
                    self.config['project'].get('name', 'app') + (".exe" if os.name == 'nt' else "")
                )
            }
        target = next((t for t in targets if t['name'] == name), None)
        return target or targets[0]
    def _resolve_compiler(self, final_sources: list[Path]) -> str:
        has_cpp = any(s.suffix.lower() in ('.cpp', '.cxx', '.cc') for s in final_sources)
        compiler_conf = self.config.get('compiler', {}) if self.config else {}
        engine_bin = compiler_conf.get('compiler_path') or compiler_conf.get('engine')
        if engine_bin and os.path.exists(str(engine_bin)): return str(engine_bin)
        try:
            from doxoade.tools.janus_systems import Janus
            info = Janus.get_info()
            if info:
                if has_cpp and info.gpp_path and os.path.exists(info.gpp_path): return info.gpp_path
                return info.compiler_path
        except Exception: pass
        if self.toolchain.detect():
            return self.toolchain.compiler_path
        return "g++" if has_cpp else "gcc"
    def build(self, target=None, release=False, use_soteria=True, force=False):
        if not self.config:
            print(f"\n   {Fore.RED}✘ metalcraft.toml não localizado.{self.RST}")
            return False
        all_targets = self.config.get('targets', [])
        if not all_targets:
            all_targets = [{
                'name': self.config['project'].get('name', 'app'),
                'sources': self.config['paths'].get('sources', ['src/*.c']),
                'output': os.path.join(
                    self.config['paths'].get('output', 'bin'),
                    self.config['project'].get('name', 'app') + (".exe" if os.name == 'nt' else "")
                )
            }]
        targets_to_forge = [t for t in all_targets if t.get('name') == target] if target else all_targets
        if target and not targets_to_forge:
            print(f"   {Fore.RED}✘ Alvo '{target}' não localizado.{self.RST}")
            return False
        global_success = True
        for t_cfg in targets_to_forge:
            t_name = t_cfg.get('name', 'unnamed')
            out_file = self.root / t_cfg['output']
            print(f"\n   [*] Fundição Alvo: {Fore.CYAN}{t_name}{self.RST}")
            raw_sources = t_cfg.get('sources', [])
            final_sources = []
            for pattern in raw_sources:
                full_pattern = str(self.root / pattern)
                matches = glob(full_pattern)
                final_sources.extend([Path(m) for m in matches])
            if not final_sources:
                print(f"      {Fore.RED}✘ Nenhuma fonte para: {raw_sources}{self.RST}")
                global_success = False
                continue
            target_use_soteria = t_cfg.get('soteria', use_soteria)
            if target_use_soteria:
                if not self._run_static_safety_audit(final_sources):
                    print(f"      {Fore.RED}✘ Rejeitado pela Auditoria Sotéria.{self.RST}")
                    global_success = False
                    continue
            if not force and not self._is_stale(t_name, final_sources, out_file):
                print(f"      {Fore.GREEN}✔ Alvo sincronizado (Cache Hit).{self.RST}")
                continue
            if target_use_soteria:
                shadow_dir = self.root / ".doxoade" / "metalcraft" / "shadow" / t_name
                shadow_dir.mkdir(parents=True, exist_ok=True)
                vacinados = []
                print("      💉 Vacinando módulos...")
                for src in final_sources:
                    dest = shadow_dir / src.name
                    content = src.read_text(encoding='utf-8', errors='ignore')
                    vacinado = self.scribe.instrument_code(content, src.name)
                    dest.write_text(vacinado, encoding='utf-8')
                    vacinados.append(dest)
            else:
                print(f"      {Fore.YELLOW}⚡ [BYPASS] Sotéria desativada.{self.RST}")
                vacinados = final_sources
            compiler_bin = self._resolve_compiler(final_sources)
            has_cpp = any(s.suffix.lower() in ('.cpp', '.cxx', '.cc') for s in final_sources)
            compiler_conf = self.config.get('compiler', {})
            opt = t_cfg.get('opt', compiler_conf.get('opt', 'O2'))
            std = t_cfg.get('std', compiler_conf.get('std', 'c++17' if has_cpp else 'c11'))
            flags = t_cfg.get('flags', [])
            project_type = self.config.get('project', {}).get('type', 'executable').lower()
            is_shared = project_type in ['shared_lib', 'shared', 'library', 'dll', 'so']
            custom_cflags = compiler_conf.get('cflags', [])
            if isinstance(custom_cflags, str):
                custom_cflags = [custom_cflags]
            source_dirs = list(set(str(s.parent) for s in final_sources))
            inc_flags = [f'-I{d}' for d in source_dirs]
            paths_conf = self.config.get('paths', {})
            for h in paths_conf.get('headers', []):
                h_path = self.root / h
                if h_path.exists():
                    inc_flags.append(f'-I{h_path}')
            needs_python_h = any('
            python_inc_flag = []
            python_lib_flags = []
            if needs_python_h:
                import sysconfig
                py_inc = sysconfig.get_path('include')
                if py_inc:
                    python_inc_flag = [f'-I{py_inc}']
                import sys
                py_version = f"{sys.version_info.major}{sys.version_info.minor}"
                libs_dir = Path(sys.base_prefix) / 'libs'
                found_lib = next((libs_dir / f for f in (f'libpython{py_version}.dll.a', f'python{py_version}.lib', f'libpython{py_version}.a') if (libs_dir / f).exists()), None)
                if found_lib:
                    python_lib_flags = [f'-L{libs_dir}', f'-lpython{py_version}']
            soteria_srcs = []
            soteria_inc_flag = []
            if target_use_soteria:
                soteria_srcs = [str(f) for f in self.scribe.soteria_src.glob("*.c")]
                soteria_inc_flag = [f'-I{self.scribe.soteria_inc}']
            cmd = [str(compiler_bin)]
            if is_shared or '-shared' in custom_cflags:
                cmd.append('-shared')
                custom_cflags = [f for f in custom_cflags if f != '-shared']
            cmd.append(f'-{opt}' if not opt.startswith('-') else opt)
            cmd.append('-g')
            cmd.append(f'-std={std}')
            cmd.extend(custom_cflags)
            cmd.extend(python_inc_flag)
            cmd.extend(soteria_inc_flag)
            cmd.extend(inc_flags)
            inc_local = self.root / "include"
            if inc_local.exists():
                cmd.append(f'-I{inc_local}')
            if target_use_soteria:
                soteria_h = self.scribe.soteria_inc / "soteria.h"
                if soteria_h.exists():
                    cmd.extend(['-include', str(soteria_h)])
            cmd.extend([str(v) for v in vacinados])
            cmd.extend(soteria_srcs)
            cmd.extend(flags)
            out_file.parent.mkdir(parents=True, exist_ok=True)
            ext = ('.dll' if is_shared else '.exe') if os.name == 'nt' else ('.so' if is_shared else '')
            final_out = out_file if out_file.suffix else out_file.with_suffix(ext)
            cmd.extend(['-o', str(final_out)])
            cmd.extend(python_lib_flags)
            if os.name == 'nt':
                cmd.extend(["-ldbghelp", "-lpsapi", "-lkernel32"])
            chief_heartbeat("METAL", "LINKER_CHECK", {
                "target": t_name, "opt": opt, "soteria": target_use_soteria,
                "shared": is_shared, "compiler": compiler_bin
            })
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"      {Fore.RED}✘ Falha na compilação ({compiler_bin}):{Style.RESET_ALL}")
                stderr_text = result.stderr.strip()
                lines = stderr_text.splitlines()
                for line in lines[-25:] if len(lines) > 25 else lines:
                    print(f"        {line}")
                return False
            self._update_cache(t_name, final_sources)
            print(f"      {Fore.GREEN}✔ Fundição concluída com sucesso: {final_out.name}{self.RST}")
        return global_success
    def run_binary(self, target_name=None, extra_args=None):
        from doxoade.rescue import activate_protocol
        if self.config is None:
            print(f"   {Fore.RED}✘ metalcraft.toml ausente.{self.RST}")
            return False
        target = self._get_target(target_name)
        if not target:
            print(f"   {Fore.RED}✘ Alvo não resolvido.{self.RST}")
            return False
        out_exe = (self.root / target['output']).resolve()
        if os.name == 'nt' and not str(out_exe).lower().endswith(".exe"): 
            out_exe = Path(str(out_exe) + ".exe")
        if not out_exe.exists():
            print(f"   {Fore.RED}✘ Binário {out_exe.name} não localizado.{self.RST}")
            return False
        print(f"   🚀 {Style.BRIGHT}Invocando: {target['name']}{self.RST}")
        print("   " + "─" * 65)
        full_cmd = [str(out_exe)] + (extra_args or [])
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        compiler_path = self._resolve_compiler([out_exe])
        if compiler_path and os.path.exists(compiler_path):
            c_dir = str(Path(compiler_path).parent)
            env['PATH'] = c_dir + os.pathsep + env.get('PATH', '')
        process = subprocess.Popen(
            full_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding='utf-8', errors='replace', env=env
        )
        captured_output = []
        try:
            for line in process.stdout:
                captured_output.append(line)
                if any(x in line for x in ["@SOTERIA_", "TAG_", "@NEXUS_"]): 
                    continue
                clean = line.encode('ascii', 'ignore').decode('ascii').strip()
                if clean: 
                    print(f"      {clean}")
            process.wait()
            print("   " + "─" * 65)
            full_log = "".join(captured_output)
            if "RACE_CONDITION" in full_log:
                race_count = full_log.count("RACE_CONDITION")
                print(f"\n{Fore.YELLOW}⚠️  [SENTINEL] {race_count} conflitos detectados.{self.RST}")
                activate_protocol(full_log)
                return True
            if process.returncode != 0 and ("@SOTERIA_BEGIN@" in full_log or "TAG_MOTIVO:" in full_log):
                print(f"\\n{Fore.RED}🔬 [SOTÉRIA] Crash nativo — análise forense automática{self.RST}")
                try:
                    forensic = SoteriaForensic()
                    dossier = forensic.process_pipe(full_log)
                    if dossier:
                        print(f"\\n{Fore.CYAN}■ CAUSA: {dossier.get('explanation', 'N/A')}{self.RST}")
                        print(f"   {Fore.CYAN}■ ARQUIVO: {dossier.get('file', 'N/A')}:{dossier.get('line', 0)}{self.RST}")
                except Exception: 
                    pass
                activate_protocol(full_log, exit_code=process.returncode)
                return False
            if "TAG_MOTIVO: MEMORY_LEAK_REPORT" in full_log and process.returncode == 0:
                print(f"\\n{Fore.YELLOW}⚠️  [SOTÉRIA] Sucesso, com aviso de recursos órfãos no encerramento.{self.RST}")
                print(f"   {Fore.DIM}   💡 Sem TAG_LEAK_ENTRY no log: veredito sem evidência. Investigar instrumentação Sotéria.{self.RST}")
            if process.returncode != 0:
                from doxoade.boot import load_engine_config
                cfg = load_engine_config(self.root)
                lazarus_ativo = cfg.get("lazarus", True) and os.environ.get("DOXOADE_RESCUE") != "0"
                if lazarus_ativo:
                    print(f"\n{Fore.RED}🚨 [METAL-CRASH] Exit: {process.returncode}{self.RST}")
                    activate_protocol(full_log, exit_code=process.returncode)
                else: 
                    print(f"\n{Fore.YELLOW}⚠️  Execução encerrou com código {process.returncode} (Lazarus desativado).{self.RST}")
                return False
            print(f"   {Fore.GREEN}✔ Execução finalizada normalmente.{self.RST}")
            return True
        except Exception as e:
            print(f"   {Fore.RED}✘ Falha no monitor: {e}{self.RST}")
            return False
    def ensure_targets(self, verbose: bool = False) -> dict:
        stats = {'total': 0, 'built': 0, 'skipped': 0, 'failed': 0, 'details': []}
        if not self.config:
            if verbose:
                print(f"   {Fore.YELLOW}[METALCRAFT] metalcraft.toml não encontrado.{self.RST}")
            return stats
        targets = self.config.get('targets', [])
        if not targets:
            return stats
        stats['total'] = len(targets)
        for t_cfg in targets:
            t_name = t_cfg.get('name', 'unnamed')
            out_file = self.root / t_cfg['output']
            raw_sources = t_cfg.get('sources', [])
            final_sources = []
            for pattern in raw_sources:
                matches = glob(str(self.root / pattern))
                final_sources.extend([Path(m) for m in matches])
            if not final_sources:
                stats['failed'] += 1
                stats['details'].append({'name': t_name, 'status': 'failed', 'reason': f'Fontes não encontradas: {raw_sources}'})
                continue
            if not self._is_stale(t_name, final_sources, out_file):
                stats['skipped'] += 1
                stats['details'].append({'name': t_name, 'status': 'skipped', 'reason': 'Cache hit'})
                if verbose:
                    print(f"   {Fore.GREEN}✔{self.RST} {t_name}: cache hit")
                continue
            t_start = time.perf_counter()
            target_soteria = t_cfg.get('soteria', True)
            try:
                success = self.build(target=t_name, release=False, use_soteria=target_soteria, force=False)
                elapsed = time.perf_counter() - t_start
                if success:
                    stats['built'] += 1
                    stats['details'].append({'name': t_name, 'status': 'built', 'reason': f'{elapsed:.2f}s'})
                else:
                    stats['failed'] += 1
                    stats['details'].append({'name': t_name, 'status': 'failed', 'reason': 'Build falhou'})
            except Exception as e:
                stats['failed'] += 1
                stats['details'].append({'name': t_name, 'status': 'failed', 'reason': str(e)})
        return stats
    def build_single_file(self, file_path, release=False, use_soteria=True):
        src = Path(file_path).resolve()
        if not src.exists():
            print(f"   {Fore.RED}✘ Fonte não encontrada: {file_path}{self.RST}")
            return False
        shadow_dir = self.root / ".doxoade" / "metalcraft" / "shadow_src"
        shadow_dir.mkdir(parents=True, exist_ok=True)
        shadow_file = shadow_dir / src.name
        vacinado = self.scribe.instrument_code(src.read_text(errors='ignore'), src.name)
        shadow_file.write_text(vacinado, encoding='utf-8')
        compiler_bin = self._resolve_compiler([src])
        opt = "O3" if release else "O0"
        out_exe = self.root / (src.stem + (".exe" if os.name == "nt" else ""))
        cmd = [
            str(compiler_bin), f"-{opt}", "-g",
            f'-I{self.scribe.soteria_inc}',
            str(shadow_file)
        ]
        cmd.extend([str(f) for f in self.scribe.soteria_src.glob("*.c")])
        cmd.extend(['-o', str(out_exe)])
        if os.name == 'nt':
            cmd.extend(["-ldbghelp", "-lpsapi", "-lkernel32"])
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            print(f"   ✅ [LAB-OK] Gerado: {out_exe.name}")
            return True
        else:
            print(f"   ❌ [ERRO GCC]:\n{res.stderr}")
            return False
    def deploy_embedded(self, target_path, use_soteria=True):
        target_root = Path(target_path).resolve()
        nexus_dir = target_root / ".doxoade" / "metalcraft"
        sot_dir = nexus_dir / "soteria"
        try:
            for f in [nexus_dir, sot_dir / "include", sot_dir / "src"]:
                f.mkdir(parents=True, exist_ok=True)
            core_tools = Path(__file__).resolve().parents[1]
            sot_master = core_tools / "vulcan" / "diagnostic" / "soteria"
            shutil.copy2(sot_master / "include" / "soteria.h", sot_dir / "include")
            for c_file in (sot_master / "src").glob("*.c"):
                shutil.copy2(c_file, sot_dir / "src")
            shutil.copy2(core_tools.parent / "rescue.py", nexus_dir / "rescue.py")
            shutil.copy2(core_tools / "doxcolors.py", nexus_dir / "doxcolors.py")
            target_toml = target_root / "metalcraft.toml"
            if not target_toml.exists():
                toml_cfg = {
                    'project': {'name': target_root.name, 'version': '1.0.0'},
                    'compiler': {'engine': 'gcc', 'opt': 'O2', 'shield': use_soteria},
                    'paths': {
                        'sources': ['src/*.c', 'src/core/*.c'],
                        'headers': ['include/', 'src/core/'],
                        'output': 'bin/'
                    }
                }
                with open(target_toml, 'w', encoding='utf-8') as f:
                    import toml
                    toml.dump(toml_cfg, f)
            return True
        except Exception as e:
            print(f"   [!] Falha no Transplante: {e}")
            return False
```

### ⚡ [Anúbis] `doxoade/tools/rev_eng/studys/rev_eng/00_plano.md`
- **Complexity:** 0 | **Status:** corrupt

```markdown
# doxoade/tools/rev_eng/studys/rev_eng/00_plano.md
## Visão Geral
Motor de engenharia reversa pedagógica para Windows PE (32/64-bit).
Objetivo: transformar assembly em pseudo-C legível, enfatizando
estrutura de controle e padrões de código.
## Fases Implementadas
### Fase 1 — Parser PE ✅
- Headers DOS/COFF/Optional
- Section Table (nomes longos via String Table)
- Import Directory (PE32/PE32+)
- COFF Symbol Table
- **Limites**: ordinais não resolvidos, sem FirstThunk
### Fase 2 — Disassembler ✅
- Backend nativo (subconjunto x86/x86-64)
- Backend Capstone (completo)
- Anotação de símbolos (RIP-relative, jcc, call)
- **Limites**: saltos indiretos não resolvidos
### Fase 3 — CFG (Control Flow Graph) ✅
- Identificação de blocos básicos
- Arestas de sucessão (fallthrough, jcc, jmp, call)
- Predecessores
- **Limites**: código morto incluído, sem análise de alcance
### Fase 4 — Functions ✅
- Identificação por call targets + symbols
- Call graph (intra-módulo)
- Flags: fp, canary, tailcall, switch, leaf
- **Limites**: nomes sintéticos para funções anônimas
### Fase 5 — Análise Estrutural ✅
- **5a**: Functions + call graph
- **5b**: Pattern catalog (prologue, canary, tailcall, switch, leaf)
- **5c**: Xref database (quem referencia o quê)
- **5d**: Dominators + loops naturais
  - Cooper-Harvey-Kennedy (2001)
  - dom_extract_function (sub-CFG por função)
  - **Limitação**: CFG global não conecta funções via CALL
## Próximas Fases
### Fase 6 — Defaultier (Pseudo-C Pedagógico)
**Objetivo**: transformar CFG + dominadores em pseudo-C legível.
**Estratégia**:
1. Por função, extrair sub-CFG via `dom_extract_function`
2. Calcular dominadores do sub-CFG
3. Reconhecer estruturas de controle:
   - `if` (dominador + 2 sucessores)
   - `if/else` (merge point via idom)
   - `while` (back-edge onde header domina loop body)
   - `for` (while + contador)
   - `switch` (jump table detectada)
4. Emitir pseudo-C com indentação e comentários
**Desafios**:
- Goto elimination (estruturar código desestruturado)
- Recuperação de tipos (inferir int/ptr/struct)
- Nomes de variáveis (sintéticos ou via debug info)
**Prioridade**: ALTA — é o core do projeto.
### Fase 7 — Decompilador Avançado
**Objetivo**: pseudo-C mais próximo de C real.
**Estratégia**:
1. Análise de tipos (data flow analysis)
2. Recuperação de structs (agrupar campos acessados)
3. Inline de funções pequenas
4. Constant propagation
**Desafios**:
- Precisão vs. legibilidade
- Performance em binários grandes
- Lidar com otimizações agressivas (-O2/-O3)
**Prioridade**: MÉDIA — depende da Fase 6 estar sólida.
### Fase 8 — Interactive Explorer
**Objetivo**: TUI para navegar o decompiled output.
**Features**:
- Navegação por função (call graph)
- Highlight de referências cruzadas
- Edição manual de nomes/tipos
- Export para C real (compilável)
**Prioridade**: BAIXA — é polish, não core.
## Estratégia de Desenvolvimento
### Binários Artificiais vs. Produção
**Ver**: `09_estrategia_artificial.md`
### Testes
- **Degrau 0-2**: parser PE (binários próprios + Windows)
- **Degrau 3**: fuzz testing (truncamento)
- **Degrau 4**: símbolos (comparação com objdump)
- **Degrau 5a-5d**: functions, patterns, xref, dominators
### Métricas de Sucesso
- Parser: ≥90% dos campos batem com objdump
- Disasm: 100% das instruções decodificadas (Capstone)
- CFG: blocos básicos corretos (comparação manual)
- Defaultier: pseudo-C legível para funções simples
## Cronograma Estimado
| Fase | Duração | Status |
|------|---------|--------|
| 1-5  | 3 meses | ✅ Concluído |
| 6    | 2 meses | 🔜 Próxima |
| 7    | 3 meses | 📋 Planejado |
| 8    | 1 mês   | 📋 Planejado |
**Total**: ~9 meses (estimativa otimista)
## Riscos e Mitigações
### Risco 1: Complexidade do Defaultier
**Problema**: goto elimination é NP-hard em casos gerais.
**Mitigação**: focar em padrões comuns (if/while/for), aceitar goto em casos raros.
### Risco 2: Performance em binários grandes
**Problema**: análise de tipos é O(n²) no pior caso.
**Mitigação**: limitar profundidade de análise, usar heurísticas.
### Risco 3: Precisão vs. Legibilidade
**Problema**: pseudo-C muito preciso pode ser ilegível.
**Mitigação**: modo "pedagógico" (simples) vs. "preciso" (detalhado).
## Próximos Passos Imediatos
1. **Implementar Fase 6 (Defaultier)**
   - Começar com funções simples (leaf functions)
   - Adicionar suporte para if/else
   - Depois while/for
   - Por último switch
2. **Criar binários artificiais para teste**
   - Ver `09_estrategia_artificial.md`
   - Foco em padrões de controle (if/while/for/switch)
3. **Documentar cada fase**
   - Hipótese, método, resultado, limites
   - Seguir template dos degraus 0-5d
## Referências
- Cooper, Keith D., et al. "A simple, fast dominance algorithm." (2001)
- Mycroft, Hugh. "A decompiler for the 8086." (1984)
- Cifuentes, Cristina. "Reverse Compilation Techniques." (1994)
- Capstone Disassembly Engine: https://www.capstone-engine.org/
---
### 📋 Plano 1: Estratégia "Produção x Artificial" (A Base de Tudo)
O objetivo é deixar de "adivinhar" o que o compilador fez em binários complexos e passar a **validar contra uma verdade absoluta (ground truth)**.
1. **Criação do Laboratório (`doxoade/tools/rev_eng/tests/fixtures/patterns/`)**
   - Criar arquivos `.c` mínimos, cada um focado em **uma única estrutura de controle**.
   - Exemplos: `pattern_if.c`, `pattern_while.c`, `pattern_for.c`, `pattern_switch.c`, `pattern_nested.c`.
2. **Matriz de Compilação**
   - Cada padrão será compilado em 3 variantes via `metalcraft.toml`:
     - `O0` (Sem otimização: preserva a estrutura original, ideal para validar a lógica do Defaultier).
     - `O2` (Otimização padrão: introduz inlining, unrolling, registro reassignment).
     - `O2 -s` (Otimizado + stripped: simula o cenário real de produção).
3. **Workflow de Validação (TDD Reverso)**
   - Escrever o `pattern_X.c`.
   - Definir manualmente o "Pseudo-C Esperado" (`pattern_X_expected.md`).
   - Rodar `doxreveng` no binário gerado.
   - O teste passa se a saída do Defaultier bater (semanticamente) com o esperado.
---
### 📋 Plano 2: Fase 6 — O Defaultier (Pseudo-C Pedagógico)
O Defaultier não é um decompilador completo de produção (como Ghidra) neste momento. É um **tradutor pedagógico de CFG para Pseudo-C**, focado em legibilidade e estrutura.
**Passo 6.1: Isolamento por Função (Já temos a base)**
- Usar `dom_extract_function` (implementado na Fase 5d) para extrair o sub-CFG de uma única função, filtrando arestas que escapam do intervalo `[first, first+count)`.
**Passo 6.2: Reconhecimento de Estruturas (CFG → AST simplificada)**
- **`if / else`**: Identificar um nó com 2 sucessores que convergem para um único "merge node" (nó de pós-dominação).
- **`while / loop`**: Identificar *back-edges* (arestas onde o destino domina a origem, já calculado pelo `dom_count_loops`). O nó de destino é o cabeçalho do `while`.
- **`switch`**: Identificar nós com >2 sucessores ou padrões de jump table (detectados na Fase 5b).
- **Sequência linear**: Blocos com 1 predecessor e 1 sucessor viram statements sequenciais.
**Passo 6.3: Emissão de Pseudo-C**
- Percorrer a AST simplificada com indentação.
- Usar nomes sintéticos para variáveis locais (`var_1`, `var_2`) e argumentos (`arg_1`).
- Preservar chamadas de função conhecidas (via Symbol Table da Fase 4).
- *Fallback seguro*: Se uma estrutura for muito complexa (ex: `goto` ou switch otimizado), emitir o bloco com um comentário `/* DEFAULTIER_FALLBACK: estrutura não reconhecida */` e usar `goto` rotulado, em vez de falhar.
**Passo 6.4: Integração com `mody_noaux`**
- O Defaultier poderá ser invocado via CLI: `doxreveng defaultier <exe> --func <nome_ou_va>`.
- A saída pode ser alimentada de volta no `doxoade mody patch --noaux` para documentar ou refatorar trechos específicos.
---
```

### ⚡ [Dionísio] `doxoade/tools/rev_eng/taskier_reveng.md`
- **Complexity:** 57 | **Status:** stable_md
- **Functions:** taskier.md — tasklist persistente do `doxreveng`, 0. Protocolo (leia antes de editar), <ID> — <título>, 1. Estado do projeto (snapshot), Épico H — Higiene (barato, desbloqueia build limpo), H1 — Caminho errado dos targets `degrau0`, H2 — Targets de padrão duplicados, H3 — Lixo de build no diretório de fontes, Épico B0 — Fallback honesto (BLOQUEADOR), B0 — `--structured` emite saída vazia quando a estrutura falha, B0b — `defaultier_run` mascara falhas de emissão, Épico B4 — Correção do modo goto, B4 — Iteração de `rpo` lê além da região inicializada, Épico B1 — Loops com exits múltiplos, B1a — Classificar blocos do loop (latch / exit / body), B1b — `STMT_BREAK` e `STMT_RETURN` com valor, B1c — Latch fora dos ramos, B1d — Regressão dos loops simples, Épico B2 — `for` canônico, B2a — Detectar o padrão init/cond/step

````markdown
# taskier.md — tasklist persistente do `doxreveng`
> Ledger de tarefas. **Persistente**: sobrevive a troca de sessão, de LLM e de máquina.
> `dirty.md` = como usar. `taskier.md` = o que falta e por quê.
> Regra de ouro: **nenhuma tarefa some sem DONE ou DROPPED com motivo.**
Última revisão: 2026-11-19
---
## 0. Protocolo (leia antes de editar)
- **ID estável.** `B1` é `B1` para sempre. Nunca renumere.
- **Status:** `TODO` · `DOING` · `DONE` · `BLOCKED` · `DROPPED`
- **Ao pegar uma tarefa:** mude para `DOING`, ponha data.
- **Ao fechar:** `DONE` + linha `evidência:` com comando e resultado observável.
- **Ao desistir:** `DROPPED` + linha `motivo:`. Não delete a entrada.
- **Ao descobrir bug novo:** crie ID novo no fim do épico, mesmo que pequeno.
- **Não confie em memória de sessão.** Se não está aqui, não existe.
Formato de entrada:
```
### <ID> — <título>
- status: TODO
- prio: P0|P1|P2
- deps: <IDs ou ->
- arquivos: <caminhos>
- hipótese: <o que se acredita e por quê>
- aceite: <critério verificável, com comando>
- evidência: <preencher ao fechar>
```
---
## 1. Estado do projeto (snapshot)
| Fase | Estado |
|------|--------|
| 1–5 (PE, disasm, CFG, functions, patterns, xref, dominators) | DONE |
| 6 — Defaultier goto | funciona, **mas ver B4** |
| 6 — Defaultier `--structured` | if/else OK; loops com exit múltiplo quebrados (B0/B1) |
| C — documentação | DONE (`diario.md`, `09_fase6_defaultier.md`, `dirty.md`) |
| D — `arg_N`/`local_N` | DONE (`varname.c`, com colchetes e espaço) |
| A — fixtures artificiais | 36/36 smoke tests; **diff semântico ainda não existe** (A2) |
| B — estrutura avançada | TODO (B0..B3) |
**Correção de crença registrada:** o `dirty.md` e o `09_fase6_defaultier.md` afirmam
"modo goto = 100% semanticamente correto". **Falso enquanto B4 estiver aberto.**
Atualizar os dois documentos quando B4 fechar.
---
## Épico H — Higiene (barato, desbloqueia build limpo)
### H1 — Caminho errado dos targets `degrau0`
- status: TODO
- prio: P1
- deps: -
- arquivos: `metalcraft.toml`
- hipótese: os targets `degrau0_O0_g` e `degrau0_O2_s` apontam para
  `tests/fixtures/degrau0.c`, mas o arquivo vive em `exp/fixtures/degrau0.c`.
  Todo `doxoade metal build` (sem `--target`) termina em falha por causa disso.
- aceite: `doxoade metal build` termina com ✔ no fim, sem "Nenhuma fonte para".
- nota: trocar `sources` **e** `output` para `exp/fixtures/`, senão os `.exe`
  vão para um diretório diferente do que os comandos do `dirty.md` usam.
### H2 — Targets de padrão duplicados
- status: TODO
- prio: P2
- deps: H1
- arquivos: `metalcraft.toml`
- hipótese: `pattern_if_*`, `pattern_while_*`, `pattern_for_*` aparecem duas vezes
  no TOML (o build log mostra cada um 2×). O segundo bloco é redundante.
- aceite: cada target aparece uma única vez no log de `metal build`.
### H3 — Lixo de build no diretório de fontes
- status: TODO
- prio: P2
- deps: -
- arquivos: `doxoade/tools/rev_eng/src/dominators.c.broken`
- hipótese: sobra de uma tentativa de patch. Confunde leitura e o `mk -t`.
- aceite: arquivo removido ou movido para um `attic/` fora de `src/`.
---
## Épico B0 — Fallback honesto (BLOQUEADOR)
### B0 — `--structured` emite saída vazia quando a estrutura falha
- status: TODO
- prio: **P0**
- deps: -
- arquivos: `src/defaultier.c`
- hipótese: `structure_build` retorna -1 se `n_unstructured > 0`;
  `defaultier_decompile_structured` retorna -1 **antes de imprimir**;
  `defaultier_run` ignora o retorno e conta como sucesso.
  Resultado: só os `#include`, exit code 0. Pior que o bug que tentou corrigir.
- observação: reproduzido em `parse_args --structured` após o patch de B1 parcial.
- aceite:
  - `%BIN% defaultier %FX% --func parse_args --structured` emite
    `/* DEFAULTIER_FALLBACK: <motivo> */` **seguido do corpo em goto**;
  - nenhuma função com `--structured` produz saída vazia;
  - modo goto sem a flag continua byte-idêntico ao atual.
- estratégia: em `defaultier_decompile_function`, tentar o estruturado com
  `err_buf` local; se falhar, imprimir o comentário e **cair no caminho goto**
  em vez de retornar. Seguro porque a emissão só começa depois de
  `structure_build` ter sucesso — não há output parcial a limpar.
### B0b — `defaultier_run` mascara falhas de emissão
- status: TODO
- prio: P1
- deps: B0
- arquivos: `src/defaultier.c`
- hipótese: o retorno de `defaultier_decompile_function` é descartado;
  `decompiled++` acontece mesmo se nada foi escrito. Erro silencioso.
- aceite: se a emissão falhar, `err_buf` preenchido e função não contada;
  se todas falharem, `defaultier_run` retorna -1.
---
## Épico B4 — Correção do modo goto
### B4 — Iteração de `rpo` lê além da região inicializada
- status: TODO
- prio: **P0**
- deps: -
- arquivos: `src/defaultier.c` (fix mínimo), `include/dominators.h` + `src/dominators.c` (fix próprio)
- hipótese: `dom_compute` aloca `rpo` com `nblocks` entradas, mas
  `dfs_postorder` preenche só `count` (os alcançáveis). O resto é lixo de malloc.
  `defaultier_decompile_function` itera `r < dt->nblocks` e às vezes o lixo é um
  índice válido e alcançável → **bloco arbitrário reemitido**.
  Explica `_matherr` com `block_0` 6× e `main`/`__main` com `block_0` repetido no fim.
- aceite:
  - `%BIN% defaultier %FX% --func _matherr` emite cada `block_N` no máximo 1×;
  - idem para `main`, `__main`, `_gnu_exception_handler`;
  - varredura: defaultier em todas as funções do `degrau0_O0_g.exe` sem
    nenhum par `(função, block_N)` repetido.
- fix mínimo: contar alcançáveis (`nr`) e iterar `r < nr`.
- fix próprio: adicionar `rpo_count` ao `DominatorTree`, setar em `dom_compute`,
  usar em todos os consumidores (`defaultier.c`, `structure.c`, `dom_print_text`).
- nota: `structure.c::structure_build` e `find_join` também varrem `dt->rpo`
  até `nblocks` — mesmo defeito, corrigir junto.
---
## Épico B1 — Loops com exits múltiplos
### B1a — Classificar blocos do loop (latch / exit / body)
- status: TODO
- prio: P1
- deps: B0, B4
- arquivos: `src/structure.c`
- hipótese: o estruturador não distingue *merge interno* de *saída do loop*.
  Conjunto do loop = reachability reversa a partir do latch sem cruzar o header.
  Quem tem sucessor fora desse conjunto é exit.
- mapa de referência (`parse_args`, `degrau0_O0_g.exe`):
  | bloco | VA | papel |
  |---|---|---|
  | 9 | 0x14000144e | header (`cmp i, argc` / `jl`) |
  | 8 | 0x14000144a | latch (`add [rbp-4],1`, back-edge) |
  | 7 | 0x140001443 | exit early (`eax=-1` → epílogo) |
  | 10 | 0x140001456 | exit normal (`eax=0`) |
- aceite: função de classificação retorna o papel correto para os 4 blocos acima
  (verificável via `DOXREVENG_DEBUG` ou dump temporário).
### B1b — `STMT_BREAK` e `STMT_RETURN` com valor
- status: TODO
- prio: P1
- deps: B1a
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: exit cujo alvo é o pós-loop → `break;`.
  Exit que alcança o epílogo → `return <imm>;`, com `imm` extraído do
  `mov eax, <imm>` que precede o `jmp` do epílogo.
- aceite: `parse_args --structured` emite `return -1;` dentro do loop e
  `return 0;` **fora** dele; nenhum `return` espúrio no corpo.
- risco: `return 0;` hardcoded no emitter atual — remover o hardcode só
  quando o `imm` for confiável; até então emitir `return /* ? */ 0;`.
### B1c — Latch fora dos ramos
- status: TODO
- prio: P1
- deps: B1a, B1b
- arquivos: `src/structure.c`
- hipótese: o latch é emitido como último statement do corpo, nunca dentro
  de um `else`. Hoje `block_8` cai dentro do `else` do primeiro `if`.
- aceite: em `parse_args --structured`, `add [local_i], 1` aparece no fim
  do corpo do loop, no mesmo nível dos `if`, não aninhado.
### B1d — Regressão dos loops simples
- status: TODO
- prio: P1
- deps: B1c
- arquivos: `exp/fixtures/patterns/validate_patterns.py`
- hipótese: mexer em loop quebra `loop_simple` / `loop_do_while` / `for_canonical`.
- aceite: os 4 padrões × 3 otimizações continuam passando, e
  `--structured` não regride nos que já funcionavam.
---
## Épico B2 — `for` canônico
### B2a — Detectar o padrão init/cond/step
- status: TODO
- prio: P2
- deps: B1c
- arquivos: `src/structure.c`
- hipótese: `for` canônico = bloco init com pred único antes do header +
  latch que faz `inc`/`add`/`dec` na **mesma local** que a condição compara.
  A heurística atual ("último bloco tem inc/add") é frouxa: pega `sum += n`
  como se fosse incremento de contador.
- aceite: `for_canonical` e `for_nested` detectados; `loop_simple`
  (que também tem `add`) **não** é marcado como for.
- nota: o campo `loop.is_for` já existe no header; hoje é preenchido pela
  heurística frouxa e só gera um comentário. Substituir a heurística, não o campo.
### B2b — Emitir `for (init; cond; step)`
- status: TODO
- prio: P2
- deps: B2a, D2
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: com init/step identificados, emitir `STMT_FOR` e remover init do
  prólogo e step do corpo.
- aceite: `for_canonical --structured` emite um `for` de uma linha com
  os três componentes, e o corpo sem o incremento duplicado.
---
## Épico B3 — `switch` via jump table
### B3a — Detector de jump table do MinGW
- status: TODO
- prio: P2
- deps: -
- arquivos: `src/patterns.c`
- hipótese: `switch_cb` procura `*4`/`*8` no operando do **jmp**. O MinGW -O2 emite
  `lea rdx,[rip+X]` / `movsxd rax,[rdx+rax*4]` / `add rax,rdx` / `jmp rax` —
  o `jmp` não tem escala, então o padrão passa invisível.
  Prova: `_matherr` e `_gnu_exception_handler` no `degrau0_O0_g.exe`.
- aceite: `doctor` no `pattern_switch_O2.exe` reporta `switch>=1`;
  `_matherr` ganha `FUNC_FLAG_SWITCH`.
- estratégia: reconhecer a tripla `movsxd`+`add`+`jmp reg` (e a variante
  `mov eax,[table+idx*4]`), não só o `jmp`.
### B3b — Acesso a `.rdata` no estruturador
- status: TODO
- prio: P2
- deps: B3a
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: `structure_build` não recebe `FileReader` nem `PreIR`, logo não
  consegue ler os offsets da tabela. Sem isso não há `case` possível.
- aceite: existe caminho de dados (assinatura estendida ou `SwitchInfo`
  pré-computado em `patterns.c`) que entrega os VAs-alvo dos casos.
- decisão pendente: pré-computar em `patterns.c` (mantém `structure.c` puro)
  **vs** passar `fr`+`ir` (mais direto, acopla). Preferir pré-computar.
### B3c — Emitir `switch` / `case` / `default`
- status: TODO
- prio: P2
- deps: B3b, B1b
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: com os alvos, cada caso é um branch cujo `break` vem do
  reconhecimento de exit (B1b). Fallthrough = caso sem `break`.
- aceite: `switch_dense -O2 --structured` emite `switch` com 5 casos + default;
  `switch_fallthrough` preserva a queda entre casos.
- limite aceito: em `-O0` o GCC não gera tabela; continuar emitindo cascata
  de `if/else` (fiel ao binário). Não "inventar" switch a partir do fonte.
---
## Épico A — Validação (dívida da etapa A)
### A2 — Os testes são smoke test, não diff semântico
- status: TODO
- prio: P1
- deps: B0
- arquivos: `exp/fixtures/patterns/validate_patterns.py`, `*_expected.c`
- hipótese: o script só verifica "decompilou e tem o nome da função".
  Os `*_expected.c` **não são lidos por nada**. Um output semanticamente
  errado passa verde. Os 36/36 medem "não crashou", não "está certo".
- aceite: o script compara estrutura observada vs esperada (contagem de
  if/while/for, ordem dos blocos, alvos de salto) e falha em divergência.
- nota: ser explícito no relatório sobre o que é smoke e o que é semântico.
### A3 — Validação de stripped é vazia
- status: TODO
- prio: P2
- deps: A2
- arquivos: `exp/fixtures/patterns/validate_patterns.py`
- hipótese: em `_O2_s` o script roda sem `--func`, decompila ~9.400 linhas
  (binário inteiro, incluindo CRT) e aceita. Não valida a função alvo.
  Três "testes" diferentes fazem exatamente a mesma coisa.
- aceite: localizar a função por VA (`.exe` não-stripped irmão) ou por
  assinatura de prólogo, e validar só ela. Ou marcar como `SMOKE` explícito
  e não contar como teste de padrão.
### A4 — Gabaritos desatualizados
- status: TODO
- prio: P2
- deps: D1, A2
- arquivos: `exp/fixtures/patterns/pattern_*_expected.c`
- hipótese: os gabaritos ainda usam `[rbp + 0x10]`; o output agora usa `[arg_0]`.
  Alguns têm placeholders como `local_X` / `block_case0` que não existem no output.
- aceite: gabaritos no formato real do emitter, ou formato canônico
  normalizado com regra documentada.
---
## Épico D — Legibilidade
### D1 — Renomeação `arg_N` / `local_N`
- status: DONE
- prio: P1
- deps: -
- arquivos: `include/varname.h`, `src/varname.c`, `src/defaultier.c`, `metalcraft.toml`
- evidência: `defaultier --func process` emite
  `mov dword ptr [arg_0], ecx`, `mov qword ptr [local_0], rax`.
  Fundição OK em 42.578s.
- nota: locals numerados por ordem de primeira aparição, escopo por função.
  Não renomeia `[rip+..]`, `[rax+..]`, `[rbp+rax*8]`, `[rsp+..]`.
### D2 — Renomeação nas condições do modo estruturado
- status: TODO
- prio: P2
- deps: D1
- arquivos: `src/structure.c` (`format_cond`)
- hipótese: `format_cond` usa `cmp->op_str` cru; o modo goto passa pelo
  `varname`, o estruturado não. Saídas inconsistentes para a mesma instrução.
- aceite: `if (dword ptr [arg_0] == 2)` no structured, igual ao goto.
- estratégia: ou `format_cond` recebe `VarNameMap`, ou o `varname` é aplicado
  na saída de `format_cond` no emitter.
### D3 — `return 0;` hardcoded
- status: TODO
- prio: P2
- deps: B1b
- arquivos: `src/defaultier.c`
- hipótese: todo `STMT_RETURN` emite `return 0;` independente de `eax`.
  `parse_args` retorna -1 e o output diz 0. Mentira ativa.
- aceite: valor vem do `mov eax, imm` do bloco, ou sai marcado como desconhecido.
- nota: absorvido por B1b; manter ID para rastreabilidade.
---
## Épico F — CLI / ergonomia
### F1 — `--raw` é flag morta
- status: TODO
- prio: P2
- deps: B0
- arquivos: `include/defaultier.h`, `src/main.c`, `src/defaultier.c`
- hipótese: `raw_fallback` existe no struct e nunca é lido; `--raw` não é
  parseado. Com B0 o fallback vira automático, então `--raw` pode significar
  "forçar goto mesmo com --structured".
- aceite: flag documentada e com efeito observável, ou removida do header.
### F2 — `doxoade`/`doxreveng` sem args dereferencia `argv[1]`
- status: TODO
- prio: P1
- deps: -
- arquivos: `src/main.c`
- hipótese: o guard `if (argc < 2) { print_usage; return 1; }` foi removido
  num patch; `strcmp(argv[1], ...)` com `argc==1` é UB.
- aceite: `doxreveng.exe` sem argumentos imprime usage e sai 1, sem crash.
### F3 — `print_usage` não menciona os comandos novos
- status: TODO
- prio: P2
- deps: F2
- arquivos: `src/main.c`
- hipótese: usage lista 5 comandos; existem `xref`, `dominators`, `defaultier`.
  Há um `prog` extra no `fprintf` sem formato correspondente.
- aceite: usage completo, contagem de `prog` batendo com os `%s`.
### F4 — Atalho `default`
- status: TODO
- prio: P2
- deps: -
- arquivos: `src/main.c`
- hipótese: `09_estrategia_artificial.md` promete `doxreveng default <exe>`.
- aceite: `default` aceito como sinônimo de `defaultier`.
---
## 2. Fila de execução (ordem acordada)
```
H1 → B0 → B0b → B4 → B1a → B1b → B1c → B1d → A2 → B2a → B2b → B3a → B3b → B3c
                                                                        ↘ D2/F*
```
Regra: **não pular B0/B4.** Eles são pré-condição de observar qualquer outra coisa.
---
## 3. Log
| Data | ID | Evento |
|------|----|--------|
| 2026-11-19 | C | diario + 09_fase6 escritos |
| 2026-11-19 | D1 | varname integrado; `[arg_0]`/`[local_0]` no output |
| 2026-11-19 | A | 12 fixtures compilando; 36/36 smoke; `noinline` resolveu -O2 |
| 2026-11-19 | B1 | patch parcial aplicado → regressão: structured vazio (abriu B0) |
| 2026-11-19 | B4 | causa raiz dos blocos duplicados identificada: `rpo` além de `count` |
| 2026-11-19 | — | taskier.md criado |
---
## 4. Referência cruzada
- `dirty.md` — comandos que funcionam hoje
- `09_estrategia_artificial.md` — estratégia de fixtures
- `studys/rev_eng/00_plano.md` — fases
- `studys/rev_eng/09_fase6_defaultier.md` — resultados da Fase 6
- `reveng_llm.xml` — glossário de deuses / snapshot da codebase
### B0 — `--structured` emite saída vazia quando a estrutura falha
- status: **DONE** (2026-11-19)
- evidência: `%BIN% defaultier %FX% --func parse_args --structured` agora emite
  `/* DEFAULTIER_FALLBACK: unstructured: loop exit em block_11 */` seguido do
  corpo goto completo. Exit code 0, output legível.
### B4 — Iteração de `rpo` lê além da região inicializada
- status: **DONE** (2026-11-19)
- evidência: `%BIN% defaultier %FX% --func _matherr` emite `block_0` apenas 1×
  (antes 6×). `%BIN% defaultier %FX% --func main` sem blocos duplicados.
  Varredura completa do `degrau0_O0_g.exe` sem repetições.
### B1b — `STMT_BREAK` e `STMT_RETURN` com valor
- status: TODO (ADIADO)
- prio: P1
- deps: B1a
- motivo do adiamento: B2 (for canônico) é mais cosmético e menos arriscado.
  B1b exige reestruturar o body do loop, o que pode quebrar loops simples.
  Voltar ao B1b depois que B2/B3 estiverem estáveis.
### B2a — Heurística melhorada para for canônico
- status: **DONE** (2026-11-19)
- evidência: `for_canonical --structured` mostra `/* for-like pattern */`;
  `loop_simple --structured` não mostra o comentário.
### B5 — Snippets baseados no snapshot XML ficam desatualizados
- status: TODO
- prio: P1
- arquivos: reveng_llm.xml (fonte), processo de patch
- hipótese: o `reveng_llm.xml` é de 2026-11-18 e não contém `varname.h`,
  `STMT_FOR`, nem as assinaturas com `VarNameMap`. Todo snippet derivado
  dele erra a assinatura. Aconteceu 2× (emit_expr_range e emit_stmt_chain).
- aceite: ou regenerar o XML (`doxoade intelligence ... -g -o reveng`) antes
  de pedir patch, ou sempre ler o arquivo real antes de escrever o hunk.
- nota: o `doxoade diff <arquivo>` é o verificador barato — se vier
  "nenhuma diferença", o patch não foi aplicado, não insistir no diagnóstico.
---
## Descobertas do Ciclo Iterativo (2026-11-19)
### Bugs encontrados em binários reais
- **P1**: `jcc_op` incompleto — falta `jns`, `js`, `jge`, `jne` (em alguns contextos)
- **P2**: `format_cond` pega `call` como condição — bug grave
- **P3**: `functions_build` identifica dados como código (where32.exe)
- **P4**: Volume de output — precisa de filtro/paginação
### Validações
- ✅ B2b.1 (`for` canônico) funcionando em produção
- ✅ B0 (fallback honesto) funcionando em todos os binários
- ✅ Binários stripped com nomes sintéticos
- ✅ Estratégia de ciclos iterativos validada
### P1 — JCC de flag vs JCC de comparação (reaberto e corrigido)
- status: DOING
- hipótese revisada: não era tabela incompleta. `js/jns/jo/jno/jp/jnp/jc/jnc`
  não comparam dois operandos; testam um flag setado por call/alu/test/cmp.
  Precisam de SUJEITO (eax no caso de call), não de operador binário.
- aceite: nenhum `if`/`while` emite operador sem operando; nenhum `0 /* jns */`;
  artificiais sem regressão.
- lição: completar tabela sem separar as categorias gerou 2 bugs derivados
  (`eax >= 0 0` e `>= 0`). Classificar antes de tabular.
---  
### P1 — JCC de flag vs JCC de comparação
- status: **DONE** (2026-11-19)
- evidência: `hostname.exe --func 0x140001008 --structured` emite
  `if (eax >= 0)` em vez de `if (>= 0)` ou `if (0 /* jns sem flag-setter */)`.
- nota: `call` agora é reconhecido como flag-setter (retorna em `eax`).
  `test`/`cmp` extraem o primeiro operando como sujeito.
### P2 — `call` interpretado como condição
- status: **DONE** (2026-11-19)
- evidência: não há mais `while (0 /* call */)` em nenhum binário testado.
  O `format_cond` valida que existe `cmp`/`test` antes de emitir condição relacional.
---
### P1 — JCC de flag vs JCC de comparação
- status: **DONE** (2026-11-23)
- evidência: `hostname.exe --func 0x140001008 --structured` emite `if (eax >= 0)`.
  `test eax, eax` antes de `jns` é reconhecido como flag-setter.
### P2 — `call` interpretado como condição
- status: **DONE** (2026-11-23)
- evidência: não há mais `while (0 /* call */)`. `format_cond` valida flag-setter.
### B3a — Detector real de jump table
- status: **DONE** (2026-11-23)
- evidência: `pattern_switch_O2.exe` reporta `switch=3` (antes `switch=0`).
  Heurística: "jmp indireto + acesso com escala (*4/*8)".
````

### ⚡ [Poseidon] `fix_versions.py`
- **Complexity:** 0 | **Status:** stable

```python
from pathlib import Path
fp = Path("doxoade/commands/moddify_sys/mody_patch.py")
content = fp.read_text(encoding="utf-8")
content = content.replace(
    "Mody Patch Engine v6.2 — Motor de Cirurgia Atômica de Diff (Ma'at & Sotéria).",
    "Mody Patch Engine v6.5.1 — Motor de Cirurgia Atômica de Diff (Ma'at & Sotéria).",
)
content = content.replace(
    "🩹 [MODY PATCH v6.4.2] Cirurgia Atômica de Diff",
    "🩹 [MODY PATCH v6.5.1] Cirurgia Atômica de Diff",
)
fp.write_text(content, encoding="utf-8")
print("OK — versões atualizadas para v6.5.1")
```

### ⚡ [Hades] `intelligence.toml`
- **Complexity:** 1 | **Status:** stable_toml
- **Functions:** ignore

```toml
# intelligence.toml - Configuração de Blacklist do Motor Nexus
# intelligence.toml - Configuração de Blacklist do Motor Nexus
#
# essential_files: whitelist de arquivos que NUNCA devem ser ignorados pelo
# `doxoade intelligence`, mesmo se baterem em regras de `ignore` ou `.gitignore`.
# Suporta wildcards no nome do arquivo (ex: "requirements*.txt", "*.dox").
# Defaults: pyproject.toml, metalcraft.toml, intelligence.toml, Makefile,
# CMakeLists.txt, requirements*.txt, setup.py, Dockerfile, .env.example,
# README*, LICENSE*, *.dox
#
# essential_files = ["meu_arquivo_critico.xyz"]
# intelligence.toml - Configuração de Blacklist do Motor Nexus
#
# essential_files: whitelist de arquivos que NUNCA devem ser ignorados pelo
# `doxoade intelligence`, mesmo se baterem em regras de `ignore` ou `.gitignore`.
# Suporta wildcards no nome do arquivo (ex: "requirements*.txt", "*.dox").
# Defaults: pyproject.toml, metalcraft.toml, intelligence.toml, Makefile,
# CMakeLists.txt, requirements*.txt, setup.py, Dockerfile, .env.example,
# README*, LICENSE*, *.dox
#
# essential_files = ["meu_arquivo_critico.xyz"]
#
ignore = [
    # === PASTAS ===
    "*./experiments/",
    "*/.doxoade/",
    "*/__pycache__/",
    ".doxoade/",
    ".git/",
    ".pytest_cache/",
    "__pycache__/",
    "build/",
    "build_soteria_test/",
    "Canone_Test/",
    "commands_test/",
    "dist/",
    "dox_lab/",
    "*.egg-info/",
    "doxoade/diagnostic/",
    "doxoade/tools/benzaiten_gui/native/include/webview/",
    "doxoade/tools/benzaiten_gui/native/include/webview2/",
    "nppBackup/",
    "pytest_temp_dir/",
    "recovery_zone/",
    "regression_tests/",
    "tests/",
    "tmp/",
    "venv/",
    "Vers/",
    "w64devkit/",
    # === EXTENSÕES DE BUILD/SCRIPT/BINÁRIAS/NATIVAS ===
    "*.specpython",
    "*.bat",
    "*.sh",
    "*.pyd",
    "*.txt",
    "*.json",
    "*.jsonl",
    "*.hh",
    "*.dll",
    "*.exe",
    "*.bin",
    "*.o",
    # === EXTENSÕES DE BACKUP/LIXO ===
    "*.bkp",
    "*.old",
    "*.bak",
    "*.tmp",
    "*.temp",
    "*.log",
    "*.cache",
    "*.nxa",
    "*.conf",
    "*.ini",
    "*.whitelist_backup",
    "*.hbc5_backup",
    "*.final_backup",
    "*.tag",
    "*.xml",
    "*.ini",
    # ___ DATABASE _________
    "data/",
    "*.db-journal",
    "*.sqlite",
    "*.sqlite3",
    "*.sqlite-shm",
    "*.sqlite-wal",
    "*.sqlite-journal",
    "*.db",
    "*.db-shm",
    "*.db-wal",
    # ___ RELATÓRIOS _________
    "chief_dossier_*.xml",
    "*_dossier_*.xml",
    # ___ IA ___
    "*.safetensors",
    "*.pt",
    "*.jinja",
    "*.pth",
]
# "*.",
# ""/,
```
