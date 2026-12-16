import sys, os
sys.path.insert(0, '.')
os.environ['VULCAN_META_DEBUG'] = '1'
os.environ['VULCAN_VERBOSE'] = '1'
from pathlib import Path
current = Path.cwd()
print('[ROOT] CWD:', current)
for node in [current, *current.parents]:
    if (node / '.doxoade' / 'vulcan' / 'bin').exists():
        print('[ROOT] Encontrado via .doxoade:', node)
        break
else:
    print('[ROOT] .doxoade nao encontrado, tentando pyproject.toml...')
    for node in [current, *current.parents]:
        if (node / 'pyproject.toml').exists():
            print('[ROOT] Encontrado via pyproject.toml:', node)
            break
    else:
        print('[ROOT] Fallback __file__')
from doxoade.tools.vulcan.meta_finder import install
install(str(current))
print('[META] install() chamado com CWD')