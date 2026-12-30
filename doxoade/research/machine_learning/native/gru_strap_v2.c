/**
 * GRU STRAP v2 - Streaming, Assíncrono, Pitstop
 * 
 * v2.6: Correção final - workspace pré-alocado (sem calloc/free no consumer)
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-29
 * Status: v2.6 - Bug de calloc/free corrigido
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdbool.h>
#include <stdarg.h>
#include <stdint.h>

#ifdef _WIN32
#include <windows.h>
#include <process.h>
#define THREAD_FUNC unsigned __stdcall
#define THREAD_HANDLE HANDLE
#define THREAD_CREATE(func, arg) _beginthreadex(NULL, 0, func, arg, 0, NULL)
#define THREAD_JOIN(handle) WaitForSingleObject((HANDLE)handle, INFINITE)
#define THREAD_CLOSE(handle) CloseHandle((HANDLE)handle)
#define STRAP_EXPORT __declspec(dllexport)
#define SLEEP_MS(ms) Sleep(ms)
#else
#include <pthread.h>
#include <unistd.h>
#include <sys/time.h>
#define THREAD_FUNC void*
#define THREAD_HANDLE pthread_t
#define THREAD_CREATE(func, arg) ({ pthread_t tid; pthread_create(&tid, NULL, func, arg); tid; })
#define THREAD_JOIN(handle) pthread_join(handle, NULL)
#define THREAD_CLOSE(handle) (void)0
#define STRAP_EXPORT __attribute__((visibility("default")))
#define SLEEP_MS(ms) usleep((ms) * 1000)
#endif

#define STRAP_QUEUE_SIZE 16
#define STRAP_MAX_BATCH 64
#define STRAP_MAX_HIDDEN 256
#define STRAP_MAX_INPUT 512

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

typedef struct {
    int batch_size;
    int input_size;
    int hidden_size;
} GRUDims;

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
    GRUDims dims;
    bool valid;
} GRUTask;

/* ============================================================================
 * WORKSPACE PRÉ-ALOCADO (sem calloc/free no consumer)
 * ============================================================================ */
typedef struct {
    float grad_z[STRAP_MAX_BATCH * STRAP_MAX_HIDDEN];
    float grad_h_tilde[STRAP_MAX_BATCH * STRAP_MAX_HIDDEN];
    float grad_r[STRAP_MAX_BATCH * STRAP_MAX_HIDDEN];
    float grad_concat_h[STRAP_MAX_BATCH * (STRAP_MAX_INPUT + STRAP_MAX_HIDDEN)];
    float concat_h[STRAP_MAX_BATCH * (STRAP_MAX_INPUT + STRAP_MAX_HIDDEN)];
    float concat[STRAP_MAX_BATCH * (STRAP_MAX_INPUT + STRAP_MAX_HIDDEN)];
    
    float dW_z[(STRAP_MAX_INPUT + STRAP_MAX_HIDDEN) * STRAP_MAX_HIDDEN];
    float dW_r[(STRAP_MAX_INPUT + STRAP_MAX_HIDDEN) * STRAP_MAX_HIDDEN];
    float dW_h[(STRAP_MAX_INPUT + STRAP_MAX_HIDDEN) * STRAP_MAX_HIDDEN];
    float db_z[STRAP_MAX_HIDDEN];
    float db_r[STRAP_MAX_HIDDEN];
    float db_h[STRAP_MAX_HIDDEN];
} GRUWorkspace;

typedef struct {
    GRUTask tasks[STRAP_QUEUE_SIZE];
    volatile uint32_t head;
    volatile uint32_t tail;
    volatile bool running;
    volatile bool consumer_ready;
    THREAD_HANDLE thread_handle;
    
    volatile uint64_t total_tasks;
    volatile uint64_t total_time_us;
    uint64_t start_time_us;
    uint64_t tasks_submitted;
    
    char log_buffer[64][256];
    volatile uint32_t log_head;
    volatile uint32_t log_tail;
    
    GRUWorkspace workspace;  // PRÉ-ALOCADO
    int max_batch;
    int max_hidden;
    int max_concat;
} STRAPRingBuffer;

static STRAPRingBuffer g_strap = {0};

