@echo off
cd /d %~dp0
if not exist unity\unity.c (
    echo [ERRO] Unity ausente. Rode: python setup_test_env.py
    exit /b 1
)
gcc -Wall -Wextra -I unity -I ..\doxoade\tools\benzaiten_gui\native ^
    benzaiten\test_dx_escape.c ^
    ..\doxoade\tools\benzaiten_gui\native\dx_escape.c ^
    unity\unity.c -o benzaiten\test_dx_escape.exe || exit /b 1
benzaiten\test_dx_escape.exe