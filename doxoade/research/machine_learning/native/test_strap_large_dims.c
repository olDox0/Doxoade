/**
 * Teste Intermediário: Dimensões Grandes + Workspace via malloc
 * 
 * Objetivo: Isolar se o problema é:
 *   - Dimensões grandes (B=8, I=32, H=64)
 *   - Workspace inline na struct (stack overflow)
 *   - Ou outra coisa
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
#define B 8
#define I 32
#define H 64
#define CONCAT_DIM (I + H)

typedef struct {
    float* grad_h;
    float* x;
    float* h_prev;
    float* z;
    float* r;
    float* h_tilde;
    float* W_z;
    float* W_r;
    float* W_h;
    bool valid;
} GRUTask;

/* ============================================================================
 * WORKSPACE via malloc (NÃO inline na struct)
 * ============================================================================ */
typedef struct {
    float* grad_z;
    float* grad_h_tilde;
    float* grad_r;
    float* grad_concat_h;
    float* concat_h;
    float* concat;
    
    float* dW_z;
    float* dW_r;
    float* dW_h;
    float* db_z;
    float* db_r;
    float* db_h;
} GRUWorkspace;

typedef struct {
    GRUTask tasks[QUEUE_SIZE];
    volatile uint32_t head;
    volatile uint32_t tail;
    volatile bool running;
    volatile bool consumer_ready;
    volatile uint64_t tasks_processed;
    THREAD_HANDLE thread_handle;
    
    GRUWorkspace workspace;  // Ponteiros (alocados via malloc)
} STRAPRing;

static STRAPRing g_strap = {0};

/* ============================================================================
 * BACKWARD: Usa workspace via malloc (SEM calloc/free no consumer)
 * ============================================================================ */