static inline uint64_t get_time_us() {
#ifdef _WIN32
    LARGE_INTEGER freq, count;
    QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&count);
    return (uint64_t)(count.QuadPart * 1000000 / freq.QuadPart);
#else
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return (uint64_t)(tv.tv_sec * 1000000 + tv.tv_usec);
#endif
}

static void strap_log(const char* fmt, ...) {
    uint32_t next_head = (g_strap.log_head + 1) % 64;
    if (next_head == g_strap.log_tail) {
        return;
    }
    
    va_list args;
    va_start(args, fmt);
    vsnprintf(g_strap.log_buffer[g_strap.log_head], 256, fmt, args);
    va_end(args);
    
    atomic_store(&g_strap.log_head, next_head);
}

STRAP_EXPORT const char* strap_get_next_log(void) {
    if (g_strap.log_tail == g_strap.log_head) {
        return NULL;
    }
    
    static char buffer[256];
    strncpy(buffer, g_strap.log_buffer[g_strap.log_tail], 256);
    g_strap.log_tail = (g_strap.log_tail + 1) % 64;
    
    return buffer;
}

static bool strap_push(GRUTask* task) {
    uint32_t current_head = atomic_load(&g_strap.head);
    uint32_t next_head = (current_head + 1) % STRAP_QUEUE_SIZE;
    uint32_t tail = atomic_load(&g_strap.tail);
    
    while (next_head == tail) {
        SLEEP_MS(0);
        tail = atomic_load(&g_strap.tail);
        if (!g_strap.running) return false;
    }
    
    g_strap.tasks[current_head] = *task;
    g_strap.tasks[current_head].valid = true;
    atomic_store(&g_strap.head, next_head);
    g_strap.tasks_submitted++;
    
    return true;
}

static bool strap_pop(GRUTask* task) {
    uint32_t head = atomic_load(&g_strap.head);
    uint32_t tail = atomic_load(&g_strap.tail);
    
    if (head == tail) {
        return false;
    }
    
    *task = g_strap.tasks[tail];
    task->valid = false;
    tail = (tail + 1) % STRAP_QUEUE_SIZE;
    atomic_store(&g_strap.tail, tail);
    
    return true;
}

/* ============================================================================
 * CONSUMER BACKWARD: Usa workspace pré-alocado (SEM calloc/free)
 * ============================================================================ */
