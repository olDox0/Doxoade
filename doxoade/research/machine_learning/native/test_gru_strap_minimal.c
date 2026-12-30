/**
 * Teste Minimalista do STRAP v2
 * Objetivo: Verificar se o sistema básico de threading funciona
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>

#ifdef _WIN32
#include <windows.h>
#include <process.h>
#define THREAD_FUNC unsigned __stdcall
#define THREAD_HANDLE HANDLE
#define THREAD_CREATE(func, arg) _beginthreadex(NULL, 0, func, arg, 0, NULL)
#define THREAD_JOIN(handle) WaitForSingleObject((HANDLE)handle, INFINITE)
#define THREAD_CLOSE(handle) CloseHandle((HANDLE)handle)
#define SLEEP_MS(ms) Sleep(ms)
#else
#include <pthread.h>
#include <unistd.h>
#define THREAD_FUNC void*
#define THREAD_HANDLE pthread_t
#define THREAD_CREATE(func, arg) ({ pthread_t tid; pthread_create(&tid, NULL, func, arg); tid; })
#define THREAD_JOIN(handle) pthread_join(handle, NULL)
#define THREAD_CLOSE(handle) (void)0
#define SLEEP_MS(ms) usleep((ms) * 1000)
#endif

static inline uint32_t atomic_load(volatile uint32_t* ptr) {
#ifdef _WIN32
    return (uint32_t)InterlockedCompareExchange((volatile LONG*)ptr, 0, 0);
#else
    return __atomic_load_n(ptr, __ATOMIC_ACQUIRE);
#endif
}

static inline void atomic_store(volatile uint32_t* ptr, uint32_t val) {
#ifdef _WIN32
    InterlockedExchange((volatile LONG*)ptr, (LONG)val);
#else
    __atomic_store_n(ptr, val, __ATOMIC_RELEASE);
#endif
}

#define QUEUE_SIZE 4

typedef struct {
    volatile uint32_t head;
    volatile uint32_t tail;
    volatile bool running;
    volatile bool consumer_ready;
    volatile uint64_t tasks_processed;
    THREAD_HANDLE thread_handle;
} MinimalRingBuffer;

static MinimalRingBuffer g_ring = {0};

static THREAD_FUNC consumer_thread(void* arg) {
    (void)arg;
    printf("[CONSUMER] Thread iniciada\n");
    
    g_ring.consumer_ready = true;
    
    while (g_ring.running) {
        uint32_t head = atomic_load(&g_ring.head);
        uint32_t tail = atomic_load(&g_ring.tail);
        
        if (head != tail) {
            printf("[CONSUMER] Processando tarefa (head=%u, tail=%u)\n", head, tail);
            g_ring.tasks_processed++;
            tail = (tail + 1) % QUEUE_SIZE;
            atomic_store(&g_ring.tail, tail);
            printf("[CONSUMER] Tarefa processada (total=%llu)\n", (unsigned long long)g_ring.tasks_processed);
        } else {
            SLEEP_MS(1);
        }
    }
    
    printf("[CONSUMER] Thread finalizada\n");
    return 0;
}

int main() {
    printf("[MAIN] Iniciando teste minimalista...\n");
    
    // Inicializar
    memset(&g_ring, 0, sizeof(MinimalRingBuffer));
    g_ring.running = true;
    g_ring.consumer_ready = false;
    g_ring.tasks_processed = 0;
    
    printf("[MAIN] Criando thread consumer...\n");
#ifdef _WIN32
    g_ring.thread_handle = (THREAD_HANDLE)_beginthreadex(NULL, 0, consumer_thread, NULL, 0, NULL);
#else
    g_ring.thread_handle = THREAD_CREATE(consumer_thread, NULL);
#endif
    
    // Aguardar consumer estar pronto
    printf("[MAIN] Aguardando consumer estar pronto...\n");
    while (!g_ring.consumer_ready) {
        SLEEP_MS(1);
    }
    printf("[MAIN] Consumer pronto!\n");
    
    // Submeter 1 tarefa
    printf("[MAIN] Submetendo 1 tarefa...\n");
    uint32_t head = atomic_load(&g_ring.head);
    uint32_t next_head = (head + 1) % QUEUE_SIZE;
    atomic_store(&g_ring.head, next_head);
    printf("[MAIN] Tarefa submetida (head=%u)\n", next_head);
    
    // Aguardar processamento
    printf("[MAIN] Aguardando processamento...\n");
    for (int i = 0; i < 50; i++) {  // 5 segundos max
        SLEEP_MS(100);
        if (g_ring.tasks_processed > 0) {
            printf("[MAIN] Tarefa processada!\n");
            break;
        }
        printf("[MAIN] Aguardando... (%d/50)\n", i + 1);
    }
    
    // Shutdown
    printf("[MAIN] Encerrando...\n");
    g_ring.running = false;
    THREAD_JOIN(g_ring.thread_handle);
    THREAD_CLOSE(g_ring.thread_handle);
    
    printf("[MAIN] Total de tarefas processadas: %llu\n", (unsigned long long)g_ring.tasks_processed);
    
    if (g_ring.tasks_processed == 1) {
        printf("[MAIN] ✅ Teste PASSEI!\n");
        return 0;
    } else {
        printf("[MAIN] ❌ Teste FALHOU!\n");
        return 1;
    }
}