static void consumer_backward(GRUTask* task, GRUWorkspace* ws) {
    printf("[CONSUMER] Iniciando backward...\n");
    
    float inv_batch = 1.0f / (float)B;
    
    // ZERAR workspace (em vez de calloc)
    memset(ws->grad_z, 0, B * H * sizeof(float));
    memset(ws->grad_h_tilde, 0, B * H * sizeof(float));
    memset(ws->grad_r, 0, B * H * sizeof(float));
    memset(ws->grad_concat_h, 0, B * CONCAT_DIM * sizeof(float));
    memset(ws->concat_h, 0, B * CONCAT_DIM * sizeof(float));
    memset(ws->concat, 0, B * CONCAT_DIM * sizeof(float));
    memset(ws->dW_z, 0, CONCAT_DIM * H * sizeof(float));
    memset(ws->dW_r, 0, CONCAT_DIM * H * sizeof(float));
    memset(ws->dW_h, 0, CONCAT_DIM * H * sizeof(float));
    memset(ws->db_z, 0, H * sizeof(float));
    memset(ws->db_r, 0, H * sizeof(float));
    memset(ws->db_h, 0, H * sizeof(float));
    
    printf("[CONSUMER] PASSO 1...\n");
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float z_val = task->z[idx];
            float h_prev_val = task->h_prev[idx];
            float h_tilde_val = task->h_tilde[idx];
            float grad_h_val = task->grad_h[idx];
            
            float sigmoid_deriv = z_val * (1.0f - z_val);
            ws->grad_z[idx] = grad_h_val * (h_tilde_val - h_prev_val) * sigmoid_deriv;
            
            float tanh_deriv = 1.0f - h_tilde_val * h_tilde_val;
            ws->grad_h_tilde[idx] = grad_h_val * z_val * tanh_deriv;
        }
    }
    
    printf("[CONSUMER] PASSO 2...\n");
    for (int b = 0; b < B; b++) {
        int base_h = b * CONCAT_DIM;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            ws->concat_h[base_h + h] = task->r[base_prev + h] * task->h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            ws->concat_h[base_h + H + i] = task->x[base_x + i];
        }
    }
    
    printf("[CONSUMER] PASSO 3...\n");
    for (int b = 0; b < B; b++) {
        float* grad_h_tilde_b = &ws->grad_h_tilde[b * H];
        float* grad_concat_h_b = &ws->grad_concat_h[b * CONCAT_DIM];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float sum = 0.0f;
            for (int h = 0; h < H; h++) {
                sum += grad_h_tilde_b[h] * task->W_h[k * H + h];
            }
            grad_concat_h_b[k] = sum;
        }
    }
    
    printf("[CONSUMER] PASSO 4...\n");
    for (int b = 0; b < B; b++) {
        float* concat_h_b = &ws->concat_h[b * CONCAT_DIM];
        float* grad_h_tilde_b = &ws->grad_h_tilde[b * H];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float ch_val = concat_h_b[k];
            for (int h = 0; h < H; h++) {
                ws->dW_h[k * H + h] += ch_val * grad_h_tilde_b[h];
            }
        }
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        ws->dW_h[i] *= inv_batch;
    }
    
    printf("[CONSUMER] PASSO 5...\n");
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float sigmoid_deriv = task->r[idx] * (1.0f - task->r[idx]);
            ws->grad_r[idx] = ws->grad_concat_h[b * CONCAT_DIM + h] * task->h_prev[idx] * sigmoid_deriv;
        }
    }
    
    printf("[CONSUMER] PASSO 6...\n");
    for (int b = 0; b < B; b++) {
        int base_concat = b * CONCAT_DIM;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            ws->concat[base_concat + h] = task->h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            ws->concat[base_concat + H + i] = task->x[base_x + i];
        }
    }
    
    for (int b = 0; b < B; b++) {
        float* concat_b = &ws->concat[b * CONCAT_DIM];
        float* grad_r_b = &ws->grad_r[b * H];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                ws->dW_r[k * H + h] += c_val * grad_r_b[h];
            }
        }
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        ws->dW_r[i] *= inv_batch;
    }
    
    printf("[CONSUMER] PASSO 7...\n");
    for (int b = 0; b < B; b++) {
        float* concat_b = &ws->concat[b * CONCAT_DIM];
        float* grad_z_b = &ws->grad_z[b * H];
        
        for (int k = 0; k < CONCAT_DIM; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                ws->dW_z[k * H + h] += c_val * grad_z_b[h];
            }
        }
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        ws->dW_z[i] *= inv_batch;
    }
    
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
            printf("[CONSUMER] Processando tarefa %llu...\n", 
                   (unsigned long long)(g_strap.tasks_processed + 1));
            
            GRUTask* task = &g_strap.tasks[tail];
            if (task->valid) {
                consumer_backward(task, &g_strap.workspace);
                g_strap.tasks_processed++;
            }
            
            tail = (tail + 1) % QUEUE_SIZE;
            atomic_store(&g_strap.tail, tail);
        } else {
            SLEEP_MS(1);
        }
    }
    
    printf("[CONSUMER] Thread finalizada\n");
    return 0;
}