static void consumer_backward(GRUTask* task, GRUWorkspace* ws) {
    uint64_t t0 = get_time_us();
    
    int B = task->dims.batch_size;
    int I = task->dims.input_size;
    int H = task->dims.hidden_size;
    int concat_dim = I + H;
    
    float inv_batch = 1.0f / (float)B;
    
    // ZERAR workspace (em vez de calloc)
    memset(ws->grad_z, 0, B * H * sizeof(float));
    memset(ws->grad_h_tilde, 0, B * H * sizeof(float));
    memset(ws->grad_r, 0, B * H * sizeof(float));
    memset(ws->grad_concat_h, 0, B * concat_dim * sizeof(float));
    memset(ws->concat_h, 0, B * concat_dim * sizeof(float));
    memset(ws->concat, 0, B * concat_dim * sizeof(float));
    memset(ws->dW_z, 0, concat_dim * H * sizeof(float));
    memset(ws->dW_r, 0, concat_dim * H * sizeof(float));
    memset(ws->dW_h, 0, concat_dim * H * sizeof(float));
    memset(ws->db_z, 0, H * sizeof(float));
    memset(ws->db_r, 0, H * sizeof(float));
    memset(ws->db_h, 0, H * sizeof(float));
    
    // PASSO 1: Gradiente através de h_next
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
    
    // PASSO 2: Construir concat_h
    for (int b = 0; b < B; b++) {
        int base_h = b * concat_dim;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            ws->concat_h[base_h + h] = task->r[base_prev + h] * task->h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            ws->concat_h[base_h + H + i] = task->x[base_x + i];
        }
    }
    
    // PASSO 3: grad_concat_h = grad_h_tilde @ W_h.T
    for (int b = 0; b < B; b++) {
        float* grad_h_tilde_b = &ws->grad_h_tilde[b * H];
        float* grad_concat_h_b = &ws->grad_concat_h[b * concat_dim];
        
        for (int k = 0; k < concat_dim; k++) {
            float sum = 0.0f;
            for (int h = 0; h < H; h++) {
                sum += grad_h_tilde_b[h] * task->W_h[k * H + h];
            }
            grad_concat_h_b[k] = sum;
        }
    }
    
    // PASSO 4: dW_h
    for (int b = 0; b < B; b++) {
        float* concat_h_b = &ws->concat_h[b * concat_dim];
        float* grad_h_tilde_b = &ws->grad_h_tilde[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float ch_val = concat_h_b[k];
            for (int h = 0; h < H; h++) {
                ws->dW_h[k * H + h] += ch_val * grad_h_tilde_b[h];
            }
        }
    }
    for (int i = 0; i < concat_dim * H; i++) {
        ws->dW_h[i] *= inv_batch;
    }
    
    // PASSO 5: grad_r
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float sigmoid_deriv = task->r[idx] * (1.0f - task->r[idx]);
            ws->grad_r[idx] = ws->grad_concat_h[b * concat_dim + h] * task->h_prev[idx] * sigmoid_deriv;
        }
    }
    
    // PASSO 6: dW_r
    for (int b = 0; b < B; b++) {
        int base_concat = b * concat_dim;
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
        float* concat_b = &ws->concat[b * concat_dim];
        float* grad_r_b = &ws->grad_r[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                ws->dW_r[k * H + h] += c_val * grad_r_b[h];
            }
        }
    }
    for (int i = 0; i < concat_dim * H; i++) {
        ws->dW_r[i] *= inv_batch;
    }
    
    // PASSO 7: dW_z
    for (int b = 0; b < B; b++) {
        float* concat_b = &ws->concat[b * concat_dim];
        float* grad_z_b = &ws->grad_z[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                ws->dW_z[k * H + h] += c_val * grad_z_b[h];
            }
        }
    }
    for (int i = 0; i < concat_dim * H; i++) {
        ws->dW_z[i] *= inv_batch;
    }
    
    uint64_t t1 = get_time_us();
    g_strap.total_time_us += (t1 - t0);
    g_strap.total_tasks++;
    
    if (g_strap.total_tasks % 10 == 0) {
        strap_log("[STRAP] Task %llu processada (%.2f ms)", 
                  (unsigned long long)g_strap.total_tasks,
                  (t1 - t0) / 1000.0);
    }
}

static THREAD_FUNC consumer_thread_func(void* arg) {
    (void)arg;
    
    g_strap.consumer_ready = true;
    strap_log("[STRAP] Consumer thread iniciado");
    
    GRUTask task;
    while (g_strap.running) {
        if (strap_pop(&task)) {
            if (task.valid) {
                consumer_backward(&task, &g_strap.workspace);
                // NÃO libera arrays de entrada (são do Python)
            }
        } else {
            SLEEP_MS(1);
        }
    }
    
    strap_log("[STRAP] Consumer thread finalizado");
    return 0;
}

STRAP_EXPORT void strap_init(int max_batch, int max_hidden, int max_input) {
    if (g_strap.running) return;
    
    memset(&g_strap, 0, sizeof(STRAPRingBuffer));
    g_strap.start_time_us = get_time_us();
    g_strap.running = true;
    g_strap.consumer_ready = false;
    g_strap.tasks_submitted = 0;
    
    g_strap.max_batch = max_batch;
    g_strap.max_hidden = max_hidden;
    g_strap.max_concat = max_input + max_hidden;
    
#ifdef _WIN32
    g_strap.thread_handle = (THREAD_HANDLE)_beginthreadex(NULL, 0, consumer_thread_func, NULL, 0, NULL);
#else
    g_strap.thread_handle = THREAD_CREATE(consumer_thread_func, NULL);
#endif
    
    while (!g_strap.consumer_ready) {
        SLEEP_MS(1);
    }
    
    strap_log("[STRAP] Inicializado (queue=%d, max_batch=%d, max_hidden=%d)",
              STRAP_QUEUE_SIZE, max_batch, max_hidden);
    printf("[OK] GRU STRAP v2 inicializado (queue=%d, max_batch=%d, max_hidden=%d)\n",
           STRAP_QUEUE_SIZE, max_batch, max_hidden);
}

