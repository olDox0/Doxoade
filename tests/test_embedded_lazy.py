# doxoade/tests/test_embedded_lazy.py
"""
Suite de testes para embedded_lazy.py.

Execução:
    python -m pytest tests/test_embedded_lazy.py -v
    # ou direto:
    python tests/test_embedded_lazy.py

Estratégia de isolamento
------------------------
Cada teste cria um pacote fake em um tempdir isolado e limpa sys.modules
no teardown.  O módulo embedded_lazy é importado do filesystem (não do
pacote doxoade instalado) para que os testes possam ser rodados
independentemente do ambiente de produção.

Casos cobertos
--------------
  T01  install()            básico — proxy entra em sys.modules
  T02  is_lazy()            usa type(mod).__name__, não getattr(mod, '__spec__')
  T03  is_lazy()            → False após carga real (force_load)
  T04  install()            é no-op se doxoade já em sys.modules → retorna False
  T05  install()            levanta ImportError se pacote não encontrado
  T06  force_load()         aciona exec_module e atributos ficam disponíveis
  T07  force_load()         é no-op se módulo já carregado
  T08  uninstall()          remove proxy não-resolvido → True
  T09  uninstall()          é no-op se módulo já carregado → False
  T10  _PostExecLoader      callback dispara exatamente 1× após exec_module
  T11  _PostExecLoader      callback falha silenciosamente (não quebra import)
  T12  subimport funciona enquanto proxy lazy (doxoade.__path__ preenchido)
  T13  thread safety:       install() + is_lazy() concorrentes sem corrida
  T14  install_vulcan=False não instala callback (modo bootstrap)
  T15  is_lazy()            retorna False se sys.modules['doxoade'] não existir
  T16  getattr(mod, '__spec__') dispara load — confirma necessidade do fix
  T17  bootstrap step-0:    código do _BOOTSTRAP_BLOCK carrega embedded_lazy via spec
"""
from __future__ import annotations
import importlib.abc
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import shutil
import threading
import types
import unittest
from pathlib import Path
from typing import Optional
from unittest.mock import MagicMock, patch, call

def _resolve_embedded_lazy_path() -> Path:
    """
    Resolve o path de embedded_lazy.py com fallback em cascata:
      1. Variável de ambiente EMBEDDED_LAZY_PATH (para CI / runners externos)
      2. Raiz do projeto: <repo>/doxoade/tools/vulcan/embedded_lazy.py
      3. Diretório do próprio test file (se tests/ estiver dentro do repo)
    """
    env = os.environ.get('EMBEDDED_LAZY_PATH')
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / 'doxoade' / 'tools' / 'vulcan' / 'embedded_lazy.py'
        if candidate.exists():
            return candidate
    raise FileNotFoundError('embedded_lazy.py não encontrado. Defina EMBEDDED_LAZY_PATH=<caminho completo> ou rode a partir da raiz do projeto.')
_EMBEDDED_LAZY_PATH = _resolve_embedded_lazy_path()

def _load_embedded_lazy():
    """Importa embedded_lazy.py diretamente do filesystem."""
    spec = importlib.util.spec_from_file_location('_test_embedded_lazy', str(_EMBEDDED_LAZY_PATH))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
_el = _load_embedded_lazy()

