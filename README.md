# VELOX ASCII LAB

A cross-platform Python toolkit for turning images into ASCII art, previewing video as ASCII frames, generating text banners, and playing terminal animations.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Velox-Lap/VELOX-ASCII-LAB)

## Features

- **Image to ASCII:** PNG, JPG, WEBP, and other Pillow-supported formats.
- **Video to ASCII:** real-time terminal preview through optional OpenCV support.
- **Text banners:** large Figlet banners, with a built-in fallback.
- **Frame animations:** play ordered `.txt` frames from a directory.
- **Terminal renderer:** ANSI grayscale color and low-flicker frame updates.
- **CLI and interactive menu:** choose command-line subcommands or run the guided menu.

## Run directly on GitHub with Codespaces

You can run the Python application in a browser-based development environment without installing Python on your computer.

1. Open the repository and select **Code → Codespaces → Create codespace on main**, or use the **Open in GitHub Codespaces** badge above.
2. Wait for the first environment setup to finish. The Dev Container automatically installs the project and its image, video, and banner dependencies.
3. Open the integrated terminal and run:

   ```bash
   python main.py
   ```

4. Choose a feature from the menu. You can also run a specific command:

   ```bash
   python main.py banner "VELOX ASCII LAB"
   python main.py animate assets/frames --fps 5 --loop
   python -m unittest discover -s tests -v
   ```

The repository includes a Dev Container configuration and VS Code tasks/launch settings. In Codespaces, use **Terminal → Run Build Task** to start the interactive menu, or press **F5** to launch it in the integrated terminal.

**Important:** GitHub's normal repository page displays source code; it does not execute an interactive Python terminal. Codespaces provides the terminal runtime. Video playback is rendered as terminal frames, not as a browser video player.

## Run locally

### Requirements

- Python 3.10 or newer.
- A terminal with a monospace font (Windows Terminal, VS Code terminal, macOS Terminal, or Linux terminal).

### Installation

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

Install core dependencies and the package:

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

Optional video and banner support:

```bash
python -m pip install -e ".[video,banner]"
```

## Quick start

Open the interactive menu:

```bash
python main.py
```

Convert an image and save the result:

```bash
python main.py image assets/images/input.jpg --width 80 --output output/image.txt
```

Print an image in the terminal with ANSI grayscale:

```bash
python main.py image assets/images/input.jpg --width 80 --color
```

Preview a video (requires the `video` extra):

```bash
python main.py video assets/videos/sample.mp4 --width 100 --fps 20
```

Generate a text banner:

```bash
python main.py banner "VELOX ASCII LAB" --font standard --output output/banner.txt
```

Play the sample text frames:

```bash
python main.py animate assets/frames --fps 5 --loop
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
VELOX-ASCII-LAB/
├── .devcontainer/          # GitHub Codespaces environment
├── .vscode/                # Run tasks and debugger configuration
├── assets/
│   ├── frames/              # Sample .txt animation frames
│   ├── images/              # Place source images here
│   └── videos/              # Place source videos here
├── output/                  # Generated ASCII files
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

The default ramp is `" .:-=+*#%@"` ordered from dark to bright. Pixels are converted to grayscale (0–255), resized to the requested terminal width, then mapped to characters by luminance. The default character aspect correction is 0.5 to account for terminal characters being taller than they are wide.

## Notes

- Begin with a width of 60–100 columns, then adjust to your terminal.
- Use a monospace font to preserve alignment.
- OpenCV and PyFiglet are optional; the core image converter only needs Pillow.
- Modern Windows, macOS, and Linux terminals support ANSI escape sequences.
- Local source media is ignored by Git by default to avoid committing large or private files.

## License

MIT. See [LICENSE](LICENSE).
