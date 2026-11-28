#include "structure.h"
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

#define ARENA_INITIAL_CAP  64
#define INVALID_BLOCK      0xFFFFFFFFu

typedef struct {
    const CFG           *cfg;
    const DominatorTree *dt;
    const FunctionEntry *fe;
    const InsnList      *insns;
    const FileReader    *fr;   /* NOVO */
    const PreIR         *ir;   /* NOVO */
    StructuredFunc      *sf;
    uint8_t             *consumed;
} BuildCtx;

typedef struct {
    uint32_t  latch;
    uint32_t *exits;
    uint32_t  n_exits;
    uint32_t *body;
    uint32_t  n_body;
} LoopClassification;

/* NOVO: Lê a jump table e retorna os cases */
static int read_jump_table(const FileReader *fr, const PreIR *ir,
                          uint64_t table_va, uint32_t entry_size,
                          uint32_t n_entries, SwitchCase **out_cases,
                          uint32_t *out_n_cases)
{
    if (!fr || !ir || !out_cases || !out_n_cases) return -1;
    
    *out_cases = NULL;
    *out_n_cases = 0;
    
    /* Converte VA para offset no arquivo */
    uint64_t table_off = 0;
    for (uint32_t i = 0; i < ir->section_count; i++) {
        const SectionEntry *s = &ir->sections[i];
        uint64_t va_start = ir->image_base + s->va;
        uint64_t va_end = va_start + s->virtual_size;
        if (table_va >= va_start && table_va < va_end) {
            table_off = s->raw_offset + (table_va - va_start);
            break;
        }
    }
    
    if (table_off == 0) return -1;
    
    /* Aloca array de cases */
    SwitchCase *cases = (SwitchCase *)calloc(n_entries, sizeof(SwitchCase));
    if (!cases) return -1;
    
    /* Lê cada entrada da tabela */
    for (uint32_t i = 0; i < n_entries; i++) {
        uint64_t entry_off = table_off + i * entry_size;
        int32_t offset = 0;
        
        if (entry_size == 4) {
            if (file_reader_u32(fr, entry_off, (uint32_t*)&offset) != 0) {
                free(cases);
                return -1;
            }
        } else if (entry_size == 8) {
            int64_t off64 = 0;
            if (file_reader_u64(fr, entry_off, (uint64_t*)&off64) != 0) {
                free(cases);
                return -1;
            }
            offset = (int32_t)off64;
        } else {
            free(cases);
            return -1;
        }
        
        cases[i].value = i;
        cases[i].target_block = INVALID_BLOCK;  /* Será preenchido depois */
        cases[i].body = NULL;
    }
    
    *out_cases = cases;
    *out_n_cases = n_entries;
    return 0;
}

/* NOVO: Detecta se um bloco é um switch e extrai a tabela */
static int detect_and_read_switch(const BuildCtx *ctx, uint32_t b,
                                 char *expr, size_t expr_size,
                                 SwitchCase **cases, uint32_t *n_cases)
{
    const BasicBlock *blk = &ctx->cfg->blocks[b];
    
    /* Procura por padrão: cmp + ja/jb + lea + movsxd + add + jmp */
    for (uint32_t i = 0; i < blk->insn_count; i++) {
        const DecodedInsn *in = &ctx->insns->insns[blk->insn_first + i];
        
        /* Procura "lea reg, [rip + tabela]" */
        if (strcmp(in->mnemonic, "lea") == 0 && strstr(in->op_str, "rip") != NULL) {
            /* Extrai o endereço da tabela */
            const char *rip_pos = strstr(in->op_str, "rip");
            if (!rip_pos) continue;
            
            /* Procura o offset */
            const char *plus = strchr(rip_pos, '+');
            if (!plus) continue;
            
            uint64_t table_va = 0;
            if (sscanf(plus + 1, " 0x%llx", &table_va) != 1) continue;
            
            /* Ajusta para VA real (rip + offset) */
            table_va = in->va + in->length + table_va;
            
            /* Procura "movsxd reg, [table + reg*scale]" */
            for (uint32_t j = i + 1; j < blk->insn_count; j++) {
                const DecodedInsn *in2 = &ctx->insns->insns[blk->insn_first + j];
                
                if (strcmp(in2->mnemonic, "movsxd") == 0 && 
                    (strstr(in2->op_str, "*4") != NULL || strstr(in2->op_str, "*8") != NULL)) {
                    
                    /* Determina o tamanho da entrada */
                    uint32_t entry_size = strstr(in2->op_str, "*8") != NULL ? 8 : 4;
                    
                    /* Procura "cmp reg, max" para saber o número de cases */
                    uint32_t n_cases = 0;
                    for (uint32_t k = 0; k < i; k++) {
                        const DecodedInsn *in3 = &ctx->insns->insns[blk->insn_first + k];
                        if (strcmp(in3->mnemonic, "cmp") == 0) {
                            /* Extrai o valor do cmp */
                            const char *comma = strrchr(in3->op_str, ',');
                            if (comma) {
                                n_cases = (uint32_t)strtoul(comma + 1, NULL, 0) + 1;
                            }
                            break;
                        }
                    }
                    
                    if (n_cases == 0 || n_cases > 100) continue;  /* Limite de segurança */
                    
                    /* Extrai a expressão do switch */
                    for (uint32_t k = 0; k < i; k++) {
                        const DecodedInsn *in3 = &ctx->insns->insns[blk->insn_first + k];
                        if (strcmp(in3->mnemonic, "mov") == 0 || 
                            strcmp(in3->mnemonic, "movsxd") == 0) {
                            snprintf(expr, expr_size, "%s", in3->op_str);
                            break;
                        }
                    }
                    
                    /* Lê a tabela */
                    if (read_jump_table(ctx->fr, ctx->ir, table_va, entry_size,
                                       n_cases, cases, &n_cases) != 0) {
                        return -1;
                    }
                    
                    return 0;
                }
            }
        }
    }
    
    return -1;
}

