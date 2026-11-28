#!/usr/bin/env python3
"""
Doxoade RevEng Diagnostic Module (Thoth / Anúbis + RFC Engine) v4.0
Auditoria estática e correlação simbólica de código C para produção.
Detecta:
- Redefinições e inversão de ordem de funções
- Conflitos de assinatura entre headers (.h) e implementações (.c)
- Erros de balanceamento de chaves e sintaxe do compilador
"""

import os
import re
import sys
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

LIBC_BUILTINS: Set[str] = {
    "printf", "fprintf", "sprintf", "snprintf", "vprintf", "vfprintf", "vsprintf",
    "vsnprintf", "fputc", "fputs", "fgetc", "fgets", "putchar", "puts", "getchar",
    "fopen", "fclose", "fread", "fwrite", "fseek", "ftell", "rewind", "fflush",
    "sscanf", "scanf", "fscanf", "perror", "remove", "rename", "feof", "ferror",
    "malloc", "calloc", "realloc", "free", "abort", "exit", "atoi", "atol", "atoll",
    "strtol", "strtoll", "strtoul", "strtoull", "qsort", "bsearch", "rand", "srand",
    "getenv", "system", "abs", "labs", "memcpy", "memmove", "memset", "memcmp", "memchr",
    "strcpy", "strncpy", "strcat", "strncat", "strcmp", "strncmp", "strchr", "strrchr",
    "strstr", "strlen", "strdup", "strndup", "strtok", "strspn", "strcspn", "strpbrk",
    "isdigit", "isalpha", "isspace", "isalnum", "isxdigit", "isupper", "islower",
    "toupper", "tolower",
}

CONTROL_KEYWORDS: Set[str] = {
    "if", "else", "for", "while", "do", "switch", "case", "default",
    "return", "goto", "break", "continue", "sizeof", "typedef", "struct", "enum"
}


def load_project_headers(include_dir: Path) -> Tuple[Set[str], Dict[str, str]]:
    header_symbols: Set[str] = set()
    header_signatures: Dict[str, str] = {}
    if not include_dir or not include_dir.is_dir():
        return header_symbols, header_signatures

    for h_file in include_dir.glob("*.h"):
        try:
            content = h_file.read_text(encoding="utf-8", errors="replace")
            clean = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
            clean = re.sub(r'//.*', '', clean)
            for m in re.finditer(r'([a-zA-Z0-9_ *]+?)\s+\b([a-zA-Z0-9_]+)\s*\(([^;)]*)\)\s*;', clean):
                fn = m.group(2)
                args = m.group(3).strip()
                if fn not in CONTROL_KEYWORDS and fn not in LIBC_BUILTINS:
                    header_symbols.add(fn)
                    param_count = len([a for a in args.split(',') if a.strip()]) if args and args != "void" else 0
                    header_signatures[fn] = f"{param_count} params"
        except Exception:
            pass

    return header_symbols, header_signatures


