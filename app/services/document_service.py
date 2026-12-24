from io import BytesIO
from pypdf import PdfReader

from app.messages import message


def extract_document(filename: str, content: bytes, language: str = "en") -> dict:
    """Extract selectable text from .txt or text-based .pdf files. OCR is not included."""
    name = (filename or "").lower()
    if name.endswith(".txt"):
        text, kind = content.decode("utf-8-sig", errors="replace"), "txt"
    elif name.endswith(".pdf"):
        try:
            reader = PdfReader(BytesIO(content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError(message("bad_pdf", language)) from exc
        kind = "pdf"
    else:
        raise ValueError(message("need_file", language))
    text = text.strip()
    if not text:
        raise ValueError(message("no_text_in_file", language))
    notice = ("Kagua maandishi kabla ya kuyatumia." if language == "sw"
              else "Review extracted text for errors before using it.")
    return {"filename": filename, "file_type": kind, "text": text, "characters": len(text), "notice": notice}