/* Forward declarations */
static StmtNode *structure_range(BuildCtx *ctx, uint32_t start,
                                 const uint32_t *stop, uint32_t nstop,
                                 uint32_t *out_end);
static StmtNode *structure_if   (BuildCtx *ctx, uint32_t b);
static StmtNode *structure_loop (BuildCtx *ctx, uint32_t h, int is_do_while);
static int detect_tail_split(const CFG *cfg, const InsnList *insns, uint32_t h,
                             uint32_t *out_first, uint32_t *out_count);
static uint32_t loop_body_succ(const CFG *cfg, uint32_t h);
static void free_loop_classification(LoopClassification *lc);

static StmtNode *arena_alloc(StructuredFunc *sf)
{
    if (!sf) return NULL;
    if (sf->arena_used >= sf->arena_cap) {
        uint32_t cap = sf->arena_cap ? sf->arena_cap * 2 : ARENA_INITIAL_CAP;
        StmtNode *na = (StmtNode *)realloc(sf->arena, cap * sizeof(StmtNode));
        if (!na) return NULL;
        sf->arena = na; sf->arena_cap = cap;
    }
    StmtNode *n = &sf->arena[sf->arena_used++];
    memset(n, 0, sizeof(*n));
    n->next_block = INVALID_BLOCK;
    return n;
}

static const char *jcc_op_raw(const char *mn)
{
    /* Signed comparisons */
    if (strcmp(mn, "jl")  == 0 || strcmp(mn, "jnge") == 0) return "<";
    if (strcmp(mn, "jle") == 0 || strcmp(mn, "jng")  == 0) return "<=";
    if (strcmp(mn, "jg")  == 0 || strcmp(mn, "jnle") == 0) return ">";
    if (strcmp(mn, "jge") == 0 || strcmp(mn, "jnl")  == 0) return ">=";
    
    /* Unsigned comparisons */
    if (strcmp(mn, "jb")  == 0 || strcmp(mn, "jnae") == 0 || strcmp(mn, "jc") == 0) return "<";
    if (strcmp(mn, "jbe") == 0 || strcmp(mn, "jna")  == 0) return "<=";
    if (strcmp(mn, "ja")  == 0 || strcmp(mn, "jnbe") == 0) return ">";
    if (strcmp(mn, "jae") == 0 || strcmp(mn, "jnb")  == 0 || strcmp(mn, "jnc") == 0) return ">=";
    
    /* Equality */
    if (strcmp(mn, "je")  == 0 || strcmp(mn, "jz")  == 0) return "==";
    if (strcmp(mn, "jne") == 0 || strcmp(mn, "jnz") == 0) return "!=";
    
    /* Sign flag */
    if (strcmp(mn, "js")  == 0) return "< 0";
    if (strcmp(mn, "jns") == 0) return ">= 0";
    
    /* Overflow flag */
    if (strcmp(mn, "jo")  == 0) return "overflow";
    if (strcmp(mn, "jno") == 0) return "!overflow";
    
    /* Parity flag */
    if (strcmp(mn, "jp")  == 0 || strcmp(mn, "jpe") == 0) return "parity";
    if (strcmp(mn, "jnp") == 0 || strcmp(mn, "jpo") == 0) return "!parity";
    
    return NULL;
}

