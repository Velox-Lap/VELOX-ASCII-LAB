"""Core unit tests for VELOX ASCII LAB."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from ascii_lab.converter import DEFAULT_RAMP, grayscale_to_ascii
from ascii_lab.animation import load_frames
from ascii_lab.banner import text_banner

class CoreTests(unittest.TestCase):
    def test_image_output_dimensions(self):
        art = grayscale_to_ascii(Image.new("L", (4, 2), 128), width=8)
        rows = art.splitlines()
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(len(row) == 8 for row in rows))

    def test_dark_and_bright_mapping(self):
        dark = grayscale_to_ascii(Image.new("L", (1, 1), 0), width=1)
        bright = grayscale_to_ascii(Image.new("L", (1, 1), 255), width=1)
        self.assertEqual(dark, DEFAULT_RAMP[0])
        self.assertEqual(bright, DEFAULT_RAMP[-1])

    def test_invert(self):
        art = grayscale_to_ascii(Image.new("L", (1, 1), 0), width=1, invert=True)
        self.assertEqual(art, DEFAULT_RAMP[-1])

    def test_invalid_width_and_ramp(self):
        with self.assertRaises(ValueError):
            grayscale_to_ascii(Image.new("L", (1, 1), 0), width=0)
        with self.assertRaises(ValueError):
            grayscale_to_ascii(Image.new("L", (1, 1), 0), ramp="@")

    def test_animation_frame_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "frame_02.txt").write_text("two", encoding="utf-8")
            (folder / "frame_01.txt").write_text("one", encoding="utf-8")
            self.assertEqual([x[0] for x in load_frames(folder)], ["frame_01.txt", "frame_02.txt"])

    def test_empty_banner_rejected(self):
        with self.assertRaises(ValueError):
            text_banner(" ")

if __name__ == "__main__":
    unittest.main()
