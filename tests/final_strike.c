#include <stdio.h>
#include "soteria.h"

void causar_nulo() {
    SOTERIA_ENTER("causar_nulo");
    printf("■ [VETOR:NULL] Tentando escrever no endereco ZERO...\n");
    
    int *p = NULL;
    *p = 666; // CRASH IMEDIATO (AccessViolation 0xc0000005)
}

int main() {
    soteria_init(0, NULL);
    causar_nulo();
    return 0;
}