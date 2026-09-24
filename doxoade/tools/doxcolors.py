# doxoade/tools/doxcolors.py
# -*- coding: utf-8 -*-
""" Doxcolors Nexus Edition – High-Performance CLI UI Engine
Versão: 2.2 (Nexus UI - TrueColor Sovereign Edition) """
import os
import sys
import builtins
import time
import threading
import atexit

if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
        
if not hasattr(builtins, '_doxoade_original_print'):
    builtins._doxoade_original_print = builtins.print
_original_print = builtins._doxoade_original_print

def _force_reset():
    """Envia o sinal de reset global de forma agressiva."""
    try:
        if os.name == 'nt':
            os.system('')
        sys.stdout.write('\033[0m')
        sys.stdout.flush()
        sys.stderr.write('\033[0m')
        sys.stderr.flush()
    except KeyboardInterrupt:
        pass

def _ansi_enabled():
    """Valida se o terminal ativo suporta ou força a emissão de códigos ANSI."""
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
        return True
    if os.environ.get("DOXLY_TERMINAL") == "1":
        return True
    if os.name != 'nt':
        return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or \
           'ANSICON' in os.environ or 'WT_SESSION' in os.environ or \
           (os.environ.get('TERM_PROGRAM') == 'vscode') or \
           (os.environ.get('COLORTERM') in ('truecolor', '24bit'))

ANSI_ENABLED = _ansi_enabled()

try:
    import click
    import click._compat
    if hasattr(click._compat, "should_strip_ansi"):
        _orig_click_strip = click._compat.should_strip_ansi
        click._compat.should_strip_ansi = lambda stream=None, color=None: False if _ansi_enabled() else _orig_click_strip(stream, color)
    if hasattr(click, "utils") and hasattr(click.utils, "should_strip_ansi"):
        _orig_utils_strip = click.utils.should_strip_ansi
        click.utils.should_strip_ansi = lambda stream=None, color=None: False if _ansi_enabled() else _orig_utils_strip(stream, color)
except Exception:
    pass

if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception:
        pass

class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not _ansi_enabled():
            return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')

class Back:
    BLACK   = AnsiCode('40')
    BLUE    = AnsiCode('44')
    CYAN    = AnsiCode('46')
    GREEN   = AnsiCode('42')
    MAGENTA = AnsiCode('45')
    RED     = AnsiCode('41')
    RESET   = AnsiCode('49')
    WHITE   = AnsiCode('47')
    YELLOW  = AnsiCode('43')

class Fore:
    BLACK   = AnsiCode('30')
    BLUE    = AnsiCode('34')
    CYAN    = AnsiCode('36')
    DIM     = AnsiCode('2') 
    GREEN   = AnsiCode('32')
    MAGENTA = AnsiCode('35')
    RED     = AnsiCode('31')
    RESET   = AnsiCode('0')
    WHITE   = AnsiCode('37')
    YELLOW  = AnsiCode('33')
    LIGHTBLUE_EX    = AnsiCode('94')
    LIGHTCYAN_EX    = AnsiCode('96')
    LIGHTBLACK_EX   = AnsiCode('90')
    LIGHTRED_EX     = AnsiCode('91')
    LIGHTGREEN_EX   = AnsiCode('92')
    LIGHTYELLOW_EX  = AnsiCode('93')
    LIGHTMAGENTA_EX = AnsiCode('95')
    LIGHTWHITE_EX   = AnsiCode('97')
    # TrueColor Nexus 24-bit
    ORANGE      = AnsiCode('38;2;255;100;0')   
    LIGHTYELLOW = AnsiCode('38;2;255;255;100')   
    EMERALD     = AnsiCode('38;2;38;188;95')   
    GREY        = AnsiCode('38;2;100;100;100')   
    PRIMARY     = AnsiCode('38;2;0;108;255')   
    SUCCESS     = AnsiCode('38;2;38;188;95')   
    ERROR       = AnsiCode('38;2;255;103;0')   
    WARNING     = AnsiCode('38;2;232;170;0')   
    STABLE      = AnsiCode('38;2;176;176;176') 
    VOLATILE    = AnsiCode('38;2;255;0;255')   
    XYZ         = AnsiCode('38;2;255;155;0')   

