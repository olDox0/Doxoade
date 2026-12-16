"""Builder de sistemas web para WebView2. Sem dependências de terceiros."""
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


# ── Webcheck: validador HTML leve via stdlib ───────────────────────────────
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
        if tag not in self.void_tags:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.void_tags:
            return
        if not self.stack:
            self.errors.append(f"Tag de fechamento órfã: </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errors.append(
                f"Má aninhamento: esperado </{self.stack[-1]}>, encontrado </{tag}>"
            )

    def get_errors(self) -> list[str]:
        errs = list(self.errors)
        for tag in self.stack:
            errs.append(f"Tag não fechada: <{tag}>")
        return errs


# ── Runtime de diagnóstico (Shadowing) ─────────────────────────────────────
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
    var id = el.id ? '#' + el.id : '';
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
""".strip()


class WebBuilder:
    """Monta HTML + CSS + JS em artefato único para WebView2."""

    def __init__(self, root: Path | None = None):
        self.root = Path(root or Path.cwd())
        self.static_dir = self.root / "static"
        self.backend_dir = self.root / "backend"

    # ── API pública ────────────────────────────────────────────────────────
    def list_systems(self) -> list[str]:
        if not self.static_dir.exists():
            return []
        return sorted(
            d.name for d in self.static_dir.iterdir()
            if d.is_dir() and not d.name.startswith(("_", "."))
        )

    def build(
        self,
        app: str,
        output_dir: str = "dist",
        minify: bool = False,
        inline: bool = True,
        diagnostics: bool = True,
        shadow: bool = False,
        validate_html: bool = True,
        verbose: bool = False,
    ) -> BuildResult:
        t0 = time.perf_counter()
        log = get_logger(app, "build", verbose)
        res = BuildResult(success=False, app=app)
        log.info("=== build start: %s ===", app)

        try:
            src = self.static_dir / app
            if not src.is_dir():
                raise FileNotFoundError(f"sistema '{app}' não existe em {src}")

            html = self._read(src / "index.html", required=True)
            css = self._read(src / "style.css")
            js = self._read(src / "script.js")

            html = self._resolve_includes(html, src, log, res, depth=0)

            if validate_html:
                v = _HTMLValidator()
                try:
                    v.feed(html)
                    for err in v.get_errors():
                        log.warning("WEBCHECK: %s", err)
                        res.warnings.append(f"HTML: {err}")
                except Exception as e:
                    log.warning("WEBCHECK falhou ao analisar: %s", e)

            if shadow:
                js = self._apply_shadowing(js, app)
                log.debug("shadowing aplicado (console, fetch, trace)")

            if minify:
                css = self._minify_css(css)
                js = self._strip_js_comments(js)
                log.debug("minify aplicado (conservador)")

            if diagnostics:
                js = DIAGNOSTIC_RUNTIME.replace(
                    "window.__DOXOADE_APP__", json.dumps(app)
                ) + "\n" + self._wrap_iife(js)
            else:
                js = self._wrap_iife(js)

            out = self.root / output_dir / app
            out.mkdir(parents=True, exist_ok=True)

            if inline:
                final = self._inline(html, css, js, src)
                (out / "index.html").write_text(final, encoding="utf-8")
            else:
                (out / "index.html").write_text(html, encoding="utf-8")
                (out / "style.css").write_text(css, encoding="utf-8")
                (out / "script.js").write_text(js, encoding="utf-8")

            assets = src / "assets"
            if assets.is_dir():
                shutil.copytree(assets, out / "assets", dirs_exist_ok=True)
                log.debug("assets copiados")

            size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
            elapsed = (time.perf_counter() - t0) * 1000

            res.manifest = {
                "app": app,
                "built_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "inline": inline,
                "minify": minify,
                "diagnostics": diagnostics,
                "shadow": shadow,
                "sources": self._hashes(src),
                "output_sha256": self._sha(out / "index.html"),
                "bytes": size,
                "build_time_ms": round(elapsed, 2),
                "warnings": res.warnings,
            }
            (out / "build.manifest.json").write_text(
                json.dumps(res.manifest, indent=2, ensure_ascii=False), encoding="utf-8"
            )

            res.success = True
            res.output_path = out
            res.size_kb = size / 1024
            res.build_time_ms = elapsed
            log.info("build ok: %s (%.2f KB, %.0f ms)", out, res.size_kb, elapsed)
            for w in res.warnings:
                log.warning("%s", w)
            return res

        except Exception as exc:
            log.exception("build falhou")
            res.error = f"{type(exc).__name__}: {exc}"
            res.build_time_ms = (time.perf_counter() - t0) * 1000
            return res

    def init_system(self, app: str, verbose: bool = False) -> tuple[bool, str]:
        log = get_logger(app, "build", verbose)
        src = self.static_dir / app
        if src.exists():
            return False, f"'{app}' já existe em {src}"

        (src / "components").mkdir(parents=True)
        (src / "assets").mkdir(parents=True)

        (src / "index.html").write_text(
            f"""<!DOCTYPE html>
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
""", encoding="utf-8")

        (src / "components" / "header.html").write_text(
            '<header><h1>' + app + '</h1></header>\n', encoding="utf-8")
        (src / "style.css").write_text(
            "* { box-sizing: border-box; margin: 0; padding: 0; }\n"
            "body { font-family: 'JetBrains Mono', monospace; padding: 24px; }\n",
            encoding="utf-8")
        (src / "script.js").write_text(
            "'use strict';\n\n"
            "function boot() {\n"
            "  document.getElementById('app').textContent = 'online';\n"
            "}\n\n"
            "if (document.readyState === 'loading') {\n"
            "  document.addEventListener('DOMContentLoaded', boot);\n"
            "} else {\n"
            "  boot();\n"
            "}\n", encoding="utf-8")

        log.info("sistema criado em %s", src)
        return True, str(src)

    # ── Internos ───────────────────────────────────────────────────────────
    def _read(self, path: Path, required: bool = False) -> str:
        if not path.exists():
            if required:
                raise FileNotFoundError(f"obrigatório ausente: {path}")
            return ""
        return path.read_text(encoding="utf-8")

    def _resolve_includes(self, html: str, src: Path, log, res: BuildResult,
                          depth: int, stack: tuple = ()) -> str:
        if depth > MAX_INCLUDE_DEPTH:
            raise RecursionError(f"include profundo demais: {' -> '.join(stack)}")

        def repl(m):
            name = m.group(1)
            if name in stack:
                raise RecursionError(f"include circular: {' -> '.join(stack + (name,))}")
            path = src / "components" / f"{name}.html"
            if not path.exists():
                msg = f"componente ausente: {name}"
                res.warnings.append(msg)
                log.warning(msg)
                return f"<!-- missing:{name} -->"
            log.debug("include %s (depth=%d)", name, depth)
            inner = path.read_text(encoding="utf-8")
            return self._resolve_includes(inner, src, log, res, depth + 1, stack + (name,))

        return INCLUDE_RE.sub(repl, html)

    def _inline(self, html: str, css: str, js: str, src: Path) -> str:
        """
        Embute TODOS os <link rel=stylesheet> e <script src> no HTML.
        Resolve caminhos relativos a 'src' (diretório do sistema).
        """
        link_re = re.compile(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*>', re.I)
        script_re = re.compile(
            r'<script\b([^>]*)src=["\']([^"\']+)["\'][^>]*>\s*</script>', re.I
        )

        # CSS: substitui TODOS os links por um único <style>
        html, n_css = link_re.subn(
            lambda _: f"<style>\n{css}\n</style>", html, count=1
        )
        if not n_css and css:
            html = html.replace("</head>", f"<style>\n{css}\n</style>\n</head>", 1)

        # JS: substitui CADA <script src> pelo arquivo correspondente
        def repl_script(m):
            attrs = m.group(1)
            name = m.group(2)
            if name == "script.js":
                return f"<script{attrs}>\n{js}\n</script>"
            p = src / name
            if p.exists():
                content = p.read_text(encoding="utf-8")
                return f"<script{attrs}>\n{content}\n</script>"
            # Arquivo não encontrado: mantém a tag (vai 404, mas não quebra o build)
            return m.group(0)

        html, n_js = script_re.subn(repl_script, html)

        # Fallback: se ainda sobrou algum <script src> e temos js, injeta antes de </body>
        if re.search(r'<script\b[^>]*src=', html) and js:
            html = html.replace("</body>", f"<script>\n{js}\n</script>\n</body>", 1)

        return html

    def _apply_shadowing(self, js_code: str, app: str) -> str:
        shadow_runtime = f"""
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
                        label: (this.id ? '#'+this.id : this.tagName.toLowerCase()) +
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
        if not js.strip():
            return ""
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
                    if nxt:
                        out.append(nxt)
                    i += 2
                    continue
                if c == quote:
                    quote = None
                i += 1
                continue
            if c in "\"'`":
                quote = c
                out.append(c)
                i += 1
                continue
            if c == "/" and nxt == "/":
                while i < n and js[i] != "\n":
                    i += 1
                continue
            if c == "/" and nxt == "*":
                i += 2
                while i < n and not (js[i] == "*" and i + 1 < n and js[i + 1] == "/"):
                    i += 1
                i += 2
                continue
            out.append(c)
            i += 1
        cleaned = "".join(out)
        return re.sub(r"\n\s*\n+", "\n", cleaned).strip()

    def _sha(self, path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:16]

    def _hashes(self, src: Path) -> dict:
        return {
            f.name: self._sha(f)
            for f in (src / "index.html", src / "style.css", src / "script.js")
            if f.exists()
        }
