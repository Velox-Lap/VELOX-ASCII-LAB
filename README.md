# VELOX ASCII LAB

A cross-platform Python toolkit for creating ASCII art from images, previewing video as ASCII frames, rendering text banners, and playing terminal animations.

## Features

- **Image to ASCII** — convert PNG, JPG, WEBP, and other Pillow-supported images into terminal-friendly characters.
- **Video to ASCII** — preview video as ASCII frames (optional OpenCV dependency).
- **Text banners** — generate large text banners with an optional Figlet font backend.
- **Frame animations** — play ordered `.txt` frames from a folder.
- **Terminal rendering** — optional ANSI grayscale coloring and low-flicker frame updates.
- **CLI and interactive menu** — use subcommands or start the guided menu.

## Requirements

- Python 3.10+
- A terminal using a monospace font
- Windows Terminal, VS Code terminal, macOS Terminal, or a Linux terminal

## Installation

```bash
git clone https://github.com/Velox-Lap/VELOX-ASCII-LAB.git
cd VELOX-ASCII-LAB
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install the core dependencies:

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

Optional features:

```bash
python -m pip install -e ".[video,banner]"
```

## Quick start

Start the interactive menu:

```bash
python main.py
```

Convert an image:

```bash
python main.py image assets/images/input.jpg --width 80 --output output/image.txt
```

Print an image directly in the terminal:

```bash
python main.py image assets/images/input.jpg --width 80 --color
```

Convert a video into a real-time ASCII preview (requires the `video` extra):

```bash
python main.py video assets/videos/sample.mp4 --width 100 --fps 20
```

Create a text banner:

```bash
python main.py banner "VELOX ASCII LAB" --font standard --output output/banner.txt
```

Play text frames:

```bash
python main.py animate assets/frames --fps 5 --loop
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Project layout

```text
VELOX-ASCII-LAB/
├── assets/
│   ├── frames/          # Ordered .txt animation frames
│   ├── images/          # Source images
│   └── videos/          # Source videos
├── output/              # Generated ASCII output
├── src/ascii_lab/
│   ├── animation.py
│   ├── banner.py
│   ├── cli.py
│   ├── converter.py
│   ├── renderer.py
│   └── video.py
├── tests/
├── main.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Character mapping

The default character ramp is `" .:-=+*#%@“`, ordered from dark to bright. The converter uses grayscale luminance and compensates for the taller-than-wide shape of typical terminal characters.

## Notes

- Start with a width of 60–100 columns and adjust to your terminal size.
- Use a monospace font to preserve alignment.
- OpenCV is optional and only needed for video preview.
- ANSI colors work in modern terminals. If colors are unavailable, omit `--color`.
- Generated files are written to `output/` when an output path is not specified.

## License

MIT. See [LICENSE](LICENSE).
