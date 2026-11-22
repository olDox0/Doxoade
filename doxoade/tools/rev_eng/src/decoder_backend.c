/* decoder_backend.c — implementação da interface de backend */
#include "decoder_backend.h"

#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#ifdef HAVE_CAPSTONE
#include <capstone/capstone.h>
#include <capstone/x86.h>

/* Traduz cs_insn para DecodedInsn, preenchendo mnemonic/op_str
 * (para fmt_insn) e opcode/reg/imm (para insn_control_flow). */
static int translate_capstone(const cs_insn *ci, uint64_t offset, uint64_t va,
                              DecodedInsn *out)
{
    memset(out, 0, sizeof(*out));
    out->offset = offset;
    out->va = va;
    out->length = (uint8_t)ci->size;
    strncpy(out->mnemonic, ci->mnemonic, sizeof(out->mnemonic) - 1);
    strncpy(out->op_str, ci->op_str, sizeof(out->op_str) - 1);

    /* Fallback: se imediato não foi preenchido pelo Capstone,
     * parsear op_str (formato "0x...") para extrair o alvo.
     * Necessário porque Capstone pode não expor X86_OP_IMM para alguns
     * CALLs, mas coloca o endereço absoluto no op_str. */
    if (out->imm == 0 && out->imm_size == 0 && out->op_str[0] != '\0') {
        const char *p = out->op_str;
        if (p[0] == '0' && (p[1] == 'x' || p[1] == 'X')) {
            out->imm = (int64_t)strtoull(p, NULL, 16);
            out->imm_size = 4;
        }
    }

    if (ci->detail) {
        const cs_x86 *x86 = &ci->detail->x86;

        /* Opcode (para insn_control_flow). */
        if (x86->opcode[0] > 0) {
            out->opcode_len = x86->opcode[0];
            out->opcode = x86->opcode[1];
            if (out->opcode_len == 2) {
                out->opcode = ((uint16_t)0x0F << 8) | x86->opcode[2];
            }
        }

        /* ModRM (para FF /2 = call, FF /4 = jmp indireto). */
        if (x86->encoding.modrm_offset > 0 &&
            (int)x86->encoding.modrm_offset < ci->size) {
            out->modrm = ci->bytes[x86->encoding.modrm_offset];
            out->mod   = (out->modrm >> 6) & 3;
            out->reg   = (out->modrm >> 3) & 7;
            out->rm    = out->modrm & 7;
            out->has_modrm = 1;
        }

        /* Captura RIP-relative memory operand (para anotação de símbolos). */
        for (int i = 0; i < x86->op_count; i++) {
            if (x86->operands[i].type == X86_OP_MEM &&
                x86->operands[i].mem.base == X86_REG_RIP) {
                /* RIP aponta para a próxima instrução. */
                out->rip_target = va + ci->size + x86->operands[i].mem.disp;
                out->has_rip_target = 1;
                break;
            }
        }

        /* Fallback: se imediato não foi preenchido pelo Capstone,
         * parsear op_str (formato "0x...") para extrair o alvo.
         * Necessário porque Capstone não expõe X86_OP_IMM para alguns
         * CALLs, mas coloca o endereço absoluto no op_str. */
        if (out->imm == 0 && out->imm_size == 0 && out->op_str[0] != '\0') {
            const char *p = out->op_str;
            if (p[0] == '0' && (p[1] == 'x' || p[1] == 'X')) {
                out->imm = (int64_t)strtoull(p, NULL, 16);
                out->imm_size = 4;
            }
        }
    }
    return (int)out->length;
}
#endif /* HAVE_CAPSTONE */

#ifdef HAVE_CAPSTONE
static csh g_handle32 = 0;
static csh g_handle64 = 0;

static csh get_handle(DecodeMode mode) {
    csh *h = (mode == DECODE_MODE_32) ? &g_handle32 : &g_handle64;
    if (*h == 0) {
        cs_mode m = (mode == DECODE_MODE_32) ? CS_MODE_32 : CS_MODE_64;
        if (cs_open(CS_ARCH_X86, m, h) != CS_ERR_OK) return 0;
        cs_option(*h, CS_OPT_DETAIL, CS_OPT_ON);
        cs_option(*h, CS_OPT_SYNTAX, CS_OPT_SYNTAX_INTEL);
    }
    return *h;
}
#endif

int decode_one_backend(DecoderBackend backend, DecodeMode mode,
                       const FileReader *fr, uint64_t offset, uint64_t va,
                       DecodedInsn *out,
                       char *err_buf, size_t err_buf_size)
{
    if (backend == BACKEND_NATIVE) {
        int n = decode_one(fr, offset, out, err_buf, err_buf_size);
        if (n > 0) out->va = va;
        return n;
    }
#ifdef HAVE_CAPSTONE
    if (backend == BACKEND_CAPSTONE) {
        csh handle = get_handle(mode);
        if (handle == 0) {
            snprintf(err_buf, err_buf_size, "cs_open falhou (mode=%d)", mode);
            return -1;
        }
        size_t max_bytes = (offset < fr->size) ? (fr->size - offset) : 0;
        if (max_bytes > 15) max_bytes = 15;
        if (max_bytes == 0) {
            snprintf(err_buf, err_buf_size, "offset fora do arquivo");
            return -1;
        }
        cs_insn *ci = cs_malloc(handle);
        if (ci == NULL) {
            snprintf(err_buf, err_buf_size, "cs_malloc falhou");
            return -1;
        }
        const uint8_t *code = fr->data + offset;
        size_t code_size = max_bytes;
        uint64_t address = va;
        int n = 0;
        if (cs_disasm_iter(handle, &code, &code_size, &address, ci)) {
            n = translate_capstone(ci, offset, va, out);
        } else {
            snprintf(err_buf, err_buf_size, "cs_disasm_iter falhou");
        }
        cs_free(ci, 1);
        return (n > 0) ? n : -1;
    }
#else
    if (backend == BACKEND_CAPSTONE) {
        snprintf(err_buf, err_buf_size,
                 "backend Capstone não compilado (defina HAVE_CAPSTONE)");
        return -1;
    }
#endif
    snprintf(err_buf, err_buf_size, "backend desconhecido");
    return -1;
}