int main() {
    printf("[MAIN] Teste: Dimensões grandes (B=%d, I=%d, H=%d) + workspace via malloc\n", B, I, H);
    
    memset(&g_strap, 0, sizeof(STRAPRing));
    g_strap.running = true;
    
    // ALOCAR workspace via malloc (NÃO inline)
    printf("[MAIN] Alocando workspace via malloc...\n");
    g_strap.workspace.grad_z = (float*)malloc(B * H * sizeof(float));
    g_strap.workspace.grad_h_tilde = (float*)malloc(B * H * sizeof(float));
    g_strap.workspace.grad_r = (float*)malloc(B * H * sizeof(float));
    g_strap.workspace.grad_concat_h = (float*)malloc(B * CONCAT_DIM * sizeof(float));
    g_strap.workspace.concat_h = (float*)malloc(B * CONCAT_DIM * sizeof(float));
    g_strap.workspace.concat = (float*)malloc(B * CONCAT_DIM * sizeof(float));
    g_strap.workspace.dW_z = (float*)malloc(CONCAT_DIM * H * sizeof(float));
    g_strap.workspace.dW_r = (float*)malloc(CONCAT_DIM * H * sizeof(float));
    g_strap.workspace.dW_h = (float*)malloc(CONCAT_DIM * H * sizeof(float));
    g_strap.workspace.db_z = (float*)malloc(H * sizeof(float));
    g_strap.workspace.db_r = (float*)malloc(H * sizeof(float));
    g_strap.workspace.db_h = (float*)malloc(H * sizeof(float));
    
#ifdef _WIN32
    g_strap.thread_handle = (THREAD_HANDLE)_beginthreadex(NULL, 0, consumer_thread, NULL, 0, NULL);
#else
    g_strap.thread_handle = THREAD_CREATE(consumer_thread, NULL);
#endif
    
    while (!g_strap.consumer_ready) {
        SLEEP_MS(1);
    }
    printf("[MAIN] Consumer pronto!\n");
    
    // ALOCAR dados externos
    printf("[MAIN] Alocando dados externos...\n");
    float* grad_h = (float*)malloc(B * H * sizeof(float));
    float* x = (float*)malloc(B * I * sizeof(float));
    float* h_prev = (float*)malloc(B * H * sizeof(float));
    float* z = (float*)malloc(B * H * sizeof(float));
    float* r = (float*)malloc(B * H * sizeof(float));
    float* h_tilde = (float*)malloc(B * H * sizeof(float));
    float* W_z = (float*)malloc(CONCAT_DIM * H * sizeof(float));
    float* W_r = (float*)malloc(CONCAT_DIM * H * sizeof(float));
    float* W_h = (float*)malloc(CONCAT_DIM * H * sizeof(float));
    
    for (int i = 0; i < B * H; i++) {
        grad_h[i] = 0.1f;
        h_prev[i] = 0.2f;
        z[i] = 0.5f;
        r[i] = 0.5f;
        h_tilde[i] = 0.3f;
    }
    for (int i = 0; i < B * I; i++) {
        x[i] = 0.4f;
    }
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        W_z[i] = 0.01f;
        W_r[i] = 0.01f;
        W_h[i] = 0.01f;
    }
    
    // Submeter tarefa
    printf("[MAIN] Submetendo tarefa...\n");
    GRUTask* task = &g_strap.tasks[0];
    task->grad_h = grad_h;
    task->x = x;
    task->h_prev = h_prev;
    task->z = z;
    task->r = r;
    task->h_tilde = h_tilde;
    task->W_z = W_z;
    task->W_r = W_r;
    task->W_h = W_h;
    task->valid = true;
    
    uint32_t head = atomic_load(&g_strap.head);
    uint32_t next_head = (head + 1) % QUEUE_SIZE;
    atomic_store(&g_strap.head, next_head);
    
    // Aguardar processamento
    printf("[MAIN] Aguardando...\n");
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
    
    // Liberar dados externos
    printf("[MAIN] Liberando dados...\n");
    free(grad_h);
    free(x);
    free(h_prev);
    free(z);
    free(r);
    free(h_tilde);
    free(W_z);
    free(W_r);
    free(W_h);
    
    // Liberar workspace
    free(g_strap.workspace.grad_z);
    free(g_strap.workspace.grad_h_tilde);
    free(g_strap.workspace.grad_r);
    free(g_strap.workspace.grad_concat_h);
    free(g_strap.workspace.concat_h);
    free(g_strap.workspace.concat);
    free(g_strap.workspace.dW_z);
    free(g_strap.workspace.dW_r);
    free(g_strap.workspace.dW_h);
    free(g_strap.workspace.db_z);
    free(g_strap.workspace.db_r);
    free(g_strap.workspace.db_h);
    
    printf("[MAIN] Total processadas: %llu\n", (unsigned long long)g_strap.tasks_processed);
    printf("[MAIN] dW_z[0] = %.6f\n", g_strap.workspace.dW_z[0]);
    printf("[MAIN] dW_r[0] = %.6f\n", g_strap.workspace.dW_r[0]);
    printf("[MAIN] dW_h[0] = %.6f\n", g_strap.workspace.dW_h[0]);
    
    bool ok = true;
    for (int i = 0; i < CONCAT_DIM * H; i++) {
        if (!isfinite(g_strap.workspace.dW_z[i]) || 
            !isfinite(g_strap.workspace.dW_r[i]) || 
            !isfinite(g_strap.workspace.dW_h[i])) {
            printf("[ER] gradiente não finito em índice %d\n", i);
            ok = false;
            break;
        }
    }
    
    if (g_strap.tasks_processed == 1 && ok) {
        printf("\n[MAIN] ✅ Teste PASSEI!\n");
        printf("[MAIN] Conclusão: problema era workspace inline na struct (stack overflow)\n");
        return 0;
    } else {
        printf("\n[MAIN] ❌ Teste FALHOU!\n");
        return 1;
    }
}
