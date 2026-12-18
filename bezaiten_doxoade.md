# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-17T02:09:34.519693+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 37
- **Files in Report:** 37
- **Avg Complexity:** 26.84
- **Debt Tags:** 0

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/benzaiten_core.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** _load_native_lib, __init__, on_click, run

```python
import ctypes
import sys
import os
from pathlib import Path
from doxoade.tools.filesystem import _find_project_root
CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int)
def _load_native_lib():
    root = Path(_find_project_root(os.getcwd()))
    bin_dir = root / ".doxoade" / "benzaiten"
    if sys.platform == 'win32': lib_path = bin_dir / 'dxgui.dll'
    elif sys.platform.startswith('linux'): lib_path = bin_dir / 'libdxgui.so'
    else: raise NotImplementedError("SO não suportado pelo Benzaiten.")
    if not lib_path.exists(): raise FileNotFoundError(f"Motor Benzaiten não compilado. Execute 'doxoade gui build' primeiro.")
    return ctypes.CDLL(str(lib_path))
_dxlib = _load_native_lib()
_dxlib.dxgui_create_window.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
_dxlib.dxgui_create_window.restype = ctypes.c_void_p
_dxlib.dxgui_run_loop.argtypes = []
_dxlib.dxgui_run_loop.restype = None
_dxlib.dxgui_set_click_callback.argtypes = [CALLBACK]
_dxlib.dxgui_set_click_callback.restype = None
class BenzaitenWindow:
    def __init__(self, title="Benzaiten GUI", width=800, height=600, mode="native"):
        self.mode = mode
        self._hwnd = _dxlib.dxgui_create_window(title.encode("utf-8"), width, height)
        if not self._hwnd: raise RuntimeError("Falha ao criar janela Benzaiten.")
        self._click_cb_ref = None
    def on_click(self, func):
        if self.mode == "web":
            print("[BENZAITEN] Aviso: Evento de clique nativo ignorado no modo 'web'.")
            return
        cb = CALLBACK(func)
        self._click_cb_ref = cb 
        _dxlib.dxgui_set_click_callback(cb)
    def run(self): _dxlib.dxgui_run_loop()
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/core.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** _find_benzaiten_bin_dir, _load_native_lib, _ensure_lib, _bind, _require_web, __init__, on_ready, on_message, on_click, navigate, load_html, eval_js, run, is_ready, _msg_wrapper

```python
import ctypes
import sys
import os
from pathlib import Path
from operator import attrgetter
from doxoade.tools.filesystem import _find_project_root
CLICK_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int)
READY_CALLBACK = ctypes.CFUNCTYPE(None)
MSG_CALLBACK   = ctypes.CFUNCTYPE(None, ctypes.c_char_p)
def _find_benzaiten_bin_dir() -> tuple:
    lib_name = "dxgui.dll" if sys.platform == "win32" else "libdxgui.so"
    try: project_root = Path(_find_project_root(os.getcwd()))
    except Exception: project_root = Path.cwd()
    local = project_root / ".doxoade" / "benzaiten"
    if (local / lib_name).exists(): return local, False
    for base in Path(__file__).resolve().parents:
        cand = base / ".doxoade" / "benzaiten"
        if (cand / lib_name).exists(): return cand, True
    return local, False
def _load_native_lib() -> ctypes.CDLL:
    bin_dir, _is_global = _find_benzaiten_bin_dir()
    lib_name = "dxgui.dll" if sys.platform == "win32" else "libdxgui.so"
    lib_path = bin_dir / lib_name
    if not lib_path.exists():
        raise FileNotFoundError(
            "Motor Benzaiten não compilado. Execute 'doxoade gui build' primeiro.\n"
            f"Procurei em: {bin_dir}"
        )
    if sys.platform == "win32": os.add_dll_directory(str(bin_dir))
    return ctypes.CDLL(str(lib_path))
def _ensure_lib() -> ctypes.CDLL:
    global _dxlib
    if _dxlib is None: _dxlib = _load_native_lib()
    return _dxlib
try: _dxlib = _load_native_lib()
except FileNotFoundError: _dxlib = None
def _bind(name, argtypes, restype):
    fn = attrgetter(name)(_dxlib) if _dxlib else None
    if fn is None: return None
    fn.argtypes = argtypes
    fn.restype = restype
    return fn
_fn_create  = _bind("dxgui_create_window",
                     [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int],
                     ctypes.c_void_p)
_fn_run     = _bind("dxgui_run_loop",   [], None)
_fn_is_rdy  = _bind("dxgui_is_ready",  [], ctypes.c_int)
_fn_click   = _bind("dxgui_set_click_callback", [CLICK_CALLBACK], None)
_fn_nav     = _bind("dxgui_navigate",            [ctypes.c_void_p, ctypes.c_char_p], None)
_fn_html    = _bind("dxgui_load_html",           [ctypes.c_void_p, ctypes.c_char_p], None)
_fn_eval    = _bind("dxgui_eval_js",             [ctypes.c_void_p, ctypes.c_char_p], None)
_fn_ready   = _bind("dxgui_set_ready_callback",  [READY_CALLBACK], None)
_fn_msg     = _bind("dxgui_set_msg_callback",    [MSG_CALLBACK],   None)
_WEB_SYMBOLS = {"dxgui_navigate": _fn_nav, "dxgui_load_html": _fn_html,
                "dxgui_eval_js": _fn_eval, "dxgui_set_ready_callback": _fn_ready,
                "dxgui_set_msg_callback": _fn_msg}
_missing = [k for k, v in _WEB_SYMBOLS.items() if v is None]
if _missing:
    import warnings
    warnings.warn(
        f"[BENZAITEN] DLL antiga detectada — símbolos ausentes: {_missing}\n"
        f"  Modo 'web' indisponível. Execute: doxoade gui build",
        stacklevel=1
    )
def _require_web(fn_ref, fname: str):
    if fn_ref is None:
        raise RuntimeError(
            f"[BENZAITEN] '{fname}' não disponível — DLL antiga em disco.\n"
            f"Execute 'doxoade gui build' para compilar a versão webview."
        )
class BenzaitenWindow:
    def __init__(self, title: str = "Benzaiten GUI",
                 width: int = 800, height: int = 600,
                 mode: str = "native"):
        self.mode  = mode
        self._hwnd = None
        self._ready_cb_ref = None
        self._click_cb_ref = None
        self._msg_cb_ref   = None
        self._on_ready_fn   = None
        self._on_message_fn = None
        if mode == "web": _require_web(_fn_create, "dxgui_create_window")
        c_web = 1 if mode == "web" else 0
        hwnd  = _fn_create(title.encode("utf-8"), width, height, c_web)
        if not hwnd: raise RuntimeError("Falha ao criar janela Benzaiten.")
        self._hwnd = hwnd
    def on_ready(self, fn):
        self._on_ready_fn = fn
        return fn
    def on_message(self, fn):
        if self._on_message_fn is None: self._on_message_fn = fn
        elif isinstance(self._on_message_fn, list): self._on_message_fn.append(fn)
        else: self._on_message_fn = [self._on_message_fn, fn]
        return fn
    def on_click(self, fn):
        if self.mode == "web":
            print("[BENZAITEN] on_click ignorado no modo 'web'. Use JS.")
            return fn
        cb = CLICK_CALLBACK(fn)
        self._click_cb_ref = cb
        if _fn_click: _fn_click(cb)
        return fn
    def navigate(self, url: str):
        _require_web(_fn_nav, "dxgui_navigate")
        _fn_nav(self._hwnd, url.encode("utf-8"))
    def load_html(self, html: str):
        _require_web(_fn_html, "dxgui_load_html")
        _fn_html(self._hwnd, html.encode("utf-8"))
    def eval_js(self, js: str):
        _require_web(_fn_eval, "dxgui_eval_js")
        _fn_eval(self._hwnd, js.encode("utf-8"))
    def run(self):
        if self.mode == "web":
            if self._on_ready_fn and _fn_ready:
                cb = READY_CALLBACK(self._on_ready_fn)
                self._ready_cb_ref = cb
                _fn_ready(cb)
            if self._on_message_fn and _fn_msg:
                target = self._on_message_fn
                def _msg_wrapper(raw: bytes):
                    text = raw.decode("utf-8") if raw else ""
                    fns = target if isinstance(target, list) else [target]
                    for f in fns:
                        try: f(text)
                        except Exception as e:
                            import logging
                            logging.error(f"[BENZAITEN] Erro no callback de mensagem: {e}")
                cb2 = MSG_CALLBACK(_msg_wrapper)
                self._msg_cb_ref = cb2
                _fn_msg(cb2)
        _fn_run()
    @property
    def is_ready(self) -> bool: return bool(_fn_is_rdy()) if _fn_is_rdy else False
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/frontend/thoth_gui.html`
- **Complexity:** 163 | **Status:** unknown

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Thotharchive</title>
<style>
:root{
  --bg-dark:#0f0d0f; --panel:#19171a; --panel-light:#2f2e30; --border:#4c4552;
  --text-main:#d2dce6; --text-muted:#5e5c5e;
  --accent-primary:#26bc5f; --accent-dark:#197b3f;
  --target:#ff6700; --target-dark:#e05a00;
  --secondary-hover:#006cff; --warning:#e8aa00; --term-bg:#0a331a;
  --pastel-orange:#E38D53; --pastel-pink:#CE699E; --pastel-blue:#4D91E8; --pastel-green:#57B87C;
  --dark-pastel-orange:#5a3821; --dark-pastel-pink:#52293f; --dark-pastel-blue:#1e395c; --dark-pastel-green:#224931;
  --radius:12px; --radius-sm:8px;
  --shadow:0 2px 12px rgba(0,0,0,.4);
  --transition:all .18s ease;
}
*{margin:0;padding:0;box-sizing:border-box}
body{
  font-family:'Segoe UI',-apple-system,BlinkMacSystemFont,sans-serif;
  background:var(--bg-dark); color:var(--text-main);
  height:100vh; overflow:hidden; display:flex; flex-direction:column;
}
.topbar{display:flex;align-items:center;gap:16px;padding:12px 24px;
  background:var(--panel);border-bottom:1px solid var(--border);z-index:100}
.topbar-brand{display:flex;align-items:center;gap:10px;font-size:18px;
  font-weight:700;color:var(--accent-primary);white-space:nowrap}
.topbar-brand svg{width:28px;height:28px}
.search-container{flex:1;max-width:600px;position:relative}
.search-input{width:100%;padding:10px 16px 10px 42px;background:var(--panel-light);
  border:1px solid var(--border);border-radius:24px;color:var(--text-main);
  font-size:14px;outline:none;transition:border-color .18s ease, box-shadow .18s ease}
.search-input:focus{border-color:var(--accent-primary);box-shadow:0 0 0 3px rgba(38,188,95,.15)}
.search-input::placeholder{color:var(--text-muted)}
.search-icon{position:absolute;left:14px;top:50%;transform:translateY(-50%);
  color:var(--text-muted);width:18px;height:18px}
.topbar-actions{display:flex;gap:8px;margin-left:auto}
.btn-icon{width:38px;height:38px;display:flex;align-items:center;justify-content:center;
  border-radius:50%;border:none;background:var(--panel-light);color:var(--text-main);
  cursor:pointer;transition:background .18s ease,color .18s ease}
.btn-icon:hover{background:var(--border);color:var(--accent-primary)}
.main-layout{display:flex;flex:1;overflow:hidden}
.sidebar{width:240px;background:var(--panel);border-right:1px solid var(--border);
  display:flex;flex-direction:column;padding:16px 12px;gap:4px;overflow-y:auto}
.sidebar-section{margin-bottom:16px}
.sidebar-label{font-size:11px;font-weight:600;text-transform:uppercase;
  letter-spacing:1px;color:var(--text-muted);padding:0 12px;margin-bottom:8px}
.nav-item{display:flex;align-items:center;gap:12px;padding:10px 12px;
  border-radius:var(--radius-sm);cursor:pointer;transition:background .18s ease;
  font-size:14px;color:var(--text-main);text-decoration:none}
.nav-item:hover{background:var(--panel-light)}
.nav-item.active{background:var(--dark-pastel-green);color:var(--accent-primary);font-weight:600}
.nav-item svg{width:20px;height:20px;flex-shrink:0}
.nav-badge{margin-left:auto;background:var(--accent-dark);color:#fff;font-size:11px;
  padding:2px 8px;border-radius:10px;font-weight:600}
.content{flex:1;overflow-y:auto;padding:24px}
.content-header{display:flex;align-items:center;justify-content:space-between;
  margin-bottom:20px;flex-wrap:wrap;gap:12px}
.content-title{font-size:22px;font-weight:700}
.content-title small{font-size:13px;color:var(--text-muted);font-weight:400;margin-left:8px}
.header-tools{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.content-filters{display:flex;gap:8px}
.filter-chip{padding:6px 14px;border-radius:20px;border:1px solid var(--border);
  background:transparent;color:var(--text-main);font-size:13px;cursor:pointer;
  transition:border-color .18s ease,color .18s ease,background .18s ease}
.filter-chip:hover{border-color:var(--accent-primary);color:var(--accent-primary)}
.filter-chip.active{background:var(--accent-primary);border-color:var(--accent-primary);
  color:var(--bg-dark);font-weight:600}
.view-switch{display:flex;background:var(--panel-light);border:1px solid var(--border);
  border-radius:var(--radius-sm);padding:3px;gap:2px}
.view-btn{width:34px;height:30px;display:flex;align-items:center;justify-content:center;
  border:none;background:transparent;color:var(--text-muted);border-radius:6px;
  cursor:pointer;transition:background .18s ease,color .18s ease}
.view-btn svg{width:16px;height:16px}
.view-btn:hover{color:var(--text-main)}
.view-btn.active{background:var(--dark-pastel-green);color:var(--accent-primary)}
.results{ }
.content[data-view="grid"] .results{columns:3;column-gap:16px}
@media (max-width:1200px){ .content[data-view="grid"] .results{columns:2} }
@media (max-width:800px){  .content[data-view="grid"] .results{columns:1} }
.content[data-view="grid"] .card{
  break-inside:avoid;margin-bottom:16px;display:block;
  background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);
  overflow:hidden;cursor:pointer;
  content-visibility:auto;contain-intrinsic-size:280px;   
  transition:border-color .18s ease, transform .18s ease, box-shadow .18s ease;  
}
.content[data-view="grid"] .card:hover{border-color:var(--accent-primary);
  transform:translateY(-2px);box-shadow:var(--shadow);will-change:transform}  
.content[data-view="grid"] .card-thumb{width:100%;aspect-ratio:16/10;
  background:var(--panel-light);display:flex;align-items:center;justify-content:center;
  font-size:40px;color:var(--text-muted)}
.content[data-view="grid"] .card-body{padding:14px 16px}
.content[data-view="grid"] .card-path{display:none}  
.content[data-view="list"] .results{columns:1;max-width:820px}
.content[data-view="list"] .card{
  display:flex;flex-direction:row;gap:16px;align-items:flex-start;
  padding:16px 0;border-bottom:1px solid var(--border);border-radius:0;
  background:transparent;cursor:pointer;
  content-visibility:auto;contain-intrinsic-size:120px;   
  transition:background .18s ease;   
}
.content[data-view="list"] .card:hover{background:var(--panel);border-radius:var(--radius);
  padding-left:12px;padding-right:12px}
.content[data-view="list"] .card-thumb{width:132px;height:88px;flex-shrink:0;
  aspect-ratio:auto;border-radius:var(--radius-sm);background:var(--panel-light);
  display:flex;align-items:center;justify-content:center;font-size:30px;color:var(--text-muted)}
.content[data-view="list"] .card-body{flex:1;min-width:0;padding:0}
.content[data-view="list"] .card-path{display:block;font-size:12px;color:var(--accent-primary);
  margin-bottom:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.content[data-view="list"] .card-title{font-size:17px}
.content[data-view="list"] .card-snippet{-webkit-line-clamp:2}
.content[data-view="list"] .card-meta{margin-top:8px}
.card-body{display:flex;flex-direction:column}
.card-path{font-size:11px;color:var(--accent-primary);font-weight:500;
  letter-spacing:.2px;margin-bottom:5px}
.card-title{font-size:14px;font-weight:600;margin-bottom:6px;line-height:1.4;
  color:var(--text-main);transition:color .18s ease}
.card:hover .card-title{color:var(--accent-primary)}
.card-snippet{font-size:12px;color:var(--text-muted);line-height:1.5;
  display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.card-meta{display:flex;align-items:center;gap:8px;margin-top:10px;
  font-size:11px;color:var(--text-muted);flex-wrap:wrap}
.card-tag{padding:2px 8px;border-radius:4px;font-size:10px;font-weight:600;text-transform:uppercase}
.tag-green{background:var(--dark-pastel-green);color:var(--pastel-green)}
.tag-blue{background:var(--dark-pastel-blue);color:var(--pastel-blue)}
.tag-orange{background:var(--dark-pastel-orange);color:var(--pastel-orange)}
.tag-pink{background:var(--dark-pastel-pink);color:var(--pastel-pink)}
.bottombar{display:flex;align-items:center;justify-content:space-between;padding:8px 24px;
  background:var(--panel);border-top:1px solid var(--border);font-size:12px;color:var(--text-muted)}
.bottombar-left{display:flex;align-items:center;gap:16px}
.status-dot{width:8px;height:8px;border-radius:50%;background:var(--accent-primary);
  display:inline-block;margin-right:6px}
.bottombar-right{display:flex;align-items:center;gap:12px}
.page-btn{padding:4px 12px;border-radius:6px;border:1px solid var(--border);
  background:transparent;color:var(--text-main);cursor:pointer;font-size:12px;
  transition:border-color .18s ease,color .18s ease}
.page-btn:hover{border-color:var(--accent-primary);color:var(--accent-primary)}
::-webkit-scrollbar{width:8px}
::-webkit-scrollbar-track{background:var(--bg-dark)}
::-webkit-scrollbar-thumb{background:var(--border);border-radius:4px}
::-webkit-scrollbar-thumb:hover{background:var(--text-muted)}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-brand">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
    </svg>
    Thotharchive
  </div>
  <div class="search-container">
    <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
    </svg>
    <input id="search" type="text" class="search-input" placeholder="Buscar no acervo de conhecimento...">
  </div>
  <div class="topbar-actions">
    <button class="btn-icon" title="Filtros avançados">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M4 6h16M7 12h10M10 18h4"/>
      </svg>
    </button>
    <button class="btn-icon" title="Configurações">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="3"/><path d="M12 1v2m0 18v2M4.22 4.22l1.42 1.42m12.72 12.72 1.42 1.42M1 12h2m18 0h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>
      </svg>
    </button>
  </div>
</header>
<div class="main-layout">
  <aside class="sidebar">
    <div class="sidebar-section">
      <div class="sidebar-label">Navegação</div>
      <a class="nav-item active"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>Início</a>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>Buscar</a>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>Favoritos<span class="nav-badge">12</span></a>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>Recentes</a>
    </div>
    <div class="sidebar-section">
      <div class="sidebar-label">Categorias</div>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8m-4-4v4"/></svg>Computação<span class="nav-badge">23k</span></a>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>Química</a>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>Matemática</a>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>Geral</a>
    </div>
    <div class="sidebar-section">
      <div class="sidebar-label">Sistema</div>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 20V10M18 20V4M6 20v-4"/></svg>Estatísticas</a>
      <a class="nav-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>Configurações</a>
    </div>
  </aside>
  <main class="content" id="content" data-view="grid">
    <div class="content-header">
      <h1 class="content-title">Resultados <small id="count">6 artigos</small></h1>
      <div class="header-tools">
        <div class="content-filters">
          <button class="filter-chip active">Todos</button>
          <button class="filter-chip">Artigos</button>
          <button class="filter-chip">Tabelas</button>
          <button class="filter-chip">Código</button>
        </div>
        <div class="view-switch" role="group" aria-label="Modo de visualização">
          <button class="view-btn active" data-view="grid" title="Blocos" aria-pressed="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/>
              <rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>
            </svg>
          </button>
          <button class="view-btn" data-view="list" title="Lista" aria-pressed="false">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/>
              <line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/>
            </svg>
          </button>
        </div>
      </div>
    </div>
    <div class="results" id="results">
      <article class="card">
        <div class="card-thumb">📄</div>
        <div class="card-body">
          <div class="card-path">REF 8335 · off_65999412 · 27.3 KB</div>
          <h3 class="card-title">Ogg — Formato de Encapsulamento Multimédia</h3>
          <p class="card-snippet">Ogg é um formato livre de encapsulamento de multimédia ou arquivo recipiente orientado a stream, muito utilizado na internet através de rádios ao vivo e carregamentos de vídeo...</p>
          <div class="card-meta"><span class="card-tag tag-green">Computação</span><span>27.3 KB</span><span>•</span><span>REF 8335</span></div>
        </div>
      </article>
      <article class="card">
        <div class="card-thumb">⚗️</div>
        <div class="card-body">
          <div class="card-path">REF 1204 · 14.8 KB</div>
          <h3 class="card-title">Oxidação — Reações Químicas</h3>
          <p class="card-snippet">Oxidação é uma reação química que envolve a perda de elétrons por um átomo, íon ou molécula. O processo inverso é chamado de redução; juntos formam as reações redox...</p>
          <div class="card-meta"><span class="card-tag tag-orange">Química</span><span>14.8 KB</span></div>
        </div>
      </article>
      <article class="card">
        <div class="card-thumb">💻</div>
        <div class="card-body">
          <div class="card-path">REF 4471 · 42.1 KB</div>
          <h3 class="card-title">Complexidade Computacional</h3>
          <p class="card-snippet">A teoria da complexidade computacional estuda os recursos necessários para resolver problemas, classificando-os em classes como P, NP e NP-completo...</p>
          <div class="card-meta"><span class="card-tag tag-blue">Computação</span><span>42.1 KB</span></div>
        </div>
      </article>
      <article class="card">
        <div class="card-thumb">🔬</div>
        <div class="card-body">
          <div class="card-path">REF 254 · 89.4 KB</div>
          <h3 class="card-title">Metalloids — Elementos Químicos</h3>
          <p class="card-snippet">Elements recognized as metalloids: Boron, Silicon, Germanium, Arsenic, Antimony, Tellurium. These elements exhibit properties intermediate between metals and nonmetals...</p>
          <div class="card-meta"><span class="card-tag tag-pink">Química</span><span>89.4 KB</span></div>
        </div>
      </article>
      <article class="card">
        <div class="card-thumb">🌐</div>
        <div class="card-body">
          <div class="card-path">REF 961 · 56.2 KB</div>
          <h3 class="card-title">Site de Notícias Falsas</h3>
          <p class="card-snippet">Sites de notícias falsas, também conhecidos como sites de notícias hoax, são páginas na internet que publicam intencionalmente notícias falsas...</p>
          <div class="card-meta"><span class="card-tag tag-green">Geral</span><span>56.2 KB</span></div>
        </div>
      </article>
      <article class="card">
        <div class="card-thumb">📐</div>
        <div class="card-body">
          <div class="card-path">REF 778 · 8.7 KB</div>
          <h3 class="card-title">Função de Ackermann</h3>
          <p class="card-snippet">A função de Ackermann é uma das funções recursivas mais simples conhecidas que não é primitiva recursiva. Cresce extremamente rápido mesmo para entradas pequenas...</p>
          <div class="card-meta"><span class="card-tag tag-blue">Matemática</span><span>8.7 KB</span></div>
        </div>
      </article>
    </div>
  </main>
</div>
<footer class="bottombar">
  <div class="bottombar-left">
    <span><span class="status-dot"></span>Conectado</span>
    <span>23.055 artigos indexados</span>
    <span>47.8 MB</span>
  </div>
  <div class="bottombar-right">
    <span>Página 1 de 4.612</span>
    <button class="page-btn">← Anterior</button>
    <button class="page-btn">Próxima →</button>
  </div>
</footer>
<script>
(function(){
  const content   = document.getElementById('content');
  const viewBtns  = document.querySelectorAll('.view-btn');
  const filterChips = document.querySelectorAll('.filter-chip');
  const search    = document.getElementById('search');
  function setView(mode){
    content.dataset.view = mode;
    viewBtns.forEach(b => {
      const on = b.dataset.view === mode;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on);
    });
    try { localStorage.setItem('thoth_view', mode); } catch(e){}
  }
  viewBtns.forEach(b => b.addEventListener('click', () => setView(b.dataset.view)));
  let saved = 'grid';
  try { saved = localStorage.getItem('thoth_view') || 'grid'; } catch(e){}
  setView(saved);
  filterChips.forEach(c => c.addEventListener('click', () => {
    filterChips.forEach(x => x.classList.remove('active'));
    c.classList.add('active');
  }));
  let t;
  search.addEventListener('input', e => {
    clearTimeout(t);
    const q = e.target.value.trim();
    t = setTimeout(() => {
      // FUTURO: window.dx_send('search', { query: q }) via HermesRouter
      document.getElementById('count').textContent =
        q ? `buscando "${q}"…` : '6 artigos';
    }, 250);
  });
})();
</script>
</body>
</html>
```

### ⚡ [Hades] `doxoade/tools/benzaiten_gui/hermes_router.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** __init__, register_action, observe, _handle_raw_message, _send_response

```python
import json
import logging
import traceback
class HermesRouter:
    def __init__(self, window):
        self.window = window
        self._handlers = {}
        self._observers = []
        self.window.on_message(self._handle_raw_message)
        logging.info("[HERMES] Router inicializado e escutando __dx_send__.")
    def register_action(self, action_name: str, handler: callable):
        self._handlers[action_name] = handler
        logging.info(f"[HERMES] Ação '{action_name}' registrada.")
    def observe(self, fn):
        self._observers.append(fn)
        return fn
    def _handle_raw_message(self, raw_msg):
        try:
            if isinstance(raw_msg, bytes): msg_str = raw_msg.decode("utf-8")
            elif isinstance(raw_msg, str): msg_str = raw_msg
            else: msg_str = str(raw_msg)
            parsed = json.loads(msg_str)
            if isinstance(parsed, list) and len(parsed) > 0:
                msg_str = parsed[0] if isinstance(parsed[0], str) else json.dumps(parsed[0])
                request = json.loads(msg_str)
            else: request = parsed
            msg_str = msg_str.strip('"').strip("'")
        except Exception as e:
            logging.error(f"[HERMES] Falha ao parsear mensagem JS: {e} | Raw: {raw_msg}")
            return
        req_id = request.get("id", "unknown")
        action = request.get("action")
        payload = request.get("payload", {})
        for ob in self._observers:
            try: ob(msg_str)
            except Exception as e: logging.error(f"[HERMES] Observador falhou: {e}")
        if action not in self._handlers:
            logging.warning(f"[HERMES] Ação desconhecida: {action}")
            self._send_response(req_id, "error", {"message": f"Ação desconhecida: {action}"})
            return
        try:
            res = self._handlers[action](payload)
            self._send_response(req_id, "success", res or {})
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            logging.error(f"[HERMES] Erro no handler '{action}': {tb}")
            self._send_response(req_id, "error", {"message": str(e)})
    def _send_response(self, req_id: str, sts: str, payload: dict):
        response = {"id": req_id, "status": sts, "payload": payload}
        json_str = json.dumps(response, ensure_ascii=False)
        safe_json = (json_str.replace("\\", "\\\\").replace("'", "\\'")
                     .replace("\n", "\\n").replace("\r", "\\r"))
        js_code = f"window.__dx_receive__('{safe_json}');"
        logging.info(f"[HERMES] -> PY->JS id={req_id} status={sts} len={len(js_code)}")
        try:
            self.window.eval_js(js_code)
            logging.debug(f"[HERMES] eval_js ok id={req_id}")
        except Exception as e: logging.error(f"[HERMES] eval_js FALHOU id={req_id}: {e}", exc_info=True)
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/native/dx_escape.c`
- **Complexity:** 12 | **Status:** stable_c_cpp
- **Functions:** dx_json_escape

```c
#include "dx_escape.h"
#include <string.h>
size_t dx_json_escape(const char* in, char* out, size_t out_cap) {
    size_t o = 0;
    if (!in || !out || out_cap == 0) return 0;
    for (const unsigned char* p = (const unsigned char*)in; *p; ++p) {
        const char* rep = NULL;
        switch ((char)*p) {
            case '\\': rep = "\\\\"; break;
            case '\'': rep = "\\'";  break;
            case '"':  rep = "\\\""; break;
            case '\n': rep = "\\n";  break;
            case '\r': rep = "\\r";  break;
            case '\t': rep = "\\t";  break;
            default: break;
        }
        if (rep) {
            size_t n = strlen(rep);
            if (o + n + 1 > out_cap) return 0;
            memcpy(out + o, rep, n);
            o += n;
        } else {
            if (o + 2 > out_cap) return 0;
            out[o++] = (char)*p;
        }
    }
    out[o] = '\0';
    return o;
}
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/native/dx_escape.h`
- **Complexity:** 1 | **Status:** stable_c_cpp

```c
#ifndef DX_ESCAPE_H
#define DX_ESCAPE_H
#include <stddef.h>
size_t dx_json_escape(const char* in, char* out, size_t out_cap);
#endif
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/native/dxgui_win.c`
- **Complexity:** 108 | **Status:** stable_c_cpp
- **Functions:** dxgui_set_ready_callback, texto, soft_draw_begin, dxgui_is_ready, dxgui_set_key_callback, dxtrace, SoftWndProc, dxgui_start_drag, dxgui_set_titlebar_style, _dx_verbose, dxgui_get_client_size, dxgui_present, dxgui_run_loop, dxgui_win_minimize, dxgui_invalidate, dxgui_create_window, dxgui_set_title, dxgui_eval_js, soft_restretch, dxgui_quit, soft_ensure_dib, dxgui_load_html, dxgui_request_repaint, dxgui_win_close, dxgui_set_click_callback, dxgui_set_msg_callback, soft_draw_end, dxgui_navigate, dxgui_fill_rect, dxgui_set_resize_callback, dxgui_set_drop_callback, dxgui_draw_text, SOTERIA_CATCH, dxgui_set_mouse_callback, dxgui_win_maximize, custom