class Style:
    DIM       = AnsiCode('2')
    NORMAL    = AnsiCode('22')
    BRIGHT    = AnsiCode('1')
    RESET_ALL = AnsiCode('0')
    BLINK     = AnsiCode('5')
    ITALIC    = AnsiCode('3')
    HIDDEN    = AnsiCode('?25l')
    SHOW      = AnsiCode('?25h')

def rgb(r, g, b): return AnsiCode(f'38;2;{r};{g};{b}')
def hex_to_ansi(hex_code: str):
    h = hex_code.lstrip('#')
    return rgb(*(int(h[i:i+2], 16) for i in (0, 2, 4)))

class NexusUI:
    """Motor de Interface Visual do Doxoade."""
    
    @staticmethod
    def gradient_text(text, start_hex="#006CFF", end_hex="#26BC5F"):
        """Gera um texto com gradiente linear TrueColor."""
        if not _ansi_enabled(): return text
        h1, h2 = start_hex.lstrip('#'), end_hex.lstrip('#')
        r1, g1, b1 = (int(h1[i:i+2], 16) for i in (0, 2, 4))
        r2, g2, b2 = (int(h2[i:i+2], 16) for i in (0, 2, 4))
        
        result = ""
        steps = len(text)
        for i, char in enumerate(text):
            r = int(r1 + (r2 - r1) * (i / max(1, steps-1)))
            g = int(g1 + (g2 - g1) * (i / max(1, steps-1)))
            b = int(b1 + (b2 - b1) * (i / max(1, steps-1)))
            result += f"\x1b[38;2;{r};{g};{b}m{char}"
        return result + "\x1b[0m"

    @staticmethod
    def decode_effect(target_text, duration=1.0):
        import string
        import random
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        start_time = time.time()
        while time.time() - start_time < duration:
            current = "".join(random.choice(chars) for _ in range(len(target_text)))
            sys.stdout.write(f"\r{Fore.PRIMARY}{current}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.05)
        sys.stdout.write(f"\r{NexusUI.gradient_text(target_text)}\n")

    @staticmethod
    def apply_tags(text: str) -> str:
        if not text or not isinstance(text, str):
            return ""
        return text

    @staticmethod
    def load_animation(file_path, separator="===FRAME==="):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            content = NexusUI.apply_tags(content)
            import re
            raw_parts = re.split(re.escape(separator), content)
            return [p.strip('\r\n') for p in raw_parts if p.strip()]
        except Exception:
            return []

    @staticmethod
    def play_animation(frames, interval=0.1, loops=2):
        if not _ansi_enabled(): return
        sys.stdout.write("\x1b[?25l")
        try:
            for _ in range(loops):
                for frame in frames:
                    lines = frame.strip('\n').split('\n')
                    num_lines = len(lines)
                    for line in lines:
                        sys.stdout.write("\r\x1b[2K" + line + "\n")
                    sys.stdout.flush()
                    time.sleep(interval)
                    sys.stdout.write(f"\x1b[{num_lines}A")
            sys.stdout.write(f"\x1b[{num_lines}B\n")
        finally:
            sys.stdout.write("\x1b[?25h")
            sys.stdout.flush()

    @staticmethod
    def loader(file_path, interval=0.1, debug=False, ping_pong=False, color=""):
        frames = NexusUI.load_animation(file_path)
        return AsyncAnimation(frames, interval, debug=debug, ping_pong=ping_pong, base_color=color)

class AsyncAnimation:
    def __init__(self, frames, interval=0.1, debug=False, ping_pong=False, base_color=""):
        import shutil
        self.interval = interval
        self.running = threading.Event()
        self.lock = threading.Lock()
        self.ping_pong = ping_pong
        self.debug = debug
        self.base_color = base_color
        self.canvas_height = 0
        self.atomic_frames = []
        self._force_redraw = False
        if frames:
            term_width = shutil.get_terminal_size().columns
            self.canvas_height = max(len(f.split('\n')) for f in frames)
            for f in frames:
                lines = f.split('\n')
                while len(lines) < self.canvas_height:
                    lines.append("")
                frame_buffer = ""
                for i, line in enumerate(lines):
                    clean_line = line.rstrip()
                    safe_line = clean_line[:term_width - 15]
                    prefix = f"\x1b[90m{i+1:02} |\x1b[0m " if self.debug else ""
                    frame_buffer += f"\r{prefix}{self.base_color}{safe_line}\x1b[0m\x1b[K"
                    if i < self.canvas_height - 1:
                        frame_buffer += "\n"
                self.atomic_frames.append(frame_buffer)

    def _animate(self):
        sys.stdout.write("\x1b[?25l")
        sys.stdout.flush()
        idx, step, count = 0, 1, len(self.atomic_frames)
        is_first_draw = True
        up_cmd = f"\x1b[{self.canvas_height - 1}A" if self.canvas_height > 1 else ""
        while self.running.is_set():
            frame_data = self.atomic_frames[idx]
            t_start = time.perf_counter()
            try:
                with self.lock:
                    if not is_first_draw and not self._force_redraw:
                        sys.stdout.write(up_cmd)
                    sys.stdout.write(frame_data)
                    sys.stdout.flush()
                    is_first_draw = False
                    self._force_redraw = False
            except Exception:
                break
            if self.ping_pong and count > 1:
                idx += step
                if idx >= count - 1 or idx <= 0: step *= -1
            else:
                idx = (idx + 1) % count
            t_elapsed = time.perf_counter() - t_start
            time.sleep(max(0, self.interval - t_elapsed))
        self._cleanup_display()

    def _cleanup_display(self):
        with self.lock:
            try:
                if self.canvas_height > 0:
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                    for i in range(self.canvas_height):
                        sys.stdout.write("\x1b[2K")
                        if i < self.canvas_height - 1:
                            sys.stdout.write("\n")
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                sys.stdout.write("\x1b[?25h")
                sys.stdout.flush()
            except Exception:
                pass

    def start(self):
        if not self.atomic_frames: return
        self.running.set()
        self._thread = threading.Thread(target=self._animate)
        self._thread.start()

    def stop(self):
        if self.running.is_set():
            self.running.clear()
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=1.0)

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *args):
        self.stop()