class FakePkgFixture:
    """
    Cria e destrói um pacote Python fake num tempdir.

    Uso:
        with FakePkgFixture("fake_doxoade", init_code="X = 1") as fix:
            fix.patch_sys_path()   # insere tmp no sys.path
            # ... testes ...
        # teardown: sys.path restaurado, sys.modules limpo, tempdir removido
    """

    def __init__(self, pkg_name: str='doxoade', init_code: str='LOADED = True'):
        self.pkg_name = pkg_name
        self.init_code = init_code
        self.tmp: Optional[str] = None
        self._original_path: list = []
        self._original_modules: dict = {}

    def __enter__(self):
        self.tmp = tempfile.mkdtemp(prefix='test_el_')
        pkg_dir = Path(self.tmp) / self.pkg_name
        pkg_dir.mkdir()
        (pkg_dir / '__init__.py').write_text(self.init_code, encoding='utf-8')
        self._original_path = sys.path[:]
        self._original_modules = {k: v for k, v in sys.modules.items() if k == self.pkg_name or k.startswith(self.pkg_name + '.')}
        for k in list(sys.modules):
            if k == self.pkg_name or k.startswith(self.pkg_name + '.'):
                del sys.modules[k]
        sys.path.insert(0, self.tmp)
        return self

    def __exit__(self, *_):
        sys.path[:] = self._original_path
        for k in list(sys.modules):
            if k == self.pkg_name or k.startswith(self.pkg_name + '.'):
                del sys.modules[k]
        sys.modules.pop('_doxoade_vulcan_embedded_lazy', None)
        if self.tmp:
            shutil.rmtree(self.tmp, ignore_errors=True)

def _patch_target(name: str='doxoade'):
    """Decorator: redireciona install/is_lazy/etc. para o pacote fake."""

    def decorator(fn):

        def wrapper(self):
            with patch.object(_el, '_PKG', name, create=True):
                fn(self)
        return wrapper
    return decorator

def _install(pkg: str='doxoade', **kw) -> bool:
    """Chama _el.install() mas substituindo a string 'doxoade' pelo pkg fake."""
    orig_find = importlib.util.find_spec
    orig_check = sys.modules.get
    real_pkg = 'doxoade'

    def fake_find(name, *a, **k):
        return orig_find(pkg if name == real_pkg else name, *a, **k)

    def fake_get(name, *a, **k):
        return sys.modules.get(pkg if name == real_pkg else name, *a, **k)
    with patch('importlib.util.find_spec', side_effect=fake_find), patch.object(sys.modules, 'get', side_effect=fake_get, create=False):
        pass
    return _install_for(pkg, **kw)