STRAP_EXPORT bool strap_submit(
    float* grad_h, float* x, float* h_prev,
    float* z, float* r, float* h_tilde,
    float* W_z, float* W_r, float* W_h,
    int batch_size, int input_size, int hidden_size
) {
    if (!g_strap.running) return false;
    
    GRUTask task;
    task.grad_h = grad_h;
    task.x = x;
    task.h_prev = h_prev;
    task.z = z;
    task.r = r;
    task.h_tilde = h_tilde;
    task.W_z = W_z;
    task.W_r = W_r;
    task.W_h = W_h;
    task.dims.batch_size = batch_size;
    task.dims.input_size = input_size;
    task.dims.hidden_size = hidden_size;
    task.valid = true;
    
    return strap_push(&task);
}

STRAP_EXPORT void strap_wait_and_get_gradients(
    float* dW_z, float* dW_r, float* dW_h,
    float* db_z, float* db_r, float* db_h
) {
    uint64_t submitted = g_strap.tasks_submitted;
    while (g_strap.total_tasks < submitted) {
        SLEEP_MS(1);
    }
    
    int concat_dim = g_strap.max_concat;
    int hidden = g_strap.max_hidden;
    
    memcpy(dW_z, g_strap.workspace.dW_z, concat_dim * hidden * sizeof(float));
    memcpy(dW_r, g_strap.workspace.dW_r, concat_dim * hidden * sizeof(float));
    memcpy(dW_h, g_strap.workspace.dW_h, concat_dim * hidden * sizeof(float));
    memcpy(db_z, g_strap.workspace.db_z, hidden * sizeof(float));
    memcpy(db_r, g_strap.workspace.db_r, hidden * sizeof(float));
    memcpy(db_h, g_strap.workspace.db_h, hidden * sizeof(float));
}

STRAP_EXPORT void strap_reset_gradients(void) {
    int concat_dim = g_strap.max_concat;
    int hidden = g_strap.max_hidden;
    
    memset(g_strap.workspace.dW_z, 0, concat_dim * hidden * sizeof(float));
    memset(g_strap.workspace.dW_r, 0, concat_dim * hidden * sizeof(float));
    memset(g_strap.workspace.dW_h, 0, concat_dim * hidden * sizeof(float));
    memset(g_strap.workspace.db_z, 0, hidden * sizeof(float));
    memset(g_strap.workspace.db_r, 0, hidden * sizeof(float));
    memset(g_strap.workspace.db_h, 0, hidden * sizeof(float));
}

STRAP_EXPORT const char* strap_get_stats(void) {
    static char stats[512];
    uint64_t elapsed_us = get_time_us() - g_strap.start_time_us;
    double elapsed_ms = elapsed_us / 1000.0;
    double tasks_per_sec = (g_strap.total_tasks > 0) ? 
        (g_strap.total_tasks / (elapsed_ms / 1000.0)) : 0.0;
    double avg_latency_ms = (g_strap.total_tasks > 0) ?
        (g_strap.total_time_us / 1000.0 / g_strap.total_tasks) : 0.0;
    
    snprintf(stats, sizeof(stats),
        "{\"total_tasks\": %llu, \"tasks_submitted\": %llu, \"elapsed_ms\": %.3f, \"tasks_per_sec\": %.2f, \"avg_latency_ms\": %.4f}",
        (unsigned long long)g_strap.total_tasks,
        (unsigned long long)g_strap.tasks_submitted,
        elapsed_ms,
        tasks_per_sec,
        avg_latency_ms
    );
    
    return stats;
}

STRAP_EXPORT void strap_shutdown(void) {
    if (!g_strap.running) return;
    
    strap_log("[STRAP] Shutting down...");
    
    g_strap.running = false;
    THREAD_JOIN(g_strap.thread_handle);
    THREAD_CLOSE(g_strap.thread_handle);
    
    printf("[OK] GRU STRAP v2 finalizado (%llu tarefas processadas)\n",
           (unsigned long long)g_strap.total_tasks);
}

