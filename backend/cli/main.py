"""DocConverter CLI — document format conversion tool."""
from pathlib import Path
import sys
import os

import click

from converters.pdf import pdf_to_docx
from converters.docx import docx_to_pdf
from converters.md import md_to_docx
from converters.image import png_to_jpeg, jpeg_to_png


SUPPORTED_FORMATS = {
    ".pdf": "PDF",
    ".docx": "DOCX",
    ".md": "Markdown",
    ".markdown": "Markdown",
    ".png": "PNG",
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
}

CONVERSIONS = {
    (".pdf", ".docx"): ("pdf_to_docx", "PDF → DOCX"),
    (".docx", ".pdf"): ("docx_to_pdf", "DOCX → PDF"),
    (".md", ".docx"): ("md_to_docx", "Markdown → DOCX"),
    (".markdown", ".docx"): ("md_to_docx", "Markdown → DOCX"),
    (".md", ".pdf"): ("chain_md_to_pdf", "Markdown → PDF (via DOCX)"),
    (".markdown", ".pdf"): ("chain_md_to_pdf", "Markdown → PDF (via DOCX)"),
    (".png", ".jpg"): ("png_to_jpeg", "PNG → JPEG"),
    (".png", ".jpeg"): ("png_to_jpeg", "PNG → JPEG"),
    (".jpg", ".png"): ("jpeg_to_png", "JPEG → PNG"),
    (".jpeg", ".png"): ("jpeg_to_png", "JPEG → PNG"),
}


def resolve_outpath(input_path: Path, to_ext: str, output_dir: Path | None = None) -> Path:
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir / f"{input_path.stem}{to_ext}"
    else:
        out_dir = Path.cwd() / "outputs"
        out_dir.mkdir(parents=True, exist_ok=True)
        return out_dir / f"{input_path.stem}{to_ext}"


def chain_md_to_pdf(input_path: str, output_path: str) -> str:
    """MD → DOCX → PDF chain."""
    tmp_docx = str(Path(output_path).with_suffix(".docx"))
    md_to_docx(input_path, tmp_docx)
    result = docx_to_pdf(tmp_docx, output_path)
    # Clean up temp docx
    os.remove(tmp_docx)
    return result


def run_conversion(input_path: str, to_ext: str, progress=False, output_path: str | None = None) -> str:
    inp = Path(input_path)
    ext_from = inp.suffix.lower()
    key = (ext_from, to_ext)

    if key not in CONVERSIONS:
        exts_out = set(e2 for (e1, e2) in CONVERSIONS if e1 == ext_from)
        if exts_out:
            opts = ", ".join(exts_out)
            raise click.ClickException(
                f"Cannot convert {SUPPORTED_FORMATS.get(ext_from, ext_from)} to this format. "
                f"From {ext_from} you can convert to: {opts}"
            )
        else:
            raise click.ClickException(
                f"Unsupported source format: {ext_from}. "
                f"Supported: {', '.join(SUPPORTED_FORMATS)}"
            )

    func_name, label = CONVERSIONS[key]
    out_path = output_path or str(resolve_outpath(inp, to_ext, None))

    if progress:
        click.echo(f"  Converting {label} ... ", nl=False)

    fn_map = {
        "pdf_to_docx": pdf_to_docx,
        "docx_to_pdf": docx_to_pdf,
        "md_to_docx": md_to_docx,
        "chain_md_to_pdf": chain_md_to_pdf,
        "png_to_jpeg": png_to_jpeg,
        "jpeg_to_png": jpeg_to_png,
    }
    result = fn_map[func_name](input_path, out_path)

    if progress:
        click.echo("✓")
    return result


