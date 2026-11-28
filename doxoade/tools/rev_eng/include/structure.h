#ifndef STRUCTURE_H
#define STRUCTURE_H

#include "cfg.h"
#include "disasm.h"
#include "dominators.h"
#include "functions.h"
#include "file_reader.h"
#include "pre_ir.h"
#include <stdio.h>
#include <stddef.h>

typedef enum {
    STMT_BLOCK      = 0,
    STMT_IF,
    STMT_WHILE,
    STMT_DO_WHILE,
    STMT_FOR,
    STMT_SWITCH,     /* NOVO */
    STMT_GOTO,
    STMT_RETURN,
    STMT_EXPR,
    STMT_UNSTRUCTURED,
} StmtKind;

typedef struct StmtNode StmtNode;

/* NOVO: Case de switch */
typedef struct {
    int64_t   value;
    uint32_t  target_block;
    StmtNode *body;
} SwitchCase;

struct StmtNode {
    StmtKind   kind;
    StmtNode  *next;
    uint32_t   block_idx;
    uint32_t   next_block;
    union {
        struct {
            StmtNode *first;
        } block;
        struct {
            char      cond[256];
            StmtNode *then_branch;
            StmtNode *else_branch;
            uint32_t  join_block;
        } if_stmt;
        struct {
            char      cond[256];
            StmtNode *body;
            uint32_t  header_block;
            uint32_t  exit_block;
            int       tail_split;
            uint32_t  tail_insn_first;
            uint32_t  tail_insn_count;
            int       is_for;
        } loop;
        struct {
            char      init[256];
            char      cond[256];
            char      step[256];
            StmtNode *body;
            uint32_t  header_block;
            uint32_t  exit_block;
        } for_stmt;
        struct {
            char        expr[256];
            SwitchCase *cases;
            uint32_t    n_cases;
            StmtNode   *default_body;
            uint32_t    switch_block;
        } switch_stmt;
        struct {
            uint32_t  target_block;
        } goto_stmt;
        struct {
            int       has_imm;
            int64_t   imm;
        } return_stmt;
        struct {
            uint32_t  insn_first;
            uint32_t  insn_count;
        } expr;
        struct {
            uint32_t  failed_block;
            char      reason[96];
        } unstructured;
    };
};

typedef struct {
    const FunctionEntry *fe;
    StmtNode            *body;
    StmtNode            *arena;
    uint32_t             arena_cap;
    uint32_t             arena_used;
    uint32_t             n_ifs;
    uint32_t             n_loops;
    uint32_t             n_fors;
    uint32_t             n_switches;  /* NOVO */
    uint32_t             n_gotos;
    uint32_t             n_unstructured;
    char                 fallback_reason[96];
} StructuredFunc;

/* ATUALIZADO: agora recebe FileReader e PreIR */
int  structure_build(const CFG *sub_cfg,
                     const DominatorTree *dt,
                     const InsnList *insns,
                     const FunctionEntry *fe,
                     const FileReader *fr,
                     const PreIR *ir,
                     StructuredFunc *out,
                     char *err_buf, size_t err_buf_size);
void structure_free(StructuredFunc *sf);

#endif