#ifdef TEST_STRAP_V2
int main() {
    printf("[TESTE] GRU STRAP v2 (Correção Final: Workspace Pré-alocado)\n");
    printf("============================================================\n");
    
    strap_init(8, 64, 32);
    
    printf("[INFO] Submetendo 10 tarefas...\n");
    
    float* all_grad_h[10];
    float* all_x[10];
    float* all_h_prev[10];
    float* all_z[10];
    float* all_r[10];
    float* all_h_tilde[10];
    float* all_W_z[10];
    float* all_W_r[10];
    float* all_W_h[10];
    
    for (int i = 0; i < 10; i++) {
        int B = 8, I = 32, H = 64;
        int concat_dim = I + H;
        
        all_grad_h[i] = (float*)malloc(B * H * sizeof(float));
        all_x[i] = (float*)malloc(B * I * sizeof(float));
        all_h_prev[i] = (float*)malloc(B * H * sizeof(float));
        all_z[i] = (float*)malloc(B * H * sizeof(float));
        all_r[i] = (float*)malloc(B * H * sizeof(float));
        all_h_tilde[i] = (float*)malloc(B * H * sizeof(float));
        all_W_z[i] = (float*)malloc(concat_dim * H * sizeof(float));
        all_W_r[i] = (float*)malloc(concat_dim * H * sizeof(float));
        all_W_h[i] = (float*)malloc(concat_dim * H * sizeof(float));
        
        for (int j = 0; j < B * H; j++) {
            all_grad_h[i][j] = 0.1f;
            all_h_prev[i][j] = 0.2f;
            all_z[i][j] = 0.5f;
            all_r[i][j] = 0.5f;
            all_h_tilde[i][j] = 0.3f;
        }
        for (int j = 0; j < B * I; j++) {
            all_x[i][j] = 0.4f;
        }
        for (int j = 0; j < concat_dim * H; j++) {
            all_W_z[i][j] = 0.01f;
            all_W_r[i][j] = 0.01f;
            all_W_h[i][j] = 0.01f;
        }
        
        strap_submit(all_grad_h[i], all_x[i], all_h_prev[i], all_z[i], all_r[i], 
                     all_h_tilde[i], all_W_z[i], all_W_r[i], all_W_h[i], B, I, H);
    }
    
    printf("[INFO] Aguardando conclusão...\n");
    
    int B = 8, I = 32, H = 64;
    int concat_dim = I + H;
    
    float* dW_z = (float*)malloc(concat_dim * H * sizeof(float));
    float* dW_r = (float*)malloc(concat_dim * H * sizeof(float));
    float* dW_h = (float*)malloc(concat_dim * H * sizeof(float));
    float* db_z = (float*)malloc(H * sizeof(float));
    float* db_r = (float*)malloc(H * sizeof(float));
    float* db_h = (float*)malloc(H * sizeof(float));
    
    strap_wait_and_get_gradients(dW_z, dW_r, dW_h, db_z, db_r, db_h);
    
    // Liberar arrays de entrada APÓS wait_and_get_gradients
    for (int i = 0; i < 10; i++) {
        free(all_grad_h[i]);
        free(all_x[i]);
        free(all_h_prev[i]);
        free(all_z[i]);
        free(all_r[i]);
        free(all_h_tilde[i]);
        free(all_W_z[i]);
        free(all_W_r[i]);
        free(all_W_h[i]);
    }
    
    bool ok = true;
    for (int i = 0; i < concat_dim * H; i++) {
        if (!isfinite(dW_z[i]) || !isfinite(dW_r[i]) || !isfinite(dW_h[i])) {
            printf("[ER] gradiente não finito em índice %d\n", i);
            ok = false;
            break;
        }
    }
    
    printf("[INFO] %s\n", strap_get_stats());
    
    free(dW_z);
    free(dW_r);
    free(dW_h);
    free(db_z);
    free(db_r);
    free(db_h);
    
    strap_shutdown();
    
    printf("============================================================\n");
    printf(ok ? "[OK] Teste passou\n" : "[ER] Teste falhou\n");
    
    return ok ? 0 : 1;
}
#endif
