// doxoade/research/machine_learning/native/gru_backward_impl.c
/**
 * GRU Backward Pass em C puro - Implementação pura (sem main, sem testes)
 * 
 * Este arquivo contém apenas a implementação das funções do backward pass.
 * Pode ser incluído por outros arquivos de teste ou compilado como biblioteca.
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

/* ============================================================================
 * ATIVAÇÕES (estabilidade numérica)
 * ============================================================================ */

static inline float sigmoid_f(float x) {
    if (x >= 0.0f) {
        return 1.0f / (1.0f + expf(-x));
    } else {
        float ex = expf(x);
        return ex / (1.0f + ex);
    }
}

static inline float tanh_f(float x) {
    return tanhf(x);
}

/* ============================================================================
 * ESTRUTURAS DE DADOS
 * ============================================================================ */

typedef struct {
    int batch_size;
    int input_size;
    int hidden_size;
} GRUDims;

/* ============================================================================
 * BACKWARD DO GRUCell (núcleo da otimização)
 * ============================================================================ */

void gru_cell_backward_c(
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
    GRUDims dims
) {
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
    float inv_batch = 1.0f / (float)B;
    
    /* Alocar buffers temporários */
    float* grad_z = (float*)calloc(B * H, sizeof(float));
    float* grad_h_tilde = (float*)calloc(B * H, sizeof(float));
    float* grad_r = (float*)calloc(B * H, sizeof(float));
    float* grad_concat = (float*)calloc(B * concat_dim, sizeof(float));
    float* grad_concat_h = (float*)calloc(B * concat_dim, sizeof(float));
    
    if (!grad_z || !grad_h_tilde || !grad_r || !grad_concat || !grad_concat_h) {
        fprintf(stderr, "[ER] gru_backward_c: alocação de memória falhou\n");
        goto cleanup;
    }
    
    /* PASSO 1: Gradiente através de h_next = (1-z)*h_prev + z*h_tilde */
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float z_val = z[idx];
            float h_prev_val = h_prev[idx];
            float h_tilde_val = h_tilde[idx];
            float grad_h_val = grad_h[idx];
            
            float sigmoid_deriv = z_val * (1.0f - z_val);
            grad_z[idx] = grad_h_val * (h_tilde_val - h_prev_val) * sigmoid_deriv;
            
            float tanh_deriv = 1.0f - h_tilde_val * h_tilde_val;
            grad_h_tilde[idx] = grad_h_val * z_val * tanh_deriv;
            
            grad_h_prev[idx] = grad_h_val * (1.0f - z_val);
        }
    }
    
    /* PASSO 2: Gradiente através de h_tilde = tanh(concat_h @ W_h + b_h) */
    for (int b = 0; b < B; b++) {
        for (int k = 0; k < concat_dim; k++) {
            float sum = 0.0f;
            for (int h = 0; h < H; h++) {
                sum += grad_h_tilde[b * H + h] * W_h[k * H + h];
            }
            grad_concat_h[b * concat_dim + k] += sum;
            
        }
    }
    
    float* concat_h = (float*)calloc(B * concat_dim, sizeof(float));
    if (!concat_h) goto cleanup;
    
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            concat_h[b * concat_dim + h] = r[b * H + h] * h_prev[b * H + h];
        }
        for (int i = 0; i < I; i++) {
            concat_h[b * concat_dim + H + i] = x[b * I + i];
        }
    }
    
    memset(dW_h, 0, concat_dim * H * sizeof(float));
    for (int k = 0; k < concat_dim; k++) {
        for (int h = 0; h < H; h++) {
            float sum = 0.0f;
            for (int b = 0; b < B; b++) {
                sum += concat_h[b * concat_dim + k] * grad_h_tilde[b * H + h];
            }
            dW_h[k * H + h] = sum * inv_batch;
        }
    }
    
    memset(db_h, 0, H * sizeof(float));
    for (int h = 0; h < H; h++) {
        float sum = 0.0f;
        for (int b = 0; b < B; b++) {
            sum += grad_h_tilde[b * H + h];
        }
        db_h[h] = sum * inv_batch;
    }
    
    /* PASSO 3: Gradiente através de concat_h = [r*h_prev, x] */
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            int idx = b * H + h;
            float sigmoid_deriv = r[idx] * (1.0f - r[idx]);
            grad_r[idx] = grad_concat_h[b * concat_dim + h] * h_prev[idx] * sigmoid_deriv;
            grad_h_prev[idx] += grad_concat_h[b * concat_dim + h] * r[idx];
        }
        for (int i = 0; i < I; i++) {
            grad_x[b * I + i] = grad_concat_h[b * concat_dim + H + i];
        }
    }
    
    /* PASSO 4: Gradiente através de r = sigmoid(concat @ W_r + b_r) */
    for (int b = 0; b < B; b++) {
        for (int k = 0; k < concat_dim; k++) {
            float sum = 0.0f;
            for (int h = 0; h < H; h++) {
                sum += grad_r[b * H + h] * W_r[k * H + h];
            }
            grad_concat[b * concat_dim + k] += sum;
        }
    }
    
    float* concat = (float*)calloc(B * concat_dim, sizeof(float));
    if (!concat) goto cleanup;
    
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            concat[b * concat_dim + h] = h_prev[b * H + h];
        }
        for (int i = 0; i < I; i++) {
            concat[b * concat_dim + H + i] = x[b * I + i];
        }
    }
    
    memset(dW_r, 0, concat_dim * H * sizeof(float));
    for (int k = 0; k < concat_dim; k++) {
        for (int h = 0; h < H; h++) {
            float sum = 0.0f;
            for (int b = 0; b < B; b++) {
                sum += concat[b * concat_dim + k] * grad_r[b * H + h];
            }
            dW_r[k * H + h] = sum * inv_batch;
        }
    }
    
    memset(db_r, 0, H * sizeof(float));
    for (int h = 0; h < H; h++) {
        float sum = 0.0f;
        for (int b = 0; b < B; b++) {
            sum += grad_r[b * H + h];
        }
        db_r[h] = sum * inv_batch;
    }
    
    /* PASSO 5: Gradiente através de z = sigmoid(concat @ W_z + b_z) */
    for (int b = 0; b < B; b++) {
        for (int k = 0; k < concat_dim; k++) {
            float sum = 0.0f;
            for (int h = 0; h < H; h++) {
                sum += grad_z[b * H + h] * W_z[k * H + h];
            }
            grad_concat[b * concat_dim + k] += sum;
        }
    }
    
    memset(dW_z, 0, concat_dim * H * sizeof(float));
    for (int k = 0; k < concat_dim; k++) {
        for (int h = 0; h < H; h++) {
            float sum = 0.0f;
            for (int b = 0; b < B; b++) {
                sum += concat[b * concat_dim + k] * grad_z[b * H + h];
            }
            dW_z[k * H + h] = sum * inv_batch;
        }
    }
    
    memset(db_z, 0, H * sizeof(float));
    for (int h = 0; h < H; h++) {
        float sum = 0.0f;
        for (int b = 0; b < B; b++) {
            sum += grad_z[b * H + h];
        }
        db_z[h] = sum * inv_batch;
    }
    
    // PASSO 6 deve somar contribuições de r E z
    for (int b = 0; b < B; b++) {
        for (int h = 0; h < H; h++) {
            grad_h_prev[b * H + h] += grad_concat[b * concat_dim + h];
        }
        for (int i = 0; i < I; i++) {
            grad_x[b * I + i] += grad_concat[b * concat_dim + H + i];
        }
    }
    
cleanup:
    free(grad_z);
    free(grad_h_tilde);
    free(grad_r);
    free(grad_concat);
    free(grad_concat_h);
    free(concat_h);
    free(concat);
}