```c
#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#define WEBVIEW_API __declspec(dllexport)
#ifndef WM_COPYGLOBALDATA
#define WM_COPYGLOBALDATA 0x0049
#endif
#ifndef MSGFLT_ALLOW
#define MSGFLT_ALLOW 1
#endif
#include "include/webview.h"
#include <windows.h>
#include <shellapi.h>
#include <string>
#include <functional>
#include <stdio.h>
#include <stdlib.h>
#define SOTERIA_BEGIN "@SOTERIA_BEGIN@\n"
#define SOTERIA_END   "@SOTERIA_END@\n"
#define TAG_LEVEL  "TAG_LEVEL: "
#define TAG_MOTIVO "TAG_MOTIVO: "
#define TAG_DETAIL "TAG_DETAIL: "
#define TAG_RASTRO "TAG_RASTRO_LOC: "
#define TAG_FRAME  "TAG_FRAME: "
#define DX_EXPORT extern "C" __declspec(dllexport)
typedef void (*dxgui_ready_cb)(void);
typedef void (*dxgui_click_cb)(int x, int y);
typedef void (*dxgui_msg_cb)(const char* msg);
static webview_t   g_wv        = nullptr;
static int         g_web_mode  = 0;
static dxgui_ready_cb g_ready_cb = nullptr;
static dxgui_msg_cb   g_msg_cb   = nullptr;
static dxgui_click_cb g_click_cb = nullptr;
static std::string g_pending_html;
static std::string g_pending_url;
#define SOTERIA_CATCH(tag, detail) \
    catch (const std::exception& e) { \
        fprintf(stderr, SOTERIA_BEGIN); \
        fprintf(stderr, TAG_LEVEL "FATAL\n"); \
        fprintf(stderr, TAG_MOTIVO "%s\n", tag); \
        fprintf(stderr, TAG_DETAIL "%s: %s\n", detail, e.what()); \
        fprintf(stderr, TAG_RASTRO "%s:%d\n", __FILE__, __LINE__); \
        fprintf(stderr, SOTERIA_END); \
        fflush(stderr); \
    } \
    catch (...) { \
        fprintf(stderr, SOTERIA_BEGIN); \
        fprintf(stderr, TAG_LEVEL "FATAL\n"); \
        fprintf(stderr, TAG_MOTIVO "%s\n", tag); \
        fprintf(stderr, TAG_DETAIL "Unknown exception in %s\n", detail); \
        fprintf(stderr, TAG_RASTRO "%s:%d\n", __FILE__, __LINE__); \
        fprintf(stderr, SOTERIA_END); \
        fflush(stderr); \
    }
typedef void (*dxgui_key_cb)(int vk, const char* utf8_text);
typedef void (*dxgui_resize_cb)(int w, int h);
typedef void (*dxgui_drop_cb)(const char* utf8_path);
static HWND  g_soft_hwnd  = nullptr;
static void* g_src_copy   = nullptr;   
static void*      g_dib_bits = nullptr;
static HBITMAP    g_dib_bmp  = nullptr;
static int        g_dib_w    = 0;
static int        g_dib_h    = 0;
static int   g_src_w = 0, g_src_h = 0;
static int   g_client_w = 0, g_client_h = 0;
static dxgui_key_cb    g_key_cb    = nullptr;
static dxgui_resize_cb g_resize_cb = nullptr;
static dxgui_drop_cb g_drop_cb = nullptr;
typedef void (*dxgui_mouse_cb)(int x, int y, int buttons);
static dxgui_mouse_cb g_mouse_cb = nullptr;
static int g_tracking = 0;
DX_EXPORT void dxgui_set_mouse_callback(dxgui_mouse_cb cb) {
    g_mouse_cb = cb; 
}
#define SOFT_RENDER_TIMER 999
#include <stdarg.h>
static FILE* g_trace_fp = NULL;
static int   g_trace_on = -1;
static DWORD g_t0 = 0;
static void dxtrace(const char* fmt, ...) {
    if (g_trace_on < 0) {
        g_trace_on = (getenv("DXGUI_TRACE") != NULL) ? 1 : 0;
        g_t0 = GetTickCount();
        if (g_trace_on) g_trace_fp = fopen("dxgui_trace.log", "w");
    }
    if (!g_trace_on || !g_trace_fp) return;
    fprintf(g_trace_fp, "[%6lu] ", (unsigned long)(GetTickCount() - g_t0));
    va_list ap;
    va_start(ap, fmt);
    vfprintf(g_trace_fp, fmt, ap);
    va_end(ap);
    fputc('\n', g_trace_fp);
    fflush(g_trace_fp);
}
static bool soft_ensure_dib(int w, int h);
static void soft_restretch(void);
static LRESULT CALLBACK SoftWndProc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    switch (msg) {
    case WM_LBUTTONDOWN:
        if (g_click_cb || g_mouse_cb) {
            int mx = LOWORD(lp), my = HIWORD(lp);
            SetCapture(hwnd);
            if (g_click_cb) g_click_cb(mx, my);
            if (g_mouse_cb) g_mouse_cb(mx, my, 1);
        }
        return 0;
    case WM_MOUSEMOVE:
        if (g_mouse_cb) {
            g_mouse_cb(LOWORD(lp), HIWORD(lp), (wp & MK_LBUTTON) ? 1 : 0);
        }
        if (!g_tracking) {
            TRACKMOUSEEVENT tme;
            tme.cbSize    = sizeof(tme);
            tme.dwFlags   = TME_LEAVE;
            tme.hwndTrack = hwnd;
            tme.dwHoverTime = 0;
            g_tracking = TrackMouseEvent(&tme) ? 1 : 0;
        }
        return 0;
    case WM_MOUSELEAVE:
        g_tracking = 0;
        if (g_mouse_cb) g_mouse_cb(-1, -1, 0);   
        return 0;
    case WM_LBUTTONUP:
        if (g_mouse_cb) {
            if (GetCapture() == hwnd) ReleaseCapture();
            g_mouse_cb(LOWORD(lp), HIWORD(lp), 0);
        }
        return 0;
    case WM_PAINT: {
        PAINTSTRUCT ps;
        HDC dc = BeginPaint(hwnd, &ps);
        if (g_dib_bmp) {
            HDC mem = CreateCompatibleDC(dc);
            HBITMAP old = (HBITMAP)SelectObject(mem, g_dib_bmp);
            BitBlt(dc, 0, 0, g_dib_w, g_dib_h, mem, 0, 0, SRCCOPY);
            SelectObject(mem, old);
            DeleteDC(mem);
        } else {
            RECT rc; GetClientRect(hwnd, &rc);
            FillRect(dc, &rc, (HBRUSH)GetStockObject(BLACK_BRUSH));
        }
        EndPaint(hwnd, &ps);
        return 0;
    }
    case WM_SIZE:
        g_client_w = LOWORD(lp); g_client_h = HIWORD(lp);
        dxtrace("WM_SIZE %d x %d", g_client_w, g_client_h);
        soft_restretch();
        InvalidateRect(hwnd, nullptr, FALSE);
        SetTimer(hwnd, SOFT_RENDER_TIMER, 120, nullptr);
        return 0;
    case WM_TIMER:
        if (wp == SOFT_RENDER_TIMER) {
            KillTimer(hwnd, SOFT_RENDER_TIMER);
            dxtrace("WM_TIMER fire -> resize_cb=%p", (void*)g_resize_cb);
            if (g_resize_cb) g_resize_cb(g_client_w, g_client_h);
        }
        return 0;
    case WM_CHAR: {
        if (g_key_cb) {
            wchar_t wc = (wchar_t)wp;
            char utf8[8] = {0};
            WideCharToMultiByte(CP_UTF8, 0, &wc, 1, utf8, 7, nullptr, nullptr);
            g_key_cb(0, utf8);
        }
        return 0;
    }
    case WM_KEYDOWN: {
        switch (wp) {
        case VK_BACK: case VK_RETURN: case VK_TAB: case VK_ESCAPE:
        case VK_UP: case VK_DOWN: case VK_LEFT: case VK_RIGHT:
        case VK_HOME: case VK_END: case VK_DELETE:
        case VK_F1: case VK_F4: case VK_F5:
            if (g_key_cb) g_key_cb((int)wp, "");
            return 0;
        }
        return 0;
    }
    case WM_DROPFILES: {
        HDROP hdrop = (HDROP)wp;
        dxtrace("WM_DROPFILES hdrop=%p cb=%p", (void*)wp, (void*)g_drop_cb);
        unsigned char* p = (unsigned char*)GlobalLock(hdrop);
        if (p && g_drop_cb) {
            DWORD off = *(DWORD*)p;
            BOOL wide = *(BOOL*)(p + 16);
            unsigned char* list = p + off;
            if (wide) {
                char utf8[1024] = {0};
                WideCharToMultiByte(CP_UTF8, 0, (wchar_t*)list, -1, utf8, 1023, nullptr, nullptr);
                dxtrace("drop path: %s", utf8);
                g_drop_cb(utf8);
            } else {
                dxtrace("drop path(ansi): %s", list);
                g_drop_cb((const char*)list);
            }
        }
        if (p) GlobalUnlock(hdrop);
        return 0;
    }
    case WM_APP + 1:   
        if (g_resize_cb) g_resize_cb(g_client_w, g_client_h);
        return 0;
    case WM_CLOSE:  dxtrace("WM_CLOSE"); DestroyWindow(hwnd); return 0;
    case WM_DESTROY: dxtrace("WM_DESTROY"); PostQuitMessage(0); return 0;
    }
    return DefWindowProcW(hwnd, msg, wp, lp);
}
DX_EXPORT void* dxgui_create_window(const char* title, int width, int height, int web_mode) {
    g_web_mode = web_mode;
    if (web_mode == 1) {
        try {
            g_wv = webview_create(0, nullptr);
            if (!g_wv) {
                fprintf(stderr, SOTERIA_BEGIN);
                fprintf(stderr, TAG_LEVEL "FATAL\n");
                fprintf(stderr, TAG_MOTIVO "WEBVIEW_CREATE_FAILED\n");
                fprintf(stderr, TAG_DETAIL "webview_create returned null\n");
                fprintf(stderr, SOTERIA_END);
                return nullptr;
            }
            webview_set_title(g_wv, title);
            webview_set_size(g_wv, width, height, WEBVIEW_HINT_NONE);
            webview_bind(g_wv, "__dx_send__", [](const char* seq, const char* req, void* arg) {
                try {
                    dxgui_msg_cb cb = (dxgui_msg_cb)arg;
                    if (cb) cb(req);
                } SOTERIA_CATCH("JS_CALLBACK_CRASH", "__dx_send__ callback")
            }, (void*)g_msg_cb);
            webview_navigate(g_wv, "about:blank");
            return (void*)g_wv;
        } SOTERIA_CATCH("WINDOW_CREATE_CRASH", "dxgui_create_window")
    } else if (web_mode == 2) {
        HINSTANCE hInst = GetModuleHandle(nullptr);
        WNDCLASSW wc = {};
        wc.lpfnWndProc   = SoftWndProc;
        wc.hInstance     = hInst;
        wc.hCursor       = LoadCursor(nullptr, IDC_ARROW);
        wc.lpszClassName = L"DXGUI_Soft";
        RegisterClassW(&wc);
        wchar_t wtitle[256] = {};
        MultiByteToWideChar(CP_UTF8, 0, title, -1, wtitle, 256);
        RECT rc = { 0, 0, width, height };
        AdjustWindowRect(&rc, WS_OVERLAPPEDWINDOW, FALSE);   
        HWND hwnd = CreateWindowExW(WS_EX_ACCEPTFILES, L"DXGUI_Soft", wtitle, WS_OVERLAPPEDWINDOW,
            CW_USEDEFAULT, CW_USEDEFAULT, rc.right - rc.left, rc.bottom - rc.top,
            nullptr, nullptr, hInst, nullptr);
        if (!hwnd) return nullptr;
        RECT cr; GetClientRect(hwnd, &cr);
        g_client_w = cr.right - cr.left; g_client_h = cr.bottom - cr.top;
        g_soft_hwnd = hwnd;
        dxtrace("create soft hwnd=%p client=%dx%d", (void*)hwnd, g_client_w, g_client_h);
        SetWindowLongPtrW(g_soft_hwnd, GWL_EXSTYLE,
                          GetWindowLongPtrW(g_soft_hwnd, GWL_EXSTYLE) | WS_EX_ACCEPTFILES);
        ChangeWindowMessageFilterEx(g_soft_hwnd, WM_DROPFILES, MSGFLT_ALLOW, NULL);
        ChangeWindowMessageFilterEx(g_soft_hwnd, WM_COPYGLOBALDATA, MSGFLT_ALLOW, NULL);
        ShowWindow(hwnd, SW_SHOW);
        UpdateWindow(hwnd);
        return (void*)hwnd;
    } else {
        HINSTANCE hInst = GetModuleHandle(nullptr);
        WNDCLASSW wc = {};
        wc.lpfnWndProc = DefWindowProcW;
        wc.hInstance = hInst;
        wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
        wc.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
        wc.lpszClassName = L"DXGUI_Native";
        RegisterClassW(&wc);
        wchar_t wtitle[256] = {};
        MultiByteToWideChar(CP_UTF8, 0, title, -1, wtitle, 256);
        HWND hwnd = CreateWindowExW(
            0, L"DXGUI_Native", wtitle,
            WS_OVERLAPPEDWINDOW,
            CW_USEDEFAULT, CW_USEDEFAULT, width, height,
            nullptr, nullptr, hInst, nullptr
        );
        if (!hwnd) return nullptr;
        ShowWindow(hwnd, SW_SHOW);
        UpdateWindow(hwnd);
        return (void*)hwnd;
    }
    return nullptr;
}
DX_EXPORT void dxgui_set_key_callback(dxgui_key_cb cb) { g_key_cb = cb; }
DX_EXPORT void dxgui_set_resize_callback(dxgui_resize_cb cb) { g_resize_cb = cb; }
typedef void (*dxgui_drop_cb)(const char* utf8_path);
DX_EXPORT void dxgui_set_drop_callback(dxgui_drop_cb cb) { g_drop_cb = cb; }
DX_EXPORT void dxgui_request_repaint(void) {
    if (g_soft_hwnd) PostMessageW(g_soft_hwnd, WM_APP + 1, 0, 0);
}
DX_EXPORT void dxgui_set_titlebar_style(int dark, unsigned int border_bgr, unsigned int caption_bgr) {
    if (!g_soft_hwnd) return;
    HMODULE hDwm = LoadLibraryW(L"dwmapi.dll");   
    if (!hDwm) return;
    typedef HRESULT (WINAPI *PFN_DwmSetAttr)(HWND, DWORD, LPCVOID, DWORD);
    PFN_DwmSetAttr pSet = (PFN_DwmSetAttr)GetProcAddress(hDwm, "DwmSetWindowAttribute");
    if (pSet) {
        BOOL dv = dark ? 1 : 0;
        pSet(g_soft_hwnd, 20, &dv, sizeof(dv));     
        COLORREF bc = (COLORREF)border_bgr;          
        COLORREF cc = (COLORREF)caption_bgr;         
        pSet(g_soft_hwnd, 34, &bc, sizeof(bc));
        pSet(g_soft_hwnd, 36, &cc, sizeof(cc));
    }
    FreeLibrary(hDwm);
}
DX_EXPORT void dxgui_set_frameless(int on) {
    if (!g_soft_hwnd) return;
    LONG_PTR st = GetWindowLongPtrW(g_soft_hwnd, GWL_STYLE);
    if (on) st &= ~(WS_CAPTION | WS_SYSMENU);   
    else    st |=  (WS_CAPTION | WS_SYSMENU);
    SetWindowLongPtrW(g_soft_hwnd, GWL_STYLE, st);
    SetWindowPos(g_soft_hwnd, nullptr, 0, 0, 0, 0,
                 SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED);
    RECT rc; GetClientRect(g_soft_hwnd, &rc);
    g_client_w = rc.right - rc.left; g_client_h = rc.bottom - rc.top;
    soft_restretch();
    InvalidateRect(g_soft_hwnd, nullptr, FALSE);
}
DX_EXPORT void dxgui_win_minimize(void) {
    if (g_soft_hwnd) ShowWindow(g_soft_hwnd, SW_MINIMIZE);
}
DX_EXPORT void dxgui_win_maximize(void) {
    if (!g_soft_hwnd) return;
    if (IsZoomed(g_soft_hwnd)) ShowWindow(g_soft_hwnd, SW_RESTORE);
    else ShowWindow(g_soft_hwnd, SW_MAXIMIZE);
}
DX_EXPORT void dxgui_win_close(void) {
    if (g_soft_hwnd) PostMessageW(g_soft_hwnd, WM_CLOSE, 0, 0);
}
DX_EXPORT void dxgui_start_drag(void) {
    if (!g_soft_hwnd) return;
    ReleaseCapture();
    SendMessageW(g_soft_hwnd, WM_NCLBUTTONDOWN, HTCAPTION, 0);
}
DX_EXPORT void dxgui_set_title(const char* utf8) {
    if (!g_soft_hwnd) return;
    wchar_t wtitle[512] = {};
    MultiByteToWideChar(CP_UTF8, 0, utf8, -1, wtitle, 511);
    SetWindowTextW(g_soft_hwnd, wtitle);
}
static bool soft_ensure_dib(int w, int h) {
    if (g_dib_bmp && g_dib_w == w && g_dib_h == h) return true;
    if (g_dib_bmp) { DeleteObject(g_dib_bmp); g_dib_bmp = nullptr; g_dib_bits = nullptr; }
    BITMAPINFO bi = {};
    bi.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    bi.bmiHeader.biWidth = w; bi.bmiHeader.biHeight = -h;
    bi.bmiHeader.biPlanes = 1; bi.bmiHeader.biBitCount = 32;
    bi.bmiHeader.biCompression = BI_RGB;
    g_dib_bmp = CreateDIBSection(nullptr, &bi, DIB_RGB_COLORS, &g_dib_bits, nullptr, 0);
    g_dib_w = w; g_dib_h = h;
    return g_dib_bmp != nullptr;
}
static void soft_restretch(void) {
    if (!g_src_copy || g_src_w <= 0 || g_src_h <= 0) return;
    int cw = g_client_w > 0 ? g_client_w : g_src_w;
    int ch = g_client_h > 0 ? g_client_h : g_src_h;
    if (!soft_ensure_dib(cw, ch)) return;
    BITMAPINFO bmi = {};
    bmi.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    bmi.bmiHeader.biWidth = g_src_w; bmi.bmiHeader.biHeight = -g_src_h;
    bmi.bmiHeader.biPlanes = 1; bmi.bmiHeader.biBitCount = 32;
    bmi.bmiHeader.biCompression = BI_RGB;
    HDC mem = CreateCompatibleDC(NULL);
    HBITMAP old = (HBITMAP)SelectObject(mem, g_dib_bmp);
    SetStretchBltMode(mem, HALFTONE);
    SetBrushOrgEx(mem, 0, 0, nullptr);
    StretchDIBits(mem, 0, 0, cw, ch, 0, 0, g_src_w, g_src_h,
                  g_src_copy, &bmi, DIB_RGB_COLORS, SRCCOPY);
    SelectObject(mem, old);
    DeleteDC(mem);
}
static HDC soft_draw_begin(HBITMAP* old_bmp) {
    HDC mem = CreateCompatibleDC(NULL);
    *old_bmp = (HBITMAP)SelectObject(mem, g_dib_bmp);
    return mem;
}
static void soft_draw_end(HDC mem, HBITMAP old_bmp) {
    SelectObject(mem, old_bmp);
    DeleteDC(mem);
    if (g_soft_hwnd) InvalidateRect(g_soft_hwnd, nullptr, FALSE);
}
DX_EXPORT int dxgui_present(const void* bgra, int w, int h) {
    if (!bgra || w <= 0 || h <= 0) return 0;
    size_t need = (size_t)w * h * 4;
    free(g_src_copy);
    g_src_copy = malloc(need);
    if (!g_src_copy) { g_src_w = g_src_h = 0; return 0; }
    memcpy(g_src_copy, bgra, need);
    dxtrace("present %dx%d", w, h);
    g_src_w = w; g_src_h = h;
    soft_restretch();
    if (g_soft_hwnd) InvalidateRect(g_soft_hwnd, nullptr, FALSE);
    return 1;
}
DX_EXPORT void dxgui_invalidate(void) {
    if (g_soft_hwnd) InvalidateRect(g_soft_hwnd, nullptr, FALSE);
}
DX_EXPORT void dxgui_get_client_size(int* w, int* h) {
    if (w) *w = g_client_w;
    if (h) *h = g_client_h;
}
DX_EXPORT void dxgui_quit(void) {
    dxtrace("dxgui_quit chamado");
    if (g_soft_hwnd) DestroyWindow(g_soft_hwnd);
    PostQuitMessage(0);
}
DX_EXPORT void dxgui_set_ready_callback(dxgui_ready_cb cb) { g_ready_cb = cb; }
DX_EXPORT void dxgui_set_click_callback(dxgui_click_cb cb) { g_click_cb = cb; }
DX_EXPORT void dxgui_set_msg_callback(dxgui_msg_cb cb) {
    g_msg_cb = cb;
    if (g_web_mode && g_wv && cb) {
        try {
            webview_unbind(g_wv, "__dx_send__");
            webview_bind(g_wv, "__dx_send__", [](const char* seq, const char* req, void* arg) {
                try {
                    dxgui_msg_cb callback = (dxgui_msg_cb)arg;
                    if (callback) callback(req);
                } SOTERIA_CATCH("MSG_CALLBACK_REBIND_CRASH", "dxgui_set_msg_callback")
            }, (void*)g_msg_cb);
        } SOTERIA_CATCH("MSG_BIND_CRASH", "dxgui_set_msg_callback")
    }
}
DX_EXPORT void dxgui_navigate(void* handle, const char* url) {
    if (!g_wv || !url) return;
    try {
        std::string url_copy(url);
        webview_dispatch(g_wv, [](webview_t wv, void* arg) {
            try {
                std::string* s = (std::string*)arg;
                webview_navigate(wv, s->c_str());
                delete s;
            } SOTERIA_CATCH("NAVIGATE_DISPATCH_CRASH", "dxgui_navigate dispatch")
        }, new std::string(url_copy));
    } SOTERIA_CATCH("NAVIGATE_CRASH", "dxgui_navigate")
}
DX_EXPORT void dxgui_load_html(void* handle, const char* html) {
    if (!g_wv || !html) return;
    try {
        std::string html_copy(html);
        webview_dispatch(g_wv, [](webview_t wv, void* arg) {
            try {
                std::string* s = (std::string*)arg;
                webview_set_html(wv, s->c_str());
                delete s;
            } SOTERIA_CATCH("LOAD_HTML_DISPATCH_CRASH", "dxgui_load_html dispatch")
        }, new std::string(html_copy));
    } SOTERIA_CATCH("LOAD_HTML_CRASH", "dxgui_load_html")
}
DX_EXPORT void dxgui_eval_js(void* handle, const char* js) {
    if (!g_wv || !js) return;
    std::string wrapped_js =
        std::string("(function() { ") +
        "try { " +
        "if (document.readyState === 'loading') { " +
        "  document.addEventListener('DOMContentLoaded', function() { " +
        "    try { " + std::string(js) + " } catch(e) { console.error('[DXGUI Eval Error]:', e); } " +
        "  }); " +
        "} else { " +
        "  try { " + std::string(js) + " } catch(e) { console.error('[DXGUI Eval Error]:', e); } " +
        "} " +
        "} catch(e) { console.error('[DXGUI Wrapper Error]:', e); } " +
        "})();";
    std::string* js_copy = new std::string(wrapped_js);
    webview_dispatch(g_wv, [](webview_t wv, void* arg) {
        std::string* script = static_cast<std::string*>(arg);
        int result = webview_eval(wv, script->c_str());
        if (result != 0) {
            fprintf(stderr, SOTERIA_BEGIN);
            fprintf(stderr, TAG_LEVEL "ERROR\n");
            fprintf(stderr, TAG_MOTIVO "WEBVIEW_EVAL_FAILED\n");
            fprintf(stderr, TAG_DETAIL "webview_eval returned error code %d\n", result);
            fprintf(stderr, SOTERIA_END);
            fflush(stderr);
        }
        delete script;
    }, js_copy);
}
DX_EXPORT int dxgui_is_ready(void) {
    return (g_wv != nullptr) ? 1 : 0;
}
static int _dx_verbose(void) {
    static int v = -1;
    if (v < 0) v = (getenv("DXGUI_VERBOSE") != NULL) ? 1 : 0;
    return v;
}
DX_EXPORT void dxgui_run_loop(void) {
    dxtrace("run_loop start mode=%d wv=%p", g_web_mode, (void*)g_wv);
    if (g_web_mode == 1 && g_wv) {
        try {
            if (g_ready_cb) g_ready_cb();
            if (_dx_verbose()) {
                fprintf(stdout, SOTERIA_BEGIN);
                fprintf(stdout, TAG_LEVEL "INFO\n");
                fprintf(stdout, TAG_MOTIVO "RUN_LOOP_START\n");
                fprintf(stdout, TAG_DETAIL "About to call webview_run\n");
                fprintf(stdout, SOTERIA_END);
                fflush(stdout);
            }
            webview_run(g_wv);
            if (_dx_verbose()) {
                fprintf(stdout, SOTERIA_BEGIN);
                fprintf(stdout, TAG_LEVEL "INFO\n");
                fprintf(stdout, TAG_MOTIVO "RUN_LOOP_DONE\n");
                fprintf(stdout, TAG_DETAIL "webview_run finished\n");
                fprintf(stdout, SOTERIA_END);
                fflush(stdout);
            }
        } SOTERIA_CATCH("RUN_LOOP_CRASH", "dxgui_run_loop")
    } else {
        MSG msg;
        msg.message = 0;
        MSG peek;
        if (PeekMessageW(&peek, NULL, WM_QUIT, WM_QUIT, PM_REMOVE)) {
            dxtrace("STRAY WM_QUIT no boot -> drenado (wparam=%ld)", (long)peek.wParam);
        }
        dxtrace("run_loop ENTER");
        BOOL ok;
        while ((ok = GetMessage(&msg, NULL, 0, 0)) > 0) {
            TranslateMessage(&msg);
            DispatchMessage(&msg);
        }
        dxtrace("run_loop EXIT ok=%ld last_msg=0x%04X wparam=%ld gle=%lu",
                (long)ok, (unsigned)msg.message, (long)msg.wParam,
                (unsigned long)GetLastError());
    }
}
DX_EXPORT void dxgui_fill_rect(int x, int y, int w, int h, unsigned int color) {
    if (!g_dib_bmp || w <= 0 || h <= 0) return;
    HBITMAP old;
    HDC mem = soft_draw_begin(&old);
    HBRUSH br = CreateSolidBrush((COLORREF)color);
    RECT rc = { x, y, x + w, y + h };
    FillRect(mem, &rc, br);
    DeleteObject(br);
    soft_draw_end(mem, old);
}
DX_EXPORT int dxgui_draw_text(const char* utf8, int x, int y,
                              unsigned int color, int px, int spacing) {
    if (!g_dib_bmp || !utf8 || !*utf8) return x;
    int wlen = MultiByteToWideChar(CP_UTF8, 0, utf8, -1, nullptr, 0);
    if (wlen <= 1) return x;
    wchar_t* wbuf = (wchar_t*)malloc((size_t)wlen * sizeof(wchar_t));
    if (!wbuf) return x;
    MultiByteToWideChar(CP_UTF8, 0, utf8, -1, wbuf, wlen);
    wlen--;  
    HBITMAP old;
    HDC mem = soft_draw_begin(&old);
    HFONT hFont = CreateFontW(
        -px, 0, 0, 0,
        FW_NORMAL,
        FALSE, FALSE, FALSE,
        DEFAULT_CHARSET,
        OUT_DEFAULT_PRECIS,
        CLIP_DEFAULT_PRECIS,
        CLEARTYPE_QUALITY,  
        DEFAULT_PITCH | FF_SWISS,
        L"Segoe UI"
    );
    HFONT oldFont = (HFONT)SelectObject(mem, hFont);
    SetTextColor(mem, (COLORREF)color);
    SetBkMode(mem, TRANSPARENT);
    SetTextCharacterExtra(mem, spacing);
    TextOutW(mem, x, y, wbuf, wlen);
    SIZE sz = {};
    GetTextExtentPoint32W(mem, wbuf, wlen, &sz);
    SelectObject(mem, oldFont);
    DeleteObject(hFont);
    soft_draw_end(mem, old);
    free(wbuf);
    return (int)sz.cx;
}
DX_EXPORT int dxgui_measure_text(const char* utf8, int size, int spacing) {
    if (!utf8 || size <= 0) return 0;
    int wlen = MultiByteToWideChar(CP_UTF8, 0, utf8, -1, NULL, 0);
    if (wlen <= 1) return 0;
    wchar_t* ws = (wchar_t*)malloc(sizeof(wchar_t) * wlen);
    if (!ws) return 0;
    MultiByteToWideChar(CP_UTF8, 0, utf8, -1, ws, wlen);
    int count = wlen - 1; 
    HDC hdc = GetDC(NULL);
    if (!hdc) {
        free(ws);
        return count * (size / 2);
    }
    HFONT font = CreateFontW(
        -size,
        0,
        0,
        0,
        FW_NORMAL,
        FALSE,
        FALSE,
        FALSE,
        DEFAULT_CHARSET,
        OUT_DEFAULT_PRECIS,
        CLIP_DEFAULT_PRECIS,
        CLEARTYPE_QUALITY,
        DEFAULT_PITCH | FF_DONTCARE,
        L"Segoe UI"
    );
    if (!font) {
        ReleaseDC(NULL, hdc);
        free(ws);
        return count * (size / 2);
    }
    HFONT old = (HFONT)SelectObject(hdc, font);
    SIZE sz = {0, 0};
    if (count > 0) {
        GetTextExtentPoint32W(hdc, ws, count, &sz);
    }
    SelectObject(hdc, old);
    DeleteObject(font);
    ReleaseDC(NULL, hdc);
    free(ws);
    int extra = 0;
    if (count > 1) {
        extra = spacing * (count - 1);
    }
    return sz.cx + extra;
}
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/native/dxgui_x11.c`
- **Complexity:** 1 | **Status:** stable_c_cpp

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/native/include/webview.h`
- **Complexity:** 2 | **Status:** stable_c_cpp

```c
#ifndef WEBVIEW_ROOT_H
#define WEBVIEW_ROOT_H
#include "webview/webview.h"
#endif 
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/app.py`
- **Complexity:** 0 | **Status:** stable

```python
# -*- coding: utf-8 -*-
from .notes_app import run_notes_gui as run_softclub  
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/bg_gen.py`
- **Complexity:** 23 | **Status:** stable
- **Functions:** _clamp, _lerp3, _noise_grid, _value_noise, render_background, save_png, _mix, chunk
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import struct
import zlib
from pathlib import Path
_BAYER = (
    ( 0, 32,  8, 40,  2, 34, 10, 42), (48, 16, 56, 24, 50, 18, 58, 26),
    (12, 44,  4, 36, 14, 46,  6, 38), (60, 28, 52, 20, 62, 30, 54, 22),
    ( 3, 35, 11, 43,  1, 33,  9, 41), (51, 19, 59, 27, 49, 17, 57, 25),
    (15, 47,  7, 39, 13, 45,  5, 37), (63, 31, 55, 23, 61, 29, 53, 21),
)
_BAYER_ROW = tuple(tuple((v / 63.0 - 0.5) * 4.0 for v in row) for row in _BAYER)  
def _clamp(v): return 0 if v < 0 else (255 if v > 255 else int(v))
def _lerp3(c1, c2, t):
    return (c1[0] + (c2[0] - c1[0]) * t,
            c1[1] + (c2[1] - c1[1]) * t,
            c1[2] + (c2[2] - c1[2]) * t)
def _noise_grid(seed, gw, gh):
    grid = []
    for y in range(gh):
        row = []
        for x in range(gw):
            h = (x * 73856093) ^ (y * 19349663) ^ (seed * 668265263)
            h = (h ^ (h >> 13)) * 1274126177
            row.append(((h ^ (h >> 16)) & 0xFFFF) / 65535.0)
        grid.append(row)
    return grid
def _value_noise(grid, x, y, cell):
    gw, gh = len(grid[0]), len(grid)
    gx, gy = x / cell, y / cell
    x0, y0 = int(gx) % gw, int(gy) % gh
    fx, fy = gx - int(gx), gy - int(gy)
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    r0, r1 = grid[y0], grid[(y0 + 1) % gh]
    a = r0[x0] + (r0[(x0 + 1) % gw] - r0[x0]) * fx
    b = r1[x0] + (r1[(x0 + 1) % gw] - r1[x0]) * fx
    return a + (b - a) * fy
def render_background(theme, width=800, height=600, seed=7, bgra=False):
    sw, sh = max(8, width // 4), max(8, height // 4)
    top, bottom, hz = theme.top, theme.bottom, theme.haze
    spill_on = bool(theme.tubes)
    g1 = _noise_grid(seed, 24, 18)
    g2 = _noise_grid(seed + 1, 64, 48)
    small = bytearray(sw * sh * 3)
    si = 0
    for sy in range(sh):
        ty0 = sy / (sh - 1)
        spill = 0.10 * ty0 if spill_on else 0.0
        for sx in range(sw):
            t = ty0 + (sx / (sw - 1) - 0.5) * 0.04
            t = 0.0 if t < 0 else (1.0 if t > 1 else t)
            r, g, b = _lerp3(top, bottom, t)
            xf, yf = sx * 4, sy * 4
            n = 0.65 * _value_noise(g1, xf, yf, 96) + 0.35 * _value_noise(g2, xf, yf, 32)
            ha = 0.06 * n
            r += (hz[0] - r) * ha; g += (hz[1] - g) * ha; b += (hz[2] - b) * ha
            if spill > 0.0:
                ac = theme.accent
                r += (ac[0] - r) * spill; g += (ac[1] - g) * spill; b += (ac[2] - b) * spill
            small[si] = _clamp(r); small[si + 1] = _clamp(g); small[si + 2] = _clamp(b)
            si += 3
    stride = 4 if bgra else 3
    buf = bytearray(width * height * stride)
    colmap = tuple((x * sw) // width for x in range(width))
    rowmap = tuple((y * sh) // height for y in range(height))
    bi = 0
    for y in range(height):
        srow = rowmap[y] * sw * 3
        brow = _BAYER_ROW[y & 7]
        for x in range(width):
            s = srow + colmap[x] * 3
            d = brow[x & 7]
            r = _clamp(small[s] + d)
            g = _clamp(small[s + 1] + d)
            b = _clamp(small[s + 2] + d)
            if bgra: buf[bi] = b; buf[bi + 1] = g; buf[bi + 2] = r; buf[bi + 3] = 255
            else: buf[bi] = r; buf[bi + 1] = g; buf[bi + 2] = b
            bi += stride
    def _mix(j, target, k):
        if bgra: B, G, R = buf[j], buf[j + 1], buf[j + 2]
        else: R, G, B = buf[j], buf[j + 1], buf[j + 2]
        R = _clamp(R + (target[0] - R) * k)
        G = _clamp(G + (target[1] - G) * k)
        B = _clamp(B + (target[2] - B) * k)
        if bgra: buf[j], buf[j + 1], buf[j + 2] = B, G, R
        else: buf[j], buf[j + 1], buf[j + 2] = R, G, B
    hy = int(height * 0.58)
    hl, hd = theme.horizon_light, theme.horizon_dark
    for y in (hy, hy + 1):
        base = y * width * stride
        for x in range(width): _mix(base + x * stride, hl, 0.55)
    for y in range(hy + 2, min(height, hy + 6)):
        base = y * width * stride
        for x in range(width): _mix(base + x * stride, hd, 0.10)
    if theme.tubes:
        a2 = theme.accent2
        for y in range(height):
            ty = y / (height - 1)
            tf = 0.0
            for tfy in (0.86, 0.93):
                dy = abs(ty - tfy)
                if dy <= 0.004: tf = max(tf, 0.30)
                elif dy < 0.03: tf = max(tf, 0.12 * (1 - dy / 0.03))
            if tf <= 0.0: continue
            base = y * width * stride
            for x in range(width): _mix(base + x * stride, a2, tf)
    for i in range(0, width * height, 13):
        h = (i * 2654435761) ^ (seed * 40503)
        if (h & 0xFF) < 32:
            j = i * stride
            s = 3 if (h & 0x100) else -3
            buf[j] = _clamp(buf[j] + s)
            buf[j + 1] = _clamp(buf[j + 1] + s)
            buf[j + 2] = _clamp(buf[j + 2] + s)
    return bytes(buf)
def save_png(path, buf, width, height):
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b''.join(b'\x00' + buf[y * width * 3:(y + 1) * width * 3] for y in range(height))
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    Path(path).write_bytes(png)
```

