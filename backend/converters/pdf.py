"""PDF → DOCX converter using pdf2docx."""
from pathlib import Path


def pdf_to_docx(input_path: str, output_path: str) -> str:
    """Convert a PDF file to DOCX.

    Args:
        input_path: Path to source PDF.
        output_path: Path for resulting DOCX.

    Returns:
        Absolute path to the created DOCX file.
    """
    from pdf2docx import Converter

    inp = Path(input_path)
    out = Path(output_path)

    if not inp.exists():
        raise FileNotFoundError(f"PDF not found: {inp}")
    if inp.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF file: {inp}")
    if not out.suffix.lower() == ".docx":
        raise ValueError(f"Output must be .docx: {out}")

    out.parent.mkdir(parents=True, exist_ok=True)

    cv = Converter(str(inp))
    cv.convert(str(out))
    cv.close()

    return str(out.resolve())
