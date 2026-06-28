# 📄 DocConverter

CLI tool to convert between PDF, DOCX, and Markdown document formats.

## 🥞 Stack

- **Python** 3.9+
- **pdf2docx** — PDF → DOCX
- **python-docx** — DOCX read/write
- **MS Word (COM)** — DOCX → PDF (Windows only)
- **click** — CLI framework

## 🚀 Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 📖 Usage

### Single file
```bash
docconv convert document.pdf              # auto: PDF → DOCX
docconv convert document.docx             # auto: DOCX → PDF
docconv convert notes.md                  # auto: MD → DOCX
docconv convert notes.md --to .pdf        # MD → PDF (via DOCX chain)
docconv convert doc.pdf -o result.docx    # custom output
```

### Batch
```bash
docconv batch ./folder/ --from .md --to .docx -o ./output/
docconv batch ./folder/ --from .pdf --to .docx --recursive
```

### Info
```bash
docconv list
```

## 🔄 Supported Conversions

| From | To | Method |
|------|----|--------|
| PDF | DOCX | pdf2docx |
| DOCX | PDF | MS Word COM |
| Markdown | DOCX | markdown + python-docx |
| Markdown | PDF | MD → DOCX → PDF chain |

## 📁 Project Structure

```
G:\AI Projects\DocConverter\
├── docconv.bat              # CLI launcher
├── pyproject.toml
├── backend/
│   ├── run.py               # Bootstrap (clean path)
│   ├── cli/
│   │   └── main.py          # Click CLI entry point
│   ├── converters/
│   │   ├── pdf.py           # PDF → DOCX
│   │   ├── docx.py          # DOCX → PDF
│   │   └── md.py            # MD → DOCX
│   ├── uploads/
│   ├── outputs/
│   └── requirements.txt
```

## 📋 Versi

| Versi | Tanggal | Perubahan |
|-------|---------|-----------|
| 0.1.0 | —       | Initial: PDF/DOCX/MD conversion + batch |