### ⚡ [Hades] `doxoade/tools/benzaiten_gui/softclub/bg_image.py`
- **Complexity:** 106 | **Status:** stable
- **Functions:** _ensure_pump, render_full, _log_pump, _log, _logp, set_prefs_bg, wanted_bg_path, custom_active, set_repaint_fn, set_bg_path, note_presented, fade_to_path, _fade_job, _decode_png, _thumb_via_pillow_frames, _thumb_via_powershell, _thumb_via_wic, _area_downscale, _box_blur3, _extract_palette, _ramp_for, _recolor_rgb, _small_to_bgra, _nearest_rgb, _cache_dir, _base_name, get_processed, get_image_palette, _pp_sequence, _ensure_animator, _cl255, _recolor_v18, _render_one, _best_frame, _ensure_staircase, process_async, loop, job
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import json
import os
import struct
import subprocess
import sys
import threading
import time
import zlib
import hashlib
import collections
from pathlib import Path
try:
    from PIL import Image
    HAS_PILLOW = True
except ImportError: HAS_PILLOW = False
try:
    import numpy as _np
    HAS_NUMPY = True
except ImportError: HAS_NUMPY = False
_FRAME_W, _FRAME_H = 480, 270
QUAL = {'low': (240, 135), 'full': (480, 270)}
_MAX_FRAMES = 24
_PROC = None
_SRC_SIG = None
_FULL_CACHE = {}
_RECOLOR_CACHE = {}          
_FRAME_HASH = {}          
_DONE_VARIANTS = set()    
_PENDING = set()          
_FAILED = set()
_LOCK = threading.Lock()
_PROC_LOCK = threading.Lock()
_PS_LOCK = threading.Lock()
_REPAINT = None
_ANIM = None
_frame_idx = 0
_LOG_Q = collections.deque()
_LOG_ON = os.environ.get('SOFTCLUB_DEBUG') == '1'
_LOG_STARTED = False
def _ensure_pump():
    global _LOG_STARTED
    if not _LOG_STARTED:
        _LOG_STARTED = True
        threading.Thread(target=_log_pump, daemon=True).start()
def render_full(W, H, variant='day'):
    fb = _FADE_BUF.get('buf')
    if fb is not None and fb[1] == W and fb[2] == H:
        _LAST_PRESENTED = (fb[0], W, H)
        return (fb[0], W, H)
    proc = get_processed()
    if not proc: return None
    sig = _SRC_SIG
    n = len(proc[2])
    if n > 1: _ensure_animator()
    seq = _pp_sequence(n)
    fi = seq[_frame_idx % len(seq)]
    res = _best_frame(sig, variant, fi)
    if res:
        b, (bw, bh) = res
        _LAST_PRESENTED = (b, bw, bh)
        return (b, bw, bh)
    _ensure_staircase(sig, variant)
    return None
def _log_pump():
    while True:
        time.sleep(0.25)
        if _LOG_Q:
            lines = []
            while _LOG_Q:
                try: lines.append(_LOG_Q.popleft())
                except IndexError: break
            if lines:
                sys.stderr.write("\n".join(lines) + "\n")
                sys.stderr.flush()
def _log(msg):
    global _LOG_STARTED
    if not _LOG_ON: return
    _LOG_Q.append(f"[BG_IMAGE] {msg}")
    if not _LOG_STARTED:
        _LOG_STARTED = True
        threading.Thread(target=_log_pump, daemon=True).start()
def _logp(msg):
    _LOG_Q.append(f"[BG_IMAGE] {msg}")
    _ensure_pump()
_PREFS_BG = None
def set_prefs_bg(path):
    global _PREFS_BG
    if not path:
        _PREFS_BG = None
        return False
    p = Path(str(path)).expanduser()
    if p.suffix.lower() in _OK_EXT and p.exists():
        _PREFS_BG = str(p)
        return True
    _PREFS_BG = None  
    return False
def wanted_bg_path():
    if _OVERRIDE: return _OVERRIDE
    v = (os.environ.get('SOFTCLUB_BG', '') or '').strip()
    v = v.strip('"').strip("'").strip()
    if v: return v
    return _PREFS_BG
_OVERRIDE = None
def custom_active(): return wanted_bg_path() is not None
def set_repaint_fn(fn):
    global _REPAINT
    _REPAINT = fn
def set_bg_path(path):
    global _OVERRIDE, _PROC, _SRC_SIG, _frame_idx
    p = Path(str(path)).expanduser()
    if p.suffix.lower() not in _OK_EXT or not p.exists(): return False
    _OVERRIDE = str(p)
    _PROC = None
    _SRC_SIG = None
    _frame_idx = 0
    _FULL_CACHE.clear()
    _FRAME_HASH.clear()
    _DONE_VARIANTS.clear()
    _FAILED.clear()
    with _LOCK: _PENDING.clear()
    _log(f'bg override: {p.name}')
    return True
_OK_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'}
_LAST_PRESENTED = None
_FADE_BUF = {'buf': None}
_FADE_GEN = {'g': 0}
def note_presented(bgra, w, h):
    global _LAST_PRESENTED
    _LAST_PRESENTED = (bgra, w, h)
def fade_to_path(path, W, H, variant='night', steps=12, secs=0.6):
    if not set_bg_path(path): return False
    threading.Thread(target=_fade_job, args=(W, H, variant, steps, secs),
                     daemon=True).start()
    return True
def _fade_job(W, H, variant, steps, secs):
    _FADE_GEN['g'] += 1
    gen = _FADE_GEN['g']
    old = _LAST_PRESENTED
    proc = get_processed()
    if not proc: return
    sig = _SRC_SIG
    _render_one(proc, sig, variant, 0, 'low')
    _render_one(proc, sig, variant, 0, 'full')
    new = (_FULL_CACHE.get((sig, variant, 'full', 0))
           or _FULL_CACHE.get((sig, variant, 'low', 0)))
    if (old is None or new is None or old[1] != W or old[2] != H
            or len(old[0]) != len(new) or not HAS_NUMPY):
        _FADE_BUF['buf'] = None
        if _REPAINT: _REPAINT()
        return
    a = _np.frombuffer(old[0], dtype=_np.uint16)
    b = _np.frombuffer(new, dtype=_np.uint16)
    for s in range(1, steps + 1):
        if _FADE_GEN['g'] != gen: return
        t = (s * 256) // steps
        m = ((a * (256 - t)) + (b * t)) >> 8
        _FADE_BUF['buf'] = (m.clip(0, 255).astype(_np.uint8).tobytes(), W, H)
        if _REPAINT: _REPAINT()
        time.sleep(secs / steps)
    _FADE_BUF['buf'] = None
    if _REPAINT: _REPAINT()
def _decode_png(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n': raise ValueError('não é PNG')
    pos, w, h, color, idat = 8, 0, 0, 0, bytearray()
    while pos + 8 <= len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        if ctype == b'IHDR':
            w, h, depth, color, _, _, inter = struct.unpack('>IIBBBBB', chunk)
            if depth != 8 or inter != 0 or color not in (2, 6): raise ValueError('PNG não suportado')
        elif ctype == b'IDAT': idat += chunk
        elif ctype == b'IEND': break
        pos += 12 + ln
    ch = 3 if color == 2 else 4
    stride = w * ch
    raw = zlib.decompress(bytes(idat))
    px = bytearray(w * h * ch)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]; p += 1
        line = bytearray(raw[p:p + stride]); p += stride
        if f == 1:
            for i in range(ch, stride): line[i] = (line[i] + line[i - ch]) & 255
        elif f == 2:
            for i in range(stride): line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                b = prev[i]
                c = prev[i - ch] if i >= ch else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        px[y * stride:(y + 1) * stride] = line
        prev = line
    return w, h, ch, bytes(px)
def _thumb_via_pillow_frames(p, tw, th):
    im = Image.open(p)
    n = getattr(im, 'n_frames', 1)
    if n > 1:
        want = min(n, _MAX_FRAMES)
        idxs = sorted(set(int(i * n / want) for i in range(want)))
    else: idxs = [0]
    smalls, delays = [], []
    for i in idxs:
        try: im.seek(i)
        except EOFError: break
        fr = im.convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        smalls.append(bytes(fr.tobytes()))
        d = im.info.get('duration') or 100
        delays.append(max(40, min(500, int(d))))
    return smalls, delays
def _thumb_via_powershell(src, out_png, tw, th):
    ps = ("Add-Type -AssemblyName System.Drawing;"
          f"$s = [System.Drawing.Image]::FromFile('{src}');"
          f"$b = New-Object System.Drawing.Bitmap($s, {tw}, {th});"
          f"$b.Save('{out_png}', [System.Drawing.Imaging.ImageFormat]::Png);"
          "$b.Dispose(); $s.Dispose()")
    subprocess.run(['powershell', '-NoProfile', '-command', ps],
                   capture_output=True, timeout=30, check=True)
def _thumb_via_wic(src, out_png, tw, th):
    ps = ("Add-Type -AssemblyName PresentationCore;"
          "$u = [System.Uri]::new('" + src + "');"
          "$d = [System.Windows.Media.Imaging.BitmapDecoder]::Create($u,"
          "[System.Windows.Media.Imaging.BitmapCreateOptions]::None,"
          "[System.Windows.Media.Imaging.BitmapCacheOption]::OnLoad);"
          "$f = $d.Frames[0];"
          "$sx = %d / $f.PixelWidth; $sy = %d / $f.PixelHeight;"
          "$t = New-Object System.Windows.Media.Imaging.TransformedBitmap($f,"
          "(New-Object System.Windows.Media.ScaleTransform($sx, $sy)));"
          "$e = New-Object System.Windows.Media.Imaging.PngBitmapEncoder;"
          "$e.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($t));"
          "$o = [System.IO.File]::Create('" + out_png + "'); $e.Save($o); $o.Close()") % (tw, th)
    subprocess.run(['powershell', '-NoProfile', '-command', ps],
                   capture_output=True, timeout=30, check=True)
