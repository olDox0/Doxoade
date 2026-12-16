#include "../engine/tools/cxdiag/include/cxdiag.h"
#include <stdio.h>

void provocar_falha() {
    printf("Provocando Segfault proposital...\n");
    int *ptr = NULL;
    *ptr = 42; // Crash aqui
}

int main() {
    cxdiag_init("LAB-TEST-VULCAN");
    
    provocar_falha();

    return 0;
}