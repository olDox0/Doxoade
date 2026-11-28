#!/usr/bin/env python3
"""
Doxoade Bridge CFG -> RFC (Retro-Forward Chaining Decompiler Engine) v2.5
Sonda B2: Loops com passo arbitrário/variável (for_step) e composição IF + FOR.
"""

from __future__ import annotations

import os
import re
import sys
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from doxoade.research.code_classification.poc.q04_retraction.engine_q04 import (
    Fact, Rule, Var, Engine, WILD
)


# ==============================================================================
# 1. PARSER DE TOPOLOGIA DO DOXREVENG (CFG -> FATOS)
# ==============================================================================
class CFGToFactsExtractor:
    """Consome a saída do doxreveng e extrai fatos do CFG, dominadores e fluxo de dados."""

    def extract_from_output(self, text: str) -> Tuple[List[Fact], Dict[str, dict], List[Tuple[str, str]]]:
        blocks: Dict[str, dict] = {}
        current_block: Optional[str] = None
        raw_lines = text.splitlines()

        # 1. Mapeamento de blocos e endereços VA
        for line in raw_lines:
            m_blk = re.match(r'^(block_\d+):\s*/\*\s*(0x[0-9a-fA-F]+)\s*\*/', line.strip())
            if m_blk:
                b_name = m_blk.group(1)
                b_va = m_blk.group(2).lower()
                blocks[b_name] = {
                    "id": b_name,
                    "va": b_va,
                    "insns": [],
                    "succs": [],
                    "terminator": "none",
                    "cond_expr": "",
                    "increments": set(),
                    "step_map": {},      # var -> expressao do passo (ex: '1', '[arg_2]')
                    "decrements": set(),
                    "tested_vars": set(),
                    "reg_map": {},
                }

        va_to_block = {d["va"]: b for b, d in blocks.items()}

        # 2. Extração de instruções e análise de fluxo
        current_block = None
        for line in raw_lines:
            line_str = line.strip()
            m_blk = re.match(r'^(block_\d+):', line_str)
            if m_blk:
                current_block = m_blk.group(1)
                continue

            if not current_block or not line_str:
                continue

            blk_data = blocks[current_block]
            clean_insn = re.sub(r'^/\*\s*0x[0-9a-fA-F]+:\s*|\s*\*/$', '', line_str).strip()

            if not line_str.startswith("goto") and not line_str.startswith("if") and not line_str.startswith("return"):
                blk_data["insns"].append(clean_insn)

                # Rastreamento de dados: mov reg, [var]
                m_mov = re.search(r'mov\s+([a-z0-9]+),\s*(?:dword ptr\s+|qword ptr\s+)?(\[[^\]]+\])', clean_insn)
                if m_mov:
                    reg, var_name = m_mov.group(1), m_mov.group(2)
                    blk_data["reg_map"][reg] = var_name
                    blk_data["tested_vars"].add(var_name)

                # Rastreamento de comparação: cmp reg, [var]
                m_cmp = re.search(r'cmp\s+([a-z0-9]+),\s*(?:dword ptr\s+|qword ptr\s+)?(\[[^\]]+\]|\d+|0x[0-9a-fA-F]+)', clean_insn)
                if m_cmp:
                    reg, op2 = m_cmp.group(1), m_cmp.group(2)
                    if reg in blk_data["reg_map"]:
                        blk_data["tested_vars"].add(blk_data["reg_map"][reg])
                    if op2.startswith("["):
                        blk_data["tested_vars"].add(op2)

                # Rastreamento de incremento com passo: add [var], val/reg
                m_add_step = re.search(r'add\s+(?:dword ptr\s+)?(\[[^\]]+\]),\s*([a-z0-9]+|0x[0-9a-fA-F]+|\d+)', clean_insn)
                if m_add_step:
                    var_name = m_add_step.group(1)
                    step_raw = m_add_step.group(2)
                    step_val = blk_data["reg_map"].get(step_raw, step_raw)
                    blk_data["increments"].add(var_name)
                    blk_data["step_map"][var_name] = step_val

                m_inc = re.search(r'inc\s+(?:dword ptr\s+)?(\[[^\]]+\])', clean_insn)
                if m_inc:
                    var_name = m_inc.group(1)
                    blk_data["increments"].add(var_name)
                    blk_data["step_map"][var_name] = "1"

                m_dec = re.search(r'(?:sub|dec)\s+(?:dword ptr\s+)?(\[[^\]]+\])', clean_insn)
                if m_dec:
                    blk_data["decrements"].add(m_dec.group(1))

                # Salto direto via endereço (ex: jmp 0x1400013dc)
                m_direct_jmp = re.search(r'jmp\s+(0x[0-9a-fA-F]+)', clean_insn)
                if m_direct_jmp:
                    target_va = m_direct_jmp.group(1).lower()
                    if target_va in va_to_block:
                        blk_data["terminator"] = "jmp"
                        blk_data["succs"] = [va_to_block[target_va]]
                continue

            # Terminador JCC
            m_jcc = re.match(r'^if\s*\((.+?)\)\s*goto\s+(block_\d+);\s*else\s*goto\s+(block_\d+);', line_str)
            if m_jcc:
                blk_data["terminator"] = "jcc"
                blk_data["cond_expr"] = m_jcc.group(1).strip()
                blk_data["succs"] = [m_jcc.group(3), m_jcc.group(2)]
                for reg, var_name in blk_data["reg_map"].items():
                    if reg in blk_data["cond_expr"]:
                        blk_data["tested_vars"].add(var_name)
                for var_match in re.findall(r'\[[^\]]+\]', blk_data["cond_expr"]):
                    blk_data["tested_vars"].add(var_match)
                continue

            # Terminador goto explícito
            m_jmp = re.match(r'^goto\s+(block_\d+);', line_str)
            if m_jmp:
                blk_data["terminator"] = "jmp"
                blk_data["succs"] = [m_jmp.group(1)]
                continue

            # Terminador return
            if line_str.startswith("return"):
                blk_data["terminator"] = "return"
                blk_data["succs"] = []
                continue

        # 3. Dominância e Back-edges
        dom, back_edges = self._compute_dominators_and_back_edges(blocks)

        # 4. Geração de Triplas
        facts: List[Fact] = []
        for b_name, b_data in blocks.items():
            facts.append(Fact(b_name, "kind", "block"))
            facts.append(Fact(b_name, "succ_count", str(len(b_data["succs"]))))
            facts.append(Fact(b_name, "terminator", b_data["terminator"]))

            for idx, succ in enumerate(b_data["succs"]):
                facts.append(Fact(b_name, f"succ_{idx}", succ))

            if b_data["cond_expr"]:
                facts.append(Fact(b_name, "has_condition", "yes"))
                facts.append(Fact(b_name, "cond_expr", b_data["cond_expr"]))

            for var_inc in b_data["increments"]:
                facts.append(Fact(b_name, "increments", var_inc))
                step_str = b_data["step_map"].get(var_inc, "1")
                facts.append(Fact(b_name, "step_expr", step_str))

            for var_dec in b_data["decrements"]:
                facts.append(Fact(b_name, "decrements", var_dec))

            for var_test in b_data["tested_vars"]:
                facts.append(Fact(b_name, "tests_var", var_test))

            # Detecção de bifurcação If com convergência
            if len(b_data["succs"]) == 2:
                s0, s1 = b_data["succs"][0], b_data["succs"][1]
                # Se s1 tem como único sucessor s0 -> s0 é ponto de junção (if-then)
                if blocks.get(s1, {}).get("succs") == [s0]:
                    facts.append(Fact(b_name, "has_join_block", s0))
                    facts.append(Fact(b_name, "then_block", s1))
                elif blocks.get(s0, {}).get("succs") == [s1]:
                    facts.append(Fact(b_name, "has_join_block", s1))
                    facts.append(Fact(b_name, "then_block", s0))

        for latch, header in back_edges:
            facts.append(Fact(latch, "back_edge_to", header))
            facts.append(Fact(header, "has_latch", latch))
            facts.append(Fact(header, "is_loop_header", "yes"))

        return facts, blocks, back_edges

    def _compute_dominators_and_back_edges(self, blocks: Dict[str, dict]) -> Tuple[Dict[str, Set[str]], List[Tuple[str, str]]]:
        all_nodes = set(blocks.keys())
        if not all_nodes:
            return {}, []

        start_node = "block_0" if "block_0" in all_nodes else sorted(all_nodes)[0]
        dom: Dict[str, Set[str]] = {n: set(all_nodes) for n in all_nodes}
        dom[start_node] = {start_node}

        preds: Dict[str, Set[str]] = {n: set() for n in all_nodes}
        for n, data in blocks.items():
            for s in data["succs"]:
                if s in preds:
                    preds[s].add(n)

        changed = True
        while changed:
            changed = False
            for n in all_nodes:
                if n == start_node:
                    continue
                pred_doms = [dom[p] for p in preds[n] if p in dom]
                new_dom = set.intersection(*pred_doms) | {n} if pred_doms else {n}
                if new_dom != dom[n]:
                    dom[n] = new_dom
                    changed = True

        back_edges = []
        for src, data in blocks.items():
            for dst in data["succs"]:
                if dst in dom.get(src, set()):
                    back_edges.append((src, dst))

        return dom, back_edges


