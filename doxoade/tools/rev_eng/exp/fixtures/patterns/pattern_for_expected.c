// Gabarito para pattern_for_O0.exe
// Função alvo: for_canonical
// Estrutura esperada: for (init; cond; step) { body }

int32_t for_canonical(void)
{
  block_0:
    // prólogo, total = 0, i = 0
    goto block_1;
  block_1:
    // cmp i, count
    // jge block_3
    if (dword ptr [local_i] >= dword ptr [arg_0]) goto block_3; else goto block_2;
  block_2:
    // total += (i * 3); i++
    goto block_1;
  block_3:
    // return total
    return 0;
}

// Função alvo: for_step
// Estrutura esperada: for com step variável

int32_t for_step(void)
{
  block_0:
    // prólogo, acc = 0
    // if (step <= 0) step = 1
    if (dword ptr [arg_2] <= 0) goto block_1; else goto block_2;
  block_1:
    // step = 1
  block_2:
    // i = start
    goto block_3;
  block_3:
    // cmp i, end
    // jge block_5
    if (dword ptr [local_i] >= dword ptr [arg_1]) goto block_5; else goto block_4;
  block_4:
    // acc += i; i += step
    goto block_3;
  block_5:
    // return acc
    return 0;
}

// Função alvo: for_nested
// Estrutura esperada: for aninhado

int32_t for_nested(void)
{
  block_0:
    // prólogo, matrix_sum = 0, r = 0
    goto block_1;
  block_1:
    // cmp r, rows
    // jge block_6
    if (dword ptr [local_r] >= dword ptr [arg_0]) goto block_6; else goto block_2;
  block_2:
    // c = 0
    goto block_3;
  block_3:
    // cmp c, cols
    // jge block_5
    if (dword ptr [local_c] >= dword ptr [arg_1]) goto block_5; else goto block_4;
  block_4:
    // matrix_sum += (r + c); c++
    goto block_3;
  block_5:
    // r++
    goto block_1;
  block_6:
    // return matrix_sum
    return 0;
}
