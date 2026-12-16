# env_check.ps1
# Fase 1 — diagnóstico de ambiente para 32v64research
# Uso: .\env_check.ps1
# Saída: logs/env_<ts>.log, logs/env_state_<ts>.json

param(
    [string]$OutDir = "logs"
)

$ErrorActionPreference = "Continue"   # diagnóstico não deve abortar no primeiro erro
$script:ts = Get-Date -Format "yyyyMMdd_HHmmss"
$script:logPath = Join-Path $OutDir "env_$script:ts.log"
$script:jsonPath = Join-Path $OutDir "env_state_$script:ts.json"
$script:estado = [ordered]@{}
$script:avisos = @()

# --- helpers ---
function Write-Log {
    param([string]$Level, [string]$Msg)
    $linha = "[{0}] [{1}] {2}" -f (Get-Date -Format "yyyy-MM-ddTHH:mm:ss.fff"), $Level, $Msg
    Add-Content -Path $script:logPath -Value $linha
    Write-Host $linha
}

function Add-Aviso {
    param([string]$Tag, [string]$Msg)
    $script:avisos += [ordered]@{ tag = $Tag; msg = $Msg }
    Write-Log "WARN" "$Tag — $Msg"
}

function Invoke-Capture {
    param([string]$Cmd, [string[]]$Args = @())
    try {
        $out = & $Cmd @Args 2>&1 | Out-String
        return @{ ok = $true; out = $out.Trim() }
    } catch {
        return @{ ok = $false; out = $_.Exception.Message }
    }
}

<#
function Get-Sistema {
    Write-Log "INFO" "coletando SO e hardware"
    $cs = Get-CimInstance Win32_ComputerSystem
    $os = Get-CimInstance Win32_OperatingSystem
    $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1

    $script:estado.os = [ordered]@{
        name         = $os.Caption
        version      = $os.Version
        build        = $os.BuildNumber
        architecture = $os.OSArchitecture
        install_date = $os.InstallDate
        last_boot    = $os.LastBootUpTime
        uptime_min   = [math]::Round(((Get-Date) - $os.LastBootUpTime).TotalMinutes, 1)
    }
    $script:estado.cpu = [ordered]@{
        name    = $cpu.Name
        cores   = $cpu.NumberOfCores
        threads = $cpu.NumberOfLogicalProcessors
        max_mhz = $cpu.MaxClockSpeed
    }
    $script:estado.ram = [ordered]@{
        total_kb = $cs.TotalPhysicalMemory / 1KB
        free_kb  = $os.FreePhysicalMemory
    }

    # uptime curto → serviços de boot ainda ativos
    if ($script:estado.os.uptime_min -lt 30) {
        Add-Aviso "uptime_curto" "uptime < 30 min; serviços de boot podem estar ativos"
    }
}

function Get-Python {
    Write-Log "INFO" "coletando Python"
    $py = Invoke-Capture "python" @("-c", "import struct,sys; print(struct.calcsize('P')*8); print(sys.version)")
    if ($py.ok) {
        $linhas = $py.out -split "`n"
        $script:estado.python_atual = [ordered]@{
            bits    = [int]$linhas[0].Trim()
            version = ($linhas[1..($linhas.Count-1)] -join " ").Trim()
            path    = (Get-Command python).Source
        }
    } else {
        $script:estado.python_atual = $null
        Add-Aviso "python_ausente" "python não encontrado no PATH"
    }

    # procurar Python 32 bits em caminhos conhecidos (sem instalar)
    $candidatos32 = @(
        "$env:ProgramFiles(x86)\Python*\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python*-32\python.exe"
    )
    $script:estado.python32 = $null
    foreach ($pat in $candidatos32) {
        $achados = Get-ChildItem -Path $pat -ErrorAction SilentlyContinue
        foreach ($exe in $achados) {
            $r = Invoke-Capture $exe.FullName @("-c", "import struct; print(struct.calcsize('P')*8)")
            if ($r.ok -and $r.out.Trim() -eq "32") {
                $script:estado.python32 = $exe.FullName
                break
            }
        }
        if ($script:estado.python32) { break }
    }
    if (-not $script:estado.python32) {
        Add-Aviso "python32_ausente" "Python 32 bits não encontrado; combinações Python/32 serão puladas"
    }
}

function Test-Compilacao {
    param([string]$Gcc, [string]$Flag)
    # compila E executa hello.c mínimo; compilar sem executar não prova WOW64 funcional
    $tmp = Join-Path $env:TEMP ("hello_" + [guid]::NewGuid().ToString("N") + ".c")
    $exe = [System.IO.Path]::ChangeExtension($tmp, ".exe")
    @'
#include <stdio.h>
int main(void){ printf("ok\n"); return 0; }
'@ | Set-Content -Path $tmp -Encoding ASCII
    try {
        $c = Invoke-Capture $Gcc @($Flag, "-O2", $tmp, "-o", $exe)
        if (-not $c.ok) { return @{ ok = $false; motivo = "compile_fail: " + $c.out } }
        $r = Invoke-Capture $exe @()
        if (-not $r.ok) { return @{ ok = $false; motivo = "run_fail: " + $r.out } }
        if ($r.out.Trim() -ne "ok") { return @{ ok = $false; motivo = "output_inesperado" } }
        return @{ ok = $true; motivo = "" }
    } finally {
        Remove-Item $tmp, $exe -ErrorAction SilentlyContinue
    }
}