# ==============================================================================
# 2. MOTOR DE REGRAS DECLARATIVAS DE DESCOMPILAÇÃO (RFC)
# ==============================================================================
B = Var("B")
H = Var("H")
L = Var("L")
V = Var("V")
J = Var("J")

DECOMPILATION_RULES = [
    # 1. Bifurcação If estruturada com join (Prio 10)
    Rule(
        id="R_structure_if",
        conditions=(
            (B, "succ_count", "2"),
            (B, "has_condition", "yes"),
            (B, "has_join_block", J),
        ),
        conclusion=(B, "structure", "if_statement"),
        priority=10
    ),

    # 2. Hipótese Canônica de While Loop (Prio 15)
    Rule(
        id="R_structure_while",
        conditions=(
            (H, "is_loop_header", "yes"),
            (H, "has_latch", L),
            (H, "has_condition", "yes"),
        ),
        conclusion=(H, "structure", "while_loop"),
        priority=15
    ),

    # 3. For Canônico com Passo Arbitrário (Prio 25 - RETRAI while_loop!)
    Rule(
        id="R_canonical_for",
        conditions=(
            (H, "is_loop_header", "yes"),
            (H, "has_latch", L),
            (L, "increments", V),
            (H, "tests_var", V),
        ),
        conclusion=(H, "structure", "canonical_for"),
        priority=25
    ),
]