static const char *jcc_op_negated(const char *mn)
{
    /* Signed comparisons */
    if (strcmp(mn, "jl")  == 0) return ">=";
    if (strcmp(mn, "jle") == 0) return ">";
    if (strcmp(mn, "jg")  == 0) return "<=";
    if (strcmp(mn, "jge") == 0) return "<";
    
    /* Unsigned comparisons */
    if (strcmp(mn, "jb")  == 0) return ">=";
    if (strcmp(mn, "jbe") == 0) return ">";
    if (strcmp(mn, "ja")  == 0) return "<=";
    if (strcmp(mn, "jae") == 0) return "<";
    
    /* Equality */
    if (strcmp(mn, "je")  == 0) return "!=";
    if (strcmp(mn, "jne") == 0) return "==";
    
    /* Sign flag */
    if (strcmp(mn, "js")  == 0) return ">= 0";
    if (strcmp(mn, "jns") == 0) return "< 0";
    
    /* Overflow flag */
    if (strcmp(mn, "jo")  == 0) return "!overflow";
    if (strcmp(mn, "jno") == 0) return "overflow";
    
    /* Parity flag */
    if (strcmp(mn, "jp")  == 0) return "!parity";
    if (strcmp(mn, "jnp") == 0) return "parity";
    
    return NULL;
}

/* --- P1/P2: quem setou as flags? ------------------------------------- */
typedef enum { FS_NONE = 0, FS_CMP, FS_TEST, FS_CALL, FS_ALU } FlagSetter;

static int alu_sets_flags(const char *m)
{
    static const char *k[] = { "add","adc","sub","sbb","and","or","xor",
                               "inc","dec","neg","shl","shr","sar","sal",
                               "imul","mul", NULL };
    for (int i = 0; k[i]; i++) if (strcmp(m, k[i]) == 0) return 1;
    return 0;
}

static const DecodedInsn *find_flag_setter(const InsnList *insns,
                                           const BasicBlock *blk,
                                           FlagSetter *kind)
{
    *kind = FS_NONE;
    for (int i = (int)blk->insn_count - 2; i >= 0; i--) {
        const DecodedInsn *in = &insns->insns[blk->insn_first + i];
        if (!in->mnemonic[0]) continue;
        if (strcmp(in->mnemonic, "cmp")  == 0) { *kind = FS_CMP;  return in; }
        if (strcmp(in->mnemonic, "test") == 0) { *kind = FS_TEST; return in; }
        if (strcmp(in->mnemonic, "call") == 0) { *kind = FS_CALL; return in; }
        if (alu_sets_flags(in->mnemonic))      { *kind = FS_ALU;  return in; }
        if (in->mnemonic[0] == 'j' || strcmp(in->mnemonic, "ret") == 0) break;
    }
    return NULL;
}

static void flag_subject(const DecodedInsn *fs, FlagSetter kind,
                         char *out, size_t out_size)
{
    out[0] = '\0';
    if (kind == FS_CALL) { 
        snprintf(out, out_size, "eax"); 
        return; 
    }
    if (kind == FS_ALU && fs) {
        const char *c = strchr(fs->op_str, ',');
        if (c) {
            int n = (int)(c - fs->op_str);
            while (n > 0 && fs->op_str[n-1] == ' ') n--;
            snprintf(out, out_size, "%.*s", n, fs->op_str);
        } else {
            snprintf(out, out_size, "%s", fs->op_str);
        }
        return;
    }
    /* NOVO: Para FS_TEST e FS_CMP, extrair o primeiro operando */
    if ((kind == FS_TEST || kind == FS_CMP) && fs) {
        const char *c = strchr(fs->op_str, ',');
        if (c) {
            int n = (int)(c - fs->op_str);
            while (n > 0 && fs->op_str[n-1] == ' ') n--;
            snprintf(out, out_size, "%.*s", n, fs->op_str);
        } else {
            snprintf(out, out_size, "%s", fs->op_str);
        }
        return;
    }
}

static int flag_pred(const char *mn, int negate, const char *subj,
                     char *buf, size_t buf_size)
{
    const char *fmt = NULL;
    if      (strcmp(mn, "js")  == 0) fmt = negate ? "%s >= 0" : "%s < 0";
    else if (strcmp(mn, "jns") == 0) fmt = negate ? "%s < 0"  : "%s >= 0";
    else if (strcmp(mn, "jo")  == 0) fmt = negate ? "!overflow(%s)" : "overflow(%s)";
    else if (strcmp(mn, "jno") == 0) fmt = negate ? "overflow(%s)"  : "!overflow(%s)";
    else if (strcmp(mn, "jp")  == 0 || strcmp(mn, "jpe") == 0)
                                     fmt = negate ? "!parity(%s)" : "parity(%s)";
    else if (strcmp(mn, "jnp") == 0 || strcmp(mn, "jpo") == 0)
                                     fmt = negate ? "parity(%s)" : "!parity(%s)";
    else if (strcmp(mn, "jc")  == 0) fmt = negate ? "!carry(%s)" : "carry(%s)";
    else if (strcmp(mn, "jnc") == 0) fmt = negate ? "carry(%s)"  : "!carry(%s)";
    if (!fmt) return 0;
    snprintf(buf, buf_size, fmt, subj);
    return 1;
}

