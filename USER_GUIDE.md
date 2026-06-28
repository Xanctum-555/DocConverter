# 📄 DocConverter — User Guide

**Version:** 0.1.0
**Last Updated:** 2026-06-22
**License:** MIT

---

## 📖 App Introduction

DocConverter adalah alat konversi format dokumen berbasis web untuk Windows. Mendukung konversi antar format berikut:

- **PDF ↔ DOCX** (Microsoft Word)
- **Markdown (.md/.markdown) ↔ DOCX**
- **Markdown ↔ PDF** (via DOCX)

Fitur utama:
- ✅ Konversi satu file atau batch
- ✅ Web interface drag & drop
- ✅ CLI-first untuk automasi
- ✅ Minimal dependencies, enteng
- ✅ Otomatis generate output di folder `outputs/`

---

## 🛠 Stack List

### Backend
- **Python 3.11+**
- **Flask 3.1** — Web framework
- **pdf2docx** — PDF → DOCX
- **python-docx** — DOCX manipulation
- **pymupdf (fitz)** — PDF parsing
- **markdown** — Markdown parsing
- **pywin32** — MS Word COM automation (DOCX → PDF)
- **click** — CLI framework
- **colorama** — Cross-platform colored output

### Frontend
- **Single HTML file** (no Vue, no npm)
- **CSS (inline)** — Dark theme, responsive
- **JavaScript (inline)** — Drag & drop, API calls

---

## 🚀 Installation Guide

### Prerequisites
- **Windows 10/11** (pywin32 requires Windows)
- **Python 3.11+** installed
- **Microsoft Word** installed (untuk DOCX → PDF)
- Git (untuk clone repository)

### Install from Source

1. Clone repository:

```bash
git clone https://github.com/Xanctum-555/DocConverter.git
cd DocConverter
```

2. Create virtual environment:

```bash
# Windows (PowerShell)
python -m venv backend/.venv
backend/.venv/Scripts/activate

# Windows (Git Bash)
python -m venv backend/.venv
source backend/.venv/Scripts/activate
```

3. Install dependencies:

```bash
pip install pdf2docx python-docx pymupdf markdown click colorama pywin32 fpdf2 flask
```

4. (Opsional) Create launcher:

```bash
# Create docconv.bat di root directory
# Copy content dari `backend/docconv.bat` (atau buat baru)
```

---

## 💻 CLI Usage

### List Supported Formats

```bash
docconv list
```

Output:

```
📄 Supported Conversions:
  .pdf  →  .docx   (PDF → DOCX)
  .docx  →  .pdf   (DOCX → PDF)
  .md  →  .docx   (Markdown → DOCX)
  .markdown  →  .docx   (Markdown → DOCX)
  .md  →  .pdf   (Markdown → PDF (via DOCX))
  .markdown  →  .pdf   (Markdown → PDF (via DOCX))

Auto-detect: convert to opposite format (PDF↔DOCX, MD→DOCX)
```

### Convert Single File

#### Auto-detect target format

```bash
# PDF → DOCX
docconv convert report.pdf

# DOCX → PDF
docconv convert letter.docx

# MD → DOCX
docconv convert notes.md
```

#### Manual target format

```bash
# MD → PDF
docconv convert notes.md --to .pdf

# PDF → DOCX
docconv convert report.pdf --to .docx

# DOCX → PDF
docconv convert letter.docx --to .pdf
```

#### Custom output path

```bash
# Custom output file
docconv convert notes.md -o output.pdf

# Custom output directory
docconv convert notes.md -o ./converted
```

### Batch Conversion

Convert semua file di folder (dan subfolder jika `--recursive`):

```bash
# Convert semua DOCX ke PDF
docconv batch . --from .docx --to .pdf

# Convert semua PDF ke DOCX
docconv batch . --from .pdf --to .docx

# Convert semua MD ke DOCX
docconv batch . --from .md --to .docx

# Convert semua MD ke PDF
docconv batch . --from .md --to .pdf

# Convert dengan output di folder custom
docconv batch . --from .docx --to .pdf -o ./output

# Convert rekursif (search subfolders)
docconv batch . --from .docx --to .pdf --recursive
```

**Output default:** `outputs/` di current directory.

### Web Interface

Start web app:

```bash
# Windows
docconv web

# Atau langsung
python backend/run.py web
```

App otomatis buka browser di `http://127.0.0.1:5124`.

**Fitur web:**
- Drag & drop upload
- Pilih target format
- Download hasil langsung
- Dark theme, responsive

---

## 🌐 Web App Usage

### Step-by-step

1. Buka browser di `http://127.0.0.1:5124`

2. Drag file (PDF/DOCX/MD) ke drop zone

3. Pilih format tujuan:
   - **DOCX** — untuk PDF/MD → DOCX
   - **PDF** — untuk DOCX → PDF

4. Klik **Convert**

5. Tunggu proses selesai

6. Download file hasil dari link yang muncul

### Supported Formats

| Source | Target | Method |
|--------|--------|--------|
| PDF | DOCX | pdf2docx |
| DOCX | PDF | MS Word COM |
| MD | DOCX | Markdown → HTML → DOCX |
| MD | PDF | MD → DOCX → PDF (via Word COM) |

