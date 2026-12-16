# Vitality — Protocolo de verificação de recuperação

**Branch:** `test/vitality-recovery-verification`  
**Base:** `feature/vitality-sys`  
**Escopo:** diagnóstico de entrada, normalização, checksum, derivação, restauração DPAPI e verificação pós-restauração.

Este pacote é uma etapa de verificação isolada. Não altera o backend de produção,
não importa dados pessoais e não deve receber uma chave de recuperação real em
logs, chat, issue, screenshot ou arquivo de diagnóstico.

## 1. Evidências já observadas

Os ensaios enviados até 07/12/2026 demonstram:

- ML-KEM-768 interoperável entre liboqs-python e cryptography nos dois sentidos.
- HKDF-SHA256 e AES-256-GCM passaram os vetores e testes sintéticos apresentados.
- DPAPI CurrentUser protegeu/restaurou o segredo em processo separado.
- O pacote de recuperação passou testes sintéticos de formato, integridade,
  portabilidade e recuperação em outro processo.
- O fluxo integrado `probe9` ainda **não está aprovado**: houve falhas de
  normalização, entrada parcial, BOM/bytes não ASCII e, por fim,
  `Recovery-key checksum mismatch`.

Não se deve classificar o checksum como defeito do algoritmo até provar que os
mesmos bytes gerados são os bytes recebidos pelo verificador.

## 2. Hipóteses que precisam ser separadas

| Camada | Possível falha | Evidência necessária |
|---|---|---|
| Geração | alfabeto, agrupamento ou comprimento divergente | código sintético conhecido + comprimento/alfabeto |
| Exibição/cópia | caractere omitido, substituído ou espaço invisível | comparação local sem imprimir o segredo |
| Captura | PowerShell/console recebe entrada parcial | teste SecureString com fixture sintética |
| Transporte | BOM UTF-8, UTF-16, NUL ou newline | bytes brutos no processo Python |
| Normalização | remove hífen/espaço indevido ou preserva prefixo incorretamente | testes unitários puros |
| Decodificação | Base32/padding/ordem de bits | vetor fixo com bytes esperados |
| Checksum | domínio, truncamento, ordem ou versão incompatível | vetor conhecido independente |
| Derivação/AEAD | KDF, salt, AAD, nonce ou versão divergente | comparação de parâmetros e vetor de ponta a ponta |
| Saída | DPAPI blob gravado parcialmente ou no caminho errado | hash/tamanho e restauração em novo processo |

## 3. Regras de segurança do procedimento

1. Usar exclusivamente bundles e códigos sintéticos descartáveis.
2. Nunca enviar a chave real para ChatGPT, Git, logs ou terminal gravado.
3. Não imprimir o valor, nem prefixo/sufixo, nem bytes da chave. Exibir apenas
   comprimento, contagens e resultados booleanos.
4. Não tentar restaurar após falha de transporte, normalização ou checksum.
5. Não sobrescrever o bundle original. Cada execução usa um diretório novo.
6. Limitar tentativas e não bloquear indefinidamente.
7. A falha deve ser fechada: sem DPAPI output e sem alteração do bundle.
8. Não adicionar dependência GUI. O procedimento é CLI/PowerShell; Benzaiten
   poderá futuramente oferecer interface, sem receber o segredo em IPC/logs.

## 4. Ordem obrigatória do RIT

### Etapa A — Fixar os artefatos

Criar bundle sintético novo com o gerador atual. Registrar somente:
- SHA-256 do bundle;
- tamanho em bytes;
- versão do formato;
- fingerprint pública não secreta;
- versão do script e commit.

Não reutilizar `recovery_bundle_v4.json` como artefato de teste principal,
pois a origem e o estado das tentativas anteriores já estão misturados.

### Etapa B — Testar captura e transporte sem criptografia

Executar o verificador de transporte com 58 caracteres A (fixture pública,
não é chave). O esperado é exatamente 58 bytes ASCII, sem BOM, NUL, CR ou LF.