# ==============================================================================
# 3. EXECUÇÃO DA PONTE, INFERÊNCIA E SÍNTESE
# ==============================================================================
def run_bridge_rfc(target_bin: str, func_name: str):
    print("=" * 72)
    print("🌉 DOXOADE BRIDGE: CFG -> RETRO-FORWARD CHAINING (SONDA B2)")
    print("=" * 72)
    print(f"  Binário Alvo : {target_bin}")
    print(f"  Função       : {func_name}\n")

    doxreveng_exe = Path("doxoade/tools/rev_eng/bin/doxreveng.exe")
    if not doxreveng_exe.exists():
        doxreveng_exe = REPO_ROOT / "doxoade" / "tools" / "rev_eng" / "bin" / "doxreveng.exe"

    if not doxreveng_exe.exists():
        print(f"[ER] doxreveng.exe não encontrado em {doxreveng_exe}")
        return 1

    cmd = [str(doxreveng_exe), "defaultier", target_bin, "--func", func_name, "--comments"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        print(f"[ER] doxreveng falhou:\n{res.stderr}")
        return 1

    # Etapa 1: Extração
    extractor = CFGToFactsExtractor()
    facts, blocks, back_edges = extractor.extract_from_output(res.stdout)

    print(f"[DC1] Extração Concluída: {len(blocks)} blocos básicos, {len(facts)} fatos estruturais.")
    print("      Fatos sementes chave:")
    for f in facts:
        if f.p in ("is_loop_header", "has_latch", "increments", "step_expr", "tests_var", "has_join_block"):
            print(f"        ↳ ({f.s}, {f.p}, {f.o})")

    # Etapa 2: Inferência Simbólica
    print("\n[DC2] Disparando Motor de Inferência Simbólica com Retração...")
    engine = Engine()
    final_facts, cycles = engine.run(facts, DECOMPILATION_RULES)

    print(f"      Convergência atingida em {cycles} ciclos.")
    print(f"      Regras disparadas no trace: {len(engine.trace)}")

    # Etapa 3: Auditoria de Retrações (Q04)
    print("\n[Q04] Auditoria de Retrações:")
    if engine.retracted_history:
        for rh in engine.retracted_history:
            print(f"      ✔ Fato RETRATADO: {rh['fact']}")
            print(f"        ↳ Por Prioridade da Regra: '{rh['by_rule']}'")
            print(f"        ↳ Fato Vencedor         : {rh['by_fact']}")
    else:
        print("      (Nenhuma retração necessária - resolução within-cycle P02 ativa)")

    # Estruturas Finais Vivas
    live_facts = [f for f in final_facts if f.to_tuple() not in engine.retracted]
    structures = [(f.s, f.o) for f in live_facts if f.p == "structure"]

    print("\n[DECISÃO] Estruturas de Controle Identificadas pelo RFC:")
    for blk, struct_type in structures:
        print(f"      ★ Bloco '{blk}': ESTRUTURA = {struct_type.upper()}")

    # Etapa 4: Explicabilidade (C5 / P50)
    print("\n[C5] Rastreabilidade & Explicabilidade (P50):")
    for blk, struct_type in structures:
        if struct_type == "canonical_for":
            var_test = [f.o for f in facts if f.s == blk and f.p == "tests_var" and any(f2.o == f.o for f2 in facts if f2.p == "increments")]
            v = var_test[0] if var_test else "variável"
            latch_id = [f.o for f in facts if f.s == blk and f.p == "has_latch"][0]
            step_val = blocks[latch_id]["step_map"].get(v, "1")
            print(f"      ↳ '{blk}' virou CANONICAL_FOR:")
            print(f"        1. '{blk}' é dominador do ciclo de retorno (back-edge);")
            print(f"        2. O latch incrementa a variável '{v}' com passo '{step_val}';")
            print(f"        3. A condição de término do loop testa diretamente '{v}'.")
        elif struct_type == "if_statement":
            join_blk = [f.o for f in facts if f.s == blk and f.p == "has_join_block"][0]
            print(f"      ↳ '{blk}' virou IF_STATEMENT:")
            print(f"        1. Bifurcação condicional com 2 caminhos;")
            print(f"        2. Convergência estruturada no bloco de junção '{join_blk}'.")

    # Etapa 5: Emissão de Pseudo-C (C4)
    print("\n" + "=" * 72)
    print("📜 SÍNTESE DE PSEUDO-C GERADO (RFC ACTUATION / C4)")
    print("=" * 72)
    emit_rfc_code(func_name, blocks, structures, facts)
    print("=" * 72 + "\n")

    return 0


def emit_rfc_code(func_name: str, blocks: Dict[str, dict], structures: List[Tuple[str, str]], facts: List[Fact]):
    struct_map = dict(structures)
    print(f"int32_t {func_name}(void)\n{{")

    consumed_blocks: Set[str] = set()

    for b_id, b_data in blocks.items():
        if b_id in consumed_blocks:
            continue

        struct = struct_map.get(b_id)

        # 1. Emissão de IF
        if struct == "if_statement":
            cond = b_data["cond_expr"] or "cond"
            then_blk = [f.o for f in facts if f.s == b_id and f.p == "then_block"][0]
            print(f"    if ({cond}) {{")
            if then_blk in blocks:
                for insn in blocks[then_blk]["insns"]:
                    print(f"        {insn}")
                consumed_blocks.add(then_blk)
            print("    }")
            consumed_blocks.add(b_id)
            continue

        # 2. Emissão de FOR
        if struct == "canonical_for":
            header = b_data
            latch_id = [f.o for f in facts if f.s == b_id and f.p == "has_latch"][0]
            latch = blocks[latch_id]

            counter_candidates = latch["increments"] & header["tested_vars"]
            var_inc = list(counter_candidates)[0] if counter_candidates else "i"
            step_val = latch["step_map"].get(var_inc, "1")

            step_op = f"{var_inc}++" if step_val == "1" else f"{var_inc} += {step_val}"
            cond = header["cond_expr"] or "cond"

            print(f"    for (/* init */; {cond}; {step_op}) {{")
            body_blk = header["succs"][1] if len(header["succs"]) > 1 else header["succs"][0]
            if body_blk in blocks:
                for insn in blocks[body_blk]["insns"]:
                    if "add " in insn and var_inc in insn:
                        continue
                    if "inc " in insn and var_inc in insn:
                        continue
                    print(f"        {insn}")
                consumed_blocks.add(body_blk)
            print("    }")
            consumed_blocks.add(b_id)
            consumed_blocks.add(latch_id)
            continue

        # 3. Emissão de WHILE
        if struct == "while_loop":
            header = b_data
            cond = header["cond_expr"] or "cond"
            print(f"    while ({cond}) {{")
            body_blk = header["succs"][1] if len(header["succs"]) > 1 else header["succs"][0]
            if body_blk in blocks:
                for insn in blocks[body_blk]["insns"]:
                    print(f"        {insn}")
                consumed_blocks.add(body_blk)
            print("    }")
            consumed_blocks.add(b_id)
            continue

        # 4. Blocos lineares (prólogo / epílogo)
        if b_data["terminator"] == "return":
            print("    return 0;")
            consumed_blocks.add(b_id)
        elif b_data["terminator"] in ("jmp", "fallthrough"):
            # Só emite se o destino não for o início de uma estrutura que já vai abrir
            target = b_data["succs"][0] if b_data["succs"] else None
            if target and target not in struct_map:
                for insn in b_data["insns"]:
                    print(f"    {insn}")
            consumed_blocks.add(b_id)

    print("}")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "doxoade/tools/rev_eng/exp/fixtures/patterns/pattern_for_O0.exe"
    func = "for_step"
    for i, a in enumerate(sys.argv):
        if a == "--func" and i + 1 < len(sys.argv):
            func = sys.argv[i + 1]

    sys.exit(run_bridge_rfc(target, func))