---

## 📝 Command Reference

### `docconv list`

Tampilkan semua format yang didukung.

### `docconv convert <input_path>`

Convert satu file.

**Options:**
- `-o, --output <path>` — Output file/directory (default: `outputs/`)
- `--to <ext>` — Target format (e.g. `.pdf`, `.docx`)

**Examples:**
```bash
docconv convert file.pdf --to .docx -o output.docx
docconv convert notes.md
```

### `docconv batch <input_dir> --from <ext> --to <ext>`

Convert batch file.

**Options:**
- `--from <ext>` — Source extension (e.g. `.docx`, `.pdf`, `.md`)
- `--to <ext>` — Target extension
- `-o, --output-dir <dir>` — Output directory (default: `outputs/`)
- `-q, --quiet` — Suppress output
- `--recursive` — Search subdirectories

**Examples:**
```bash
docconv batch . --from .docx --to .pdf
docconv batch ./docs --from .md --to .pdf --recursive
```

### `docconv web`

Start web interface.

**Output:**
```
🌐 DocConverter Web — http://127.0.0.1:5124
  Press Ctrl+C to stop
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `5124` | Web server port |

**Example:**
```bash
PORT=8080 docconv web
```

### Output Directory

Default output directory: `outputs/` di current working directory.

Override dengan:
- CLI: `-o ./custom_output`
- Web: File di-upload langsung (web app pake `backend/outputs/`)

---

## 🐛 Troubleshooting

### Error: `Conversion failed: (-2147221008, 'CoInitialize has not been called.', None, None)`

**Cause:** COM initialization error (DOCX → PDF via MS Word).

**Solution:**
1. Pastikan Microsoft Word terinstall
2. Restart web app: `Ctrl+C` lalu `docconv web`
3. Pastikan tidak ada process Word yang masih jalan di background

### Error: `DOCX → PDF failed: Word not found`

**Cause:** MS Word tidak terinstall atau path tidak ditemukan.

**Solution:**
- Pastikan Microsoft Word terinstall
- Pastikan `python -c "import win32com.client; print(win32com.client.Dispatch('Word.Application').Name)"` berhasil

### Error: `No file uploaded`

**Cause:** Web app menerima request tanpa file.

**Solution:**
- Pastikan file di-upload sebelum klik Convert
- Pastikan file format didukung (PDF, DOCX, MD)

### Error: `Conversion failed: DOCX not found`

**Cause:** File sumber tidak ada atau path salah.

**Solution:**
- Cek path file: `ls -l file.docx`
- Pastikan file tidak sedang dibuka di MS Word (file terkunci)

### Error: `Conversion failed: output file not created`

**Cause:** Proses gagal tapi tidak throw error.

**Solution:**
- Lihat log di terminal (jika menggunakan CLI)
- Cek apakah folder `outputs/` bisa ditulis

---

## 📊 Performance

| Format Pair | Avg. Time (1MB file) | Notes |
|-------------|---------------------|-------|
| PDF → DOCX | 5-15 detik | pdf2docx |
| DOCX → PDF | 10-30 detik | MS Word COM |
| MD → DOCX | 2-5 detik | Markdown → HTML |
| MD → PDF | 12-35 detik | MD → DOCX → PDF |

**Tips:**
- DOCX → PDF lebih lambat karena perlu buka MS Word
- Batch processing lebih efisien daripada convert satu per satu
- Gunakan `--quiet` untuk mengurangi I/O overhead

---

## 🔧 Advanced Usage

### Integrasi dengan Script

**Shell script (bash/zsh):**
```bash
#!/bin/bash
# Convert semua MD di current folder ke PDF
for file in *.md; do
    docconv convert "$file" --to .pdf -o "outputs/${file%.md}.pdf"
done
```

**PowerShell:**
```powershell
# Convert semua DOCX ke PDF
Get-ChildItem -Filter *.docx | ForEach-Object {
    docconv convert $_.Name --to .pdf -o "outputs/$($_.BaseName).pdf"
}
```

**Python:**
```python
import subprocess

# Batch convert
subprocess.run([
    "docconv", "batch", ".",
    "--from", ".docx",
    "--to", ".pdf"
])
```

### Custom Output Directory

```bash
# Output ke folder spesifik
docconv batch ./docs --from .docx --to .pdf -o ./final_output

# Output ke absolute path
docconv batch ./docs --from .docx --to .pdf -o "C:/Users/Name/Documents/Converted"
```

---

## 📚 Related Documentation

- **README.md** — Project introduction & quick start
- **SKILL.md** (skill: `docconverter-cli`) — Developer documentation

---

## 🤝 Contributing

Contributions welcome! Check [GitHub repository](https://github.com/Xanctum-555/DocConverter).

---

## 📄 License

MIT License — lihat file `LICENSE` untuk detail.

---

## 🆘 Support

Jika ada masalah atau pertanyaan:
- Buka issue di [GitHub](https://github.com/Xanctum-555/DocConverter/issues)
- Check troubleshooting section di atas
- Pastikan semua prerequisites terpenuhi

---

**Happy converting! 🎉**