static void format_cond(const InsnList *insns, const BasicBlock *blk,
                        int negate, char *buf, size_t buf_size)
{
    buf[0] = '\0';
    if (!blk || blk->insn_count == 0) { snprintf(buf, buf_size, "0"); return; }

    const DecodedInsn *last = &insns->insns[blk->insn_first + blk->insn_count - 1];
    if (!last->mnemonic[0] || last->mnemonic[0] != 'j' ||
        strcmp(last->mnemonic, "jmp") == 0) {
        snprintf(buf, buf_size, "0 /* nao-JCC: %s */", last->mnemonic);
        return;
    }

    FlagSetter kind;
    const DecodedInsn *fs = find_flag_setter(insns, blk, &kind);

    /* DEBUG: mostrar o que find_flag_setter encontrou */
    // if (strcmp(last->mnemonic, "jns") == 0) {
    //     fprintf(stderr, "[DEBUG] jns em block_%u, insn_count=%u\n", 
    //             blk->start_va, blk->insn_count);
    //     fprintf(stderr, "[DEBUG] find_flag_setter retornou kind=%d, fs=%p\n", 
    //             kind, (void*)fs);
    //     if (fs) {
    //         fprintf(stderr, "[DEBUG] fs->mnemonic='%s'\n", fs->mnemonic);
    //     } else {
    //         fprintf(stderr, "[DEBUG] fs=NULL — listando instruções do bloco:\n");
    //         for (uint32_t i = 0; i < blk->insn_count; i++) {
    //             const DecodedInsn *in = &insns->insns[blk->insn_first + i];
    //             fprintf(stderr, "  [%u] %s %s\n", i, in->mnemonic, in->op_str);
    //         }
    //     }
    // }
    
    char subj[128];
    flag_subject(fs, kind, subj, sizeof(subj));
    
    /* DEBUG TEMPORÁRIO */
    // if (strcmp(last->mnemonic, "jns") == 0) {
    //     fprintf(stderr, "[DEBUG] subj='%s'\n", subj);
    // }
    
    /* JCC de flag puro: precisa de sujeito */
    if (!subj[0]) {
        char probe[8];
        if (flag_pred(last->mnemonic, negate, "x", probe, sizeof(probe))) {
            snprintf(buf, buf_size, "0 /* %s sem flag-setter */", last->mnemonic);
            return;
        }
    } else if (flag_pred(last->mnemonic, negate, subj, buf, buf_size)) {
        return;
    }

    /* Relacional/igualdade: exige cmp/test */
    const char *op = negate ? jcc_op_negated(last->mnemonic)
                            : jcc_op_raw(last->mnemonic);
    if (!op) {
        snprintf(buf, buf_size, "0 /* JCC desconhecido: %s */", last->mnemonic);
        return;
    }
    if (kind != FS_CMP && kind != FS_TEST) {
        snprintf(buf, buf_size, "0 /* %s sem cmp/test */", last->mnemonic);
        return;
    }

    const char *comma = strrchr(fs->op_str, ',');
    if (!comma) { snprintf(buf, buf_size, "%s %s 0", fs->op_str, op); return; }

    int lhs_len = (int)(comma - fs->op_str);
    while (lhs_len > 0 && fs->op_str[lhs_len-1] == ' ') lhs_len--;
    const char *rhs = comma + 1;
    while (*rhs == ' ') rhs++;

    if (kind == FS_TEST && (size_t)lhs_len == strlen(rhs) &&
        strncmp(fs->op_str, rhs, (size_t)lhs_len) == 0) {
        snprintf(buf, buf_size, "%.*s %s 0", lhs_len, fs->op_str, op);
    } else {
        snprintf(buf, buf_size, "%.*s %s %s", lhs_len, fs->op_str, op, rhs);
    }
}

static int block_has_self_edge(const CFG *cfg, uint32_t b)
{
    const BasicBlock *blk = &cfg->blocks[b];
    for (uint32_t i = 0; i < blk->succ_count; i++)
        if (blk->succ_idx[i] == b) return 1;
    return 0;
}

static int is_loop_header(const CFG *cfg, const DominatorTree *dt, uint32_t h)
{
    if (block_has_self_edge(cfg, h)) return 1;
    for (uint32_t b = 0; b < cfg->block_count; b++) {
        if (b == h) continue;
        const BasicBlock *blk = &cfg->blocks[b];
        for (uint32_t i = 0; i < blk->succ_count; i++)
            if (blk->succ_idx[i] == h && dom_dominates(dt, h, b)) return 1;
    }
    return 0;
}

