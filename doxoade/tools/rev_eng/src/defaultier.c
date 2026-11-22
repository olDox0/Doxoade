#include "defaultier.h"
#include "structure.h"
#include "varname.h"
#include <stdlib.h>
#include <string.h>

static void emit_block_instructions(const BasicBlock *blk, const InsnList *insns,
                                    int emit_comments, const VarNameMap *vn, FILE *out)
{
    (void)emit_comments;
    for (uint32_t i = 0; i < blk->insn_count; i++) {
        const DecodedInsn *in = &insns->insns[blk->insn_first + i];
        if (in->mnemonic[0]) {
            if (in->op_str[0]) {
                char renamed[256];
                varname_format_operand(vn, in->op_str, renamed, sizeof(renamed));
                fprintf(out, "    /* 0x%llx: %s %s */\n",
                        (unsigned long long)in->va, in->mnemonic, renamed);
            } else {
                fprintf(out, "    /* 0x%llx: %s */\n",
                        (unsigned long long)in->va, in->mnemonic);
            }
        } else {
            fprintf(out, "    /* 0x%llx: db 0x%02x */\n",
                    (unsigned long long)in->va, in->opcode & 0xFF);
        }
    }
}

static const char *jcc_op(const char *mn)
{
    if (strcmp(mn, "je")  == 0 || strcmp(mn, "jz")  == 0) return "==";
    if (strcmp(mn, "jne") == 0 || strcmp(mn, "jnz") == 0) return "!=";
    if (strcmp(mn, "jl")  == 0 || strcmp(mn, "jnge")== 0) return "<";
    if (strcmp(mn, "jle") == 0 || strcmp(mn, "jng") == 0) return "<=";
    if (strcmp(mn, "jg")  == 0 || strcmp(mn, "jnle")== 0) return ">";
    if (strcmp(mn, "jge") == 0 || strcmp(mn, "jnl") == 0) return ">=";
    if (strcmp(mn, "jb")  == 0 || strcmp(mn, "jnae")== 0) return "<";
    if (strcmp(mn, "jbe") == 0 || strcmp(mn, "jna") == 0) return "<=";
    if (strcmp(mn, "ja")  == 0 || strcmp(mn, "jnbe")== 0) return ">";
    if (strcmp(mn, "jae") == 0 || strcmp(mn, "jnb") == 0) return ">=";
    return NULL;
}

static void format_branch_condition(const BasicBlock *blk, const InsnList *insns,
                                    char *buf, size_t buf_size, const VarNameMap *vn)
{
    if (!blk || !insns || !buf || buf_size == 0) return;
    buf[0] = '\0';
    if (blk->insn_count == 0) { snprintf(buf, buf_size, "0"); return; }
    const DecodedInsn *last = &insns->insns[blk->insn_first + blk->insn_count - 1];
    if (!last->mnemonic[0]) { snprintf(buf, buf_size, "0"); return; }
    
    const char *op = jcc_op(last->mnemonic);
    if (!op) { snprintf(buf, buf_size, "0 /* %s */", last->mnemonic); return; }
    
    const DecodedInsn *cmp = NULL;
    for (int i = (int)blk->insn_count - 2; i >= 0; i--) {
        const DecodedInsn *in = &insns->insns[blk->insn_first + i];
        if (!in->mnemonic[0]) continue;
        if (strcmp(in->mnemonic, "cmp") == 0 || strcmp(in->mnemonic, "test") == 0) {
            cmp = in; break;
        }
    }
    if (!cmp) { snprintf(buf, buf_size, "0 /* %s */", last->mnemonic); return; }
    
    char renamed_ops[256];
    varname_format_operand(vn, cmp->op_str, renamed_ops, sizeof(renamed_ops));
    
    const char *comma = strrchr(renamed_ops, ',');
    if (!comma) { snprintf(buf, buf_size, "%s %s 0", renamed_ops, op); return; }
    
    int lhs_len = (int)(comma - renamed_ops);
    while (lhs_len > 0 && renamed_ops[lhs_len - 1] == ' ') lhs_len--;
    const char *rhs = comma + 1;
    while (*rhs == ' ') rhs++;
    
    if (strcmp(cmp->mnemonic, "test") == 0) {
        char lhs_str[128];
        strncpy(lhs_str, renamed_ops, lhs_len);
        lhs_str[lhs_len] = '\0';
        int len = strlen(lhs_str);
        while (len > 0 && lhs_str[len-1] == ' ') { lhs_str[len-1] = '\0'; len--; }
        if (strcmp(lhs_str, rhs) == 0) {
            snprintf(buf, buf_size, "%s %s 0", lhs_str, op);
            return;
        }
    }
    snprintf(buf, buf_size, "%.*s %s %s", lhs_len, renamed_ops, op, rhs);
}

static void emit_expr_range(const InsnList *insns, uint32_t first, uint32_t count,
                            const VarNameMap *vn, FILE *out);
static void emit_stmt(const StmtNode *n, const InsnList *insns, const VarNameMap *vn, FILE *out, int indent);

