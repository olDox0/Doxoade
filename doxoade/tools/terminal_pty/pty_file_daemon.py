# -*- coding: utf-8 -*-
# doxoade/tools/terminal_pty/pty_file_daemon.py
"""
🖥️ DOXOADE PTY FILE-STREAM DAEMON V32.2 (Universal Args & Root-Locked)
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path


def sanitize_project_root(path_str: str) -> Path:
    p = Path(path_str).resolve()
    if p.name.lower() in ("venv", ".venv", "env", ".env", "scripts"):
        p = p.parent
    if p.name.lower() in ("venv", ".venv", "env", ".env"):
        p = p.parent
    return p


def find_venv_activate(root: Path) -> Path | None:
    candidates = [
        root / "venv" / "Scripts" / "activate.bat",
        root / ".venv" / "Scripts" / "activate.bat",
        root / "env" / "Scripts" / "activate.bat",
        root / ".env" / "Scripts" / "activate.bat",
        root / "doxoade" / "venv" / "Scripts" / "activate.bat",
    ]
    for c in candidates:
        if c.exists() and c.is_file():
            return c
    return None


def run_daemon():
    # Suporte Híbrido: aceita tanto flags nomeadas quanto argumentos posicionais
    parser = argparse.ArgumentParser(description="Doxoade PTY Daemon")
    parser.add_argument("pos_ipc_dir", nargs="?", default=None)
    parser.add_argument("pos_shell", nargs="?", default="cmd")
    parser.add_argument("pos_cols", nargs="?", type=int, default=120)
    parser.add_argument("pos_rows", nargs="?", type=int, default=30)
    parser.add_argument("pos_cwd", nargs="?", default=None)

    parser.add_argument("--ipc-dir", dest="ipc_dir", default=None)
    parser.add_argument("--shell", dest="shell", default=None)
    parser.add_argument("--cols", dest="cols", type=int, default=None)
    parser.add_argument("--rows", dest="rows", type=int, default=None)
    parser.add_argument("--cwd", dest="cwd", default=None)

    args = parser.parse_args()

    raw_ipc = args.ipc_dir or args.pos_ipc_dir
    if not raw_ipc:
        sys.exit(1)

    ipc_dir = Path(raw_ipc).resolve()
    shell_type = (args.shell or args.pos_shell or "cmd").lower()
    cols = args.cols or args.pos_cols or 120
    rows = args.rows or args.pos_rows or 30
    raw_cwd = args.cwd or args.pos_cwd or os.getcwd()

    # Trava no diretório raiz do projeto (nunca dentro de \venv)
    cwd = sanitize_project_root(raw_cwd)

    ipc_dir.mkdir(parents=True, exist_ok=True)
    file_in = ipc_dir / "pty_in.bin"
    file_out = ipc_dir / "pty_out.bin"
    file_cmd = ipc_dir / "pty_cmd.json"
    file_status = ipc_dir / "pty_status.json"
    file_log = ipc_dir / "pty_daemon.log"

    pid_file = ipc_dir / "daemon.pid"
    if pid_file.exists():
        try:
            old_pid = int(pid_file.read_text(encoding="utf-8").strip())
            if old_pid != os.getpid():
                if sys.platform == "win32":
                    subprocess.run(["taskkill", "/F", "/PID", str(old_pid)], capture_output=True)
                else:
                    os.kill(old_pid, signal.SIGKILL)
        except Exception:
            pass
    pid_file.write_text(str(os.getpid()), encoding="utf-8")

    for p in (file_in, file_out, file_cmd, file_status):
        try:
            p.unlink(missing_ok=True)
        except Exception:
            pass

    file_out.write_bytes(b"")
    file_in.write_bytes(b"")

    env = os.environ.copy()
    env["TERM"] = "xterm-256color"
    env["COLORTERM"] = "truecolor"
    env["FORCE_COLOR"] = "1"
    env["CLICOLOR_FORCE"] = "1"
    env["DOXLY_TERMINAL"] = "1"          # 👈 Notifica o doxcolors que está no terminal Lite XL
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"

    act_bat = find_venv_activate(cwd)

    # Cria script batch isolado para o CMD (zero bugs de escape de aspas)
    if sys.platform == "win32":
        if shell_type in ("powershell", "ps", "pwsh"):
            shell_cmd = ["powershell.exe", "-NoExit", "-ExecutionPolicy", "Bypass"]
            if act_bat:
                ps1 = act_bat.parent / "Activate.ps1"
                if ps1.exists():
                    shell_cmd.extend(["-Command", f"& '{ps1}'; Set-Location '{cwd}'"])
        else:
            init_bat = ipc_dir / "init_shell.bat"
            with open(init_bat, "w", encoding="utf-8") as f:
                f.write("@echo off\n")
                f.write("chcp 65001 >nul\n")
                f.write("mode con: rate=20 delay=0 > nul\n")
                f.write('set "FORCE_COLOR=1"\n')
                f.write('set "CLICOLOR_FORCE=1"\n')
                f.write('set "COLORTERM=truecolor"\n')
                f.write('set "TERM=xterm-256color"\n')
                f.write('set "DOXLY_TERMINAL=1"')
                f.write('set "PYTHONIOENCODING=utf-8"\n')
                f.write('set set "PYTHONUTF8=1"\n')
                if act_bat and act_bat.exists():
                    f.write(f'call "{act_bat}"\n')
                f.write(f'cd /d "{cwd}"\n')

            shell_cmd = ["cmd.exe", "/k", str(init_bat)]
    else:
        shell_cmd = [os.environ.get("SHELL", "/bin/sh")]

    use_winpty = False
    pty_proc = None
    sub_proc = None

    try:
        if sys.platform == "win32":
            import winpty
            pty_proc = winpty.PTY(cols, rows)
            pty_proc.spawn(subprocess.list2cmdline(shell_cmd), cwd=str(cwd), env=env)
            use_winpty = True
            child_pid = pty_proc.pid
        else:
            raise ImportError("Posix")
    except Exception:
        use_winpty = False
        sub_proc = subprocess.Popen(
            shell_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=str(cwd),
            env=env,
            bufsize=0,
            creationflags=0x00000200 if sys.platform == "win32" else 0,
        )
        child_pid = sub_proc.pid

    file_status.write_text(
        json.dumps({
            "alive": True,
            "pid": child_pid,
            "daemon_pid": os.getpid(),
            "cwd": str(cwd),
        }),
        encoding="utf-8",
    )

    stop_event = threading.Event()

    def reader_loop():
        try:
            while not stop_event.is_set():
                if use_winpty:
                    try:
                        chunk = pty_proc.read(blocking=False)
                        if chunk:
                            with open(file_out, "ab") as f:
                                f.write(chunk.encode("utf-8", errors="replace"))
                                f.flush()
                        else:
                            time.sleep(0.01)
                    except Exception:
                        break
                else:
                    chunk = sub_proc.stdout.read(1024)
                    if not chunk:
                        break
                    with open(file_out, "ab") as f:
                        f.write(chunk)
                        f.flush()
        except Exception as e:
            with open(file_log, "a", encoding="utf-8") as f:
                f.write(f"[READER_ERR] {e}\n")
        finally:
            stop_event.set()

    def writer_loop():
        last_in_offset = 0
        try:
            while not stop_event.is_set():
                if file_in.exists():
                    cur_size = file_in.stat().st_size
                    if cur_size > last_in_offset:
                        with open(file_in, "rb") as f:
                            f.seek(last_in_offset)
                            new_bytes = f.read(cur_size - last_in_offset)
                            last_in_offset = cur_size
                        if new_bytes:
                            if use_winpty:
                                pty_proc.write(new_bytes.decode("utf-8", errors="replace"))
                            else:
                                sub_proc.stdin.write(new_bytes)
                                sub_proc.stdin.flush()
                time.sleep(0.01)
        except Exception as e:
            with open(file_log, "a", encoding="utf-8") as f:
                f.write(f"[WRITER_ERR] {e}\n")

    def command_loop():
        try:
            while not stop_event.is_set():
                if file_cmd.exists():
                    try:
                        content = file_cmd.read_text(encoding="utf-8").strip()
                        file_cmd.unlink(missing_ok=True)
                        if content:
                            cmd_obj = json.loads(content)
                            action = cmd_obj.get("action")
                            if action == "interrupt":
                                if use_winpty:
                                    pty_proc.write("\x03")
                                else:
                                    if sys.platform == "win32":
                                        sub_proc.send_signal(signal.CTRL_C_EVENT)
                                    else:
                                        sub_proc.send_signal(signal.SIGINT)
                            elif action == "shutdown":
                                stop_event.set()
                                break
                    except Exception:
                        pass
                time.sleep(0.05)
        except Exception:
            pass

    t_reader = threading.Thread(target=reader_loop, daemon=True)
    t_writer = threading.Thread(target=writer_loop, daemon=True)
    t_cmd = threading.Thread(target=command_loop, daemon=True)

    t_reader.start()
    t_writer.start()
    t_cmd.start()

    while not stop_event.is_set():
        if use_winpty:
            if not pty_proc.isalive():
                break
        else:
            if sub_proc.poll() is not None:
                break
        time.sleep(0.05)

    stop_event.set()
    exit_code = 0
    if sub_proc:
        try:
            sub_proc.terminate()
            exit_code = sub_proc.poll() or 0
        except Exception:
            pass

    file_status.write_text(
        json.dumps({"alive": False, "exit_code": exit_code, "pid": child_pid}),
        encoding="utf-8",
    )


if __name__ == "__main__":
    run_daemon()