static int classify_loop_blocks(const CFG *cfg, const DominatorTree *dt,
                                uint32_t header, LoopClassification *lc)
{
    if (!cfg || !dt || !lc) return -1;
    memset(lc, 0, sizeof(*lc));
    
    uint8_t *in_loop = (uint8_t *)calloc(cfg->block_count, 1);
    uint32_t *queue = (uint32_t *)malloc(cfg->block_count * sizeof(uint32_t));
    if (!in_loop || !queue) { free(in_loop); free(queue); return -1; }
    
    uint32_t qh = 0, qt = 0;
    queue[qt++] = header;
    in_loop[header] = 1;
    
    while (qh < qt) {
        uint32_t cur = queue[qh++];
        const BasicBlock *blk = &cfg->blocks[cur];
        
        for (uint32_t i = 0; i < blk->pred_count; i++) {
            uint32_t pred = blk->pred_idx[i];
            if (!in_loop[pred] && dom_dominates(dt, header, pred)) {
                in_loop[pred] = 1;
                queue[qt++] = pred;
            }
        }
    }
    
    lc->exits = (uint32_t *)malloc(cfg->block_count * sizeof(uint32_t));
    lc->body = (uint32_t *)malloc(cfg->block_count * sizeof(uint32_t));
    if (!lc->exits || !lc->body) {
        free(in_loop); free(queue);
        free(lc->exits); free(lc->body);
        return -1;
    }
    
    lc->latch = INVALID_BLOCK;
    lc->n_exits = 0;
    lc->n_body = 0;
    
    for (uint32_t b = 0; b < cfg->block_count; b++) {
        if (!in_loop[b]) continue;
        
        const BasicBlock *blk = &cfg->blocks[b];
        int has_back_edge = 0;
        int has_exit = 0;
        
        for (uint32_t i = 0; i < blk->succ_count; i++) {
            uint32_t succ = blk->succ_idx[i];
            if (succ == header) {
                has_back_edge = 1;
            } else if (!in_loop[succ]) {
                has_exit = 1;
            }
        }
        
        if (has_back_edge) {
            lc->latch = b;
        } else if (has_exit) {
            lc->exits[lc->n_exits++] = b;
        } else {
            lc->body[lc->n_body++] = b;
        }
    }
    
    free(in_loop);
    free(queue);
    return 0;
}

static void free_loop_classification(LoopClassification *lc)
{
    if (!lc) return;
    free(lc->exits);
    free(lc->body);
    lc->exits = NULL;
    lc->body = NULL;
}

static uint32_t loop_body_succ(const CFG *cfg, uint32_t h)
{
    const BasicBlock *hb = &cfg->blocks[h];
    for (uint32_t s = 0; s < hb->succ_count; s++) {
        uint32_t cand = hb->succ_idx[s];
        if (cand == h || cand >= cfg->block_count) continue;
        
        uint8_t *visited = (uint8_t *)calloc(cfg->block_count, 1);
        uint32_t *q = (uint32_t *)malloc(cfg->block_count * sizeof(uint32_t));
        if (!visited || !q) { free(visited); free(q); continue; }
        
        uint32_t qh = 0, qt = 0;
        q[qt++] = cand; visited[cand] = 1;
        int hit = 0;
        
        while (qh < qt) {
            uint32_t cur = q[qh++];
            const BasicBlock *cb = &cfg->blocks[cur];
            for (uint32_t i = 0; i < cb->succ_count; i++) {
                uint32_t t = cb->succ_idx[i];
                if (t == h) { hit = 1; break; }
                if (t < cfg->block_count && !visited[t]) {
                    visited[t] = 1; q[qt++] = t;
                }
            }
            if (hit) break;
        }
        free(visited); free(q);
        if (hit) return cand;
    }
    return INVALID_BLOCK;
}

static uint32_t find_join(const CFG *cfg, const DominatorTree *dt, uint32_t b)
{
    const BasicBlock *bb = &cfg->blocks[b];
    if (bb->succ_count != 2) return INVALID_BLOCK;
    
    uint32_t T = bb->succ_idx[1], F = bb->succ_idx[0];
    if (T == F) return T;
    
    uint8_t *reach = (uint8_t *)calloc(cfg->block_count, 1);
    uint32_t *q = (uint32_t *)malloc(cfg->block_count * sizeof(uint32_t));
    if (!reach || !q) { free(reach); free(q); return INVALID_BLOCK; }
    
    uint32_t qh = 0, qt = 0;
    q[qt++] = T; reach[T] = 1;
    while (qh < qt) {
        uint32_t c = q[qh++];
        const BasicBlock *cb = &cfg->blocks[c];
        for (uint32_t i = 0; i < cb->succ_count; i++) {
            uint32_t s = cb->succ_idx[i];
            if (!reach[s]) { reach[s] = 1; q[qt++] = s; }
        }
    }
    
    uint32_t join = INVALID_BLOCK;
    uint32_t b_rpo = INVALID_BLOCK;
    for (uint32_t r = 0; r < dt->nblocks; r++)
        if (dt->rpo[r] == b) { b_rpo = r; break; }
    
    qh = 0; qt = 0;
    uint8_t *seenF = (uint8_t *)calloc(cfg->block_count, 1);
    if (!seenF) { free(reach); free(q); return INVALID_BLOCK; }
    
    q[qt++] = F; seenF[F] = 1;
    while (qh < qt) {
        uint32_t c = q[qh++];
        const BasicBlock *cb = &cfg->blocks[c];
        for (uint32_t i = 0; i < cb->succ_count; i++) {
            uint32_t s = cb->succ_idx[i];
            if (!seenF[s]) { seenF[s] = 1; q[qt++] = s; }
        }
    }
    
    for (uint32_t r = b_rpo + 1; r < dt->nblocks; r++) {
        uint32_t cand = dt->rpo[r];
        if (reach[cand] && seenF[cand]) { join = cand; break; }
    }
    
    free(reach); free(seenF); free(q);
    return join;
}

