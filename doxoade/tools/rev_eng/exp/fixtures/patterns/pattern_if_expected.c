// Gabarito para pattern_if_O0.exe
// Função alvo: classify
// Estrutura esperada: if/else simples

int32_t classify(void)
{
  block_0:
    // prólogo: push rbp; mov rbp, rsp; sub rsp, ...
    // cmp dword ptr [arg_0], 0
    // jle block_2
    if (dword ptr [arg_0] <= 0) goto block_2; else goto block_1;
  block_1:
    // mov eax, 1 (result = 1)
    goto block_3;
  block_2:
    // mov eax, 0 (result = 0)
  block_3:
    // epílogo: leave; ret
    return 0;
}

// Função alvo: classify_verbose
// Estrutura esperada: if/else if/else

int32_t classify_verbose(void)
{
  block_0:
    // cmp dword ptr [arg_0], 0
    // jle block_2
    if (dword ptr [arg_0] <= 0) goto block_2; else goto block_1;
  block_1:
    // result = x * 2 + 1
    goto block_5;
  block_2:
    // cmp dword ptr [arg_0], 0
    // jge block_4
    if (dword ptr [arg_0] >= 0) goto block_4; else goto block_3;
  block_3:
    // result = x * -2 - 1
    goto block_5;
  block_4:
    // result = 0
  block_5:
    return 0;
}
