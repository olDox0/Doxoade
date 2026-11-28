@echo off
echo [PRE-CHECK] Rodando diagnose...
doxoade reveng diagnose --auto > diagnose_output.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ER] Anomalias detectadas. Veja diagnose_output.txt
    type diagnose_output.txt
    exit /b 1
)
echo [OK] Diagnose passou. Compilando...
doxoade metal build --target doxreveng