@click.group()
def cli():
    """📄 DocConverter — Convert documents & images."""
    pass


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option("-o", "--output", help="Output file path (default: same dir, swapped extension)")
@click.option("--to", "to_ext", help="Target format extension (e.g. .docx, .pdf). Overrides auto-detect.")
@click.option("-q", "--quiet", is_flag=True, help="Suppress progress output")
def convert(input_path, output, to_ext, quiet):
    """Convert a single document file.

    \b
    Examples:
      docconv convert report.pdf
      docconv convert notes.md --to .docx -o output.docx
      docconv convert letter.docx --to .pdf
    """
    inp = Path(input_path)

    # Detect target format
    if output:
        out = Path(output)
        to_ext = out.suffix.lower()
    elif to_ext:
        to_ext = to_ext.lower().strip()
        if not to_ext.startswith("."):
            to_ext = f".{to_ext}"
        out = resolve_outpath(inp, to_ext, None)
    else:
        # Auto: PDF/DOCX → opposite; MD → DOCX; PNG → JPG; JPG → PNG
        ext_from = inp.suffix.lower()
        if ext_from == ".pdf":
            to_ext = ".docx"
        elif ext_from in (".docx",):
            to_ext = ".pdf"
        elif ext_from in (".md", ".markdown"):
            to_ext = ".docx"
        elif ext_from == ".png":
            to_ext = ".jpg"
        elif ext_from in (".jpg", ".jpeg"):
            to_ext = ".png"
        else:
            raise click.ClickException(f"Cannot auto-detect target format for {ext_from}. Use --to.")
        out = resolve_outpath(inp, to_ext, None)

    if not quiet:
        fmts = {".pdf": "PDF", ".docx": "DOCX", ".md": "Markdown", ".markdown": "Markdown",
                ".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}
        src_fmt = fmts.get(inp.suffix.lower(), inp.suffix)
        dst_fmt = fmts.get(to_ext, to_ext)
        click.echo(f"📄 {src_fmt} → {dst_fmt}: {inp.name}")

    result = run_conversion(str(inp), to_ext, progress=not quiet, output_path=str(out))
    if not quiet:
        click.echo(f"✅ Saved: {result}")


@cli.command()
@click.argument("input_dir", type=click.Path(exists=True, file_okay=False))
@click.option("--from", "from_ext", required=True, help="Source extension (e.g. .pdf, .docx, .md)")
@click.option("--to", "to_ext", required=True, help="Target extension (e.g. .docx, .pdf)")
@click.option("-o", "--output-dir", type=click.Path(file_okay=False), help="Output directory (default: ./outputs)")
@click.option("-q", "--quiet", is_flag=True)
@click.option("--recursive", is_flag=True, help="Search subdirectories")
def batch(input_dir, from_ext, to_ext, output_dir, quiet, recursive):
    """Batch convert all files in a directory."""
    from_ext = from_ext.lower().strip()
    if not from_ext.startswith("."):
        from_ext = f".{from_ext}"
    to_ext = to_ext.lower().strip()
    if not to_ext.startswith("."):
        to_ext = f".{to_ext}"

    inp_dir = Path(input_dir)
    if output_dir:
        out_dir = Path(output_dir)
    else:
        out_dir = Path.cwd() / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    pattern = f"*{from_ext}"
    files = sorted(inp_dir.rglob(pattern) if recursive else inp_dir.glob(pattern))

    if not files:
        click.echo(f"⚠️  No {from_ext} files found in {inp_dir}")
        return

    if not quiet:
        click.echo(f"📂 Found {len(files)} file(s) to convert ({from_ext} → {to_ext})")

    success = 0
    errors = []

    for f in files:
        out_path = out_dir / f"{f.stem}{to_ext}"
        try:
            if not quiet:
                click.echo(f"  [{success + 1}/{len(files)}] {f.name} → {out_path.name}", nl=False)
            fn_map = {
                ("pdf_to_docx"): pdf_to_docx,
                ("docx_to_pdf"): docx_to_pdf,
                ("md_to_docx"): md_to_docx,
                ("chain_md_to_pdf"): chain_md_to_pdf,
                ("png_to_jpeg"): png_to_jpeg,
                ("jpeg_to_png"): jpeg_to_png,
            }
            key = (from_ext, to_ext)
            func_name, _ = CONVERSIONS[key]
            fn_map[func_name](str(f), str(out_path))
            success += 1
            if not quiet:
                click.echo(" ✓")
        except Exception as e:
            errors.append((f.name, str(e)))
            if not quiet:
                click.echo(f" ✗ {e}")

    if not quiet:
        click.echo(f"\n✅ Done: {success}/{len(files)} converted successfully")
        if errors:
            click.echo(f"❌ Errors ({len(errors)}):")
            for name, err in errors:
                click.echo(f"   • {name}: {err}")


@cli.command(name="list")
def list_formats():
    """Show all supported format conversions."""
    click.echo("📄 Supported Conversions:")
    click.echo()
    for (fr, to), (_, label) in sorted(CONVERSIONS.items()):
        click.echo(f"  {fr}  →  {to}   ({label})")
    click.echo()
    click.echo("Auto-detect: convert to opposite format (PDF↔DOCX, MD→DOCX)")

if __name__ == "__main__":
    cli()
