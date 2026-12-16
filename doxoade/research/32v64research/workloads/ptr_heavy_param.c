#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "fnv.h"

#define N_PASSES 10

typedef struct Node {
    int32_t valor;
    struct Node *prox;
} Node;

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "uso: %s <M_NOS>\n", argv[0]); return 1; }
    int m_nos = atoi(argv[1]);
    if (m_nos <= 0) { fprintf(stderr, "M_NOS invalido\n"); return 1; }

    Node *head = NULL;
    for (int i = 0; i < m_nos; i++) {
        Node *n = malloc(sizeof(Node));
        if (!n) { fprintf(stderr, "malloc falhou em %d\n", i); return 1; }
        n->valor = i;
        n->prox = head;
        head = n;
    }

    int64_t soma = 0;
    for (int p = 0; p < N_PASSES; p++)
        for (Node *n = head; n; n = n->prox)
            soma += n->valor;

    while (head) { Node *t = head->prox; free(head); head = t; }

    uint64_t cs = checksum_from_int((uint64_t)soma);
    printf("checksum=0x%016llx\n", (unsigned long long)cs);
    return 0;
}
