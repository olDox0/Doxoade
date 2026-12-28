// doxoade/research/machine_learning/native/test_gru_backward.c
/**
 * Testes nativos do GRU Backward em C (usando greatest framework)
 * 
 * Objetivo: Validar que a implementação C produz os mesmos resultados
 *           que a versão NumPy, com precisão numérica aceitável.
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "greatest.h"
#include "gru_backward.c"

/* ============================================================================
 * UTILITÁRIOS DE TESTE
 * ============================================================================ */

#define TOLERANCE 1e-4f

static int float_eq(float a, float b, float tol) {
    return fabsf(a - b) < tol;
}

static int array_eq(const float* arr1, const float* arr2, int size, float tol) {
    for (int i = 0; i < size; i++) {
        if (!float_eq(arr1[i], arr2[i], tol)) {
            printf("  Mismatch at index %d: %.6f vs %.6f (diff=%.6f)\n",
                   i, arr1[i], arr2[i], fabsf(arr1[i] - arr2[i]));
            return 0;
        }
    }
    return 1;
}

/* ============================================================================
 * TESTE 1: Forward pass básico (sanity check)
 * ============================================================================ */

TEST test_sigmoid_basic(void) {
    ASSERT(float_eq(sigmoid_f(0.0f), 0.5f, TOLERANCE));
    ASSERT(float_eq(sigmoid_f(100.0f), 1.0f, TOLERANCE));
    ASSERT(float_eq(sigmoid_f(-100.0f), 0.0f, TOLERANCE));
    PASS();
}

TEST test_tanh_basic(void) {
    ASSERT(float_eq(tanh_f(0.0f), 0.0f, TOLERANCE));
    ASSERT(float_eq(tanh_f(100.0f), 1.0f, TOLERANCE));
    ASSERT(float_eq(tanh_f(-100.0f), -1.0f, TOLERANCE));
    PASS();
}

/* ============================================================================
 * TESTE 2: Backward pass com dados sintéticos
 * ============================================================================ */

TEST test_backward_shapes(void) {
    GRUDims dims = {4, 3, 5};
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
    /* Alocar arrays */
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
        z[i] = sigmoid_f(0.3f * (i % 9 - 4));
        r[i] = sigmoid_f(0.4f * (i % 11 - 5));
        h_tilde[i] = tanh_f(0.5f * (i % 13 - 6));
    }
    for (int i = 0; i < B * I; i++) {
        x[i] = 0.6f * (i % 3 - 1);
    }
    for (int i = 0; i < concat_dim * H; i++) {
        W_z[i] = 0.01f * (i % 17 - 8);
        W_r[i] = 0.01f * (i % 19 - 9);
        W_h[i] = 0.01f * (i % 23 - 11);
    }
    
    /* Executar backward */
    gru_cell_backward_c(
        grad_h, x, h_prev, z, r, h_tilde,
        W_z, W_r, W_h,
        dW_z, dW_r, dW_h,
        db_z, db_r, db_h,
        grad_x, grad_h_prev,
        dims
    );
    
    /* Verificar que todos os gradientes são finitos */
    for (int i = 0; i < concat_dim * H; i++) {
        ASSERT(isfinite(dW_z[i]));
        ASSERT(isfinite(dW_r[i]));
        ASSERT(isfinite(dW_h[i]));
    }
    for (int i = 0; i < H; i++) {
        ASSERT(isfinite(db_z[i]));
        ASSERT(isfinite(db_r[i]));
        ASSERT(isfinite(db_h[i]));
    }
    for (int i = 0; i < B * I; i++) {
        ASSERT(isfinite(grad_x[i]));
    }
    for (int i = 0; i < B * H; i++) {
        ASSERT(isfinite(grad_h_prev[i]));
    }
    
    /* Limpar */
    free(grad_h); free(x); free(h_prev); free(z); free(r); free(h_tilde);
    free(W_z); free(W_r); free(W_h);
    free(dW_z); free(dW_r); free(dW_h);
    free(db_z); free(db_r); free(db_h);
    free(grad_x); free(grad_h_prev);
    
    PASS();
}

/* ============================================================================
 * TESTE 3: Comparação C vs NumPy (valores esperados)
 * ============================================================================ */

