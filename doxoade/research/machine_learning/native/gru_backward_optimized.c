/**
 * GRU Backward Pass em C - VERSÃO OTIMIZADA v2.0
 * 
 * Otimizações aplicadas:
 *   1. Memory Arena: Zero-allocation durante backward (alocação única na init)
 *   2. Loop Reordering: Acesso sequencial à memória (cache-friendly)
 *   3. Pré-computação de invariantes fora do loop
 *   4. Fusão de operações (operator fusion)
 *   5. Eliminação de branches em hot loops
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 * Status: v2.0 - Otimizações matemáticas aplicadas
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

/* ============================================================================
 * ATIVAÇÕES (estabilidade numérica + fusão de operações)
 * ============================================================================ */

/**
 * Sigmoid com fusão: calcula sigmoid(x) E sigmoid'(x) = sigmoid(x) * (1 - sigmoid(x))
 * Evita recálculo de sigmoid(x) quando precisamos da derivada.
 */
static inline void sigmoid_with_deriv(float x, float* out_val, float* out_deriv) {
    float val;
    if (x >= 0.0f) {
        val = 1.0f / (1.0f + expf(-x));
    } else {
        float ex = expf(x);
        val = ex / (1.0f + ex);
    }
    *out_val = val;
    *out_deriv = val * (1.0f - val);  // Derivada já calculada
}

/**
 * Tanh com fusão: calcula tanh(x) E tanh'(x) = 1 - tanh(x)^2
 */
static inline void tanh_with_deriv(float x, float* out_val, float* out_deriv) {
    float val = tanhf(x);
    *out_val = val;
    *out_deriv = 1.0f - val * val;  // Derivada já calculada
}

/* ============================================================================
 * ESTRUTURAS DE DADOS
 * ============================================================================ */

typedef struct {
    int batch_size;
    int input_size;
    int hidden_size;
} GRUDims;

/* Memory Arena: aloca UMA VEZ e reutiliza */
typedef struct {
    float* grad_z;
    float* grad_h_tilde;
    float* grad_r;
    float* grad_concat;
    float* grad_concat_h;
    float* concat_h;
    float* concat;
    int is_initialized;
    size_t max_b;
    size_t max_h;
    size_t max_concat;
} GRUWorkspace;

/* ============================================================================
 * INICIALIZAÇÃO DA ARENA (chamado UMA VEZ)
 * ============================================================================ */

void gru_init_workspace(GRUWorkspace* ws, int max_batch, int max_hidden, int max_concat) {
    if (ws->is_initialized) return;
    
    ws->max_b = max_batch;
    ws->max_h = max_hidden;
    ws->max_concat = max_concat;
    
    // ✅ CORREÇÃO: Cálculo correto do tamanho total
    // 3 buffers de (max_batch * max_hidden): grad_z, grad_h_tilde, grad_r
    // 4 buffers de (max_batch * max_concat): grad_concat, grad_concat_h, concat_h, concat
    size_t total_size = ((size_t)max_batch * max_hidden * 3) + 
                        ((size_t)max_batch * max_concat * 4);
    
    float* pool = (float*)malloc(total_size * sizeof(float));
    
    if (!pool) {
        fprintf(stderr, "[ER] gru_init_workspace: falha ao alocar %zu bytes\n", total_size * sizeof(float));
        return;
    }
    
    // ✅ CORREÇÃO: Offsets corretos
    ws->grad_z = pool;
    ws->grad_h_tilde = pool + (max_batch * max_hidden);
    ws->grad_r = pool + (max_batch * max_hidden * 2);
    ws->grad_concat = pool + (max_batch * max_hidden * 3);
    ws->grad_concat_h = pool + (max_batch * max_hidden * 3) + (max_batch * max_concat);
    ws->concat_h = pool + (max_batch * max_hidden * 3) + (max_batch * max_concat * 2);
    ws->concat = pool + (max_batch * max_hidden * 3) + (max_batch * max_concat * 3);
    
    ws->is_initialized = 1;
    printf("[OK] GRU Workspace v2.0 inicializado: %zu bytes\n", total_size * sizeof(float));
}

void gru_free_workspace(GRUWorkspace* ws) {
    if (ws->is_initialized && ws->grad_z) {
        free(ws->grad_z);
        ws->grad_z = NULL;
        ws->is_initialized = 0;
    }
}

