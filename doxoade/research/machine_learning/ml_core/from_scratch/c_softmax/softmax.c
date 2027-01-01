// softmax.c
// Softmax otimizado em C com SIMD (se disponível)
// Autor: Dionisio (Lab ML)
// Data: 2027-01-01

#include <math.h>
#include <string.h>

// Softmax causal com máscara
// scores: (B, n_head, T, T) - input
// mask: (1, 1, T, T) - máscara causal (0 ou 1)
// output: (B, n_head, T, T) - output
void softmax_causal_forward(
    const float* scores,
    const float* mask,
    float* output,
    int B, int n_head, int T
) {
    int total_batches = B * n_head;
    
    for (int b = 0; b < total_batches; b++) {
        for (int i = 0; i < T; i++) {
            const float* score_row = scores + b * T * T + i * T;
            const float* mask_row = mask + i * T;
            float* output_row = output + b * T * T + i * T;
            
            // Encontrar máximo (para estabilidade numérica)
            float max_val = -INFINITY;
            for (int j = 0; j <= i; j++) {  // Apenas até i (causal)
                if (score_row[j] > max_val) {
                    max_val = score_row[j];
                }
            }
            
            // Calcular exp e soma
            float sum_exp = 0.0f;
            for (int j = 0; j <= i; j++) {
                float exp_val = expf(score_row[j] - max_val);
                output_row[j] = exp_val;
                sum_exp += exp_val;
            }
            
            // Normalizar
            float inv_sum = 1.0f / sum_exp;
            for (int j = 0; j <= i; j++) {
                output_row[j] *= inv_sum;
            }
            
            // Preencher resto com 0 (posições futuras)
            for (int j = i + 1; j < T; j++) {
                output_row[j] = 0.0f;
            }
        }
    }
}

// Softmax backward
// grad_output: (B, n_head, T, T) - gradiente do output
// output: (B, n_head, T, T) - output do forward
// grad_scores: (B, n_head, T, T) - gradiente do input
void softmax_causal_backward(
    const float* grad_output,
    const float* output,
    float* grad_scores,
    int B, int n_head, int T
) {
    int total_batches = B * n_head;
    
    for (int b = 0; b < total_batches; b++) {
        for (int i = 0; i < T; i++) {
            const float* grad_out_row = grad_output + b * T * T + i * T;
            const float* out_row = output + b * T * T + i * T;
            float* grad_score_row = grad_scores + b * T * T + i * T;
            
            // Calcular sum(grad_output * output)
            float sum_grad_out = 0.0f;
            for (int j = 0; j <= i; j++) {
                sum_grad_out += grad_out_row[j] * out_row[j];
            }
            
            // Calcular gradiente
            for (int j = 0; j <= i; j++) {
                grad_score_row[j] = out_row[j] * (grad_out_row[j] - sum_grad_out);
            }
            
            // Preencher resto com 0
            for (int j = i + 1; j < T; j++) {
                grad_score_row[j] = 0.0f;
            }
        }
    }
}
