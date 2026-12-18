@echo off
cd /d %~dp0
set UNITY_DIR=..\thirdparty\unity
if not exist %UNITY_DIR%\unity.c (
    echo [ERRO] Unity ausente em %UNITY_DIR% ^(veja passo 1^).
    exit /b 1
)
gcc -Wall -Wextra -I %UNITY_DIR% -I ..\doxoade\tools\benzaiten_gui\native ^
    benzaiten\test_dx_escape.c ^
    ..\doxoade\tools\benzaiten_gui\native\dx_escape.c ^
    %UNITY_DIR%\unity.c -o benzaiten\test_dx_escape.exe || exit /b 1
benzaiten\test_dx_escape.exe