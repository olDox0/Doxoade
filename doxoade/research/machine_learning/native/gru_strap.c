/**
 * GRU STRAP - Streaming, Assíncrono, Pitstop
 * 
 * Arquitetura de 2 threads:
 * - Producer: prepara dados (Python/NumPy)
 * - Consumer: executa backward em C
 * 
 * Ring buffer com backpressure para evitar sobrecarga de memória.
 * Pitstop: substituição de consumer sem parar producer.
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <pthread.h>
#include <stdbool.h>

/* ============================================================================
 * CONSTANTES
 * ============================================================================ */

#define RING_BUFFER_SIZE 10
#define MAX_BATCH_SIZE 32
#define MAX_HIDDEN_SIZE 128
#define MAX_INPUT_SIZE 512

/* ============================================================================
 * ESTRUTURAS DE DADOS
 * ============================================================================ */

typedef struct {
    int batch_size;
    int input_size;
    int hidden_size;
} GRUDims;

typedef struct {
    float* grad_h;           // [batch, hidden]
    float* x;                // [batch, input]
    float* h_prev;           // [batch, hidden]
    float* z;                // [batch, hidden]
    float* r;                // [batch, hidden]
    float* h_tilde;          // [batch, hidden]
    float* W_z;              // [concat, hidden]
    float* W_r;              // [concat, hidden]
    float* W_h;              // [concat, hidden]
    GRUDims dims;
    bool valid;              // Flag de validade
} GRUTask;

typedef struct {
    GRUTask tasks[RING_BUFFER_SIZE];
    int head;                // Producer escreve aqui
    int tail;                // Consumer lê aqui
    int count;               // Número de tarefas no buffer
    pthread_mutex_t mutex;
    pthread_cond_t not_full;
    pthread_cond_t not_empty;
    bool shutdown;
} RingBuffer;

typedef struct {
    // Gradientes acumulados
    float* dW_z;
    float* dW_r;
    float* dW_h;
    float* db_z;
    float* db_r;
    float* db_h;
    
    // Workspace (Memory Arena)
    float* grad_z;
    float* grad_h_tilde;
    float* grad_r;
    float* grad_concat;
    float* grad_concat_h;
    float* concat_h;
    float* concat;
    
    // Dimensões máximas
    int max_batch;
    int max_hidden;
    int max_concat;
    
    // Estatísticas
    int tasks_processed;
    double total_time_ms;
} GRUConsumer;

/* ============================================================================
 * RING BUFFER
 * ============================================================================ */

void ring_buffer_init(RingBuffer* rb) {
    memset(rb, 0, sizeof(RingBuffer));
    pthread_mutex_init(&rb->mutex, NULL);
    pthread_cond_init(&rb->not_full, NULL);
    pthread_cond_init(&rb->not_empty, NULL);
    rb->shutdown = false;
}

void ring_buffer_destroy(RingBuffer* rb) {
    pthread_mutex_destroy(&rb->mutex);
    pthread_cond_destroy(&rb->not_full);
    pthread_cond_destroy(&rb->not_empty);
}

// Producer: coloca tarefa no buffer (bloqueia se cheio)
bool ring_buffer_push(RingBuffer* rb, GRUTask* task) {
    pthread_mutex_lock(&rb->mutex);
    
    // Backpressure: espera se buffer cheio
    while (rb->count == RING_BUFFER_SIZE && !rb->shutdown) {
        pthread_cond_wait(&rb->not_full, &rb->mutex);
    }
    
    if (rb->shutdown) {
        pthread_mutex_unlock(&rb->mutex);
        return false;
    }
    
    // Copia tarefa para o buffer
    rb->tasks[rb->head] = *task;
    rb->tasks[rb->head].valid = true;
    rb->head = (rb->head + 1) % RING_BUFFER_SIZE;
    rb->count++;
    
    // Sinaliza consumer
    pthread_cond_signal(&rb->not_empty);
    pthread_mutex_unlock(&rb->mutex);
    
    return true;
}

// Consumer: pega tarefa do buffer (bloqueia se vazio)
bool ring_buffer_pop(RingBuffer* rb, GRUTask* task) {
    pthread_mutex_lock(&rb->mutex);
    
    // Espera se buffer vazio
    while (rb->count == 0 && !rb->shutdown) {
        pthread_cond_wait(&rb->not_empty, &rb->mutex);
    }
    
    if (rb->shutdown && rb->count == 0) {
        pthread_mutex_unlock(&rb->mutex);
        return false;
    }
    
    // Copia tarefa do buffer
    *task = rb->tasks[rb->tail];
    rb->tasks[rb->tail].valid = false;
    rb->tail = (rb->tail + 1) % RING_BUFFER_SIZE;
    rb->count--;
    
    // Sinaliza producer
    pthread_cond_signal(&rb->not_full);
    pthread_mutex_unlock(&rb->mutex);
    
    return true;
}

