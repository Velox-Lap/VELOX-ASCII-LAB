"""HTTP integration tests for the browser preview."""
import base64
import json
import threading
import unittest
from io import BytesIO
from urllib.request import Request, urlopen

from PIL import Image

from ascii_lab.web_preview import create_server


class WebPreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server("127.0.0.1", 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def post_json(self, route, payload):
        request = Request(
            self.base_url + route,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=5) as response:
            return json.loads(response.read().decode("utf-8"))

    def test_home_page_is_served(self):
        with urlopen(self.base_url + "/", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertIn(b"VELOX ASCII LAB", response.read())

    def test_static_assets_are_served(self):
        for route, content_type in (("/css/effects.css", "text/css"), ("/js/app.js", "text/javascript")):
            with urlopen(self.base_url + route, timeout=5) as response:
                self.assertTrue(response.headers["Content-Type"].startswith(content_type))

    def test_paths_outside_the_allowlist_are_rejected(self):
        with self.assertRaises(Exception):
            urlopen(self.base_url + "/css/../../web_preview.py", timeout=5)

    def test_health_endpoint(self):
        with urlopen(self.base_url + "/api/health", timeout=5) as response:
            self.assertTrue(json.loads(response.read())["ok"])

    def test_frames_endpoint(self):
        with urlopen(self.base_url + "/api/frames", timeout=5) as response:
            frames = json.loads(response.read())["frames"]
        self.assertGreaterEqual(len(frames), 1)
        self.assertIn("art", frames[0])

    def test_banner_endpoint(self):
        result = self.post_json("/api/banner", {"text": "VELOX", "font": "standard"})
        # PyFiglet draws the letters as art, so the literal word only appears in the fallback.
        self.assertTrue(result["art"].strip())

    def test_image_endpoint(self):
        buffer = BytesIO()
        Image.new("RGB", (16, 8), (240, 240, 240)).save(buffer, format="PNG")
        data_url = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
        result = self.post_json("/api/image", {"dataUrl": data_url, "width": 40})
        self.assertEqual(result["source"], {"width": 16, "height": 8})
        self.assertEqual(len(result["art"].splitlines()[0]), 40)

    def test_invalid_banner_is_rejected(self):
        with self.assertRaises(Exception):
            self.post_json("/api/banner", {"text": " "})


if __name__ == "__main__":
    unittest.main()
