#ifndef VARNAME_H
#define VARNAME_H

#include <stdint.h>
#include <stddef.h>

#define VARNAME_MAX_LOCALS 64
#define VARNAME_MAX_ARGS    4
#define VARNAME_NAME_LEN   32

typedef struct {
    int32_t  offset;
    char     name[VARNAME_NAME_LEN];
} VarNameEntry;

typedef struct {
    VarNameEntry args[VARNAME_MAX_ARGS];
    uint32_t     n_args;
    VarNameEntry locals[VARNAME_MAX_LOCALS];
    uint32_t     n_locals;
} VarNameMap;

void varname_init(VarNameMap *m);
int varname_format_operand(const VarNameMap *m, const char *op_str, char *out, size_t out_size);
void varname_register_local(VarNameMap *m, int32_t offset);

#endif
