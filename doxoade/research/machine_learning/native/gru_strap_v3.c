/**
 * GRU STRAP v3 - Streaming via Delegação (Arquitetura Limpa)
 * 
 * Arquitetura: Producer (Python) -> Ring Buffer -> Consumer (C) -> gru_backward_optimized.dll
 * 
 * Princípios:
 *   - NÃO reimplementa a matemática do backward.
 *   - DELEGA para a função `gru_cell_backward_optimized` (já validada numericamente).
 *   - Cada task tem seus próprios buffers de output (passados pelo Python).
 *   - Elimina risco de divergência numérica e bugs de inicialização.
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-29
 * Status: v3.0 - Implementação por delegação (Robustez Máxima)
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>
#include <math.h>

#ifdef _WIN32
#include <windows.h>
#include <process.h>
#include <float.h>
#define THREAD_FUNC unsigned __stdcall
#define THREAD_HANDLE HANDLE
#define SLEEP_MS(ms) Sleep(ms)
#define STRAP_EXPORT __declspec(dllexport)
// Windows/MinGW: _finite em vez de isfinite
#define IS_FINITE(x) _finite(x)
#else
#include <pthread.h>
#include <unistd.h>
#define THREAD_FUNC void*
#define THREAD_HANDLE pthread_t
#define SLEEP_MS(ms) usleep((ms) * 1000)
#define STRAP_EXPORT __attribute__((visibility("default")))
#define IS_FINITE(x) isfinite(x)
#endif

/* ============================================================================
 * ATÔMICOS (Hermes Pattern)
 * ============================================================================ */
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

/* ============================================================================
 * ESTRUTURAS
 * ============================================================================ */
typedef struct {
    int batch_size;
    int input_size;
    int hidden_size;
} GRUDims;

// Assinatura da função backward da DLL otimizada
typedef void (*backward_func_t)(
    float*, float*, float*, float*, float*, float*,
    float*, float*, float*,
    float*, float*, float*,
    float*, float*, float*,
    float*, float*,
    GRUDims, void*
);

typedef struct {
    // Inputs (ponteiros do Python, mantidos vivos até wait())
    float* grad_h;
    float* x;
    float* h_prev;
    float* z;
    float* r;
    float* h_tilde;
    float* W_z;
    float* W_r;
    float* W_h;
    
    // Outputs (ponteiros do Python, escritos diretamente pelo consumer)
    float* out_dW_z;
    float* out_dW_r;
    float* out_dW_h;
    float* out_db_z;
    float* out_db_r;
    float* out_db_h;
    float* out_grad_x;
    float* out_grad_h_prev;
    
    GRUDims dims;
    bool valid;
} GRUTask;

typedef struct {
    GRUTask tasks[16];
    volatile uint32_t head;
    volatile uint32_t tail;
    volatile bool running;
    volatile bool consumer_ready;
    volatile uint64_t tasks_processed;
    volatile uint64_t tasks_submitted;
    THREAD_HANDLE thread_handle;
    
    // Handle para a DLL externa (gru_backward_optimized)
    void* dll_handle;
    backward_func_t func_backward;
} STRAPRing;

static STRAPRing g_strap = {0};

/* ============================================================================
 * CONSUMER: Delega para gru_backward_optimized.dll
 * ============================================================================ */
static THREAD_FUNC consumer_thread(void* arg) {
    (void)arg;
    printf("[STRAP V3] Consumer thread iniciada\n");
    g_strap.consumer_ready = true;

    while (g_strap.running) {
        uint32_t head = atomic_load(&g_strap.head);
        uint32_t tail = atomic_load(&g_strap.tail);

        if (head != tail) {
            GRUTask* task = &g_strap.tasks[tail];
            
            if (task->valid && g_strap.func_backward) {
                // Chamar diretamente a função backward da DLL otimizada
                // Os outputs são escritos diretamente nos buffers do Python
                g_strap.func_backward(
                    task->grad_h,
                    task->x,
                    task->h_prev,
                    task->z,
                    task->r,
                    task->h_tilde,
                    task->W_z,
                    task->W_r,
                    task->W_h,
                    task->out_dW_z,
                    task->out_dW_r,
                    task->out_dW_h,
                    task->out_db_z,
                    task->out_db_r,
                    task->out_db_h,
                    task->out_grad_x,
                    task->out_grad_h_prev,
                    task->dims,
                    NULL  // Workspace interno da DLL (auto-gestionado)
                );
                
                g_strap.tasks_processed++;
            }

            tail = (tail + 1) % 16;
            atomic_store(&g_strap.tail, tail);
        } else {
            SLEEP_MS(1);
        }
    }
    
    printf("[STRAP V3] Consumer thread finalizada\n");
    return 0;
}

/* ============================================================================
 * API PÚBLICA
 * ============================================================================ */