static int detect_tail_split(const CFG *cfg, const InsnList *insns, uint32_t h,
                             uint32_t *out_first, uint32_t *out_count)
{
    const BasicBlock *hb = &cfg->blocks[h];
    if (hb->insn_count < 2) return 0;
    
    uint32_t last_i = hb->insn_first + hb->insn_count - 1;
    const DecodedInsn *last = &insns->insns[last_i];
    if (!last->mnemonic[0] || last->mnemonic[0] != 'j') return 0;
    if (strcmp(last->mnemonic, "jmp") == 0) return 0;
    
    const DecodedInsn *prev = &insns->insns[last_i - 1];
    if (!prev->mnemonic[0]) return 0;
    if (strcmp(prev->mnemonic, "cmp") != 0 && strcmp(prev->mnemonic, "test") != 0) return 0;
    
    *out_first = last_i - 1;
    *out_count = 2;
    return 1;
}

static StmtNode *structure_if(BuildCtx *ctx, uint32_t b)
{
    uint32_t join = find_join(ctx->cfg, ctx->dt, b);
    if (join == INVALID_BLOCK) {
        ctx->sf->n_unstructured++;
        if (!ctx->sf->fallback_reason[0])
            snprintf(ctx->sf->fallback_reason, sizeof(ctx->sf->fallback_reason), "if sem join em block_%u", b);
        StmtNode *n = arena_alloc(ctx->sf);
        n->kind = STMT_UNSTRUCTURED; n->block_idx = b;
        n->unstructured.failed_block = b;
        snprintf(n->unstructured.reason, sizeof(n->unstructured.reason), "no-join");
        return n;
    }
    
    uint32_t taken = ctx->cfg->blocks[b].succ_idx[1];
    uint32_t fallthrough = ctx->cfg->blocks[b].succ_idx[0];
    char cond[256];
    format_cond(ctx->insns, &ctx->cfg->blocks[b], 0, cond, sizeof(cond));
    
    ctx->consumed[b] = 1;
    
    uint32_t stop_then[1] = { join }; uint32_t then_end;
    StmtNode *then_nodes = structure_range(ctx, taken, stop_then, 1, &then_end);
    
    StmtNode *else_nodes = NULL;
    if (fallthrough != join) {
        uint32_t stop_else[1] = { join }; uint32_t else_end;
        else_nodes = structure_range(ctx, fallthrough, stop_else, 1, &else_end);
    }
    
    StmtNode *n = arena_alloc(ctx->sf);
    n->kind = STMT_IF; n->block_idx = b; n->next_block = join;
    snprintf(n->if_stmt.cond, sizeof(n->if_stmt.cond), "%s", cond);
    n->if_stmt.then_branch = then_nodes;
    n->if_stmt.else_branch = else_nodes;
    n->if_stmt.join_block = join;
    ctx->sf->n_ifs++;
    return n;
}

