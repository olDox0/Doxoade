#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "fnv.h"

#define WINDOW 1024

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "uso: %s <TAM> <TIPO> (tipo: 32, 16, 8)\n", argv[0]);
        return 1;
    }
    int tam = atoi(argv[1]);
    int tipo = atoi(argv[2]);
    if (tam <= 0 || (tipo != 32 && tipo != 16 && tipo != 8)) {
        fprintf(stderr, "parametros invalidos\n");
        return 1;
    }

    int64_t soma_total = 0;
    int n_janelas = tam / WINDOW;

    if (tipo == 32) {
        int32_t *arr = malloc(tam * sizeof(int32_t));
        if (!arr) return 1;
        for (int i = 0; i < tam; i++) arr[i] = (int32_t)((i * 2654435761u) & 0x7FFFFFFF);
        for (int w = 0; w < n_janelas; w++) {
            int64_t s = 0;
            for (int i = 0; i < WINDOW; i++) s += arr[w * WINDOW + i];
            soma_total += s;
        }
        free(arr);
    } else if (tipo == 16) {
        int16_t *arr = malloc(tam * sizeof(int16_t));
        if (!arr) return 1;
        for (int i = 0; i < tam; i++) arr[i] = (int16_t)((i * 2654435761u) & 0x7FFF);
        for (int w = 0; w < n_janelas; w++) {
            int64_t s = 0;
            for (int i = 0; i < WINDOW; i++) s += arr[w * WINDOW + i];
            soma_total += s;
        }
        free(arr);
    } else {
        int8_t *arr = malloc(tam * sizeof(int8_t));
        if (!arr) return 1;
        for (int i = 0; i < tam; i++) arr[i] = (int8_t)((i * 2654435761u) & 0x7F);
        for (int w = 0; w < n_janelas; w++) {
            int64_t s = 0;
            for (int i = 0; i < WINDOW; i++) s += arr[w * WINDOW + i];
            soma_total += s;
        }
        free(arr);
    }

    uint64_t cs = checksum_from_int((uint64_t)soma_total);
    printf("checksum=0x%016llx\n", (unsigned long long)cs);
    return 0;
}
