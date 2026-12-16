// doxoade/research/32v64research/workloads/mem_bound.c
#include <stdio.h>
#include <stdint.h>
#include "fnv.h"

#define TAM      1000000
#define N_PASSES 10

static int32_t arr[TAM];

int main(void) {
    for (int i = 0; i < TAM; i++) {
        arr[i] = (int32_t)(((uint32_t)i * 2654435761u) & 0x7FFFFFFF);
    }
    
    int64_t soma = 0;
    for (int p = 0; p < N_PASSES; p++) {
        for (int i = 0; i < TAM; i++) {
            soma += arr[i];
        }
    }
    
    uint64_t cs = checksum_from_int((uint64_t)soma);
    printf("checksum=0x%016llx\n", (unsigned long long)cs);
    return 0;
}
