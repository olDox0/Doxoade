import ctypes
# Tenta escrever no endereço zero (Gera Access Violation no Windows)
ctypes.memset(0, 1, 1)