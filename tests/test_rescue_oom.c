#include "../engine/tools/cxdiag/include/cxdiag_embedded.h"
#include <stdio.h>

int main() {
    printf("Iniciando teste de C-RESCUE...\n");
    
    // Simula uma falha de asserção lógica no Vulcan
    int processamento_ia_ativo = 0;
    if (!processamento_ia_ativo) {
        CX_DIE(CX_LOGIC_ASSERT, "VULCAN-INFER", "Tentativa de inferência com modelo descarregado.");
    }

    return 0;
}