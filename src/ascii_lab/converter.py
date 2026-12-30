"""Image-to-ASCII conversion."""
from pathlib import Path
from PIL import Image, ImageOps

DEFAULT_RAMP = " .:-=+*#%@"

def grayscale_to_ascii(image: Image.Image, width: int = 80, ramp: str = DEFAULT_RAMP,
                       invert: bool = False, char_aspect: float = 0.5) -> str:
    if width < 1:
        raise ValueError("width must be at least 1")
    if len(ramp) < 2:
        raise ValueError("ramp must contain at least two characters")
    if not 0 < char_aspect <= 1:
        raise ValueError("char_aspect must be greater than 0 and at most 1")
    gray = image.convert("L")
    if gray.width < 1 or gray.height < 1:
        raise ValueError("image must have non-zero dimensions")
    height = max(1, round(width * gray.height / gray.width * char_aspect))
    resized = gray.resize((width, height), Image.Resampling.LANCZOS)
    pixels = list(resized.getdata())
    last = len(ramp) - 1
    return "\n".join(
        "".join(ramp[((255 - value) if invert else value) * last // 255]
                for value in pixels[offset:offset + width])
        for offset in range(0, len(pixels), width)
    )

def image_to_ascii(image_path: str | Path, width: int = 80, ramp: str = DEFAULT_RAMP,
                   invert: bool = False, char_aspect: float = 0.5) -> str:
    with Image.open(Path(image_path).expanduser()) as source:
        return grayscale_to_ascii(ImageOps.exif_transpose(source), width, ramp, invert, char_aspect)
