// tests/memory_chaos_v4.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "soteria.h"

void test_mixed_usage() {
    SOTERIA_ENTER("test_mixed_usage");
    printf("■ [TESTE 1] Mixed Allocator: Malloc -> PyMem_Free\n");
    
    // Simula alocação via C padrão
    void* ptr = soteria_malloc_ext(128, ALLOC_MALLOC, __FILE__, __LINE__);
    
    // Simula tentativa de liberar usando a API do Python (Divergência!)
    soteria_free_ext(ptr, ALLOC_PYMEM, __FILE__, __LINE__);
}

void test_memory_leak() {
    SOTERIA_ENTER("test_memory_leak");
    printf("■ [TESTE 2] Memory Leak: Alocando e esquecendo...\n");
    
    void* vaza = malloc(1024);
    void* vaza_mais = malloc(512);
    
    printf("   > 1536 bytes deixados na Arena Hades. O relatório deve aparecer no exit.\n");
}

void test_invalid_free() {
    SOTERIA_ENTER("test_invalid_free");
    printf("■ [TESTE 3] Invalid Free: Liberando endereço na Stack\n");
    
    int variavel_local = 42;
    // Tenta dar free em algo que não veio do heap
    free(&variavel_local); 
}

void test_double_free() {
    SOTERIA_ENTER("test_double_free");
    printf("■ [TESTE 4] Double Free: Liberacao duplicada\n");
    
    void* p = malloc(64);
    free(p);
    printf("   > Primeiro free OK. Disparando o segundo...\n");
    free(p);
}

void test_uaf_validation() {
    SOTERIA_ENTER("test_uaf_validation");
    printf("■ [TESTE 5] Use-After-Free: Validando ponteiro zumbi\n");
    
    char* msg = (char*)malloc(20);
    strcpy(msg, "Nexus Gold");
    free(msg);
    
    // A Sotéria deve interceptar a validação do ponteiro que já foi liberado
    SOTERIA_VALIDATE(msg); 
}

int main(int argc, char** argv) {
    if (argc < 2) {
        printf("Uso: memory_chaos_v4.exe <1-5>\n");
        return 1;
    }

    soteria_init(argc, argv);
    int modo = atoi(argv[1]);

    if (modo == 1) test_mixed_usage();
    if (modo == 2) test_memory_leak();
    if (modo == 3) test_invalid_free();
    if (modo == 4) test_double_free();
    if (modo == 5) test_uaf_validation();

    return 0;
}