def safe_print(*args, **kwargs):
    try:
        if _ansi_enabled():
            _original_print('\x1b[0m', end='')
        _original_print(*args, **kwargs)
        if _ansi_enabled():
            _original_print('\x1b[0m', end='')
    except RecursionError:
        builtins._doxoade_original_print(*args, **kwargs)
    except Exception:
        try:
            builtins._doxoade_original_print(*args, **kwargs)
        except Exception:
            pass

builtins.print = safe_print

class DoxColors:
    Fore = Fore
    Back = Back
    Style = Style
    UI = NexusUI
    rgb = staticmethod(rgb)
    hex = staticmethod(hex_to_ansi)
    AsyncAnimation = AsyncAnimation

    @staticmethod
    def detect_support() -> int:
        """Retorna a profundidade de cor: 0, 4 (16c), 8 (256c) ou 24 (TrueColor)."""
        if not _ansi_enabled():
            return 0
        ct = os.environ.get("COLORTERM", "").lower()
        if ct in ("truecolor", "24bit") or os.environ.get("DOXLY_TERMINAL") == "1":
            return 24
        term = os.environ.get("TERM", "").lower()
        if "256color" in term or "256" in term:
            return 8
        if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
            return 24
        return 4

colors = DoxColors

def init(autoreset=True):
    if os.name == 'nt' and _ansi_enabled():
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception:
            pass
    if autoreset:
        atexit.register(_force_reset)
