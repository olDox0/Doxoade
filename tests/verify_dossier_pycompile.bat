@echo off
REM Verifica todos os .py do dossiê. Uso: tests\verify_dossier_pycompile.bat out.md
if "%~1"=="" (
    echo Uso: %~nx0 ^<dossier.md^> [-v] [--json]
    exit /b 2
)
python tests\verify_dossier_pycompile.py %*
exit /b %ERRORLEVEL%