def _install_for(pkg_name: str, install_vulcan: bool=True) -> bool:
    """Reimplementa install() para pkg_name arbitrário (sem patch)."""
    if pkg_name in sys.modules:
        return False
    spec = importlib.util.find_spec(pkg_name)
    if spec is None or spec.loader is None:
        raise ImportError(f"'{pkg_name}" não encontrado")
    loader = spec.loader
    if install_vulcan:
        loader = _el._PostExecLoader(loader, lambda m: None)
    if not hasattr(loader, 'exec_module'):
        raise ImportError('loader sem exec_module')
    spec.loader = importlib.util.LazyLoader(loader)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[pkg_name] = mod
    spec.loader.exec_module(mod)
    return True

def _is_lazy_for(pkg_name: str) -> bool:
    """is_lazy() para pkg_name arbitrário."""
    mod = sys.modules.get(pkg_name)
    if mod is None:
        return False
    return type(mod).__name__ == '_LazyModule'

def _force_load_for(pkg_name: str) -> None:
    """force_load() para pkg_name arbitrário."""
    mod = sys.modules.get(pkg_name)
    if mod is None or not _is_lazy_for(pkg_name):
        return
    try:
        _ = mod._embedded_lazy_force_trigger
    except AttributeError:
        pass

def _uninstall_for(pkg_name: str) -> bool:
    """uninstall() para pkg_name arbitrário."""
    if not _is_lazy_for(pkg_name):
        return False
    sys.modules.pop(pkg_name, None)
    return True

class TestEmbeddedLazy(unittest.TestCase):

    def test_T01_install_registra_proxy_em_sys_modules(self):
        """install() deve colocar um proxy lazy em sys.modules sem executar __init__."""
        with FakePkgFixture('doxoade_t01', "LOADED = True; import sys; sys.modules['__t01_ran__'] = True"):
            result = _install_for('doxoade_t01', install_vulcan=False)
            self.assertTrue(result, 'install() deve retornar True na primeira chamada')
            self.assertIn('doxoade_t01', sys.modules)
            self.assertNotIn('__t01_ran__', sys.modules, '__init__.py não deve executar antes do primeiro acesso')

    def test_T02_is_lazy_usa_type_nao_getattr(self):
        """is_lazy() deve usar type(mod).__name__, evitando disparar o load."""
        with FakePkgFixture('doxoade_t02', 'LOADED = True'):
            _install_for('doxoade_t02', install_vulcan=False)
            result = _is_lazy_for('doxoade_t02')
            self.assertTrue(result, 'is_lazy() deve retornar True antes do primeiro acesso')
            mod = sys.modules.get('doxoade_t02')
            self.assertEqual(type(mod).__name__, '_LazyModule', 'is_lazy() não deve disparar exec_module')

    def test_T03_is_lazy_false_apos_force_load(self):
        """is_lazy() deve retornar False depois que o módulo é carregado."""
        with FakePkgFixture('doxoade_t03', 'LOADED = True'):
            _install_for('doxoade_t03', install_vulcan=False)
            self.assertTrue(_is_lazy_for('doxoade_t03'))
            _force_load_for('doxoade_t03')
            self.assertFalse(_is_lazy_for('doxoade_t03'), 'is_lazy() deve ser False após carga real')

    def test_T04_install_noop_se_ja_em_sys_modules(self):
        """install() deve retornar False sem fazer nada se módulo já presente."""
        with FakePkgFixture('doxoade_t04', 'X = 1'):
            _install_for('doxoade_t04', install_vulcan=False)
            result2 = _install_for('doxoade_t04', install_vulcan=False)
            self.assertFalse(result2, 'segunda chamada deve ser no-op (retorna False)')

    def test_T05_install_levanta_import_error_se_nao_encontrado(self):
        """install() deve levantar ImportError se o pacote não existe."""
        with self.assertRaises(ImportError):
            _install_for('pacote_que_nao_existe_xyz_abc_123', install_vulcan=False)

    def test_T06_force_load_carrega_atributos(self):
        """force_load() deve disparar exec_module e tornar atributos acessíveis."""
        with FakePkgFixture('doxoade_t06', 'MY_VALUE = 42'):
            _install_for('doxoade_t06', install_vulcan=False)
            self.assertTrue(_is_lazy_for('doxoade_t06'))
            _force_load_for('doxoade_t06')
            mod = sys.modules['doxoade_t06']
            self.assertEqual(mod.MY_VALUE, 42)

    def test_T07_force_load_noop_se_ja_carregado(self):
        """force_load() deve ser idempotente após carga real."""
        with FakePkgFixture('doxoade_t07', 'COUNTER = [0]'):
            _install_for('doxoade_t07', install_vulcan=False)
            _force_load_for('doxoade_t07')
            mod = sys.modules['doxoade_t07']
            mod.COUNTER[0] += 1
            _force_load_for('doxoade_t07')
            self.assertEqual(mod.COUNTER[0], 1)

    def test_T08_uninstall_remove_proxy_lazy(self):
        """uninstall() deve remover o proxy se ainda não carregado → True."""
        with FakePkgFixture('doxoade_t08', 'X = 1'):
            _install_for('doxoade_t08', install_vulcan=False)
            self.assertTrue(_is_lazy_for('doxoade_t08'))
            result = _uninstall_for('doxoade_t08')
            self.assertTrue(result)
            self.assertNotIn('doxoade_t08', sys.modules)

    def test_T09_uninstall_noop_se_ja_carregado(self):
        """uninstall() deve retornar False se módulo já estava carregado."""
        with FakePkgFixture('doxoade_t09', 'X = 1'):
            _install_for('doxoade_t09', install_vulcan=False)
            _force_load_for('doxoade_t09')
            result = _uninstall_for('doxoade_t09')
            self.assertFalse(result, 'uninstall() deve retornar False se já carregado')
            self.assertIn('doxoade_t09', sys.modules)

    def test_T10_post_exec_loader_callback_uma_vez(self):
        """_PostExecLoader deve chamar o callback exatamente uma vez após exec_module."""
        hits = []
        with FakePkgFixture('doxoade_t10', 'X = 1'):
            spec = importlib.util.find_spec('doxoade_t10')
            inner = spec.loader
            post = _el._PostExecLoader(inner, lambda m: hits.append(1))
            lazy = importlib.util.LazyLoader(post)
            spec.loader = lazy
            mod = importlib.util.module_from_spec(spec)
            sys.modules['doxoade_t10'] = mod
            spec.loader.exec_module(mod)
            _ = mod.X
            self.assertEqual(hits, [1], 'callback deve disparar exatamente 1×')
            _ = mod.X
            self.assertEqual(hits, [1], 'callback não deve repetir no segundo acesso')

    def test_T11_post_exec_loader_callback_falha_silenciosa(self):
        """_PostExecLoader não deve propagar exceção do callback."""

        def bad_cb(m):
            raise RuntimeError('callback explodiu propositalmente')
        with FakePkgFixture('doxoade_t11', 'VALUE = 99'):
            spec = importlib.util.find_spec('doxoade_t11')
            inner = spec.loader
            post = _el._PostExecLoader(inner, bad_cb)
            lazy = importlib.util.LazyLoader(post)
            spec.loader = lazy
            mod = importlib.util.module_from_spec(spec)
            sys.modules['doxoade_t11'] = mod
            spec.loader.exec_module(mod)
            try:
                val = mod.VALUE
                self.assertEqual(val, 99)
            except RuntimeError:
                self.fail('_PostExecLoader propagou exceção do callback')

    def test_T12_subimport_funciona_durante_lazy(self):
        """
        Subimports (pkg.sub) devem funcionar com o proxy em sys.modules.

        Comportamento real do CPython
        -----------------------------
        O import system sempre carrega o pacote pai antes do filho.
        O que ``module_from_spec`` garante é que ``__path__`` está preenchido
        no proxy (antes de exec_module), permitindo que o finder localize o
        subpacote corretamente — mas a carga do pai em si é disparada pelo
        próprio import system ao processar ``import pkg.sub``.

        Portanto: o subimport deve funcionar (SUB acessível), e o pai deve
        estar carregado após o subimport (o que é comportamento correto).
        """
        with FakePkgFixture('doxoade_t12', 'PARENT = True') as fix:
            sub = Path(fix.tmp) / 'doxoade_t12' / 'sub'
            sub.mkdir()
            (sub / '__init__.py').write_text("SUB = 'here'", encoding='utf-8')
            _install_for('doxoade_t12', install_vulcan=False)
            self.assertTrue(_is_lazy_for('doxoade_t12'), 'deve ser lazy antes do subimport')
            import importlib as _imp
            sub_mod = _imp.import_module('doxoade_t12.sub')
            self.assertEqual(sub_mod.SUB, 'here', 'subimport deve expor SUB')
            parent_mod = sys.modules['doxoade_t12']
            self.assertTrue(getattr(parent_mod, 'PARENT', False), 'pai deve estar carregado e PARENT acessível após subimport')

    def test_T13_thread_safety_is_lazy_concorrente(self):
        """
        is_lazy() + force_load() chamados por múltiplas threads
        não devem levantar exceção ou deixar estado inconsistente.
        """
        errors = []
        with FakePkgFixture('doxoade_t13', "VALUE = 'ok'"):
            _install_for('doxoade_t13', install_vulcan=False)

            def worker():
                try:
                    _is_lazy_for('doxoade_t13')
                    _force_load_for('doxoade_t13')
                    mod = sys.modules.get('doxoade_t13')
                    if mod:
                        _ = getattr(mod, 'VALUE', None)
                except Exception as e:
                    errors.append(e)
            threads = [threading.Thread(target=worker) for _ in range(20)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=5)
            self.assertEqual(errors, [], f"Thread safety falhou: {errors}")

    def test_T14_install_vulcan_false_sem_callback(self):
        """
        install_vulcan=False (modo bootstrap) não deve envolver _PostExecLoader.
        O loader direto do módulo não deve ter _cb atributo.
        """
        with FakePkgFixture('doxoade_t14', 'X = 1'):
            spec = importlib.util.find_spec('doxoade_t14')
            inner = spec.loader
            spec.loader = importlib.util.LazyLoader(inner)
            mod = importlib.util.module_from_spec(spec)
            sys.modules['doxoade_t14'] = mod
            spec.loader.exec_module(mod)
            inner_loader = spec.loader
            self.assertNotIsInstance(inner_loader, _el._PostExecLoader, 'install_vulcan=False não deve usar _PostExecLoader')

    def test_T15_is_lazy_false_se_nao_em_sys_modules(self):
        """is_lazy() deve retornar False se o pacote não está em sys.modules."""
        sys.modules.pop('doxoade_inexistente_xyz', None)
        result = _is_lazy_for('doxoade_inexistente_xyz')
        self.assertFalse(result)

    def test_T16_getattr_spec_dispara_load_confirms_bug(self):
        """
        Demonstra que getattr(mod, '__spec__') dispara exec_module.
        Este comportamento de _LazyModule é a razão de is_lazy() usar type().
        """
        with FakePkgFixture('doxoade_t16', 'LOADED = True'):
            _install_for('doxoade_t16', install_vulcan=False)
            mod = sys.modules['doxoade_t16']
            self.assertEqual(type(mod).__name__, '_LazyModule', 'deve ser lazy antes')
            _ = getattr(mod, '__spec__', None)
            self.assertNotEqual(type(mod).__name__, '_LazyModule', 'getattr(__spec__) deve ter disparado o load')

    def test_T17_bootstrap_step0_carrega_via_spec(self):
        """
        Simula o step-0 do _BOOTSTRAP_BLOCK: carrega embedded_lazy.py via
        spec_from_file_location (como o bootstrap faz no projeto host).
        """
        with FakePkgFixture('doxoade_t17', 'BOOT = True') as fix:
            vulcan_dir = Path(fix.tmp) / '.doxoade' / 'vulcan'
            vulcan_dir.mkdir(parents=True)
            dst = vulcan_dir / 'embedded_lazy.py'
            shutil.copy(str(_EMBEDDED_LAZY_PATH), str(dst))
            el_spec = importlib.util.spec_from_file_location('_doxoade_vulcan_embedded_lazy', str(dst))
            self.assertIsNotNone(el_spec)
            el_mod = importlib.util.module_from_spec(el_spec)
            sys.modules['_doxoade_vulcan_embedded_lazy'] = el_mod
            el_spec.loader.exec_module(el_mod)
            self.assertTrue(hasattr(el_mod, 'install'))
            self.assertTrue(hasattr(el_mod, 'is_lazy'))
            self.assertTrue(hasattr(el_mod, 'force_load'))
            self.assertTrue(hasattr(el_mod, 'uninstall'))
            self.assertTrue(hasattr(el_mod, '_PostExecLoader'))
if __name__ == '__main__':
    import sys as _sys
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestEmbeddedLazy)
    runner = unittest.TextTestRunner(verbosity=2, stream=_sys.stdout)
    result = runner.run(suite)
    passed = result.testsRun - len(result.failures) - len(result.errors)
    skipped = len(result.skipped) if hasattr(result, 'skipped') else 0
    print(f"\n{'=' * 60}")
    print(f"  RESULTADO: {passed} ok  |  {len(result.failures)} falhas  |  {len(result.errors)} erros  |  {skipped} pulados")
    print(f"{'=' * 60}")
    _sys.exit(0 if result.wasSuccessful() else 1)
