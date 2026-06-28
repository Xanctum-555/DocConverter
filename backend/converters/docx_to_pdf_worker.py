"""Standalone subprocess worker for DOCX → PDF conversion.
Called by docx.py via subprocess to isolate COM initialization."""
import sys
import os
from pathlib import Path

WD_FORMAT_PDF = 17

if __name__ == "__main__":
    input_path = sys.argv[1]
    output_path = sys.argv[2]

    import pythoncom
    import win32com.client

    inp = Path(input_path).resolve()
    out = Path(output_path).resolve()

    out.parent.mkdir(parents=True, exist_ok=True)

    pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
    try:
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        word.DisplayAlerts = False

        try:
            doc = word.Documents.Open(str(inp))
            doc.SaveAs2(str(out), FileFormat=WD_FORMAT_PDF)
            doc.Close(SaveChanges=False)
        except Exception:
            raise
        finally:
            try:
                word.Quit()
            except Exception:
                pass
    finally:
        pythoncom.CoUninitialize()

    print("OK")
