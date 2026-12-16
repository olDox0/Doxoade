#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "workloads_lib.h"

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

// Nó genérico (ponteiro + valor)
typedef struct Node {
    int64_t valor;
    struct Node *prox;
} Node;

uint64_t run_ptr_heavy(int m_nos, int n_passes, int aleatorio, int tipo) {
    if (m_nos <= 0 || n_passes <= 0) return 0;
    
    // Alocar array de nós
    Node *nodes = malloc(m_nos * sizeof(Node));
    if (!nodes) return 0;
    
    // Criar índices (ordenados ou permutados)
    int *indices = malloc(m_nos * sizeof(int));
    if (!indices) { free(nodes); return 0; }
    for (int i = 0; i < m_nos; i++) indices[i] = i;
    
    if (aleatorio) {
        // Permutação determinística (Fisher-Yates com seed fixa)
        unsigned int seed = 0xDEADBEEF;
        for (int i = m_nos - 1; i > 0; i--) {
            seed = seed * 1103515245 + 12345;
            int j = seed % (i + 1);
            int tmp = indices[i]; indices[i] = indices[j]; indices[j] = tmp;
        }
    }
    
    // Construir lista encadeada
    Node *head = NULL;
    for (int k = 0; k < m_nos; k++) {
        int i = indices[k];
        nodes[i].valor = i;  // Valor determinístico
        nodes[i].prox = head;
        head = &nodes[i];
    }
    
    // Percorrer
    int64_t soma = 0;
    for (int p = 0; p < n_passes; p++) {
        for (Node *n = head; n; n = n->prox) {
            soma += n->valor;
        }
    }
    
    free(indices);
    free(nodes);
    return checksum_from_int((uint64_t)soma);
}
