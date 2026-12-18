# doxoade/tools/benzaiten_gui/faces_manager.py
"""
Orquestrador de Faces Benzaiten (ProDeNov §2.1.6.4).
Responsável por scaffold, registro global, build de launcher e execução.
Não faz renderização nem bridge Hermes — delega a core.py e hermes_router.py.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from doxoade.tools.filesystem import _find_project_root
from doxoade.tools.benzaiten_gui.core import _find_benzaiten_bin_dir

_TEMPLATE_DIR = Path(__file__).resolve().parent / "templates" / "web_app"
_REGISTRY_FILENAME = "faces_registry.json"


def _global_benzaiten_dir() -> Path:
    """Retorna %USERPROFILE%/.doxoade/benzaiten/ (motor global §5.7)."""
    return Path.home() / ".doxoade" / "benzaiten"


def _registry_path() -> Path:
    """Caminho do registro global de faces."""
    return _global_benzaiten_dir() / _REGISTRY_FILENAME


def _project_faces_dir() -> Path:
    """Diretório local de faces no projeto atual."""
    # Ajustado para a estrutura real: doxoade/doxoade/tools/faces/
    root = Path(_find_project_root(os.getcwd()))
    candidate = root / "doxoade" / "tools" / "faces"
    if candidate.exists():
        return candidate
    # Fallback para estrutura antiga
    return root / "tools" / "faces"


def _read_registry() -> dict:
    """Lê o registry global. Retorna {} se ausente ou corrompido."""
    p = _registry_path()
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_registry(data: dict) -> bool:
    """Escrita atômica no registry (tmp + rename). Retorna True se OK."""
    p = _registry_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(
            suffix=".tmp", prefix="faces_reg_", dir=str(p.parent)
        )
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, str(p))
        return True
    except OSError:
        if tmp:
            try:
                os.unlink(tmp)
            except Exception:
                pass
        return False


class FacesManager:
    """
    Orquestrador de ciclo de vida de faces Benzaiten.
    Boundaries (§2.1.6): NÃO importa BenzaitenWindow nem HermesRouter.
    Auto-build da DLL é delegado a gui_cmd.build_gui via subprocess.
    """

    def __init__(self):
        self._faces_dir = _project_faces_dir()
        # Ajustado para a estrutura real dos templates
        self._template_dir = Path(__file__).resolve().parent / "templates" / "web_app"
        if not self._template_dir.exists():
            # Fallback: buscar relativo ao project root
            root = Path(_find_project_root(os.getcwd()))
            alt = root / "doxoade" / "tools" / "benzaiten_gui" / "templates" / "web_app"
            if alt.exists():
                self._template_dir = alt

    def list_faces(self) -> dict:
        """Retorna {nome: {path, created_at, version}} do registry global."""
        return _read_registry()

    def scaffold(self, name: str, force: bool = False) -> tuple:
        """
        Cria estrutura frontend/ + backend/ a partir do template.
        Plano A: shutil.copytree do template interno.
        Plano B: Geração inline via string (se template ausente).
        Plano C: Erro descritivo com caminho esperado.
        Returns: (True, msg_sucesso) | (False, msg_erro)
        """
        target = self._faces_dir / name

        if not name.isidentifier():
            return False, f"Nome inválido '{name}'. Use apenas [a-zA-Z0-9_]."

        if target.exists() and not force:
            return False, (
                f"Face '{name}' já existe em {target}.\n"
                f"  Use --force para sobrescrever."
            )

        # Plano A: copiar template
        if self._template_dir.exists():
            try:
                if target.exists() and force:
                    shutil.rmtree(target)
                shutil.copytree(
                    self._template_dir, target,
                    dirs_exist_ok=force,
                )
            except OSError as e:
                return False, f"Falha ao copiar template: {e}"
        else:
            # Plano B: gerar inline (fallback mínimo)
            try:
                target.mkdir(parents=True, exist_ok=True)
                (target / "frontend").mkdir(exist_ok=True)
                (target / "backend").mkdir(exist_ok=True)
                (target / "frontend" / "index.html").write_text(
                    "<!DOCTYPE html><html><body><h1>" + name + "</h1></body></html>",
                    encoding="utf-8",
                )
                (target / "backend" / "app.py").write_text(
                    "# Placeholder backend\ndef run_face(): pass\n",
                    encoding="utf-8",
                )
            except OSError as e:
                return False, f"Falha ao gerar template inline: {e}"

        # Substituir placeholders {{APP_NAME}}
        for fpath in target.rglob("*"):
            if fpath.is_file() and fpath.suffix in (".html", ".js", ".py", ".css"):
                try:
                    content = fpath.read_text(encoding="utf-8")
                    if "{{APP_NAME}}" in content:
                        fpath.write_text(
                            content.replace("{{APP_NAME}}", name),
                            encoding="utf-8",
                        )
                except (OSError, UnicodeDecodeError):
                    pass

        # Criar face.json com metadados
        meta = {
            "name": name,
            "version": "0.1.0",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "shadow": True,
            "engine": "webview2",
        }
        try:
            (target / "face.json").write_text(
                json.dumps(meta, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

        # Registrar no global
        reg = _read_registry()
        reg[name] = {
            "path": str(target.resolve()),
            "created_at": meta["created_at"],
            "version": meta["version"],
        }
        if not _write_registry(reg):
            return True, f"{target} (AVISO: falha ao atualizar registry global)"

        return True, str(target)

    # ── BUILD ──────────────────────────────────────────────────────────────────

    def build(self, name, standalone=False, python_path=None):
        """
        Compila launcher C leve ou PyInstaller standalone.
        Plano A: Launcher C (<2s build).
        Plano B: Wrapper .bat/.sh se compilador ausente.
        Plano C: PyInstaller direto (lento, warn).
        Auto-build da DLL se ausente.
        """
        reg = _read_registry()
        if name not in reg:
            return False, f"Face '{name}' não registrada. Rode: faces --add {name}"

        face_path = Path(reg[name]["path"])
        if not face_path.exists():
            return False, f"Diretório da face não encontrado: {face_path}"

        dll_ok, dll_msg = self._ensure_dll()
        if not dll_ok:
            return False, f"DLL indisponível: {dll_msg}"

        out_exe = face_path / (f"{name}.exe" if os.name == "nt" else name)

        if standalone:
            return self._build_pyinstaller(name, face_path, out_exe)
        else:
            ok, msg = self._build_c_launcher(name, face_path, out_exe, python_path)
            if not ok:
                return self._build_wrapper_script(name, face_path, python_path)
            return ok, msg

    def _ensure_dll(self):
        """Verifica se dxgui.dll existe; se não, tenta auto-build."""
        # Usar o mesmo resolvedor que core.py usa (projeto local + global)
        bin_dir, is_global = _find_benzaiten_bin_dir()
        dll_name = "dxgui.dll" if os.name == "nt" else "libdxgui.so"
        dll_path = bin_dir / dll_name

        if dll_path.exists():
            return True, str(dll_path)

        print(f"[FACES] DLL ausente ({dll_name}). Iniciando auto-build...")
        try:
            result = subprocess.run(
                [sys.executable, "-m", "doxoade", "gui", "build"],
                capture_output=True, timeout=120,
                encoding="utf-8", errors="replace",  # ← FIX: encoding explícito
            )
            # Re-verificar usando o MESMO resolvedor (não path hardcoded)
            bin_dir2, _ = _find_benzaiten_bin_dir()
            dll_path2 = bin_dir2 / dll_name
            
            if result.returncode == 0 and dll_path2.exists():
                print(f"[FACES] ✔ DLL compilada: {dll_path2}")
                return True, str(dll_path2)
            else:
                err = result.stderr.strip() or result.stdout.strip()
                return False, f"Auto-build falhou (exit={result.returncode}): {err}"
        except subprocess.TimeoutExpired as e:
            return False, "Auto-build excedeu 120s. Rode manualmente: doxoade gui build\n{e}"
        except FileNotFoundError as e:
            return False, "Comando 'doxoade' não encontrado no PATH.\n{e}"
        except Exception as e:
            return False, "ocorreu {e}"

    def _build_c_launcher(self, name, face_path, out_exe, python_path):
        """Plano A: Compila launcher C leve que embedde o path do Python."""
        py = python_path or sys.executable
        backend_app = face_path / "backend" / "app.py"

        if not backend_app.exists():
            return False, f"backend/app.py não encontrado em {face_path}"

        c_code = _generate_launcher_c(py, str(backend_app.as_posix()))
        c_src = face_path / f"_launcher_{name}.c"
        try:
            c_src.write_text(c_code, encoding="utf-8")
        except OSError as e:
            return False, f"Falha ao escrever launcher C: {e}"

        compiler = "gcc"
        if os.name == "nt":
            for candidate in ["gcc", "x86_64-w64-mingw32-gcc"]:
                if shutil.which(candidate):
                    compiler = candidate
                    break

        if not shutil.which(compiler):
            c_src.unlink(missing_ok=True)
            return False, f"Compilador C ('{compiler}') não encontrado no PATH."

        try:
            result = subprocess.run(
                [compiler, "-O2", "-o", str(out_exe), str(c_src)],
                capture_output=True, text=True, timeout=30,
            )
            c_src.unlink(missing_ok=True)
            if result.returncode != 0:
                return False, f"Compilação C falhou: {result.stderr[:300]}"
            return True, str(out_exe)
        except subprocess.TimeoutExpired:
            c_src.unlink(missing_ok=True)
            return False, "Compilação C excedeu 30s."
        except OSError as e:
            c_src.unlink(missing_ok=True)
            return False, f"Erro ao invocar compilador: {e}"

    def _build_wrapper_script(self, name, face_path, python_path):
        """Plano B: Gera .bat (Windows) ou .sh (Linux/Mac) como fallback."""
        py = python_path or sys.executable
        backend_app = face_path / "backend" / "app.py"

        if os.name == "nt":
            wrapper = face_path / f"{name}.bat"
            content = f'@echo off\n"{py}" "{backend_app}" %*\n'
        else:
            wrapper = face_path / name
            content = f'#!/bin/sh\nexec "{py}" "{backend_app}" "$@"\n'

        try:
            wrapper.write_text(content, encoding="utf-8")
            if os.name != "nt":
                wrapper.chmod(0o755)
            return True, f"{wrapper} (wrapper script, compilador C ausente)"
        except OSError as e:
            return False, f"Falha ao criar wrapper: {e}"

    def _build_pyinstaller(self, name, face_path, out_exe):
        """Plano C: PyInstaller standalone (lento, portátil)."""
        try:
            import PyInstaller  # noqa: F401
        except ImportError:
            return False, "PyInstaller não instalado. Rode: pip install pyinstaller"

        backend_app = face_path / "backend" / "app.py"
        dist_dir = face_path / "dist"

        print(f"[FACES] Build PyInstaller para '{name}' (pode levar >30s)...")
        try:
            result = subprocess.run(
                [
                    sys.executable, "-m", "PyInstaller",
                    "--onefile", "--noconsole",
                    "--name", name,
                    "--distpath", str(dist_dir),
                    "--workpath", str(face_path / "build"),
                    "--specpath", str(face_path),
                    str(backend_app),
                ],
                capture_output=True, text=True, timeout=300,
            )
            if result.returncode != 0:
                return False, f"PyInstaller falhou: {result.stderr[:300]}"

            built = dist_dir / (f"{name}.exe" if os.name == "nt" else name)
            if built.exists():
                return True, str(built)
            return False, "PyInstaller concluiu mas exe não encontrado."
        except subprocess.TimeoutExpired:
            return False, "PyInstaller excedeu 300s."

    # ── RUN ────────────────────────────────────────────────────────────────────

    def run(self, name, use_web=False, port=0, width=900, height=650):
        """
        Executa a face.
        Plano A: WebView2 via BenzaitenWindow (padrão).
        Plano B: Browser local (--web ou fallback se DLL ausente).
        Plano C: Erro descritivo.
        """
        reg = _read_registry()
        if name not in reg:
            return False, f"Face '{name}' não registrada."

        face_path = Path(reg[name]["path"])
        backend_app = face_path / "backend" / "app.py"

        if not backend_app.exists():
            return False, f"backend/app.py não encontrado em {face_path}"

        env = os.environ.copy()
        env["DOXOADE_FACE_NAME"] = name
        env["DOXOADE_FACE_DIR"] = str(face_path)
        env["DOXOADE_FACE_PORT"] = str(port)
        env["DOXOADE_FACE_WIDTH"] = str(width)
        env["DOXOADE_FACE_HEIGHT"] = str(height)
        env["DOXOADE_FACE_WEB"] = "1" if use_web else "0"

        if use_web:
            return self._run_browser(name, face_path, port, env)
        else:
            return self._run_webview(name, backend_app, env)

    def _run_webview(self, name, backend_app, env):
        try:
            proc = subprocess.Popen(
                [sys.executable, str(backend_app)],
                env=env,
            )
            proc.wait()
            return True, f"'{name}' encerrado (exit={proc.returncode})"
        except KeyboardInterrupt:
            return True, f"'{name}' interrompido pelo usuário."
        except OSError as e:
            return False, f"Falha ao iniciar WebView2: {e}"

    def _run_browser(self, name, face_path, port, env):
        frontend_dir = face_path / "frontend"
        if not frontend_dir.exists():
            return False, f"frontend/ não encontrado em {face_path}"

        try:
            from doxoade.commands.web_systems.serve import serve_app, stop_server
        except ImportError:
            return False, "Módulo serve_app não disponível."

        try:
            server, url = serve_app(
                app=name,
                host="127.0.0.1",
                port=port,
                directory=frontend_dir,
                open_browser=True,
            )
            print(f"[FACES] Servindo '{name}' em {url}")
            print(f"[FACES] Ctrl+C para parar.")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            stop_server(server)
            return True, f"Servidor '{name}' encerrado."
        except Exception as e:
            return False, f"Falha ao servir no browser: {e}"


def _generate_launcher_c(python_path, backend_app_path):
    """Gera código C do launcher sem f-string triple-quote problemático."""
    lines = [
        "/* Auto-generated launcher for benzaiten face */",
        "#include <stdio.h>",
        "#include <stdlib.h>",
        "#include <string.h>",
        "#ifdef _WIN32",
        "#include <windows.h>",
        "#else",
        "#include <unistd.h>",
        "#endif",
        "",
        "int main(int argc, char *argv[]) {",
        '    const char *python = "{}";'.format(python_path.replace("\\", "\\\\")),
        '    const char *script = "{}";'.format(backend_app_path.replace("\\", "\\\\")),
        "",
        "    int cmd_len = strlen(python) + strlen(script) + 16;",
        "    for (int i = 1; i < argc; i++) cmd_len += strlen(argv[i]) + 2;",
        "",
        "    char *cmd = (char *)malloc(cmd_len);",
        '    if (!cmd) { fprintf(stderr, "OOM\\n"); return 1; }',
        "",
        '    snprintf(cmd, cmd_len, "\\"%s\\" \\"%s\\"", python, script);',
        "    for (int i = 1; i < argc; i++) {",
        '        strcat(cmd, " \\"");',
        "        strcat(cmd, argv[i]);",
        '        strcat(cmd, "\\"");',
        "    }",
        "",
        "#ifdef _WIN32",
        "    STARTUPINFOA si = { sizeof(si) };",
        "    PROCESS_INFORMATION pi;",
        "    BOOL ok = CreateProcessA(NULL, cmd, NULL, NULL, FALSE,",
        "                             CREATE_NO_WINDOW, NULL, NULL, &si, &pi);",
        "    free(cmd);",
        "    if (!ok) {",
        '        fprintf(stderr, "Falha ao iniciar: %lu\\n", GetLastError());',
        "        return 1;",
        "    }",
        "    WaitForSingleObject(pi.hProcess, INFINITE);",
        "    DWORD exit_code = 0;",
        "    GetExitCodeProcess(pi.hProcess, &exit_code);",
        "    CloseHandle(pi.hProcess);",
        "    CloseHandle(pi.hThread);",
        "    return (int)exit_code;",
        "#else",
        "    int ret = system(cmd);",
        "    free(cmd);",
        "    return WEXITSTATUS(ret);",
        "#endif",
        "}",
    ]
    return "\n".join(lines)


# =============================================================================
# SELF-TESTE CORRIGIDO (ProDeNov §3.1.9)
# =============================================================================

if __name__ == "__main__":
    import time
    
    print("=" * 70)
    print("[TESTE] FacesManager — verificação direta")
    print("=" * 70)

    mgr = FacesManager()

    # 1. list
    print("\n[TESTE 1] list_faces")
    faces = mgr.list_faces()
    print(f"[OK] list_faces retornou {len(faces)} entrada(s)")

    # 2. scaffold
    print("\n[TESTE 2] scaffold test_face_auto")
    ok, msg = mgr.scaffold("test_face_auto", force=True)
    assert ok, f"[ER] scaffold falhou: {msg}"
    print(f"[OK] scaffold: {msg}")

    # 3. Verificar estrutura (path robusto para Windows)
    print("\n[TESTE 3] Verificar estrutura")
    fp = mgr._faces_dir / "test_face_auto"
    assert fp.exists(), f"[ER] Diretório não existe: {fp}"
    for expected in [
        "frontend/index.html", "frontend/style.css", "frontend/script.js",
        "backend/app.py", "face.json"
    ]:
        assert (fp / expected).exists(), f"[ER] {expected} ausente"
    print("[OK] Todos os arquivos presentes")

    # 4. Placeholder substituído (com retry para flush de disco Windows)
    print("\n[TESTE 4] Placeholder {{APP_NAME}} substituído")
    html_path = fp / "frontend" / "index.html"
    html = ""
    for _attempt in range(5):
        html = html_path.read_text(encoding="utf-8")
        if "test_face_auto" in html and "{{APP_NAME}}" not in html:
            break
        time.sleep(0.1)

    assert "{{APP_NAME}}" not in html, "[ER] Placeholder não substituído"
    assert "test_face_auto" in html, (
        f"[ER] Nome da face não encontrado.\n"
        f"  Primeiros 500 chars:\n{html[:500]}"
    )
    print("[OK] Placeholders substituídos corretamente")

    # 4. Placeholder substituído (com retry para evitar race condition de I/O)
    print("\n[TESTE 4] Placeholder {{APP_NAME}} substituído")
    html_path = fp / "frontend" / "index.html"
    html = ""
    for attempt in range(5):
        html = html_path.read_text(encoding="utf-8")
        if "test_face_auto" in html and "{{APP_NAME}}" not in html:
            break
        time.sleep(0.1)  # Aguardar flush de disco no Windows
    
    assert "{{APP_NAME}}" not in html, "[ER] Placeholder não substituído"
    assert "test_face_auto" in html, (
        f"[ER] Nome da face não encontrado no HTML.\n"
        f"  Conteúdo (primeiros 500 chars):\n{html[:500]}"
    )
    print("[OK] Placeholders substituídos corretamente")

    # 5. Registry
    print("\n[TESTE 5] Registry global")
    faces = mgr.list_faces()
    assert "test_face_auto" in faces, "[ER] Face não no registry"
    print(f"[OK] Registrado: {faces['test_face_auto']['path']}")

    # 6. Duplicado sem force
    print("\n[TESTE 6] scaffold duplicado sem --force")
    ok2, msg2 = mgr.scaffold("test_face_auto", force=False)
    assert not ok2, "[ER] Deveria falhar sem --force"
    print(f"[OK] Bloqueado corretamente: {msg2[:60]}...")

    # 7. Cleanup
    print("\n[CLEANUP]")
    shutil.rmtree(fp, ignore_errors=True)
    reg = _read_registry()
    reg.pop("test_face_auto", None)
    _write_registry(reg)
    print("[OK] Test face removida")

    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram.")
    print("=" * 70)