STRAP_EXPORT void strap_init(int max_batch, int max_hidden, int max_input) {
    (void)max_batch; (void)max_hidden; (void)max_input;
    
    if (g_strap.running) return;
    
    memset(&g_strap, 0, sizeof(STRAPRing));
    g_strap.running = true;
    
    // Carregar DLL auxiliar (gru_backward_optimized.dll)
    #ifdef _WIN32
    g_strap.dll_handle = LoadLibraryA("gru_backward_optimized.dll");
    if (!g_strap.dll_handle) {
        fprintf(stderr, "[ER] Falha ao carregar gru_backward_optimized.dll (error=%lu)\n", GetLastError());
        g_strap.running = false;
        return;
    }
    
    g_strap.func_backward = (backward_func_t)GetProcAddress(
        (HMODULE)g_strap.dll_handle, 
        "gru_cell_backward_optimized"
    );
    
    if (!g_strap.func_backward) {
        fprintf(stderr, "[ER] Função gru_cell_backward_optimized não encontrada\n");
        FreeLibrary((HMODULE)g_strap.dll_handle);
        g_strap.dll_handle = NULL;
        g_strap.running = false;
        return;
    }
    #else
    // TODO: Implementar dlopen para Linux/Mac
    fprintf(stderr, "[ER] STRAP v3 ainda não suporta Linux/Mac\n");
    g_strap.running = false;
    return;
    #endif
    
    #ifdef _WIN32
    g_strap.thread_handle = (THREAD_HANDLE)_beginthreadex(NULL, 0, consumer_thread, NULL, 0, NULL);
    #else
    pthread_create(&g_strap.thread_handle, NULL, consumer_thread, NULL);
    #endif
    
    while (!g_strap.consumer_ready) SLEEP_MS(1);
    printf("[OK] GRU STRAP v3 inicializado (Delegação para gru_backward_optimized.dll)\n");
}

STRAP_EXPORT bool strap_submit(
    float* grad_h, float* x, float* h_prev,
    float* z, float* r, float* h_tilde,
    float* W_z, float* W_r, float* W_h,
    float* out_dW_z, float* out_dW_r, float* out_dW_h,
    float* out_db_z, float* out_db_r, float* out_db_h,
    float* out_grad_x, float* out_grad_h_prev,
    int batch_size, int input_size, int hidden_size
) {
    if (!g_strap.running) return false;
    
    uint32_t current_head = atomic_load(&g_strap.head);
    uint32_t next_head = (current_head + 1) % 16;
    uint32_t tail = atomic_load(&g_strap.tail);
    
    // Backpressure: esperar se queue cheia
    while (next_head == tail) {
        SLEEP_MS(0);
        tail = atomic_load(&g_strap.tail);
        if (!g_strap.running) return false;
    }
    
    GRUTask* task = &g_strap.tasks[current_head];
    task->grad_h = grad_h;
    task->x = x;
    task->h_prev = h_prev;
    task->z = z;
    task->r = r;
    task->h_tilde = h_tilde;
    task->W_z = W_z;
    task->W_r = W_r;
    task->W_h = W_h;
    
    task->out_dW_z = out_dW_z;
    task->out_dW_r = out_dW_r;
    task->out_dW_h = out_dW_h;
    task->out_db_z = out_db_z;
    task->out_db_r = out_db_r;
    task->out_db_h = out_db_h;
    task->out_grad_x = out_grad_x;
    task->out_grad_h_prev = out_grad_h_prev;
    
    task->dims.batch_size = batch_size;
    task->dims.input_size = input_size;
    task->dims.hidden_size = hidden_size;
    task->valid = true;
    
    atomic_store(&g_strap.head, next_head);
    g_strap.tasks_submitted++;
    return true;
}

STRAP_EXPORT void strap_wait_all(void) {
    // Esperar todas as tasks submetidas serem processadas
    uint64_t submitted = g_strap.tasks_submitted;
    while (g_strap.tasks_processed < submitted) {
        SLEEP_MS(1);
    }
}

STRAP_EXPORT const char* strap_get_stats(void) {
    static char stats[256];
    snprintf(stats, sizeof(stats),
        "{\"tasks_submitted\": %llu, \"tasks_processed\": %llu}",
        (unsigned long long)g_strap.tasks_submitted,
        (unsigned long long)g_strap.tasks_processed
    );
    return stats;
}

STRAP_EXPORT void strap_shutdown(void) {
    if (!g_strap.running) return;
    
    g_strap.running = false;
    
    #ifdef _WIN32
    WaitForSingleObject((HANDLE)g_strap.thread_handle, INFINITE);
    CloseHandle((HANDLE)g_strap.thread_handle);
    
    if (g_strap.dll_handle) {
        FreeLibrary((HMODULE)g_strap.dll_handle);
    }
    #else
    pthread_join(g_strap.thread_handle, NULL);
    #endif
    
    printf("[OK] GRU STRAP v3 finalizado (%llu tarefas processadas)\n", 
           (unsigned long long)g_strap.tasks_processed);
}

