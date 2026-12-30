"""CLI and interactive menu."""
import argparse
from pathlib import Path
import sys
from .animation import play_animation
from .banner import text_banner
from .converter import image_to_ascii
from .renderer import colorize_ascii
from .video import play_video
from .web_preview import run_preview

def build_parser():
    parser = argparse.ArgumentParser(prog="velox-ascii", description="Create ASCII art in your terminal or browser.")
    commands = parser.add_subparsers(dest="command")
    p = commands.add_parser("image", help="Convert an image to ASCII")
    p.add_argument("input")
    p.add_argument("--width", type=int, default=80)
    p.add_argument("--output")
    p.add_argument("--invert", action="store_true")
    p.add_argument("--color", action="store_true")
    p = commands.add_parser("video", help="Preview video as ASCII (optional OpenCV)")
    p.add_argument("input")
    p.add_argument("--width", type=int, default=100)
    p.add_argument("--fps", type=float)
    p.add_argument("--color", action="store_true")
    p = commands.add_parser("banner", help="Create a text banner")
    p.add_argument("text", nargs="+")
    p.add_argument("--font", default="standard")
    p.add_argument("--output")
    p = commands.add_parser("animate", help="Play .txt frames from a folder")
    p.add_argument("frames_dir")
    p.add_argument("--fps", type=float, default=8)
    p.add_argument("--loop", action="store_true")
    p.add_argument("--color", action="store_true")
    p = commands.add_parser("gui", help="Open the browser-based floating preview window")
    p.add_argument("--host", default="0.0.0.0", help="Bind address (use 0.0.0.0 in Codespaces)")
    p.add_argument("--port", type=int, default=8000, help="Browser preview port")
    return parser

def save_or_print(art, output=None, color=False):
    if output:
        path = Path(output).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(art + "\n", encoding="utf-8")
        print(f"Saved ASCII art to: {path}")
    else:
        print(colorize_ascii(art) if color else art)

def run_interactive():
    print("\nVELOX ASCII LAB\n================")
    print("1. Image to ASCII\n2. Video to ASCII\n3. Text banner\n4. Play frame animation\n0. Exit")
    choice = input("\nSelect a feature: ").strip()
    if choice == "0":
        return 0
    if choice == "1":
        source = input("Image path: ").strip().strip('"')
        width = int(input("Width [80]: ").strip() or "80")
        output = input("Output file (blank to print): ").strip() or None
        save_or_print(image_to_ascii(source, width), output)
    elif choice == "2":
        source = input("Video path: ").strip().strip('"')
        width = int(input("Width [100]: ").strip() or "100")
        fps = input("FPS (blank = source FPS): ").strip()
        play_video(source, width, float(fps) if fps else None)
    elif choice == "3":
        text = input("Banner text: ")
        output = input("Output file (blank to print): ").strip() or None
        save_or_print(text_banner(text), output)
    elif choice == "4":
        folder = input("Frames folder [assets/frames]: ").strip() or "assets/frames"
        fps = float(input("FPS [8]: ").strip() or "8")
        loop = input("Loop? [y/N]: ").strip().lower() == "y"
        play_animation(folder, fps, loop)
    else:
        print("Unknown option.")
        return 2
    return 0

def main(argv=None):
    parser = build_parser()
    arguments = sys.argv[1:] if argv is None else argv
    if not arguments:
        try:
            return run_interactive()
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    args = parser.parse_args(arguments)
    try:
        if args.command == "image":
            if args.width < 1:
                raise ValueError("--width must be at least 1")
            save_or_print(image_to_ascii(args.input, args.width, invert=args.invert), args.output, args.color)
        elif args.command == "video":
            play_video(args.input, args.width, args.fps, args.color)
        elif args.command == "banner":
            save_or_print(text_banner(" ".join(args.text), args.font), args.output)
        elif args.command == "animate":
            play_animation(args.frames_dir, args.fps, args.loop, args.color)
        elif args.command == "gui":
            run_preview(args.host, args.port)
        else:
            parser.print_help()
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