class CSourceAuditor:
    def __init__(self, include_dir: Optional[Path] = None):
        self.include_dir = include_dir
        self.header_symbols, self.header_signatures = load_project_headers(include_dir) if include_dir else (set(), {})

    def audit_file(self, file_path: str) -> Dict:
        path = Path(file_path)
        if not path.exists():
            return {"error": f"Arquivo não encontrado: {file_path}"}

        code = path.read_text(encoding="utf-8", errors="replace")
        lines = code.splitlines()

        prototypes: Dict[str, int] = {}
        definitions: Dict[str, List[int]] = {}
        def_param_counts: Dict[str, int] = {}
        all_local_functions: Set[str] = set()

        for i, line in enumerate(lines):
            if not line or line[0].isspace() or line.startswith(("//", "/*", "*", "#")):
                continue

            clean = line.strip()
            if "(" not in clean or ")" not in clean:
                continue

            pre_paren = clean[:clean.find("(")].strip()
            parts = pre_paren.split()
            if not parts or parts[0] in CONTROL_KEYWORDS:
                continue

            candidate_name = parts[-1].lstrip("*")
            if not candidate_name.isidentifier() or candidate_name in CONTROL_KEYWORDS or candidate_name in LIBC_BUILTINS:
                continue

            if clean.endswith(";"):
                prototypes.setdefault(candidate_name, i + 1)
                all_local_functions.add(candidate_name)
            else:
                has_brace = "{" in clean
                if not has_brace:
                    for j in range(i + 1, min(i + 4, len(lines))):
                        n_clean = lines[j].strip()
                        if n_clean.startswith("{"):
                            has_brace = True
                            break
                        elif n_clean and not n_clean.startswith("//"):
                            break

                if has_brace:
                    definitions.setdefault(candidate_name, []).append(i + 1)
                    all_local_functions.add(candidate_name)
                    args_text = clean[clean.find("(") + 1 : clean.rfind(")")]
                    params = [a for a in args_text.split(",") if a.strip()] if args_text and args_text != "void" else []
                    def_param_counts[candidate_name] = len(params)

        duplicates = {name: lns for name, lns in definitions.items() if len(lns) > 1}

        # Conflitos de assinatura com headers
        header_conflicts: List[Dict] = []
        for fn_name, param_count in def_param_counts.items():
            if fn_name in self.header_signatures:
                h_expected = self.header_signatures[fn_name]
                c_actual = f"{param_count} params"
                if h_expected != c_actual:
                    header_conflicts.append({
                        "function": fn_name,
                        "line": definitions[fn_name][0],
                        "header_spec": h_expected,
                        "source_spec": c_actual
                    })

        # Chamadas prematuras
        premature_calls: List[Dict] = []
        call_regex = re.compile(r'\b(?P<fn>[a-zA-Z0-9_]+)\s*\(')
        def_starts = sorted([(lns[0], fn) for fn, lns in definitions.items()])

        for idx, (start_line, fn_name) in enumerate(def_starts):
            end_line = def_starts[idx + 1][0] if idx + 1 < len(def_starts) else len(lines)
            for line_idx in range(start_line - 1, end_line):
                cur_line = lines[line_idx].strip()
                if cur_line.startswith(("//", "/*")):
                    continue

                for match in call_regex.finditer(cur_line):
                    called_fn = match.group("fn")
                    if called_fn in CONTROL_KEYWORDS or called_fn in LIBC_BUILTINS or called_fn in self.header_symbols:
                        continue
                    if called_fn in all_local_functions and called_fn != fn_name:
                        proto_line = prototypes.get(called_fn, float("inf"))
                        first_def_line = definitions.get(called_fn, [float("inf")])[0]
                        earliest_seen = min(proto_line, first_def_line)
                        call_line_no = line_idx + 1
                        if call_line_no < earliest_seen:
                            premature_calls.append({
                                "caller_fn": fn_name,
                                "caller_line": start_line,
                                "called_fn": called_fn,
                                "called_at_line": call_line_no,
                                "target_declared_at": earliest_seen if earliest_seen != float("inf") else None
                            })

        return {
            "file": str(path),
            "total_lines": len(lines),
            "definitions": definitions,
            "duplicates": duplicates,
            "premature_calls": premature_calls,
            "header_conflicts": header_conflicts
        }


def run_doxoade_check(target_path: str) -> List[Dict]:
    incidents = []
    try:
        cmd = ["doxoade", "check", "-a", "-fp", target_path]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        output = res.stdout + res.stderr
        line_re = re.compile(r'■\s+\[\s+L-(?P<line>\d+)\s+\]\s+(?P<cat>[A-Z_-]+)\s+:\s+(?:\[gcc\]\s+)?(?P<msg>.+)')
        for l in output.splitlines():
            m = line_re.search(l)
            if m:
                cat = m.group("cat").strip()
                # Ignora alertas cosméticos de COMPLEXITY na triagem de compilação
                if cat == "COMPLEXITY":
                    continue
                incidents.append({
                    "line": int(m.group("line")),
                    "category": cat,
                    "message": m.group("msg").strip()
                })
    except Exception:
        pass
    return incidents