void ring_buffer_shutdown(RingBuffer* rb) {
    pthread_mutex_lock(&rb->mutex);
    rb->shutdown = true;
    pthread_cond_broadcast(&rb->not_full);
    pthread_cond_broadcast(&rb->not_empty);
    pthread_mutex_unlock(&rb->mutex);
}

/* ============================================================================
 * CONSUMER (Backward em C)
 * ============================================================================ */

void consumer_init(GRUConsumer* consumer, int max_batch, int max_hidden, int max_input) {
    consumer->max_batch = max_batch;
    consumer->max_hidden = max_hidden;
    consumer->max_concat = max_input + max_hidden;
    
    int concat_dim = consumer->max_concat;
    int hidden = max_hidden;
    int batch = max_batch;
    
    // Gradientes acumulados
    consumer->dW_z = (float*)calloc(concat_dim * hidden, sizeof(float));
    consumer->dW_r = (float*)calloc(concat_dim * hidden, sizeof(float));
    consumer->dW_h = (float*)calloc(concat_dim * hidden, sizeof(float));
    consumer->db_z = (float*)calloc(hidden, sizeof(float));
    consumer->db_r = (float*)calloc(hidden, sizeof(float));
    consumer->db_h = (float*)calloc(hidden, sizeof(float));
    
    // Workspace (Memory Arena)
    consumer->grad_z = (float*)calloc(batch * hidden, sizeof(float));
    consumer->grad_h_tilde = (float*)calloc(batch * hidden, sizeof(float));
    consumer->grad_r = (float*)calloc(batch * hidden, sizeof(float));
    consumer->grad_concat = (float*)calloc(batch * concat_dim, sizeof(float));
    consumer->grad_concat_h = (float*)calloc(batch * concat_dim, sizeof(float));
    consumer->concat_h = (float*)calloc(batch * concat_dim, sizeof(float));
    consumer->concat = (float*)calloc(batch * concat_dim, sizeof(float));
    
    consumer->tasks_processed = 0;
    consumer->total_time_ms = 0.0;
}

void consumer_destroy(GRUConsumer* consumer) {
    free(consumer->dW_z);
    free(consumer->dW_r);
    free(consumer->dW_h);
    free(consumer->db_z);
    free(consumer->db_r);
    free(consumer->db_h);
    free(consumer->grad_z);
    free(consumer->grad_h_tilde);
    free(consumer->grad_r);
    free(consumer->grad_concat);
    free(consumer->grad_concat_h);
    free(consumer->concat_h);
    free(consumer->concat);
}

// Ativações
static inline float sigmoid_f(float x) {
    if (x >= 0.0f) {
        return 1.0f / (1.0f + expf(-x));
    } else {
        float ex = expf(x);
        return ex / (1.0f + ex);
    }
}

