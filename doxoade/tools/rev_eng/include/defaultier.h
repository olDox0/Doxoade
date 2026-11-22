#ifndef DEFAULTIER_H
#define DEFAULTIER_H

#include "cfg.h"
#include "disasm.h"
#include "functions.h"
#include "dominators.h"
#include "pre_ir.h"
#include <stdio.h>

typedef struct {
    int emit_comments;       /* 1 = emite VAs e instruções assembly como comentários */
    int raw_fallback;        /* 1 = emite goto rotulado para blocos não estruturáveis */
    int structured_mode;
    const char *target_func; /* Nome da função específica ou NULL para todas */
    uint64_t target_va;      /* VA da função específica (se target_func for número/hex) */
} DefaultierOptions;

/* Descompila uma única função isolada (sub-CFG + DominatorTree local) */
int defaultier_decompile_function(const CFG *sub_cfg,
                                  const DominatorTree *dt,
                                  const FunctionEntry *fe,
                                  const InsnList *insns,
                                  const PreIR *ir,
                                  const DefaultierOptions *opts,
                                  FILE *out,
                                  char *err_buf, size_t err_buf_size);

/* Orquestrador global: itera funções da FunctionList e processa cada sub-CFG */
int defaultier_run(const InsnList *insns,
                   const CFG *cfg,
                   const FunctionList *fl,
                   const PreIR *ir,
                   const DefaultierOptions *opts,
                   FILE *out,
                   char *err_buf, size_t err_buf_size);

#endif