def correlate_incidents(audit: Dict, incidents: List[Dict]) -> List[Dict]:
    insights = []
    duplicates = audit.get("duplicates", {})
    premature_calls = audit.get("premature_calls", [])
    header_conflicts = audit.get("header_conflicts", [])

    # 1. Erros de Sintaxe / Chaves do Compilador
    syntax_errors = [
        inc for inc in incidents
        if any(err in inc["message"] for err in (
            "case label not within a switch",
            "break statement not within",
            "expected '}'",
            "expected ';'",
            "syntax error"
        ))
    ]
    for se in syntax_errors:
        insights.append({
            "type": "ERRO_DE_SINTAXE_OU_CHAVES",
            "severity": "CRÍTICA",
            "title": f"Erro de Estrutura de Chaves / Sintaxe na linha {se['line']}",
            "lines": [se["line"]],
            "cascades": [],
            "explanation": f"Na linha {se['line']}: {se['message']}.\nProvável fechamento indevido ou falta de chave '}}' antes desta instrução.",
            "remedy": "Verifique o fechamento de blocos '{' e '}' no comando imediatamente anterior a esta linha."
        })

    # 2. Conflito entre Header (.h) e Implementação (.c)
    for conf in header_conflicts:
        insights.append({
            "type": "HEADER_SIGNATURE_MISMATCH",
            "severity": "CRÍTICA",
            "title": f"Divergência de assinatura com o header: '{conf['function']}'",
            "lines": [conf["line"]],
            "cascades": [],
            "explanation": (
                f"A função '{conf['function']}' na linha {conf['line']} foi implementada com {conf['source_spec']},\n"
                f"mas o arquivo .h correspondente em include/ a declara com {conf['header_spec']}."
            ),
            "remedy": f"Atualize a declaração de '{conf['function']}' no arquivo .h para corresponder à implementação."
        })

    # 3. Funções Duplicadas
    for fn, lines in duplicates.items():
        insights.append({
            "type": "REDEFINICAO_DE_FUNCAO",
            "severity": "CRÍTICA",
            "title": f"Função duplicada: '{fn}'",
            "lines": lines,
            "cascades": [],
            "explanation": f"A função '{fn}' foi implementada mais de uma vez (linhas {', '.join(map(str, lines))}).",
            "remedy": f"Mantenha apenas uma única implementação de '{fn}'."
        })

    # 4. Chamadas Prematuras
    implicit_decls: Dict[str, List[int]] = {}
    for inc in incidents:
        m = re.search(r"implicit declaration of function ['`]([^'`]+)['`]", inc["message"])
        if m:
            implicit_decls.setdefault(m.group(1), []).append(inc["line"])

    detected_premature = set([c["called_fn"] for c in premature_calls] + list(implicit_decls.keys()))
    if detected_premature:
        lines_affected = []
        for c in premature_calls:
            lines_affected.extend([c["caller_line"], c["called_at_line"]])
        for lns in implicit_decls.values():
            lines_affected.extend(lns)
        lines_affected = sorted(list(dict.fromkeys(lines_affected)))

        gcc_cascades = [
            inc for inc in incidents
            if any(f"'{fn}'" in inc["message"] for fn in detected_premature)
            or "makes pointer from integer" in inc["message"]
        ]

        caller_name = premature_calls[0]["caller_fn"] if premature_calls else "função local"
        caller_line = premature_calls[0]["caller_line"] if premature_calls else lines_affected[0]

        insights.append({
            "type": "ORDEM_DE_DECLARACAO_INVERTIDA",
            "severity": "CRÍTICA",
            "title": f"Função '{caller_name}' (l. {caller_line}) definida antes de suas dependências",
            "lines": lines_affected,
            "cascades": gcc_cascades,
            "explanation": f"A função '{caller_name}' chama funções locais que não foram declaradas antes:\n  ↳ {', '.join(sorted(detected_premature))}",
            "remedy": "Mova a implementação para DEPOIS das funções dependentes ou declare os protótipos 'static' no topo."
        })

    # 5. Mismatch de Ponteiro
    ptr_mismatches = [
        inc for inc in incidents 
        if "makes pointer from integer without a cast" in inc["message"]
        and "returning" not in inc["message"]
        and "initialization" not in inc["message"]
    ]
    for m in ptr_mismatches:
        insights.append({
            "type": "ARGUMENTO_TIPO_INCORRETO",
            "severity": "ALTA",
            "title": f"Incompatibilidade de Tipo (Argumento na chamada de função)",
            "lines": [m["line"]],
            "cascades": [],
            "explanation": f"Na linha {m['line']}: {m['message']}.",
            "remedy": "Verifique a assinatura da função. Passe '&variavel' caso o parâmetro espere um ponteiro."
        })

    return insights


