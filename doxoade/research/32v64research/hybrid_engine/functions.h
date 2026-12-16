#ifndef FUNCTIONS_H
#define FUNCTIONS_H

#include <stdint.h>

#define FUNC_PTR_HEAVY   1
#define FUNC_MEM_BOUND   2
#define FUNC_STREAMING   3

#define OFFSET_CMD     0
#define OFFSET_RESP    sizeof(Command)
#define OFFSET_DATA    (sizeof(Command) + sizeof(Response))

typedef struct {
    int32_t  func_id;
    int32_t  param1;    // Tamanho (m_nos)
    int32_t  param2;    // N_PASSES
    int32_t  param3;    // Aleatoriedade (0 = ordenado, 1 = permutado)
    int32_t  param4;    // Tipo de nó (32 = int32, 64 = int64, 128 = struct grande)
    int32_t  _pad;      // Padding para alinhamento
    uint64_t checksum_esperado;
} Command;

typedef struct {
    uint64_t checksum;
    int64_t  tempo_interno;
    int32_t  status;    // 0 = OK, 1 = erro
} Response;

#endif
