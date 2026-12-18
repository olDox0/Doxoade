#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define M_NOS    100000
#define N_PASSES 10

typedef struct Node {
    int32_t valor;
    struct Node *prox;
} Node;

static uint64_t fnv1a_64(const uint8_t *data, size_t len) {
    uint64_t h = 0xcbf29ce484222325ULL;
    for (size_t i = 0; i < len; i++) { h ^= data[i]; h *= 0x100000001b3ULL; }
    return h;
}

static uint64_t checksum_from_int(uint64_t v) {
    uint8_t buf[8];
    for (int i = 0; i < 8; i++) buf[i] = (uint8_t)(v >> (8 * i));
    return fnv1a_64(buf, 8);
}

int main(void) {
    Node *head = NULL;
    for (int i = 0; i < M_NOS; i++) {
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
    printf("checksum=0x%016llx\n", (unsigned long long)cs);
    return 0;
}
