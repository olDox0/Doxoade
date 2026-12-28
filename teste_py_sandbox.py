from doxoade.tools.emulator_systems.python_sandbox import PythonSandbox

# Cria sandbox com limites
sandbox = PythonSandbox(
    timeout=10,           # 10 segundos máximo
    max_memory_mb=256,    # 256MB máximo
    max_processes=1       # Apenas 1 processo
)

# Executa código seguro
result = sandbox.execute("""
numbers = [1, 2, 3, 4, 5]
total = sum(numbers)
print(f'Total: {total}')
""")

if result.success:
    print(result.stdout)
else:
    print(f"Erro: {result.error_type}")
    print(f"Bloqueado: {result.blocked_operations}")

# Executa com contexto (variáveis pré-carregadas)
result = sandbox.execute(
    "print(f'Resultado: {x * y}')",
    context={'x': 10, 'y': 20}
)