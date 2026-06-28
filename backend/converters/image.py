"""PNG ↔ JPEG image converter using Pillow."""
from pathlib import Path
from PIL import Image


def png_to_jpeg(input_path: str, output_path: str) -> str:
    """Convert a PNG file to JPEG.

    Args:
        input_path: Path to source PNG.
        output_path: Path for resulting JPEG.

    Returns:
        Absolute path to the created JPEG file.
    """
    inp = Path(input_path).resolve()
    out = Path(output_path).resolve()

    if not inp.exists():
        raise FileNotFoundError(f"PNG not found: {inp}")
    if inp.suffix.lower() not in (".png",):
        raise ValueError(f"Not a PNG file: {inp}")
    if out.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError(f"Output must be .jpg/.jpeg: {out}")

    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(str(inp))
    # Convert RGBA to RGB (JPEG doesn't support alpha)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.save(str(out), "JPEG", quality=95)
    img.close()

    return str(out)


def jpeg_to_png(input_path: str, output_path: str) -> str:
    """Convert a JPEG file to PNG.

    Args:
        input_path: Path to source JPEG.
        output_path: Path for resulting PNG.

    Returns:
        Absolute path to the created PNG file.
    """
    inp = Path(input_path).resolve()
    out = Path(output_path).resolve()

    if not inp.exists():
        raise FileNotFoundError(f"JPEG not found: {inp}")
    if inp.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError(f"Not a JPEG file: {inp}")
    if out.suffix.lower() != ".png":
        raise ValueError(f"Output must be .png: {out}")

    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(str(inp))
    img.save(str(out), "PNG")
    img.close()

    return str(out)