def format_single_report(audit: Dict, insights: List[Dict], incidents_count: int):
    print("=" * 72)
    print("🔍 DOXOADE DIAGNOSTIC ENGINE — ANÁLISE DE FUNDIÇÃO (THOTH / ANÚBIS)")
    print("=" * 72)
    print(f"  Arquivo   : {audit.get('file')}")
    print(f"  Linhas    : {audit.get('total_lines')}")
    print(f"  Funções   : {len(audit.get('definitions', {}))}")
    if incidents_count > 0:
        print(f"  Alertas compilador (check): {incidents_count}")

    if audit.get("duplicates"):
        print("\n[!] FUNÇÕES DUPLICADAS DETECTADAS:")
        for fn, lines in audit["duplicates"].items():
            print(f"  ❌ '{fn}': linhas {', '.join(map(str, lines))}")

    if insights:
        print("\n[!] CAUSAS-RAIZ IDENTIFICADAS:")
        for idx, item in enumerate(insights, 1):
            print(f"\n--- [Causa #{idx}: {item['title']}] ({item['severity']}) ---")
            print(f"  Linhas afetadas: {', '.join(map(str, item['lines']))}")
            print(f"  Diagnóstico    :\n  {item['explanation']}")
            if item.get("cascades"):
                print("\n  Efeitos colaterais em cascata no compilador:")
                for c in item["cascades"][:6]:
                    print(f"    ↳ L-{c['line']}: {c['message']}")
                if len(item["cascades"]) > 6:
                    print(f"    ↳ ... e mais {len(item['cascades']) - 6} incidentes.")
            print(f"\n  💡 Ação Recomendada:\n  {item['remedy']}")
    else:
        print("\n✔ Nenhuma anomalia estrutural detectada.")

    print("\n" + "=" * 72)


def diagnose_auto(base_dir: str = "doxoade/tools/rev_eng/src"):
    print("=" * 72)
    print("🔍 DOXOADE DIAGNOSTIC ENGINE — VARREDURA GLOBAL (--auto)")
    print("=" * 72)
    src_path = Path(base_dir)
    inc_path = src_path.parent / "include"

    if not src_path.exists():
        print(f"[ER] Diretório base não encontrado: {base_dir}")
        return

    c_files = sorted(list(src_path.glob("*.c")))
    print(f"Varrendo {len(c_files)} arquivos C em '{base_dir}'...\n")

    auditor = CSourceAuditor(include_dir=inc_path)
    results = []
    broken_files = []

    for f in c_files:
        audit = auditor.audit_file(str(f))
        incidents = run_doxoade_check(str(f)) if (audit.get("header_conflicts") or f.name in ("structure.c", "defaultier.c")) else []
        # Falhas críticas reais (descarta meros avisos de estilo)
        critical_incidents = [i for i in incidents if i["category"] in ("C_SYNTAX", "C-LINT") and "unused" not in i["message"]]
        has_issues = bool(audit.get("duplicates") or audit.get("premature_calls") or audit.get("header_conflicts") or critical_incidents)
        results.append((f.name, str(f), audit, critical_incidents, has_issues))
        if has_issues:
            broken_files.append((f.name, str(f), audit, critical_incidents))

    print(f"{'ARQUIVO':<25} | {'LINHAS':<7} | {'FUNÇÕES':<8} | {'ESTADO'}")
    print("-" * 72)
    for name, full_path, audit, incidents, has_issues in results:
        status = "❌ ANOMALIA" if has_issues else "✔ OK"
        print(f"{name:<25} | {audit.get('total_lines', 0):<7} | {len(audit.get('definitions', {})):<8} | {status}")

    print("-" * 72)

    if broken_files:
        print(f"\n[!] {len(broken_files)} arquivo(s) precisam de atenção:")
        for name, full_path, audit, incidents in broken_files:
            insights = correlate_incidents(audit, incidents)
            format_single_report(audit, insights, len(incidents))
    else:
        print("\n✔ Todos os arquivos do subsistema estão estruturalmente íntegros.")


def diagnose_target(target_file: Optional[str] = None):
    if target_file == "--auto":
        diagnose_auto()
        return

    src_path = Path(target_file or "doxoade/tools/rev_eng/src/structure.c")
    inc_path = src_path.parent.parent / "include"
    auditor = CSourceAuditor(include_dir=inc_path)

    audit = auditor.audit_file(str(src_path))
    if "error" in audit:
        print(f"[ER] {audit['error']}")
        return

    incidents = run_doxoade_check(str(src_path))
    critical_incidents = [i for i in incidents if i["category"] in ("C_SYNTAX", "C-LINT") and "unused" not in i["message"]]
    insights = correlate_incidents(audit, critical_incidents)
    format_single_report(audit, insights, len(critical_incidents))


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "--auto"
    diagnose_target(target)
