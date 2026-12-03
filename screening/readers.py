from pathlib import Path

def read_pdf(file_path):
    from pypdf import PdfReader
    return "\n".join(page.extract_text() or "" for page in PdfReader(file_path).pages)

def read_docx(file_path):
    from docx import Document
    document = Document(file_path)
    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)

def read_resume(file_path):
    path = Path(file_path)
    readers = {".pdf": read_pdf, ".docx": read_docx}
    if path.suffix.lower() not in readers:
        raise ValueError("Only PDF and DOCX are supported")
    text = readers[path.suffix.lower()](path).strip()
    if not text:
        raise ValueError("No extractable text; scanned PDFs may require OCR")
    return text