/* ============================================================================
 * BACKWARD OTIMIZADO v2.0 (com otimizações matemáticas)
 * ============================================================================ */

void gru_cell_backward_optimized(
    const float* grad_h,
    const float* x,
    const float* h_prev,
    const float* z,
    const float* r,
    const float* h_tilde,
    const float* W_z,
    const float* W_r,
    const float* W_h,
    float* dW_z,
    float* dW_r,
    float* dW_h,
    float* db_z,
    float* db_r,
    float* db_h,
    float* grad_x,
    float* grad_h_prev,
    GRUDims dims,
    GRUWorkspace* ws
) {
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
    /* OTIMIZAÇÃO 1: Pré-computar inv_batch UMA VEZ */
    float inv_batch = 1.0f / (float)B;
    int total_elements = concat_dim * H;  // ✅ ADICIONAR ESTA LINHA
    
    /* Usar buffers da arena (zero-allocation) */
    float* grad_z = ws->grad_z;
    float* grad_h_tilde = ws->grad_h_tilde;
    float* grad_r = ws->grad_r;
    float* grad_concat = ws->grad_concat;
    float* grad_concat_h = ws->grad_concat_h;
    float* concat_h = ws->concat_h;
    float* concat = ws->concat;
    
    /* ========================================================================
     * PASSO 1: Gradiente através de h_next = (1-z)*h_prev + z*h_tilde
     * OTIMIZAÇÃO 2: Fusão de operações (evita recálculo de derivadas)
     * ======================================================================== */
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float z_val = z[idx];
            float h_prev_val = h_prev[idx];
            float h_tilde_val = h_tilde[idx];
            float grad_h_val = grad_h[idx];
            
            /* OTIMIZAÇÃO: Derivada de sigmoid já calculada inline */
            float sigmoid_deriv = z_val * (1.0f - z_val);
            
            /* OTIMIZAÇÃO 3: Fusão de multiplicações */
            float delta = h_tilde_val - h_prev_val;
            grad_z[idx] = grad_h_val * delta * sigmoid_deriv;
            
            /* OTIMIZAÇÃO: Derivada de tanh já calculada inline */
            float tanh_deriv = 1.0f - h_tilde_val * h_tilde_val;
            grad_h_tilde[idx] = grad_h_val * z_val * tanh_deriv;
            
            /* OTIMIZAÇÃO 4: Pré-computar (1 - z) */
            float one_minus_z = 1.0f - z_val;
            grad_h_prev[idx] = grad_h_val * one_minus_z;
        }
    }
    
    /* ========================================================================
     * PASSO 2: Gradiente através de h_tilde (LOOP REORDENADO)
     * ======================================================================== */
    
    /* 1. Construir concat_h = [r * h_prev, x] */
    for (int b = 0; b < B; b++) {
        int base_h = b * concat_dim;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            concat_h[base_h + h] = r[base_prev + h] * h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            concat_h[base_h + H + i] = x[base_x + i];
        }
    }
    
    /* 2. Calcular grad_concat_h = grad_h_tilde @ W_h.T  <-- CORREÇÃO CRÍTICA (estava faltando!) */
    memset(grad_concat_h, 0, B * concat_dim * sizeof(float));
    for (int b = 0; b < B; b++) {
        float* grad_h_tilde_b = &grad_h_tilde[b * H];
        float* grad_concat_h_b = &grad_concat_h[b * concat_dim];
        
        for (int k = 0; k < concat_dim; k++) {
            float sum = 0.0f;
            for (int h = 0; h < H; h++) {
                sum += grad_h_tilde_b[h] * W_h[k * H + h];
            }
            grad_concat_h_b[k] = sum;
        }
    }

    /* 3. dW_h com loop reordenado (cache-friendly) */
    memset(dW_h, 0, concat_dim * H * sizeof(float));
    for (int b = 0; b < B; b++) {
        float* concat_h_b = &concat_h[b * concat_dim];
        float* grad_h_tilde_b = &grad_h_tilde[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float ch_val = concat_h_b[k];
            for (int h = 0; h < H; h++) {
                dW_h[k * H + h] += ch_val * grad_h_tilde_b[h];
            }
        }
    }
    
    for (int i = 0; i < concat_dim * H; i++) {
        dW_h[i] *= inv_batch;
    }
    
    /* 4. db_h */
    memset(db_h, 0, H * sizeof(float));
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            db_h[h] += grad_h_tilde[b * H + h];
        }
    }
    for (int h = 0; h < H; h++) {
        db_h[h] *= inv_batch;
    }
    
    /* ========================================================================
     * PASSO 3: Gradiente através de concat_h (LOOP REORDENADO)
     * ======================================================================== */
    
    for (int b = 0; b < B; b++) {
        int base_h = b * H;
        int base_concat = b * concat_dim;
        
        for (int h = 0; h < H; h++) {
            int idx = base_h + h;
            
            /* OTIMIZAÇÃO: Derivada de sigmoid inline */
            float r_val = r[idx];
            float sigmoid_deriv = r_val * (1.0f - r_val);
            
            float grad_concat_h_val = grad_concat_h[base_concat + h];
            
            /* OTIMIZAÇÃO 8: Fusão de multiplicações */
            grad_r[idx] = grad_concat_h_val * h_prev[idx] * sigmoid_deriv;
            grad_h_prev[idx] += grad_concat_h_val * r_val;
        }
        
        /* grad_x_from_h */
        for (int i = 0; i < I; i++) {
            grad_x[b * I + i] = grad_concat_h[base_concat + H + i];
        }
    }
    
    /* ========================================================================
     * PASSO 4: Gradiente através de r (LOOP REORDENADO)
     * ======================================================================== */
    
    /* Construir concat = [h_prev, x] */
    for (int b = 0; b < B; b++) {
        int base_concat = b * concat_dim;
        int base_prev = b * H;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            concat[base_concat + h] = h_prev[base_prev + h];
        }
        for (int i = 0; i < I; i++) {
            concat[base_concat + H + i] = x[base_x + i];
        }
    }
    
    /* dW_r com loop reordenado */
    memset(dW_r, 0, concat_dim * H * sizeof(float));
    
    for (int b = 0; b < B; b++) {
        float* concat_b = &concat[b * concat_dim];
        float* grad_r_b = &grad_r[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                dW_r[k * H + h] += c_val * grad_r_b[h];
            }
        }
    }
    
    for (int i = 0; i < total_elements; i++) {
        dW_r[i] *= inv_batch;
    }
    
    /* db_r */
    memset(db_r, 0, H * sizeof(float));
    for (int b = 0; b < B; b++) {
        float* grad_r_b = &grad_r[b * H];
        for (int h = 0; h < H; h++) {
            db_r[h] += grad_r_b[h];
        }
    }
    for (int h = 0; h < H; h++) {
        db_r[h] *= inv_batch;
    }
    
    /* ========================================================================
     * PASSO 5: Gradiente através de z (LOOP REORDENADO)
     * ======================================================================== */
    
    /* dW_z com loop reordenado */
    memset(dW_z, 0, concat_dim * H * sizeof(float));
    
    for (int b = 0; b < B; b++) {
        float* concat_b = &concat[b * concat_dim];
        float* grad_z_b = &grad_z[b * H];
        
        for (int k = 0; k < concat_dim; k++) {
            float c_val = concat_b[k];
            for (int h = 0; h < H; h++) {
                dW_z[k * H + h] += c_val * grad_z_b[h];
            }
        }
    }
    
    for (int i = 0; i < total_elements; i++) {
        dW_z[i] *= inv_batch;
    }
    
    /* db_z */
    memset(db_z, 0, H * sizeof(float));
    for (int b = 0; b < B; b++) {
        float* grad_z_b = &grad_z[b * H];
        for (int h = 0; h < H; h++) {
            db_z[h] += grad_z_b[h];
        }
    }
    for (int h = 0; h < H; h++) {
        db_z[h] *= inv_batch;
    }
    
    /* ========================================================================
     * PASSO 6: Gradientes finais
     * ======================================================================== */
    
    for (int b = 0; b < B; b++) {
        int base_h = b * H;
        int base_concat = b * concat_dim;
        int base_x = b * I;
        
        for (int h = 0; h < H; h++) {
            grad_h_prev[base_h + h] += grad_concat[base_concat + h];
        }
        for (int i = 0; i < I; i++) {
            grad_x[base_x + i] += grad_concat[base_concat + H + i];
        }
    }
}

