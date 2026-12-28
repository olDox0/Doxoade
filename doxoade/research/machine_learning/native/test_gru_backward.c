// doxoade/research/machine_learning/native/test_gru_backward.c
/**
 * Testes nativos do GRU Backward em C (usando greatest framework)
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <time.h>
#include "greatest.h"

/* Incluir APENAS a implementação pura (sem main, sem greatest) */
#include "gru_backward_impl.c"

/* ============================================================================
 * UTILITÁRIOS DE TESTE
 * ============================================================================ */

#define TOLERANCE 1e-4f

static int float_eq(float a, float b, float tol) {
    return fabsf(a - b) < tol;
}

static int array_finite(const float* arr, int size) {
    for (int i = 0; i < size; i++) {
        if (!isfinite(arr[i])) {
            printf("  Non-finite value at index %d: %.6f\n", i, arr[i]);
            return 0;
        }
    }
    return 1;
}

/* ============================================================================
 * TESTES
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

TEST test_backward_shapes_and_finiteness(void) {
    GRUDims dims = {4, 3, 5};
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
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
    
    gru_cell_backward_c(
        grad_h, x, h_prev, z, r, h_tilde,
        W_z, W_r, W_h,
        dW_z, dW_r, dW_h,
        db_z, db_r, db_h,
        grad_x, grad_h_prev,
        dims
    );
    
    ASSERT(array_finite(dW_z, concat_dim * H));
    ASSERT(array_finite(dW_r, concat_dim * H));
    ASSERT(array_finite(dW_h, concat_dim * H));
    ASSERT(array_finite(db_z, H));
    ASSERT(array_finite(db_r, H));
    ASSERT(array_finite(db_h, H));
    ASSERT(array_finite(grad_x, B * I));
    ASSERT(array_finite(grad_h_prev, B * H));
    
    free(grad_h); free(x); free(h_prev); free(z); free(r); free(h_tilde);
    free(W_z); free(W_r); free(W_h);
    free(dW_z); free(dW_r); free(dW_h);
    free(db_z); free(db_r); free(db_h);
    free(grad_x); free(grad_h_prev);
    
    PASS();
}

TEST test_performance(void) {
    GRUDims dims = {8, 32, 64};
    int B = dims.batch_size;
    int I = dims.input_size;
    int H = dims.hidden_size;
    int concat_dim = I + H;
    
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
    
    ASSERT(elapsed_ms < 1000.0);
    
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
    RUN_TEST(test_backward_shapes_and_finiteness);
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
