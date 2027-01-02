# VELOX ASCII LAB

A cross-platform Python toolkit for image-to-ASCII conversion, text banners, terminal animations, and a browser-based visual preview.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Velox-Lap/VELOX-ASCII-LAB)

## Browser Preview — floating output window

Run the visual interface in GitHub Codespaces or locally. It opens as a separate browser page with an output viewport and controls.

**Start the browser preview:**

```bash
python main.py gui --host 0.0.0.0 --port 8000
```

In Codespaces, the port is forwarded automatically. Open the **Ports** tab and select **Open in Browser** for port 8000. The Dev Container is configured to open the forwarded page automatically when possible.

The browser UI currently supports:
- Uploading an image and converting it to ASCII.
- Adjusting output width and inverting brightness.
- Generating Figlet text banners.
- Playing the sample `.txt` animation frames in the page.
- Copying or saving generated ASCII output as a `.txt` file.

The video-to-ASCII command remains available in the terminal; it is not part of the browser preview yet.

**Security:** keep the forwarded Codespaces port set to **Private**. The preview server is intended for your own development environment, not public deployment.

## Run directly on GitHub with Codespaces

1. Open this repository and select **Code → Codespaces → Create codespace on main**, or use the badge above.
2. The Dev Container installs Python dependencies, including Pillow, OpenCV, and PyFiglet.
3. Select **Terminal → Run Task → VELOX ASCII LAB: Browser Preview**, or run the command above manually.
4. Open port 8000 from the **Ports** panel if the browser does not open automatically.

For terminal-only operation, run:

```bash
python main.py
```

## Run locally

Requirements: Python 3.10+ and a monospace terminal.

```bash
git clone https://github.com/Velox-Lap/VELOX-ASCII-LAB.git
cd VELOX-ASCII-LAB
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -e ".[video,banner]"
```

Start the browser preview locally:

```bash
python main.py gui --host 127.0.0.1 --port 8000
```

Then open `http://127.0.0.1:8000` in your browser.

## Terminal commands

Convert an image:

```bash
python main.py image assets/images/input.jpg --width 80 --output output/image.txt
```

Preview a video (requires OpenCV):

```bash
python main.py video assets/videos/sample.mp4 --width 100 --fps 20
```

Generate a text banner:

```bash
python main.py banner "VELOX ASCII LAB" --font standard
```

Play text frames:

```bash
python main.py animate assets/frames --fps 5 --loop
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
VELOX-ASCII-LAB/
├── .devcontainer/          # Codespaces environment and port forwarding
├── .vscode/                # Run tasks and debugger configuration
├── assets/
│   ├── frames/              # Sample .txt animation frames
│   ├── images/              # Place source images here
│   └── videos/              # Place source videos here
├── output/                  # Generated ASCII files
├── src/ascii_lab/
│   ├── web/                 # Browser interface
│   │   ├── index.html
│   │   ├── css/             # base, layout, controls, output, effects, responsive
│   │   └── js/              # app.js, theme.js
│   ├── web_preview.py       # Preview HTTP server and conversion API
│   ├── animation.py
│   ├── banner.py
│   ├── cli.py
│   ├── converter.py
│   ├── renderer.py
│   └── video.py
├── tests/
├── main.py
├── pyproject.toml
└── README.md
```

## License

MIT. See [LICENSE](LICENSE).