PowerShell:
```powershell
$POC = Join-Path $env:TEMP 'vitality-mlkem-poc'
$PY = Join-Path $POC 'Scripts\python.exe'
$CHECK = Join-Path (Get-Location) 'doxoade\commands\vitality_sys\tests\probe_recovery_transport.py'
$fixture = 'A' * 58
$bytes = [Text.Encoding]::ASCII.GetBytes($fixture)
$psi = New-Object Diagnostics.ProcessStartInfo
$psi.FileName = $PY
$psi.Arguments = '"' + $CHECK + '"'
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$p = New-Object Diagnostics.Process
$p.StartInfo = $psi
[void]$p.Start()
$p.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
$p.StandardInput.Close()
$out = $p.StandardOutput.ReadToEnd()
$err = $p.StandardError.ReadToEnd()
$p.WaitForExit()
$out
if ($err) { $err }
if ($p.ExitCode -ne 0) { throw "TRANSPORT_TEST_FAILED: $($p.ExitCode)" }
```

Resultado obrigatório:
```text
BYTE_COUNT_58=OK
ASCII_ONLY=OK
NO_UTF8_BOM=OK
NO_NUL=OK
NO_CR_LF=OK
EXACT_SYNTHETIC_FIXTURE=OK
RAW_BYTE_COUNT=58
NON_ASCII_BYTE_COUNT=0
UTF8_BOM_PRESENT=NO
LINE_TERMINATOR_PRESENT=NO
```

Se falhar, interromper. Corrigir primeiro o transporte. Não executar `restore`.

### Etapa C — Validar normalização isoladamente

A normalização deverá ser função pura, sem console, DPAPI ou criptografia:
- aceitar somente o alfabeto e a versão documentados;
- aceitar os separadores permitidos (hífen e, se explicitamente definido,
  espaços ASCII);
- rejeitar caracteres Unicode visualmente semelhantes;
- rejeitar BOM, NUL, tab, CR/LF e caracteres fora do alfabeto;
- validar comprimento exato após normalização;
- não descartar prefixo/versão;
- não alterar a sequência Base32;
- não revelar a entrada em exceções/logs.

Criar testes de mesa para: entrada canônica, separadores, minúsculas
(se forem suportadas), comprimento -1/+1, caractere inválido, Unicode
confusável, BOM, whitespace final e prefixo incorreto.

### Etapa D — Validar checksum com vetores fixos

O formato do checksum deve ser especificado antes de alterar código:
- versão e prefixo;
- alfabeto;
- bytes resultantes da decodificação;
- domínio/contexto do checksum;
- algoritmo;
- número de bits;
- ordem/truncamento;
- representação e agrupamento.

Criar pelo menos três vetores: válido, checksum alterado e versão alterada.
O teste deve comparar bytes/checksum esperados, não apenas executar a mesma
função de geração e verificação (isso poderia reproduzir o mesmo bug nos dois
lados). Não registrar o código ou o segredo.

### Etapa E — Restauração integrada

Somente após A–D:
1. executar restore com o bundle sintético;
2. confirmar que o DPAPI blob foi criado;
3. executar verify em processo separado;
4. confirmar fingerprint pública;
5. testar senha/código incorreto, bundle adulterado e caminho de saída existente;
6. confirmar que nenhuma falha modifica o bundle;
7. repetir em uma nova sessão do Windows sob o mesmo usuário;
8. testar outro usuário Windows: DPAPI CurrentUser deve falhar, conforme esperado.

### Etapa F — Relatório e aprovação

O relatório deverá registrar commit, versões, comandos, exit codes, resultados
e hashes de artefatos sintéticos. Não incluir segredos, bytes de chave ou
conteúdo descriptografado.

Critérios para fechar:
- todas as etapas A–E aprovadas;
- vetores de checksum independentes aprovados;
- falhas negativas não criam saída nem alteram bundle;
- restauração em processo separado aprovada;
- documentação e testes reproduzíveis;
- revisão do ProDeNov concluída.

## 5. Próximo passo técnico

Antes de modificar `probe9_migration_ps_v3.py`, obter o código completo atual
do gerador, normalizador, checksum, decodificador e restore. O histórico indica
que a camada de transporte foi corrigida parcialmente (BOM removido e ASCII
recebido), mas o checksum ainda falha. Sem o código e um vetor fixo não é
possível distinguir erro de checksum de código digitado/copiado incorretamente.

**Status:** investigação aberta; recuperação integrada bloqueada; nenhum
backend de persistência real aprovado.
