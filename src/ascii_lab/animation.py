"""Playback for .txt ASCII animation frames."""
from pathlib import Path
import time
from .renderer import HIDE_CURSOR, SHOW_CURSOR, RESET, render_frame

def load_frames(frames_dir: str | Path) -> list[tuple[str, str]]:
    folder = Path(frames_dir).expanduser()
    if not folder.is_dir():
        raise NotADirectoryError(f"Frame directory does not exist: {folder}")
    paths = sorted(folder.glob("*.txt"))
    if not paths:
        raise FileNotFoundError(f"No .txt frames found in: {folder}")
    return [(p.name, p.read_text(encoding="utf-8")) for p in paths]

def play_animation(frames_dir: str | Path, fps: float = 8, loop: bool = False,
                   color: bool = False) -> int:
    if fps <= 0:
        raise ValueError("fps must be greater than 0")
    frames, delay, shown = load_frames(frames_dir), 1.0 / fps, 0
    try:
        print(HIDE_CURSOR, end="", flush=True)
        while True:
            for _name, art in frames:
                started = time.perf_counter()
                render_frame(art, color=color, clear=(shown == 0))
                shown += 1
                remaining = delay - (time.perf_counter() - started)
                if remaining > 0:
                    time.sleep(remaining)
            if not loop:
                break
    except KeyboardInterrupt:
        pass
    finally:
        print(RESET + SHOW_CURSOR)
    return shown