def _area_downscale(w, h, ch, px, tw, th):
    out = bytearray(tw * th * 3)
    for ty in range(th):
        y0 = ty * h // th
        y1 = max(y0 + 1, (ty + 1) * h // th)
        for tx in range(tw):
            x0 = tx * w // tw
            x1 = max(x0 + 1, (tx + 1) * w // tw)
            rs = gs = bs = n = 0
            for yy in range(y0, y1):
                base = yy * w * ch
                for xx in range(x0, x1):
                    i = base + xx * ch
                    rs += px[i]; gs += px[i + 1]; bs += px[i + 2]; n += 1
            o = (ty * tw + tx) * 3
            out[o] = rs // n; out[o + 1] = gs // n; out[o + 2] = bs // n
    return out
def _box_blur3(tw, th, buf):
    src = bytes(buf)
    ba = bytearray(buf)
    for y in range(1, th - 1):
        for x in range(1, tw - 1):
            o = (y * tw + x) * 3
            for k in range(3):
                s = 0
                for dy in (-1, 0, 1):
                    rb = (y + dy) * tw * 3
                    for dx in (-1, 0, 1): s += src[rb + (x + dx) * 3 + k]
                ba[o + k] = s // 9
    return bytes(ba)
def _extract_palette(small):
    buckets = {}
    rs = gs = bs = 0
    n = len(small) // 3
    for i in range(0, len(small), 3):
        r = small[i]; g = small[i + 1]; b = small[i + 2]
        rs += r; gs += g; bs += b
        e = buckets.setdefault((r >> 5, g >> 5, b >> 5), [0, 0, 0, 0])
        e[0] += 1; e[1] += r; e[2] += g; e[3] += b
    top = sorted(buckets.values(), key=lambda e: -e[0])[:6]
    dom = [[e[1] // e[0], e[2] // e[0], e[3] // e[0]] for e in top]
    vib = max(dom, key=lambda c: max(c) - min(c)) if dom else [0, 0, 0]
    return {'avg': [rs // n, gs // n, bs // n], 'dominant': dom, 'vibrant': vib}
def _ramp_for(variant):
    if variant == 'night':
        lo, hi = (16, 18, 26), (96, 104, 124)
        sat = 0.60
    else:
        lo, hi = (88, 108, 142), (206, 220, 238)
        sat = 0.50
    lut = bytearray(256 * 3)
    for L in range(256):
        t = L / 255.0
        s = t * t * (3.0 - 2.0 * t)
        t = 0.5 * t + 0.5 * s
        for i in range(3): lut[L * 3 + i] = int(lo[i] + (hi[i] - lo[i]) * t)
    return bytes(lut), sat
def _recolor_rgb(rgb, tw, th, variant):
    lut3, sat = _ramp_for(variant)
    out = bytearray(len(rgb))
    for i in range(0, len(rgb), 3):
        cr, cg, cb = rgb[i], rgb[i + 1], rgb[i + 2]
        L = (cr * 299 + cg * 587 + cb * 114) // 1000
        j = L * 3
        br, bg_, bb = lut3[j], lut3[j + 1], lut3[j + 2]
        v = br + sat * (cr - L)
        out[i] = 0 if v < 0 else (255 if v > 255 else int(v))
        v = bg_ + sat * (cg - L)
        out[i + 1] = 0 if v < 0 else (255 if v > 255 else int(v))
        v = bb + sat * (cb - L)
        out[i + 2] = 0 if v < 0 else (255 if v > 255 else int(v))
    return bytes(out)
def _small_to_bgra(rgb_small, tw, th, W, H):
    if HAS_PILLOW:
        im = Image.frombytes('RGB', (tw, th), rgb_small)
        im = im.resize((W, H), Image.Resampling.BILINEAR)
        rgb = im.tobytes()
    else: rgb = _nearest_rgb(rgb_small, tw, th, W, H)
    if HAS_NUMPY:
        a = _np.frombuffer(rgb, dtype=_np.uint8).reshape(H, W, 3)
        b = _np.empty((H, W, 4), dtype=_np.uint8)
        b[..., 0] = a[..., 2]; b[..., 1] = a[..., 1]; b[..., 2] = a[..., 0]
        b[..., 3] = 255
        return b.tobytes()
    out = bytearray(W * H * 4)
    o = 0
    for i in range(0, len(rgb), 3):
        out[o] = rgb[i + 2]; out[o + 1] = rgb[i + 1]; out[o + 2] = rgb[i]
        out[o + 3] = 255
        o += 4
    return bytes(out)
def _nearest_rgb(rgb_small, tw, th, W, H):
    out = bytearray(W * H * 3)
    for y in range(H):
        sy = min(th - 1, y * th // H)
        srow = sy * tw * 3
        orow = y * W * 3
        for x in range(W):
            sx = min(tw - 1, x * tw // W)
            si = srow + sx * 3
            out[orow + x * 3] = rgb_small[si]
            out[orow + x * 3 + 1] = rgb_small[si + 1]
            out[orow + x * 3 + 2] = rgb_small[si + 2]
    return bytes(out)
def _cache_dir():
    from doxoade.tools.filesystem import _find_project_root
    return Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten' / 'softclub'
def _base_name(p, st): return f"img_{p.stem}_{st.st_mtime_ns}_{st.st_size}"
def get_processed():
    global _PROC, _SRC_SIG
    if _PROC: return _PROC
    with _PROC_LOCK:
        if _PROC: return _PROC
        path = wanted_bg_path()
        if not path: return None
        p = Path(path).expanduser()
        if not p.exists() or str(p) in _FAILED: return None
        try:
            st = p.stat()
            _SRC_SIG = hashlib.md5(f"{p}:{st.st_mtime_ns}:{st.st_size}".encode()).hexdigest()[:12]
            base = _base_name(p, st)
            cdir = _cache_dir()
            cdir.mkdir(parents=True, exist_ok=True)
            meta_f = cdir / (base + '_meta13.json')
            smalls, delays = [], []
            if meta_f.exists():
                meta = json.loads(meta_f.read_text(encoding='utf-8'))
                ok = True
                for i in range(meta.get('frames', 1)):
                    sf = cdir / (base + f'_s13_{i}.raw')
                    if sf.exists() and sf.stat().st_size == meta['tw'] * meta['th'] * 3:
                        smalls.append(sf.read_bytes())
                        delays.append(meta.get('delays', [100])[i] if i < len(meta.get('delays', [])) else 100)
                    else:
                        ok = False
                        break
                if not ok: smalls, delays = [], []
            if smalls:
                _log(f'lazy: cache hit ({len(smalls)} frame(s))')
                _PROC = (meta['tw'], meta['th'], smalls, meta.get('palette'), delays)
                return _PROC
            tw, th = 96, 72
            if HAS_PILLOW:
                try:
                    smalls, delays = _thumb_via_pillow_frames(p, tw, th)
                    _log(f'decoder pillow ok: {p.name} ({len(smalls)} frame(s))')
                except Exception as e: _log(f'decoder pillow falhou: {e}')
            if not smalls:
                data = None
                tmp = cdir / (base + '_tmp.png')
                for nome, dec in (('wic', _thumb_via_wic), ('gdi', _thumb_via_powershell)):
                    try:
                        with _PS_LOCK: dec(str(p), str(tmp), tw, th)
                        data = _decode_png(tmp.read_bytes())
                        _log(f'decoder {nome} ok: {p.name}')
                        break
                    except Exception as e: _log(f'decoder {nome} falhou: {e}')
                if data is None and p.suffix.lower() == '.png': data = _decode_png(p.read_bytes())
                if data is None:
                    _FAILED.add(str(p))
                    _log('sem decoder; fallback procedural (memorizado)')
                    return None
                w, h, ch, px = data
                one = px if (ch == 3 and w == tw and h == th) else \
                    _area_downscale(w, h, ch, px, tw, th)
                smalls, delays = [bytes(one)], [100]
            blurred = []
            for s in smalls:
                b = _box_blur3(tw, th, s)
                b = _box_blur3(tw, th, b)
                blurred.append(b)
            palette = _extract_palette(blurred[0])
            for i, b in enumerate(blurred): (cdir / (base + f'_s13_{i}.raw')).write_bytes(b)
            meta_f.write_text(json.dumps(
                {'tw': tw, 'th': th, 'frames': len(blurred),
                 'delays': delays, 'palette': palette},
                ensure_ascii=False), encoding='utf-8')
            _log(f'lazy: processado 1x ({base}) frames={len(blurred)}')
            _PROC = (tw, th, blurred, palette, delays)
            return _PROC
        except Exception as e:
            _FAILED.add(str(p))
            _log(f'erro: {e} (memorizado)')
            return None
def get_image_palette(): return _PROC[3] if _PROC else None
def _pp_sequence(n):
    if n <= 2: return list(range(n))
    return list(range(n)) + list(range(n - 2, 0, -1))
def _ensure_animator():
    global _ANIM
    with _LOCK:
        if _ANIM is not None: return
        _ANIM = 'boot'
    def loop():
        global _frame_idx
        last = 0.0
        while True:
            try:
                proc = _PROC
                n = len(proc[2]) if proc else 0
                if n < 2:
                    time.sleep(0.30)
                    continue
                seq = _pp_sequence(n)
                _frame_idx = (_frame_idx + 1) % len(seq)
                fi = seq[_frame_idx % len(seq)]
                now = time.time()
                if _REPAINT and (now - last) >= 0.066:
                    last = now
                    try: _REPAINT()
                    except Exception: pass
                try: d = max(0.04, min(0.5, proc[4][fi % len(proc[4])] / 1000.0))
                except Exception: d = 0.10
                time.sleep(d)
            except Exception: time.sleep(0.25)
    t = threading.Thread(target=loop, daemon=True)
    t.start()
    _ANIM = t
_SAT_BOOST = {'day': 0.22, 'night': 0.08}
_CHROMA_MIX = {'day': 0.30, 'night': 0.15}
def _cl255(v): return 0 if v < 0 else (255 if v > 255 else int(v))
def _recolor_v18(small, tw, th, variant):
    boost = _SAT_BOOST.get(variant, 0.0)
    mix = _CHROMA_MIX.get(variant, 0.0)
    base = _recolor_rgb(small, tw, th, variant)
    if boost <= 0.0 and mix <= 0.0: return base
    if HAS_NUMPY:
        b = _np.frombuffer(base, dtype=_np.uint8).reshape(-1, 3).astype(_np.int32)
        if boost > 0.0:
            m = b.mean(axis=1, keepdims=True)
            b = m + (b - m) * (1.0 + boost)
        if mix > 0.0:
            s = _np.frombuffer(small, dtype=_np.uint8).reshape(-1, 3).astype(_np.int32)
            W_ = _np.array([299, 587, 114])
            L = (s @ W_) // 1000
            Lt = (_np.clip(b, 0, 255) @ W_) // 1000
            f = _np.where(L > 4, _np.minimum(1.75, Lt / _np.maximum(L, 1)), 0.0)
            hue = _np.where((L > 4)[:, None], _np.minimum(255, s * f[:, None]), Lt[:, None])
            b = b + (hue - b) * mix
        return _np.clip(b, 0, 255).astype(_np.uint8).tobytes()
    out = bytearray(len(base))
    for i in range(0, len(base), 3):
        r, g, b2 = base[i], base[i + 1], base[i + 2]
        if boost > 0.0:
            m = (r + g + b2) / 3.0
            r += (r - m) * boost; g += (g - m) * boost; b2 += (b2 - m) * boost
        if mix > 0.0:
            o_r, o_g, o_b = small[i], small[i + 1], small[i + 2]
            L = (o_r * 299 + o_g * 587 + o_b * 114) // 1000
            Lt = (max(0, min(255, r)) * 299 + max(0, min(255, g)) * 587 + max(0, min(255, b2)) * 114) // 1000
            if L > 4:
                f = min(1.75, Lt / L)
                hr, hg, hb = min(255, o_r * f), min(255, o_g * f), min(255, o_b * f)
            else: hr = hg = hb = Lt
            r += (hr - r) * mix; g += (hg - g) * mix; b2 += (hb - b2) * mix
        out[i] = _cl255(r); out[i + 1] = _cl255(g); out[i + 2] = _cl255(b2)
    return bytes(out)
def _render_one(proc, sig, variant, i, qual):
    tw, th, smalls, _pal, _del = proc
    key = (sig, variant, qual, i)
    if key in _FULL_CACHE: return _FULL_CACHE[key]
    rec = _RECOLOR_CACHE.get((sig, variant, i))
    if rec is None:
        rec = _recolor_v18(smalls[i], tw, th, variant)
        _RECOLOR_CACHE[(sig, variant, i)] = rec
    W, H = QUAL[qual]
    b = _small_to_bgra(rec, tw, th, W, H)
    with _LOCK:
        _FULL_CACHE[key] = b
        while len(_FULL_CACHE) > 64: _FULL_CACHE.pop(next(iter(_FULL_CACHE)))
    return b
def _best_frame(sig, variant, i):
    for qual in ('full', 'low'):
        hit = _FULL_CACHE.get((sig, variant, qual, i))
        if hit: return hit, QUAL[qual]
    for qual in ('full', 'low'):
        hit = _FULL_CACHE.get((sig, variant, qual, 0))
        if hit: return hit, QUAL[qual]
    return None
_STAIR = set()
def _ensure_staircase(sig, variant):
    with _LOCK:
        if (sig, variant) in _STAIR or (sig, variant) in _DONE_VARIANTS: return
        _STAIR.add((sig, variant))
    def job():
        try:
            proc = get_processed()
            if not proc: return
            n = len(proc[2])
            order = list(range(n))
            q = max(1, n // 4); h = max(1, n // 2)
            stages = [
                ('low', [0]), ('low', order[:q]), ('low', order[:h]), ('low', order),
                ('full', [0]), ('full', order[:q]), ('full', order),
            ]
            for qual, idxs in stages:
                _logp(f'degrau {qual}: {len(idxs)}/{n} frames')
                for i in idxs:
                    _render_one(proc, sig, variant, i, qual)
                    time.sleep(0.0)          
                if qual == 'full': time.sleep(0.002)
                if _REPAINT:
                    try: _REPAINT()
                    except Exception: pass
            with _LOCK: _DONE_VARIANTS.add((sig, variant))
            hashes = ' '.join(
                f"f{i}:{hashlib.md5(_FULL_CACHE[(sig, variant, 'full', i)]).hexdigest()[:8]}"
                for i in order)
            _logp(f'staircase done sig={sig} {hashes}')
        except Exception as e: _log(f'staircase erro: {e}')
        finally:
            with _LOCK: _STAIR.discard((sig, variant))
    threading.Thread(target=job, daemon=True).start()
def process_async(W, H, variant='day', repaint_fn=None):
    if repaint_fn: set_repaint_fn(repaint_fn)
    render_full(W, H, variant)
    return True
if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('uso: python -m doxoade.tools.benzaiten_gui.softclub.bg_image <imagem>')
        raise SystemExit(1)
    os.environ['SOFTCLUB_BG'] = sys.argv[1]
    _LOG_ON = True
    proc = get_processed()
    if not proc:
        print('falha ao processar imagem')
        raise SystemExit(2)
    print(json.dumps({'frames': len(proc[2]), 'delays': proc[4],
                      'palette': proc[3]}, indent=2))
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/bg_rotator.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** wallpaper_dir, scan_wallpapers, playlist, start, loop

```python
# -*- coding: utf-8 -*-
import threading
import time
from pathlib import Path
_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'}
_thread = None
_stop = threading.Event()
def wallpaper_dir() -> Path:
    d = Path(__file__).resolve().parent.parent / 'wallpaper'
    d.mkdir(parents=True, exist_ok=True)
    readme = d / 'README.md'
    if not readme.exists():
        readme.write_text(
            '
            '(padrão: 10 min, tecla `b` avança agora).\n'
            'Formatos: png jpg jpeg bmp gif webp (subpastas ok).\n',
            encoding='utf-8')
    return d
def scan_wallpapers() -> list:
    d = wallpaper_dir()
    return sorted((p for p in d.rglob('*')
                   if p.is_file() and p.suffix.lower() in _EXT),
                  key=lambda p: p.name.lower())
def playlist(extras) -> list:
    seen, out = set(), []
    for p in scan_wallpapers() + [Path(x) for x in (extras or [])]:
        try: k = str(p.resolve())
        except Exception: continue
        if p.exists() and k not in seen:
            seen.add(k)
            out.append(p)
    return out
def start(on_next, get_state, interval_min=10):
    global _thread
    if _thread is not None: return
    _stop.clear()
    def loop():
        last = time.time()
        while not _stop.is_set():
            time.sleep(2.0)
            now = time.time()
            if now - last >= max(1, interval_min) * 60:
                last = now
                try:
                    cur, extras = get_state()
                    pl = playlist(extras)
                    if len(pl) < 2: continue
                    idx = 0
                    if cur:
                        for i, p in enumerate(pl):
                            if str(p) == str(cur):
                                idx = (i + 1) % len(pl)
                                break
                    on_next(pl[idx])
                except Exception: pass
    _thread = threading.Thread(target=loop, daemon=True)
    _thread.start()
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/calendar_view.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** _lerp, _lum, cal_rect, draw_calendar, hit_day

```python
# -*- coding: utf-8 -*-
import calendar
from datetime import date
from . import kit
WD = ('D', 'S', 'T', 'Q', 'Q', 'S', 'S')
ORANGE  = (255, 155, 0)
EMERALD = (38, 188, 95)
AMBER   = (232, 170, 0)   
DOT = {'overdue': (232, 90, 90), 'today': ORANGE, 'suspect': AMBER,
       'upcoming': (90, 160, 255), 'future': (120, 130, 150),
       'done': (90, 95, 105)}
PRIO = ('overdue', 'today', 'suspect', 'upcoming', 'future', 'done')
def _lerp(c1, c2, t): return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
def _lum(c): return (c[0] * 299 + c[1] * 587 + c[2] * 114) // 1000
def cal_rect(W, H, pote_w, topbar_h=30, status_h=24):
    x = W - pote_w - 16
    y = topbar_h + 8
    w = pote_w + 8
    h = H - status_h - y - 8
    return x, y, w, h
def draw_calendar(r, x, y, w, h, state, th, tasks_by_date):
    kit.panel_gradient(r, x, y, w, h, th, steps=8, solid=True)
    kit.double_bevel(r, x + 1, y + 1, w - 2, h - 2, th, t=1)
    light = _lum(th.panel) > 128          
    yy, mm = state.get('cal_month') or (date.today().year, date.today().month)
    sel = state.get('cal_sel') or date.today().isoformat()
    today = date.today().isoformat()
    kit.draw_text(r, x + 10, y + 8, f'{mm:02d}/{yy}', th.accent2, 14, 2)
    kit.draw_text(r, x + w - 128, y + 10, '[ ] mês · c fecha', th.ink_muted, 11, 1)
    cw = (w - 20) // 7
    gy = y + 34 + 14
    for i, wd in enumerate(WD): kit.draw_text(r, x + 10 + i * cw + 4, gy, wd, th.ink_muted, 11, 1)
    gy += 16
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(yy, mm)
    for wk in weeks:
        for i, d in enumerate(wk):
            if not d: continue
            iso = f'{yy:02d}-{mm:02d}-{d:02d}'
            cx = x + 10 + i * cw
            marks = [t.get('mark') for t in tasks_by_date.get(iso, [])]
            if marks:
                kit.fill_rect(r, cx, gy - 2, cw - 2, 15,
                              _lerp(th.panel, AMBER, 0.38 if light else 0.20))
            if iso == today:
                kit.fill_rect(r, cx, gy - 2, cw - 2, 15,
                              _lerp(th.panel, ORANGE, 0.50 if light else 0.28))
                ring_c = _lerp(ORANGE, (40, 25, 0), 0.35) if light else ORANGE
                kit.ring(r, cx, gy - 2, cw - 2, 15,
                         ring_c, _lerp(ring_c, th.bottom, 0.4))
                txt = _lerp(ORANGE, (35, 20, 0), 0.55) if light else ORANGE
            elif iso == sel:
                kit.fill_rect(r, cx, gy - 2, cw - 2, 15,
                              _lerp(th.panel, EMERALD, 0.45 if light else 0.25))
                ring_c = _lerp(EMERALD, (0, 30, 12), 0.35) if light else EMERALD
                kit.ring(r, cx, gy - 2, cw - 2, 15,
                         ring_c, _lerp(ring_c, th.bottom, 0.4))
                txt = (_lerp(EMERALD, (0, 30, 12), 0.55) if light
                       else _lerp(EMERALD, (255, 255, 255), 0.35))
            else: txt = th.ink
            kit.draw_text(r, cx + 4, gy, str(d), txt, 11, 1)
            if marks:
                m = next((p for p in PRIO if p in marks), marks[0])
                dot_c = DOT.get(m, (120, 130, 150))
                if light: dot_c = _lerp(dot_c, (20, 20, 20), 0.25)
                kit.fill_rect(r, cx + cw - 8, gy + 9, 4, 4, dot_c)
        gy += 17
    gy += 4
    kit.draw_text(r, x + 10, gy, 'tarefas do dia', th.accent2, 12, 2)
    gy += 16
    for t in tasks_by_date.get(sel, [])[:8]:
        kit.draw_text(r, x + 10, gy,
                      f"{t.get('mark', '[ ]')} {t.get('text', '')[:24]}"
                      f" ({t.get('note', '')[:10]})", th.ink, 11, 1)
        gy += 14
def hit_day(x, y, w, mx, my, state):
    yy, mm = state.get('cal_month') or (date.today().year, date.today().month)
    cw = (w - 20) // 7
    gy = y + 34 + 14 + 16
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(yy, mm)
    for wk in weeks:
        for i, d in enumerate(wk):
            if not d: continue
            cx = x + 10 + i * cw
            if cx <= mx < cx + cw - 2 and gy - 2 <= my < gy + 13: return f'{yy:02d}-{mm:02d}-{d:02d}'
        gy += 17
    return None
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/editor_input.py`
- **Complexity:** 137 | **Status:** stable
- **Functions:** _shift_held, _get_clipboard, _set_clipboard, _sel_range, _get_sel_text, _del_sel, _pote_sel_range, _pote_get_sel_text, _pote_del_sel, save_note, _restore_trash_sel, _purge_trash_sel, make_on_key, on_key, mark_dirty, mark_dirty
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import ctypes
VK_ESCAPE, VK_F5 = 0x1B, 0x74
VK_UP, VK_DOWN = 0x26, 0x28
VK_LEFT, VK_RIGHT = 0x25, 0x27
VK_RETURN = 0x0D
VK_BACK = 0x08
VK_DELETE = 0x2E
VK_HOME = 0x24
VK_END = 0x23
VK_TAB = 0x09
VK_SHIFT = 0x10
def _shift_held():
    try: return bool(ctypes.windll.user32.GetKeyState(VK_SHIFT) & 0x8000)
    except Exception: return False
def _get_clipboard():
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        user32.OpenClipboard.argtypes = [ctypes.c_void_p]
        user32.GetClipboardData.restype = ctypes.c_void_p
        kernel32.GlobalLock.restype = ctypes.c_void_p
        kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
        kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
        if not user32.OpenClipboard(None): return ''
        try:
            h = user32.GetClipboardData(13)  
            if not h: return ''
            p = kernel32.GlobalLock(h)
            if not p: return ''
            try: text = ctypes.wstring_at(p)
            finally: kernel32.GlobalUnlock(h)
            return text.replace('\r', '').rstrip('\n')
        finally: user32.CloseClipboard()
    except Exception: return ''
def _set_clipboard(text):
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        kernel32.GlobalAlloc.restype = ctypes.c_void_p
        kernel32.GlobalLock.restype = ctypes.c_void_p
        kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
        kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
        user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
        data = text.encode('utf-16-le') + b'\x00\x00'
        h = kernel32.GlobalAlloc(0x0042, len(data))  
        if not h: return
        p = kernel32.GlobalLock(h)
        if not p: return
        ctypes.memmove(p, data, len(data))
        kernel32.GlobalUnlock(h)
        if user32.OpenClipboard(None):
            user32.EmptyClipboard()
            user32.SetClipboardData(13, h)
            user32.CloseClipboard()
    except Exception: pass
def _sel_range(state):
    a = state.get('edit_selection_start')
    if a is None: return None
    c = (state['edit_cursor_line'], state['edit_cursor_col'])
    return (a, c) if a <= c else (c, a)
def _get_sel_text(state):
    rng = _sel_range(state)
    if not rng: return None
    (l1, c1), (l2, c2) = rng
    lines = state['edit_lines']
    if l1 == l2: return lines[l1][c1:c2]
    return '\n'.join([lines[l1][c1:]] + lines[l1 + 1:l2] + [lines[l2][:c2]])
def _del_sel(state):
    rng = _sel_range(state)
    if not rng: return False
    (l1, c1), (l2, c2) = rng
    lines = state['edit_lines']
    lines[l1] = lines[l1][:c1] + lines[l2][c2:]
    del lines[l1 + 1:l2 + 1]
    state['edit_cursor_line'], state['edit_cursor_col'] = l1, c1
    state['edit_selection_start'] = None
    return True
def _pote_sel_range(state):
    a = state.get('pote_selection_start')
    if a is None: return None
    c = (state['pote_cursor_line'], state['pote_cursor_col'])
    return (a, c) if a <= c else (c, a)
def _pote_get_sel_text(state):
    rng = _pote_sel_range(state)
    if not rng: return None
    (l1, c1), (l2, c2) = rng
    lines = state['pote_lines']
    if l1 == l2: return lines[l1][c1:c2]
    return '\n'.join([lines[l1][c1:]] + lines[l1 + 1:l2] + [lines[l2][:c2]])
def _pote_del_sel(state):
    rng = _pote_sel_range(state)
    if not rng: return False
    (l1, c1), (l2, c2) = rng
    lines = state['pote_lines']
    lines[l1] = lines[l1][:c1] + lines[l2][c2:]
    del lines[l1 + 1:l2 + 1]
    state['pote_cursor_line'], state['pote_cursor_col'] = l1, c1
    state['pote_selection_start'] = None
    return True
def save_note(root, state):
    from doxoade.commands.note_systems.note_api import api_save_note
    if state['notes']:
        name = state['notes'][state['sel']]['name']
        api_save_note(str(root), name, '\n'.join(state['edit_lines']))
        state['dirty'] = False
def _restore_trash_sel(state, root, load_notes):
    from doxoade.commands.note_systems.note_api import api_list_trash, api_restore_note
    tr = state.get('trash') or api_list_trash(str(root))
    state['trash'] = tr
    if tr:
        sel = min(state.get('trash_sel', 0), len(tr) - 1)
        api_restore_note(str(root), tr[sel]['ref'])
        state['trash_sel'] = 0
        load_notes()
def _purge_trash_sel(state, root):
    from doxoade.commands.note_systems.note_api import api_purge_trash
    tr = state.get('trash') or []
    if tr:
        sel = min(state.get('trash_sel', 0), len(tr) - 1)
        api_purge_trash(str(root), tr[sel]['ref'])
        state['trash_sel'] = 0
def make_on_key(state, r, root, paint, load_notes):
    def on_key(vk, text):
        is_ctrl_s = (text == '\x13'); is_ctrl_l = (text == '\x0c')
        is_ctrl_c = (text == '\x03'); is_ctrl_v = (text == '\x16')
        is_ctrl_x = (text == '\x18'); is_ctrl_d = (text == '\x04')
        is_ctrl_w = (text == '\x17')
        is_ctrl_z = (text == '\x1a'); is_ctrl_y = (text == '\x19')
        is_ctrl_a = (text == '\x01')
        is_ctrl_n = (text == '\x0e'); is_ctrl_r = (text == '\x12')
        shift = _shift_held()
        if vk == 0x70:  
            if state.get('show_help'):
                if vk == VK_LEFT:
                    state['help_page'] = max(0, state.get('help_page', 0) - 1)
                    paint(); return
                if vk == VK_RIGHT:
                    n = state.get('help_pages', 1)
                    state['help_page'] = min(n - 1, state.get('help_page', 0) + 1)
                    paint(); return
            state['show_help'] = not state.get('show_help', False)
            paint()
            return
        if vk == 0x71 or (text in ('c', 'C') and state['mode'] == 'nav'):
            state['show_cal'] = not state.get('show_cal', False)
            if state['show_cal']:
                state['focus'] = 'cal'
                if not state.get('cal_sel'):
                    from datetime import date as _d
                    state['cal_sel'] = _d.today().isoformat()
            elif state.get('focus') == 'cal': state['focus'] = 'editor'
            paint(); return
        if state.get('focus') == 'cal' and state.get('show_cal') \
                and state['mode'] != 'new':
            from datetime import date as _d, timedelta as _td
            d0 = _d.fromisoformat(state.get('cal_sel') or _d.today().isoformat())
            if text in ('c', 'C'):                      
                state['show_cal'] = False
                state['focus'] = 'editor'
                paint(); return
            if vk == VK_LEFT: d0 -= _td(days=1)
            elif vk == VK_RIGHT: d0 += _td(days=1)
            elif vk == VK_UP: d0 -= _td(days=7)
            elif vk == VK_DOWN: d0 += _td(days=7)
            elif text == '[':
                yy, mm = state.get('cal_month') or (d0.year, d0.month)
                mm -= 1
                if mm < 1: mm, yy = 12, yy - 1
                state['cal_month'] = (yy, mm); paint(); return
            elif text == ']':
                yy, mm = state.get('cal_month') or (d0.year, d0.month)
                mm += 1
                if mm > 12: mm, yy = 1, yy + 1
                state['cal_month'] = (yy, mm); paint(); return
            elif vk == VK_TAB: state['focus'] = 'editor'; paint(); return
            elif vk == VK_RETURN:
                from doxoade.commands.note_systems.note_api import api_agenda, api_get_note
                ag = api_agenda(str(root))
                hit = next((t for t in ag.get('tasks', [])
                            if t.get('when') == d0.isoformat()), None)
                if hit and state['notes']:
                    names = [n['name'] for n in state['notes']]
                    if hit['note'] in names:
                        state['sel'] = names.index(hit['note'])
                        det = api_get_note(str(root), hit['note'])
                        state['edit_lines'] = det.get('lines') or ['']
                        state['mode'] = 'edit'
                        state['focus'] = 'editor'
                        state['edit_cursor_line'] = 0
                        state['edit_cursor_col'] = 0
                paint(); return
            elif state['mode'] == 'edit' and text and len(text) == 1: paint(); return    
            else: return             
            state['cal_sel'] = d0.isoformat()
            state['cal_month'] = (d0.year, d0.month)
            paint(); return
        if vk == 0x70:  
            state['show_help'] = not state.get('show_help', False)
            paint()
            return
        if is_ctrl_n and state['mode'] in ('nav', 'edit'):
            if state['mode'] == 'edit' and state.get('dirty'): save_note(root, state)
            state['mode'] = 'new'
            state['new_buffer'] = ''
            paint()
            return
        if state['mode'] == 'new':
            if vk == VK_ESCAPE: state['mode'] = 'nav'; paint(); return
            if vk == VK_RETURN:
                from doxoade.commands.note_systems.note_api import api_new_note, api_get_note
                nm = (state.get('new_buffer') or '').strip()
                if nm:
                    rec = api_new_note(str(root), nm)
                    load_notes()
                    names = [n['name'] for n in state['notes']]
                    if rec.get('name') in names:
                        state['sel'] = names.index(rec['name'])
                        det = api_get_note(str(root), rec['name'])
                        state['edit_lines'] = det.get('lines') or ['']
                        state['mode'] = 'edit'
                        state['focus'] = 'editor'
                        state['edit_cursor_line'] = 0
                        state['edit_cursor_col'] = 0
                else: state['mode'] = 'nav'
                paint(); return
            if vk == VK_BACK:
                state['new_buffer'] = state.get('new_buffer', '')[:-1]
                paint(); return
            if text and len(text) == 1 and text.isprintable():
                state['new_buffer'] = state.get('new_buffer', '') + text
                paint(); return
            return
        if state['mode'] == 'nav':
            if text in ('q', 'Q') or vk == VK_ESCAPE: r.quit()
            elif text in ('t', 'T'):
                state['theme'] = 'day' if state['theme'] == 'night' else 'night'
                paint()
            elif text in ('r', 'R') or vk == VK_F5:
                state['seed'] = (state['seed'] + 1) % 1000
                paint()
            elif text in ('h', 'H', '?'):
                state['show_help'] = not state.get('show_help', False)
                paint()
            elif text in ('b', 'B'):
                if state.get('on_next_bg'): state['on_next_bg']()
                paint()
            elif vk == VK_TAB:
                state['focus'] = 'trash' if state.get('focus') != 'trash' else 'editor'
                paint()
            elif vk == VK_DOWN:
                if state.get('focus') == 'trash':
                    n = len(state.get('trash') or [])
                    if n: state['trash_sel'] = min(state.get('trash_sel', 0) + 1, n - 1)
                elif state['notes'] and state['sel'] < len(state['notes']) - 1: state['sel'] += 1
                elif state.get('trash'):
                    state['focus'] = 'trash'
                    state['trash_sel'] = 0
                paint()
            elif vk == VK_UP:
                if state.get('focus') == 'trash':
                    if state.get('trash_sel', 0) > 0: state['trash_sel'] -= 1
                    else:
                        state['focus'] = 'editor'
                        state['sel'] = max(0, len(state['notes']) - 1)
                elif state['notes'] and state['sel'] > 0: state['sel'] -= 1
                paint()
            elif vk == VK_RETURN:
                if state.get('focus') == 'trash':
                    _restore_trash_sel(state, root, load_notes)
                    if not state.get('trash'): state['focus'] = 'editor'
                elif state['notes']:
                    from doxoade.commands.note_systems.note_api import api_get_note
                    det = api_get_note(str(root), state['notes'][state['sel']]['name'])
                    state['edit_lines'] = det.get('lines') or ['']
                    state['mode'] = 'edit'
                    state['edit_cursor_line'] = 0
                    state['edit_cursor_col'] = 0
                    state['edit_selection_start'] = None
                    state['focus'] = 'editor'
                paint()
            elif vk == VK_DELETE and _shift_held() and state.get('focus') == 'trash':
                _purge_trash_sel(state, root)
                load_notes()
                if not state.get('trash'): state['focus'] = 'editor'
                paint()
            return
        if is_ctrl_w and state['mode'] == 'edit' and state.get('focus') == 'editor' and state['notes']:
            if state.get('dirty'): save_note(root, state)          
            from doxoade.commands.note_systems.note_api import api_delete_note
            api_delete_note(str(root), state['notes'][state['sel']]['name'])
            state['mode'] = 'nav'; state['dirty'] = False
            load_notes(); paint(); return
        if is_ctrl_r:
            _restore_trash_sel(state, root, load_notes)
            paint(); return
        if vk == VK_TAB and state['mode'] == 'edit': order = ['editor', 'pote', 'trash'] + (['cal'] if state.get('show_cal') else [])
            cur = state.get('focus', 'editor')
            state['focus'] = (order[(order.index(cur) + 1) % len(order)]
                              if cur in order else 'editor')
            paint(); return
        if state.get('focus') == 'trash' and state['mode'] == 'edit':
            if vk == VK_TAB:
                state['focus'] = 'editor'
                paint(); return
            if vk == VK_DELETE and _shift_held():
                _purge_trash_sel(state, root)
                load_notes()
                if not state.get('trash'): state['focus'] = 'editor'
                paint(); return
            paint(); return
        pote = (state.get('focus') == 'pote')
        lines = state['pote_lines'] if pote else state['edit_lines']
        kl = 'pote_cursor_line' if pote else 'edit_cursor_line'
        kc = 'pote_cursor_col' if pote else 'edit_cursor_col'
        def mark_dirty():
            if pote: state['pote_dirty'] = True
            else: state['dirty'] = True
        state.setdefault(kl, 0); state.setdefault(kc, 0)
        cl, cc = state[kl], state[kc]
        if not lines: lines.append('')
        cl = min(cl, len(lines) - 1)
        cc = min(cc, len(lines[cl]))
        state[kl], state[kc] = cl, cc
        state.setdefault('undo_stack', []); state.setdefault('redo_stack', [])
        state.setdefault('pote_undo', []); state.setdefault('pote_redo', [])
        def mark_dirty():
            if pote: state['pote_dirty'] = True
            else: state['dirty'] = True
        _mutating = (vk in (VK_BACK, VK_DELETE, VK_RETURN) or is_ctrl_l or
                     is_ctrl_v or is_ctrl_d or is_ctrl_x or
                     (text and vk == 0 and len(text) == 1 and text.isprintable()))
        if _mutating:
            stk = state['pote_undo'] if pote else state['undo_stack']
            stk.append((lines.copy(), cl, cc))
            if len(stk) > 100: stk.pop(0)
            (state['pote_redo'] if pote else state['redo_stack']).clear()
        if vk == VK_ESCAPE:
            if pote: state['focus'] = 'editor'
            else:
                save_note(root, state)
                state['mode'] = 'nav'
                load_notes()
            paint(); return
        if vk == VK_TAB:
            state['focus'] = 'pote' if not pote else 'editor'
            paint(); return
        if is_ctrl_s and not pote: save_note(root, state); paint(); return
        if is_ctrl_z or is_ctrl_y:
            if is_ctrl_z:
                stk = state['pote_undo'] if pote else state['undo_stack']
                ostk = state['pote_redo'] if pote else state['redo_stack']
            else:
                stk = state['pote_redo'] if pote else state['redo_stack']
                ostk = state['pote_undo'] if pote else state['undo_stack']
            if stk:
                snap, sl, sc = stk.pop()
                ostk.append((lines.copy(), cl, cc))
                lines[:] = snap
                nl = min(sl, max(0, len(lines) - 1))
                state[kl], state[kc] = nl, min(sc, len(lines[nl]))
                mark_dirty()
            paint(); return
        if is_ctrl_a:
            if pote: state['pote_selection_start'] = (0, 0)
            else: state['edit_selection_start'] = (0, 0)
            state[kl] = len(lines) - 1 if lines else 0
            state[kc] = len(lines[-1]) if lines else 0
            paint(); return
        if is_ctrl_l:
            lines.insert(cl + 1, ''); state[kl], state[kc] = cl + 1, 0
            state['dirty'] = True; paint(); return
        if is_ctrl_c or is_ctrl_x:
            sel = _pote_get_sel_text(state) if pote else _get_sel_text(state)
            if sel is None: sel = lines[cl] if lines else ''
            _set_clipboard(sel)
            if is_ctrl_x:
                if pote and _pote_sel_range(state): _pote_del_sel(state)
                elif not pote and _sel_range(state): _del_sel(state)
                elif lines:
                    lines.pop(cl)
                    if not lines: lines.append('')
                    cl = min(cl, len(lines) - 1)
                    cc = min(cc, len(lines[cl]))
                    state[kl], state[kc] = cl, cc
                mark_dirty()
            paint(); return
        if is_ctrl_v:
            clip = _get_clipboard()
            if clip:
                if not pote and _sel_range(state): _del_sel(state); cl, cc = state[kl], state[kc]
                parts = clip.split('\n')
                if len(parts) == 1:
                    lines[cl] = lines[cl][:cc] + parts[0] + lines[cl][cc:]
                    state[kc] = cc + len(parts[0])
                else:
                    head = lines[cl][:cc] + parts[0]
                    tail = parts[-1] + lines[cl][cc:]
                    lines[cl:cl + 1] = [head] + parts[1:-1] + [tail]
                    state[kl] = cl + len(parts) - 1
                    state[kc] = len(tail)
                state['dirty'] = True
            paint(); return
        if is_ctrl_d:
            if pote and _pote_sel_range(state): _pote_del_sel(state); cl, cc = state[kl], state[kc]
            elif not pote and _sel_range(state): _del_sel(state); cl, cc = state[kl], state[kc]
            elif lines:
                lines.pop(cl)
                if not lines: lines.append('')
                state[kl] = min(cl, len(lines) - 1)
                state[kc] = min(cc, len(lines[state[kl]]))
            state['dirty'] = True; paint(); return
        if is_ctrl_w:
            state['wrap'] = not state.get('wrap', True)
            paint(); return
        if vk in (VK_DOWN, VK_UP, VK_LEFT, VK_RIGHT, VK_HOME, VK_END):
            if shift:
                if pote:
                    if state.get('pote_selection_start') is None: state['pote_selection_start'] = (cl, cc)
                elif state.get('edit_selection_start') is None: state['edit_selection_start'] = (cl, cc)
            if vk == VK_DOWN and cl < len(lines) - 1: state[kl] = cl + 1; state[kc] = min(cc, len(lines[cl + 1]))
            elif vk == VK_UP and cl > 0: state[kl] = cl - 1; state[kc] = min(cc, len(lines[cl - 1]))
            elif vk == VK_RIGHT and cc < len(lines[cl]): state[kc] = cc + 1
            elif vk == VK_LEFT and cc > 0: state[kc] = cc - 1
            elif vk == VK_HOME: state[kc] = 0
            elif vk == VK_END: state[kc] = len(lines[cl])
            if not shift:
                state['edit_selection_start'] = None
                state['pote_selection_start'] = None
            paint(); return
        if vk == VK_BACK:
            if not pote and _sel_range(state): _del_sel(state)
            elif cc > 0:
                lines[cl] = lines[cl][:cc - 1] + lines[cl][cc:]
                state[kc] = cc - 1
            elif cl > 0:
                prev_len = len(lines[cl - 1])
                lines[cl - 1] += lines.pop(cl)
                state[kl] = state[kl] - 1; state[kc] = prev_len
            state['dirty'] = True; paint(); return
        if vk == VK_DELETE:
            if not pote and _sel_range(state): _del_sel(state)
            elif cc < len(lines[cl]): lines[cl] = lines[cl][:cc] + lines[cl][cc + 1:]
            elif cl < len(lines) - 1: lines[cl] += lines.pop(cl + 1)
            state['dirty'] = True; paint(); return
        if vk == VK_RETURN:
            if not pote and _sel_range(state): _del_sel(state); cl, cc = state[kl], state[kc]
            line = lines[cl]
            lines.insert(cl + 1, line[cc:])
            lines[cl] = line[:cc]
            state[kl], state[kc] = cl + 1, 0
            state['dirty'] = True; paint(); return
        if text and vk == 0 and len(text) == 1 and text.isprintable():
            if not pote and _sel_range(state): _del_sel(state); cl, cc = state[kl], state[kc]
            lines[cl] = lines[cl][:cc] + text + lines[cl][cc:]
            state[kc] = cc + 1
            state['dirty'] = True; paint(); return
    return on_key
sel_range = _sel_range   
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/events.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** __init__, on, off, emit

```python
# -*- coding: utf-8 -*-
from collections import defaultdict
class EventBus:
    def __init__(self): self._handlers = defaultdict(list)
    def on(self, event, handler):
        self._handlers[event].append(handler)
        return handler
    def off(self, event, handler=None):
        if handler is None:
            self._handlers.pop(event, None)
            return
        if event in self._handlers:
            try: self._handlers[event].remove(handler)
            except ValueError: pass
    def emit(self, event, *args, **kwargs):
        for fn in list(self._handlers.get(event, [])):
            try: fn(*args, **kwargs)
            except Exception:
                pass
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/kit.py`
- **Complexity:** 27 | **Status:** stable
- **Functions:** _bind, _cref, fill_rect, draw_text, panel, lerp_color, row_gradient, measure_text, _border, vgradient, panel_gradient, line_gradient, ring, double_bevel

```python
# -*- coding: utf-8 -*-
import os
import ctypes
_bound = False
def _bind(lib):
    global _bound
    if _bound: return
    lib.dxgui_fill_rect.argtypes = [
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint
    ]
    lib.dxgui_fill_rect.restype = None
    lib.dxgui_draw_text.argtypes = [
        ctypes.c_char_p, ctypes.c_int, ctypes.c_int,
        ctypes.c_uint, ctypes.c_int, ctypes.c_int,
    ]
    lib.dxgui_draw_text.restype = ctypes.c_int
    _bound = True
def _cref(rgb):
    r, g, b = rgb
    return (b << 16) | (g << 8) | r
def fill_rect(r, x, y, w, h, color):
    _bind(r.lib)
    r.lib.dxgui_fill_rect(x, y, w, h, _cref(color))
def draw_text(r, x, y, s, color, size=14, spacing=1):
    _bind(r.lib)
    return r.lib.dxgui_draw_text(
        str(s).encode('utf-8'), x, y, _cref(color), size, spacing
    )
def panel(r, x, y, w, h, fill, edge=None):
    fill_rect(r, x, y, w, h, fill)
    if edge:
        fill_rect(r, x, y, w, 1, edge)
        fill_rect(r, x, y + h - 1, w, 1, edge)
        fill_rect(r, x, y, 1, h, edge)
        fill_rect(r, x + w - 1, y, 1, h, edge)
def lerp_color(c1, c2, t): return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
def row_gradient(r, x, y, w, h, c1, c2, slices=8):
    sw = max(1, w // slices)
    for i in range(slices):
        t = i / max(1, slices - 1)
        fill_rect(r, x + i * sw, y, sw + 1, h, lerp_color(c1, c2, t))
def measure_text(r, s, size=13, spacing=1):
    _bind(r.lib)
    try:
        fn = r.lib.dxgui_measure_text
        fn.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
        fn.restype = ctypes.c_int
        return fn(str(s).encode('utf-8'), size, spacing)
    except AttributeError:
        s = str(s)
        n = len(s)
        if n == 0: return 0
        base = int(size * 0.60)
        return n * base + max(0, n - 1) * spacing
FX_ENABLED = os.environ.get("SOFTCLUB_FX", "1") != "0"
def _border(r, x, y, w, h, edge):
    if not edge: return
    fill_rect(r, x, y, w, 1, edge)
    fill_rect(r, x, y + h - 1, w, 1, edge)
    fill_rect(r, x, y, 1, h, edge)
    fill_rect(r, x + w - 1, y, 1, h, edge)
def vgradient(r, x, y, w, h, c1, c2, steps=8):
    if w <= 0 or h <= 0: return
    steps = max(2, min(steps, h))
    band = max(1, h // steps)
    for i in range(steps):
        yy = y + i * band
        hh = band if i < steps - 1 else (y + h - yy)
        if hh <= 0: continue
        t = i / max(1, steps - 1)
        fill_rect(r, x, yy, w, hh, lerp_color(c1, c2, t))
GLASS_PAL = None
GLASS_BORDERS_ONLY = False
EDGE_TINT = None  
def panel_gradient(r, x, y, w, h, th, steps=8, edge=None, solid=False):
    if not FX_ENABLED:
        panel(r, x, y, w, h, th.panel, th.panel_edge)
        return
    if not (GLASS_BORDERS_ONLY and not solid):
        if GLASS_PAL:
            avg = tuple(GLASS_PAL.get('avg', (128, 128, 128)))
            dom = GLASS_PAL.get('dominant') or [avg]
            lig = tuple(dom[0])
            c1 = lerp_color(avg, th.panel, 0.42)
            c2 = lerp_color(avg, th.panel, 0.80)
            vgradient(r, x, y, w, h, c1, c2, steps=steps)
            spec = lerp_color(lig, (236, 240, 246), 0.55)
            fill_rect(r, x, y, w, 1, spec)
            fill_rect(r, x, y + 1, w, 1, lerp_color(spec, c1, 0.5))
        else:
            c1 = lerp_color(th.panel, th.ink_muted, 0.14)
            c2 = lerp_color(th.panel, th.bottom, 0.38)
            vgradient(r, x, y, w, h, c1, c2, steps=steps)
    if edge:
        _border(r, x, y, w, h, edge)
        double_bevel(r, x + 1, y + 1, w - 2, h - 2, th, t=1)
    else: double_bevel(r, x, y, w, h, th, t=2)
def line_gradient(r, x, y, w, h, th, mode="normal"):
    if w <= 0 or h <= 0: return
    if not FX_ENABLED:
        if mode == "active": fill_rect(r, x, y, w, h, lerp_color(th.panel, th.accent, 0.20))
        elif mode == "selected": fill_rect(r, x, y, w, h, lerp_color(th.panel, th.accent2, 0.12))
        else: fill_rect(r, x, y, w, h, th.panel)
        return
    if mode == "active":
        c1 = lerp_color(th.panel, th.accent, 0.22)
        c2 = lerp_color(th.panel, th.accent2, 0.14)
    elif mode == "selected":
        c1 = lerp_color(th.panel, th.accent2, 0.14)
        c2 = lerp_color(th.panel, th.accent, 0.07)
    else:
        c1 = lerp_color(th.panel, th.ink_muted, 0.14)
        c2 = lerp_color(th.panel, th.bottom, 0.38)
    steps = 6
    sw = max(1, w // steps)
    for i in range(steps):
        t = i / max(1, steps - 1)
        xx = x + i * sw
        if i == steps - 1: ww = x + w - xx
        else: ww = sw + 1
        if ww <= 0: continue
        fill_rect(r, xx, y, ww, h, lerp_color(c1, c2, t))
def ring(r, x, y, w, h, c_top, c_bottom, c_side=None):
    if w <= 0 or h <= 0: return
    c_side = c_side or lerp_color(c_top, c_bottom, 0.5)
    fill_rect(r, x, y, w, 1, c_top)
    fill_rect(r, x, y + h - 1, w, 1, c_bottom)
    if h > 2:
        fill_rect(r, x, y + 1, 1, h - 2, c_side)
        fill_rect(r, x + w - 1, y + 1, 1, h - 2, c_side)
def double_bevel(r, x, y, w, h, th, t=2):
    if EDGE_TINT:
        lum = (EDGE_TINT[0] * 299 + EDGE_TINT[1] * 587 + EDGE_TINT[2] * 114) // 1000
        if lum < 96:
            light = lerp_color(EDGE_TINT, (250, 252, 255), 0.78)
            mid   = lerp_color(EDGE_TINT, (250, 252, 255), 0.42)
            dark  = lerp_color(EDGE_TINT, (250, 252, 255), 0.18)
        else:
            light = lerp_color(EDGE_TINT, (255, 255, 255), 0.40)
            mid   = tuple(EDGE_TINT)
            dark  = lerp_color(EDGE_TINT, (18, 20, 26), 0.38)
    else:
        light = lerp_color(th.panel, th.ink_muted, 0.32)
        mid   = light
        dark  = lerp_color(th.panel_edge, th.bottom, 0.50)
    ring(r, x, y, w, h, light, mid)
    if t >= 2:
        ring(r, x + 1, y + 1, w - 2, h - 2,
             mid, lerp_color(mid, th.panel, 0.45))
    ring(r, x + t, y + t, w - 2 * t, h - 2 * t,
         lerp_color(dark, th.panel, 0.25),
         dark)
    if t >= 2:
        ring(r, x + t + 1, y + t + 1, w - 2 * (t + 1), h - 2 * (t + 1),
             dark,
             lerp_color(dark, th.bottom, 0.30))
```

### ⚡ [Anúbis] `doxoade/tools/benzaiten_gui/softclub/notes_app.py`
- **Complexity:** 122 | **Status:** stable
- **Functions:** _mem_put, _dbg, _cache_path, _load_or_render, _glass_rects, _note_detail, _agenda_cached, run_notes_gui, load_notes, paint, request_paint, flush_paint, _bg_pump, _sheen_tick, draw_ui, _save_prefs_now, _sync_win_title, _note_path, _sync_external, _invalidate_detail, _close_confirm, _confirm_key, _post_key, on_key, handle_resize, handle_drop, _open_current_note, _in_editor, _tb_hit, _editor_cell, handle_click, handle_mouse, _visual_lines, _pote_path, load_pote, _adopt_bg, _rot_pick, _bg_next, save_pote, _sync_pote, handle_drop, _in
- **⚠️ Technical Debt:** 0 tags, 5 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import os
import sys
import hashlib
import traceback
import threading
import time
from pathlib import Path
from .renderer import SoftRenderer
from .bg_gen import render_background
from .palette import THEMES, photo_theme_for
from . import kit
from .editor_input import make_on_key, sel_range, save_note
from . import bg_image
from . import bg_rotator
from . import calendar_view as calv
from .events import EventBus
from doxoade.tools.filesystem import _find_project_root
_MEM_CACHE = {}
def _mem_put(name, data):
    _MEM_CACHE[name] = data
    while len(_MEM_CACHE) > 3: _MEM_CACHE.pop(next(iter(_MEM_CACHE)))
TOPBAR_H, STATUS_H = 30, 24
SIDE_W = 230
POTE_W = 250
LINE_H = 20
OLD_HELP_LINES = [
    ('SOFTCLUB — GUIA RÁPIDO', 'title'),
    ('NAV    ↑/↓ notas · ENTER editar · h/? ajuda', ''),
    ('       t tema · r seed · q sair', ''),
    ('EDIT   setas movem · digitar edita a linha', ''),
    ('       ENTER nova linha · CTRL+L linha abaixo', ''),
    ('       CTRL+S salvar · ESC sair (pergunta se sujo)', ''),
    ('       SHIFT+setas seleciona', ''),
    ('       CTRL+C copiar · CTRL+X cortar · CTRL+V colar', ''),
    ('       CTRL+D apagar seleção/linha · TAB foca o pote', ''),
    ('POTE   digitar/BACKSPACE edita · CTRL+V cola · TAB volta', ''),
    ('F1     abre/fecha esta ajuda', ''),
    ('NOTAS  CTRL+N nova · CTRL+W p/ lixeira (salva antes)', ''),
    ('       CTRL+R restaura · TAB editor→pote→lixeira', ''),
    ('       SHIFT+DEL purga (manual — preservação)', ''),
    ('STATUS ● não salvo · ↻ mudou fora (CTRL+S vence)', ''),
    ('FUNDO  b próximo fundo · drop adota + persiste', ''),
    ('       rotação auto 10 min de wallpaper/ (prefs: rotation_min)', ''),
    ('CAL    c/F2 abre/fecha · setas dia · [ ] mês', ''),
    ('       ENTER abre nota da tarefa · clique seleciona', ''),
    ('TBAR   prefs titlebar: title c/ {nota}/{tema} · border/caption/dark', ''),
]
HELP_PAGES = [
    [
        ('SOFTCLUB — GUIA RÁPIDO (1/4)', 'title'),
        ('NAV    ↑/↓ notas · ENTER editar · q sair', ''),
        ('       t tema · r seed · h/? ajuda · F1 páginas', ''),
        ('EDIT   setas movem · digitar edita a linha', ''),
        ('       ENTER nova linha · CTRL+L linha abaixo', ''),
        ('       CTRL+S salvar · ESC sair (pergunta se sujo)', ''),
        ('MOUSE  clique foca painel · posiciona cursor', ''),
        ('       arrastar seleciona · clique simples limpa', ''),
    ],
    [
        ('SELEÇÃO & CLIPBOARD (2/4)', 'title'),
        ('SHIFT+setas seleciona · CTRL+A tudo', ''),
        ('CTRL+C copiar · CTRL+X cortar · CTRL+V colar', ''),
        ('CTRL+D apaga seleção/linha', ''),
        ('CTRL+Z undo · CTRL+Y redo (editor e pote)', ''),
        ('POTE   TAB foca · digitar edita · CTRL+V cola', ''),
        ('       persiste sozinho em .doxoade/note/.pote.md', ''),
    ],
    [
        ('NOTAS & LIXEIRA (3/4)', 'title'),
        ('CTRL+N nova nota (input na statusbar)', ''),
        ('CTRL+W manda p/ lixeira (salva antes)', ''),
        ('CTRL+R restaura · TAB editor→pote→lixeira', ''),
        ('SHIFT+DEL purga (manual — preservação)', ''),
        ('STATUS ● não salvo · ↻ mudou fora (CTRL+S vence)', ''),
    ],
    [
        ('FUNDO & CALENDÁRIO (4/4)', 'title'),
        ('FUNDO  drop adota + persiste · b próximo', ''),
        ('       rotação auto 10 min de wallpaper/', ''),
        ('CAL    F2 abre/fecha · setas dia · [ ] mês', ''),
        ('       ENTER abre nota da tarefa · clique seleciona', ''),
        ('TBAR   arrastar move · 2x clique maximiza · – □ ✕', ''),
    ],
]
HELP_LINES = HELP_PAGES[0]   
SOFTCLUB_DEBUG = os.environ.get("SOFTCLUB_DEBUG") == "1"
def _dbg(msg):
    if SOFTCLUB_DEBUG:
        sys.stderr.write(f"[SOFTCLUB-DEBUG] {msg}\n")
        sys.stderr.flush()
def _cache_path(theme_name, w, h, seed, key):
    d = Path(_find_project_root(os.getcwd())) / '.doxoade' / 'benzaiten' / 'softclub'
    d.mkdir(parents=True, exist_ok=True)
    return d / f'scb_{theme_name}_{w}x{h}_{seed}_{key}.raw'
def _load_or_render(theme_name, w, h, seed):
    theme = THEMES[theme_name if theme_name in THEMES else 'night']
    key = hashlib.sha256(repr(theme).encode()).hexdigest()[:8]
    p = _cache_path(theme_name, w, h, seed, key)
    need = w * h * 4
    hit = _MEM_CACHE.get(p.name)
    if hit is not None and len(hit) == need: return hit
    if p.exists() and p.stat().st_size == need:
        _dbg(f"cache hit: {p.name}")
        _mem_put(p.name, p.read_bytes())
        return _MEM_CACHE[p.name]
    _dbg(f"rendering {w}x{h} seed={seed}")
    bgra = render_background(theme, w, h, seed, bgra=True)
    _mem_put(p.name, bgra)
    try:
        p.write_bytes(bgra)
        _dbg(f"cached: {p.name}")
    except OSError as e: _dbg(f"cache write failed: {e}")
    return bgra
def _glass_rects(W, H):
    return [
        (0, 0, W, TOPBAR_H),
        (0, TOPBAR_H, SIDE_W, H - TOPBAR_H - STATUS_H),
        (W - POTE_W, TOPBAR_H, POTE_W, H - TOPBAR_H - STATUS_H),
        (0, H - STATUS_H, W, STATUS_H),
    ]
_DETAIL_CACHE = {}
_AGENDA_CACHE = {}
def _note_detail(root_s, name):
    now = time.time()
    key = (root_s, name)
    hit = _DETAIL_CACHE.get(key)
    if hit is not None and now - hit[0] < 2.0: return hit[1]
    from doxoade.commands.note_systems.note_api import api_get_note
    val = api_get_note(root_s, name)
    _DETAIL_CACHE[key] = (now, val)
    return val
def _agenda_cached(root_s):
    now = time.time()
    hit = _AGENDA_CACHE.get(root_s)
    if hit is not None and now - hit[0] < 2.0: return hit[1]
    from doxoade.commands.note_systems.note_api import api_agenda
    val = api_agenda(root_s)
    _AGENDA_CACHE[root_s] = (now, val)
    return val
def run_notes_gui(root, theme_name='night', seed=7, width=800, height=600):
    from . import prefs as _sc_prefs
    _pf = _sc_prefs.load_prefs(root)
    theme_name = _pf.get('theme', theme_name)
    seed = _pf.get('seed', seed)
    bg_image.set_prefs_bg(_pf.get('bg_path'))
    if os.environ.get('DXGUI_VERBOSE') == '1': print(f'[SOFTCLUB] run_notes_gui pid={os.getpid()} theme={theme_name}')
    _dbg("starting run_notes_gui")
    r = SoftRenderer('SoftClub Notes', width, height)
    _tb_cfg = _pf.get('titlebar') or {}
    _frameless = _tb_cfg.get('style', 'custom') != 'native'
    if _frameless: r.set_frameless(1)
    _dbg(f"renderer created: {r}")
    bg_image.set_repaint_fn(getattr(r, "request_repaint_safe", r.request_repaint))
    try:
        try:
            cw, ch = r.client_size()
            _dbg(f"client_size: {cw}x{ch}")
        except Exception as e:
            _dbg(f"client_size failed: {e}")
            cw, ch = width, height
        state = {
            'theme': theme_name if theme_name in THEMES else 'night',
            'seed': seed,
            'size': (cw or width, ch or height),
            'notes': [], 'sel': 0,
            'mode': 'nav',                                   
            'edit_lines': [],
            'edit_cursor_line': 0, 'edit_cursor_col': 0,
            'edit_selection_start': None,
            'dirty': False,
            'pote_lines': [], 'pote_w': POTE_W,
            'pote_cursor_line': 0, 'pote_cursor_col': 0,
            'focus': 'editor',                               
            '_frameless': _frameless, '_tb_cfg': _tb_cfg, '_tb_btns': {},
        }
        bus = EventBus()
        state['_paint_requested'] = False
        state['_paint_reason'] = 'init'
        def load_notes():
            from doxoade.commands.note_systems.note_api import api_list_notes
            try: state['notes'] = api_list_notes(str(root))
            except Exception as e:
                _dbg(f"load_notes failed: {e}")
                state['notes'] = []
            try:
                from doxoade.commands.note_systems.note_api import api_list_trash
                state['trash'] = api_list_trash(str(root))
            except Exception: state['trash'] = []
        if state['sel'] >= len(state['notes']) and state['notes']: state['sel'] = 0
        def paint(w=None, h=None):
            w = w or state['size'][0]
            h = h or state['size'][1]
            state['size'] = (w, h)
            th = THEMES[state['theme']]
            photo = False
            if bg_image.custom_active():
                pal = bg_image.get_image_palette()
                if pal:
                    _ = photo_theme_for(state['theme'], pal)  
                    dom = pal.get('dominant') or [pal.get('avg', (128, 128, 128))]
                    kit.EDGE_TINT = tuple(int(c) for c in dom[0])
                else: kit.EDGE_TINT = None
            if bg_image.custom_active():
                variant = 'night' if state['theme'] == 'night' else 'day'
                res = bg_image.render_full(w, h, variant)
                if res is None:
                    bgra = _load_or_render(state['theme'], w, h, state['seed'])
                    r.present(bgra, w, h)
                    bg_image.note_presented(bgra, w, h)
                else:
                    bgra, bw, bh = res
                    r.present(bgra, bw, bh)
                draw_ui()
                _sync_win_title()
                return
            bgra = _load_or_render(state['theme'], w, h, state['seed'])
            r.present(bgra, w, h)
            draw_ui()
            _sync_win_title()
        def request_paint(reason="ui"):
            state['_paint_requested'] = True
            state['_paint_reason'] = reason
        def flush_paint():
            if state.pop('_paint_requested', False):
                paint()
                bus.emit("paint:frame", state.get('_paint_reason', 'ui'))
        def _bg_pump():
            request_paint('bg')
            flush_paint()
        r.on_repaint(_bg_pump)
        def _sheen_tick():
            while True:
                time.sleep(0.1)
                r.request_repaint_safe()
        if kit.FX_ENABLED: threading.Thread(target=_sheen_tick, daemon=True).start()
        def draw_ui():
            from doxoade.commands.note_systems.note_api import api_get_note, api_agenda
            from doxoade.commands.note_systems.agenda import classify_when, _MARK
            th = THEMES[state['theme']]
            photo = False
            pal = None
            if bg_image.custom_active():
                pal = bg_image.get_image_palette()
                if pal:
                    th = photo_theme_for(state['theme'], pal)
                    photo = True
            W, H = state['size']
            kit.GLASS_PAL = pal if photo else None
            kit.GLASS_BORDERS_ONLY = photo
            notes = state['notes']
            focus = state.get('focus', 'editor')
            night = state['theme'] == 'night'
            tb_cfg = _pf.get('titlebar') or {}
            tb_dark = tb_cfg.get('dark')
            tb_border = tuple(tb_cfg['border']) if tb_cfg.get('border') else th.panel_edge
            tb_caption = tuple(tb_cfg['caption']) if tb_cfg.get('caption') else th.panel
            if tb_dark is None: tb_dark = night
            tb_key = (state['theme'], bool(photo), tb_border, tb_caption, bool(tb_dark))
            if state.get('_tb_key') != tb_key:
                state['_tb_key'] = tb_key
                r.style_titlebar(bool(tb_dark), tb_border, tb_caption)
            pivot_bg   = (100, 80, 100)  if night else (180, 200, 220)
            pivot_fg   = (235, 238, 246) if night else (34, 42, 54)
            sel_bg     = (70, 95, 130)   if night else (150, 175, 210)
            cursor_rgb = th.accent2 if night else th.accent
            kit.panel_gradient(r, 0, 0, W, TOPBAR_H, th, steps=5)
            tb = state.get('_tb_cfg') or {}
            nota = notes[state['sel']]['name'] if notes else '—'
            tpl = tb.get('title') or 'softclub · {nota}'
            icon = tb.get('icon') or '✎'
            title = (tpl.replace('{nota}', nota).replace('{tema}', state['theme'])
                     + ('  ●' if state.get('dirty') else '')
                     + ('  ↻' if state.get('external') else ''))
            kit.draw_text(r, 10, 8, f'{icon} {title}',
                          th.ink if photo else th.accent2, 14, 2)
            if state.get('_frameless'):
                bw = 34
                btns = {'min':   (W - 3 * bw, 0, bw, TOPBAR_H),
                        'max':   (W - 2 * bw, 0, bw, TOPBAR_H),
                        'close': (W - bw,     0, bw, TOPBAR_H)}
                state['_tb_btns'] = btns
                hov = state.get('_tb_hover')
                for name, (bx, by, bw2, bh2) in btns.items():
                    if hov == name:
                        if name == 'close':
                            kit.fill_rect(r, bx, by + 1, bw2, bh2 - 1,
                                          (196, 72, 72) if night else (206, 84, 84))
                        else:
                            kit.fill_rect(r, bx, by + 1, bw2, bh2 - 1,
                                          kit.lerp_color(th.panel_edge, (250, 252, 255), 0.25))
                    kit.ring(r, bx, by + 1, bw2, bh2 - 2,
                             kit.lerp_color(th.panel, th.ink_muted, 0.30), th.bottom)
                kit.draw_text(r, W - 3 * bw + 12, 7, '–', th.ink, 14, 1)
                kit.draw_text(r, W - 2 * bw + 11, 7, '□', th.ink, 12, 1)
                kit.draw_text(r, W - bw + 11, 7, '✕',
                              (250, 240, 240) if hov == 'close' else (226, 106, 106), 13, 1)
            else:
                kit.draw_text(r, W - 110, 9,
                              state['theme'] + ('·foto' if photo else ''),
                              th.ink_muted, 12, 1)
            kit.panel_gradient(r, 0, TOPBAR_H, SIDE_W, H - TOPBAR_H - STATUS_H, th, steps=8)
            for i, n in enumerate(notes[:24]):
                y = TOPBAR_H + 10 + i * LINE_H
                if i == state['sel']:
                    kit.fill_rect(r, 2, y - 4, SIDE_W - 4, 18, th.panel_edge)
                    kit.draw_text(r, 10, y - 1, n['name'], th.ink, 13, 1)
                else: kit.draw_text(r, 10, y - 1, n['name'], th.ink_muted, 13, 1)
            ty_tr = TOPBAR_H + 10 + min(len(notes), 24) * LINE_H + 8
            trash = state.get('trash') or []
            kit.draw_text(r, 10, ty_tr, f'lixeira ({len(trash)})',
                          th.accent2 if state.get('focus') == 'trash' else th.ink_muted, 12, 2)
            ty_tr += 16
            for i, t in enumerate(trash[:8]):
                if state.get('focus') == 'trash' and i == state.get('trash_sel', 0):
                    kit.fill_rect(r, 2, ty_tr - 3, SIDE_W - 4, 15, th.panel_edge)
                    kit.draw_text(r, 10, ty_tr, t['name'], th.ink, 12, 1)
                else: kit.draw_text(r, 10, ty_tr, t['name'], th.ink_muted, 12, 1)
                ty_tr += 15
            x0 = SIDE_W + 14
            pote_w = state.get('pote_w', POTE_W)
            band_w = W - pote_w - x0 + 5
            if notes and state['sel'] < len(notes):
                note_name = notes[state['sel']]['name']
                y = TOPBAR_H + 12
                kit.draw_text(r, x0, y, note_name, th.accent, 15, 1)
                y += 24
                if state['mode'] == 'nav':
                    det = _note_detail(str(root), note_name)
                    for line in (det.get('lines') or [])[:20]:
                        kit.draw_text(r, x0, y, line[:92], th.ink, 13, 1)
                        y += 17
                    ag = _agenda_cached(str(root))
                    y += 12
                    kit.draw_text(r, x0, y, 'agenda', th.accent2, 13, 2)
                    y += 18
                    for t in ag['tasks'][:5]:
                        mark = _MARK[classify_when(t['when'], t.get('done'))]
                        kit.draw_text(r, x0, y, f"{mark} {t['when']}  {t['text'][:58]}",
                                      th.ink_muted, 12, 1)
                        y += 16
                else:
                    edit_lines = state.get('edit_lines', [])
                    cur = state.get('edit_cursor_line', 0)
                    cur_col = state.get('edit_cursor_col', 0)
                    wrap = state.get('wrap', True)
                    wrap_w = max(24, (band_w - 16) // 7)
                    visual = []
                    for ali, line in enumerate(edit_lines):
                        if wrap and len(line) > wrap_w:
                            for s in range(0, len(line), wrap_w): visual.append((ali, line[s:s + wrap_w], s))
                        else: visual.append((ali, line, 0))
                    max_lines = (H - TOPBAR_H - STATUS_H - 40) // 17
                    cv = next((i for i, v in enumerate(visual) if v[0] == cur
                               and v[2] <= cur_col <= v[2] + len(v[1])), min(cur, len(visual) - 1))
                    scroll = state.get('scroll_v', 0)
                    if cv < scroll: scroll = cv
                    if cv >= scroll + max_lines: scroll = cv - max_lines + 1
                    state['scroll_v'] = max(0, scroll)
                    sel = sel_range(state)
                    for i, (ali, chunk, start_col) in enumerate(visual[scroll:scroll + max_lines]):
                        vi = scroll + i
                        row_y = y
                        chunk_end = start_col + len(chunk)
                        is_current = (ali == cur and focus != 'pote')
                        is_selected = bool(sel and sel[0][0] <= ali <= sel[1][0])
                        if is_current: kit.line_gradient(r, x0 - 5, row_y - 3, band_w, 17, th, mode='active')
                        elif is_selected: kit.fill_rect(r, x0 - 5, row_y - 3, band_w, 17, sel_bg)
                        if is_current:
                            kit.draw_text(r, x0, row_y, chunk, pivot_fg, 13, 1)
                            caret_here = (start_col <= cur_col < chunk_end
                                          or (cur_col == chunk_end and vi == len(visual) - 1))
                            if caret_here:
                                prefix = chunk[:max(0, cur_col - start_col)]
                                px_ = kit.measure_text(r, prefix, 13, 1)
                                kit.fill_rect(r, x0 + max(0, px_) + 1, row_y - 1, 2, 14, cursor_rgb)
                        else: kit.draw_text(r, x0, row_y, chunk, th.ink, 13, 1)
                        y += 17
            pote_x = W - pote_w
            if focus == 'pote':
                kit.panel_gradient(r, pote_x, TOPBAR_H, pote_w, H - TOPBAR_H - STATUS_H,
                       th, steps=8, edge=th.accent)
                kit.draw_text(r, pote_x + 10, TOPBAR_H + 10, 'POTE (FOCO)', th.accent2, 14, 2)
            else:
                kit.panel_gradient(r, pote_x, TOPBAR_H, pote_w, H - TOPBAR_H - STATUS_H,
                       th, steps=8)
                kit.draw_text(r, pote_x + 10, TOPBAR_H + 10, 'pote', th.ink_muted, 14, 1)
            y = TOPBAR_H + 30
            pl = state.get('pote_lines', [])
            p_a = state.get('pote_selection_start')
            p_c = (state.get('pote_cursor_line', 0), state.get('pote_cursor_col', 0))
            p_lo, p_hi = (min(p_a, p_c), max(p_a, p_c)) if p_a else (None, None)
            for i, line in enumerate(pl[:20]):
                if p_lo is not None and p_lo[0] <= i <= p_hi[0]:
                    kit.fill_rect(r, pote_x + 5, y - 3, pote_w - 10, 15, sel_bg)
                    kit.draw_text(r, pote_x + 10, y, line[:30], th.ink, 12, 1)
                elif focus == 'pote' and i == state.get('pote_cursor_line', 0):
                    kit.fill_rect(r, pote_x + 5, y - 3, pote_w - 10, 15, pivot_bg)
                    kit.draw_text(r, pote_x + 10, y, line[:30], pivot_fg, 12, 1)
                else:
                    kit.draw_text(r, pote_x + 10, y, f"{i+1:>2}. {line[:30]}",
                                  th.ink_muted, 12, 1)
                y += 15
            kit.panel_gradient(r, 0, H - STATUS_H, W, STATUS_H, th, steps=4)
            if state['mode'] == 'edit':
                hints = (f"Ln {state.get('edit_cursor_line', 0)+1}, "
                         f"Col {state.get('edit_cursor_col', 0)+1} · ESC salvar · "
                         f"↑↓←→ · Tab pote · Ctrl+S/L/C/V/X/D")
            else: hints = '↑/↓ notas · ENTER editar · t tema · r seed · q sair'
            if state['mode'] == 'new': hints = f"nova nota: {state.get('new_buffer', '')}█  (ENTER cria · ESC cancela)"
            elif state.get('focus') == 'trash':
                hints = ('LIXEIRA ↑/↓ · ENTER/Ctrl+R restaura · '
                         'SHIFT+DEL purga · TAB volta')
            kit.draw_text(r, 10, H - STATUS_H + 6, hints, th.ink_muted, 12, 1)
            if state.get('mode') == 'confirm':
                kit.panel_gradient(r, W // 2 - 200, H // 2 - 46, 400, 92, th,
                                     solid=True, edge=th.panel_edge)
                kit.draw_text(r, W // 2 - 180, H // 2 - 28,
                                'salvar alterações?  y / N', (232, 170, 0), 15, 1)
                kit.draw_text(r, W // 2 - 180, H // 2 + 2,
                                'y salva · N descarta · ESC cancela',
                                th.ink_muted, 12, 1)
            if state.get('show_help'):
                pages = HELP_PAGES
                pg = max(0, min(state.get('help_page', 0), len(pages) - 1))
                hw = min(720, W - 60)
                hh = 300
                hx = (W - hw) // 2
                hy = (H - hh) // 2
                kit.panel_gradient(r, hx, hy, hw, hh, th, steps=8, edge=th.accent, solid=True)
                ty = hy + 12
                for txt, kind in pages[pg]:
                    if kind == 'title':
                        kit.draw_text(r, hx + 16, ty, txt, th.accent2, 15, 2)
                        ty += 26
                    else:
                        kit.draw_text(r, hx + 16, ty, txt, th.ink, 12, 1)
                        ty += 21
                kit.draw_text(r, hx + 16, hy + hh - 24,
                              f'←/→ página {pg + 1}/{len(pages)} · F1 fecha',
                              th.ink_muted, 11, 1)
            if state.get('show_cal'):
                ag = _agenda_cached(str(root))
                tbd = {}
                for t in ag.get('tasks', []): tbd.setdefault(t.get('when'), []).append(t)
                cx, cy, cw2, ch2 = calv.cal_rect(W, H, state.get('pote_w', POTE_W))
                calv.draw_calendar(r, cx, cy, cw2, ch2, state, th, tbd)
        def _save_prefs_now():
            try:
                _sc_prefs.save_prefs(root, {
                    'theme': state['theme'], 'seed': state['seed'],
                    'bg_path': _pf.get('bg_path'),
                })
            except Exception as e: _dbg(f'prefs save falhou: {e}')
        def _sync_win_title():
            tb_cfg = _pf.get('titlebar') or {}
            tpl = tb_cfg.get('title') or '📝 softclub · {nota}'
            nota = state['notes'][state['sel']]['name'] if state['notes'] else '—'
            t = tpl.replace('{nota}', nota).replace('{tema}', state['theme'])
            if state.get('dirty'): t = '● ' + t
            if t != state.get('_win_title'):
                state['_win_title'] = t
                r.set_title(t)
        def _note_path():
            if not state.get('notes'): return None
            try:
                from doxoade.commands.note_systems.note_cmd import _note_dir, _slug
                name = state['notes'][state['sel']]['name']
                return _note_dir(Path(root)) / ('%s.md' % _slug(name))
            except Exception: return None
        def _sync_external():
            p = _note_path()
            if p is None:
                state['external'] = False
                return
            try: m = p.stat().st_mtime
            except OSError:
                state['external'] = False
                return
            if not state.get('dirty'):
                state['external'] = False
                state['note_mtime'] = m
            else:
                base = state.get('note_mtime')
                state['external'] = bool(base is not None and m != base)
        def _invalidate_detail():
            if state.get('notes'): _DETAIL_CACHE.pop((str(root), state['notes'][state['sel']]['name']), None)
        def _close_confirm(apply):
            act = state.get('confirm_action')
            state['confirm_action'] = None
            if act == 'exit_edit':
                state['mode'] = 'nav'
                state['edit_selection_start'] = None
                if not apply and state.get('notes'):
                    _invalidate_detail()
                    det = _note_detail(str(root), state['notes'][state['sel']]['name'])
                    state['edit_lines'] = det.get('lines') or ['']
            else: state['mode'] = 'edit'
            _sync_external()
        def _confirm_key(vk, text):
            if text in ('y', 'Y'):
                save_note(root, state)
                _close_confirm(apply=True)
            elif text in ('n', 'N'):
                state['dirty'] = False
                _close_confirm(apply=False)
            elif vk == 0x1B:
                state['confirm_action'] = None
                state['mode'] = 'edit'
        _last_pref = {'theme': state['theme'], 'seed': state['seed']}
        def _post_key():
            if (state['theme'] != _last_pref['theme']
                    or state['seed'] != _last_pref['seed']):
                _last_pref['theme'], _last_pref['seed'] = state['theme'], state['seed']
                _save_prefs_now()
            _sync_external()
        _raw_on_key = make_on_key(state, r, root, request_paint, load_notes)
        def on_key(vk, text):
            bus.emit("input:key", {"vk": vk, "text": text})
            state['_paint_requested'] = False
            try:
                if state.get('mode') == 'confirm':
                    _confirm_key(vk, text)
                    return
                if (state.get('mode') == 'edit' and state.get('dirty')
                        and state.get('focus') == 'editor' and vk == 0x1B):
                    state['confirm_action'] = 'exit_edit'
                    state['mode'] = 'confirm'
                    return
                _raw_on_key(vk, text)
            finally:
                _post_key()
                _sync_pote()
                flush_paint()
        def handle_resize(w, h):
            try:
                state['size'] = (w, h)
                request_paint("resize")
                flush_paint()
            except Exception as e: _dbg(f"resize paint failed: {e}")
        def handle_drop(path):
            _dbg(f'drop handle: {path!r}')
            _adopt_bg(path)
            bus.emit('bg:dropped', {'path': path})
            w, h = state['size']
            variant = 'night' if state['theme'] == 'night' else 'day'
            bg_image.fade_to_path(str(path), w, h, variant)
            request_paint('drop')
        def _open_current_note():
            if not state['notes']: return
            from doxoade.commands.note_systems.note_api import api_get_note
            det = api_get_note(str(root), state['notes'][state['sel']]['name'])
            state['edit_lines'] = det.get('lines') or ['']
            state['mode'] = 'edit'
            state['edit_cursor_line'] = 0
            state['edit_cursor_col'] = 0
            state['edit_selection_start'] = None
            state['focus'] = 'editor'
        def _in_editor(x, y):
            W, H = state['size']
            pote_x = W - state.get('pote_w', POTE_W)
            return (SIDE_W <= x < pote_x) and (TOPBAR_H <= y < H - STATUS_H)
        def _tb_hit(x, y):
            for name, (bx, by, bw2, bh2) in (state.get('_tb_btns') or {}).items():
                if bx <= x < bx + bw2 and by <= y < by + bh2: return name
            return None
        def _editor_cell(x, y):
            y0 = TOPBAR_H + 36
            x0 = SIDE_W + 14
            visual = _visual_lines()
            if not visual: return 0, 0
            scroll = state.get('scroll_v', 0)
            vi = max(0, min((y - y0) // 17 + scroll, len(visual) - 1))
            ali, scol, clen = visual[vi]
            return ali, scol + max(0, min(clen, (x - x0) // 8))
        _md = {'cell': None}
        def handle_click(x, y):
            W, H = state['size']
            pote_x = W - state.get('pote_w', POTE_W)
            if y < TOPBAR_H and state.get('_frameless'):
                btns = state.get('_tb_btns') or {}
                def _in(rc): return rc and rc[0] <= x < rc[0] + rc[2] and rc[1] <= y < rc[1] + rc[3]
                if _in(btns.get('close')): r.win_close(); return
                if _in(btns.get('max')): r.win_maximize(); return
                if _in(btns.get('min')): r.win_minimize(); return
                now = time.time()
                last = state.get('_tb_last_click')
                if last and (now - last[0]) < 0.35 and abs(last[1] - x) < 8 \
                        and abs(last[2] - y) < 8:
                    state['_tb_last_click'] = None
                    r.win_maximize(); return
                state['_tb_last_click'] = (now, x, y)
                if y < TOPBAR_H:
                    hit = _tb_hit(x, y)
                    if hit == 'close': r.win_close(); return
                    if hit == 'max': r.win_maximize(); return
                    if hit == 'min': r.win_minimize(); return
                r.start_drag(); return
            if state.get('show_cal'):
                cx, cy, cw2, ch2 = calv.cal_rect(W, H, state.get('pote_w', POTE_W))
                if cx <= x < cx + cw2 and cy <= y < cy + ch2:
                    iso = calv.hit_day(cx, cy, cw2, x, y, state)
                    if iso:
                        state['cal_sel'] = iso
                        state['focus'] = 'cal'
                    request_paint('cal'); flush_paint()
                    return
            if _in_editor(x, y) or y < TOPBAR_H or y >= H - STATUS_H: return
            if x < SIDE_W:
                ty_tr = TOPBAR_H + 10 + min(len(state['notes']), 24) * LINE_H + 8
                if y < ty_tr:
                    i = (y - (TOPBAR_H + 6)) // LINE_H
                    if 0 <= i < len(state['notes']):
                        state['sel'] = i
                        state['focus'] = 'editor'
                        if state['mode'] == 'edit': _open_current_note()
                else:
                    ti = int((y - (ty_tr + 16)) // 15)
                    trash = state.get('trash') or []
                    if 0 <= ti < min(len(trash), 8):
                        state['focus'] = 'trash'
                        state['trash_sel'] = ti
                request_paint('click'); flush_paint()
                return
            if x >= pote_x:
                state['focus'] = 'pote'
                lines = state.get('pote_lines', [])
                i = (y - (TOPBAR_H + 30)) // 15
                state['pote_cursor_line'] = max(0, min(i, len(lines) - 1)) if lines else 0
                state['pote_cursor_col'] = min(max(0, (x - (pote_x + 10)) // 8),
                                               len(lines[state['pote_cursor_line']]) if lines else 0)
                state['pote_selection_start'] = None
                request_paint('click'); flush_paint()
        def handle_mouse(x, y, buttons):
            if buttons == 0 and _md['cell'] is None:
                hov = _tb_hit(x, y) if (x >= 0 and y >= 0 and y < TOPBAR_H) else None
                if state.get('_tb_hover') != hov:
                    state['_tb_hover'] = hov
                    request_paint('hover'); flush_paint()
                return
            if buttons == 1 and _md['cell'] is None and not _in_editor(x, y): return
            if buttons == 1 and _md['cell'] is None:
                state['focus'] = 'editor'
                if state['mode'] == 'nav': _open_current_note()
                ali, col = _editor_cell(x, y)
                state['edit_cursor_line'], state['edit_cursor_col'] = ali, col
                state['edit_selection_start'] = (ali, col)
                _md['cell'] = (ali, col)
                request_paint('mouse'); flush_paint()
                return
            if buttons == 1 and _md['cell'] is not None:
                ali, col = _editor_cell(x, y)
                state['edit_cursor_line'], state['edit_cursor_col'] = ali, col
                if (ali, col) != _md['cell']: state['edit_selection_start'] = _md['cell']
                request_paint('mouse'); flush_paint()
                return
            if buttons == 0 and _md['cell'] is not None:
                ali, col = _editor_cell(x, y)
                if (ali, col) == _md['cell']: state['edit_selection_start'] = None
                _md['cell'] = None
                request_paint('mouse'); flush_paint()
        if hasattr(r, 'on_click'): r.on_click(handle_click)
        if hasattr(r, 'on_mouse'): r.on_mouse(handle_mouse)
        def _visual_lines():
            W, H = state['size']
            pote_w = state.get('pote_w', POTE_W)
            x0 = SIDE_W + 14
            band_w = W - pote_w - x0 + 5
            wrap_w = max(24, (band_w - 16) // 7)
            visual = []
            for ali, line in enumerate(state.get('edit_lines', [])):
                if state.get('wrap', True) and len(line) > wrap_w:
                    for s in range(0, len(line), wrap_w): visual.append((ali, s, min(wrap_w, len(line) - s)))
                else: visual.append((ali, 0, len(line)))
            return visual
        def _pote_path(): return Path(root) / '.doxoade' / 'note' / '.pote.md'
        def load_pote():
            try:
                p = _pote_path()
                state['pote_lines'] = (p.read_text(encoding='utf-8', errors='replace').splitlines()
                                       if p.exists() else [])
            except Exception: state['pote_lines'] = []
        def _adopt_bg(path):
            p = str(path)
            _pf['bg_path'] = p
            try:
                wp = str(bg_rotator.wallpaper_dir())
                if not p.startswith(wp):
                    ex = _pf.get('bg_extras') or []
                    if p not in ex:
                        ex.append(p)
                        _pf['bg_extras'] = ex
            except Exception: pass
            _save_prefs_now()
        def _rot_pick():
            pl = bg_rotator.playlist(_pf.get('bg_extras') or [])
            if not pl: return None
            cur = _pf.get('bg_path')
            idx = 0
            if cur:
                for i, p in enumerate(pl):
                    if str(p) == str(cur):
                        idx = (i + 1) % len(pl)
                        break
            return pl[idx]
        def _bg_next(path):
            if path is None: return
            _adopt_bg(path)
            w, h = state['size']
            variant = 'night' if state['theme'] == 'night' else 'day'
            bg_image.fade_to_path(str(path), w, h, variant)
        state['on_next_bg'] = lambda: _bg_next(_rot_pick())
        bg_rotator.start(_bg_next,
                         lambda: (_pf.get('bg_path'), _pf.get('bg_extras') or []),
                         interval_min=_pf.get('rotation_min', 10))
        def save_pote():
            try:
                p = _pote_path()
                p.parent.mkdir(parents=True, exist_ok=True)
                pl = state.get('pote_lines', [])
                p.write_text('\n'.join(pl) + ('\n' if pl else ''), encoding='utf-8')
            except Exception as e: _dbg(f'pote save failed: {e}')
        _pote_last = {'s': None}
        def _sync_pote():
            s = '\n'.join(state.get('pote_lines', []))
            if _pote_last['s'] is None:
                _pote_last['s'] = s
                return
            if s != _pote_last['s']:
                save_pote()
                _pote_last['s'] = s
        load_pote()
        if hasattr(r, 'on_resize'): r.on_resize(handle_resize)
        if hasattr(r, 'on_drop'):
            _orig_drop = handle_drop
            def handle_drop(path):
                _orig_drop(path)
                _pf['bg_path'] = bg_image.wanted_bg_path()
                _save_prefs_now()
            r.on_drop(handle_drop)
        r.on_key(on_key)
        if hasattr(r, 'on_click'): r.on_click(handle_click)
        if hasattr(r, 'on_mouse'): r.on_mouse(handle_mouse)
        load_notes()
        if not _pf.get('tutorial_seen'):
            try:
                from datetime import date as _d
                from doxoade.commands.note_systems.note_api import api_save_note, api_get_note
                nome = 'bem-vindo'
                if api_get_note(str(root), nome).get('error'):
                    hoje = _d.today().isoformat()
                    api_save_note(str(root), nome, f"""
Tudo aqui é markdown puro em .doxoade/note/ — legível no Notepad++
e no terminal (doxoade note).
[ ] {hoje} 
- NAV: ↑/↓ escolhe nota · ENTER edita · q sai
- EDIT: digite à vontade · CTRL+S salva · ESC sai (pergunta se sujo)
- pote: TAB foca o rascunho rápido (persiste sozinho)
- CTRL+N nova nota · CTRL+W lixeira (salva antes)
- CTRL+R restaura · SHIFT+DEL purga (só manual)
- arraste uma imagem p/ janela (b troca · rotação auto de wallpaper/)
- F2 calendário · ENTER na tarefa abre a nota dona
- arrastar a barra move · 2x clique maximiza
- prefs: titlebar.title com {{nota}}/{{tema}}
Apague esta nota quando quiser (CTRL+W). Boa! ✎
""")
                load_notes()
                names = [n['name'] for n in state['notes']]
                if nome in names: state['sel'] = names.index(nome)
                state['show_help'] = True
                state['help_page'] = 0
                _sc_prefs.save_prefs(root, {'tutorial_seen': True})
            except Exception as e: _dbg(f'tutorial falhou: {e}')
        _dbg("calling startup paint")
        request_paint("startup")
        flush_paint()
        _dbg("startup paint ok (present+draw_ui)")
        bus.emit("app:start", {"theme": state["theme"], "seed": state["seed"]})
        _dbg("calling r.run()")
        r.run()
        _dbg("r.run() returned")
    except BaseException as e:
        _dbg(f"EXCEPTION ({type(e).__name__}): {e}")
        _dbg(traceback.format_exc())
        raise
    finally:
        _dbg("finally block")
        try: r.quit()
        except Exception as e: _dbg(f"quit failed: {e}")
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/palette.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** _hx, _lerp, _darken, _lighten, _sat, build_photo_theme, photo_theme_for

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
from dataclasses import dataclass
def _hx(h: str):
    h = h.lstrip('
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
def _lerp(c1, c2, t): return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
_DARK  = (22, 24, 28)      
_LIGHT = (236, 240, 246)   
def _darken(c, t):  return _lerp(c, _DARK, t)
def _lighten(c, t): return _lerp(c, _LIGHT, t)
def _sat(c, t):
    m = (c[0] + c[1] + c[2]) / 3.0
    return tuple(max(0, min(255, int(m + (ch - m) * (1.0 + t)))) for ch in c)
def build_photo_theme(pal, base_name='day'):
    avg = tuple(pal.get('avg', (128, 128, 128)))
    dom = [tuple(c) for c in pal.get('dominant', [])] or [avg]
    vib = tuple(pal.get('vibrant', dom[0]))
    d2  = dom[1] if len(dom) > 1 else dom[0]
    if base_name == 'night':
        panel = (24, 28, 40)
        ink       = (226, 232, 242)            
        ink_muted = (148, 158, 176)
        accent    = _sat(_lerp(vib, _LIGHT, 0.30), 0.5)   
        accent2   = _sat(_lerp(d2,  _LIGHT, 0.45), 0.45)
        return Theme(
            name='night-foto',
            top=_darken(dom[0], 0.65),  bottom=_darken(dom[-1], 0.75),
            ink=ink, ink_muted=ink_muted,
            accent=accent, accent2=accent2,
            haze=_darken(avg, 0.80),
            panel=panel, panel_edge=_darken(panel, 0.35),
            horizon_light=_darken(avg, 0.60), horizon_dark=_darken(avg, 0.72),
            tubes=False,
        )
    panel = (206, 218, 234)
    ink       = (16, 24, 38)                   
    ink_muted = (44, 58, 78)
    accent    = _sat(_lerp(vib, _DARK, 0.45), 0.45)   
    accent2   = _sat(_lerp(d2,  _DARK, 0.55), 0.35)
    return Theme(
        name='day-foto',
        top=_sat(_lighten(dom[0], 0.28), 0.35),  bottom=_sat(_lighten(dom[-1], 0.14), 0.45),
        ink=ink, ink_muted=ink_muted,
        accent=accent, accent2=accent2,
        haze=_darken(avg, 0.70),
        panel=panel, panel_edge=_darken(panel, 0.22),
        horizon_light=_darken(avg, 0.30), horizon_dark=_darken(avg, 0.50),
        tubes=False,
    )
_PHOTO_CACHE = {}
def photo_theme_for(base_name, pal):
    key = (base_name, tuple(pal.get('avg', ())), tuple(pal.get('vibrant', ())))
    hit = _PHOTO_CACHE.get(key)
    if hit is None:
        hit = build_photo_theme(pal, base_name)
        _PHOTO_CACHE[key] = hit
    return hit
@dataclass(frozen=True)
class Theme:
    name: str
    top: tuple; bottom: tuple
    ink: tuple; ink_muted: tuple
    accent: tuple; accent2: tuple
    haze: tuple; panel: tuple; panel_edge: tuple
    horizon_light: tuple; horizon_dark: tuple
    tubes: bool = False
DAY = Theme(
    name='day',
    top=_hx('b9d4f0'), bottom=_hx('72a3d6'),          
    ink=_hx('2a4f75'), ink_muted=_hx('202e3d'),
    accent=_hx('092542'), accent2=_hx('0c5b6b'),
    haze=_hx('000000'), panel=_hx('92b3d6'), panel_edge=_hx('7e9dbd'),
    horizon_light=_hx('677c91'), horizon_dark=_hx('21374f'),
    tubes=False,
)
NIGHT = Theme(
    name='night',
    top=_hx('1b1c24'), bottom=_hx('0b0c17'),         
    ink=_hx('a8aabd'), ink_muted=_hx('888dbd'),
    accent=_hx('D9975F'), accent2=_hx('9CCFAF'),     
    haze=_hx('000000'), panel=_hx('414c57'), panel_edge=_hx('34404d'),
    horizon_light=_hx('262730'), horizon_dark=_hx('3a3b47'),
    tubes=True,
)
THEMES = {'day': DAY, 'night': NIGHT}
```

### ⚡ [Hades] `doxoade/tools/benzaiten_gui/softclub/prefs.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** _prefs_path, load_prefs, save_prefs

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from pathlib import Path
_DEFAULTS = {'theme': 'night', 'seed': 7, 'bg_path': None,
             'bg_extras': [], 'rotation_min': 10}
def _prefs_path(root) -> Path: return Path(root) / '.doxoade' / 'note' / 'gui_prefs.json'
def load_prefs(root) -> dict:
    data = dict(_DEFAULTS)
    try:
        p = _prefs_path(root)
        if p.exists(): data.update(json.loads(p.read_text(encoding='utf-8')))
    except Exception: pass
    return data
def save_prefs(root, prefs: dict) -> bool:
    try:
        p = _prefs_path(root)
        p.parent.mkdir(parents=True, exist_ok=True)
        merged = dict(_DEFAULTS)
        try:
            if p.exists(): merged.update(json.loads(p.read_text(encoding='utf-8')))
        except Exception: pass
        merged.update(prefs)
        tmp = p.with_suffix('.tmp')
        tmp.write_text(json.dumps(merged, ensure_ascii=False, indent=2),
                       encoding='utf-8')
        tmp.replace(p)
        return True
    except Exception: return False
```

### ⚡ [Anúbis] `doxoade/tools/benzaiten_gui/softclub/preview.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** generate_previews

```python
# -*- coding: utf-8 -*-
import hashlib
from pathlib import Path
from .bg_gen import render_background, save_png
from .palette import THEMES
def generate_previews(out_dir, width=800, height=600, seed=7):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    made = []
    for name, theme in THEMES.items():
        key = hashlib.sha256(repr(theme).encode()).hexdigest()[:8]
        raw_path = out / f"sc_{name}_{width}x{height}_{seed}_{key}.raw"
        if raw_path.exists(): buf = raw_path.read_bytes()          
        else:
            buf = render_background(theme, width, height, seed)
            raw_path.write_bytes(buf)
        p = out / f'softclub_{name}.png'
        save_png(p, buf, width, height)
        made.append(p)
    return made
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/softclub/renderer.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** _load_lib, __init__, client_size, on_resize, present, on_key, on_drop, on_click, on_mouse, style_titlebar, set_frameless, win_minimize, win_maximize, win_close, start_drag, set_title, request_repaint, request_repaint_safe, on_repaint, _install_subclass, run, quit, _wrap, _wrap, _wrap, _wrap, _wrap, _proc

```python
# -*- coding: utf-8 -*-
import ctypes, sys, os
from pathlib import Path
from doxoade.tools.filesystem import _find_project_root
KEY_CB = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_char_p)
RESIZE_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int)
CLICK_CB = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int)
MOUSE_CB = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int, ctypes.c_int)
_WM_APP_REPAINT = 0x0400 + 92
def _load_lib():
    root = Path(_find_project_root(os.getcwd()))
    bin_dir = root / '.doxoade' / 'benzaiten'
    lib_path = bin_dir / ('dxgui.dll' if sys.platform == 'win32' else 'libdxgui.so')
    if not lib_path.exists(): raise FileNotFoundError('Motor Benzaiten não compilado. Rode: doxoade gui build')
    if sys.platform == 'win32': os.add_dll_directory(str(bin_dir))
    return ctypes.CDLL(str(lib_path))
class SoftRenderer:
    def __init__(self, title='SoftClub', width=800, height=600):
        self.lib = _load_lib()
        self.w, self.h = width, height
        L = self.lib
        L.dxgui_create_window.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]
        L.dxgui_create_window.restype  = ctypes.c_void_p
        L.dxgui_run_loop.argtypes = [];            L.dxgui_run_loop.restype = None
        L.dxgui_present.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        L.dxgui_present.restype  = ctypes.c_int
        L.dxgui_set_resize_callback.argtypes = [RESIZE_CALLBACK]
        L.dxgui_get_client_size.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
        L.dxgui_set_key_callback.argtypes = [KEY_CB]; L.dxgui_set_key_callback.restype = None
        L.dxgui_quit.argtypes = [];                L.dxgui_quit.restype = None
        self._hwnd = L.dxgui_create_window(title.encode('utf-8'), width, height, 2)
        if not self._hwnd: raise RuntimeError('Falha ao criar janela SoftClub (modo soft). DLL antiga? Rode: doxoade gui build')
        self._cb_ref = None
        self._buf = None
        self._repaint_py = None
        self._repaint_pending = False
        if hasattr(self, '_install_subclass'): self._install_subclass()
    def client_size(self):
        w, h = ctypes.c_int(0), ctypes.c_int(0)
        self.lib.dxgui_get_client_size(ctypes.byref(w), ctypes.byref(h))
        return (w.value or self.w, h.value or self.h)
    def on_resize(self, fn):
        def _wrap(w, h): fn(w, h)
        self._resize_cb_ref = RESIZE_CALLBACK(_wrap)   
        self.lib.dxgui_set_resize_callback(self._resize_cb_ref)
    def present(self, bgra, w, h):
        self._buf = (ctypes.c_ubyte * len(bgra)).from_buffer_copy(bgra)
        return bool(self.lib.dxgui_present(self._buf, w, h))
    def on_key(self, fn):
        def _wrap(vk, text): fn(vk, text.decode('utf-8', 'ignore') if text else '')
        self._cb_ref = KEY_CB(_wrap)               
        self.lib.dxgui_set_key_callback(self._cb_ref)
    def on_drop(self, fn):
        drop_t = ctypes.CFUNCTYPE(None, ctypes.c_char_p)
        def _wrap(path):
            if os.environ.get('SOFTCLUB_DEBUG') == '1': sys.stderr.write(f"[SOFTCLUB-DEBUG] drop cb recebeu: {path!r}\n"); sys.stderr.flush()
            fn(path.decode('utf-8', 'ignore') if path else '')
        self._drop_cb_ref = drop_t(_wrap)
        try:
            L = self.lib
            L.dxgui_set_drop_callback.argtypes = [drop_t]
            L.dxgui_set_drop_callback.restype = None
            L.dxgui_set_drop_callback(self._drop_cb_ref)
        except AttributeError: self._drop_cb_ref = None   
    def on_click(self, fn):
        def _wrap(x, y): fn(x, y)
        self._click_cb_ref = CLICK_CB(_wrap)
        try:
            L = self.lib
            L.dxgui_set_click_callback.argtypes = [CLICK_CB]
            L.dxgui_set_click_callback.restype = None
            L.dxgui_set_click_callback(self._click_cb_ref)
        except AttributeError: self._click_cb_ref = None
    def on_mouse(self, fn):
        def _wrap(x, y, buttons): fn(x, y, buttons)
        self._mouse_cb_ref = MOUSE_CB(_wrap)
        try:
            L = self.lib
            L.dxgui_set_mouse_callback.argtypes = [MOUSE_CB]
            L.dxgui_set_mouse_callback.restype = None
            L.dxgui_set_mouse_callback(self._mouse_cb_ref)
        except AttributeError: self._mouse_cb_ref = None
    def style_titlebar(self, dark, border_rgb, caption_rgb):
        try:
            fn = self.lib.dxgui_set_titlebar_style
            fn.argtypes = [ctypes.c_int, ctypes.c_uint, ctypes.c_uint]
            fn.restype = None
            cref = lambda c: (c[2] << 16) | (c[1] << 8) | c[0]
            fn(1 if dark else 0, cref(border_rgb), cref(caption_rgb))
        except AttributeError: pass
    def set_frameless(self, on):
        try:
            fn = self.lib.dxgui_set_frameless
            fn.argtypes = [ctypes.c_int]; fn.restype = None
            fn(1 if on else 0)
        except AttributeError: pass
    def win_minimize(self):
        try: self.lib.dxgui_win_minimize()
        except AttributeError: pass
    def win_maximize(self):
        try: self.lib.dxgui_win_maximize()
        except AttributeError: pass
    def win_close(self):
        try: self.lib.dxgui_win_close()
        except AttributeError: pass
    def start_drag(self):
        try: self.lib.dxgui_start_drag()
        except AttributeError: pass
    def set_title(self, text):
        try:
            fn = self.lib.dxgui_set_title
            fn.argtypes = [ctypes.c_char_p]
            fn.restype = None
            fn(text.encode('utf-8'))
        except AttributeError: pass   
    def request_repaint(self):
        self.request_repaint_safe()
    def request_repaint_safe(self):
        try:
            u = ctypes.windll.user32
            if not getattr(self, '_pm_bound', False):
                u.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                           ctypes.c_uint64, ctypes.c_int64]
                u.PostMessageW.restype = ctypes.c_int
                self._pm_bound = True
            if getattr(self, '_repaint_pending', False): return
            self._repaint_pending = True
            u.PostMessageW(self._hwnd, _WM_APP_REPAINT, 0, 0)
        except Exception: pass
    def on_repaint(self, fn):
        self._repaint_py = fn
        self._install_subclass()
    def _install_subclass(self):
        if getattr(self, '_subclassed', False): return
        try:
            u = ctypes.windll.user32
            GWLP_WNDPROC = -4
            WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_int64, ctypes.c_void_p,
                                         ctypes.c_uint, ctypes.c_uint64, ctypes.c_int64)
            u.CallWindowProcW.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                                          ctypes.c_uint, ctypes.c_uint64, ctypes.c_int64]
            u.CallWindowProcW.restype = ctypes.c_int64
            u.SetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
            u.SetWindowLongPtrW.restype = ctypes.c_void_p
            def _proc(hwnd, msg, wp, lp):
                if msg == _WM_APP_REPAINT:
                    self._repaint_pending = False
                    fn = getattr(self, '_repaint_py', None)
                    if fn:
                        try: fn()
                        except Exception: pass
                    return 0
                return u.CallWindowProcW(self._old_proc, hwnd, msg, wp, lp)
            self._wndproc_ref = WNDPROC(_proc)
            self._old_proc = u.SetWindowLongPtrW(self._hwnd, GWLP_WNDPROC,
                                                 self._wndproc_ref)
            self._subclassed = True
            import sys
            sys.stderr.write('[SOFTCLUB-DEBUG] repaint hook instalado (WndProc subclass)\n')
            sys.stderr.flush()
        except Exception as e:
            import sys
            sys.stderr.write(f'[SOFTCLUB-DEBUG] ⚠ subclass falhou: {e}\n')
            sys.stderr.flush()
    def run(self):
        _dbg_run = os.environ.get('SOFTCLUB_DEBUG') == '1'
        if _dbg_run: sys.stderr.write("[SOFTCLUB-DEBUG] entering dxgui_run_loop\n"); sys.stderr.flush()
        self.lib.dxgui_run_loop()
        if _dbg_run: sys.stderr.write("[SOFTCLUB-DEBUG] left dxgui_run_loop\n"); sys.stderr.flush()
    def quit(self): self.lib.dxgui_quit()
```

### ⚡ [Dionísio] `doxoade/tools/benzaiten_gui/wallpaper/README.md`
- **Complexity:** 1 | **Status:** stable_md
- **Functions:** wallpaper/

```markdown
# wallpaper/
Imagens aqui entram na rotação automática (padrão: 10 min, tecla `b` avança agora).
Formatos: png jpg jpeg bmp gif webp (subpastas ok).
```

### ⚡ [Hades] `doxoade/commands/web_systems/benzaiten_runner.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** run_app, __init__, handle_diag, _on_diag, on_ready
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import json
import time
from pathlib import Path
from .serve import serve_app, stop_server
from .web_log import get_logger
try:
    from doxoade.tools.benzaiten_gui.core import BenzaitenWindow
    from doxoade.tools.benzaiten_gui.hermes_router import HermesRouter
    HAS_BENZAITEN = True
except ImportError: HAS_BENZAITEN = False
class BenzaitenDiagBridge:
    def __init__(self, app: str, verbose: bool = False):
        self._runtime = get_logger(app, "runtime", verbose)
        self._error = get_logger(app, "error", verbose)
    def handle_diag(self, payload: dict):
        kind = payload.get("kind", "?")
        data = payload.get("data", {})
        if kind == "console":
            level = data.get("level", "info").upper()
            msg = data.get("msg", "")
            if level == "ERROR": self._error.error("JS_SHADOW: %s", msg)
            else: self._runtime.info("JS_SHADOW [%s]: %s", level, msg)
        elif kind == "network":
            n_type = data.get("type")
            if n_type == "req_end":
                self._runtime.info("NET <- %s %s [%s] (%sms)", 
                    data.get("method"), data.get("url"), data.get("status"), data.get("time_ms"))
            elif n_type == "req_error": self._error.error("NET X %s %s: %s", data.get("method"), data.get("url"), data.get("error"))
        elif kind == "error":
            self._error.error("JS_CRASH msg=%s src=%s line=%s", 
                data.get("msg"), data.get("src"), data.get("line"))
        elif kind == "unhandledrejection": self._error.error("JS_PROMISE_REJECT: %s", data.get("reason"))
        elif kind == "perf": self._runtime.info("PERF domready=%sms", data.get("domready"))
        else: self._runtime.debug("JS_EVT kind=%s data=%s", kind, data)
def run_app(
    app: str,
    host: str = "127.0.0.1",
    port: int = 0,
    title: str | None = None,
    width: int = 1100,
    height: int = 760,
    debug: bool = False,
    verbose: bool = False,
) -> None:
    if not HAS_BENZAITEN:
        raise SystemExit(
            "Motor Benzaiten não encontrado.\n"
            "Certifique-se de que 'dxgui.dll' está em .doxoade/benzaiten/\n"
            "Execute: doxoade gui build"
        )
    log = get_logger(app, "runtime", verbose)
    log.info("Iniciando motor Benzaiten para: %s", app)
    server, url = serve_app(app, host=host, port=port, open_browser=False, verbose=verbose)
    try: window = BenzaitenWindow(title=title or f"doxoade · {app}", width=width, height=height, mode="web")
    except Exception as e:
        log.error("Falha ao criar janela Benzaiten: %s", e)
        stop_server(server)
        raise SystemExit(1)
    bridge = BenzaitenDiagBridge(app, verbose)
    router = HermesRouter(window)
    @router.register_action("doxoade:diag")
    def _on_diag(payload: dict):
        bridge.handle_diag(payload)
        return {"status": "acked"}
    js_adapter = f"""
    (function() {{
        const setupBridge = () => {{
            if (window.__doxoade && window.__dx_send__) {{
                const originalEmit = window.__doxoade.emit;
                window.__doxoade.emit = function(kind, data) {{
                    originalEmit(kind, data); // Mantém o buffer local
                    // Envia para o Python via Hermes Router
                    const reqId = 'diag_' + Date.now() + '_' + Math.random().toString(36).substr(2, 5);
                    window.__dx_send__(JSON.stringify({{
                        id: reqId,
                        action: 'doxoade:diag',
                        payload: {{ kind: kind, data: data, app: '{app}' }}
                    }}));
                }};
                console.info('[Benzaiten] Ponte de diagnóstico conectada.');
            }} else {{
                setTimeout(setupBridge, 50);
            }}
        }};
        setupBridge();
    }})();
    """
    def on_ready():
        log.info("WebView2 pronto. Navegando para: %s", url)
        window.navigate(url)
        time.sleep(0.3)
        window.eval_js(js_adapter)
    window.on_ready(on_ready)
    try:
        log.info("Iniciando loop de renderização Benzaiten...")
        window.run()
    except KeyboardInterrupt: log.info("Interrupção recebida.")
    finally:
        log.info("Encerrando servidor e limpando recursos...")
        stop_server(server)
```

### ⚡ [Dionísio] `doxoade/commands/web_systems/blitz_benzaiten_sysutils.md`
- **Complexity:** 26 | **Status:** stable_md
- **Functions:** BLITZ-BENZAITEN-SYSUTILS: Estado, Dívidas e Roteiro Android, 0. Resumo Executivo, 1. Matriz de Complexidade (ProDeNov 0.x), 2. Dívidas Técnicas Identificadas, DT-001: Ponte Unidirecional (Crítica), DT-002: Shadowing Silencioso (Alta), DT-003: Latência de 60s na Criação da Janela (Média), DT-004: Favicon 404 (Baixa), 3. Roteiro Android (RIT 3 & 4), 3.1. Objetivo, 3.2. Pré-requisitos (RIT 1 & 2), 3.3. Tasklist RIT 3 (Compilação e Deploy), 3.4. Tasklist RIT 4 (Homologação da Ponte), 3.5. Arquitetura da Ponte Android, 3.6. Diferenças Críticas: Desktop vs Android, 4. Plano de Ação Imediato, Fase 1: Documentação (Atual), Fase 2: Testes Android (RIT 3 & 4), Fase 3: Retorno ao Desktop (Se Android funcionar), Fase 4: Shadowing Robusto

````markdown
# BLITZ-BENZAITEN-SYSUTILS: Estado, Dívidas e Roteiro Android
**Projeto:** `Projeto SysUtils` / `Doxoade Benzaiten`
**Data:** 2026-12-05
**Status:** Base Funcional com Dívidas Críticas de Ponte
**Conformidade:** `ProDeNov` (Seções 0 a 7)
---
## 0. Resumo Executivo
O sistema `websys` + `benzaiten_gui` está **operacional em 70%**:
- ✅ Build inline com shadowing funciona (28KB, 137ms)
- ✅ Janela WebView2 abre via `dxgui.dll`
- ✅ Navegação HTTP local funciona (GET 200)
- ✅ JS envia mensagens ao Python via `__dx_send__` (log confirma)
- ❌ **Resposta Python→JS não chega** (ponte unidirecional)
- ❌ **Shadowing não emite eventos de UI** (silêncio total)
- ⚠️ **Latência de 60s na criação da janela** (anormal)
**Decisão:** Documentar como dívida técnica e avançar para testes Android, onde a ponte `__dx_native__.send` (Java `@JavascriptInterface`) pode ser mais estável que o `webview_bind` do C++.
---
## 1. Matriz de Complexidade (ProDeNov 0.x)
| Componente | Complexidade | Status | Risco |
|---|---|---|---|
| `websys build` (inline + shadow) | Baixa | ✅ Estável | Nenhum |
| `benzaiten_gui` (janela WebView2) | Média | ⚠️ Funcional | Latência 60s |
| `HermesRouter` (Python) | Média | ⚠️ Unidirecional | Resposta não chega |
| `dx_hermes.js` (JS universal) | Média | ⚠️ Funcional | Depende de `__dx_receive__` |
| Shadowing (auto-instrumentação) | Alta | ❌ Silencioso | Eventos não emitidos |
| Android APK (benzaiten_shell) | Média | 🔄 Pendente | RIT 1 & 2 |
---
## 2. Dívidas Técnicas Identificadas
### DT-001: Ponte Unidirecional (Crítica)
**Sintoma:**
```
[JS→PY] {"id":"dx_1_otwadk","action":"sysutils:ping","payload":{"msg":"init"}}
```
A mensagem chega ao Python, o `HermesRouter` registra, mas `__dx_receive__` nunca é chamado no JS.
**Causas Hipotéticas:**
1. `dxgui_eval_js` no C++ não executa o callback (wrapper de `document.readyState` pode estar falhando)
2. O `safe_json` no `_send_response` tem escape incorreto (aspas duplas dentro de aspas simples)
3. O `webview_eval` retorna código de erro silencioso
**Mitigação:**
- Adicionar log no `dxgui_eval_js` do C++ para confirmar execução
- Testar `__dx_receive__` manual via DevTools (`--debug`)
- Simplificar o payload de resposta para `{"id":"...","status":"success","payload":{}}`
**Prioridade:** 🔴 Alta (bloqueia funcionalidade)
---
### DT-002: Shadowing Silencioso (Alta)
**Sintoma:** Nenhum evento `ui`, `focus`, `mutation`, `evt` aparece nos logs após clicar nos botões.
**Causas Hipotéticas:**
1. O `DIAGNOSTIC_RUNTIME` não está sendo injetado antes do `script.js` (ordem de inline)
2. O `addEventListener` monkey-patch não cobre `onclick` inline (vetor 3)
3. Os eventos são emitidos mas o `emit` falha silenciosamente
**Mitigação:**
- Verificar ordem de injeção no `_inline`: shadow deve vir **antes** de `dx_hermes.js` e `script.js`
- Adicionar `console.info('[Shadow] ativo')` no topo do runtime para confirmar injeção
- Testar com `addEventListener` explícito no `script.js` para isolar o vetor
**Prioridade:** 🟡 Média (bloqueia diagnóstico)
---
### DT-003: Latência de 60s na Criação da Janela (Média)
**Sintoma:**
```
02:26:59,012 [INFO] Criando janela Benzaiten...
02:27:59,527 [INFO] Janela Benzaiten criada com sucesso  ← 60s depois
```
**Causas Hipotéticas:**
1. `webview_create` está fazendo download do WebView2 Runtime na primeira execução
2. O `dxgui_create_window` está bloqueando em alguma chamada de rede
3. O `os.add_dll_directory` está causando delay de resolução de DLL
**Mitigação:**
- Verificar se o WebView2 Runtime está instalado (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.dll`)
- Adicionar log no `dxgui_create_window` do C++ para identificar o gargalo
- Testar com `DXGUI_VERBOSE=1` para ativar `dxtrace`
**Prioridade:** 🟡 Média (impacta UX de dev)
---
### DT-004: Favicon 404 (Baixa)
**Sintoma:** `GET /favicon.ico HTTP/1.1" 404`
**Mitigação:** Adicionar `<link rel="icon" href="data:,">` no HTML ou servir um favicon vazio.
**Prioridade:** 🟢 Baixa (ruído de log)
---
## 3. Roteiro Android (RIT 3 & 4)
### 3.1. Objetivo
Validar a ponte Hermes no Android, onde o `@JavascriptInterface` do Java é mais maduro que o `webview_bind` do C++.
### 3.2. Pré-requisitos (RIT 1 & 2)
- [x] `android_sys/core/sdk_installer.py` — SDK headless configurado
- [x] `android_sys/templates/benzaiten_shell/` — Casca APK com `MainActivity.java`
- [x] `android_sys/core/apk_builder.py` — Pipeline `aapt2 + d8 + apksigner`
- [ ] `android_sys/core/hermes_android.py` — Bridge Python↔JS via ADB
### 3.3. Tasklist RIT 3 (Compilação e Deploy)
| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T3.1 | `sysutils android build --source static/sysutils_gui` | APK gerado em `data/android_build/` com `index.html` inline | 🔴 |
| T3.2 | `sysutils android deploy` | APK instalado via `adb install -r` | 🔴 |
| T3.3 | `sysutils android run` | App abre automaticamente no celular | 🟡 |
| T3.4 | Validação visual | Interface renderiza sem erros de JS | 🔴 |
### 3.4. Tasklist RIT 4 (Homologação da Ponte)
| ID | Task | Critério de Aceite | Prioridade |
|---|---|---|---|
| T4.1 | Botão "Ping Backend" no celular | Log aparece no terminal Python via ADB | 🔴 |
| T4.2 | Resposta Python→JS | Status muda para "Conectado ✔" no celular | 🔴 |
| T4.3 | Shadowing no Android | Eventos `ui`, `focus` aparecem no log | 🟡 |
| T4.4 | Teste de latência | Ping responde em <500ms | 🟡 |
### 3.5. Arquitetura da Ponte Android
```
┌─────────────────────────────────────────────────────────────┐
│  Celular Android (benzaiten_shell APK)                      │
│                                                             │
│  ┌──────────────────┐      ┌──────────────────────────┐   │
│  │  WebView         │      │  MainActivity.java       │   │
│  │  ┌────────────┐  │      │  ┌────────────────────┐  │   │
│  │  │ index.html │  │◄────►│  │ @JavascriptInterface│  │   │
│  │  │ dx_hermes.js│  │ send │  │ __dx_native__.send()│  │   │
│  │  │ script.js  │  │      │  └────────────────────┘  │   │
│  │  └────────────┘  │      │           │              │   │
│  └──────────────────┘      └───────────┼──────────────┘   │
│                                         │                  │
│                                         ▼                  │
│                              ┌────────────────────┐       │
│                              │  Logcat / ADB      │       │
│                              │  (bridge para PC)  │       │
│                              └────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
          │
          │ Wi-Fi / USB
          ▼
┌─────────────────────────────────────────────────────────────┐
│  PC (Doxoade)                                               │
│                                                             │
│  ┌──────────────────┐      ┌──────────────────────────┐   │
│  │  adb_manager.py  │◄────►│  hermes_android.py       │   │
│  │  (logcat -s)     │      │  (parse JSON, dispatch)  │   │
│  └──────────────────┘      └──────────────────────────┘   │
│           │                                                │
│           ▼                                                │
│  ┌──────────────────┐                                      │
│  │  HermesRouter    │                                      │
│  │  (sysutils:ping) │                                      │
│  └──────────────────┘                                      │
└─────────────────────────────────────────────────────────────┘
```
### 3.6. Diferenças Críticas: Desktop vs Android
| Aspecto | Desktop (Benzaiten C++) | Android (Java WebView) |
|---|---|---|
| **Bridge JS→Native** | `webview_bind("__dx_send__", ...)` | `@JavascriptInterface public void send(String)` |
| **Bridge Native→JS** | `webview_eval("window.__dx_receive__(...)")` | `webView.evaluateJavascript("window.__dx_receive__(...)", null)` |
| **Timing** | Assíncrono via `webview_dispatch` | Assíncrono via `webView.post()` |
| **Maturidade** | ⚠️ Experimental (60s de latência) | ✅ Estável (API oficial Google) |
| **Debug** | DevTools via `--debug` | Chrome DevTools via `chrome://inspect` |
**Hipótese:** A ponte Android será mais estável porque o `@JavascriptInterface` é uma API oficial do Android desde a API 17, enquanto o `webview_bind` do `webview.h` é uma camada adicional que pode ter bugs de timing.
---
## 4. Plano de Ação Imediato
### Fase 1: Documentação (Atual)
- [x] Criar `blitz_benzaiten_sysutils.md`
- [ ] Revisar com o usuário
### Fase 2: Testes Android (RIT 3 & 4)
- [ ] Executar `sysutils android build --source static/sysutils_gui --apply`
- [ ] Validar APK gerado (tamanho, assets inline)
- [ ] Deploy via `sysutils android deploy`
- [ ] Testar ponte no celular
### Fase 3: Retorno ao Desktop (Se Android funcionar)
- [ ] Comparar comportamento da ponte Android vs Desktop
- [ ] Identificar se o bug está no `dxgui_eval_js` ou no `HermesRouter._send_response`
- [ ] Corrigir DT-001 com base nos aprendizados do Android
### Fase 4: Shadowing Robusto
- [ ] Corrigir ordem de injeção do `DIAGNOSTIC_RUNTIME`
- [ ] Validar eventos `ui`, `focus`, `mutation` no Android
- [ ] Portar correções de volta ao Desktop
---
## 5. Métricas de Sucesso
| Métrica | Atual | Meta |
|---|---|---|
| Tempo de build | 137ms | <200ms ✅ |
| Tamanho do APK | N/A | <500KB |
| Latência de criação da janela | 60s | <5s |
| Ping round-trip (JS→PY→JS) | ∞ (não responde) | <500ms |
| Eventos shadow por clique | 0 | ≥3 (`ui`, `evt`, `focus`) |
---
## 6. Riscos e Mitigações
| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| WebView2 Runtime não instalado no PC | Média | Alto | Documentar pré-requisito |
| `webview_bind` tem bug de timing | Alta | Alto | Usar Android como referência |
| Shadowing quebra em produção | Média | Médio | Flag `--no-shadow` no build |
| APK muito grande (>1MB) | Baixa | Baixo | Otimizar assets, remover logs |
| ADB desconecta durante deploy | Média | Baixo | Retry automático no `adb_manager` |
---
## 7. Próximos Passos
1. **Aprovar este documento** com o usuário
2. **Executar RIT 3**: `sysutils android build --source static/sysutils_gui --apply`
3. **Validar APK** no celular via `sysutils android deploy`
4. **Testar ponte** com botão "Ping Backend"
5. **Documentar resultados** e retornar ao Desktop se necessário
---
**Assinatura:**
- **Autor:** olDox222
- **Revisor:** (pendente)
- **Data de Revisão:** (pendente)
````

### ⚡ [Hades] `doxoade/commands/web_systems/build_web.py`
- **Complexity:** 36 | **Status:** stable
- **Functions:** __init__, handle_starttag, handle_endtag, get_errors, __init__, list_systems, build, init_system, _read, _resolve_includes, _inline, _apply_shadowing, _wrap_iife, _minify_css, _strip_js_comments, _sha, _hashes, repl, repl_script
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
from __future__ import annotations
import hashlib
import html.parser
import json
import re
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from .web_log import get_logger
INCLUDE_RE = re.compile(r"<!--\s*@include\s+([^\s>]+)\s*-->")
MAX_INCLUDE_DEPTH = 8
@dataclass
class BuildResult:
    success: bool
    app: str = ""
    output_path: Path | None = None
    size_kb: float = 0.0
    build_time_ms: float = 0.0
    warnings: list[str] = field(default_factory=list)
    error: str | None = None
    manifest: dict = field(default_factory=dict)
class _HTMLValidator(html.parser.HTMLParser):
    void_tags = {
        'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
        'link', 'meta', 'source', 'track', 'wbr',
    }
    def __init__(self):
        super().__init__()
        self.errors: list[str] = []
        self.stack: list[str] = []
    def handle_starttag(self, tag, attrs):
        if tag not in self.void_tags: self.stack.append(tag)
    def handle_endtag(self, tag):
        if tag in self.void_tags: return
        if not self.stack:
            self.errors.append(f"Tag de fechamento órfã: </{tag}>")
            return
        if self.stack[-1] == tag: self.stack.pop()
        else:
            self.errors.append(
                f"Má aninhamento: esperado </{self.stack[-1]}>, encontrado </{tag}>"
            )
    def get_errors(self) -> list[str]:
        errs = list(self.errors)
        for tag in self.stack: errs.append(f"Tag não fechada: <{tag}>")
        return errs
DIAGNOSTIC_RUNTIME = r"""
(function () {
  'use strict';
  var APP = window.__DOXOADE_APP__;
  var Q = []; var MAX = 1200;
  var SILENCE_MS = 2500;
  var pending = new Map();
  var tok = 0;
  var scrollTimer = null;
  var wrappedCache = new WeakMap();
  function shortSel(el) {
    if (!el || !el.tagName) return '?';
    var id = el.id ? '
    var cls = el.className && typeof el.className === 'string'
              ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.')
              : '';
    var name = el.name ? '[name=' + el.name + ']' : '';
    return el.tagName.toLowerCase() + id + cls + name;
  }
  function elLabel(el) {
    var sel = shortSel(el);
    var txt = (el.textContent || '').trim().slice(0, 40);
    return txt ? sel + '="' + txt + '"' : sel;
  }
  function emit(kind, data) {
    var rec = { t: Date.now(), kind: kind, app: APP, data: data };
    if (Q.length < MAX) Q.push(rec);
    try { if (window.__doxoade && window.__doxoade.emit) window.__doxoade.emit(kind, data); } catch (e) {}
    try { if (window.chrome && window.chrome.webview)
          window.chrome.webview.postMessage({ channel:'doxoade:diag', record: rec }); } catch (e) {}
  }
  window.__doxoade = window.__doxoade || {};
  window.__doxoade.logs = Q;
  window.__doxoade.dump = function(){ return JSON.stringify(Q); };
  // ── 1. Erros globais ──────────────────────────────────────────────────
  window.addEventListener('error', function (ev) {
    emit('error', { msg:String(ev.message), src:ev.filename, line:ev.lineno,
                    col:ev.colno, stack: ev.error && ev.error.stack });
  });
  window.addEventListener('unhandledrejection', function (ev) {
    emit('unhandledrejection', { reason:String(ev.reason) });
  });
  // ── 2. addEventListener (vetor 1) ─────────────────────────────────────
  var INTERESTING = { click:1, dblclick:1, change:1, input:1, submit:1,
                      keydown:1, focus:1, blur:1, touchstart:1, touchend:1 };
  var _ael = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, fn, opts) {
    if (typeof fn === 'function') {
      var want = INTERESTING[type];
      var wrapped = function (ev) {
        var id = ++tok; var t0 = performance.now();
        var label = (type + ':' + (fn.name || 'anon'));
        pending.set(id, { label: label, t0: t0 });
        var r;
        try {
          r = fn.apply(this, arguments);          // handler original roda SEM risco do logging
        } catch (e) {
          try { emit('handler_error', { label: label, msg: String(e) }); } catch (_) {}
          throw e;                                  // só propaga erro DO DEV, não do shadow
        } finally {
          try {                                     // logging isolado: nunca quebra o dev
            var ms = Math.round(performance.now() - t0);
            if (want && ev && ev.target && ev.target.tagName) {
              var tgt = ev.target;
              var payload = { label: elLabel(tgt), tag: (tgt.tagName || '').toLowerCase() };
              if ((type === 'input' || type === 'change') && 'value' in tgt)
                payload.value = String(tgt.value).slice(0, 80);
              if (type === 'click' && tgt.href) payload.href = tgt.href;
              if (type === 'keydown') payload.key = ev.key;
              emit('ui', payload);
            }
            emit('evt', { label: label, ms: ms });
          } catch (_) { /* shadow nunca derruba a UI */ }
          finally { pending.delete(id); }
        }
        return r;
      };
      return _ael.call(this, type, wrapped, opts);
    }
    return _ael.apply(this, arguments);
  };
  // ── 3. Property assignment (vetor 2): element.onclick = fn ────────────
  var EVENT_PROPS = ['onclick','ondblclick','onchange','oninput','onsubmit',
                     'onkeydown','onkeyup','onkeypress','onfocus','onblur',
                     'onmousedown','onmouseup','onmousemove','onmouseover',
                     'onmouseout','ontouchstart','ontouchend','onload','onerror'];
  EVENT_PROPS.forEach(function(prop) {
    var type = prop.slice(2);
    var desc = Object.getOwnPropertyDescriptor(HTMLElement.prototype, prop);
    if (!desc || !desc.set) return;
    var origSet = desc.set;
    var origGet = desc.get;
    Object.defineProperty(HTMLElement.prototype, prop, {
      get: origGet,
      set: function(fn) {
        if (typeof fn !== 'function') {
          return origSet.call(this, fn);
        }
        var cached = wrappedCache.get(this);
        if (!cached) { cached = {}; wrappedCache.set(this, cached); }
        if (cached[prop]) {
          // Remove listener anterior
          this.removeEventListener(type, cached[prop]);
        }
        var wrapped = function(ev) {
          var id = ++tok; var t0 = performance.now();
          var label = (type + ':' + (fn.name || 'anon'));
          pending.set(id, { label: label, t0: t0 });
          try {
            var r = fn.call(this, ev);
            if (ev && ev.target) {
              var tgt = ev.target;
              var payload = { label: elLabel(tgt), tag: tgt.tagName.toLowerCase(), via: 'property' };
              if (type === 'input' || type === 'change') {
                if ('value' in tgt) payload.value = String(tgt.value).slice(0, 80);
              }
              if (type === 'click') {
                if (tgt.href) payload.href = tgt.href;
              }
              emit('ui', payload);
            }
            return r;
          } catch (e) { emit('handler_error', { label: label, msg:String(e) }); throw e; }
          finally {
            var ms = Math.round(performance.now() - t0);
            pending.delete(id);
            emit('evt', { label: label, ms: ms });
          }
        };
        cached[prop] = wrapped;
        return origSet.call(this, wrapped);
      },
      configurable: true,
      enumerable: true
    });
  });
  // ── 4. Inline HTML (vetor 3): <button onclick="..."> ──────────────────
  // MutationObserver detecta novos elementos com on* attributes
  try {
    var mo = new MutationObserver(function(recs) {
      for (var i = 0; i < recs.length; i++) {
        var r = recs[i];
        if (r.type === 'attributes' && /^on/i.test(r.attributeName)) {
          var el = r.target;
          var attr = r.attributeName;
          var type = attr.slice(2);
          var handler = el[attr];
          if (typeof handler === 'function' && !wrappedCache.get(el)) {
            // Força re-set para passar pelo proxy do passo 3
            var tmp = handler;
            el[attr] = null;
            el[attr] = tmp;
          }
        }
        if (r.type === 'childList') {
          r.addedNodes.forEach(function(node) {
            if (node.nodeType !== 1) return;
            // Processa o próprio nó
            EVENT_PROPS.forEach(function(prop) {
              if (node.hasAttribute(prop)) {
                var handler = node[prop];
                if (typeof handler === 'function') {
                  var tmp = handler;
                  node[prop] = null;
                  node[prop] = tmp;
                }
              }
            });
            // E seus descendentes
            var all = node.querySelectorAll ? node.querySelectorAll('[onclick],[onchange],[oninput],[onsubmit],[onkeydown],[onfocus],[onblur],[onmousedown],[onmouseup]') : [];
            for (var j = 0; j < all.length; j++) {
              var el2 = all[j];
              EVENT_PROPS.forEach(function(prop) {
                if (el2.hasAttribute(prop)) {
                  var h = el2[prop];
                  if (typeof h === 'function') {
                    var t = h;
                    el2[prop] = null;
                    el2[prop] = t;
                  }
                }
              });
            }
          });
        }
      }
    });
    mo.observe(document.documentElement, {
      attributes: true,
      attributeFilter: EVENT_PROPS,
      childList: true,
      subtree: true
    });
  } catch (e) {}
  // ── 5. Focus/blur globais (capture) ───────────────────────────────────
  window.addEventListener('focus', function (ev) {
    if (ev.target && ev.target.tagName) emit('focus', { label: elLabel(ev.target) });
  }, true);
  window.addEventListener('blur', function (ev) {
    if (ev.target && ev.target.tagName) emit('blur', { label: elLabel(ev.target) });
  }, true);
  // ── 6. Scroll com throttle ────────────────────────────────────────────
  window.addEventListener('scroll', function () {
    if (scrollTimer) return;
    scrollTimer = setTimeout(function () {
      scrollTimer = null;
      emit('scroll', { x: window.scrollX|0, y: window.scrollY|0,
                       max: (document.documentElement.scrollHeight - window.innerHeight)|0 });
    }, 300);
  }, { passive: true });
  // ── 7. Timers ─────────────────────────────────────────────────────────
  var _st = window.setTimeout;
  window.setTimeout = function (fn, d) { return _st.call(window, wrap(fn,'setTimeout'), d); };
  var _si = window.setInterval;
  window.setInterval = function (fn, d) { return _si.call(window, wrap(fn,'setInterval'), d); };
  function wrap(fn, name) {
    if (typeof fn !== 'function') return fn;
    return function () {
      var args = arguments; var id = ++tok; var t0 = performance.now();
      pending.set(id, { label: name + ':' + (fn.name||'anon'), t0: t0 });
      var self = this;
      return fn.apply(self, [function () {
        pending.delete(id);
        emit('async', { label: name, ms: Math.round(performance.now() - t0) });
        return args[0] && args[0].apply ? args[0].apply(self, arguments) : undefined;
      }]);
    };
  }
  // ── 8. Rede (fetch + XHR) ─────────────────────────────────────────────
  var _fetch = window.fetch;
  if (_fetch) window.fetch = function () {
    var url = (typeof arguments[0]==='string')?arguments[0]:(arguments[0]&&arguments[0].url)||'?';
    var t0 = performance.now();
    emit('net_start', { url: url });
    return _fetch.apply(this, arguments).then(function (res) {
      emit('net_end', { url:url, status:res.status, ms:Math.round(performance.now()-t0) });
      return res;
    }).catch(function (e) {
      emit('net_error', { url:url, err:String(e), ms:Math.round(performance.now()-t0) });
      throw e;
    });
  };
  var _xhrOpen = XMLHttpRequest.prototype.open;
  var _xhrSend = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function (method, url) {
    this.__xhr_meta = { method: method, url: url, t0: performance.now() };
    return _xhrOpen.apply(this, arguments);
  };
  XMLHttpRequest.prototype.send = function () {
    var m = this.__xhr_meta || {};
    emit('net_start', { url: m.url, method: m.method, via: 'xhr' });
    this.addEventListener('load', function () {
      emit('net_end', { url: m.url, status: this.status, ms: Math.round(performance.now() - m.t0), via: 'xhr' });
    });
    this.addEventListener('error', function () {
      emit('net_error', { url: m.url, ms: Math.round(performance.now() - m.t0), via: 'xhr' });
    });
    return _xhrSend.apply(this, arguments);
  };
  // ── 9. MutationObserver (class/style/hidden/disabled) ─────────────────
  try {
    var mo2 = new MutationObserver(function (recs) {
      for (var i = 0; i < recs.length; i++) {
        var r = recs[i];
        if (r.type !== 'attributes') continue;
        var attr = r.attributeName;
        if (attr !== 'class' && attr !== 'style' && attr !== 'hidden' && attr !== 'disabled') continue;
        var tgt = r.target;
        emit('mutation', {
          label: elLabel(tgt),
          attr: attr,
          old: r.oldValue ? String(r.oldValue).slice(0, 60) : null,
          cur: tgt.getAttribute(attr) ? String(tgt.getAttribute(attr)).slice(0, 60) : null
        });
      }
    });
    mo2.observe(document.documentElement, {
      attributes: true, attributeOldValue: true,
      attributeFilter: ['class', 'style', 'hidden', 'disabled'],
      subtree: true
    });
  } catch (e) {}
  // ── 10. Sentinela de silêncio ─────────────────────────────────────────
  setInterval(function () {
    var now = performance.now();
    pending.forEach(function (v, k) {
      if (now - v.t0 > SILENCE_MS) {
        emit('silence_alert', { label: v.label, stuck_ms: Math.round(now - v.t0) });
        pending.delete(k);
      }
    });
  }, SILENCE_MS);
  document.addEventListener('DOMContentLoaded', function () {
    emit('perf', { domready: Math.round(performance.now()) });
  });
})();
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{app}</title>
<link rel="stylesheet" href="style.css">
</head>
<body class="day">
<!-- @include header -->
<main id="app"></main>
<script src="dx_hermes.js"></script>
<script src="script.js"></script>
</body>
</html>
(function() {{
    'use strict';
    const APP_NAME = {json.dumps(app)};
    // 1. Console hijack
    const _origConsole = {{ log: console.log, warn: console.warn, error: console.error, info: console.info }};
    ['log', 'warn', 'error', 'info'].forEach(level => {{
        console[level] = function(...args) {{
            _origConsole[level].apply(console, args);
            const msg = args.map(a => typeof a === 'object' ? JSON.stringify(a) : String(a)).join(' ');
            if (window.__doxoade && window.__doxoade.emit)
                window.__doxoade.emit('console', {{ level, msg, app: APP_NAME }});
        }};
    }});
    // 2. Input value setter (captura digitação programática)
    const _origValueDesc = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
    if (_origValueDesc && _origValueDesc.set) {{
        Object.defineProperty(HTMLInputElement.prototype, 'value', {{
            get: _origValueDesc.get,
            set: function(v) {{
                const old = this.value;
                _origValueDesc.set.call(this, v);
                if (old !== v && window.__doxoade && window.__doxoade.emit) {{
                    window.__doxoade.emit('input_set', {{
                        label: (this.id ? '
                               (this.name ? '[name='+this.name+']' : ''),
                        from: String(old).slice(0, 40),
                        to: String(v).slice(0, 40),
                        app: APP_NAME
                    }});
                }}
            }}
        }});
    }}
    // 3. Fetch tracker
    const _origFetch = window.fetch;
    window.fetch = function(...args) {{
        const url = typeof args[0] === 'string' ? args[0] : (args[0].url || 'unknown');
        const method = (args[1] && args[1].method) || 'GET';
        const start = performance.now();
        if (window.__doxoade && window.__doxoade.emit)
            window.__doxoade.emit('network', {{ type: 'req_start', method, url, app: APP_NAME }});
        return _origFetch.apply(this, args)
            .then(res => {{
                if (window.__doxoade && window.__doxoade.emit)
                    window.__doxoade.emit('network', {{
                        type: 'req_end', method, url, status: res.status,
                        time_ms: Math.round(performance.now() - start), app: APP_NAME
                    }});
                return res;
            }})
            .catch(err => {{
                if (window.__doxoade && window.__doxoade.emit)
                    window.__doxoade.emit('network', {{
                        type: 'req_error', method, url, error: String(err), app: APP_NAME
                    }});
                throw err;
            }});
    }};
    // 4. Helper manual: __doxoade.trace('nome', fn)
    window.__doxoade = window.__doxoade || {{}};
    window.__doxoade.trace = function(name, fn) {{
        return function(...args) {{
            const start = performance.now();
            if (window.__doxoade && window.__doxoade.emit)
                window.__doxoade.emit('exec', {{ type: 'start', fn: name, app: APP_NAME }});
            try {{
                const result = fn.apply(this, args);
                if (window.__doxoade && window.__doxoade.emit)
                    window.__doxoade.emit('exec', {{ type: 'end', fn: name, time_ms: Math.round(performance.now() - start), app: APP_NAME }});
                return result;
            }} catch (e) {{
                if (window.__doxoade && window.__doxoade.emit)
                    window.__doxoade.emit('exec', {{ type: 'error', fn: name, error: String(e), app: APP_NAME }});
                throw e;
            }}
        }};
    }};
    if (window.__doxoade && window.__doxoade.emit)
        console.info('[Shadow] Diagnóstico ativo para:', APP_NAME);
}})();
"""
        return shadow_runtime + "\n" + js_code
    def _wrap_iife(self, js: str) -> str:
        if not js.strip(): return ""
        return "(function () {\n'use strict';\n" + js + "\n})();"
    def _minify_css(self, css: str) -> str:
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        css = re.sub(r"\s+", " ", css)
        css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
        return css.replace(";}", "}").strip()
    def _strip_js_comments(self, js: str) -> str:
        out, i, n = [], 0, len(js)
        quote = None
        while i < n:
            c = js[i]
            nxt = js[i + 1] if i + 1 < n else ""
            if quote:
                out.append(c)
                if c == "\\":
                    if nxt: out.append(nxt)
                    i += 2
                    continue
                if c == quote: quote = None
                i += 1
                continue
            if c in "\"'`":
                quote = c
                out.append(c)
                i += 1
                continue
            if c == "/" and nxt == "/":
                while i < n and js[i] != "\n": i += 1
                continue
            if c == "/" and nxt == "*":
                i += 2
                while i < n and not (js[i] == "*" and i + 1 < n and js[i + 1] == "/"): i += 1
                i += 2
                continue
            out.append(c)
            i += 1
        cleaned = "".join(out)
        return re.sub(r"\n\s*\n+", "\n", cleaned).strip()
    def _sha(self, path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    def _hashes(self, src: Path) -> dict:
        return {
            f.name: self._sha(f)
            for f in (src / "index.html", src / "style.css", src / "script.js")
            if f.exists()
        }
```

### ⚡ [Zeus] `doxoade/commands/web_systems/cmd_web.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** web_cmd, cmd_list, cmd_init, cmd_build, cmd_log, cmd_serve, cmd_run, cmd_telemetry, on_event
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import click
import time
from pathlib import Path
from .build_web import WebBuilder
from .web_log import CHANNELS, clear_log, log_file, read_log
from doxoade.commands.web_systems.telemetry_desktop import start_collector, LOG_FILE
@click.group(name="websys", context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option("1.0.0", prog_name="websys")
def web_cmd() -> None: pass
@web_cmd.command("list")
def cmd_list() -> None:
    systems = WebBuilder().list_systems()
    if not systems:
        click.echo("nenhum sistema em static/")
        return
    for s in systems: click.echo(f"  {s}")
@web_cmd.command("init")
@click.argument("app")
@click.option("-v", "--verbose", is_flag=True)
def cmd_init(app: str, verbose: bool) -> None:
    ok, info = WebBuilder().init_system(app, verbose)
    if ok:
        click.echo(f"criado: {info}")
        raise SystemExit(0)
    click.echo(f"erro: {info}", err=True)
    raise SystemExit(1)
@web_cmd.command("build")
@click.argument("app")
@click.option("-o", "--output", default="dist", show_default=True)
@click.option("--minify", is_flag=True, help="Minificação conservadora")
@click.option("--no-inline", is_flag=True, help="Mantém arquivos separados")
@click.option("--no-diagnostics", is_flag=True, help="Não injeta runtime de diagnóstico")
@click.option("--shadow", is_flag=True, help="Injeta rastreadores de erro e performance (Shadowing)")
@click.option("-v", "--verbose", is_flag=True)
def cmd_build(app, output, minify, no_inline, no_diagnostics, shadow, verbose) -> None:
    res = WebBuilder().build(
        app=app,
        output_dir=output,
        minify=minify,
        inline=not no_inline,
        diagnostics=not no_diagnostics,
        shadow=shadow,
        verbose=verbose,
    )
    if not res.success:
        click.echo(f"build falhou: {res.error}", err=True)
        click.echo(f"log: {log_file(app, 'build')}", err=True)
        raise SystemExit(1)
    shadow_status = " [SHADOW ATIVO]" if shadow else ""
    click.echo(f"ok: {res.output_path}{shadow_status}")
    click.echo(f"   {res.size_kb:.2f} KB | {res.build_time_ms:.0f} ms | {len(res.warnings)} warn")
    raise SystemExit(0)
@web_cmd.command("log")
@click.argument("app")
@click.option("-c", "--channel", type=click.Choice(CHANNELS), default="build")
@click.option("-n", "--tail", type=int, default=40, show_default=True)
@click.option("-f", "--follow", is_flag=True, help="Acompanha em tempo real")
@click.option("--clear", is_flag=True)
def cmd_log(app, channel, tail, follow, clear) -> None:
    if clear:
        n = clear_log(app, None if channel == "build" else channel)
        click.echo(f"{n} arquivo(s) removido(s)")
        return
    path = log_file(app, channel)
    if not path.exists():
        click.echo(f"sem log: {path}", err=True)
        raise SystemExit(1)
    if follow:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            fh.seek(0, 2)
            try:
                while True:
                    line = fh.readline()
                    if line: click.echo(line.rstrip())
                    else: time.sleep(0.3)
            except KeyboardInterrupt: return
    else: click.echo(read_log(app, channel, tail) or "(vazio)")
@web_cmd.command("serve")
@click.argument("app")
@click.option("-p", "--port", type=int, default=0, help="0 = porta livre automática")
@click.option("--host", default="127.0.0.1", show_default=True)
@click.option("--open/--no-open", default=True, help="Abre o navegador automaticamente")
@click.option("-v", "--verbose", is_flag=True)
def cmd_serve(app, port, host, open, verbose) -> None:
    from .serve import serve_app
    try: server, url = serve_app(app, host=host, port=port, open_browser=open, verbose=verbose)
    except FileNotFoundError as e:
        click.echo(str(e), err=True)
        raise SystemExit(1)
    except OSError as e:
        click.echo(f"Erro de rede: {e}", err=True)
        raise SystemExit(1)
    click.echo(f"servindo: {url}  (Ctrl+C para parar)")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        click.echo("\nparando servidor...")
        server.shutdown()
        click.echo("servidor encerrado.")
@web_cmd.command("run")
@click.argument("app")
@click.option("-p", "--port", type=int, default=0)
@click.option("--host", default="127.0.0.1", show_default=True)
@click.option("--title", default=None)
@click.option("--width", type=int, default=1100, show_default=True)
@click.option("--height", type=int, default=760, show_default=True)
@click.option("--debug/--no-debug", default=False, help="DevTools do WebView2")
@click.option("-v", "--verbose", is_flag=True)
def cmd_run(app, port, host, title, width, height, debug, verbose) -> None:
    from .run import run_app
    run_app(
        app=app, host=host, port=port,
        title=title, width=width, height=height,
        debug=debug, verbose=verbose,
    )
@web_cmd.command("telemetry")
@click.option("--interval", default=2.0, show_default=True, type=float)
@click.option("--debug", is_flag=True, help="Mostra linhas brutas sendo parseadas")
def cmd_telemetry(interval: float, debug: bool):
    from doxoade.commands.web_systems.telemetry_desktop import (
        start_collector, LOG_FILE
    )
    click.secho(f"📡 Telemetria Hermes Desktop (Ctrl+C para sair)",
                fg="cyan", bold=True)
    if debug: click.secho("🔍 Modo DEBUG ativo", fg="yellow")
    latest = {
        "js_msgs": 0,
        "rt_sizes": [],
        "hb_state": "unknown",
        "tel": {},
        "actions": {},
    }
    def on_event(ev):
        if ev["kind"] == "js_message":
            latest["js_msgs"] += 1
            act = ev.get("action", "?")
            latest["actions"][act] = latest["actions"].get(act, 0) + 1
            if act == "telemetry:report":
                data = ev.get("payload", {}).get("data", {})
                if data: latest["tel"] = data
            elif act == "sysutils:heartbeat": latest["hb_state"] = "ok"
        elif ev["kind"] == "js_message_partial":
            latest["js_msgs"] += 1
            act = ev.get("action", "?")
            latest["actions"][act] = latest["actions"].get(act, 0) + 1
        elif ev["kind"] == "roundtrip":
            latest["rt_sizes"].append(ev["len"])
            latest["rt_sizes"] = latest["rt_sizes"][-50:]
    t, stop = start_collector(on_event=on_event, debug=debug)
    try:
        while True:
            click.clear()
            rt = latest["rt_sizes"]
            avg = sum(rt) / len(rt) if rt else 0
            tel = latest["tel"]
            click.secho("═══ HERMES TELEMETRY (DESKTOP) ═══",
                        fg="cyan", bold=True)
            click.echo(f"  Mensagens JS→PY: {latest['js_msgs']}")
            click.echo(f"  Round-trip size: avg={avg:.0f}B  (n={len(rt)})")
            click.echo(f"  Heartbeat    : {latest['hb_state']}")
            click.echo(f"  Throughput   : {tel.get('throughput_kbps', '0')} kbps")
            click.echo(f"  Calls/Erros  : {tel.get('calls', 0)} / {tel.get('errors', 0)}")
            click.echo(f"  Uptime       : {tel.get('uptime_s', 0)}s")
            click.echo(f"  p50/p95 RT   : {tel.get('p50_ms', 0)}ms / {tel.get('p95_ms', 0)}ms")
            click.echo()
            click.echo("  Ações recebidas:")
            for act, cnt in sorted(latest["actions"].items(),
                                   key=lambda x: -x[1])[:8]:
                click.echo(f"    {act:<28} {cnt}")
            click.echo()
            click.echo(f"  Log: {LOG_FILE}")
            time.sleep(interval)
    except KeyboardInterrupt:
        stop.set()
        click.secho("\n[OK] Telemetria encerrada.", fg="green")
```

### ⚡ [Hades] `doxoade/commands/web_systems/run.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** _require_pywebview, run_app, __init__, diag, flush

```python
from __future__ import annotations
import json
import sys
from pathlib import Path
from .serve import serve_app, stop_server
from .web_log import get_logger
class _DiagBridge:
    def __init__(self, app: str, verbose: bool = False):
        self._runtime = get_logger(app, "runtime", verbose)
        self._error = get_logger(app, "error", verbose)
        self._count = 0
    def diag(self, payload: str) -> str:
        try: rec = json.loads(payload)
        except json.JSONDecodeError:
            self._error.warning("payload inválido: %s", payload[:200])
            return "err:bad_json"
        kind = rec.get("kind", "?")
        data = rec.get("data") or {}
        self._count += 1
        if kind == "console":
            level = data.get("level", "info").upper()
            msg = data.get("msg", "")
            if level == "ERROR": self._error.error("JS_CONSOLE: %s", msg)
            else: self._runtime.info("JS_CONSOLE [%s]: %s", level, msg)
        elif kind == "network":
            n_type = data.get("type")
            if n_type == "req_start": self._runtime.debug("NET -> %s %s", data.get("method"), data.get("url"))
            elif n_type == "req_end": self._runtime.info("NET <- %s %s [%s] (%sms)", data.get("method"), data.get("url"), data.get("status"), data.get("time_ms"))
            elif n_type == "req_error": self._error.error("NET X %s %s: %s", data.get("method"), data.get("url"), data.get("error"))
        elif kind == "exec":
            fn = data.get("fn")
            if data.get("type") == "start": self._runtime.debug("EXEC > %s", fn)
            elif data.get("type") == "end": self._runtime.info("EXEC < %s (%sms)", fn, data.get("time_ms"))
            elif data.get("type") == "error": self._error.error("EXEC X %s: %s", fn, data.get("error"))
        elif kind == "error":
            self._error.error("js_error msg=%s src=%s line=%s col=%s",
                data.get("msg"), data.get("src"), data.get("line"), data.get("col"))
            if data.get("stack"): self._error.debug("stack:\n%s", data["stack"])
        elif kind == "unhandledrejection": self._error.error("unhandled_promise reason=%s", data.get("reason"))
        elif kind == "perf": self._runtime.info("perf domready=%sms", data.get("domready"))
        else: self._runtime.info("evt kind=%s data=%s", kind, data)
        return "ok"
    def flush(self) -> str: return json.dumps({"count": self._count})
def _require_pywebview():
    try:
        import webview
        return webview
    except Exception as e:
        raise SystemExit(
            f"Falha ao carregar pywebview.\n"
            f"Erro original: {type(e).__name__}: {e}\n"
            f"\nDica: No Windows, pywebview requer pythonnet, que por sua vez requer\n"
            f"o .NET Framework ou .NET SDK instalado. Verifique sua instalação do .NET."
        ) from e
def run_app(
    app: str,
    host: str = "127.0.0.1",
    port: int = 0,
    title: str | None = None,
    width: int = 1100,
    height: int = 760,
    debug: bool = False,
    verbose: bool = False,
) -> None:
    webview = _require_pywebview()
    server, url = serve_app(app, host=host, port=port, verbose=verbose)
    log = get_logger(app, "runtime", verbose)
    log.info("run %s via %s", app, url)
    bridge = _DiagBridge(app, verbose)
    window = webview.create_window(
        title=title or f"doxoade · {app}",
        url=url,
        width=width,
        height=height,
        js_api=bridge,
        text_select=True,
    )
    adapter = f"""
    (function () {{
      if (window.__doxoade && window.pywebview && window.pywebview.api) {{
        var orig = window.__doxoade.emit;
        window.__doxoade.emit = function (kind, payload) {{
          orig(kind, payload);
          try {{
            window.pywebview.api.diag(JSON.stringify(
              {{ t: Date.now(), kind: kind, app: {json.dumps(app)}, data: payload }}
            ));
          }} catch (e) {{}}
        }};
      }}
    }})();
    """
    window.events.loaded += lambda: window.evaluate_js(adapter)
    try: webview.start(debug=debug)
    finally:
        log.info("janela fechada, parando servidor")
        stop_server(server)
```

### ⚡ [Poseidon] `doxoade/commands/web_systems/serve.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** _free_port, serve_app, stop_server, __init__, log_message, end_headers

```python
from __future__ import annotations
import socket
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .web_log import get_logger
class _QuietHandler(SimpleHTTPRequestHandler):
    def __init__(self, *a, logger=None, **kw):
        self._logger = logger
        super().__init__(*a, **kw)
    def log_message(self, fmt, *args):
        if self._logger: self._logger.debug("http " + fmt, *args)
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
def _free_port(host: str, start: int) -> int:
    for port in range(start, start + 50):
        try:
            with socket.socket() as s:
                s.bind((host, port))
                return port
        except OSError: continue
    raise OSError(f"nenhama porta livre em {host}:{start}-{start+49}")
def serve_app(
    app: str,
    host: str = "127.0.0.1",
    port: int = 0,
    directory: Path | None = None,
    open_browser: bool = False,
    verbose: bool = False,
) -> tuple[ThreadingHTTPServer, str]:
    root = directory or Path.cwd() / "dist" / app
    if not root.is_dir(): raise FileNotFoundError(f"dist ausente: {root} (rode 'websys build {app}' primeiro)")
    port = port or _free_port(host, 8765)
    log = get_logger(app, "runtime", verbose)
    handler = lambda *a, **kw: _QuietHandler(*a, directory=str(root), logger=log, **kw)
    server = ThreadingHTTPServer((host, port), handler)
    url = f"http://{host}:{port}/"
    log.info("serve %s em %s", app, url)
    t = threading.Thread(target=server.serve_forever, daemon=True, name=f"websys-{app}")
    t.start()
    if open_browser: webbrowser.open(url)
    return server, url
def stop_server(server: ThreadingHTTPServer) -> None: server.shutdown()
```

### ⚡ [Dionísio] `doxoade/commands/web_systems/static/counter.html`
- **Complexity:** 0 | **Status:** unknown

### ⚡ [Dionísio] `doxoade/commands/web_systems/static/index.html`
- **Complexity:** 22 | **Status:** unknown

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test App</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>Test App</h1>
            <p>Sistema de teste para WebView2</p>
        </header>
        <main>
            <section class="info">
                <h2>Informações</h2>
                <p>Este é um sistema de teste montado pelo builder do doxoade.</p>
                <ul>
                    <li>HTML otimizado</li>
                    <li>CSS inline</li>
                    <li>JavaScript otimizado</li>
                </ul>
            </section>
        </main>
        <footer>
            <p>doxoade web system v1.0</p>
        </footer>
    </div>
    <script src="script.js"></script>
</body>
</html>
```

### ⚡ [Dionísio] `doxoade/commands/web_systems/static/script.js`
- **Complexity:** 3 | **Status:** unknown

```javascript
'use strict';
class Counter {
    constructor() {
        this.count = 0;
        this.countEl = document.getElementById('count');
        this.incrementBtn = document.getElementById('increment');
        this.decrementBtn = document.getElementById('decrement');
        this.init();
    }
    init() {
        this.incrementBtn.addEventListener('click', () => this.increment());
        this.decrementBtn.addEventListener('click', () => this.decrement());
        this.updateDisplay();
        console.log('[Counter] initialized');
    }
    increment() {
        this.count++;
        this.updateDisplay();
        this.log('incremented');
    }
    decrement() {
        this.count--;
        this.updateDisplay();
        this.log('decremented');
    }
    updateDisplay() {
        this.countEl.textContent = this.count;
        this.countEl.style.transform = 'scale(1.2)';
        setTimeout(() => {
            this.countEl.style.transform = 'scale(1)';
        }, 100);
    }
    log(action) {
        console.log(`[Counter] ${action}: ${this.count}`);
    }
}
class App {
    constructor() {
        this.counter = null;
        this.init();
    }
    init() {
        console.log('[App] initializing...');
        this.counter = new Counter();
        console.log('[App] initialized');
    }
}
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => new App());
} else {
    new App();
}
```

### ⚡ [Dionísio] `doxoade/commands/web_systems/static/style.css`
- **Complexity:** 20 | **Status:** unknown

```css
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}
body {
    font-family: 'JetBrains Mono', 'Courier New', monospace;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    min-height: 100vh;
    line-height: 1.6;
}
.container {
    max-width: 800px;
    margin: 0 auto;
    padding: 40px 20px;
}
header {
    text-align: center;
    margin-bottom: 40px;
}
header h1 {
    font-size: 2.5rem;
    margin-bottom: 10px;
}
header p {
    font-size: 1rem;
    opacity: 0.9;
}
main {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    border-radius: 12px;
    padding: 30px;
    margin-bottom: 30px;
}
.counter-section {
    margin-bottom: 30px;
    text-align: center;
}
.counter-section h2 {
    margin-bottom: 20px;
    font-size: 1.5rem;
}
.counter {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 20px;
}
.counter button {
    background: #fff;
    color: #667eea;
    border: none;
    width: 50px;
    height: 50px;
    border-radius: 50%;
    font-size: 1.5rem;
    font-weight: bold;
    cursor: pointer;
    transition: transform 0.2s, box-shadow 0.2s;
}
.counter button:hover {
    transform: scale(1.1);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}
.counter button:active {
    transform: scale(0.95);
}
#count {
    font-size: 3rem;
    font-weight: bold;
    min-width: 100px;
}
.info h2 {
    margin-bottom: 15px;
    font-size: 1.5rem;
}
.info p {
    margin-bottom: 15px;
}
.info ul {
    list-style: none;
    padding-left: 0;
}
.info li {
    padding: 8px 0;
    padding-left: 20px;
    position: relative;
}
.info li::before {
    content: '▸';
    position: absolute;
    left: 0;
    color: #ffd700;
}
footer {
    text-align: center;
    opacity: 0.8;
    font-size: 0.9rem;
}
```

### ⚡ [Hades] `doxoade/commands/web_systems/telemetry_desktop.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** parse_log_line, stream_telemetry, start_collector

```python
from __future__ import annotations
import json
import re
import time
import threading
from pathlib import Path
from typing import Optional, Callable
LOG_DIR = Path.cwd() / ".doxoade" / "websys" / "sysutils_gui"
LOG_FILE = LOG_DIR / "sysutils_gui.log"
_JS_MSG_RE = re.compile(r'\[JS→PY\]\s+\["(.+)"\]\s*$')
_RT_RE = re.compile(r'\[HERMES\]\s+→\s+resposta\s+id=(\S+)\s+status=(\S+)\s+len=(\d+)')
def parse_log_line(line: str) -> Optional[dict]:
    m = _JS_MSG_RE.search(line)
    if m:
        raw = m.group(1)
        raw = raw.replace('\\"', '"').replace('\\\\', '\\')
        try:
            msg = json.loads(raw)
            return {
                "kind": "js_message",
                "id": msg.get("id"),
                "action": msg.get("action"),
                "payload": msg.get("payload", {}),
                "size": len(raw),
            }
        except json.JSONDecodeError as e:
            action_m = re.search(r'"action"\s*:\s*"([^"]+)"', raw)
            if action_m:
                return {
                    "kind": "js_message_partial",
                    "action": action_m.group(1),
                    "parse_error": str(e),
                }
            return {"kind": "parse_fail", "raw": raw[:200]}
    m = _RT_RE.search(line)
    if m:
        return {
            "kind": "roundtrip",
            "id": m.group(1),
            "status": m.group(2),
            "len": int(m.group(3)),
        }
    return None
def stream_telemetry(on_event: Optional[Callable] = None,
                     stop: Optional[threading.Event] = None,
                     debug: bool = False):
    if not LOG_FILE.exists():
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        LOG_FILE.touch()
    stop = stop or threading.Event()
    with LOG_FILE.open("r", encoding="utf-8", errors="replace") as f:
        f.seek(0, 2)  
        while not stop.is_set():
            line = f.readline()
            if line:
                if debug: print(f"[DEBUG] Lendo: {line.rstrip()[:120]}")
                ev = parse_log_line(line)
                if ev:
                    if debug: print(f"[DEBUG] Parseado: {ev}")
                    if on_event: on_event(ev)
            else: time.sleep(0.3)
def start_collector(on_event: Optional[Callable] = None,
                    debug: bool = False
                    ) -> tuple[threading.Thread, threading.Event]:
    stop = threading.Event()
    t = threading.Thread(target=stream_telemetry,
                         args=(on_event, stop, debug),
                         daemon=True, name="telemetry-desktop")
    t.start()
    return t, stop
```

### ⚡ [Dionísio] `doxoade/commands/web_systems/web_log.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** log_dir, log_file, get_logger, read_log, clear_log

```python
from __future__ import annotations
import logging
import sys
from pathlib import Path
LOG_ROOT = Path(".doxoade") / "websys"
CHANNELS = ("build", "runtime", "error")
def log_dir(app: str) -> Path: return LOG_ROOT / app
def log_file(app: str, channel: str = "build") -> Path: return log_dir(app) / f"{channel}.log"
def get_logger(app: str, channel: str = "build", verbose: bool = False) -> logging.Logger:
    name = f"doxoade.websys.{app}.{channel}"
    lg = logging.getLogger(name)
    lg.setLevel(logging.DEBUG)
    lg.propagate = False
    if lg.handlers:  
        return lg
    path = log_file(app, channel)
    path.parent.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)-7s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    fh = logging.FileHandler(path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    lg.addHandler(fh)
    sh = logging.StreamHandler(sys.stderr)
    sh.setLevel(logging.DEBUG if verbose else logging.INFO)
    sh.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))
    lg.addHandler(sh)
    return lg
def read_log(app: str, channel: str = "build", tail: int | None = None) -> str:
    path = log_file(app, channel)
    if not path.exists(): return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    if tail: text = "\n".join(text.splitlines()[-tail:])
    return text
def clear_log(app: str, channel: str | None = None) -> int:
    targets = [channel] if channel else list(CHANNELS)
    n = 0
    for ch in targets:
        p = log_file(app, ch)
        if p.exists():
            p.unlink()
            n += 1
    return n
```

### ⚡ [Zeus] `doxoade/commands/android.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** ensure_storage_access, get_android_download_dir, android_group, export_to_android, import_from_android

```python
import click
import os
import shutil
import sys
import subprocess
from datetime import datetime
from doxoade.tools.doxcolors import Fore
from doxoade.tools.system_utils import is_termux
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
def ensure_storage_access():
    storage_path = os.path.expanduser('~/storage')
    if not os.path.exists(storage_path):
        click.echo(Fore.YELLOW + '[ANDROID] Configurando acesso ao armazenamento (termux-setup-storage)...')
        try:
            subprocess.run(['termux-setup-storage'], check=True)
            click.echo(Fore.GREEN + '   > Solicitação enviada. Aceite o popup no Android.')
            click.echo(Fore.WHITE + "   > Se a pasta '~/storage' não aparecer, reinicie o Termux.")
        except FileNotFoundError:
            click.echo(Fore.RED + "[ERRO] Comando 'termux-setup-storage' não encontrado.")
            return False
    return os.path.exists(storage_path) or os.path.exists(os.path.expanduser('~/storage/shared'))
def get_android_download_dir():
    options = [os.path.expanduser('~/storage/downloads'), os.path.expanduser('~/storage/shared/Download'), '/sdcard/Download']
    for path in options:
        if os.path.exists(path): return path
    return None
@click.group('android')
def android_group():
    if not is_termux(): click.echo(Fore.YELLOW + '[AVISO] Este comando foi projetado para o ambiente Termux (Android).')
@android_group.command('export')
@click.argument('target', default='.')
@click.option('--zip', '-z', is_flag=True, help='Exporta como arquivo ZIP.')
@click.option('--name', '-n', help='Nome da pasta/arquivo de destino.')
def export_to_android(target, zip, name):
    with ExecutionLogger('android-export', target, {}) as _:
        if not ensure_storage_access():
            click.echo(Fore.RED + '[FALHA] Sem acesso ao armazenamento.')
            sys.exit(1)
        dest_root = get_android_download_dir()
        if not dest_root:
            click.echo(Fore.RED + '[FALHA] Pasta de Downloads não encontrada.')
            sys.exit(1)
        project_name = name or os.path.basename(os.path.abspath(target))
        export_folder = os.path.join(dest_root, 'DoxoadeExports')
        os.makedirs(export_folder, exist_ok=True)
        ignore_list = shutil.ignore_patterns('venv', '.git', '__pycache__', 'pytest_temp_dir', '.doxoade_cache', 'tmp', '*.pyc', '.pytest_cache')
        if zip:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            zip_name = f'{project_name}_{timestamp}'
            zip_path = os.path.join(export_folder, zip_name)
            click.echo(Fore.CYAN + f"Compactando '{target}' para '{zip_path}.zip'...")
            try:
                shutil.make_archive(zip_path, 'zip', target)
                click.echo(Fore.GREEN + f'[OK] Arquivo salvo em: {zip_path}.zip')
            except Exception as e: click.echo(Fore.RED + f'[ERRO] Falha na compactação: {e}')
        else:
            dest_path = os.path.join(export_folder, project_name)
            if os.path.exists(dest_path):
                click.echo(Fore.YELLOW + f'   > Substituindo pasta existente: {dest_path}')
                shutil.rmtree(dest_path)
            click.echo(Fore.CYAN + f"Copiando '{target}' para '{dest_path}'...")
            try:
                shutil.copytree(target, dest_path, dirs_exist_ok=True, ignore=ignore_list, ignore_dangling_symlinks=True)
                click.echo(Fore.GREEN + '[OK] Exportação concluída.')
            except shutil.Error as e: click.echo(Fore.YELLOW + f'[AVISO] Alguns arquivos não foram copiados: {e}')
            except Exception as e: click.echo(Fore.RED + f'[ERRO] Falha na cópia: {e}')
@android_group.command('import')
@click.argument('filename')
def import_from_android(filename):
    src_root = get_android_download_dir()
    if not src_root: return
    candidates = [os.path.join(src_root, 'DoxoadeExports', filename), os.path.join(src_root, filename)]
    src_path = None
    for c in candidates:
        if os.path.exists(c):
            src_path = c
            break
    if not src_path:
        click.echo(Fore.RED + f"[ERRO] '{filename}' não encontrado em Downloads.")
        return
    click.echo(Fore.CYAN + f"Importando '{src_path}'...")
    try:
        if os.path.isfile(src_path): shutil.copy2(src_path, '.')
        elif os.path.isdir(src_path):
            dest = os.path.join('.', os.path.basename(src_path))
            shutil.copytree(src_path, dest, dirs_exist_ok=True)
        click.echo(Fore.GREEN + '[OK] Importação concluída.')
    except Exception as e: click.echo(Fore.RED + f'[ERRO] Falha na importação: {e}')
```

### ⚡ [Zeus] `doxoade/commands/gui_cmd.py`
- **Complexity:** 34 | **Status:** stable
- **Functions:** gui_group, build_gui, fetch_deps, diag_gui, gui_softclub, _default_browser_exe, _open_image
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import os
import subprocess
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.filesystem import _find_project_root
from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain
@click.group('gui')
def gui_group(): pass
@gui_group.command('build')
def build_gui():
    doxoade_dir = Path(__file__).resolve().parents[1]
    native_src_dir = doxoade_dir / "tools" / "benzaiten_gui" / "native"
    project_root = Path(_find_project_root(os.getcwd()))
    from doxoade.tools.benzaiten_gui.core import _find_benzaiten_bin_dir
    out_dir, is_global = _find_benzaiten_bin_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    click.echo(f"{Fore.CYAN}{Style.BRIGHT}--- [BENZAITEN FORGE] Compilando Motor Gráfico ---{Style.RESET_ALL}")
    if is_global: click.echo(f"{Fore.YELLOW}  ⚠ Usando diretório global: {out_dir}{Style.RESET_ALL}")
    toolchain = NexusToolchain()
    if not toolchain.detect():
        click.echo(f"{Fore.RED}[ERRO] Compilador GCC não encontrado.{Style.RESET_ALL}")
        return
    compiler = toolchain.compiler_path
    if os.name == 'nt':
        src = native_src_dir / "dxgui_win.c"
        out = out_dir / "dxgui.dll"
        inc_webview = native_src_dir / "include"
        inc_webview2 = native_src_dir / "include" / "webview2"
        gpp = str(Path(compiler).parent / "g++.exe")
        if not Path(gpp).exists(): gpp = compiler
        webview_h = inc_webview / "webview" / "webview.h"
        wv2_h = inc_webview2 / "WebView2.h"
        loader = out_dir / "WebView2Loader.dll"
        if not loader.exists():
            from doxoade.tools.benzaiten_gui.core import _find_benzaiten_bin_dir
            global_dir, is_g = _find_benzaiten_bin_dir()
            if is_g:
                global_loader = global_dir / "WebView2Loader.dll"
                if global_loader.exists():
                    click.echo(f"{Fore.YELLOW}  Copiando WebView2Loader.dll do projeto base...{Style.RESET_ALL}")
                    shutil.copy2(global_loader, loader)
        missing = []
        if not webview_h.exists(): missing.append("webview/webview.h")
        if not wv2_h.exists(): missing.append("WebView2.h (NuGet SDK)")
        if not loader.exists(): missing.append("WebView2Loader.dll")
        if missing:
            click.echo(f"{Fore.RED}[ERRO] Dependências ausentes: {', '.join(missing)}\n"
                       f"       Execute: doxoade gui fetch-deps{Style.RESET_ALL}")
            return
        import_lib = out_dir / "libWebView2Loader.a"
        if not import_lib.exists():
            dlltool = str(Path(compiler).parent / "dlltool.exe")
            if Path(dlltool).exists():
                click.echo(f"{Fore.YELLOW}  Gerando import lib para WebView2Loader...{Style.RESET_ALL}")
                subprocess.run([
                    dlltool, "-D", str(loader), "-l", str(import_lib)
                ], capture_output=True, text=True)
        cmd = [
            gpp, "-shared", "-O2", "-std=c++17",
            "-DSOTERIA_CORE",
            f"-I{inc_webview}",
            f"-I{inc_webview2}",
            "-o", str(out), str(src),
            "-mwindows",
            "-lgdi32", "-luser32",
            "-lole32", "-loleaut32", "-luuid", "-lshlwapi",
            f"-L{out_dir}",
            "-lWebView2Loader",
        ]
        os_name = "Windows"
        used_cmp = gpp
    else:
        src = native_src_dir / "dxgui_x11.c"
        out = out_dir / "libdxgui.so"
        cmd = [compiler, "-shared", "-O2", "-fPIC",
               "-o", str(out), str(src), "-lX11"]
        os_name = "Linux"
        used_cmp = compiler
    if not src.exists():
        click.echo(f"{Fore.RED}[ERRO] Fonte não encontrada: {src}{Style.RESET_ALL}")
        return
    try:
        click.echo(f"{Fore.YELLOW}⚙️  Metalurgia ativada para {os_name} usando: {Path(used_cmp).name}...{Style.RESET_ALL}")
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        try: rel = out.relative_to(project_root)
        except ValueError: rel = Path(os.path.relpath(out, project_root))
        click.echo(f"{Fore.GREEN}✅ Sucesso! DLL forjada em: {rel}{Style.RESET_ALL}")
    except subprocess.CalledProcessError as e: click.echo(f"{Fore.RED}❌ Falha na compilação:\n{e.stderr}{Style.RESET_ALL}")
@gui_group.command('fetch-deps')
def fetch_deps():
    if os.name != 'nt':
        click.echo(f"{Fore.YELLOW}fetch-deps é necessário apenas no Windows.{Style.RESET_ALL}")
        return
    doxoade_dir    = Path(__file__).resolve().parents[1]
    native_src_dir = doxoade_dir / "tools" / "benzaiten_gui" / "native"
    inc_dir        = native_src_dir / "include"
    inc_wv2_dir    = inc_dir / "webview2"
    inc_dir.mkdir(parents=True, exist_ok=True)
    inc_wv2_dir.mkdir(parents=True, exist_ok=True)
    project_root = Path(_find_project_root(os.getcwd()))
    out_dir      = project_root / ".doxoade" / "benzaiten"
    out_dir.mkdir(parents=True, exist_ok=True)
    import urllib.request
    import urllib.error
    import zipfile
    import io
    NUGET_PKG  = "Microsoft.Web.WebView2"
    NUGET_VER  = "1.0.2792.45"
    NUGET_URL  = f"https://www.nuget.org/api/v2/package/{NUGET_PKG}/{NUGET_VER}"
    loader_dst = out_dir / "WebView2Loader.dll"
    wv2h_dst   = inc_wv2_dir / "WebView2.h"
    need_nuget = (not loader_dst.exists()) or (not wv2h_dst.exists())
    if need_nuget:
        click.echo(f"{Fore.CYAN}--- [DEPS] Baixando pacote NuGet {NUGET_PKG} {NUGET_VER} ---{Style.RESET_ALL}")
        try:
            req = urllib.request.Request(NUGET_URL, headers={"User-Agent": "doxoade/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r: nupkg_data = r.read()
            click.echo(f"{Fore.YELLOW}  Extraindo artefatos...{Style.RESET_ALL}")
            with zipfile.ZipFile(io.BytesIO(nupkg_data)) as zf:
                names = zf.namelist()
                if not loader_dst.exists():
                    DLL_PATH = "runtimes/win-x64/native/WebView2Loader.dll"
                    if DLL_PATH in names:
                        loader_dst.write_bytes(zf.read(DLL_PATH))
                        click.echo(f"{Fore.GREEN}  ✔ WebView2Loader.dll ({loader_dst.stat().st_size // 1024} KB){Style.RESET_ALL}")
                    else: click.echo(f"{Fore.RED}  ❌ WebView2Loader.dll não encontrada no pacote{Style.RESET_ALL}")
                if not wv2h_dst.exists():
                    WV2H_PATH = "build/native/include/WebView2.h"
                    if WV2H_PATH in names:
                        wv2h_dst.write_bytes(zf.read(WV2H_PATH))
                        click.echo(f"{Fore.GREEN}  ✔ WebView2.h ({wv2h_dst.stat().st_size // 1024} KB){Style.RESET_ALL}")
                    else:
                        candidates = [n for n in names if n.endswith("WebView2.h")]
                        if candidates:
                            wv2h_dst.write_bytes(zf.read(candidates[0]))
                            click.echo(f"{Fore.GREEN}  ✔ WebView2.h (via {candidates[0]}){Style.RESET_ALL}")
                        else: click.echo(f"{Fore.RED}  ❌ WebView2.h não encontrado no pacote NuGet{Style.RESET_ALL}")
        except urllib.error.URLError as e:
            click.echo(f"{Fore.RED}  ❌ Falha de rede ao acessar NuGet: {e}{Style.RESET_ALL}")
            return
        except Exception as e:
            click.echo(f"{Fore.RED}  ❌ Falha ao processar pacote NuGet: {e}{Style.RESET_ALL}")
            return
    else: click.echo(f"{Fore.GREEN}✔ WebView2Loader.dll e WebView2.h já presentes.{Style.RESET_ALL}")
    webview_h = inc_dir / "webview" / "webview.h"
    if webview_h.exists(): click.echo(f"{Fore.GREEN}✔ webview/webview headers já presentes.{Style.RESET_ALL}")
    else:
        click.echo(f"{Fore.CYAN}--- [DEPS] Baixando webview/webview headers ---{Style.RESET_ALL}")
        ZIPBALL_URL = "https://github.com/webview/webview/archive/refs/heads/master.zip"
        try:
            req = urllib.request.Request(ZIPBALL_URL, headers={"User-Agent": "doxoade/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r: data = r.read()
            PREFIX = "webview-master/core/include/"
            extracted = 0
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                for name in zf.namelist():
                    if name.startswith(PREFIX) and not name.endswith('/'):
                        rel  = name[len(PREFIX):]
                        dest = inc_dir / rel
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(zf.read(name))
                        extracted += 1
            if extracted == 0:
                click.echo(f"{Fore.RED}  ❌ Nenhum header extraído do zipball{Style.RESET_ALL}")
                return
            click.echo(f"{Fore.GREEN}  ✔ {extracted} headers instalados{Style.RESET_ALL}")
        except Exception as e:
            click.echo(f"{Fore.RED}  ❌ Falha ao baixar webview headers: {e}{Style.RESET_ALL}")
            return
    click.echo(f"{Fore.GREEN}✅ Dependências prontas. Rode: doxoade gui build{Style.RESET_ALL}")
@gui_group.command('diag')
def diag_gui():
    click.echo(f"{Fore.CYAN}{Style.BRIGHT}--- [BENZAITEN DIAGNOSTIC] ---{Style.RESET_ALL}")
    doxoade_dir    = Path(__file__).resolve().parents[1]
    native_src_dir = doxoade_dir / "tools" / "benzaiten_gui" / "native"
    root       = Path(_find_project_root(os.getcwd()))
    bin_dir    = root / ".doxoade" / "benzaiten"
    lib_name   = "dxgui.dll" if os.name == 'nt' else "libdxgui.so"
    target_lib = bin_dir / lib_name
    inc_dir = native_src_dir / "include"
    checks = [
        ("webview/webview.h", inc_dir / "webview" / "webview.h"),
        ("WebView2.h (NuGet)", inc_dir / "webview2" / "WebView2.h"),
    ]
    if os.name == 'nt': checks.append(("WebView2Loader.dll", bin_dir / "WebView2Loader.dll"))
    checks.append((lib_name, target_lib))
    all_ok = True
    for label, path in checks:
        if path.exists():
            size = f" ({path.stat().st_size // 1024} KB)" if path.suffix != '.h' else ""
            click.echo(f"  {Fore.GREEN}✔ {label}:{Style.RESET_ALL}{size} OK")
        else:
            click.echo(f"  {Fore.RED}✘ {label}:{Style.RESET_ALL} Ausente — rode 'doxoade gui fetch-deps'")
            all_ok = False
    if not target_lib.exists(): return
    import ctypes
    try:
        if os.name == 'nt': os.add_dll_directory(str(bin_dir))
        lib = ctypes.CDLL(str(target_lib))
        click.echo(f"  {Fore.GREEN}✔ Ligação Ctypes:{Style.RESET_ALL} OK")
        symbols = [
            "dxgui_create_window", "dxgui_navigate",
            "dxgui_load_html",     "dxgui_eval_js",
            "dxgui_set_ready_callback", "dxgui_set_msg_callback",
            "dxgui_is_ready",      "dxgui_run_loop",
        ]
        missing = [s for s in symbols if not hasattr(lib, s)]
        if not missing: click.echo(f"  {Fore.GREEN}✔ Símbolos Exportados:{Style.RESET_ALL} Todos os {len(symbols)} presentes.")
        else:
            click.echo(f"  {Fore.YELLOW}⚠ Símbolos Ausentes:{Style.RESET_ALL} {missing}")
            click.echo(f"     → DLL antiga. Rode: doxoade gui build")
    except OSError as e: click.echo(f"  {Fore.RED}✘ Ligação Ctypes:{Style.RESET_ALL} {e}")
@gui_group.command('softclub')
@click.option('--run', is_flag=True, help='🖼️ Abre a janela SoftClub (Fase 1).')
@click.option('--theme', default='night', type=click.Choice(['day', 'night']))
@click.option('--seed', default=7, type=int)
@click.option('--width', default=800, show_default=True)
@click.option('--height', default=600, show_default=True)
def gui_softclub(run, theme, seed, width, height):
    if not run:
        click.echo('Use --run para abrir a janela SoftClub.')
        return
    from doxoade.tools.benzaiten_gui.softclub.notes_app import run_notes_gui
    from pathlib import Path
    from doxoade.tools.filesystem import _find_project_root
    project_root = Path(_find_project_root(os.getcwd()))
    run_notes_gui(project_root, theme_name=theme, seed=seed, width=width, height=height)
def _default_browser_exe():
    if os.name != 'nt': return None
    try:
        import winreg
        import re as _re
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r'Software\Microsoft\Windows\Shell\Associations\UrlAssociations\http\UserChoice'
        ) as k:
            prog_id, _ = winreg.QueryValueEx(k, 'ProgId')          
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, rf'{prog_id}\shell\open\command') as k2: cmd, _ = winreg.QueryValueEx(k2, '')                   
        m = _re.search(r'"([^"]+)"', cmd)
        return (m.group(1) if m else cmd.split(' ')[0]) or None
    except Exception: return None
def _open_image(path):
    p = str(path)
    exe = _default_browser_exe()
    if exe and os.path.exists(exe):
        try:
            subprocess.Popen([exe, p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except OSError: pass
    try:
        os.startfile(p)
        return True
    except OSError: pass
    try:
        import webbrowser
        return webbrowser.open(Path(p).as_uri())
    except Exception: return False
```