function Get-Toolchain {
    Write-Log "INFO" "coletando toolchain C"
    $gcc = Get-Command gcc -ErrorAction SilentlyContinue
    if (-not $gcc) {
        $script:estado.gcc = $null
        Add-Aviso "gcc_ausente" "gcc não encontrado no PATH; Fase 2 precisará instalar toolchain"
        return
    }
    $versao = Invoke-Capture $gcc.Source @("--version")
    $script:estado.gcc = [ordered]@{
        path    = $gcc.Source
        version = ($versao.out -split "`n")[0].Trim()
        m32_ok  = (Test-Compilacao $gcc.Source "-m32").ok
        m64_ok  = (Test-Compilacao $gcc.Source "-m64").ok
    }
    if (-not $script:estado.gcc.m32_ok) {
        Add-Aviso "gcc_m32_falhou" "gcc não compila/executa -m32; Fase 2 precisará de toolchain 32 bits"
    }
    if (-not $script:estado.gcc.m64_ok) {
        Add-Aviso "gcc_m64_falhou" "gcc não compila/executa -m64"
    }
}

function Get-Hypervisor {
    Write-Log "INFO" "coletando estado do hypervisor"
    $bcd = Invoke-Capture "bcdedit" @("/enum", "{current}")
    $launch = $null
    if ($bcd.ok) {
        $m = [regex]::Match($bcd.out, "hypervisorlaunchtype\s+(\w+)")
        if ($m.Success) { $launch = $m.Groups[1].Value }
    }
    $cs = Get-CimInstance Win32_ComputerSystem
    $script:estado.hypervisor = [ordered]@{
        launch_type       = $launch          # Auto | Off | (null se não presente)
        cs_hypervisor     = $cs.HypervisorPresent
        ativo             = ($launch -eq "Auto") -and ($cs.HypervisorPresent -eq $true)
    }
    if ($script:estado.hypervisor.ativo) {
        Add-Aviso "hypervisor_ativo" "Hyper-V ativo; medições podem estar distorcidas (variável não-controlada)"
    }
}

function Get-Energia {
    Write-Log "INFO" "coletando plano de energia"
    $r = Invoke-Capture "powercfg" @("/getactivescheme")
    $script:estado.energia = [ordered]@{
        plano = if ($r.ok) { $r.out } else { $null }
    }
    # não trocar automaticamente; só avisar
    if ($r.ok -and $r.out -notmatch "Alto desempenho|High performance") {
        Add-Aviso "energia_nao_alto_desempenho" "plano de energia não é Alto desempenho; considerar trocar antes da bateria"
    }
}

function Get-Pagefile {
    Write-Log "INFO" "coletando pagefile"
    $pf = Get-CimInstance Win32_PageFileUsage -ErrorAction SilentlyContinue
    if ($pf) {
        $script:estado.pagefile = @(
            $pf | ForEach-Object {
                [ordered]@{
                    name        = $_.Name
                    allocated_mb = $_.AllocatedBaseSize
                    current_mb   = $_.CurrentUsage
                    peak_mb      = $_.PeakUsage
                }
            }
        )
    } else {
        $script:estado.pagefile = $null
    }
}

function Save-Estado {
    $script:estado.avisos = $script:avisos
    $script:estado.timestamp = $script:ts
    $script:estado.script_version = "0.1.0-draft"
    $script:estado | ConvertTo-Json -Depth 10 | Set-Content -Path $script:jsonPath -Encoding UTF8
    Write-Log "INFO" "estado salvo em $script:jsonPath"
}

function Write-Resumo {
    Write-Log "INFO" "=== resumo ==="
    Write-Log "INFO" ("SO: {0} build {1} ({2})" -f $script:estado.os.name, $script:estado.os.build, $script:estado.os.architecture)
    Write-Log "INFO" ("CPU: {0} ({1}C/{2}T @ {3} MHz)" -f $script:estado.cpu.name, $script:estado.cpu.cores, $script:estado.cpu.threads, $script:estado.cpu.max_mhz)
    Write-Log "INFO" ("RAM: {0:N0} KB total, {1:N0} KB livre" -f $script:estado.ram.total_kb, $script:estado.ram.free_kb)
    if ($script:estado.python_atual) {
        Write-Log "INFO" ("Python atual: {0} bits" -f $script:estado.python_atual.bits)
    }
    Write-Log "INFO" ("Python 32 bits: {0}" -f ($script:estado.python32 ?? "ausente"))
    if ($script:estado.gcc) {
        Write-Log "INFO" ("gcc: {0} (m32={1}, m64={2})" -f $script:estado.gcc.version, $script:estado.gcc.m32_ok, $script:estado.gcc.m64_ok)
    } else {
        Write-Log "INFO" "gcc: ausente"
    }
    Write-Log "INFO" ("Hyper-V ativo: {0}" -f $script:estado.hypervisor.ativo)
    Write-Log "INFO" ("Avisos: {0}" -f $script:avisos.Count)
    foreach ($a in $script:avisos) {
        Write-Log "WARN" ("  - {0}: {1}" -f $a.tag, $a.msg)
    }

    # veredito de viabilidade
    $podeC    = ($script:estado.gcc -ne $null) -and ($script:estado.gcc.m32_ok -or $script:estado.gcc.m64_ok)
    $podePy   = ($script:estado.python_atual -ne $null)
    Write-Log "INFO" ("viabilidade: C={0} Python={1}" -f $podeC, $podePy)
}

# --- main ---
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
Write-Log "INFO" "env_check iniciado (ts=$script:ts)"

Get-Sistema
Get-Python
Get-Toolchain
Get-Hypervisor
Get-Energia
Get-Pagefile

Save-Estado
Write-Resumo

Write-Log "INFO" "env_check concluído"
Write-Host "`nLog:  $script:logPath"
Write-Host "JSON: $script:jsonPath"
#>
