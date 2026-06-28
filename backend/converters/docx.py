"""DOCX ↔ PDF converter using MS Word COM automation (Windows only).
Runs conversion in an isolated subprocess to avoid COM threading issues."""
import os
import subprocess
import sys
from pathlib import Path


def docx_to_pdf(input_path: str, output_path: str) -> str:
    """Convert a DOCX file to PDF via MS Word COM in an isolated subprocess.

    Args:
        input_path: Path to source DOCX.
        output_path: Path for resulting PDF.

    Returns:
        Absolute path to the created PDF file.
    """
    inp = Path(input_path).resolve()
    out = Path(output_path).resolve()

    if not inp.exists():
        raise FileNotFoundError(f"DOCX not found: {inp}")
    if inp.suffix.lower() != ".docx":
        raise ValueError(f"Not a DOCX file: {inp}")
    if out.suffix.lower() != ".pdf":
        raise ValueError(f"Output must be .pdf: {out}")

    out.parent.mkdir(parents=True, exist_ok=True)

    worker = Path(__file__).parent / "docx_to_pdf_worker.py"
    venv_python = Path(sys.executable)

    # Build clean environment — strip hermes contamination
    clean_env = os.environ.copy()
    for key in list(clean_env.keys()):
        if "hermes" in key.lower():
            del clean_env[key]
    # Strip hermes from PYTHONPATH
    pp = clean_env.get("PYTHONPATH", "")
    pp_parts = [p for p in pp.split(os.pathsep) if "hermes" not in p.lower()]
    clean_env["PYTHONPATH"] = os.pathsep.join(pp_parts) if pp_parts else ""
    # Override VIRTUAL_ENV to project venv
    clean_env["VIRTUAL_ENV"] = str(Path(venv_python).parent.parent)
    # Ensure PATH points to project venv scripts first
    venv_bin = str(Path(venv_python).parent)
    path = clean_env.get("PATH", "")
    path_parts = [p for p in path.split(os.pathsep) if "hermes" not in p.lower()]
    clean_env["PATH"] = os.pathsep.join([venv_bin] + path_parts)

    # Debug logging
    import logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    logger.info(f"Spawning subprocess: {venv_python} {worker}")
    logger.info(f"Worker args: {inp} {out}")
    logger.info(f"PYTHONPATH: {clean_env.get('PYTHONPATH', '(empty)')}")
    logger.info(f"VIRTUAL_ENV: {clean_env.get('VIRTUAL_ENV', '(empty)')}")

    result = subprocess.run(
        [str(venv_python), str(worker), str(inp), str(out)],
        capture_output=True,
        text=True,
        timeout=120,
        env=clean_env,
    )

    if result.returncode != 0:
        err = result.stderr.strip() or result.stdout.strip() or "Unknown error"
        raise RuntimeError(f"DOCX → PDF failed: {err}")

    if not out.exists():
        raise RuntimeError(f"DOCX → PDF failed: output file not created")

    return str(out)
