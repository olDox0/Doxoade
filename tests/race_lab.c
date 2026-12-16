#include <stdio.h>
#include <windows.h>
#include "soteria.h"

int contador = 0; 

// REMOVIDO O ACENTO: OperacaoRapida
DWORD WINAPI OperacaoRapida(LPVOID lpParam) {
    for(int i = 0; i < 5; i++) {
        // O Scribe injetará a sonda aqui:
        contador++; 
        Sleep(1); 
    }
    return 0;
}

int main() {
    soteria_init(0, NULL); 
    printf("[NEXUS-RACE] Iniciando ataque de Threads ao contador...\n");
    
    // Agora o compilador entenderá todos os 6 argumentos
    HANDLE h1 = CreateThread(NULL, 0, OperacaoRapida, NULL, 0, NULL);
    HANDLE h2 = CreateThread(NULL, 0, OperacaoRapida, NULL, 0, NULL);
    
    WaitForSingleObject(h1, INFINITE);
    WaitForSingleObject(h2, INFINITE);
    
    printf("[NEXUS-RACE] Resultado final: %d (Esperado: 10)\n", contador);
    return 0;
}