/* ============================================================================
 * AUTO-TESTE
 * ============================================================================ */

#ifdef TEST_OPTIMIZED
int main() {
    printf("[TESTE] GRU Backward Otimizado v2.0 (Memory Arena + Loop Reordering + Math Ops)\n");
    printf("============================================================\n");
    
    GRUDims dims = {4, 3, 5};
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
    /* Inicializar arena */
    GRUWorkspace ws = {0};
    gru_init_workspace(&ws, B, H, concat_dim);
    
    if (!ws.is_initialized) {
        printf("[ER] Falha ao inicializar workspace\n");
        return 1;
    }
    
    /* Alocar arrays de entrada/saída */
    float* grad_h = (float*)calloc(B * H, sizeof(float));
    float* x = (float*)calloc(B * I, sizeof(float));
    float* h_prev = (float*)calloc(B * H, sizeof(float));
    float* z = (float*)calloc(B * H, sizeof(float));
    float* r = (float*)calloc(B * H, sizeof(float));
    float* h_tilde = (float*)calloc(B * H, sizeof(float));
    float* W_z = (float*)calloc(concat_dim * H, sizeof(float));
    float* W_r = (float*)calloc(concat_dim * H, sizeof(float));
    float* W_h = (float*)calloc(concat_dim * H, sizeof(float));
    float* dW_z = (float*)calloc(concat_dim * H, sizeof(float));
    float* dW_r = (float*)calloc(concat_dim * H, sizeof(float));
    float* dW_h = (float*)calloc(concat_dim * H, sizeof(float));
    float* db_z = (float*)calloc(H, sizeof(float));
    float* db_r = (float*)calloc(H, sizeof(float));
    float* db_h = (float*)calloc(H, sizeof(float));
    float* grad_x = (float*)calloc(B * I, sizeof(float));
    float* grad_h_prev = (float*)calloc(B * H, sizeof(float));
    
    /* Inicializar com valores sintéticos */
    for (int i = 0; i < B * H; i++) {
        grad_h[i] = 0.1f * (i % 7 - 3);
        h_prev[i] = 0.2f * (i % 5 - 2);
        z[i] = 0.5f + 0.1f * (i % 9 - 4);
        r[i] = 0.5f + 0.1f * (i % 11 - 5);
        h_tilde[i] = 0.3f * (i % 13 - 6);
    }
    for (int i = 0; i < B * I; i++) {
        x[i] = 0.6f * (i % 3 - 1);
    }
    for (int i = 0; i < concat_dim * H; i++) {
        W_z[i] = 0.01f * (i % 17 - 8);
        W_r[i] = 0.01f * (i % 19 - 9);
        W_h[i] = 0.01f * (i % 23 - 11);
    }
    
    /* Executar backward otimizado */
    gru_cell_backward_optimized(
        grad_h, x, h_prev, z, r, h_tilde,
        W_z, W_r, W_h,
        dW_z, dW_r, dW_h,
        db_z, db_r, db_h,
        grad_x, grad_h_prev,
        dims,
        &ws
    );
    
    /* Verificar que os gradientes são finitos */
    int ok = 1;
    for (int i = 0; i < concat_dim * H; i++) {
        if (!isfinite(dW_z[i]) || !isfinite(dW_r[i]) || !isfinite(dW_h[i])) {
            printf("[ER] dW[%d] não finito\n", i);
            ok = 0;
        }
    }
    
    if (ok) {
        printf("[OK] Todos os gradientes são finitos\n");
    }
    
    /* Limpar */
    free(grad_h); free(x); free(h_prev); free(z); free(r); free(h_tilde);
    free(W_z); free(W_r); free(W_h);
    free(dW_z); free(dW_r); free(dW_h);
    free(db_z); free(db_r); free(db_h);
    free(grad_x); free(grad_h_prev);
    
    gru_free_workspace(&ws);
    
    printf("============================================================\n");
    printf(ok ? "[OK] Teste passou\n" : "[ER] Teste falhou\n");
    
    return ok ? 0 : 1;
}
#endif