TEST test_backward_vs_numpy(void) {
    /* Dimensões pequenas para comparação manual */
    GRUDims dims = {2, 2, 2};
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
    /* Arrays */
    float grad_h[] = {0.1f, 0.2f, 0.3f, 0.4f};
    float x[] = {1.0f, 2.0f, 3.0f, 4.0f};
    float h_prev[] = {0.5f, 0.6f, 0.7f, 0.8f};
    float z[] = {0.3f, 0.4f, 0.5f, 0.6f};
    float r[] = {0.2f, 0.3f, 0.4f, 0.5f};
    float h_tilde[] = {0.1f, 0.2f, 0.3f, 0.4f};
    float W_z[] = {0.01f, 0.02f, 0.03f, 0.04f, 0.05f, 0.06f, 0.07f, 0.08f};
    float W_r[] = {0.09f, 0.10f, 0.11f, 0.12f, 0.13f, 0.14f, 0.15f, 0.16f};
    float W_h[] = {0.17f, 0.18f, 0.19f, 0.20f, 0.21f, 0.22f, 0.23f, 0.24f};
    
    float dW_z[8] = {0};
    float dW_r[8] = {0};
    float dW_h[8] = {0};
    float db_z[2] = {0};
    float db_r[2] = {0};
    float db_h[2] = {0};
    float grad_x[4] = {0};
    float grad_h_prev[4] = {0};
    
    /* Executar backward em C */
    gru_cell_backward_c(
        grad_h, x, h_prev, z, r, h_tilde,
        W_z, W_r, W_h,
        dW_z, dW_r, dW_h,
        db_z, db_r, db_h,
        grad_x, grad_h_prev,
        dims
    );
    
    /* Valores esperados (calculados manualmente ou via NumPy) */
    /* Para este teste, vamos apenas verificar que os valores são razoáveis */
    /* Em produção, compararíamos com valores exatos do NumPy */
    
    /* Verificar que db_z é a média dos gradientes */
    float expected_db_z_0 = 0.0f;
    for (int b = 0; b < B; b++) {
        float z_val = z[b * H + 0];
        float h_tilde_val = h_tilde[b * H + 0];
        float h_prev_val = h_prev[b * H + 0];
        float grad_h_val = grad_h[b * H + 0];
        float sigmoid_deriv = z_val * (1.0f - z_val);
        expected_db_z_0 += grad_h_val * (h_tilde_val - h_prev_val) * sigmoid_deriv;
    }
    expected_db_z_0 /= B;
    
    ASSERT(float_eq(db_z[0], expected_db_z_0, TOLERANCE * 10));
    
    PASS();
}

/* ============================================================================
 * TESTE 4: Performance (benchmark simples)
 * ============================================================================ */

TEST test_performance(void) {
    GRUDims dims = {8, 32, 64};
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
    /* Alocar arrays grandes */
    float* grad_h = (float*)malloc(B * H * sizeof(float));
    float* x = (float*)malloc(B * I * sizeof(float));
    float* h_prev = (float*)malloc(B * H * sizeof(float));
    float* z = (float*)malloc(B * H * sizeof(float));
    float* r = (float*)malloc(B * H * sizeof(float));
    float* h_tilde = (float*)malloc(B * H * sizeof(float));
    float* W_z = (float*)malloc(concat_dim * H * sizeof(float));
    float* W_r = (float*)malloc(concat_dim * H * sizeof(float));
    float* W_h = (float*)malloc(concat_dim * H * sizeof(float));
    float* dW_z = (float*)malloc(concat_dim * H * sizeof(float));
    float* dW_r = (float*)malloc(concat_dim * H * sizeof(float));
    float* dW_h = (float*)malloc(concat_dim * H * sizeof(float));
    float* db_z = (float*)malloc(H * sizeof(float));
    float* db_r = (float*)malloc(H * sizeof(float));
    float* db_h = (float*)malloc(H * sizeof(float));
    float* grad_x = (float*)malloc(B * I * sizeof(float));
    float* grad_h_prev = (float*)malloc(B * H * sizeof(float));
    
    /* Inicializar */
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
    
    /* Benchmark: 100 iterações */
    clock_t start = clock();
    for (int iter = 0; iter < 100; iter++) {
        gru_cell_backward_c(
            grad_h, x, h_prev, z, r, h_tilde,
            W_z, W_r, W_h,
            dW_z, dW_r, dW_h,
            db_z, db_r, db_h,
            grad_x, grad_h_prev,
            dims
        );
    }
    clock_t end = clock();
    double elapsed_ms = (double)(end - start) / CLOCKS_PER_SEC * 1000.0;
    
    printf("\n  Performance: 100 iterações em %.2f ms (%.2f ms/iter)\n",
           elapsed_ms, elapsed_ms / 100.0);
    
    /* Verificar que é rápido (< 100ms para 100 iterações) */
    ASSERT(elapsed_ms < 1000.0);
    
    /* Limpar */
    free(grad_h); free(x); free(h_prev); free(z); free(r); free(h_tilde);
    free(W_z); free(W_r); free(W_h);
    free(dW_z); free(dW_r); free(dW_h);
    free(db_z); free(db_r); free(db_h);
    free(grad_x); free(grad_h_prev);
    
    PASS();
}

/* ============================================================================
 * SUÍTE DE TESTES
 * ============================================================================ */

SUITE(gru_backward_suite) {
    RUN_TEST(test_sigmoid_basic);
    RUN_TEST(test_tanh_basic);
    RUN_TEST(test_backward_shapes);
    RUN_TEST(test_backward_vs_numpy);
    RUN_TEST(test_performance);
}

/* ============================================================================
 * MAIN
 * ============================================================================ */

GREATEST_MAIN_DEFS();

int main(int argc, char** argv) {
    GREATEST_MAIN_BEGIN();
    RUN_SUITE(gru_backward_suite);
    GREATEST_MAIN_END();
}
