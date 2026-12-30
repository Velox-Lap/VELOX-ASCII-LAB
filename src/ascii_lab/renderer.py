"""ANSI terminal rendering helpers."""
import sys
from .converter import DEFAULT_RAMP

HOME, CLEAR = "\033[H", "\033[2J"
HIDE_CURSOR, SHOW_CURSOR, RESET = "\033[?25l", "\033[?25h", "\033[0m"

def colorize_ascii(art: str, ramp: str = DEFAULT_RAMP) -> str:
    if len(ramp) < 2:
        raise ValueError("ramp must contain at least two characters")
    last = len(ramp) - 1
    out = []
    for char in art:
        if char == "\n":
            out.append(char)
            continue
        try:
            shade = 232 + round(ramp.index(char) / last * 23)
            out.append(f"\033[38;5;{shade}m{char}{RESET}")
        except ValueError:
            out.append(char)
    return "".join(out)

def render_frame(art: str, color: bool = False, clear: bool = False) -> None:
    sys.stdout.write((CLEAR + HOME) if clear else HOME)
    sys.stdout.write(colorize_ascii(art) if color else art)
    sys.stdout.write("\n")
    sys.stdout.flush()
