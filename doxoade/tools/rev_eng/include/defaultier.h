#ifndef DEFAULTIER_H
#define DEFAULTIER_H

#include "cfg.h"
#include "disasm.h"
#include "functions.h"
#include "dominators.h"
#include "pre_ir.h"
#include "file_reader.h"
#include <stdio.h>

typedef struct {
    int emit_comments;       
    int raw_fallback;        
    int structured_mode;
    const char *target_func; 
    uint64_t target_va;      
} DefaultierOptions;

int defaultier_decompile_function(const CFG *sub_cfg,
                                  const DominatorTree *dt,
                                  const FunctionEntry *fe,
                                  const InsnList *insns,
                                  const FileReader *fr,
                                  const PreIR *ir,
                                  const DefaultierOptions *opts,
                                  FILE *out,
                                  char *err_buf, size_t err_buf_size);

int defaultier_run(const FileReader *fr,
                   const InsnList *insns,
                   const CFG *cfg,
                   const FunctionList *fl,
                   const PreIR *ir,
                   const DefaultierOptions *opts,
                   FILE *out,
                   char *err_buf, size_t err_buf_size);

#endif
