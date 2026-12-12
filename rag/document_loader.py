from pathlib import Path

from pypdf import PdfReader
from docx import Document


def load_pdf(path: str) -> tuple[list[dict], int]:
    reader = PdfReader(path)
    sections = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            sections.append({
                "text": text,
                "document_name": Path(path).name,
                "page": index,
                "section": None,
            })
    return sections, len(reader.pages)


def load_docx(path: str) -> tuple[list[dict], int]:
    document = Document(path)
    sections = []
    current_section = "Document"
    buffer = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        if paragraph.style and paragraph.style.name.startswith("Heading"):
            if buffer:
                sections.append({
                    "text": "\n".join(buffer),
                    "document_name": Path(path).name,
                    "page": None,
                    "section": current_section,
                })
            current_section = text
            buffer = []
        else:
            buffer.append(text)
    if buffer:
        sections.append({
            "text": "\n".join(buffer),
            "document_name": Path(path).name,
            "page": None,
            "section": current_section,
        })
    page_count = max(1, len(sections))
    return sections, page_count


def load_txt(path: str) -> tuple[list[dict], int]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    sections = [{
        "text": paragraph,
        "document_name": Path(path).name,
        "page": None,
        "section": f"Section {index}",
    } for index, paragraph in enumerate(paragraphs, start=1)]
    return sections, max(1, len(sections))


def load_document(path: str) -> tuple[list[dict], int]:
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return load_pdf(path)
    if suffix == ".docx":
        return load_docx(path)
    if suffix == ".txt":
        return load_txt(path)
    raise ValueError(f"Unsupported file type: {suffix}")
