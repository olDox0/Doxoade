/* pattern_while.c :: loop_simple(int n)
 *
 * Alvo do Defaultier após Atividade 2 (estruturação while).
 */
// Gabarito para pattern_while_O0.exe
// Função alvo: loop_simple

int32_t loop_simple(void)
{
  block_0:
    // prólogo, sum = 0
    goto block_1;
  block_1:
    // cmp [arg_0], 0
    if (dword ptr [arg_0] <= 0) goto block_3; else goto block_2;
  block_2:
    // sum += n; n--
    goto block_1;
  block_3:
    // return sum
    return 0;
}

