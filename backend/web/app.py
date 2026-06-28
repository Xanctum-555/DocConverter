"""DocConverter Web App — minimal Flask interface."""
import os
import webbrowser
from pathlib import Path
from threading import Timer

from flask import Flask, render_template, request, send_file, jsonify

from converters.pdf import pdf_to_docx
from converters.docx import docx_to_pdf
from converters.md import md_to_docx
from converters.image import png_to_jpeg, jpeg_to_png

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app = Flask(__name__,
            template_folder=str(BASE_DIR / "web" / "templates"),
            static_folder=str(BASE_DIR / "web" / "static"))
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB

CONVERSION_MAP = {
    ("pdf", "docx"): (pdf_to_docx, "PDF → DOCX"),
    ("docx", "pdf"): (docx_to_pdf, "DOCX → PDF"),
    ("md", "docx"): (md_to_docx, "Markdown → DOCX"),
    ("md", "pdf"): ("chain", "Markdown → PDF"),
    ("png", "jpg"): (png_to_jpeg, "PNG → JPEG"),
    ("png", "jpeg"): (png_to_jpeg, "PNG → JPEG"),
    ("jpg", "png"): (jpeg_to_png, "JPEG → PNG"),
    ("jpeg", "png"): (jpeg_to_png, "JPEG → PNG"),
}

ALLOWED_EXTENSIONS = {
    "pdf": "PDF",
    "docx": "DOCX",
    "md": "Markdown",
    "png": "PNG",
    "jpg": "JPEG",
    "jpeg": "JPEG",
}


def chain_md_to_pdf(inp: str, out: str) -> str:
    """MD → DOCX → PDF chain."""
    tmp = str(Path(out).with_suffix(".docx"))
    md_to_docx(inp, tmp)
    result = docx_to_pdf(tmp, out)
    os.remove(tmp)
    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/convert", methods=["POST"])
def convert():
    file = request.files.get("file")
    target = request.form.get("target", "")

    if not file or not file.filename:
        return jsonify({"error": "No file uploaded"}), 400

    src_ext = Path(file.filename).suffix.lower().lstrip(".")
    supported_in = {
        ".pdf": "pdf", ".docx": "docx",
        ".md": "md", ".markdown": "md",
        ".png": "png", ".jpg": "jpg", ".jpeg": "jpeg",
    }
    src_key = supported_in.get(f".{src_ext}")
    target_key = target.lower().strip()

    if not src_key or src_key == target_key:
        return jsonify({"error": f"Cannot convert {file.filename} to that format."}), 400

    if target_key not in ("docx", "pdf", "jpg", "jpeg", "png"):
        return jsonify({"error": f"Unsupported target format: {target}."}), 400

    key = (src_key, target_key)
    if key not in CONVERSION_MAP:
        return jsonify({"error": f"Cannot convert {src_key.upper()} → {target_key.upper()}."}), 400

    fn, label = CONVERSION_MAP[key]

    inp_path = UPLOAD_DIR / file.filename
    file.save(str(inp_path))

    stem = Path(file.filename).stem
    out_path = OUTPUT_DIR / f"{stem}_{target_key}.{target_key}"

    try:
        if fn == "chain":
            chain_md_to_pdf(str(inp_path), str(out_path))
        else:
            fn(str(inp_path), str(out_path))
    except Exception as e:
        return jsonify({"error": f"Conversion failed: {e}"}), 500
    finally:
        # Clean up uploaded file
        if inp_path.exists():
            os.remove(inp_path)

    return jsonify({
        "download_url": f"/api/download/{out_path.name}",
        "filename": out_path.name,
    })


@app.route("/api/download/<filename>")
def download(filename):
    return send_file(str(OUTPUT_DIR / filename), as_attachment=True)


def open_browser():
    webbrowser.open("http://127.0.0.1:5124")


def main():
    port = int(os.environ.get("PORT", 5124))
    Timer(1.5, open_browser).start()
    print(f"🌐 DocConverter Web — http://127.0.0.1:{port}")
    print("  Press Ctrl+C to stop")
    app.run(host="127.0.0.1", port=port, debug=False, threaded=False)


if __name__ == "__main__":
    main()
