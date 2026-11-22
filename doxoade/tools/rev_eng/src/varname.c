#include "varname.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>

void varname_init(VarNameMap *m)
{
    if (!m) return;
    memset(m, 0, sizeof(*m));
    static const struct { int32_t off; const char *name; } arg_table[] = {
        { 0x10, "arg_0" }, { 0x18, "arg_1" }, { 0x20, "arg_2" }, { 0x28, "arg_3" },
    };
    for (size_t i = 0; i < sizeof(arg_table)/sizeof(arg_table[0]); i++) {
        m->args[i].offset = arg_table[i].off;
        snprintf(m->args[i].name, VARNAME_NAME_LEN, "%s", arg_table[i].name);
    }
    m->n_args = 4;
}

static const char *find_arg(const VarNameMap *m, int32_t offset)
{
    for (uint32_t i = 0; i < m->n_args; i++)
        if (m->args[i].offset == offset) return m->args[i].name;
    return NULL;
}

static const char *find_local(const VarNameMap *m, int32_t offset)
{
    for (uint32_t i = 0; i < m->n_locals; i++)
        if (m->locals[i].offset == offset) return m->locals[i].name;
    return NULL;
}

void varname_register_local(VarNameMap *m, int32_t offset)
{
    if (!m) return;
    if (find_local(m, offset)) return;
    if (m->n_locals >= VARNAME_MAX_LOCALS) return;
    m->locals[m->n_locals].offset = offset;
    snprintf(m->locals[m->n_locals].name, VARNAME_NAME_LEN, "local_%u", m->n_locals);
    m->n_locals++;
}

/* Substitua a função try_parse_rbp_ref inteira por esta: */
static size_t try_parse_rbp_ref(const char *p, char *out, size_t out_size, size_t *out_spaces)
{
    const char *start = p;
    size_t spaces = 0;
    while (*p == ' ') { p++; spaces++; }
    if (out_spaces) *out_spaces = spaces;

    if (*p != '[') return 0;
    p++;
    while (*p == ' ') p++;

    int is_rbp = 0;
    if (strncmp(p, "rbp", 3) == 0) { is_rbp = 1; p += 3; }
    else if (strncmp(p, "ebp", 3) == 0) { is_rbp = 1; p += 3; }
    else return 0;
    (void)is_rbp;

    while (*p == ' ') p++;

    int sign = 0;
    if (*p == '+') { sign = 1; p++; }
    else if (*p == '-') { sign = -1; p++; }
    else return 0;

    while (*p == ' ') p++;

    if (!isdigit((unsigned char)*p) && *p != '0') return 0;
    char numbuf[32];
    size_t ni = 0;
    if (p[0] == '0' && (p[1] == 'x' || p[1] == 'X')) {
        numbuf[ni++] = p[0]; numbuf[ni++] = p[1]; p += 2;
        while (isxdigit((unsigned char)*p) && ni < sizeof(numbuf)-1) numbuf[ni++] = *p++;
    } else {
        while (isdigit((unsigned char)*p) && ni < sizeof(numbuf)-1) numbuf[ni++] = *p++;
    }
    numbuf[ni] = '\0';

    while (*p == ' ') p++;

    if (*p != ']') return 0;
    p++;

    long val = strtol(numbuf, NULL, 0);
    int32_t offset = (int32_t)(sign < 0 ? -val : val);

    snprintf(out, out_size, "@@VARNAME:%d:@@", (int)offset);
    return (size_t)(p - start);
}

int varname_format_operand(const VarNameMap *m, const char *op_str, char *out, size_t out_size)
{
    if (!m || !op_str || !out || out_size == 0) return -1;
    VarNameMap *mm = (VarNameMap *)m;
    const char *src = op_str;
    char *dst = out;
    char *dst_end = out + out_size - 1;

    while (*src && dst < dst_end) {
        size_t spaces = 0;
        char placeholder[64];
        size_t consumed = try_parse_rbp_ref(src, placeholder, sizeof(placeholder), &spaces);

        if (consumed > 0) {
            int offset = 0;
            if (sscanf(placeholder, "@@VARNAME:%d:@@", &offset) == 1) {
                const char *name = NULL;
                if (offset > 0) {
                    name = find_arg(mm, offset);
                    if (!name) { memcpy(dst, src, consumed); dst += consumed; src += consumed; continue; }
                } else if (offset < 0) {
                    int32_t abs_off = -offset;
                    name = find_local(mm, abs_off);
                    if (!name) { varname_register_local(mm, abs_off); name = find_local(mm, abs_off); }
                }

                if (name) {
                    size_t nlen = strlen(name);
                    if (dst + spaces + nlen + 2 >= dst_end) break;
                    for (size_t i = 0; i < spaces; i++) *dst++ = ' '; /* Repõe o espaço original */
                    *dst++ = '[';
                    memcpy(dst, name, nlen);
                    dst += nlen;
                    *dst++ = ']';
                    src += consumed;
                    continue;
                }
            }
        }
        *dst++ = *src++;
    }
    *dst = '\0';
    return 0;
}