static void emit_indent(FILE *out, int indent) {
    for (int i = 0; i < indent; i++) fputs("    ", out);
}

static void emit_stmt_chain(const StmtNode *n, const InsnList *insns, const VarNameMap *vn, FILE *out, int indent) {
    for (; n; n = n->next) emit_stmt(n, insns, vn, out, indent);
}

static void emit_stmt(const StmtNode *n, const InsnList *insns, const VarNameMap *vn, FILE *out, int indent)
{
    if (!n) return;
    switch (n->kind) {
    case STMT_BLOCK:
        emit_stmt_chain(n->block.first, insns, vn, out, indent);
        break;
    case STMT_EXPR:
        emit_indent(out, indent);
        fprintf(out, "/* block_%u */\n", n->block_idx);
        emit_expr_range(insns, n->expr.insn_first, n->expr.insn_count, vn, out);
        break;
    case STMT_RETURN:
        emit_indent(out, indent);
        fprintf(out, "return 0;\n");
        break;
    case STMT_IF: {
        emit_indent(out, indent);
        fprintf(out, "if (%s) {\n", n->if_stmt.cond);
        if (n->if_stmt.then_branch)
            emit_stmt_chain(n->if_stmt.then_branch, insns, vn, out, indent + 1);
        emit_indent(out, indent);
        if (n->if_stmt.else_branch) {
            fprintf(out, "} else {\n");
            emit_stmt_chain(n->if_stmt.else_branch, insns, vn, out, indent + 1);
            emit_indent(out, indent);
        }
        fprintf(out, "}\n");
        break;
    }
    case STMT_WHILE: {
        emit_indent(out, indent);
        fprintf(out, "while (%s) {\n", n->loop.cond);
        if (n->loop.body)
            emit_stmt_chain(n->loop.body, insns, vn, out, indent + 1);
        emit_indent(out, indent);
        fprintf(out, "}\n");
        break;
    }
    case STMT_DO_WHILE: {
        emit_indent(out, indent);
        fprintf(out, "do {\n");
        if (n->loop.body)
            emit_stmt_chain(n->loop.body, insns, vn, out, indent + 1);
        emit_indent(out, indent);
        fprintf(out, "} while (%s);\n", n->loop.cond);
        break;
    }
    case STMT_FOR: {
        emit_indent(out, indent);
        fprintf(out, "for (%s; %s; %s) {\n",
                n->for_stmt.init, n->for_stmt.cond, n->for_stmt.step);
        if (n->for_stmt.body)
            emit_stmt_chain(n->for_stmt.body, insns, vn, out, indent + 1);
        emit_indent(out, indent);
        fprintf(out, "}\n");
        break;
    }
    case STMT_GOTO:
        emit_indent(out, indent);
        fprintf(out, "goto block_%u;\n", n->goto_stmt.target_block);
        break;
    case STMT_UNSTRUCTURED:
        emit_indent(out, indent);
        fprintf(out, "/* DEFAULTIER_FALLBACK: block_%u (%s) */\n",
                n->unstructured.failed_block, n->unstructured.reason);
        break;
    }
}

static void emit_expr_range(const InsnList *insns, uint32_t first, uint32_t count,
                            const VarNameMap *vn, FILE *out)
{
    for (uint32_t i = 0; i < count; i++) {
        const DecodedInsn *in = &insns->insns[first + i];
        if (in->mnemonic[0]) {
            if (in->op_str[0]) {
                char renamed[256];
                varname_format_operand(vn, in->op_str, renamed, sizeof(renamed));
                fprintf(out, "    /* 0x%llx: %s %s */\n",
                        (unsigned long long)in->va, in->mnemonic, renamed);
            } else {
                fprintf(out, "    /* 0x%llx: %s */\n",
                        (unsigned long long)in->va, in->mnemonic);
            }
        } else {
            fprintf(out, "    /* 0x%llx: db 0x%02x */\n",
                    (unsigned long long)in->va, in->opcode & 0xFF);
        }
    }
}

int defaultier_decompile_structured(const CFG *sub_cfg,
                                    const DominatorTree *dt,
                                    const FunctionEntry *fe,
                                    const InsnList *insns,
                                    const DefaultierOptions *opts,
                                    FILE *out,
                                    char *err_buf, size_t err_buf_size)
{
    StructuredFunc sf = {0};
    if (structure_build(sub_cfg, dt, insns, fe, &sf, err_buf, err_buf_size) != 0) {
        structure_free(&sf);
        return -1;
    }
    
    VarNameMap vn;
    varname_init(&vn);
    
    const char *fname = fe->name ? fe->name : "sub_unknown";
    fprintf(out, "\n/* %s @ 0x%llx (structured) */\n", fname,
            (unsigned long long)fe->start_va);
    fprintf(out, "int32_t %s(void)\n{\n", fname);
    emit_stmt(sf.body, insns, &vn, out, 1);
    fprintf(out, "}\n");
    structure_free(&sf);
    (void)opts;
    return 0;
}

