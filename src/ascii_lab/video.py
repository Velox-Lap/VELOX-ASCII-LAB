"""Optional OpenCV video-to-ASCII preview."""
from pathlib import Path
import time
from PIL import Image
from .converter import grayscale_to_ascii
from .renderer import HIDE_CURSOR, SHOW_CURSOR, RESET, render_frame

def play_video(video_path: str | Path, width: int = 100, fps: float | None = None,
               color: bool = False) -> int:
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError('Install video support with: python -m pip install -e ".[video]"') from exc
    path = Path(video_path).expanduser()
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        cap.release()
        raise OSError(f"Could not open video: {path}")
    source_fps = cap.get(cv2.CAP_PROP_FPS)
    target_fps = fps if fps is not None else (source_fps if source_fps > 0 else 24.0)
    if width < 1 or target_fps <= 0:
        cap.release()
        raise ValueError("width and fps must be greater than 0")
    delay, shown = 1.0 / target_fps, 0
    try:
        print(HIDE_CURSOR, end="", flush=True)
        while True:
            started = time.perf_counter()
            ok, frame = cap.read()
            if not ok:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            art = grayscale_to_ascii(Image.fromarray(gray), width=width)
            render_frame(art, color=color, clear=(shown == 0))
            shown += 1
            remaining = delay - (time.perf_counter() - started)
            if remaining > 0:
                time.sleep(remaining)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        print(RESET + SHOW_CURSOR)
    return shown