static StmtNode *structure_loop(BuildCtx *ctx, uint32_t h, int is_do_while)
{
    const BasicBlock *hb = &ctx->cfg->blocks[h];
    
    if (is_do_while) {
        uint32_t exit = INVALID_BLOCK;
        for (uint32_t i = 0; i < hb->succ_count; i++)
            if (hb->succ_idx[i] != h) { exit = hb->succ_idx[i]; break; }
            
        uint32_t tail_first = 0, tail_count = 0;
        if (exit == INVALID_BLOCK || !detect_tail_split(ctx->cfg, ctx->insns, h, &tail_first, &tail_count)) {
            ctx->sf->n_unstructured++;
            if (!ctx->sf->fallback_reason[0])
                snprintf(ctx->sf->fallback_reason, sizeof(ctx->sf->fallback_reason), "do-while não reconhecido em block_%u", h);
            StmtNode *n = arena_alloc(ctx->sf);
            n->kind = STMT_UNSTRUCTURED; n->block_idx = h;
            n->unstructured.failed_block = h;
            snprintf(n->unstructured.reason, sizeof(n->unstructured.reason), "do-while-no-tail");
            return n;
        }
        
        char cond[256];
        format_cond(ctx->insns, hb, 0, cond, sizeof(cond));
        
        uint32_t body_count = tail_first - hb->insn_first;
        StmtNode *body = NULL;
        if (body_count > 0) {
            body = arena_alloc(ctx->sf);
            body->kind = STMT_EXPR; body->block_idx = h;
            body->expr.insn_first = hb->insn_first;
            body->expr.insn_count = body_count;
        }
        
        StmtNode *n = arena_alloc(ctx->sf);
        n->kind = STMT_DO_WHILE; n->block_idx = h; n->next_block = exit;
        snprintf(n->loop.cond, sizeof(n->loop.cond), "%s", cond);
        n->loop.body = body; n->loop.header_block = h;
        n->loop.exit_block = exit; n->loop.tail_split = 1;
        n->loop.tail_insn_first = tail_first;
        n->loop.tail_insn_count = tail_count;
        n->loop.is_for = 0;
        
        ctx->consumed[h] = 1; ctx->sf->n_loops++;
        return n;
    }
    
    LoopClassification lc;
    if (classify_loop_blocks(ctx->cfg, ctx->dt, h, &lc) != 0) {
        ctx->sf->n_unstructured++;
        if (!ctx->sf->fallback_reason[0])
            snprintf(ctx->sf->fallback_reason, sizeof(ctx->sf->fallback_reason), "classificação do loop falhou em block_%u", h);
        StmtNode *n = arena_alloc(ctx->sf);
        n->kind = STMT_UNSTRUCTURED; n->block_idx = h;
        n->unstructured.failed_block = h;
        snprintf(n->unstructured.reason, sizeof(n->unstructured.reason), "classify-failed");
        return n;
    }
    
    if (lc.n_exits > 1) {
        ctx->sf->n_unstructured++;
        if (!ctx->sf->fallback_reason[0])
            snprintf(ctx->sf->fallback_reason, sizeof(ctx->sf->fallback_reason),
                     "loop com %u exits múltiplos em block_%u", lc.n_exits, h);
        StmtNode *n = arena_alloc(ctx->sf);
        n->kind = STMT_UNSTRUCTURED; n->block_idx = h;
        n->unstructured.failed_block = h;
        snprintf(n->unstructured.reason, sizeof(n->unstructured.reason), "loop-exits-multiplos");
        free_loop_classification(&lc);
        return n;
    }
    
    uint32_t body_start = loop_body_succ(ctx->cfg, h);
    if (body_start == INVALID_BLOCK) {
        free_loop_classification(&lc);
        ctx->sf->n_unstructured++;
        if (!ctx->sf->fallback_reason[0])
            snprintf(ctx->sf->fallback_reason, sizeof(ctx->sf->fallback_reason), "while sem body em block_%u", h);
        StmtNode *n = arena_alloc(ctx->sf);
        n->kind = STMT_UNSTRUCTURED; n->block_idx = h;
        n->unstructured.failed_block = h;
        snprintf(n->unstructured.reason, sizeof(n->unstructured.reason), "while-no-body");
        return n;
    }
    
    uint32_t exit = INVALID_BLOCK;
    for (uint32_t i = 0; i < hb->succ_count; i++)
        if (hb->succ_idx[i] != body_start) { exit = hb->succ_idx[i]; break; }
        
    int negate = (body_start == hb->succ_idx[0]);
    char cond[256];
    format_cond(ctx->insns, hb, negate, cond, sizeof(cond));
    
    ctx->consumed[h] = 1;
    
    uint32_t stop_h[1] = { h }; uint32_t body_end;
    StmtNode *body_nodes = structure_range(ctx, body_start, stop_h, 1, &body_end);
    
    /* B2a: Heurística para for canônico */
    int is_for = 0;
    if (body_nodes) {
        /* Encontra o último bloco do body */
        StmtNode *last = body_nodes;
        while (last->next) last = last->next;
        
        /* Verifica se o último bloco tem back-edge pro header */
        if (last->kind == STMT_EXPR) {
            uint32_t last_b = last->block_idx;
            const BasicBlock *last_blk = &ctx->cfg->blocks[last_b];
            
            /* Se o último bloco pula de volta para o header */
            if (last_blk->succ_count == 1 && last_blk->succ_idx[0] == h) {
                /* Verifica se há incremento de variável local no último bloco */
                for (uint32_t i = 0; i < last_blk->insn_count; i++) {
                    const DecodedInsn *in = &ctx->insns->insns[last_blk->insn_first + i];
                    if (!in->mnemonic[0]) continue;
                    
                    /* Procura por "add dword ptr [rbp - X], 1" ou "inc dword ptr [rbp - X]" */
                    if ((strncmp(in->mnemonic, "add", 3) == 0 || 
                         strncmp(in->mnemonic, "inc", 3) == 0) &&
                        strstr(in->op_str, "[rbp -") != NULL) {
                        is_for = 1;
                        break;
                    }
                }
            }
        }
    }
    
    /* B2b.1: Se é for, criar STMT_FOR com placeholders */
    if (is_for) {
        StmtNode *n = arena_alloc(ctx->sf);
        n->kind = STMT_FOR; n->block_idx = h; n->next_block = exit;
        snprintf(n->for_stmt.init, sizeof(n->for_stmt.init), "/* init */");
        snprintf(n->for_stmt.cond, sizeof(n->for_stmt.cond), "%s", cond);
        snprintf(n->for_stmt.step, sizeof(n->for_stmt.step), "/* step */");
        n->for_stmt.body = body_nodes;
        n->for_stmt.header_block = h;
        n->for_stmt.exit_block = exit;
        ctx->sf->n_fors++;
        free_loop_classification(&lc);
        return n;
    }
    
    free_loop_classification(&lc);
    
    StmtNode *n = arena_alloc(ctx->sf);
    n->kind = STMT_WHILE; n->block_idx = h; n->next_block = exit;
    snprintf(n->loop.cond, sizeof(n->loop.cond), "%s", cond);
    n->loop.body = body_nodes; n->loop.header_block = h;
    n->loop.exit_block = exit; n->loop.tail_split = 0;
    n->loop.is_for = 0;
    ctx->sf->n_loops++;
    return n;
}

