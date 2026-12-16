#!/bin/sh
set -e
echo "--- INICIANDO TESTE REAL NO ALPINE ---"
# Em vez de --version, usamos --help que é garantido
python3 -m doxoade --help | head -n 5

echo "--- TESTANDO VULCAN ---"
python3 -m doxoade vulcan doctor

echo "--- TESTANDO INTELLIGENCE ---"
# No Linux, o PATH '.' deve vir antes do comando
python3 -m doxoade intelligence . list