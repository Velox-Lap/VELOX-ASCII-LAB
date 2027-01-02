"""Browser-based preview UI for VELOX ASCII LAB.

The server exposes only a small set of conversion endpoints. It does not serve
arbitrary filesystem paths or execute user-supplied code.
"""
from __future__ import annotations

import base64
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageOps, UnidentifiedImageError

from .animation import load_frames
from .banner import text_banner
from .converter import grayscale_to_ascii

WEB_DIR = Path(__file__).parent / "web"
WEB_FILE = WEB_DIR / "index.html"
# Fixed allowlist: request paths are never joined onto the filesystem.
STATIC_FILES = {
    f"/{path.relative_to(WEB_DIR).as_posix()}": (path, content_type)
    for folder, pattern, content_type in (
        ("css", "*.css", "text/css; charset=utf-8"),
        ("js", "*.js", "text/javascript; charset=utf-8"),
    )
    for path in (WEB_DIR / folder).glob(pattern)
}
PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRAME_DIR = PROJECT_ROOT / "assets" / "frames"
MAX_BODY_BYTES = 12 * 1024 * 1024
MIN_WIDTH = 20
MAX_WIDTH = 200


class PreviewHandler(BaseHTTPRequestHandler):
    """HTTP endpoints consumed by the local browser UI."""

    server_version = "VeloxASCIILab/0.2"

    def _send(self, status: HTTPStatus, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: HTTPStatus, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8")

    def _read_json(self) -> dict:
        raw_length = self.headers.get("Content-Length", "")
        try:
            length = int(raw_length)
        except ValueError as exc:
            raise ValueError("A valid Content-Length header is required.") from exc
        if length < 1:
            raise ValueError("Request body is empty.")
        if length > MAX_BODY_BYTES:
            raise ValueError("Request is too large. Maximum upload size is 12 MB.")
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Request body must be valid JSON.") from exc
        if not isinstance(payload, dict):
            raise ValueError("JSON body must be an object.")
        return payload

    def do_GET(self) -> None:  # noqa: N802
        route = urlparse(self.path).path
        if route in ("/", "/index.html"):
            try:
                page = WEB_FILE.read_bytes()
            except OSError:
                self._send(HTTPStatus.INTERNAL_SERVER_ERROR, b"Preview page is missing.", "text/plain; charset=utf-8")
                return
            self._send(HTTPStatus.OK, page, "text/html; charset=utf-8")
            return

        if route in STATIC_FILES:
            path, content_type = STATIC_FILES[route]
            self._send(HTTPStatus.OK, path.read_bytes(), content_type)
            return

        if route == "/api/health":
            self._json(HTTPStatus.OK, {"ok": True, "name": "VELOX ASCII LAB"})
            return

        if route == "/api/frames":
            try:
                frames = [{"name": name, "art": art} for name, art in load_frames(FRAME_DIR)]
            except (OSError, ValueError) as exc:
                self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})
                return
            self._json(HTTPStatus.OK, {"frames": frames})
            return

        self._json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found."})

    def do_POST(self) -> None:  # noqa: N802
        route = urlparse(self.path).path
        if route not in ("/api/image", "/api/banner"):
            self._json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found."})
            return

        try:
            payload = self._read_json()
            if route == "/api/image":
                data_url = payload.get("dataUrl", "")
                if not isinstance(data_url, str) or not data_url.startswith("data:image/") or "," not in data_url:
                    raise ValueError("Choose a valid image file.")
                encoded = data_url.split(",", 1)[1]
                try:
                    image_bytes = base64.b64decode(encoded, validate=True)
                except (ValueError, base64.binascii.Error) as exc:
                    raise ValueError("Image data is not valid Base64.") from exc
                if len(image_bytes) > 9 * 1024 * 1024:
                    raise ValueError("Image is too large. Maximum image size is 9 MB.")
                width = int(payload.get("width", 80))
                if not MIN_WIDTH <= width <= MAX_WIDTH:
                    raise ValueError(f"Width must be between {MIN_WIDTH} and {MAX_WIDTH}.")
                invert = bool(payload.get("invert", False))
                try:
                    with Image.open(BytesIO(image_bytes)) as source:
                        image = ImageOps.exif_transpose(source)
                        art = grayscale_to_ascii(image, width=width, invert=invert)
                        dimensions = {"width": image.width, "height": image.height}
                except (UnidentifiedImageError, OSError) as exc:
                    raise ValueError("The uploaded file is not a supported image.") from exc
                self._json(HTTPStatus.OK, {"art": art, "source": dimensions})
                return

            text = payload.get("text", "")
            font = payload.get("font", "standard")
            if not isinstance(text, str) or not text.strip():
                raise ValueError("Enter text before generating a banner.")
            if len(text) > 300:
                raise ValueError("Banner text must be 300 characters or fewer.")
            if not isinstance(font, str) or len(font) > 40:
                raise ValueError("Invalid banner font.")
            self._json(HTTPStatus.OK, {"art": text_banner(text, font=font)})
        except (ValueError, TypeError, OSError) as exc:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    def log_message(self, format: str, *args) -> None:
        # Keep the Codespaces terminal readable while retaining request diagnostics.
        print(f"[ASCII LAB] {self.address_string()} - {format % args}")


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    """Create the preview server. Use 0.0.0.0 for Codespaces port forwarding."""
    if not 0 <= port <= 65535:
        raise ValueError("Port must be between 0 and 65535.")
    return ThreadingHTTPServer((host, port), PreviewHandler)


def run_preview(host: str = "0.0.0.0", port: int = 8000) -> None:
    """Run the browser preview until interrupted."""
    server = create_server(host, port)
    actual_port = server.server_address[1]
    print("VELOX ASCII LAB — Browser Preview")
    print(f"Listening on {host}:{actual_port}")
    print("In Codespaces, open the Ports tab and click the forwarded port 8000.")
    print("Press Ctrl+C in this terminal to stop the preview.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping VELOX ASCII LAB preview...")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_preview()
