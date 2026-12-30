"""Text banners with optional pyfiglet integration."""
def text_banner(text: str, font: str = "standard") -> str:
    text = text.strip()
    if not text:
        raise ValueError("banner text cannot be empty")
    try:
        from pyfiglet import Figlet
    except ImportError:
        border = "+" + "-" * (len(text) + 2) + "+"
        return f"{border}\n| {text} |\n{border}"
    return Figlet(font=font).renderText(text).rstrip()