int defaultier_decompile_function(const CFG *sub_cfg,
                                  const DominatorTree *dt,
                                  const FunctionEntry *fe,
                                  const InsnList *insns,
                                  const PreIR *ir,
                                  const DefaultierOptions *opts,
                                  FILE *out,
                                  char *err_buf, size_t err_buf_size)
{
    if (!sub_cfg || !dt || !fe || !insns || !out) {
        if (err_buf) snprintf(err_buf, err_buf_size, "defaultier: argumento nulo");
        return -1;
    }
    
    /* B0: Fallback honesto — se o structured falhar, emite goto */
    if (opts && opts->structured_mode) {
        char serr[256] = {0};
        if (defaultier_decompile_structured(sub_cfg, dt, fe, insns, opts,
                                            out, serr, sizeof(serr)) == 0)
            return 0;
        fprintf(out, "\n/* DEFAULTIER_FALLBACK: %s */\n",
                serr[0] ? serr : "estrutura nao reconhecida");
        /* cai no modo goto abaixo */
    }
    
    VarNameMap vn;
    varname_init(&vn);
    
    const char *fname = fe->name ? fe->name : "sub_unknown";
    fprintf(out, "\n/* %s @ 0x%llx */\n", fname, (unsigned long long)fe->start_va);
    fprintf(out, "int32_t %s(void)\n{\n", fname);
    
    if (sub_cfg->block_count == 0) {
        fprintf(out, "    return 0;\n}\n");
        return 0;
    }
    
    /* B4: Iterar apenas sobre os blocos alcançáveis */
    uint32_t nr = 0;
    for (uint32_t i = 0; i < dt->nblocks; i++)
        if (dt->reachable[i]) nr++;
    
    for (uint32_t r = 0; r < nr; r++) {
        uint32_t b = dt->rpo[r];
        if (b >= sub_cfg->block_count || !dt->reachable[b]) continue;
        const BasicBlock *blk = &sub_cfg->blocks[b];
        fprintf(out, "\n  block_%u: /* 0x%llx */\n", b,
                (unsigned long long)blk->start_va);
        emit_block_instructions(blk, insns, opts ? opts->emit_comments : 0, &vn, out);
        
        if (blk->succ_count == 0) {
            fprintf(out, "    return 0;\n");
        } else if (blk->succ_count == 1) {
            uint32_t next = blk->succ_idx[0];
            if (r + 1 >= nr || dt->rpo[r + 1] != next)
                fprintf(out, "    goto block_%u;\n", next);
        } else if (blk->succ_count == 2) {
            uint32_t fallthrough = blk->succ_idx[0];
            uint32_t taken       = blk->succ_idx[1];
            char cond[256];
            format_branch_condition(blk, insns, cond, sizeof(cond), &vn);
            fprintf(out, "    if (%s) goto block_%u; else goto block_%u;\n",
                    cond, taken, fallthrough);
        } else {
            for (uint32_t s = 0; s < blk->succ_count; s++)
                fprintf(out, "    goto block_%u;\n", blk->succ_idx[s]);
        }
    }
    fprintf(out, "}\n");
    return 0;
}

int defaultier_run(const InsnList *insns, const CFG *cfg, const FunctionList *fl,
                   const PreIR *ir, const DefaultierOptions *opts,
                   FILE *out, char *err_buf, size_t err_buf_size)
{
    if (!insns || !cfg || !fl || !out) {
        if (err_buf) snprintf(err_buf, err_buf_size, "defaultier_run: argumento nulo");
        return -1;
    }
    
    fprintf(out, "\n#include <stdint.h>\n#include <stdbool.h>\n\n");
    
    uint32_t decompiled = 0;
    for (uint32_t i = 0; i < fl->count; i++) {
        const FunctionEntry *fe = &fl->entries[i];
        if (opts && opts->target_func && opts->target_func[0]) {
            if ((!fe->name || strcmp(fe->name, opts->target_func) != 0) &&
                fe->start_va != opts->target_va)
                continue;
        }
        if (fe->block_count == 0) continue;
        
        CFG sub_cfg = {0};
        if (dom_extract_function(cfg, fe->block_first, fe->block_count,
                                 &sub_cfg, err_buf, err_buf_size) != 0)
            continue;
            
        DominatorTree dt = {0};
        if (dom_compute(&sub_cfg, &dt, err_buf, err_buf_size) != 0) {
            cfg_free(&sub_cfg);
            continue;
        }
        
        defaultier_decompile_function(&sub_cfg, &dt, fe, insns, ir, opts,
                                      out, err_buf, err_buf_size);
        decompiled++;
        
        dom_free(&dt);
        cfg_free(&sub_cfg);
    }
    
    if (decompiled == 0) {
        if (err_buf) {
            if (opts && opts->target_func)
                snprintf(err_buf, err_buf_size, "função alvo '%s' não encontrada", opts->target_func);
            else
                snprintf(err_buf, err_buf_size, "nenhuma função elegível");
        }
        return -1;
    }
    return 0;
}
