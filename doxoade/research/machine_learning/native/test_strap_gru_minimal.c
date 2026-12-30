/**
 * Teste Intermediário: STRAP + GRU Backward Minimal
 * Objetivo: Isolar qual passo do backward está travando
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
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
#define B 2   // batch_size pequeno
#define I 4   // input_size pequeno
#define H 3   // hidden_size pequeno
#define CONCAT_DIM (I + H)

typedef struct {
    float grad_h[B * H];
    float x[B * I];
    float h_prev[B * H];
    float z[B * H];
    float r[B * H];
    float h_tilde[B * H];
    float W_z[CONCAT_DIM * H];
    float W_r[CONCAT_DIM * H];
    float W_h[CONCAT_DIM * H];
    bool valid;
} GRUTask;

typedef struct {
    GRUTask tasks[QUEUE_SIZE];
    volatile uint32_t head;
    volatile uint32_t tail;
    volatile bool running;
    volatile bool consumer_ready;
    volatile uint64_t tasks_processed;
    THREAD_HANDLE thread_handle;
    
    // Workspace do consumer
    float dW_z[CONCAT_DIM * H];
    float dW_r[CONCAT_DIM * H];
    float dW_h[CONCAT_DIM * H];
    float db_z[H];
    float db_r[H];
    float db_h[H];
} STRAPRing;

static STRAPRing g_strap = {0};

static void consumer_backward(GRUTask* task) {
    printf("[CONSUMER] Iniciando backward...\n");
    
    float inv_batch = 1.0f / (float)B;
    printf("[CONSUMER] inv_batch = %.4f\n", inv_batch);
    
    // Arrays locais
    float grad_z[B * H];
    float grad_h_tilde[B * H];
    float grad_r[B * H];
    float grad_concat_h[B * CONCAT_DIM];
    float concat_h[B * CONCAT_DIM];
    float concat[B * CONCAT_DIM];
    
    printf("[CONSUMER] PASSO 1: Gradiente através de h_next\n");
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float z_val = task->z[idx];
            float h_prev_val = task->h_prev[idx];
            float h_tilde_val = task->h_tilde[idx];
            float grad_h_val = task->grad_h[idx];
            
            float sigmoid_deriv = z_val * (1.0f - z_val);
            grad_z[idx] = grad_h_val * (h_tilde_val - h_prev_val) * sigmoid_deriv;
            
            float tanh_deriv = 1.0f - h_tilde_val * h_tilde_val;
            grad_h_tilde[idx] = grad_h_val * z_val * tanh_deriv;
        }
    }
    printf("[CONSUMER] PASSO 1 OK\n");
    
    printf("[CONSUMER] PASSO 2: Construir concat_h\n");
    for (int b = 0; b < B; b++) {
        int base_h = b * CONCAT_DIM;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            concat_h[base_h + h] = task->r[base_prev + h] * task->h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            concat_h[base_h + H + i] = task->x[base_x + i];
        }
    }
    printf("[CONSUMER] PASSO 2 OK\n");
    
    printf("[CONSUMER] PASSO 3: grad_concat_h = grad_h_tilde @ W_h.T\n");
    memset(grad_concat_h, 0, sizeof(grad_concat_h));
    for (int b = 0; b < B; b++) {
        float* grad_h_tilde_b = &grad_h_tilde[b * H];
        float* grad_concat_h_b = &grad_concat_h[b * CONCAT_DIM];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float sum = 0.0f;
            for (int h = 0; h < H; h++) {
                sum += grad_h_tilde_b[h] * task->W_h[k * H + h];
            }
            grad_concat_h_b[k] = sum;
        }
    }
    printf("[CONSUMER] PASSO 3 OK\n");
    
    printf("[CONSUMER] PASSO 4: dW_h\n");
    memset(g_strap.dW_h, 0, sizeof(g_strap.dW_h));
    for (int b = 0; b < B; b++) {
        float* concat_h_b = &concat_h[b * CONCAT_DIM];
        float* grad_h_tilde_b = &grad_h_tilde[b * H];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float ch_val = concat_h_b[k];
            for (int h = 0; h < H; h++) {
                g_strap.dW_h[k * H + h] += ch_val * grad_h_tilde_b[h];
            }
        }
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        g_strap.dW_h[i] *= inv_batch;
    }
    printf("[CONSUMER] PASSO 4 OK\n");
    
    printf("[CONSUMER] PASSO 5: grad_r e grad_h_prev\n");
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float sigmoid_deriv = task->r[idx] * (1.0f - task->r[idx]);
            grad_r[idx] = grad_concat_h[b * CONCAT_DIM + h] * task->h_prev[idx] * sigmoid_deriv;
        }
    }
    printf("[CONSUMER] PASSO 5 OK\n");
    
    printf("[CONSUMER] PASSO 6: dW_r\n");
    for (int b = 0; b < B; b++) {
        int base_concat = b * CONCAT_DIM;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            concat[base_concat + h] = task->h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            concat[base_concat + H + i] = task->x[base_x + i];
        }
    }
    
    memset(g_strap.dW_r, 0, sizeof(g_strap.dW_r));
    for (int b = 0; b < B; b++) {
        float* concat_b = &concat[b * CONCAT_DIM];
        float* grad_r_b = &grad_r[b * H];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                g_strap.dW_r[k * H + h] += c_val * grad_r_b[h];
            }
        }
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        g_strap.dW_r[i] *= inv_batch;
    }
    printf("[CONSUMER] PASSO 6 OK\n");
    
    printf("[CONSUMER] PASSO 7: dW_z\n");
    for (int b = 0; b < B; b++) {
        int base_concat = b * CONCAT_DIM;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            concat[base_concat + h] = task->h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            concat[base_concat + H + i] = task->x[base_x + i];
        }
    }
    
    memset(g_strap.dW_z, 0, sizeof(g_strap.dW_z));
    for (int b = 0; b < B; b++) {
        float* concat_b = &concat[b * CONCAT_DIM];
        float* grad_z_b = &grad_z[b * H];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                g_strap.dW_z[k * H + h] += c_val * grad_z_b[h];
            }
        }
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        g_strap.dW_z[i] *= inv_batch;
    }
    printf("[CONSUMER] PASSO 7 OK\n");
    
    printf("[CONSUMER] Backward COMPLETO!\n");
}

static THREAD_FUNC consumer_thread(void* arg) {
    (void)arg;
    printf("[CONSUMER] Thread iniciada\n");
    
    g_strap.consumer_ready = true;
    
    while (g_strap.running) {
        uint32_t head = atomic_load(&g_strap.head);
        uint32_t tail = atomic_load(&g_strap.tail);
        
        if (head != tail) {
            printf("[CONSUMER] Processando tarefa %u...\n", (unsigned)(g_strap.tasks_processed + 1));
            
            GRUTask* task = &g_strap.tasks[tail];
            if (task->valid) {
                consumer_backward(task);
                g_strap.tasks_processed++;
            }
            
            tail = (tail + 1) % QUEUE_SIZE;
            atomic_store(&g_strap.tail, tail);
            printf("[CONSUMER] Tarefa processada (total=%llu)\n", (unsigned long long)g_strap.tasks_processed);
        } else {
            SLEEP_MS(1);
        }
    }
    
    printf("[CONSUMER] Thread finalizada\n");
    return 0;
}

int main() {
    printf("[MAIN] Iniciando teste STRAP + GRU minimal...\n");
    printf("[MAIN] Dimensões: B=%d, I=%d, H=%d, CONCAT_DIM=%d\n", B, I, H, CONCAT_DIM);
    
    memset(&g_strap, 0, sizeof(STRAPRing));
    g_strap.running = true;
    g_strap.consumer_ready = false;
    g_strap.tasks_processed = 0;
    
    printf("[MAIN] Criando thread consumer...\n");
#ifdef _WIN32
    g_strap.thread_handle = (THREAD_HANDLE)_beginthreadex(NULL, 0, consumer_thread, NULL, 0, NULL);
#else
    g_strap.thread_handle = THREAD_CREATE(consumer_thread, NULL);
#endif
    
    printf("[MAIN] Aguardando consumer estar pronto...\n");
    while (!g_strap.consumer_ready) {
        SLEEP_MS(1);
    }
    printf("[MAIN] Consumer pronto!\n");
    
    // Submeter 1 tarefa com dados fixos
    printf("[MAIN] Submetendo 1 tarefa...\n");
    GRUTask* task = &g_strap.tasks[0];
    
    // Dados fixos e simples
    for (int i = 0; i < B * H; i++) {
        task->grad_h[i] = 0.1f;
        task->h_prev[i] = 0.2f;
        task->z[i] = 0.5f;
        task->r[i] = 0.5f;
        task->h_tilde[i] = 0.3f;
    }
    for (int i = 0; i < B * I; i++) {
        task->x[i] = 0.4f;
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        task->W_z[i] = 0.01f;
        task->W_r[i] = 0.01f;
        task->W_h[i] = 0.01f;
    }
    task->valid = true;
    
    uint32_t head = atomic_load(&g_strap.head);
    uint32_t next_head = (head + 1) % QUEUE_SIZE;
    atomic_store(&g_strap.head, next_head);
    printf("[MAIN] Tarefa submetida (head=%u)\n", next_head);
    
    // Aguardar processamento com timeout
    printf("[MAIN] Aguardando processamento...\n");
    for (int i = 0; i < 50; i++) {
        SLEEP_MS(100);
        if (g_strap.tasks_processed > 0) {
            printf("[MAIN] Tarefa processada!\n");
            break;
        }
        printf("[MAIN] Aguardando... (%d/50)\n", i + 1);
    }
    
    // Shutdown
    printf("[MAIN] Encerrando...\n");
    g_strap.running = false;
    THREAD_JOIN(g_strap.thread_handle);
    THREAD_CLOSE(g_strap.thread_handle);
    
    printf("[MAIN] Total de tarefas processadas: %llu\n", (unsigned long long)g_strap.tasks_processed);
    
    // Verificar gradientes
    printf("\n[MAIN] Gradientes calculados:\n");
    printf("  dW_z[0] = %.6f\n", g_strap.dW_z[0]);
    printf("  dW_r[0] = %.6f\n", g_strap.dW_r[0]);
    printf("  dW_h[0] = %.6f\n", g_strap.dW_h[0]);
    
    bool ok = true;
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        if (!isfinite(g_strap.dW_z[i]) || !isfinite(g_strap.dW_r[i]) || !isfinite(g_strap.dW_h[i])) {
            printf("[ER] gradiente não finito em índice %d\n", i);
            ok = false;
            break;
        }
    }
    
    if (g_strap.tasks_processed == 1 && ok) {
        printf("\n[MAIN] ✅ Teste PASSEI!\n");
        return 0;
    } else {
        printf("\n[MAIN] ❌ Teste FALHOU!\n");
        return 1;
    }
}
