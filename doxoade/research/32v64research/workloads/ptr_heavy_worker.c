#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "fnv.h"

#define N_PASSES 10

typedef struct Node {
    int32_t valor;
    struct Node *prox;
} Node;

int main(void) {
    int m_nos;
    // Lê o tamanho da lista do stdin
    if (scanf("%d", &m_nos) != 1 || m_nos <= 0) {
        fprintf(stderr, "erro: entrada invalida\n");
        return 1;
    }

    Node *head = NULL;
    for (int i = 0; i < m_nos; i++) {
        Node *n = malloc(sizeof(Node));
        if (!n) { fprintf(stderr, "malloc falhou\n"); return 1; }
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
    // Escreve o resultado no stdout
    printf("checksum=0x%016llx\n", (unsigned long long)cs);
    return 0;
}
