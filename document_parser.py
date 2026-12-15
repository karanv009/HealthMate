from io import BytesIO
from pathlib import Path
from pypdf import PdfReader

MAX_FILE_BYTES = 20 * 1024 * 1024


def validate_file(data: bytes):
    if not data:
        raise ValueError("The uploaded file is empty.")

    if len(data) > MAX_FILE_BYTES:
        raise ValueError("File exceeds 20 MB.")


def validate_pdf(data: bytes):
    validate_file(data)

    if not data.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file.")


def read_pdf_pages(data: bytes):
    validate_pdf(data)

    reader = PdfReader(BytesIO(data))

    if reader.is_encrypted:
        raise ValueError(
            "Password-protected PDFs are not supported."
        )

    pages = []

    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()

        if text:
            pages.append((number, text))

    if not pages:
        raise ValueError(
            "No selectable text found. OCR may be required."
        )

    return pages


def extract_text(uploaded_file):
    data = uploaded_file.getvalue()

    extension = Path(
        uploaded_file.name
    ).suffix.lower()

    if extension == ".pdf":
        return "\n\n".join(
            text for _, text in read_pdf_pages(data)
        )

    elif extension == ".txt":
        validate_file(data)

        text = data.decode("utf-8-sig").strip()

        if not text:
            raise ValueError("No readable text found.")

        return text

    else:
        raise ValueError(
            "Only PDF and TXT files are supported."
        )