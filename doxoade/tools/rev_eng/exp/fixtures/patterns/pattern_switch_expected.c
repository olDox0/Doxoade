// Gabarito para pattern_switch_O0.exe
// NOTA: em -O0, o GCC emite cadeia de cmp/je, NÃO jump table
// Função alvo: switch_dense

int32_t switch_dense(void)
{
  block_0:
    // prólogo
    // cmp code, 0
    // je block_case0
    if (dword ptr [arg_0] == 0) goto block_case0; else goto block_check1;
  block_check1:
    // cmp code, 1
    // je block_case1
    if (dword ptr [arg_0] == 1) goto block_case1; else goto block_check2;
  block_check2:
    // cmp code, 2
    // je block_case2
    if (dword ptr [arg_0] == 2) goto block_case2; else goto block_check3;
  block_check3:
    // cmp code, 3
    // je block_case3
    if (dword ptr [arg_0] == 3) goto block_case3; else goto block_check4;
  block_check4:
    // cmp code, 4
    // je block_case4
    if (dword ptr [arg_0] == 4) goto block_case4; else goto block_default;
  block_case0:
    // multiplier = 10
    goto block_end;
  block_case1:
    // multiplier = 20
    goto block_end;
  block_case2:
    // multiplier = 30
    goto block_end;
  block_case3:
    // multiplier = 40
    goto block_end;
  block_case4:
    // multiplier = 50
    goto block_end;
  block_default:
    // multiplier = -1
  block_end:
    // return multiplier
    return 0;
}

// Função alvo: switch_sparse
// Estrutura: switch com casos esparsos (ainda cadeia de cmp em -O0)

int32_t switch_sparse(void)
{
  block_0:
    // cmp code, 10
    // je block_case10
    if (dword ptr [arg_0] == 10) goto block_case10; else goto block_check100;
  block_check100:
    // cmp code, 100
    // je block_case100
    if (dword ptr [arg_0] == 100) goto block_case100; else goto block_check1000;
  block_check1000:
    // cmp code, 1000
    // je block_case1000
    if (dword ptr [arg_0] == 1000) goto block_case1000; else goto block_default;
  block_case10:
    // result = 100
    goto block_end;
  block_case100:
    // result = 200
    goto block_end;
  block_case1000:
    // result = 300
    goto block_end;
  block_default:
    // result = 0
  block_end:
    return 0;
}

// Função alvo: switch_fallthrough
// Estrutura: switch com fallthrough (sem break entre cases)

int32_t switch_fallthrough(void)
{
  block_0:
    // prólogo, acc = 0
    // cmp code, 1
    // je block_case1
    if (dword ptr [arg_0] == 1) goto block_case1; else goto block_check2;
  block_check2:
    // cmp code, 2
    // je block_case2
    if (dword ptr [arg_0] == 2) goto block_case2; else goto block_check3;
  block_check3:
    // cmp code, 3
    // je block_case3
    if (dword ptr [arg_0] == 3) goto block_case3; else goto block_default;
  block_case1:
    // acc += 10
    // fallthrough para case2
  block_case2:
    // acc += 20
    // fallthrough para case3
  block_case3:
    // acc += 30
    goto block_end;
  block_default:
    // acc = -1
  block_end:
    return 0;
}