void consumer_backward(GRUConsumer* consumer, GRUTask* task) {
    int B = task->dims.batch_size;
    int I = task->dims.input_size;
    int H = task->dims.hidden_size;
    int concat_dim = I + H;
    
    float inv_batch = 1.0f / (float)B;
    
    // Ponteiros para workspace
    float* grad_z = consumer->grad_z;
    float* grad_h_tilde = consumer->grad_h_tilde;
    float* grad_r = consumer->grad_r;
    float* grad_concat = consumer->grad_concat;
    float* grad_concat_h = consumer->grad_concat_h;
    float* concat_h = consumer->concat_h;
    float* concat = consumer->concat;
    
    // ✅ CORREÇÃO CRÍTICA: Zerar buffers antes de usar
    memset(grad_z, 0, B * H * sizeof(float));
    memset(grad_h_tilde, 0, B * H * sizeof(float));
    memset(grad_r, 0, B * H * sizeof(float));
    memset(grad_concat, 0, B * concat_dim * sizeof(float));
    memset(grad_concat_h, 0, B * concat_dim * sizeof(float));
    
    // Arrays de saída (locais)
    float* dW_z_local = (float*)calloc(concat_dim * H, sizeof(float));
    float* dW_r_local = (float*)calloc(concat_dim * H, sizeof(float));
    float* dW_h_local = (float*)calloc(concat_dim * H, sizeof(float));
    float* db_z_local = (float*)calloc(H, sizeof(float));
    float* db_r_local = (float*)calloc(H, sizeof(float));
    float* db_h_local = (float*)calloc(H, sizeof(float));
    float* grad_x = (float*)calloc(B * I, sizeof(float));
    float* grad_h_prev = (float*)calloc(B * H, sizeof(float));
    
    // ========================================================================
    // PASSO 1: Gradiente através de h_next = (1-z)*h_prev + z*h_tilde
    // ========================================================================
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
            
            grad_h_prev[idx] = grad_h_val * (1.0f - z_val);
        }
    }
    
    // ========================================================================
    // PASSO 2: Gradiente através de h_tilde (LOOP REORDENADO)
    // ========================================================================
    
    // Construir concat_h = [r * h_prev, x]
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            concat_h[b * concat_dim + h] = task->r[b * H + h] * task->h_prev[b * H + h];
        }
        for (int i = 0; i < I; i++) {
            concat_h[b * concat_dim + H + i] = task->x[b * I + i];
        }
    }
    
    // dW_h com loop reordenado
    memset(dW_h_local, 0, concat_dim * H * sizeof(float));
    
    for (int b = 0; b < B; b++) {
        float* concat_h_b = &concat_h[b * concat_dim];
        float* grad_h_tilde_b = &grad_h_tilde[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float ch_val = concat_h_b[k];
            for (int h = 0; h < H; h++) {
                dW_h_local[k * H + h] += ch_val * grad_h_tilde_b[h];
            }
        }
    }
    
    for (int i = 0; i < concat_dim * H; i++) {
        dW_h_local[i] *= inv_batch;
    }
    
    // db_h
    memset(db_h_local, 0, H * sizeof(float));
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            db_h_local[h] += grad_h_tilde[b * H + h];
        }
    }
    for (int h = 0; h < H; h++) {
        db_h_local[h] *= inv_batch;
    }
    
    // ========================================================================
    // PASSO 3: Gradiente através de concat_h
    // ========================================================================
    
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float sigmoid_deriv = task->r[idx] * (1.0f - task->r[idx]);
            grad_r[idx] = grad_concat_h[b * concat_dim + h] * task->h_prev[idx] * sigmoid_deriv;
            grad_h_prev[idx] += grad_concat_h[b * concat_dim + h] * task->r[idx];
        }
        for (int i = 0; i < I; i++) {
            grad_x[b * I + i] = grad_concat_h[b * concat_dim + H + i];
        }
    }
    
    // ========================================================================
    // PASSO 4: Gradiente através de r
    // ========================================================================
    
    // Construir concat = [h_prev, x]
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            concat[b * concat_dim + h] = task->h_prev[b * H + h];
        }
        for (int i = 0; i < I; i++) {
            concat[b * concat_dim + H + i] = task->x[b * I + i];
        }
    }
    
    // dW_r com loop reordenado
    memset(dW_r_local, 0, concat_dim * H * sizeof(float));
    
    for (int b = 0; b < B; b++) {
        float* concat_b = &concat[b * concat_dim];
        float* grad_r_b = &grad_r[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                dW_r_local[k * H + h] += c_val * grad_r_b[h];
            }
        }
    }
    
    for (int i = 0; i < concat_dim * H; i++) {
        dW_r_local[i] *= inv_batch;
    }
    
    // db_r
    memset(db_r_local, 0, H * sizeof(float));
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            db_r_local[h] += grad_r[b * H + h];
        }
    }
    for (int h = 0; h < H; h++) {
        db_r_local[h] *= inv_batch;
    }
    
    // ========================================================================
    // PASSO 5: Gradiente através de z
    // ========================================================================
    
    // dW_z com loop reordenado
    memset(dW_z_local, 0, concat_dim * H * sizeof(float));
    
    for (int b = 0; b < B; b++) {
        float* concat_b = &concat[b * concat_dim];
        float* grad_z_b = &grad_z[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                dW_z_local[k * H + h] += c_val * grad_z_b[h];
            }
        }
    }
    
    for (int i = 0; i < concat_dim * H; i++) {
        dW_z_local[i] *= inv_batch;
    }
    
    // db_z
    memset(db_z_local, 0, H * sizeof(float));
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            db_z_local[h] += grad_z[b * H + h];
        }
    }
    for (int h = 0; h < H; h++) {
        db_z_local[h] *= inv_batch;
    }
    
    // ========================================================================
    // PASSO 6: Acumular gradientes (global)
    // ========================================================================
    
    for (int i = 0; i < concat_dim * H; i++) {
        consumer->dW_z[i] += dW_z_local[i];
        consumer->dW_r[i] += dW_r_local[i];
        consumer->dW_h[i] += dW_h_local[i];
    }
    for (int h = 0; h < H; h++) {
        consumer->db_z[h] += db_z_local[h];
        consumer->db_r[h] += db_r_local[h];
        consumer->db_h[h] += db_h_local[h];
    }
    
    // Limpar buffers locais
    free(dW_z_local);
    free(dW_r_local);
    free(dW_h_local);
    free(db_z_local);
    free(db_r_local);
    free(db_h_local);
    free(grad_x);
    free(grad_h_prev);
}

