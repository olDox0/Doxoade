
$POC = Join-Path $env:TEMP 'vitality-mlkem-poc'
$PY = Join-Path $POC 'Scripts\python.exe'
$CHECK = Join-Path (Get-Location) 'doxoade\commands\vitality_sys\tests\probe_recovery_transport.py'
$fixtureFile = Join-Path $POC 'transport_fixture.bin'

if (-not (Test-Path -LiteralPath $CHECK)) {
    throw "Helper não encontrado: $CHECK"
}

# Fixture binária sintética.
[IO.File]::WriteAllBytes(
    $fixtureFile,
    [Text.Encoding]::ASCII.GetBytes('A' * 58)
)

# Executar o helper com redirecionamento nativo.
$cmdLine = '"' + $PY + '" "' + $CHECK + '" < "' + $fixtureFile + '"'

$psi = New-Object Diagnostics.ProcessStartInfo
$psi.FileName = $env:ComSpec
$psi.Arguments = '/d /c "' + $cmdLine + '"'
$psi.UseShellExecute = $false
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true

$p = New-Object Diagnostics.Process
$p.StartInfo = $psi
[void]$p.Start()

$out = $p.StandardOutput.ReadToEnd()
$err = $p.StandardError.ReadToEnd()
$p.WaitForExit()

$out
if ($err) { $err }

Write-Host "EXIT_CODE=$($p.ExitCode)"