/* ============================================================================
 * AUTO-TESTE
 * ============================================================================ */
#ifdef TEST_STRAP_V3
int main() {
    printf("[TESTE] GRU STRAP v3 (Delegação para gru_backward_optimized.dll)\n");
    printf("============================================================\n");
    
    strap_init(8, 64, 32);
    
    if (!g_strap.running) {
        printf("[ER] Falha na inicialização\n");
        return 1;
    }
    
    int B = 8, I = 32, H = 64;
    int concat_dim = I + H;
    
    printf("[INFO] Submetendo 1 tarefa...\n");
    
    // Alocar inputs
    float* grad_h = (float*)malloc(B * H * sizeof(float));
    float* x = (float*)malloc(B * I * sizeof(float));
    float* h_prev = (float*)malloc(B * H * sizeof(float));
    float* z = (float*)malloc(B * H * sizeof(float));
    float* r = (float*)malloc(B * H * sizeof(float));
    float* h_tilde = (float*)malloc(B * H * sizeof(float));
    float* W_z = (float*)malloc(concat_dim * H * sizeof(float));
    float* W_r = (float*)malloc(concat_dim * H * sizeof(float));
    float* W_h = (float*)malloc(concat_dim * H * sizeof(float));
    
    // Alocar outputs (zerados)
    float* dW_z = (float*)calloc(concat_dim * H, sizeof(float));
    float* dW_r = (float*)calloc(concat_dim * H, sizeof(float));
    float* dW_h = (float*)calloc(concat_dim * H, sizeof(float));
    float* db_z = (float*)calloc(H, sizeof(float));
    float* db_r = (float*)calloc(H, sizeof(float));
    float* db_h = (float*)calloc(H, sizeof(float));
    float* grad_x = (float*)calloc(B * I, sizeof(float));
    float* grad_h_prev = (float*)calloc(B * H, sizeof(float));
    
    // Inicializar dados (mesmos valores do teste Python)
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
    for (int i = 0; i < concat_dim * H; i++) {
        W_z[i] = 0.01f;
        W_r[i] = 0.01f;
        W_h[i] = 0.01f;
    }
    
    // Submeter task
    strap_submit(
        grad_h, x, h_prev, z, r, h_tilde, W_z, W_r, W_h,
        dW_z, dW_r, dW_h, db_z, db_r, db_h, grad_x, grad_h_prev,
        B, I, H
    );
    
    printf("[INFO] Aguardando processamento...\n");
    strap_wait_all();
    
    printf("[INFO] %s\n", strap_get_stats());
    
    // Verificar resultados (esperados do teste Python)
    printf("\n[RESULTADO] Gradientes calculados:\n");
    printf("  dW_z[0] = %.6f (esperado: 0.000500)\n", dW_z[0]);
    printf("  dW_r[0] = %.6f (esperado: 0.000291)\n", dW_r[0]);
    printf("  dW_h[0] = %.6f (esperado: 0.004550)\n", dW_h[0]);
    
    bool ok = true;
    for (int i = 0; i < concat_dim * H; i++) {
        if (!IS_FINITE(dW_z[i]) || !IS_FINITE(dW_r[i]) || !IS_FINITE(dW_h[i])) {
            printf("[ER] gradiente não finito em índice %d\n", i);
            ok = false;
            break;
        }
    }
    
    // Verificar valores esperados (tolerância 1e-6)
    if (fabsf(dW_z[0] - 0.000500f) > 1e-6f) {
        printf("[ER] dW_z[0] divergente: %.6f != 0.000500\n", dW_z[0]);
        ok = false;
    }
    if (fabsf(dW_r[0] - 0.000291f) > 1e-6f) {
        printf("[ER] dW_r[0] divergente: %.6f != 0.000291\n", dW_r[0]);
        ok = false;
    }
    if (fabsf(dW_h[0] - 0.004550f) > 1e-6f) {
        printf("[ER] dW_h[0] divergente: %.6f != 0.004550\n", dW_h[0]);
        ok = false;
    }
    
    // Liberar memória
    free(grad_h); free(x); free(h_prev); free(z); free(r); free(h_tilde);
    free(W_z); free(W_r); free(W_h);
    free(dW_z); free(dW_r); free(dW_h);
    free(db_z); free(db_r); free(db_h);
    free(grad_x); free(grad_h_prev);
    
    strap_shutdown();
    
    printf("============================================================\n");
    printf(ok ? "[OK] Teste passou\n" : "[ER] Teste falhou\n");
    
    return ok ? 0 : 1;
}
#endif