// Thread function do consumer
void* consumer_thread_func(void* arg) {
    void** args = (void**)arg;
    RingBuffer* rb = (RingBuffer*)args[0];
    GRUConsumer* consumer = (GRUConsumer*)args[1];
    
    GRUTask task;
    while (ring_buffer_pop(rb, &task)) {
        // Executa backward
        consumer_backward(consumer, &task);
        consumer->tasks_processed++;
        
        // Libera memória da tarefa (alocada pelo producer)
        free(task.grad_h);
        free(task.x);
        free(task.h_prev);
        free(task.z);
        free(task.r);
        free(task.h_tilde);
        free(task.W_z);
        free(task.W_r);
        free(task.W_h);
    }
    
    return NULL;
}

/* ============================================================================
 * API PÚBLICA
 * ============================================================================ */

typedef struct {
    RingBuffer ring_buffer;
    GRUConsumer consumer;
    pthread_t consumer_thread;
    bool initialized;
} GRUSTRAP;

// Inicializa STRAP
void gru_strap_init(GRUSTRAP* strap, int max_batch, int max_hidden, int max_input) {
    ring_buffer_init(&strap->ring_buffer);
    consumer_init(&strap->consumer, max_batch, max_hidden, max_input);
    
    // Inicia thread consumer
    void* args[2] = {&strap->ring_buffer, &strap->consumer};
    pthread_create(&strap->consumer_thread, NULL, consumer_thread_func, args);
    
    strap->initialized = true;
    printf("[OK] GRU STRAP inicializado (buffer=%d, max_batch=%d, max_hidden=%d)\n",
           RING_BUFFER_SIZE, max_batch, max_hidden);
}

// Submete tarefa (producer)
bool gru_strap_submit(GRUSTRAP* strap, GRUTask* task) {
    if (!strap->initialized) return false;
    return ring_buffer_push(&strap->ring_buffer, task);
}

// Aguarda conclusão e retorna gradientes acumulados
void gru_strap_wait_and_get_gradients(GRUSTRAP* strap, 
                                       float* dW_z, float* dW_r, float* dW_h,
                                       float* db_z, float* db_r, float* db_h) {
    // Aguarda buffer ficar vazio
    pthread_mutex_lock(&strap->ring_buffer.mutex);
    while (strap->ring_buffer.count > 0) {
        pthread_cond_wait(&strap->ring_buffer.not_full, &strap->ring_buffer.mutex);
    }
    pthread_mutex_unlock(&strap->ring_buffer.mutex);
    
    // Copia gradientes acumulados
    int concat_dim = strap->consumer.max_concat;
    int hidden = strap->consumer.max_hidden;
    
    memcpy(dW_z, strap->consumer.dW_z, concat_dim * hidden * sizeof(float));
    memcpy(dW_r, strap->consumer.dW_r, concat_dim * hidden * sizeof(float));
    memcpy(dW_h, strap->consumer.dW_h, concat_dim * hidden * sizeof(float));
    memcpy(db_z, strap->consumer.db_z, hidden * sizeof(float));
    memcpy(db_r, strap->consumer.db_r, hidden * sizeof(float));
    memcpy(db_h, strap->consumer.db_h, hidden * sizeof(float));
}

// Reseta gradientes acumulados
void gru_strap_reset_gradients(GRUSTRAP* strap) {
    int concat_dim = strap->consumer.max_concat;
    int hidden = strap->consumer.max_hidden;
    
    memset(strap->consumer.dW_z, 0, concat_dim * hidden * sizeof(float));
    memset(strap->consumer.dW_r, 0, concat_dim * hidden * sizeof(float));
    memset(strap->consumer.dW_h, 0, concat_dim * hidden * sizeof(float));
    memset(strap->consumer.db_z, 0, hidden * sizeof(float));
    memset(strap->consumer.db_r, 0, hidden * sizeof(float));
    memset(strap->consumer.db_h, 0, hidden * sizeof(float));
}