static StmtNode *structure_block(BuildCtx *ctx, uint32_t b)
{
    if (is_loop_header(ctx->cfg, ctx->dt, b)) {
        return structure_loop(ctx, b, block_has_self_edge(ctx->cfg, b));
    }
    
    const BasicBlock *blk = &ctx->cfg->blocks[b];
    
    if (blk->succ_count == 2) return structure_if(ctx, b);
    
    if (blk->succ_count == 0) {
        StmtNode *n = arena_alloc(ctx->sf);
        n->kind = STMT_RETURN; n->block_idx = b; n->next_block = INVALID_BLOCK;
        n->return_stmt.has_imm = 0; n->return_stmt.imm = 0;
        return n;
    }
    
    StmtNode *n = arena_alloc(ctx->sf);
    n->kind = STMT_EXPR; n->block_idx = b;
    n->next_block = blk->succ_idx[0];
    n->expr.insn_first = blk->insn_first;
    n->expr.insn_count = blk->insn_count;
    return n;
}

static StmtNode *structure_range(BuildCtx *ctx, uint32_t start,
                                 const uint32_t *stop, uint32_t nstop,
                                 uint32_t *out_end)
{
    StmtNode *first = NULL, **tail = &first;
    uint32_t cur = start;
    
    while (cur != INVALID_BLOCK && cur < ctx->cfg->block_count) {
        int hit_stop = 0;
        for (uint32_t i = 0; i < nstop; i++) if (stop[i] == cur) { hit_stop = 1; break; }
        if (hit_stop || ctx->consumed[cur]) break;
        
        StmtNode *n = structure_block(ctx, cur);
        if (!n) break;
        
        *tail = n; tail = &n->next;
        ctx->consumed[cur] = 1;
        
        if (n->kind == STMT_UNSTRUCTURED || n->kind == STMT_RETURN) break;
        cur = n->next_block;
    }
    
    if (out_end) *out_end = cur;
    return first;
}

int structure_build(const CFG *sub_cfg,
                    const DominatorTree *dt,
                    const InsnList *insns,
                    const FunctionEntry *fe,
                    const FileReader *fr,
                    const PreIR *ir,
                    StructuredFunc *out,
                    char *err_buf, size_t err_buf_size)
{
    if (!sub_cfg || !dt || !fe || !insns || !out) {
        if (err_buf) snprintf(err_buf, err_buf_size, "structure_build: arg nulo");
        return -1;
    }
    
    memset(out, 0, sizeof(*out));
    out->fe = fe;
    
    uint8_t *consumed = (uint8_t *)calloc(sub_cfg->block_count, 1);
    if (!consumed) {
        if (err_buf) snprintf(err_buf, err_buf_size, "calloc consumed");
        return -1;
    }
    
    BuildCtx ctx = {0};
    ctx.cfg = sub_cfg; ctx.dt = dt; ctx.fe = fe;
    ctx.insns = insns; ctx.fr = fr; ctx.ir = ir;
    ctx.sf = out; ctx.consumed = consumed;
    
    uint32_t entry = 0;
    for (uint32_t r = 0; r < dt->nblocks; r++)
        if (dt->reachable[dt->rpo[r]]) { entry = dt->rpo[r]; break; }
    
    StmtNode *root = arena_alloc(out);
    if (!root) {
        free(consumed);
        if (err_buf) snprintf(err_buf, err_buf_size, "arena alloc");
        return -1;
    }
    
    root->kind = STMT_BLOCK; root->block_idx = entry;
    uint32_t end_block;
    root->block.first = structure_range(&ctx, entry, NULL, 0, &end_block);
    out->body = root;
    
    free(consumed);
    
    if (out->n_unstructured > 0) {
        if (err_buf) snprintf(err_buf, err_buf_size, "unstructured: %s", out->fallback_reason);
        return -1;
    }
    
    return 0;
}

void structure_free(StructuredFunc *sf)
{
    if (!sf) return;
    free(sf->arena);
    sf->arena = NULL;
    sf->arena_cap = sf->arena_used = 0;
    sf->body = NULL;
}