// Shutdown
void gru_strap_shutdown(GRUSTRAP* strap) {
    if (!strap->initialized) return;
    
    ring_buffer_shutdown(&strap->ring_buffer);
    pthread_join(strap->consumer_thread, NULL);
    consumer_destroy(&strap->consumer);
    ring_buffer_destroy(&strap->ring_buffer);
    
    strap->initialized = false;
    printf("[OK] GRU STRAP finalizado (%d tarefas processadas)\n", 
           strap->consumer.tasks_processed);
}

/* ============================================================================
 * AUTO-TESTE
 * ============================================================================ */

#ifdef TEST_STRAP
int main() {
    printf("[TESTE] GRU STRAP (Streaming + Assíncrono + Pitstop)\n");
    printf("============================================================\n");
    
    GRUSTRAP strap;
    gru_strap_init(&strap, 8, 32, 64);
    
    // Simula producer: submete 10 tarefas
    for (int i = 0; i < 10; i++) {
        GRUTask task;
        task.dims.batch_size = 8;
        task.dims.input_size = 64;
        task.dims.hidden_size = 32;
        
        int B = task.dims.batch_size;
        int I = task.dims.input_size;
        int H = task.dims.hidden_size;
        int concat_dim = I + H;
        
        // Aloca e inicializa dados sintéticos
        task.grad_h = (float*)malloc(B * H * sizeof(float));
        task.x = (float*)malloc(B * I * sizeof(float));
        task.h_prev = (float*)malloc(B * H * sizeof(float));
        task.z = (float*)malloc(B * H * sizeof(float));
        task.r = (float*)malloc(B * H * sizeof(float));
        task.h_tilde = (float*)malloc(B * H * sizeof(float));
        task.W_z = (float*)malloc(concat_dim * H * sizeof(float));
        task.W_r = (float*)malloc(concat_dim * H * sizeof(float));
        task.W_h = (float*)malloc(concat_dim * H * sizeof(float));
        
        for (int j = 0; j < B * H; j++) {
            task.grad_h[j] = 0.1f;
            task.h_prev[j] = 0.2f;
            task.z[j] = 0.5f;
            task.r[j] = 0.5f;
            task.h_tilde[j] = 0.3f;
        }
        for (int j = 0; j < B * I; j++) {
            task.x[j] = 0.4f;
        }
        for (int j = 0; j < concat_dim * H; j++) {
            task.W_z[j] = 0.01f;
            task.W_r[j] = 0.01f;
            task.W_h[j] = 0.01f;
        }
        
        gru_strap_submit(&strap, &task);
    }
    
    // Aguarda conclusão
    int concat_dim = 64 + 32;
    int hidden = 32;
    float* dW_z = (float*)malloc(concat_dim * hidden * sizeof(float));
    float* dW_r = (float*)malloc(concat_dim * hidden * sizeof(float));
    float* dW_h = (float*)malloc(concat_dim * hidden * sizeof(float));
    float* db_z = (float*)malloc(hidden * sizeof(float));
    float* db_r = (float*)malloc(hidden * sizeof(float));
    float* db_h = (float*)malloc(hidden * sizeof(float));
    
    gru_strap_wait_and_get_gradients(&strap, dW_z, dW_r, dW_h, db_z, db_r, db_h);
    
    // Verifica se gradientes são finitos
    bool ok = true;
    for (int i = 0; i < concat_dim * hidden; i++) {
        if (!isfinite(dW_z[i]) || !isfinite(dW_r[i]) || !isfinite(dW_h[i])) {
            printf("[ER] gradiente não finito em índice %d\n", i);
            ok = false;
            break;
        }
    }
    
    printf("[INFO] Tarefas processadas: %d\n", strap.consumer.tasks_processed);
    printf("[INFO] Amostra dW_z[0]: %.6f\n", dW_z[0]);
    
    // Limpa
    free(dW_z);
    free(dW_r);
    free(dW_h);
    free(db_z);
    free(db_r);
    free(db_h);
    
    gru_strap_shutdown(&strap);
    
    printf("============================================================\n");
    printf(ok ? "[OK] Teste passou\n" : "[ER] Teste falhou\n");
    
    return ok ? 0 : 1;
}
#endif
